# Claude Opus 5.5 Prompting Playbook (crypto_core, v5 — `PRIMARY_WRITER` edition)

How to prompt the `PRIMARY_WRITER` under `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the
amendments its header lists. The file name is kept for path stability. Authority:
`docs/crypto_core/agent_workflow.md` section 24 — council 24.3, audit 24.4, writer entry and publication 24.5, prompt
shape 24.6, lifecycle and budget 24.8, runtime proof 24.12. This playbook carries the writer's projection only
(§24.13 `CANONICAL_DECISION_OWNERSHIP`) and never overrides section 24; on any conflict, section 24 and the stricter
safety rule win.

**Claude Opus 5.5** (`claude-opus-5-5`) is the `PRIMARY_WRITER` while §24.7 `ROLE_SUCCESSION_RESOLUTION` keeps unit U1
with its incumbent; Claude Opus 5.6 (`claude-opus-5-6`), its named prospective successor, becomes the
`ACTIVE_PRIMARY_WRITER` only through §24.14 `NAMED_SUCCESSOR_ACTIVATION` and before then runs only a separately
authorized bounded qualification, with no credit from Opus 5.5. This playbook applies to whichever id holds U1: primary
deep semantic IMPLEMENTATION and REPAIR,
carrying the repo-native navigation, mechanical, static-inspection, test-generation, local validation and
CI-diagnosis work of that same task. Claude Opus 5 is `SUPERSEDED_BY_OPUS_5_5`, Claude Sonnet 5 is
`NOT_IN_ACTIVE_COUNCIL`, Claude Opus 4.8 is `SUPERSEDED_BY_OPUS_5`, and Claude Fable 5 is `INACTIVE_EXPIRED_RETIRED`;
none is a lane, fallback or dependency, and neither is Claude Opus 5.5 once superseded (`SUPERSEDED_BY_OPUS_5_6`,
§24.3). Nothing here proves repository state, grants merge authority, or satisfies an
independent or protected audit — and this role never becomes the controller, a governance authority, or an
independent or protected auditor.

---

## 1. Runtime proof and effort

- **Runtime proof before mutation (§24.12 `RUNTIME_ASSURANCE_TABLE`, writer row, `PATH_A` only).** Report the compact
  §24.12 runtime block from session evidence (runtime metadata, `/model`, `/status`, or an equivalent diagnostic). A
  selector, settings file, default, cache, request text, request-side metadata or the bare alias `opus` is not
  execution proof. Positive proof: `MODEL_ACTUAL` equal to the exact `MODEL_ID_REQUIRED` — the resolved U1 holder,
  `claude-opus-5-5` or, once effective, `claude-opus-5-6` (another id or version never matches) — and
  `THINKING_ACTUAL=ENABLED`. May stay `UNKNOWN`: `MODEL_EFFORT_ACTUAL` and
  optional speed, usage and service-tier telemetry, never restated from the request.
- **Host selection (§24.12 `CLAUDE_EFFORT_POLICY`).** In Claude Code, inspect the model picker for the required id or
  `/effort`; a host default (for example `medium`) is never a selection.
  Organization limits can cap the choices. Record the selected literal and execution evidence separately. The
  controller fixes `xhigh` where offered and appropriate for complex work, or an adequate offered native literal under
  `HOST_SENSITIVE_EFFORT_POLICY`, without claiming that two spellings are equivalent, and names the technical trigger
  for `max`. An attributable stage- or session-bound human statement of the selected model and effort is selection
  evidence (`HUMAN_SELECTION_ATTESTATION`), never execution evidence.
  [Claude Code model configuration](https://code.claude.com/docs/en/model-config#adjust-effort-level)
- **Thinking.** Opus 5.5 and Opus 5.6 think adaptively, and `THINKING_ACTUAL` is still reported from runtime
  evidence rather than assumed. Control cost through scope and context, never by suppressing reasoning.
- **Stops.** Every runtime fact outside the writer row — a wrong or `UNKNOWN` model, `UNKNOWN` or disabled
  thinking, a known prohibited fallback — is `STOP_WITH_PROOF` before mutation. A proven execution-effort conflict
  also stops unless §24.12 `EFFORT_MISMATCH_WAIVER` applies: an explicit attributable one-task human waiver granted
  before mutation and bound to the stage and session, with the controller's sufficiency judgement; the waiver and the
  true actual effort are both recorded, and no waiver covers identity, thinking, an unsupported selection, missing
  capability or a prohibited mode.
- **De-escalation.** Effort follows the work: when the remaining work is narrower than expected, the controller
  can choose an appropriate offered setting for the next stage.

---

## 2. How to prompt Opus 5.5 for maximum value

A strong Opus 5.5 prompt gives the complete semantic boundary up front and lets the model finish the loop. It
follows the section 24.6 serious prompt shape:

1. **TASK_INTENT** — `IMPLEMENTATION`, `REPAIR` or `ADMINISTRATIVE_PUBLICATION_RECOVERY`, with the §24.5
   `WRITER_ENTRY_DECISION` case and `REMAINING_WORK` class.
2. **SEMANTIC_BOUNDARY** — the one coherent contract to close as the largest safe semantic closure, including
   what "done" means; never a file-count or LOC ceiling.
3. **STATE_PIN** — the fresh facts that must be proven before mutation, including the entry case's state and the
   operation dispositions (§24.5 `OPERATION_DISPOSITION`).
4. **MODEL_RUNTIME_PROOF** — the section 24.12 fields and the writer row.
5. **ALLOWED_FILES** — the exact files; prohibited surfaces named.
6. **INVARIANTS** — the properties that must remain true.
7. **BLOCKER_INVENTORY** — inherited blocker identities; for a repair, the complete audited P1/P2 set.
8. **VALIDATION_MATRIX** — the §24.5 `VALIDATION_LADDER_DECISION` case: targeted, full, wrapper and CI requirements
   for an executable scope; the Markdown ladder for a Markdown-only scope.
9. **GITHUB_AUTHORIZATION** — commit, push, the draft PR §24.5 `PUBLICATION_DECISION` admits, and merge stated
   separately.
10. **FORBIDDEN** — actions outside the stage’s authority.
11. **STOP_CONDITIONS** — evidence or scope failures that halt mutation.
12. **HANDOFF** — `AGENT_OS_HANDOFF_V1`, compact, with the entry case and remaining work, the controller-pinned actual
    cumulative specialist execution count and one next safe action.

### What NOT to do

- Do not write only "do everything", or ask for maximum thinking without a bounded objective.
- Do not give conflicting instructions or request repeated generic self-checks.
- Do not mix historical state with current facts, or ask Opus to infer live repository state.
- Do not ask for several competing prompts when one best contract is required.
- Do not hide merge authority inside a general permission.
- Do not split one coherent contract into micro-PRs, and do not feed a repair one finding at a time.
- Do not widen scope with "improve anything else you find".
- Do not put a fixed specialist count in a template; the handoff states the controller-pinned actual count.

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
- **Independence:** a same-model self-review is `SELF_AUDIT_ONLY_NOT_INDEPENDENT`; the independent audit belongs to an
  eligible §24.3 auditor route — the `ACTIVE_SOL_AUDITOR` as `PRIMARY_AUDITOR` or a routed `SECONDARY_AUDITOR` within
  its effective scope — and protected work only to `PROTECTED_AUDIT_ROUTES` (section 24.3); the ChatGPT controller,
  only while it is the `ACTIVE_CONTROLLER`, is the recorded last-resort fallback for non-protected work only. The
  repo-native work that needs no independence stays inside the writer task and is never handed to an auditor.

---

## 3. Reusable prompt templates

Placeholders are `<angle-bracketed>`. Each template is one §24.5 `WRITER_ENTRY_DECISION` branch; the branches are
exclusive.

### 3.1 `OPUS5_IMPLEMENTATION`

Use for an implementation stage: `FIRST_START`, or an `AUTHORIZED_CONTINUATION` or `SAME_EXECUTION_RESUMES` of one.

```text
TASK_INTENT: IMPLEMENTATION | ENTRY_CASE <FIRST_START | AUTHORIZED_CONTINUATION | SAME_EXECUTION_RESUMES> |
  REMAINING_WORK <CONSTRUCTION | VALIDATION | COMMIT | PUSH | DRAFT | NOTHING; a continuation only the first three>
