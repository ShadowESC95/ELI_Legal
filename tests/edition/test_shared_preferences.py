"""ELI Legal gives ELI v3 its own working preferences only when ELI v3 opens it and the person has
switched it on: never anything about a person, matter, client or case, and nothing on its own."""

from __future__ import annotations

import sys
import types

import pytest

from eli_legal.adapters.eli_v3 import preferences
from eli_legal.settings import Settings


@pytest.fixture()
def host(monkeypatch):
    given: list[tuple] = []
    store = types.ModuleType("eli.bundles.shared_memory")
    store.share = lambda *a, **k: given.append((a, k)) or 1  # type: ignore[attr-defined]
    for name in ("eli", "eli.bundles"):
        monkeypatch.setitem(sys.modules, name, sys.modules.get(name) or types.ModuleType(name))
    monkeypatch.setitem(sys.modules, "eli.bundles.shared_memory", store)
    return given


def test_hosted_and_switched_on_it_gives_only_the_working_preferences(host):
    settings = Settings(
        mode="eli_v3", share_preferences_with_eli_v3=True, default_jurisdiction="IE"
    )
    assert preferences.share(settings)
    ((args, kwargs),) = host
    assert args[:3] == ("legal", "preferences", "ELI Legal working preferences")
    assert "Default jurisdiction: IE" in args[3] and kwargs == {
        "kind": "kept",
        "key": preferences.KEY,
    }
    assert "refs" not in kwargs, "no paths and no references"


def test_off_unless_switched_on_and_never_on_its_own(host):
    assert not preferences.share(Settings(mode="eli_v3"))
    assert not preferences.share(Settings(mode="standalone", share_preferences_with_eli_v3=True))
    assert host == []
