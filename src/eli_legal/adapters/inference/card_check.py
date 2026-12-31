"""Whether a graphics card gives the answers the processor gives.

A card can load a model, take every layer and write nonsense, or end the program at its first
word. No list of cards is ever complete, so the card is asked: a model of about a megabyte,
quantised the way chat models are, runs on the processor and on each card. An answer may differ
from the processor's by less than the quantising itself changed it. ``gpu_runtime`` runs this in
a process of its own, since a card that ends the program ends that one.
"""

from __future__ import annotations

import ctypes
import os
import platform
import struct
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_CONTEXT, _READ, _WRITTEN = 256, 96, 8
_GPU, _INTEGRATED = 1, 2


class _Device(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("description", ctypes.c_char_p),
        ("memory_free", ctypes.c_size_t),
        ("memory_total", ctypes.c_size_t),
        ("type", ctypes.c_int),
        ("device_id", ctypes.c_char_p),
        ("caps", ctypes.c_bool * 6),
    ]


@dataclass(frozen=True, slots=True)
class Answer:
    card: str
    right: bool
    alike: float  # 1 the processor's answers, 0 unrelated, -1 no numbers at all


def cards(module: Any) -> list[str]:
    """The cards llama.cpp places a model on, in its order: the separate ones, the integrated ones
    only where there is no separate one, and a card two backends both see once."""
    lib = module.llama_cpp._lib
    lib_dir = Path(module.__file__).resolve().parent / "lib"

    def function(name: str, library: str, returns: Any, *takes: Any) -> Any:
        try:
            found = lib[name]
        except AttributeError:  # Windows: a DLL exports only its own functions
            found = ctypes.CDLL(str(lib_dir / f"{library}.dll"))[name]
        found.restype, found.argtypes = returns, list(takes)
        return found

    count = function("ggml_backend_dev_count", "ggml", ctypes.c_size_t)
    get = function("ggml_backend_dev_get", "ggml", ctypes.c_void_p, ctypes.c_size_t)
    describe = function(
        "ggml_backend_dev_get_props",
        "ggml-base",
        None,
        ctypes.c_void_p,
        ctypes.POINTER(_Device),
    )
    seen: list[_Device] = []
    for i in range(int(count())):
        device = _Device()
        describe(get(i), ctypes.byref(device))
        same = device.device_id and any(device.device_id == d.device_id for d in seen)
        if device.type in (_GPU, _INTEGRATED) and not same:
            seen.append(device)
    used = [d for d in seen if d.type == _GPU] or seen
    return [
        f"{(d.name or b'').decode('utf-8', 'replace')} "
        f"{(d.description or b'').decode('utf-8', 'replace')}".strip()
        for d in used
    ]


def _text(s: str) -> bytes:
    raw = s.encode("utf-8")
    return struct.pack("<Q", len(raw)) + raw


def _value(v: Any) -> bytes:
    if isinstance(v, str):
        return struct.pack("<I", 8) + _text(v)
    if isinstance(v, float):
        return struct.pack("<If", 6, v)
    if isinstance(v, int):
        return struct.pack("<II", 4, v)
    if isinstance(v[0], str):
        return struct.pack("<IIQ", 9, 8, len(v)) + b"".join(map(_text, v))
    kind, form = (6, "<f") if isinstance(v[0], float) else (5, "<i")
    return struct.pack("<IIQ", 9, kind, len(v)) + b"".join(struct.pack(form, x) for x in v)


def _small_model(path: Path) -> Path:
    """A llama over the 256 bytes, its weights fixed random numbers."""
    import numpy as np

    width, layers, heads, kv_heads, aligned = 256, 2, 8, 4, 32
    tokens = ["<unk>", "<s>", "</s>"] + [f"<0x{b:02X}>" for b in range(256)]
    meta: dict[str, Any] = {
        "general.architecture": "llama",
        "general.name": path.stem,
        "general.alignment": aligned,
        "llama.context_length": 2048,
        "llama.embedding_length": width,
        "llama.block_count": layers,
        "llama.feed_forward_length": 2 * width,
        "llama.attention.head_count": heads,
        "llama.attention.head_count_kv": kv_heads,
        "llama.rope.dimension_count": width // heads,
        "llama.attention.layer_norm_rms_epsilon": 1e-5,
        "tokenizer.ggml.model": "llama",
        "tokenizer.ggml.tokens": tokens,
        "tokenizer.ggml.scores": [0.0] * len(tokens),
        "tokenizer.ggml.token_type": [2, 3, 3] + [6] * 256,
        "tokenizer.ggml.bos_token_id": 1,
        "tokenizer.ggml.eos_token_id": 2,
        "tokenizer.ggml.unknown_token_id": 0,
    }
    vocabulary, wide, narrow = len(tokens), 2 * width, width * kv_heads // heads
    shapes: dict[str, tuple[int, ...]] = {
        "token_embd.weight": (vocabulary, width),
        "output_norm.weight": (width,),
        "output.weight": (vocabulary, width),
    }
    for n in range(layers):
        shapes |= {
            f"blk.{n}.attn_norm.weight": (width,),
            f"blk.{n}.ffn_norm.weight": (width,),
            f"blk.{n}.attn_q.weight": (width, width),
            f"blk.{n}.attn_k.weight": (narrow, width),
            f"blk.{n}.attn_v.weight": (narrow, width),
            f"blk.{n}.attn_output.weight": (width, width),
            f"blk.{n}.ffn_gate.weight": (wide, width),
            f"blk.{n}.ffn_up.weight": (wide, width),
            f"blk.{n}.ffn_down.weight": (width, wide),
        }
    random = np.random.default_rng(1)
    head = [b"GGUF", struct.pack("<IQQ", 3, len(shapes), len(meta))]
    head += [_text(k) + _value(v) for k, v in meta.items()]
    body, at = [], 0
    for name, shape in shapes.items():
        spread = 1.0 if "embd" in name else 0.08
        held = np.ones(shape) if len(shape) == 1 else random.normal(0, spread, shape)
        raw = held.astype("<f4").tobytes()
        raw += b"\0" * (-len(raw) % aligned)
        head.append(
            _text(name) + struct.pack(f"<I{len(shape)}QIQ", len(shape), *reversed(shape), 0, at)
        )
        body.append(raw)
        at += len(raw)
    start = b"".join(head)
    path.write_bytes(start + b"\0" * (-len(start) % aligned) + b"".join(body))
    return path


