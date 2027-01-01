"""A llama.cpp that can use the graphics card.

The llama.cpp inside ELI Legal is the one ELI v3 uses: one build for each kind of computer, which
runs on any processor of that kind and, through Vulkan (Metal on Apple's own chips), on any
maker's card. Before a card is used it is asked, in a process of its own and once for each engine
and driver, whether it gives the processor's answers (``card_check``). A card that does not is
left out; with none left the model runs on the processor, and Settings says why.

An NVIDIA card is faster with CUDA. That is a separate, complete copy of llama.cpp for Python (a
"pack"), used in place of the built-in one after the same test. Where a pack is looked for, in
order: ELI Legal's own runtime folder (put there by an administrator from a file); ELI v3's; ELI
v2's. Nothing is downloaded: ELI Legal makes no connection for this.

An installed copy carries llama.cpp's libraries on its library path, so there a pack must be the
same version as the built-in one: two versions' libraries in one process share names and crash.
"""

from __future__ import annotations

import contextlib
import ctypes
import ctypes.util
import hashlib
import importlib
import importlib.metadata
import importlib.util
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from eli_legal.adapters.inference import card_check, hardware
from eli_legal.domain.errors import InvalidInput
from eli_legal.paths import data_roots, eli_folders, runtime_dir

log = logging.getLogger(__name__)

PROBE_OK = "gpu-runtime-ok"
BUILT_IN = "built in"
_CARDS_SEEN = "graphics cards: "
# which of a backend's cards it may use, by the driver's own numbers
_ONLY_CARDS = {"cuda": "CUDA_VISIBLE_DEVICES", "vulkan": "GGML_VK_VISIBLE_DEVICES"}
_PROBE_SECONDS = 180
_WHEEL_NAME = re.compile(r"^(cuda|vulkan)-llama_cpp_python-(\d+(?:\.\d+)+)-.+\.whl$")
_VERSION_LINE = re.compile(r'^__version__\s*=\s*["\']([^"\']+)["\']', re.M)


@dataclass(frozen=True, slots=True)
class Pack:
    path: Path
    backend: str  # cuda | vulkan | unknown
    version: str  # of llama.cpp for Python
    origin: str  # ELI Legal | ELI v3 | ELI v2 | built in

    def describe(self) -> str:
        return f"llama.cpp {self.version} for {self.backend} ({self.origin}'s)"


@dataclass(slots=True)
class Runtime:
    """The llama.cpp in use in this process."""

    available: bool = False
    version: str = ""
    backend: str = "cpu"  # cpu | cuda | vulkan | metal
    origin: str = BUILT_IN
    path: str = ""
    offload: bool = False  # it can place layers on a card
    notes: list[str] = field(default_factory=list)

    def describe(self) -> str:
        if not self.available:
            return "llama.cpp for Python is not installed here"
        where = "built in" if self.origin == BUILT_IN else f"{self.origin}'s"
        what = "graphics card" if self.offload else "processor only"
        return f"llama.cpp {self.version} ({self.backend}, {where}): {what}"

    def as_dict(self) -> dict[str, Any]:
        return {
            "available": self.available,
            "version": self.version,
            "backend": self.backend,
            "origin": self.origin,
            "offload": self.offload,
            "notes": list(self.notes),
        }


_lock = threading.RLock()
_state: tuple[Runtime, Any] | None = None  # (what was decided, the module it describes)
_failed: dict[str, str] = {}  # pack path -> why it did not pass, for this process
_builtin: str | None = None
_not_loaded: list[str] = []  # pack libraries the system refused, with its reason


# ── finding packs ────────────────────────────────────────────────────────────


def own_dir() -> Path:
    return runtime_dir() / "gpu"


def _version_of(pack: Path) -> str:
    try:
        text = (pack / "llama_cpp" / "__init__.py").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    m = _VERSION_LINE.search(text)
    return m.group(1) if m else ""


def _backend_of(pack: Path) -> str:
    try:
        manifest = json.loads((pack / ".gpu_pack.json").read_text(encoding="utf-8"))
        named = str(manifest.get("backend") or "").lower()
        if named in ("cuda", "vulkan"):
            return named
    except (OSError, ValueError):
        pass
    lib = pack / "llama_cpp" / "lib"
    names = [p.name.lower() for p in lib.iterdir()] if lib.is_dir() else []
    for backend in ("cuda", "vulkan", "metal"):
        if any(f"ggml-{backend}" in n for n in names):
            return backend
    return "unknown"


