# BRA entry point

Read [the portable instructions](bioinformatics-research-assistant/AGENTS.md), then [the router](bioinformatics-research-assistant/skills/bioinformatics-research-assistant/SKILL.md). Any agent with file access can use them. For JSON discovery run `python3 bioinformatics-research-assistant/tools/bra.py describe`. For repository maintenance also read CLAUDE.md sections 3 and 4. Neither native plugin is required for the command line.

## Editing BRA itself

**Agent attribution (author directive 2026-12-17).** Every agent that edits BRA marks itself, so the history
shows who made each change. This applies to Claude, Codex, Gemini and any other agent, and to the author.
- Every commit message ends with two trailers: `Agent: <tool>` (Claude Code, Codex CLI, Gemini (Antigravity),
  human, ...) and `Model: <model id as the tool reports it>`. If the host forbids writing the model id, write
  `Model: unrecorded (<reason>)`. Other trailers (Co-Authored-By) may follow.
- Enforced by `.githooks/commit-msg`; enable it once in every clone: `git config core.hooksPath .githooks`.
  `python3 bioinformatics-research-assistant/tools/check_agent_trailers.py` checks every commit since the
  rule started; the test suite runs it. A commit without the trailers is amended before it is pushed.
- A review, plan or report written into `docs/` names its agent and model in its first lines.
- A session that edits BRA without committing says so in its final message, naming the files it changed.
