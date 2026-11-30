# Claude Opus 5.5 Prompting Playbook (crypto_core, v4 — Opus 5.5 lane edition)

How to prompt the primary Claude writer lane under `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the
amendments its header lists. The file name is kept for path stability; the active lane is the one named below.
Authority: `docs/crypto_core/agent_workflow.md` section 24 — council 24.3, audit 24.4, prompt shape 24.6, lifecycle
and budget 24.8, runtime proof 24.12, conditional routes, interruption, recovery and relaunch 24.15. This playbook
references that authority and never restates or overrides it; on any conflict, section 24 and the stricter safety rule
win.

**Claude Opus 5.5** (`claude-opus-5-5`) is the primary deep semantic IMPLEMENTATION and REPAIR lane, and it
carries the repo-native navigation, mechanical, static-inspection, test-generation, local validation and
CI-diagnosis work of that same task. Claude Opus 5 is `SUPERSEDED_BY_OPUS_5_5`, Claude Sonnet
5 is `NOT_IN_ACTIVE_COUNCIL`, Claude Opus 4.8 is `SUPERSEDED_BY_OPUS_5`, and Claude Fable 5 is
`INACTIVE_EXPIRED_RETIRED`; none is a primary, default or automatic lane, fallback or dependency, and any of them
could serve only through a current section 24.15 conditional admission. Nothing here proves repository state,
grants merge authority, or satisfies an independent or protected audit — and this lane never becomes the
controller, a governance authority, or an independent or protected auditor.

---

## 1. Runtime proof and effort

- **Runtime proof before mutation.** Report the compact §24.12 runtime block from session evidence (runtime
  metadata, `/model`, `/status`, or an equivalent diagnostic); Claude is admitted on `PATH_A` only, never on the
  human-attested `PATH_B` reserved for authorized audit and auditor-qualification stages (§24.12). A selector, settings file, default, cache, request text or the bare
  alias `opus` is not execution proof. `MODEL_ACTUAL` must positively be `claude-opus-5-5` and
  `THINKING_ACTUAL` positively `ENABLED`; either one `UNKNOWN` stops. Only `MODEL_EFFORT_ACTUAL` may be
  `UNKNOWN` when the host exposes no effort telemetry, and it is never restated from the request.
- **Host selection.** In Claude Code, inspect the Opus 5.5 model picker or `/effort`. Organization limits can
  cap the choices. Record the selected literal and execution evidence separately. The controller fixes `xhigh` where
  offered and appropriate for complex work, or an adequate offered native literal under §24.12
  `HOST_SENSITIVE_EFFORT_POLICY`, without claiming that two spellings are equivalent. Name the technical trigger for
  `max`.
  [Claude Code model configuration](https://code.claude.com/docs/en/model-config#adjust-effort-level)
- **Thinking.** Thinking is always enabled on Opus 5.5, and `THINKING_ACTUAL` is still reported from runtime
  evidence rather than assumed. Control cost through scope and context, never by suppressing reasoning.
- **Stops.** A wrong or `UNKNOWN` model, `UNKNOWN` or disabled required thinking, or a known prohibited fallback
  is `STOP_WITH_PROOF` before mutation. A proven execution-effort conflict also stops unless §24.12
  `EFFORT_MISMATCH_WAIVER` applies: an explicit attributable one-task human waiver granted before mutation and bound
  to the stage and session, with the controller's sufficiency judgement; the waiver and the true actual effort are
  both recorded, and no waiver covers identity, thinking, an unsupported selection, missing capability or a
  prohibited mode.
- **De-escalation.** Effort follows the work: when the remaining work is narrower than expected, the controller
  can choose an appropriate offered setting for the next stage.

---

## 2. How to prompt Opus 5.5 for maximum value

A strong Opus 5.5 prompt gives the complete semantic boundary up front and lets the model finish the loop. It
follows the section 24.6 serious prompt shape:

1. **TASK_INTENT** — `IMPLEMENTATION` or `REPAIR`.
2. **SEMANTIC_BOUNDARY** — the one coherent contract to close as the largest safe semantic closure, including
   what "done" means; never a file-count or LOC ceiling.
3. **STATE_PIN** — the fresh facts that must be proven before mutation.
4. **MODEL_RUNTIME_PROOF** — the section 24.12 fields.
5. **ALLOWED_FILES** — the exact files; prohibited surfaces named.
6. **INVARIANTS** — the properties that must remain true.
7. **BLOCKER_INVENTORY** — inherited blocker identities; for a repair, the complete audited P1/P2 set.
8. **VALIDATION_MATRIX** — targeted, full, wrapper and CI requirements.
9. **GITHUB_AUTHORIZATION** — commit, push, PR and merge stated separately.
10. **FORBIDDEN** — actions outside the stage’s authority.
11. **STOP_CONDITIONS** — evidence or scope failures that halt mutation.
12. **HANDOFF** — `AGENT_OS_HANDOFF_V1`, compact, with the meaningful-prompt count and one next safe action.

### What NOT to do

- Do not write only "do everything", or ask for maximum thinking without a bounded objective.
- Do not give conflicting instructions or request repeated generic self-checks.
- Do not mix historical state with current facts, or ask Opus to infer live repository state.
- Do not ask for several competing prompts when one best contract is required.
- Do not hide merge authority inside a general permission.
- Do not split one coherent contract into micro-PRs, and do not feed a repair one finding at a time.
- Do not widen scope with "improve anything else you find".

### Behavior calibration to include in Opus mutation prompts

- **Scope:** close the whole declared semantic boundary; make routine implementation judgements
  independently; do not widen, narrow or transform it; when a materially better architecture requires scope
  expansion, report it and stop before unauthorized mutation.
- **Claim minimization:** add no validator, registry, filesystem or host-discovery layer, schema, dependency or
  process the declared contract does not require (section 24.13).
- **Decision commitment:** select the strongest evidence-supported design and proceed; reopen a settled design
  decision only when new repository or test evidence directly contradicts it.
- **Progress narration:** one concise sentence before the first tool call; afterwards only material findings,
  blockers, direction changes and phase transitions.
- **Verification:** run each deterministic gate once per unchanged head; rerun only after a relevant mutation
  or invalidating evidence.
- **Subagents:** default 0; at most 2 read-only subagents for genuinely independent, substantial,
  parallelizable investigation; only one agent mutates a branch, and the primary agent validates every
  subagent conclusion.
- **Handoff ownership:** the stage ends at its authorized publication and exact-head handoff; the writer does not
  poll CI to terminal (§24.5 `HANDOFF_OWNERSHIP`). On an interruption or platform restriction, stop and report the
  safely available state as `INCOMPLETE` (§§24.6, 24.8); the controller classifies it under the §24.15
  `OPERATIONAL_DECISION_TABLE`, and a continuation from a recorded checkpoint proves that checkpoint under §24.15
  `WRITER_RECOVERY_STATE`.
- **Independence:** a same-model self-review is `SELF_AUDIT_ONLY_NOT_INDEPENDENT`; the independent audit is the
  `ACTIVE_SOL_AUDITOR` (§24.3) as PRIMARY, which for protected work is also the protected audit (section 24.4); protected
  work is audited only under §24.3 `GPT61_SOL_T4_EXCLUSIVE`, and for non-protected work eligible §24.15 conditional
  auditors and then the ChatGPT controller are the recorded fallbacks. GPT-6 Astra and Codex GPT-5.6 Sol are
  superseded and no fallback unless admitted under §24.15. Every id in the candidate's implementer set (§24.4
  `NO_SELF_AUDIT`), the authors of reused earlier-candidate material included, is ineligible to audit it; a writer that
  reuses such material records its source and authors. The repo-native work that needs no independence stays inside
  the Claude task and is never handed to the Sol audit lane.

---

## 3. Reusable prompt templates

Placeholders are `<angle-bracketed>`.

### 3.1 `OPUS5_IMPLEMENTATION`

Use for the first implementation prompt of a PR lifecycle (meaningful prompt 1).

```text
TASK_INTENT: IMPLEMENTATION
SEMANTIC_BOUNDARY: <one coherent contract, closed as the largest safe semantic closure: dependency closure,
  negative cases, tests, docs/provenance genuinely required, validation>