def _pack_at(path: Path, origin: str) -> Pack | None:
    version = _version_of(path)
    return Pack(path.resolve(), _backend_of(path), version, origin) if version else None


def installed() -> list[Pack]:
    """Packs on this machine: ELI Legal's own first, then ELI v3's and ELI v2's."""
    places: list[tuple[str, Path]] = [("ELI Legal", own_dir())]
    if os.environ.get("ELI_V3_ROOT"):
        places.append(("ELI v3", Path(os.environ["ELI_V3_ROOT"]) / "runtime" / "gpu"))
    places += [(f"ELI v{root.name[5:]}", root / "runtime" / "gpu") for root in eli_folders()]
    places += [("ELI v2", root / "runtime" / "gpu") for root in data_roots("ELI_v2")]
    found: dict[Path, Pack] = {}
    for origin, path in places:
        pack = _pack_at(path, origin) if path.is_dir() else None
        if pack is not None:
            found.setdefault(pack.path, pack)
    return list(found.values())


def builtin_version() -> str:
    """The version of the llama.cpp for Python that is part of this copy, without importing it.
    Decided once, before any pack is on the path."""
    global _builtin
    if _builtin is None:
        packs = [str(p.path) for p in installed()]
        _builtin = next(
            (
                str(d.version)
                for d in importlib.metadata.distributions(name="llama-cpp-python")
                if not any(str(d.locate_file("")).startswith(p) for p in packs)
            ),
            "",
        )
    return _builtin


def builtin() -> Pack | None:
    """The llama.cpp that is part of this copy, when it can use a card. Asked before any pack is
    on the path, and without importing it."""
    spec = importlib.util.find_spec("llama_cpp")
    if spec is None or not spec.origin:
        return None
    folder = Path(spec.origin).resolve().parent.parent
    backend = _backend_of(folder)
    return None if backend == "unknown" else Pack(folder, backend, builtin_version(), BUILT_IN)


def _order(packs: list[Pack], hw: hardware.Hardware) -> list[Pack]:
    """CUDA is for NVIDIA cards and is tried first there; Vulkan runs on any maker's card."""
    wanted = ("cuda", "vulkan") if hw.gpu_vendor == "nvidia" else ("vulkan",)
    return [p for backend in wanted for p in packs if p.backend == backend]


# ── switching a pack on ──────────────────────────────────────────────────────


def _load(path: Path | str, *, share: bool = False) -> bool:
    try:
        ctypes.CDLL(str(path), mode=ctypes.RTLD_GLOBAL if share else ctypes.DEFAULT_MODE)
    except OSError as exc:
        # kept for the probe to report: the system's own words for why a pack cannot run here
        # (most often a C or C++ library older than the one the pack was built with)
        _not_loaded.append(f"{Path(str(path)).name}: {exc}")
        return False
    return True


def _find_vulkan() -> None:
    """The Vulkan loader belongs to the graphics driver and is not in the engine. Inside an
    installed copy the library path points at the copy's own libraries, so it is loaded by path
    here; and the drivers' descriptions are named, or none is found."""
    if not sys.platform.startswith("linux"):
        return
    if not os.environ.get("VK_ICD_FILENAMES"):
        icds = [
            str(f)
            for d in (
                "/usr/share/vulkan/icd.d",
                "/etc/vulkan/icd.d",
                "/usr/lib/x86_64-linux-gnu/GL/vulkan/icd.d",
            )
            if Path(d).is_dir()
            for f in sorted(Path(d).glob("*.json"))
        ]
        if icds:
            os.environ["VK_ICD_FILENAMES"] = ":".join(icds)
    named = ctypes.util.find_library("vulkan")
    for candidate in (
        *([named] if named else []),
        "/usr/lib/x86_64-linux-gnu/libvulkan.so.1",
        "/usr/lib64/libvulkan.so.1",
        "/usr/lib/libvulkan.so.1",
        "libvulkan.so.1",
    ):
        if _load(candidate, share=True):
            break


