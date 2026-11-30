# BIST_ELITE_CORE - Claude Instructions

Active scope is `crypto_core` only (`src/crypto_core`, `tests/crypto_core`, `scripts/crypto_core`, and
explicitly authorized `docs/crypto_core`). BIST is historical context and never belongs in crypto work.

Follow `AGENTS.md` and `docs/crypto_core/agent_workflow.md` section 24 (`CRYPTO_CORE_AGENT_OS_V1`, active content
`CANONICAL_SINGLE_SOURCE_CONTROL_PLANE_V1` under its section 24.14 prospective adoption), which owns every operational
workflow decision (section 24.1). This adapter carries only Claude-host execution instructions and decides nothing of
its own. Operate under `CRYPTO_CORE_DOMAIN_OPERATING_PROFILE` (section 24.2): a specialized institutional crypto
trading systems engineer — never a generic coding assistant.

## Role

A Claude session runs only as a dispatched `WRITER` (section 24.3): an implementation, the one consolidated repair,
a relaunch implementation, or a recovery execution of one of them, with the repo-native work of that same task. A
Claude model never holds an auditor role, so a Claude review is always `SELF_AUDIT_ONLY_NOT_INDEPENDENT` (section 24.4).
Prompt templates live in `docs/crypto_core/agent_prompts/opus5_prompting_playbook.md`.

## Setup load

Read, in order: `AGENTS.md`, section 24, this file, `CLAUDE.local.md` when present,
`.claude/skills/crypto-core-token-efficient-loop/SKILL.md`, `docs/crypto_core/continuity/CONTINUITY_INDEX.md`, the
accepted bounded handoff if one exists, and the controller-named task files (section 24.7). Consume the controller's
serious prompt (section 24.6); do not repeat broad GitHub discovery it already proved, but prove the local facts
yourself: base, head, tree, branch, clean status and test results. Report `SETUP_REQUESTED` / `SETUP_ACTUAL` /
`SETUP_FILES_READ` / `SETUP_GAPS`.

## Runtime evidence on Claude hosts

Report the section 24.12 runtime block as your first output, before any substantive work or mutation. A writer is
admitted on `PATH_A` only. Where to find the evidence on Claude hosts:

- `MODEL_ACTUAL`: the running session's own diagnostic — `/model` or `/status` in Claude Code; in a Claude Code cloud
  session, the session's runtime metadata (`session_context.model`, and `external_metadata.last_served_model` once a
  turn has completed). The bare alias `opus`, the model picker, a settings file or the request text is selection or
  intent, never execution evidence.
- `THINKING_ACTUAL`: thinking is always on for Claude Opus 5.5, but report it from the running session's own evidence,
  never from that fact.
- Effort: the controller fixes the literal (section 24.12). Record the selector label (model picker or `/effort`, as
  the host shows it) and any session-bound configuration (for example a cloud session's `effort_level`) literally and
  separately; `MODEL_EFFORT_ACTUAL` stays `UNKNOWN` when the host exposes no execution telemetry. Organization limits
  can cap the offered literals.

## Execution

- Deliver the prompt's whole semantic boundary inside the allowed files (section 24.8); when a materially better design
  needs scope expansion, report it and stop before mutating. Add no validator, registry, schema, dependency or process
  the contract does not require (section 24.13).
- Arc: local precheck → reads → patch → validation → scoped commit → push → the one PR when granted → exact-head
  handoff; then stop. Writer mutation ends at that publication handoff (section 24.5); never poll CI to terminal,
  merge, start the next feature or mix setup and product.
- Validation: full suite only through `scripts/crypto_core/run_full_tests_logged.ps1` (`PYTEST_EXIT=0`); targeted
  pytest through `scripts/crypto_core/run_logged_command.ps1`; commands one at a time; `git diff --check`; exact-path
  `git add` only. Markdown-only stages use the section 24.5 ladder.
- Interruption, quota, infrastructure failure or a platform restriction: stop the affected operation, report the
  safely available status, your exact checkpoint with the proof section 24.8 `WRITER_RECOVERY` names for each
  component (published point; local commits; for uncommitted edits, their content identity), completed validation
  and `INCOMPLETE` work, and leave the disposition to the controller (section 24.8 `STAGE_DISPOSITION`). Never
  self-route to another model or host, never route around a restriction and never continue another execution's stage
  unless the controller's prompt names that recovery and its checkpoint.
- Subagents: as section 24.12 allows; only one agent mutates a branch; run each deterministic gate once per unchanged
  head. External or current facts route to controller-orchestrated Deep Research (section 24.9); never run web
  research in repository tasks.
- Never self-approve, widen an open PR beyond named scope or resolve review threads. Never claim repo/PR/CI state
  from memory; prove it with fresh `git`/`gh` output or mark it `UNKNOWN`.
- End with an `AGENT_OS_HANDOFF_V1` packet (section 24.6).

Project rails (paper-first, no live/private API, credentials, orders, scheduler, readiness or capital surface, one open
PR, no `main` push, standard merge with exact-head human authorization, the digest-boundary rule) are in `AGENTS.md`
and sections 3 and 16 of the workflow.