STATE_PIN: main @ <sha>; clean worktree; <n> open PRs; branch <name> absent; §24.5 approval source if applicable
MODEL_RUNTIME_PROOF: MODEL_REQUESTED Claude Opus 5.5 | MODEL_ID_REQUIRED claude-opus-5-5 |
  MODEL_EFFORT_REQUESTED <literal host label> | MODEL_FALLBACK PROHIBITED | THINKING ENABLED | PATH_A only |
  ROUTE_ADMISSION <§24.7 COMMON_AUDITOR_ROUTE_ADMISSION result: state, origin, resolved auditor; N/A before adoption> |
  report the compact §24.12 runtime block before mutation; MODEL_ACTUAL or THINKING_ACTUAL UNKNOWN ->
  STOP_WITH_PROOF; MODEL_EFFORT_ACTUAL may be UNKNOWN
ALLOWED_FILES: <exact files>
INVARIANTS: <fail-closed / digest / paper-only / determinism properties>
BLOCKER_INVENTORY: <inherited blocker identities, or NONE>
VALIDATION_MATRIX: <exact changed files, git diff --check, scope-specific checks under §24.5>
  <for product changes: scoped Ruff/format, targeted tests via scripts/crypto_core/run_logged_command.ps1,
  required full suite via scripts/crypto_core/run_full_tests_logged.ps1 with PYTEST_EXIT=0>
  <for Markdown-only changes: applicable setup checks, affected rules, references and negative cases>