SEMANTIC_BOUNDARY: <one coherent contract, closed as the largest safe semantic closure: dependency closure,
  negative cases, tests, docs/provenance genuinely required, validation>
STATE_PIN: <FIRST_START: main @ <sha>; clean isolated checkout; <n> open PRs; branch <name> absent or at that base
  with no commit of its own |
  AUTHORIZED_CONTINUATION: the complete §24.5 EXECUTION_OWNERSHIP_TRANSFER record (predecessor disposition and
  previous mutation status, base, branch, head/tree, working diff, the REMAINING_WORK class, every launched operation
  with its OPERATION_DISPOSITION, all SETTLED, and effect, validation run and unrun, known defects, authority,
  consumed executions, scope) | SAME_EXECUTION_RESUMES: the execution's own preserved state and its own operations'
  dispositions, re-proven visibly before its next dependent action; any remaining class, publication included>;
  §24.5 approval source if applicable
MODEL_RUNTIME_PROOF: MODEL_REQUESTED <resolved U1 holder: Claude Opus 5.5, or Claude Opus 5.6 once effective> |
  MODEL_ID_REQUIRED <claude-opus-5-5 | claude-opus-5-6> |
  MODEL_EFFORT_REQUESTED <literal host label> | MODEL_FALLBACK PROHIBITED | THINKING ENABLED | PATH_A, writer row |
  ROUTE_ADMISSION <§24.7 COMMON_AUDITOR_ROUTE_ADMISSION result: state, origin, resolved auditor; N/A before adoption> |
  HOLDERS <§24.7 CONTROLLER_ROLE_RESOLUTION case and issuing ACTIVE_CONTROLLER; U1 ROLE_SUCCESSION_RESOLUTION case and
  record origin; N/A before the adoption of CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1> |
  report the compact §24.12 runtime block before mutation