def _preload(pack: Path) -> None:
    """Load the pack's own libraries by path before llama.cpp is imported, so each later lookup
    by name resolves inside the pack and not in a copy on the library path.

    Order matters, dependencies first. libllama is left for llama.cpp for Python to load itself:
    loading it twice ends in a double free when the program exits."""
    lib = pack / "llama_cpp" / "lib"
    if not lib.is_dir():
        return
    if _backend_of(pack) == "cuda":  # the NVIDIA pack has Vulkan's library too: the same card twice
        os.environ["ELI_ENGINE_WITHOUT"] = "vulkan"
    if sys.platform == "win32":
        os.add_dll_directory(str(lib))
        for pattern in ("cudart64*.dll", "cublasLt64*.dll", "cublas64*.dll"):
            for found in sorted(lib.glob(pattern)):
                _load(found)
        return
    for pattern in ("libcudart.so*", "libcublasLt.so*", "libcublas.so*"):
        for found in sorted(lib.glob(pattern)):
            _load(found)
    if any(lib.glob("libggml-vulkan.so*")):
        _find_vulkan()
    # an engine with a library per processor level loads its own cards' libraries, and only then
    linked = ("libggml-cpu.so*", "libggml-vulkan.so*", "libggml-cuda.so*")
    for pattern in (
        "libggml-base.so*",
        *(linked if any(lib.glob("libggml-cpu.so*")) else ()),
        "libggml.so*",
    ):
        for found in sorted(lib.glob(pattern)):
            _load(found, share=True)


def _forget_llama() -> None:
    for name in [k for k in sys.modules if k == "llama_cpp" or k.startswith("llama_cpp.")]:
        sys.modules.pop(name, None)


def _switch_on(pack: Path) -> None:
    where = str(pack)
    if where in sys.path:
        sys.path.remove(where)
    sys.path.insert(0, where)
    _preload(pack)
    _forget_llama()


@contextlib.contextmanager
def _quiet() -> Iterator[None]:
    """llama.cpp announces the cards it found on the error stream as it starts. That is not an
    error, and on a command line it would sit in front of every answer."""
    try:
        sys.stderr.flush()
        saved, null = os.dup(2), os.open(os.devnull, os.O_WRONLY)
    except (OSError, ValueError, AttributeError):
        yield
        return
    try:
        os.dup2(null, 2)
        yield
    finally:
        os.dup2(saved, 2)
        os.close(saved)
        os.close(null)


def _import_llama() -> tuple[Any, bool]:
    """(llama.cpp for Python, whether it can place layers on a card)."""
    with _quiet():
        module = importlib.import_module("llama_cpp")
        try:
            module.llama_cpp.llama_backend_init()
            return module, bool(module.llama_supports_gpu_offload())
        except (AttributeError, OSError):
            return module, False


def probe(target: str) -> int:
    """Run in a process of its own (``eli-legal gpu probe DIR``, or ``built in``): start this
    llama.cpp exactly as the application would and report whether it can place layers on a card
    and whether each card gives the processor's answers. One that only imports is worse than none:
    it would replace the built-in llama.cpp with a slower one."""
    if target == BUILT_IN:
        _find_vulkan()
    else:
        _switch_on(Path(target))
    module, offload = _import_llama()
    with _quiet():
        found = card_check.cards(module) if offload else []
    if not found:
        refused = next((r for r in _not_loaded if "ggml" in r), "")
        print(
            "it loaded but cannot place layers on a card"
            + (f": the system refused {refused[:300]}" if refused else "")
        )
        return 2
    print(f"{_CARDS_SEEN}{len(found)}", flush=True)
    with _quiet():
        answers = card_check.ask(module, found)
    wrong = [a for a in answers if not a.right]
    if wrong:
        print("; ".join(f"{a.card} gave other answers than the processor" for a in wrong))
        return 3
    print(PROBE_OK, getattr(module, "__version__", ""), "on", "; ".join(a.card for a in answers))
    return 0


def _own_command() -> list[str]:
    if getattr(sys, "frozen", False):
        cli = Path(sys.executable).with_name("eli-legal" + (".exe" if os.name == "nt" else ""))
        return [str(cli if cli.exists() else sys.executable)]
    return [sys.executable, "-m", "eli_legal"]


def _verified_file() -> Path:
    return runtime_dir() / "gpu_verified.json"


def _verify_key(pack: Pack) -> str:
    """This engine with these drivers. Not its folder: an AppImage is opened in another each time."""
    try:
        stamp = int((pack.path / "llama_cpp" / "__init__.py").stat().st_mtime)
    except OSError:
        stamp = 0
    drivers = hashlib.sha256(card_check.drivers().encode()).hexdigest()[:16]
    return f"{pack.origin}|{pack.version}|{pack.backend}|{stamp}|{drivers}"