GITHUB_AUTHORIZATION: <explicit branch, exact-path stage, commit, push and PR grants, including draft status>;
  merge NOT AUTHORIZED
FORBIDDEN: scope widening; product surfaces outside scope; direct main push; force-push; broad git add;
  self-approval; auto-merge; live/private API; orders; scheduler; BIST
STOP_CONDITIONS: runtime-proof failure; dirty tree; head mismatch; open-PR collision; out-of-scope failure;
  readiness/connector transition; external-fact dependency; authorization gate
HANDOFF: AGENT_OS_HANDOFF_V1; MEANINGFUL_PROMPT_COUNT_THIS_PR: 1; one next safe action
```

### 3.2 `OPUS5_ONE_CONSOLIDATED_REPAIR`

Use only for the single consolidated repair after an exhaustive independent audit (meaningful prompt 3).
Never for a candidate under `FIXED_POINT_STOP`, never for a second repair, never for one finding at a time.

```text
TASK_INTENT: REPAIR (the ONE consolidated repair of this candidate)
SEMANTIC_BOUNDARY: repair the complete set by root cause in one change on branch <branch> at head <sha>;
  the original contract is unchanged except for the defects; no opportunistic cleanup
STATE_PIN: PR <n> OPEN; head <sha> == local == origin; base <sha>; current §24.5 approval source if applicable
MODEL_RUNTIME_PROOF: <as 3.1>
ALLOWED_FILES: <exact files>; no new files unless named
INVARIANTS: <as 3.1; the original contract's invariants are unchanged by the repair>
BLOCKER_INVENTORY: <the COMPLETE audited P1/P2 set and any confirmed CI_GATE_BLOCKERS (§24.4), verbatim, with
  blocker identities and evidence>
VALIDATION_MATRIX: a regression proof for every P1/P2 that fails before and passes after, and for every
  CI_GATE_BLOCKER the confirmed correction with no suppression, dismissal or test weakening; then the full ladder of
  3.1; the controller requires terminal green CI on the repaired head before the re-audit
GITHUB_AUTHORIZATION: one normal same-branch commit and push AUTHORIZED; new PR FORBIDDEN; amend/force
  FORBIDDEN; merge NOT AUTHORIZED; resolving review threads FORBIDDEN
FORBIDDEN: <as 3.1>; any change beyond the blocker set
STOP_CONDITIONS: a blocker cannot be reproduced; the repair needs files or authority outside the prompt; the
  finding disputes accepted design; head moved
