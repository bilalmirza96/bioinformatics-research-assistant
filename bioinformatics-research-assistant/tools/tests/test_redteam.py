"""Tests for the advisory red team: packet, capture hook, guard rules G5-G6, status warnings, R12, responses."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from test_bra import G, PLUGIN, make_project, run_guard, transcript

import bra_audit  # noqa: E402
import bra_redteam as RT  # noqa: E402

CAPTURE = PLUGIN / "hooks" / "bra_review_capture.py"
AGENT = "bioinformatics-research-assistant:bra-red-team"
REPORT = "Reports/analysis_report_x_2026-12-17.md"
HEADLINE = """# Report

## Headline review

| Item | Value |
|---|---|
| Finding | state A rises |
| Effect (95% CI) | 1.2 (0.4 to 2.0) |

## Limitations

Prose that can change.
"""


def project(tmp_path: Path) -> Path:
    root = make_project(tmp_path)
    (root / "scripts").mkdir(exist_ok=True)
    (root / "scripts/01_de.py").write_text("print('de')\n")
    (root / "results").mkdir(exist_ok=True)
    (root / "results/de.csv").write_text("gene,log2FoldChange\nA,1.0\n")
    (root / "results/big.h5ad").write_bytes(b"matrix")
    (root / "bra/runs").mkdir(parents=True, exist_ok=True)
    (root / "bra/runs/r1.json").write_text(json.dumps(
        {"id": "r1", "script": "scripts/01_de.py", "status": "success", "exit_status": 0,
         "outputs": [{"path": "results/de.csv", "sha256": "x"}, {"path": "results/big.h5ad", "sha256": "y"}]}))
    (root / "Reports").mkdir(exist_ok=True)
    (root / REPORT).write_text(HEADLINE)
    return root


def review_payload(packet: Path, findings: list, tmp_path: Path, mode: str = "results") -> dict:
    block = json.dumps({"mode": mode, "packet": str(packet), "summary": "s", "findings": findings})
    return {"agent_type": AGENT, "agent_id": "a1", "session_id": "s1",
            "agent_transcript_path": transcript(tmp_path, "hi"),
            "last_assistant_message": f"Summary.\n\n```json\n{block}\n```"}


def capture(payload: dict) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-S", str(CAPTURE)], input=json.dumps(payload),
                          capture_output=True, text=True)


SERIOUS = [{"id": "RT1", "lens": 0, "severity": "HIGH", "where": "scripts/01_de.py:1", "issue": "cells as replicates",
            "evidence": "e", "fix": "pseudobulk"}]


# ------------------------------------------------------------------------------------------- packet
def test_packet_keeps_text_and_drops_matrices_raw_and_controlled(tmp_path):
    root = project(tmp_path)
    intake = json.loads((root / "bra/intake.json").read_text())
    intake["controlled_paths"] = ["results/controlled"]
    (root / "bra/intake.json").write_text(json.dumps(intake))
    (root / "results/controlled").mkdir()
    (root / "results/controlled/t.csv").write_text("a\n1\n")
    rec = json.loads((root / "bra/runs/r1.json").read_text())
    rec["outputs"].append({"path": "results/controlled/t.csv", "sha256": "z"})
    (root / "bra/runs/r1.json").write_text(json.dumps(rec))
    dest = RT.packet(root, "results", REPORT)
    m = json.loads((dest / "manifest.json").read_text())
    assert (dest / "results/de.csv").is_file() and (dest / "scripts/01_de.py").is_file()
    assert (dest / REPORT).is_file() and (dest / "audit.json").is_file()
    assert not (dest / "results/big.h5ad").exists() and not (dest / "results/controlled/t.csv").exists()
    assert not (dest / "data").exists()
    reasons = {s["path"]: s["reason"] for s in m["skipped"]}
    assert reasons["results/big.h5ad"].startswith("cell-") and reasons["results/controlled/t.csv"] == "controlled access"
    assert m["headline_tables"] and m["evidence_sha256"]


def test_design_packet_needs_no_report(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "design", None)
    assert (dest / "bra/design.json").is_file() and not (dest / "bra/runs").exists()


def test_prose_edit_keeps_review_current_but_headline_or_output_change_makes_it_stale(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "results", REPORT)
    assert capture(review_payload(dest, [], tmp_path)).returncode == 0
    assert RT.status(root, REPORT)["modes"]["results"]["state"] == "current"
    (root / REPORT).write_text(HEADLINE.replace("Prose that can change.", "Edited prose."))
    assert RT.status(root, REPORT)["modes"]["results"]["state"] == "current"
    (root / REPORT).write_text(HEADLINE.replace("1.2 (0.4 to 2.0)", "1.5 (0.4 to 2.0)"))
    assert RT.status(root, REPORT)["modes"]["results"]["state"] == "stale"
    (root / REPORT).write_text(HEADLINE)
    (root / "results/de.csv").write_text("gene,log2FoldChange\nA,2.0\n")  # upstream output, report unchanged
    st = RT.status(root, REPORT)
    assert st["modes"]["results"]["state"] == "stale" and any("stale" in w for w in st["warnings"])


# ------------------------------------------------------------------------------------------- capture hook
def test_capture_saves_review_with_provenance_and_manifest_hash(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "results", REPORT)
    r = capture(review_payload(dest, SERIOUS, tmp_path))
    assert r.returncode == 0 and "saved" in r.stderr
    (path, saved), = RT.reviews(root, "results")
    manifest = json.loads((dest / "manifest.json").read_text())
    assert saved["evidence_sha256"] == manifest["evidence_sha256"]
    assert saved["findings"][0]["id"] == "RT1"
    assert saved["provenance"]["agent_type"] == AGENT and saved["provenance"]["transcript_sha256"]
    log = (root / "bra/red-team/provenance.log").read_text().splitlines()
    assert json.loads(log[-1])["file"] == path.relative_to(root).as_posix()


def test_capture_ignores_other_agents_and_bad_packets(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "results", REPORT)
    other = dict(review_payload(dest, SERIOUS, tmp_path), agent_type="general-purpose")
    assert capture(other).returncode == 0 and not RT.reviews(root, "results")
    bad = review_payload(tmp_path, SERIOUS, tmp_path)  # not a packet folder
    r = capture(bad)
    assert r.returncode == 0 and not RT.reviews(root, "results")


def test_capture_reads_handback_from_transcript(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "results", REPORT)
    block = json.dumps({"mode": "results", "packet": str(dest), "findings": []})
    t = tmp_path / "agent.jsonl"
    t.write_text(json.dumps({"message": {"role": "assistant", "content": [
        {"type": "tool_use", "name": "SubagentHandback", "input": {"message": f"```json\n{block}\n```"}}]}}) + "\n")
    payload = {"agent_type": "bra-red-team", "agent_transcript_path": str(t), "last_assistant_message": "done"}
    assert capture(payload).returncode == 0
    assert len(RT.reviews(root, "results")) == 1


# ------------------------------------------------------------------------------------------- status, R12, audit
def test_status_warns_and_never_blocks(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "Reports").mkdir(exist_ok=True)
    (root / REPORT).write_text(HEADLINE)
    st = RT.status(root, REPORT)
    assert st["advisory"] and any("no red-team review" in w for w in st["warnings"])
    F = G.Findings()
    G.check_red_team(F, root, root / REPORT)
    assert not F.hard and any(w.startswith("R12") for w in F.warn)
    result = bra_audit.audit(root, (), REPORT)
    assert any(w.startswith("red-team:") for w in result["warnings"])
    assert not any("red-team" in b for b in result["blockers"])


def test_open_serious_findings_warn_until_author_responds(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "results", REPORT)
    capture(review_payload(dest, SERIOUS, tmp_path))
    st = RT.status(root, REPORT)
    assert st["modes"]["results"]["open_serious"] == ["RT1"]
    RT.respond(root, "results", "RT1", "Keep it, I will add the pseudobulk check later")
    assert RT.status(root, REPORT)["modes"]["results"]["open_serious"] == []
    (path, saved), = RT.reviews(root, "results")
    assert saved["findings"] == SERIOUS  # findings are never edited


def test_respond_refuses_unknown_finding_and_empty_quote(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "results", REPORT)
    capture(review_payload(dest, SERIOUS, tmp_path))
    for finding, quote in (("RT9", "ok"), ("RT1", "  ")):
        try:
            RT.respond(root, "results", finding, quote)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass


# ------------------------------------------------------------------------------------------- guard
def test_guard_red_team_reads_only_its_packet(tmp_path):
    root = project(tmp_path)
    dest = RT.packet(root, "results", REPORT)
    ok = run_guard("read", {"agent_type": AGENT, "cwd": str(root),
                            "tool_input": {"file_path": str(dest / "manifest.json")}})
    assert ok.returncode == 0
    for ti in ({"file_path": str(root / "results/big.h5ad")}, {"path": str(root)}, {"pattern": "x"},
               {"file_path": str(dest / ".." / ".." / ".." / "intake.json")}):
        r = run_guard("read", {"agent_type": AGENT, "cwd": str(root), "tool_input": ti})
        assert r.returncode == 2, ti
    assert run_guard("read", {"agent_type": "general-purpose", "cwd": str(root),
                              "tool_input": {"file_path": str(root / "results/big.h5ad")}}).returncode == 0


def test_guard_red_team_runs_no_bash_and_writes_nothing(tmp_path):
    root = project(tmp_path)
    assert run_guard("bash", {"agent_type": AGENT, "cwd": str(root), "tool_input": {"command": "ls"}}).returncode == 2
    assert run_guard("write", {"agent_type": AGENT, "cwd": str(root),
                               "tool_input": {"file_path": str(tmp_path / "x.txt")}}).returncode == 2


def test_guard_blocks_file_tool_writes_to_reviews_but_not_elsewhere(tmp_path):
    root = project(tmp_path)
    (root / "bra/red-team/results/reviews").mkdir(parents=True)
    r = run_guard("write", {"cwd": str(root),
                            "tool_input": {"file_path": str(root / "bra/red-team/results/reviews/x.json")}})
    assert r.returncode == 2 and "SubagentStop" in r.stderr
    assert run_guard("write", {"cwd": str(root),
                               "tool_input": {"file_path": str(root / "scripts/02.py")}}).returncode == 0


def test_guard_respond_needs_the_authors_words(tmp_path):
    root = project(tmp_path)
    said = "Keep it, I will add the pseudobulk check later"
    cmd = f'python3 bra.py red-team respond --root {root} --mode results --finding RT1 --quote "{said}"'
    yes = run_guard("bash", {"cwd": str(root), "transcript_path": transcript(tmp_path, said),
                             "tool_input": {"command": cmd}})
    assert yes.returncode == 0
    no = run_guard("bash", {"cwd": str(root), "transcript_path": transcript(tmp_path, "something else"),
                            "tool_input": {"command": cmd}})
    assert no.returncode == 2 and "author" in no.stderr


def test_agent_file_frontmatter():
    text = (PLUGIN / "agents/bra-red-team.md").read_text()
    head = text.split("---")[1]
    assert "name: bra-red-team" in head and "tools: Read, Glob, Grep" in head and "Bash" not in head
    assert "never blocks" in head


def test_r13_warns_when_a_disagree_is_hidden(tmp_path):
    root = project(tmp_path)
    (root / "Reports/crosscheck.json").write_text(json.dumps({"k": {"status": "DISAGREE", "reasons": ["x"]}}))
    text = HEADLINE.replace("| Effect (95% CI) |", "| Confidence | moderate - prespecified |\n| Effect (95% CI) |")
    F = G.Findings()
    G.check_crosscheck_disclosed(F, root, text)
    assert not F.hard and len([w for w in F.warn if w.startswith("R13")]) == 2
    F = G.Findings()
    G.check_crosscheck_disclosed(F, root, text.replace("moderate - prespecified", "low - second implementation "
                                                       "DISAGREE"))
    assert F.warn == []


def test_d15_second_implementation_warns_never_blocks(tmp_path):
    root = make_project(tmp_path)
    design = json.loads((root / "bra/design.json").read_text())
    hard_before = set(G.check_design(root).hard)
    assert any(w.startswith("D15") and "empty" in w for w in G.check_design(root).warn)
    design["second_implementation"] = [{"result": "DE post vs pre", "pair": "de_pydeseq2_deseq2"},
                                       {"result": "abundance", "pair": "no_such_pair"},
                                       {"result": "trajectory", "none_reason": "no twin implementation exists"},
                                       {"result": "score", "pair": "", "none_reason": ""}]
    (root / "bra/design.json").write_text(json.dumps(design))
    F = G.check_design(root)
    d15 = [w for w in F.warn if w.startswith("D15")]
    assert len(d15) == 2 and any("no_such_pair" in w for w in d15) and any("score" in w for w in d15)
    assert set(F.hard) == hard_before


def test_r10_warns_without_a_second_implementation_row(tmp_path):
    root = project(tmp_path)
    F = G.Findings()
    G.check_headline(F, root, HEADLINE)
    assert any("Second implementation" in w for w in F.warn)
    F = G.Findings()
    G.check_headline(F, root, HEADLINE.replace("| Effect (95% CI) |",
                                                "| Second implementation | PASS auroc_sklearn_proc |\n| Effect (95% CI) |"))
    assert not any("Second implementation" in w for w in F.warn)
