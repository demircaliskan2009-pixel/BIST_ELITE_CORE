---
name: crypto-core-token-efficient-loop
description: Compact execution checklist for crypto_core implementation, consolidated-repair and recovery writer loops in BIST_ELITE_CORE - section 24 references, validation ladder and report shape without weakening gates.
---

# Crypto Core Token-Efficient Loop

Authority: `AGENTS.md` and `docs/crypto_core/agent_workflow.md` section 24, which owns every decision this checklist
mentions (section 24.1). The checklist decides nothing. Token saving never outranks correctness, and no gate is
skipped to save tokens. Operate under `CRYPTO_CORE_DOMAIN_OPERATING_PROFILE` (section 24.2).

## Loop

1. Intake the controller's serious prompt (§24.6). Do not repeat broad GitHub discovery the controller already
   proved. A prompt whose dispatch basis (§24.3 `DISPATCH`, §24.7 `COMMON_AUDITOR_ROUTE_ADMISSION`) is missing,
   superseded or contradicted returns to the controller before mutation (§24.8 D1).
2. First output: the §24.12 runtime block from the running session's own evidence (`CLAUDE.md` says where to find it
   on Claude hosts). Any mandatory field you cannot fill stops here.
3. Prove the local base, head, tree, branch and clean status against the controller's snapshot — or, for a recovery
   execution, the named checkpoint (§24.8 `WRITER_RECOVERY`).
4. Read the named set; use symbol search before full files; build one source surface map.
5. Close the whole boundary inside the allowed files (§24.8); a repair is the one consolidated repair of the complete
   inventory (§24.8).
6. Validate one command at a time: scoped Ruff/format, targeted tests, the logged full suite when code changed,
   `git diff --check`, exact changed-file proof; Markdown-only stages use the §24.5 ladder.
7. Publish only what the action grant names (scoped `git add`, commit, normal push, the one PR); never duplicate a
   completed publication step (§24.8). Hand off the exact head; mutation ends there and CI polling is the controller's
   (§24.5).
8. On any interruption or platform restriction: stop, report the checkpoint and the safely available state as
   `INCOMPLETE`, and leave the disposition to the controller (§24.8 `STAGE_DISPOSITION`).
9. End with `AGENT_OS_HANDOFF_V1` (§24.6), including the setup fields, the `EXECUTION_ACCOUNTING` line,
   `SELF_AUDIT_ONLY_NOT_INDEPENDENT` and exactly one next safe action.

## Reminders

- Roles and prohibitions: §24.3 (a Claude session never audits). Lifecycle and budget: §24.8. Runtime and effort:
  §24.12. Claim minimization: §24.13.
- Subagents default 0; one mutating agent; one deterministic gate run per unchanged head; deliver exactly the
  authorized boundary — report and stop instead of widening.
- External/current facts route to controller-orchestrated Deep Research (§24.9), never local web research.
