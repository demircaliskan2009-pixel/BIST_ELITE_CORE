---
name: crypto-core-token-efficient-loop
description: Compact execution checklist for crypto_core implementation and repair stages in BIST_ELITE_CORE - writer entry, validation ladder, draft publication and report shape without weakening gates.
---

# Crypto Core Token-Efficient Loop

Authority: `AGENTS.md` and `docs/crypto_core/agent_workflow.md` section 24 (`CRYPTO_CORE_AGENT_OS_V1`,
active content `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the amendments its header lists). This
checklist is the `PRIMARY_WRITER`'s projection of section 24 (§24.13 `CANONICAL_DECISION_OWNERSHIP`) and restates no
authority. Token saving is subordinate to correctness; no gate may be skipped to save tokens. Operate under
`CRYPTO_CORE_DOMAIN_OPERATING_PROFILE` (section 24.2).

## Loop

1. Intake the controller's serious prompt (`SERIOUS_PROMPT_COMPILER`, §24.6: task intent with the §24.5
   `WRITER_ENTRY_DECISION` case and `REMAINING_WORK` class, semantic boundary, state pin, runtime proof, allowed
   files, invariants, blocker inventory, validation matrix, GitHub authorization, forbidden, stop conditions,
   handoff). Do NOT repeat broad GitHub discovery the controller already proved. After canonical adoption,
   `MODEL_RUNTIME_PROOF` carries the §24.7 `COMMON_AUDITOR_ROUTE_ADMISSION` result and, after the adoption of
   `CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1`, the §24.7 `CONTROLLER_ROLE_RESOLUTION` case of its issuing
   `ACTIVE_CONTROLLER` and the U1 `ROLE_SUCCESSION_RESOLUTION` case; a missing, held, superseded or contradicted
   basis, or a prompt from any other issuer, returns to the controller before mutation.
2. Runtime proof before mutation (§24.12 `RUNTIME_ASSURANCE_TABLE`, writer row, `PATH_A`): positive
   `MODEL_ACTUAL` equal to the exact `MODEL_ID_REQUIRED` — the `ACTIVE_PRIMARY_WRITER` that §24.7 resolves for U1:
   `claude-opus-5-5`, or `claude-opus-5-6` only once U1 is `S2_SUCCESSOR_EFFECTIVE`; never an alias or request-side
   metadata — and `THINKING_ACTUAL=ENABLED` on execution evidence; `MODEL_EFFORT_ACTUAL` and
   optional speed/usage telemetry may stay `UNKNOWN`; every other runtime fact → `STOP_WITH_PROOF`. Report the
   controller's literal effort selection (§24.12 `CLAUDE_EFFORT_POLICY`); a proven effort conflict stops unless
   §24.12 `EFFORT_MISMATCH_WAIVER` applies.
3. Entry (§24.5 `WRITER_ENTRY_DECISION`; the controller derives the case from the ownership record, settled
   operations and the `REMAINING_WORK` class): re-prove the named case's state from local base, HEAD, tree, branch,
   status and operation dispositions, bound to the controller's PR snapshot; a different state, or a pending or
   unknown operation (§24.5 `OPERATION_DISPOSITION`), stops with proof. Mutate only under §24.5
   `MUTATION_PERMISSION`.
   - `ADMINISTRATIVE_PUBLICATION_RECOVERY` (an ended execution's validated commit): only its case —
     `P0_COMMITTED_UNPUSHED` push, then the candidate's one draft PR when it has none; `P1_PUSHED_NO_DRAFT` the draft
     PR; `P2_ALREADY_PUBLISHED` nothing; `PX_MISMATCH_OR_DISPUTE` stop — then step 8.
   - `FIRST_START` / `AUTHORIZED_CONTINUATION` / `SAME_EXECUTION_RESUMES` / `REPAIR`: steps 4–8, doing only the
     actions the remaining-work class still needs and never repeating a completed one. A continuation starts only from
     the controller's completed ownership transfer with every operation settled and has construction, validation or
     commit left; a resumption re-proves its own preserved state, runtime, authority and operations visibly before its
     next dependent action and finishes whatever remains, publication included, without a transfer. `FIRST_START`
     and `REPAIR` admit a stage whose earlier dispatch stopped before substance (count 0); `REPAIR` needs every
     earlier execution terminal (§24.5 `TERMINAL_OWNERSHIP`: `ENDED`, or `TRANSFERRED` with operations settled) and
     the clean audited head, while a resumed or continued repair carries its exact authorized diff, tree-bound
     validation or publication and stays that one repair.
4. Read the named set; use symbol search before full files; build one source surface map.
5. Close the whole semantic boundary as the largest safe semantic closure (§24.8) inside the allowed files,
   preserving paper-only, fail-closed and digest-boundary rules. A `REPAIR` stage, admitted only by §24.8
   `REPAIR_PATH_DECISION` from the lifecycle state (a valid complete first audit with material P1/P2, a valid
   `REPAIR_ONLY` first audit with a confirmed `CI_GATE_BLOCKER`, or a granted further repair), closes the complete
   audited P1/P2 set plus any confirmed `CI_GATE_BLOCKER` (§24.4), by root cause, in one change.
6. Validate one command at a time on the §24.5 `VALIDATION_LADDER_DECISION` case of the exact changed scope, for
   implementation and repair alike: executable scope — scoped Ruff/format, targeted tests and the logged full suite;
   Markdown-only scope — `git diff --check`, `git diff --cached --check`, staged tree equals committed tree,
   applicable existing setup checks, reference and semantic checks, the product ladder `N/A`; always exact
   changed-file proof and, for a logged run, the command, interpreter, environment, run identity, full authoritative
   log, literal or labelled-derived counts and separate wrapper and runner exits of that exact tree (§24.5
   `VALIDATION_EVIDENCE_INTEGRITY`).
7. Publish with scoped `git add`, one commit, a normal push and §24.5 `PUBLICATION_DECISION` (`gh pr create --draft`
   while the candidate has no PR, otherwise the push updates its draft PR). Hand the exact head to the controller for
   CI and review verification; mutation ends there and the writer does not poll CI to terminal (§24.5
   `HANDOFF_OWNERSHIP`). On an interruption or platform restriction, stop and report safely available state as
   `INCOMPLETE` (§24.8 `OPERATIONAL_INTERRUPTION`).
8. End with an `AGENT_OS_HANDOFF_V1` handoff: runtime proof, setup fields (`SETUP_REQUESTED`/`SETUP_ACTUAL`/
   `SETUP_FILES_READ`/`SETUP_GAPS`), the entry case and remaining work, operation dispositions, exact scope,
   validation, PR/CI/thread evidence, the controller-pinned actual cumulative specialist execution count,
   `SELF_AUDIT_ONLY_NOT_INDEPENDENT`, and exactly one next safe action.

## Boundaries

- Council (§24.3; each role routable only as §24.7 `ROLE_ASSIGNMENT_STATE` resolves it, each unit's holder only by
  §24.7 `ROLE_SUCCESSION_RESOLUTION` or `CONTROLLER_ROLE_RESOLUTION`): the `ACTIVE_CONTROLLER` — the ChatGPT
  controller, or Dot only after §24.14 `NAMED_SUCCESSOR_ACTIVATION` (`CONTROLLER_READONLY_FIRST_POLICY`); the
  `ACTIVE_PRIMARY_WRITER` — Claude Opus 5.5 (`claude-opus-5-5`), or Claude Opus 5.6 (`claude-opus-5-6`) only once
  effective — as `PRIMARY_WRITER`; GPT-6.2 Astra as
  `SECONDARY_WRITER`, routed only by the controller under §24.3 `SECONDARY_ROUTE_SELECTION`; the `ACTIVE_SOL_AUDITOR`
  (resolved by the controller under §24.7 `SOL_ROUTE_STATE_RESOLUTION`) as `PRIMARY_AUDITOR`; a `SECONDARY_AUDITOR`
  only within a §24.14-effective scope, held by Claude Sonnet 5.5 or, once that scope's unit is effective, Claude
  Sonnet 5.6; protected audits only on §24.3 `PROTECTED_AUDIT_ROUTES`; the ChatGPT controller, only while it is the
  `ACTIVE_CONTROLLER`, as the last-resort non-protected audit fallback (§24.4); ChatGPT Work; Dot (advisory outside
  any controller role); Deep Research.
  Outside the council and never a fallback: GPT-6 Astra, Codex GPT-5.6 Sol, Claude Sonnet 5, Codex GPT-5.6 Terra and
  Luna, Claude Fable 5 (`INACTIVE_EXPIRED_RETIRED`), Claude Opus 5 and Claude Opus 4.8, and a unit's replaced holder
  for that unit (§24.3); Copilot is `INACTIVE_UNAVAILABLE`. Work that needs no independence stays with the writer
  task or the controller and is never routed to an auditor (§24.4 `SOL_AUDIT_USAGE_EFFICIENCY_V1`).
- Budget (§24.8 `PROMPT_BUDGET`, `STAGE_ACCOUNTING`): the fewest specialist executions — target 2 clean, 4 repaired,
  one one-use recovery reserve (spending it never voids the stages that still fit), ceiling 5, beyond it only a
  granted `BUDGET_EXTENSION`; controller governance consumes none.
  Material P1/P2 after a re-audit goes to §24.8 `REPAIR_PATH_DECISION` (default `FIXED_POINT_STOP`); P3 never blocks.
- No Claude writer session satisfies an independent or protected audit.
- `CONTROL_PLANE_CLAIM_MINIMIZATION` (§24.13): no new validator, registry, filesystem or host-discovery
  layer, schema, dependency or process the declared contract does not require.
- Subagents default 0 (max 2 read-only, genuinely independent substantial tracks only). Run each
  deterministic gate once per unchanged head; no generic re-verification loops. Deliver exactly the
  authorized semantic boundary — report and stop instead of widening.
- External/current facts: return the exact question for the controller's §24.9 `RESEARCH_SUFFICIENCY_DECISION` —
  never local web research, never a gate waiver.
- One repository writer at a time; one open PR; maximum safe work per prompt, then stop at the gate.
- No BIST, live/order/capital/readiness surface, direct main push, non-standard merge, or unproven claim.
