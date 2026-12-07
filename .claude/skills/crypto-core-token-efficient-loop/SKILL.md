---
name: crypto-core-token-efficient-loop
description: Compact execution checklist for crypto_core implementation and consolidated-repair loops in BIST_ELITE_CORE - kernel lifecycle, validation ladder, and report shape without weakening gates.
---

# Crypto Core Token-Efficient Loop

Authority: `AGENTS.md` and `docs/crypto_core/agent_workflow.md` section 24 (`CRYPTO_CORE_AGENT_OS_V1`,
active content `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the amendments its header lists). This
checklist is for a Claude writer session (the `PRIMARY_WRITER`, §24.3) and restates no authority. Token
saving is subordinate to correctness; no gate may be skipped to save tokens. Operate under
`CRYPTO_CORE_DOMAIN_OPERATING_PROFILE` (section 24.2).

## Loop

1. Intake the controller's serious prompt (`SERIOUS_PROMPT_COMPILER`, §24.6: task intent, semantic boundary,
   state pin, runtime proof, allowed files, invariants, blocker inventory, validation matrix, GitHub
   authorization, forbidden, stop conditions, handoff). Do NOT repeat broad GitHub discovery the controller
   already proved. After canonical adoption, `MODEL_RUNTIME_PROOF` carries the §24.7
   `COMMON_AUDITOR_ROUTE_ADMISSION` result; a missing basis, an unresolved state the stage requires, or a superseded
   or contradicted basis returns to the controller before mutation (a shared stage precondition, not the secondary
   route's gate G).
2. Runtime proof before mutation: the compact §24.12 runtime block, admitted on `PATH_A` only (`PATH_B` never
   admits a writer). Fail closed: `MODEL_ACTUAL` must be positively
   `claude-opus-5-5` and thinking positively `ENABLED` on execution evidence; `UNKNOWN`, a mismatch, disabled
   thinking, a known prohibited fallback, or selector/config/default/cache/request text alone →
   `STOP_WITH_PROOF`. Only effort may stay `UNKNOWN`. A recorded human selection attestation is sufficient
   selection evidence and is never re-demanded (§24.12 `HUMAN_SELECTION_ATTESTATION`); report the controller's
   literal effort selection (`HOST_SENSITIVE_EFFORT_POLICY`); a proven effort conflict follows
   `EFFORT_CONTRADICTION_POLICY`.
3. Run the writer preflight of the stage's kind (§24.5 `WRITER_PREFLIGHT_KINDS`: first start, authorized
   continuation, same-execution resume, repair or publication-handoff recovery): prove the local base, HEAD, tree,
   branch and clean status — or exactly the transferred or own recorded in-scope state that kind admits — and bind
   them to the controller's current PR snapshot, its pinned cumulative count and its publication authority. Unrelated dirt, a wrong head or branch, or an active or resumable predecessor stops before mutation.
   Environment preparation stays inside the verified workspace (§24.5 `SAFE_ENVIRONMENT_PREPARATION`).
4. Read the named set; use symbol search before full files; build one source surface map.
5. Close the whole semantic boundary as the largest safe semantic closure (§24.8) inside the allowed files,
   preserving paper-only, fail-closed and digest-boundary rules. A repair is a consolidated repair (one by default;
   a further one only under a human `ADDITIONAL_REPAIR_AND_REAUDIT` grant, §24.8): the complete audited P1/P2 set
   plus any confirmed `CI_GATE_BLOCKER` (§24.4), by root cause, in one change.
6. Validate one command at a time: scoped Ruff/format, targeted tests, logged full suite when code changed,
   `git diff --check`, exact changed-file proof. Cite full authoritative logs and keep wrapper and test-runner
   exits separate (§24.5 `VALIDATION_EVIDENCE_INTEGRITY`).
7. Publish with scoped `git add`, one commit and the publication the stage's kind admits: a first start creates the
   one draft PR (`gh pr create --draft --base main --head <topic-branch>`; ready-for-review needs its own grant); a
   continuation, a resume or a repair pushes to the existing draft PR, never a second PR, and a continuation with no
   draft creates one only under explicit publication authority. Hand the exact head to the controller for CI and review
   verification; mutation ends there and the writer does not poll CI to terminal (§24.5 `HANDOFF_OWNERSHIP`). On an
   interruption or platform restriction, stop and report safely available state as `INCOMPLETE` (§24.8).
8. End with an `AGENT_OS_HANDOFF_V1` handoff: runtime proof, setup fields (`SETUP_REQUESTED`/`SETUP_ACTUAL`/
   `SETUP_FILES_READ`/`SETUP_GAPS`), exact scope, validation, PR/CI/thread evidence, the controller-pinned actual
   cumulative meaningful-prompt count, `SELF_AUDIT_ONLY_NOT_INDEPENDENT`, and exactly one next safe action.

## Boundaries

- Roles (§24.3): the ChatGPT controller routes and owns accepted state (`CONTROLLER_READONLY_FIRST_POLICY`); this
  session is the writer only. Models, statuses, secondary routes and the eligible auditor routes come from the
  §24.3 matrix as the controller compiles them into the prompt; this checklist restates none. Work that needs no
  independence stays with the writer task or the controller and is never routed to an auditor route (§24.4
  `SOL_AUDIT_USAGE_EFFICIENCY_V1`). No superseded or retired model is a fallback.
- Lifecycle (§24.8): the fewest specialist executions under `EXECUTION_ACCOUNTING`; every execution counts, and the
  controller alone adjudicates continuation, recovery reserve, extensions and `FIXED_POINT_STOP`. P3 never blocks.
  No mutation of a rejected or frozen candidate, except an additional repair the controller admits under §24.8
  `ADDITIONAL_REPAIR_AND_REAUDIT` — a valid, current exact-candidate human grant plus an eligible classification —
  which resets no count, waives no finding and reaches only the named blocker inventory; a repeated root cause,
  inadequate architecture or unsafe continuation stays frozen or goes to `ROOT_CAUSE_ESCAPE`.
- No Claude writer session self-satisfies an independent or protected audit, and a writer session never becomes an
  audit session.
- `CONTROL_PLANE_CLAIM_MINIMIZATION` (§24.13): no new validator, registry, filesystem or host-discovery
  layer, schema, dependency or process the declared contract does not require.
- Subagents default 0 (max 2 read-only, genuinely independent substantial tracks only). Run each
  deterministic gate once per unchanged head; no generic re-verification loops. Deliver exactly the
  authorized semantic boundary — report and stop instead of widening.
- External/current facts route to the controller as the exact question for its §24.9 `RESEARCH_EVIDENCE_STANDARD`
  decision, which reuses a sufficient verified evidence packet or orchestrates Deep Research for only the missing part
  (read-only, advisory) — never local web research, never a gate waiver.
- One repository writer at a time; one open PR; maximum safe work per prompt, then stop at the gate.
- No BIST, live/order/capital/readiness surface, direct main push, non-standard merge, or unproven claim.
