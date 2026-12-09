"""BRA-L005: the analyze engine states goals and done criteria, not role rituals or emphasis labels.

"Unhobbling agent harnesses" (claude.dev, 2026-12-08): per-step reviewers, scripted multi-pass
reasoning and labels such as MANDATORY add cost on current models without adding accuracy.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INTERNAL = ROOT / "skills" / "internal"
BOOSTER = re.compile(r"NON-NEGOTIABLE|\bHARD RULE\b|\bMANDATORY\b")
REMOVED_ROLES = re.compile(r"#### Step \d+: (PromptEngineer|PretendUser|SkillScorer|SkillReScorer|SkillReader|CodeReviewer|Tester)\b")


def _files():
    return [p for p in sorted(INTERNAL.rglob("*.md")) if "references" not in p.parts]


def test_files_found():
    assert _files()


def test_no_booster_labels():
    hits = [f"{p.relative_to(ROOT)}:{n}" for p in _files()
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if BOOSTER.search(line)]
    assert not hits, "State when the rule applies and why instead of an emphasis label: " + ", ".join(hits)


def test_engine_has_no_single_role_passes():
    text = (INTERNAL / "analyze" / "biomedagent-engine.md").read_text(encoding="utf-8")
    assert not REMOVED_ROLES.search(text)
    assert "Done when" in text and "Stage code is done when" in text
