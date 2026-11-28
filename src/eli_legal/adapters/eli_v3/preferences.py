"""What ELI Legal may give ELI v3 to know, when ELI v3 opens it and the person has switched it on:
this installation's own working preferences, the default jurisdiction and the language of the
documents it reads. Nothing about a person, a matter, a client or a case: those stay in ELI Legal's
own encrypted stores, kept for their legal periods (GDPR Art. 5(1)(b) and (c); the AI Act's logs
and ISO/IEC 42001's records stay with the system they record).

ELI Legal on its own never connects anywhere for this. Hosted, it is one call inside ELI v3's own
process, into ELI Legal's own database there (ELI v3: eli/bundles/shared_memory.py), which refuses
anything from ELI Legal but preferences, and which the person can read and forget in ELI v3.
"""

from __future__ import annotations

from eli_legal.adapters.eli_v3.compat import EliV3Unavailable, import_attr
from eli_legal.settings import Settings

KEY = "legal:working-preferences"


def text(settings: Settings) -> str:
    return (
        f"Default jurisdiction: {settings.default_jurisdiction}. "
        f"Language of the documents it reads: {settings.ocr_language}."
    )


def share(settings: Settings) -> bool:
    """Give ELI v3 the working preferences, if hosted by it and switched on. Whether it was done."""
    if settings.mode != "eli_v3" or not settings.share_preferences_with_eli_v3:
        return False
    try:
        give = import_attr("eli.bundles.shared_memory", "share")
        give(
            "legal",
            "preferences",
            "ELI Legal working preferences",
            text(settings),
            kind="kept",
            key=KEY,
        )
    except (EliV3Unavailable, PermissionError, ValueError):
        return False  # an ELI v3 without the shared store, or one that refuses: ELI Legal goes on
    return True