ALLOWED_FILES: <exact files>
INVARIANTS: <fail-closed / digest / paper-only / determinism properties>
BLOCKER_INVENTORY: <inherited blocker identities, or NONE>
VALIDATION_MATRIX: <the §24.5 VALIDATION_LADDER_DECISION case of the exact changed scope; exact changed files,
  git diff --check>
  <EXECUTABLE_LADDER: scoped Ruff/format, targeted tests via scripts/crypto_core/run_logged_command.ps1,
  required full suite via scripts/crypto_core/run_full_tests_logged.ps1 with PYTEST_EXIT=0>
  <MARKDOWN_ONLY_LADDER: git diff --cached --check, staged tree equals committed tree, applicable existing setup
  checks, references and semantic checks; product ladder N/A>
GITHUB_AUTHORIZATION: <explicit branch, exact-path stage, commit and normal push grants>; publication per §24.5
  PUBLICATION_DECISION (gh pr create --draft while the candidate has no PR, otherwise the push updates its draft PR);
  ready-for-review and merge NOT AUTHORIZED
FORBIDDEN: scope widening; product surfaces outside scope; direct main push; force-push; broad git add;
  self-approval; auto-merge; live/private API; orders; scheduler; BIST
STOP_CONDITIONS: runtime-proof failure; a state other than the entry case's; a PENDING or UNKNOWN operation; head
  mismatch; open-PR collision;
  out-of-scope failure; readiness/connector transition; external-fact dependency; authorization gate
HANDOFF: AGENT_OS_HANDOFF_V1; ENTRY_CASE; REMAINING_WORK at entry and handoff; operation dispositions; ladder case;
  SPECIALIST_EXECUTION_COUNT <controller-pinned actual cumulative count>; one next safe action
```

### 3.2 `OPUS5_REPAIR`

Use only for a `REPAIR` stage that §24.8 `REPAIR_PATH_DECISION` admits: the one consolidated repair after a valid
complete first audit with material P1/P2 or a valid `REPAIR_ONLY` first audit with a confirmed `CI_GATE_BLOCKER`, or one
further repair under an applicable exact-candidate `ADDITIONAL_REPAIR_AND_REAUDIT` grant.
Never for one finding at a time.

```text
TASK_INTENT: REPAIR | ENTRY_CASE <REPAIR | AUTHORIZED_CONTINUATION or SAME_EXECUTION_RESUMES of this repair stage> |
  REMAINING_WORK <class> | REPAIR_BASIS <first consolidated repair | ADDITIONAL_REPAIR_AND_REAUDIT
  grant: actor, exact head, scope, BUDGET_EXTENSION>
SEMANTIC_BOUNDARY: repair the complete set by root cause in one change on branch <branch> at head <sha>;
  the original contract is unchanged except for the defects; no opportunistic cleanup
STATE_PIN: <REPAIR: draft PR <n> OPEN; audited head <sha> == local == origin; clean; base <sha>; every earlier
  execution terminal under §24.5 TERMINAL_OWNERSHIP (ENDED, or TRANSFERRED by a completed transfer; none ACTIVE or
  RESUMABLE) and every operation SETTLED |
  AUTHORIZED_CONTINUATION or SAME_EXECUTION_RESUMES of this repair: the transferred or preserved state as in 3.1 —
  the exact authorized repair diff, its tree-bound validation or its publication — continuing the same repair, never
  a second one>; current §24.5 approval source if applicable