HANDOFF: AGENT_OS_HANDOFF_V1 with before/after evidence per blocker; MEANINGFUL_PROMPT_COUNT_THIS_PR: 3;
  next = the ONE whole-contract re-audit
```

### 3.3 Recovery and relaunch variants (§24.15)

Use the template of the stage being recovered or relaunched; only these fields change.

- **Writer recovery** (after the controller's `OPERATIONAL_DECISION_TABLE` classification): `TASK_INTENT` and
  semantic position unchanged (a recovered repair is still the ONE consolidated repair); `STATE_PIN` carries the
  `WRITER_RECOVERY_STATE` checkpoint record (local edits, local commit, push or draft PR) instead of "clean worktree";
  `MODEL_RUNTIME_PROOF` adds the row, the cause evidence (`UNKNOWN` stays `UNKNOWN`) and recovery n/m;
  `GITHUB_AUTHORIZATION` carries the new human grant for the remaining actions only (amending an unpublished local
  commit only if named; never a second PR or force-push); `STOP_CONDITIONS` replaces "dirty tree" with "any state
  other than the recorded checkpoint, or an unattributable or out-of-scope change"; `HANDOFF` reports the stage count
  unchanged plus recovery n/m and the checkpoint proof.
- **Operational relaunch implementation** (after the human's relaunch decision): the 3.1 template from accepted main;
  `BLOCKER_INVENTORY` carries every inherited blocker identity and recorded candidate finding; `HANDOFF` names any
  reused closed-candidate content with its source and its implementing and repairing model ids, which join the
  implementer set (§24.4 `NO_SELF_AUDIT`); content without attributable authorship is not reused.

---

## 4. Context and token efficiency

**Minimum sufficient context.** Read the authoritative setup files, the directly affected production/test
files, the immediate dependency interfaces, and the relevant current PR/main evidence. Do not automatically
read the whole repository, every historical lesson, unrelated modules, stale archives, old prompts, or
generated output.

**Progressive disclosure.** Start with a narrow search. Expand only when a reference is unresolved, an
invariant crosses modules, a test exposes a dependency, or architecture cannot be proven locally — and say why
the expansion was necessary.

**Context pins.** Use exact values: main SHA, branch, PR head, file paths, profile ids, digests, tests, and the
current open-PR count. Never rely on conversational memory for live repository state.

**Report compression.** Keep full evidence in a temporary handoff file when it is long; return a compact
evidence block. Failure tails only, never full success logs.

**Tool-call efficiency.** Run one command at a time when command causality matters; batch only independent
read-only queries. Do not rerun a passed gate unless the relevant files changed, the head changed, or new
evidence invalidated it.

---

## 5. Non-regression

This playbook changes prompt construction only. It does not weaken any gate: one repository writer and one
open PR at a time; no direct `main` push; standard merge only; no self-approval and no auto-merge; explicit
per-PR, exact-head human merge authorization; pending CI is `NOT_READY`; current valid material P1/P2 threads
block; protected work is audited only under §24.3 `GPT61_SOL_T4_EXCLUSIVE` (the active Sol auditor, or an admitted
conditional protected auditor where §24.15 permits), which no Claude Opus 5.5 lane, controller review, unadmitted lane
or self-review satisfies; post-merge verification precedes the next action; crypto_core scope only — no BIST, live
or private API, credentials, orders, scheduler/auto-loop, shadow/live execution, or capital mutation.

**Temporary availability is never durable routing.** Model quota, rate limits or short-term unavailability are
transient operational facts: record them in the controller handoff for that one task, where a Sol auditor
outage may justify the section 24.4 non-protected fallback order or a §24.15 conditional route for that task only,
and a current attributable human statement that Claude is quota-blocked satisfies §24.3 gate A for the applicable
unstarted stages. Never write a temporary availability state into this playbook or into `agent_workflow.md`, and
never infer from a quota event that a lane has been retired. When no eligible protected route exists (§24.3
`GPT61_SOL_T4_EXCLUSIVE`), the protected gate waits.
