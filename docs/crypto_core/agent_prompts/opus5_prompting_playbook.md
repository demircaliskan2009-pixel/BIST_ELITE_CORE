# Claude Opus 5.5 Prompting Playbook (crypto_core, v4 — Opus 5.5 lane edition)

How to prompt the Claude writer role under `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the
amendments its header lists. The file name is kept for path stability; the role is the one named below. Authority:
`docs/crypto_core/agent_workflow.md` section 24 — roles and routing 24.3, audit 24.4, grants 24.5, prompt shape and
model-native profiles 24.6, lifecycle and execution accounting 24.8, runtime proof 24.12. This playbook never
overrides it; on any conflict, section 24 and the stricter safety rule win.

**Claude Opus 5.5** (`claude-opus-5-5`) is the `PRIMARY_WRITER`: primary deep semantic IMPLEMENTATION and REPAIR, and
it carries the repo-native navigation, mechanical, static-inspection, test-generation, local validation and
CI-diagnosis work of that same task. The dormant `SECONDARY_AUDITOR` candidate Claude Sonnet 5.5
(`claude-sonnet-5-5`) is audit-only and is prompted under the audit-only profile of
`docs/crypto_core/model_prompting_guide.md`, never with these writer templates. Claude Opus 5 is
`SUPERSEDED_BY_OPUS_5_5`, Claude Sonnet 5 is `NOT_IN_ACTIVE_COUNCIL`, Claude Opus 4.8 is `SUPERSEDED_BY_OPUS_5`, and
Claude Fable 5 is `INACTIVE_EXPIRED_RETIRED`; none is a lane, fallback or dependency. Nothing here proves repository
state, grants merge authority, or satisfies an independent or protected audit — and this role never becomes the
controller, a governance authority, or an independent or protected auditor.

---

## 1. Runtime proof and effort

- **Runtime proof before mutation.** Report the compact §24.12 runtime block from session evidence (runtime
  metadata, `/model`, `/status`, or an equivalent diagnostic); Claude is admitted on `PATH_A` only, never on the
  human-attested `PATH_B` reserved for `PRIMARY_AUDITOR` stages. A selector, settings file, default, cache, request
  text or the bare alias `opus` is not execution proof; a recorded human selection attestation is sufficient
  selection evidence and is never re-demanded, but it is never execution proof (§24.12
  `HUMAN_SELECTION_ATTESTATION`). `MODEL_ACTUAL` must positively be `claude-opus-5-5` and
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
  is `STOP_WITH_PROOF` before mutation. A proven execution-effort conflict never proceeds silently: it follows §24.12
  `EFFORT_CONTRADICTION_POLICY` — a corrected selection, another supported literal the controller approves as
  adequate, a route change, or `EFFORT_MISMATCH_WAIVER` (an explicit attributable one-task human waiver granted before
  mutation and bound to the stage and session, with the controller's sufficiency judgement, recorded with the true
  actual effort) — or it stops. No decision covers identity, thinking, an unsupported selection, missing capability
  or a prohibited mode.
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
12. **HANDOFF** — `AGENT_OS_HANDOFF_V1`, compact, with the meaningful-prompt count, the lifecycle execution
    accounting and one next safe action.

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
  safely available state as `INCOMPLETE` (§§24.6, 24.8).
- **Independence:** a same-model self-review is `SELF_AUDIT_ONLY_NOT_INDEPENDENT`; the independent audit belongs to
  an eligible auditor route (§§24.3, 24.4) — the `PRIMARY_AUDITOR`, or a `SECONDARY_AUDITOR` within its effectively
  activated scope (protected work only when that scope is protected) — which for protected work is also the
  protected audit; the ChatGPT controller is the recorded
  last-resort fallback for non-protected work only. Superseded models are no fallback. The repo-native work that
  needs no independence stays inside the Claude writer task and is never handed to an auditor route.

---

## 3. Reusable prompt templates

Placeholders are `<angle-bracketed>`.

### 3.1 `OPUS5_IMPLEMENTATION`

Use for an implementation writer stage. The controller pins its §24.5 `WRITER_PREFLIGHT_KINDS` kind, the actual
cumulative lifecycle execution count and the applicable publication authority; the template takes all three as
parameters and never fixes a count or a publication:

- `FIRST_START` (meaningful prompt 1 of the lifecycle): a clean main, a new topic branch, and at most the one draft PR.
- `AUTHORIZED_CONTINUATION` (a fresh context or another writer continuing an interrupted stage): the recorded
  transfer, the existing branch at the transferred head, the inherited in-scope diff and any existing draft PR, which
  its push updates; it creates the one draft PR only when none exists and explicit publication authority covers it.
  It is a new execution: its count is the predecessor's actual count plus one.
- `SAME_EXECUTION_RESUMES` (the retained same execution resuming): its own last recorded state, its own draft PR
  updated, its count unchanged.

Every kind's stop conditions reject dirt outside the state that kind admits, an active or resumable predecessor, a
duplicate branch and a second PR.

```text
TASK_INTENT: IMPLEMENTATION (WRITER_PREFLIGHT_KIND <FIRST_START | AUTHORIZED_CONTINUATION | SAME_EXECUTION_RESUMES>)
SEMANTIC_BOUNDARY: <one coherent contract, closed as the largest safe semantic closure: dependency closure,
  negative cases, tests, docs/provenance genuinely required, validation>