def _answers(module: Any, model: Path, card: int | None) -> Any:
    """What the model says after each word: a text read as one batch, then word by word."""
    import numpy as np

    where: dict[str, Any] = (
        {"n_gpu_layers": 0, "offload_kqv": False, "op_offload": False}
        if card is None
        else {
            "n_gpu_layers": -1,
            "main_gpu": card,
            "split_mode": module.LLAMA_SPLIT_MODE_NONE,
        }
    )
    llm = module.Llama(
        model_path=str(model),
        n_ctx=_CONTEXT,
        n_batch=_READ,
        logits_all=True,
        verbose=False,
        **where,
    )
    said = [int(t) for t in np.random.default_rng(2).integers(3, 259, _READ + _WRITTEN)]
    llm.eval(said[:_READ])
    for token in said[_READ:]:
        llm.eval([token])
    got = np.array(llm._scores[: len(said)], dtype="f8")
    llm.close()
    return got


def _alike(a: Any, b: Any) -> float:
    """The least alike pair of two runs' answers."""
    import numpy as np

    if a.shape != b.shape or not (np.isfinite(a).all() and np.isfinite(b).all()):
        return -1.0
    a, b = a - a.mean(1, keepdims=True), b - b.mean(1, keepdims=True)
    size = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    return float(((a * b).sum(1) / np.where(size == 0, 1, size)).min())


def ask(module: Any, found: list[str]) -> list[Answer]:
    """Each card's answers beside the processor's."""
    with tempfile.TemporaryDirectory(prefix="eli-card-") as folder:
        plain, small = _small_model(Path(folder) / "plain.gguf"), Path(folder) / "small.gguf"
        how = module.llama_model_quantize_default_params()
        how.ftype, how.nthread = module.LLAMA_FTYPE_MOSTLY_Q4_K_M, 1
        if module.llama_model_quantize(str(plain).encode(), str(small).encode(), ctypes.byref(how)):
            raise RuntimeError("llama.cpp could not quantise the test model")
        right = _answers(module, small, None)
        least = _alike(_answers(module, plain, None), right)
        out = []
        for i, card in enumerate(found):
            try:
                near = _alike(right, _answers(module, small, i))
            except RuntimeError as exc:
                if "llama_decode" not in str(exc):
                    raise
                near = -1.0
            out.append(Answer(card, near > least, near))
        return out


def drivers() -> str:
    """The graphics drivers here, so a card is asked again under another one: by the driver's own
    files, on Windows by its registry, on a Mac by the system's version."""
    said = [platform.version()]
    if sys.platform == "win32":
        import winreg

        displays = (
            r"SYSTEM\CurrentControlSet\Control\Class"
            r"\{4d36e968-e325-11ce-bfc1-08002be10318}"
        )
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, displays) as display:
                for i in range(winreg.QueryInfoKey(display)[0]):
                    try:
                        with winreg.OpenKey(display, winreg.EnumKey(display, i)) as card:
                            said.append(str(winreg.QueryValueEx(card, "DriverVersion")[0]))
                    except OSError:
                        continue
        except OSError:
            pass
    nvidia = Path("/proc/driver/nvidia/version")
    for file in (nvidia, *sorted(Path("/usr/share/vulkan/icd.d").glob("*.json"))):
        try:
            stamp = "" if file is nvidia else str(os.stat(file).st_mtime_ns)
            said.append(file.read_text(encoding="utf-8", errors="replace") + stamp)
        except OSError:
            continue
    return "|".join(said)
