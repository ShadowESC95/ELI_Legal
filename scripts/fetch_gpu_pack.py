#!/usr/bin/env python3
"""llama.cpp for Python as ELI Legal is built, tested and installed with it.

It is the engine ELI v3 uses: one file for each kind of computer, which runs on any processor of
that kind and on any maker's graphics card. ``packaging/gpu_packs.json`` names its version and the
checksum of each file. It is fetched when an installer is built, or by the source installers; an
installed ELI Legal makes no connection for it.

    fetch_gpu_pack.py --version     print the version for this computer
    fetch_gpu_pack.py               fetch this computer's file into packaging/gpu-packs
    fetch_gpu_pack.py --install     and install it into the Python that runs this. On a kind of
                                    computer there is no file for, llama.cpp is compiled here.
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = json.loads((ROOT / "packaging" / "gpu_packs.json").read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _has_glibc(oldest: str) -> bool:
    name, version = platform.libc_ver()
    numbers = [int(n) for n in version.split(".") if n.isdigit()]
    return name == "glibc" and numbers >= [int(n) for n in oldest.split(".")]


def fetched(engine: dict[str, str]) -> Path | None:
    """The file, under the name pip takes (the maker it is for is not part of a wheel's name)."""
    dest = ROOT / "packaging" / "gpu-packs" / engine["file"].split("-", 1)[1]
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not (dest.is_file() and _sha256(dest) == engine["sha256"]):
        url = f"{PACKS['source']}/{engine['file']}"
        print(f"fetching {url}", flush=True)
        urllib.request.urlretrieve(url, dest)  # noqa: S310 - a fixed https address
    found = _sha256(dest)
    if found != engine["sha256"]:
        dest.unlink()
        print(f"{engine['file']}: checksum {found} is not the one expected", file=sys.stderr)
        return None
    print(f"{dest.relative_to(ROOT)}: checksum as expected", flush=True)
    return dest


def main(argv: list[str]) -> int:
    machine = platform.machine().lower()
    engine = PACKS["engines"].get(f"{platform.system().lower()}-{machine}")
    if engine and "glibc" in engine and not _has_glibc(engine["glibc"]):
        engine = None
    if argv[:1] == ["--version"]:
        print(PACKS["llama_cpp_python"] if engine else PACKS["elsewhere"])
        return 0
    pip = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check"]
    if engine is None:
        print(f"there is no ready-made llama.cpp for {platform.system()} on {machine}")
        if argv[:1] != ["--install"]:
            return 0
        lock = ["-c", str(ROOT / "requirements.lock.txt")]
        return subprocess.call([*pip, *lock, f"llama-cpp-python=={PACKS['elsewhere']}"])  # noqa: S603
    try:
        wheel = fetched(engine)
    except OSError as exc:
        print(f"{engine['file']} could not be fetched: {exc}", file=sys.stderr)
        return 1
    if wheel is None:
        return 1
    if argv[:1] != ["--install"]:
        return 0
    # what it imports from Python is pinned in the lock and installed as eli-legal[packs]
    return subprocess.call([*pip, "--no-deps", "--force-reinstall", str(wheel)])  # noqa: S603


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