STATE_PIN: <FIRST_START: main @ <sha>; clean worktree; 0 open candidate PRs; branch <name> absent>
  <AUTHORIZED_CONTINUATION: recorded transfer <source>; branch <name> @ <transferred head>; inherited in-scope diff
  <paths and content digest>; existing draft PR <n> or NONE; predecessor ended and not resumable>
  <SAME_EXECUTION_RESUMES: own last recorded branch, head, tree and in-scope diff; own draft PR <n> or NONE>;
  §24.5 approval source if applicable
MODEL_RUNTIME_PROOF: MODEL_REQUESTED Claude Opus 5.5 | MODEL_ID_REQUIRED claude-opus-5-5 |
  MODEL_EFFORT_REQUESTED <literal host label> | MODEL_FALLBACK PROHIBITED | THINKING ENABLED | PATH_A only |
  ROUTE_ADMISSION <§24.7 COMMON_AUDITOR_ROUTE_ADMISSION result: assignment state, origin, eligible auditor routes;
  N/A before adoption> |
  report the compact §24.12 runtime block before mutation; MODEL_ACTUAL or THINKING_ACTUAL UNKNOWN ->
  STOP_WITH_PROOF; MODEL_EFFORT_ACTUAL may be UNKNOWN
ALLOWED_FILES: <exact files>
INVARIANTS: <fail-closed / digest / paper-only / determinism properties>
BLOCKER_INVENTORY: <inherited blocker identities, or NONE>
VALIDATION_MATRIX: <exact changed files, git diff --check, scope-specific checks under §24.5>
  <for product changes: scoped Ruff/format, targeted tests via scripts/crypto_core/run_logged_command.ps1,
  required full suite via scripts/crypto_core/run_full_tests_logged.ps1 with PYTEST_EXIT=0>
  <for Markdown-only changes: applicable setup checks, affected rules, references and negative cases>
GITHUB_AUTHORIZATION: <explicit exact-path stage, commit and push grants>; branch <FIRST_START: create <name> |
  otherwise the existing <name> only, no new branch>; PR <FIRST_START: one DRAFT PR AUTHORIZED (gh pr create
  --draft --base main --head <topic-branch>) | existing draft PR <n>: updated by the push, new PR FORBIDDEN |
  continuation with no draft: one DRAFT PR only under explicit publication authority <source>, otherwise NONE>;
  ready-for-review NOT AUTHORIZED unless separately granted; merge NOT AUTHORIZED
FORBIDDEN: scope widening; product surfaces outside scope; direct main push; force-push; broad git add;
  self-approval; auto-merge; live/private API; orders; scheduler; BIST
STOP_CONDITIONS: runtime-proof failure; dirt outside the state the kind admits; head or lineage mismatch; open-PR
  collision or a second PR; active or resumable predecessor; duplicate branch; out-of-scope failure;
  readiness/connector transition; external-fact dependency; authorization gate
HANDOFF: AGENT_OS_HANDOFF_V1; MEANINGFUL_PROMPT_COUNT_THIS_PR: <controller-supplied actual cumulative count: 1 for
  FIRST_START; the predecessor's count plus one for AUTHORIZED_CONTINUATION; unchanged for SAME_EXECUTION_RESUMES>;
  one next safe action
```

### 3.2 `OPUS5_ONE_CONSOLIDATED_REPAIR`

The template id is kept for path stability; the rule it applies is §24.8 `CONSOLIDATED_REPAIR`.
Use for the consolidated repair after an exhaustive independent audit (meaningful prompt 3), or for a further one
only under an applicable human `ADDITIONAL_REPAIR_AND_REAUDIT` grant (§24.8), whose binding the prompt cites. Never for
a candidate under `FIXED_POINT_STOP` outside such a grant, never as a repair loop, never for one finding at a time.

```text
TASK_INTENT: REPAIR (the consolidated repair of this candidate; for an additional one, its grant and binding)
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
HANDOFF: AGENT_OS_HANDOFF_V1 with before/after evidence per blocker; MEANINGFUL_PROMPT_COUNT_THIS_PR: <n>;
  next = the whole-contract re-audit of the repaired head
```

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
block; protected work always gets an independent audit by an eligible protected route (§24.3
`PROTECTED_AUDIT_ROUTES`), which no Claude writer session, controller review, superseded lane or self-review
satisfies; post-merge verification precedes the next action; crypto_core scope only — no BIST, live or private API,
credentials, orders, scheduler/auto-loop, shadow/live execution, or capital mutation.

**Temporary availability is never durable routing.** Model quota, rate limits or short-term unavailability are
transient operational facts: record them in the controller handoff for that one task. An auditor outage with no
eligible auditor route may justify the section 24.4 non-protected audit fallback for that task only. Claude's own
limit message or a current attributable human statement that Claude is quota-blocked is gate A reason evidence only;
§24.3 gate A also needs an applicable human secondary-route grant for the unstarted stages it covers
(`SECONDARY_ROUTE_AUTHORITY_REQUIRED`). Never write a temporary availability
state into this playbook or into `agent_workflow.md`, and never infer from a quota event that a role assignment has
been retired. When no eligible protected route is available, the protected gate waits.
