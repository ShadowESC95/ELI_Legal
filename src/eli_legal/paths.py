"""Where things live, decided without reading any setting, so it can be used before settings load."""

from __future__ import annotations

import os
import re
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path


def user_data_dir() -> Path:
    """The per-user folder an installed copy keeps its data in."""
    if os.name == "nt":
        root = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(root) / "ELI Legal"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "ELI Legal"
    root = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(root) / "eli-legal"


def data_roots(app: str) -> list[Path]:
    """Where another application of that name keeps its per-user data on this system."""
    home = Path.home()
    if os.name == "nt":
        local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData" / "Local")
        return [local / app, local / app.lower()]
    if sys.platform == "darwin":
        return [home / "Library" / "Application Support" / app]
    data = Path(os.environ.get("XDG_DATA_HOME") or home / ".local" / "share")
    return [data / app, data / app.lower()]


_ELI = re.compile(r"eli_v(\d+)", re.I)


def is_eli(name: object) -> bool:
    """Whether a product or folder name is an ELI these add-ons work with: v3 or any after it."""
    found = _ELI.fullmatch(str(name or ""))
    return bool(found) and int(found.group(1)) >= 3  # type: ignore[union-attr]


def eli_folders() -> list[Path]:
    """The per-user folder of every such ELI on this machine, the newest first; v3's when there is none."""
    usual = data_roots("ELI_v3")
    there = [p for p in usual[0].parent.glob("*") if is_eli(p.name) and p.is_dir()]
    return sorted(there, key=lambda p: -int(p.name[5:])) or usual


def program_folders(system: str = sys.platform) -> tuple[str, ...]:
    """Where people's own programs are that an app's PATH lacks: a Mac app opened from the Finder
    has neither Homebrew's folders nor MacPorts' on it, as a terminal does."""
    return ("/opt/homebrew/bin", "/usr/local/bin", "/opt/local/bin") if system == "darwin" else ()


def find_program(name: str, folders: Sequence[str] | None = None) -> str | None:
    """The program of that name: on the PATH, or in ``folders`` (program_folders() unless given)."""
    more = program_folders() if folders is None else folders
    return shutil.which(name) or shutil.which(name, path=os.pathsep.join(more))


def home_dir() -> Path | None:
    """Where an installed copy keeps its databases, key and settings.

    ``ELI_LEGAL_HOME`` wins. An installed (frozen) build uses the per-user application data
    directory of the operating system. A source checkout returns None and keeps using the
    working directory, so a developer's data stays beside the code.
    """
    explicit = os.environ.get("ELI_LEGAL_HOME", "").strip()
    if explicit:
        return Path(explicit).expanduser()
    if getattr(sys, "frozen", False):
        return user_data_dir()
    return None


def installation() -> dict[str, str]:
    """Which ELI Legal this is and whose data it uses: an installed copy (the user's own data
    folder), a folder named by ELI_LEGAL_HOME, or a developer checkout (the ./data of the folder
    it was started in, which is not the installed copy's data)."""
    home = home_dir()
    if os.environ.get("ELI_LEGAL_HOME", "").strip():
        kind = "the folder ELI_LEGAL_HOME names"
    elif home is not None:
        kind = "installed copy"
    else:
        kind = "developer checkout"
    return {
        "kind": kind,
        "folder": str((home or Path(".")).resolve()),
        "installed_data": str(user_data_dir()),
    }


def serving_test_data_by_mistake() -> str:
    """Why serving from here would be a mistake, or "": a developer checkout serves the test
    data beside the code, while this account has an installed copy's data that its people use."""
    where = installation()
    installed = Path(where["installed_data"])
    if where["kind"] != "developer checkout" or not (installed / "data").is_dir():
        return ""
    return (
        f"this is a developer checkout of ELI Legal: it would serve the test data in "
        f"{where['folder']}, not your installed ELI Legal's data in {installed}, where your "
        "cases, accounts and passphrases are. Serve those instead: in the desktop application, "
        "Settings → System → Server; or the installed program with serve (the AppImage, "
        "eli-legal from the .deb or .run installer, eli-legal.exe on Windows). To serve this "
        "checkout's test data on purpose, add --dev-data."
    )


def runtime_dir() -> Path:
    """What this machine taught the program: measured model sizes, the graphics runtime in use.
    Nothing here is a record of a matter."""
    return (home_dir() or Path(".")) / "runtime"
