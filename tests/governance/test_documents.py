"""The documents keep up with the code: every test is in the test matrix, every organisation action
is in the manual, and every link between the documents leads somewhere."""

import re
import subprocess
from pathlib import Path

import pytest

from eli_legal.governance.registers import load_register

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(not (ROOT / ".git").exists(), reason="needs the source checkout")


def _tracked(pattern: str) -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", pattern],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [f for f in out.splitlines() if (ROOT / f).is_file()]


def test_every_test_file_is_in_the_test_matrix():
    matrix = (ROOT / "docs/2_requirements/03_test_matrix.md").read_text(encoding="utf-8")
    missing = [f for f in _tracked("tests/**/test_*.py") if f"`{f}`" not in matrix]
    assert not missing, missing
    named = re.findall(r"`(tests/[\w/]+\.py)`", matrix)
    assert not [f for f in named if not (ROOT / f).is_file()]


def test_every_organisation_action_is_in_the_manual():
    manual = (ROOT / "docs/6_manuals/13_compliance_and_routine_checks.md").read_text(
        encoding="utf-8"
    )
    actions = [row["action_id"] for row in load_register("actions")]
    assert actions and not [a for a in actions if f"| {a} |" not in manual]


def test_every_link_between_the_documents_leads_somewhere():
    broken = []
    for name in _tracked("*.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            path = target.split("#")[0]
            if path and "://" not in path and not path.startswith("mailto:"):
                if not ((ROOT / name).parent / path).exists():
                    broken.append(f"{name}: {target}")
    assert not broken, broken