MODEL_RUNTIME_PROOF: <as 3.1>
ALLOWED_FILES: <exact files>; no new files unless named
INVARIANTS: <as 3.1; the original contract's invariants are unchanged by the repair>
BLOCKER_INVENTORY: <the COMPLETE audited P1/P2 set and any confirmed CI_GATE_BLOCKERS (§24.4), verbatim, with
  blocker identities and evidence>
VALIDATION_MATRIX: a regression proof for every P1/P2 that fails before and passes after, and for every
  CI_GATE_BLOCKER the confirmed correction with no suppression, dismissal or test weakening; then the complete
  §24.5 VALIDATION_LADDER_DECISION case of the repaired candidate's exact changed scope (3.1: the Markdown ladder while
  it stays Markdown-only, otherwise the full product ladder); the controller requires terminal green CI on the
  repaired head before the re-audit
GITHUB_AUTHORIZATION: one normal same-branch commit and push AUTHORIZED (the existing draft PR updates); new PR
  FORBIDDEN; amend/force FORBIDDEN; merge NOT AUTHORIZED; resolving review threads FORBIDDEN
FORBIDDEN: <as 3.1>; any change beyond the blocker set
STOP_CONDITIONS: a blocker cannot be reproduced; the repair needs files or authority outside the prompt; the
  finding disputes accepted design; head moved
HANDOFF: AGENT_OS_HANDOFF_V1 with before/after evidence per blocker; ENTRY_CASE REPAIR; SPECIALIST_EXECUTION_COUNT
  <controller-pinned actual cumulative count>; next = the whole-contract re-audit
```

### 3.3 `OPUS5_ADMINISTRATIVE_PUBLICATION_RECOVERY`

Use whenever authorized publication of an ended writer execution's validated exact commit is the only remaining work
(§24.5 `WRITER_ENTRY_DECISION`), never a new substantive execution.
It constructs nothing, takes no writer mutation ownership and consumes no specialist slot.

```text
TASK_INTENT: ADMINISTRATIVE_PUBLICATION_RECOVERY (§24.5 WRITER_ENTRY_DECISION; terminal)
SEMANTIC_BOUNDARY: publish commit <sha> (tree <tree>) on branch <branch> exactly as validated; nothing else
STATE_PIN: execution <id> ownership ENDED; every candidate operation SETTLED (§24.5 OPERATION_DISPOSITION); its
  handoff's commit and tree; remote branch state; PR state for the branch; the original stage's publication authority
  or a named action grant
MODEL_RUNTIME_PROOF: <as 3.1: writer row, PATH_A>; the admission confers no writer mutation ownership
ALLOWED_FILES: NONE
INVARIANTS: the published commit and tree equal the handoff's validated commit and tree
BLOCKER_INVENTORY: N/A
VALIDATION_MATRIX: prove REMAINING_WORK and exactly one case — P0_COMMITTED_UNPUSHED (PUSH: local head and tree
  equal the handoff's commit; clean tree; remote branch absent or at its parent) | P1_PUSHED_NO_DRAFT (DRAFT: remote
  head equals the commit; no PR for the branch) | P2_ALREADY_PUBLISHED (NOTHING: remote head equals the commit; its PR
  exists) | PX_MISMATCH_OR_DISPUTE
GITHUB_AUTHORIZATION: P0 normal push, then gh pr create --draft when the candidate has no PR; P1 gh pr create
  --draft; P2 none; ready-for-review and merge NOT AUTHORIZED
FORBIDDEN: any edit, stage, commit, amend, rebase, force-push, second PR or branch deletion
STOP_CONDITIONS: PX_MISMATCH_OR_DISPUTE; ownership not ENDED; a PENDING or UNKNOWN operation; missing publication
  authority
HANDOFF: AGENT_OS_HANDOFF_V1; the case; exact head, tree and PR; SPECIALIST_EXECUTION_COUNT <controller-pinned actual
  cumulative count, unchanged>; one next safe action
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
block; protected work is audited only on `PROTECTED_AUDIT_ROUTES`, which no Claude writer, controller review,
superseded lane or self-review satisfies; post-merge verification precedes the next action; crypto_core scope only —
no BIST, live or private API, credentials, orders, scheduler/auto-loop, shadow/live execution, or capital mutation.

**A route reason is never authority.** Model quota, rate limits, short-term unavailability or a human preference are
transient route reasons recorded in the controller handoff for the stages they apply to (§24.3
`SECONDARY_ROUTE_SELECTION`); a later stage moves to the `SECONDARY_WRITER` only with an applicable human grant. Never
write a temporary availability state into this playbook or into `agent_workflow.md`, and never infer from a quota
event that a role has been retired. When no protected audit route can run, the protected gate holds, waits or stops with proof as §24.3
`PROTECTED_AUDIT_ROUTES` states.