def _known() -> dict[str, Any]:
    try:
        known = json.loads(_verified_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return known if isinstance(known, dict) else {}


def _start(pack: Pack, only: str = "") -> tuple[bool, str]:
    """This engine started in a process of its own, with all its cards or only the numbered one."""
    env = dict(os.environ)
    if only:
        env[_ONLY_CARDS[pack.backend]] = only
    target = BUILT_IN if pack.origin == BUILT_IN else str(pack.path)
    try:
        out = subprocess.run(  # noqa: S603 - our own program, fixed arguments
            [*_own_command(), "gpu", "probe", target],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=_PROBE_SECONDS,
            check=False,
            env=env,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"{type(exc).__name__}: {exc}"
    detail = "\n".join(x.strip() for x in (out.stdout, out.stderr) if x and x.strip())
    if out.returncode < 0:
        detail = f"{detail}\nit stopped with signal {-out.returncode}"
    return out.returncode == 0 and PROBE_OK in (out.stdout or ""), detail


def verify(pack: Pack, *, again: bool = False) -> tuple[bool, str]:
    """Whether this engine can use a card of this machine: it places layers on it and the card
    gives the processor's answers. Where one of several cards fails, each is asked by itself and
    the ones that pass are the ones used. A pass is remembered; a failure is tried again the next
    time the program starts, since a driver may have been put right in between."""
    key = _verify_key(pack)
    if not again:
        if key in _known():
            return True, "verified before"
        if key in _failed:
            return False, _failed[key]
    ok, detail = _start(pack)
    only = _ONLY_CARDS.get(pack.backend, "")
    seen = re.search(rf"^{_CARDS_SEEN}(\d+)$", detail, re.M)
    cards = ""
    if not ok and only and seen and int(seen[1]) > 1 and not os.environ.get(only):
        right = [str(i) for i in range(int(seen[1])) if _start(pack, str(i))[0]]
        ok, cards = bool(right), ",".join(right)
    if not ok:
        _failed[key] = detail[-600:] or "no output"
        return False, _failed[key]
    known = _known()
    known[key] = {
        "backend": pack.backend,
        "version": pack.version,
        "origin": pack.origin,
        "cards": cards,
    }
    try:
        path = _verified_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(known, indent=2), encoding="utf-8")
    except OSError:
        log.debug("could not remember the verified engine", exc_info=True)
    return True, detail[-300:]


def _use_right_cards(pack: Pack) -> None:
    cards = _known().get(_verify_key(pack), {}).get("cards")
    if cards:
        os.environ[_ONLY_CARDS[pack.backend]] = cards


def _fits_this_copy(pack: Pack, builtin: str) -> str:
    """Why this pack cannot be used beside the built-in llama.cpp, or ""."""
    if getattr(sys, "frozen", False) and builtin and pack.version != builtin:
        return (
            f"{pack.describe()} is not the version built into this copy ({builtin}); "
            "the two cannot share a process"
        )
    return ""


def _try(pack: Pack, runtime: Runtime) -> bool:
    """Switch this pack on if it fits this copy and passes; say why not otherwise."""
    reason = _fits_this_copy(pack, builtin_version())
    if not reason:
        ok, detail = verify(pack)
        reason = "" if ok else f"{pack.describe()} did not start on this card: {detail}"
    if reason:
        runtime.notes.append(reason)
        return False
    _use_right_cards(pack)
    _switch_on(pack.path)
    try:
        module, offload = _import_llama()
    except Exception as exc:  # a pack that cannot be imported must not end the attempt
        os.environ.pop("ELI_ENGINE_WITHOUT", None)
        runtime.notes.append(f"{pack.describe()} could not be loaded: {type(exc).__name__}")
        sys.path.remove(str(pack.path))
        _forget_llama()
        return False
    runtime.available, runtime.offload = True, offload
    runtime.version = str(getattr(module, "__version__", pack.version))
    runtime.backend, runtime.origin, runtime.path = pack.backend, pack.origin, str(pack.path)
    return True


def _activate() -> Runtime:
    runtime = Runtime()
    choice = os.environ.get("ELI_LEGAL_GPU", "auto").strip().lower()
    off = choice in ("off", "0", "no", "cpu")
    own = builtin()
    hw = hardware.detect()
    if hw.has_gpu and not off:
        packs = [] if sys.platform == "darwin" else installed()
        if choice == "own":
            packs = [p for p in packs if p.origin == "ELI Legal"]
        if own is not None:  # it is the Vulkan one itself
            packs = [p for p in packs if p.backend != own.backend]
        if any(_try(pack, runtime) for pack in _order(packs, hw)):
            return runtime
        if own is None:
            if not runtime.notes:
                runtime.notes.append(
                    f"{hw.gpu_name} is present and this llama.cpp was built for the processor only"
                )
        else:
            ok, detail = verify(own)
            if ok:
                _use_right_cards(own)
                _find_vulkan()
            else:
                off = True
                runtime.notes.append(f"{hw.gpu_name} is not used: {detail}")
    if off and own is not None:
        os.environ["ELI_ENGINE_WITHOUT"] = own.backend  # its library can end the program
    try:
        module, offload = _import_llama()
    except Exception:  # an import that fails for any reason means it cannot be used
        return runtime
    runtime.available, runtime.offload = True, offload and not off
    runtime.version = str(getattr(module, "__version__", ""))
    if runtime.offload:
        runtime.backend = own.backend if own is not None else "graphics"
    return runtime


def llama() -> Any | None:
    """llama.cpp for Python, with graphics support switched on where a pack passes; None when
    it is not installed. Everything in ELI Legal that needs llama.cpp gets it here."""
    global _state
    module = sys.modules.get("llama_cpp")
    if module is not None:
        return module
    with _lock:
        if sys.modules.get("llama_cpp") is None:
            _state = (_activate(), None)
            _state = (_state[0], sys.modules.get("llama_cpp"))
        return sys.modules.get("llama_cpp")


def current() -> Runtime:
    """The llama.cpp in use (deciding it now if nothing has asked yet)."""
    global _state
    with _lock:
        module = llama()
        if _state is None or _state[1] is not module:
            # Something else imported llama.cpp first: describe it as found.
            found = Runtime(available=module is not None)
            if module is not None:
                found.version = str(getattr(module, "__version__", ""))
                supports = getattr(module, "llama_supports_gpu_offload", None)
                try:
                    found.offload = bool(supports()) if callable(supports) else False
                except OSError:
                    found.offload = False
            _state = (found, module)
        return _state[0]


def supports_offload() -> bool:
    return current().offload


# ── installing a pack from a file ────────────────────────────────────────────


def install(wheel: Path) -> Pack:
    """Unpack a graphics pack (a ``cuda-…`` or ``vulkan-llama_cpp_python-….whl`` file, as
    published with ELI) into ELI Legal's own runtime folder, replacing the one there. The file
    is read from this machine; nothing is fetched."""
    wheel = Path(wheel).expanduser()
    named = _WHEEL_NAME.match(wheel.name)
    if not wheel.is_file() or not named:
        raise InvalidInput(
            "a graphics pack is a file named cuda-llama_cpp_python-<version>-….whl or "
            "vulkan-llama_cpp_python-<version>-….whl"
        )
    backend, version = named.group(1), named.group(2)
    dest = own_dir()
    reason = _fits_this_copy(Pack(dest, backend, version, "ELI Legal"), builtin_version())
    if reason:
        raise InvalidInput(reason)
    digest = hashlib.sha256()
    with wheel.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(block)
    staging = dest.with_name(dest.name + ".new")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    try:
        with zipfile.ZipFile(wheel) as archive:
            root = staging.resolve()
            for member in archive.infolist():
                target = (root / member.filename).resolve()
                if root != target and root not in target.parents:
                    raise InvalidInput(f"the pack holds a path outside itself: {member.filename}")
            archive.extractall(staging)  # noqa: S202 - every member was checked above
        if _version_of(staging) != version:
            raise InvalidInput("the file does not hold the llama.cpp version its name states")
        (staging / ".gpu_pack.json").write_text(
            json.dumps(
                {
                    "version": version,
                    "backend": backend,
                    "source": wheel.name,
                    "sha256": digest.hexdigest(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    except (zipfile.BadZipFile, OSError) as exc:
        shutil.rmtree(staging, ignore_errors=True)
        raise InvalidInput(f"the pack could not be unpacked: {exc}") from exc
    except InvalidInput:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    shutil.rmtree(dest, ignore_errors=True)
    staging.replace(dest)
    return Pack(dest.resolve(), backend, version, "ELI Legal")


def status() -> dict[str, Any]:
    """What is in use and what else was found, for a screen or ``eli-legal gpu status``."""
    runtime = current()
    return {
        "in_use": runtime.as_dict() | {"summary": runtime.describe()},
        "built_in_version": builtin_version(),
        "packs": [
            {
                "backend": p.backend,
                "version": p.version,
                "origin": p.origin,
                "folder": str(p.path),
                "usable_here": not _fits_this_copy(p, builtin_version()),
            }
            for p in installed()
        ],
    }
