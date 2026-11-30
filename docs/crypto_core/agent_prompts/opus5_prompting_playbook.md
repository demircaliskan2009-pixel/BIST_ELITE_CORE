# Claude Opus 5.5 Prompting Playbook (crypto_core, v5)

How to prompt Claude Opus 5.5 (`claude-opus-5-5`), the primary writer route of `docs/crypto_core/agent_workflow.md`
section 24.3. The file name is kept for path stability. Section 24 owns every decision this playbook mentions (section
24.1); the playbook only shows how to put those decisions into a Claude prompt. Claude-host execution details live in
`CLAUDE.md`. Nothing here proves repository state, grants an action or satisfies an audit.

---

## 1. Runtime and effort in a Claude prompt

- Put in `MODEL_RUNTIME_PROOF`: `MODEL_ID_REQUIRED claude-opus-5-5`, the host, the literal effort the controller fixed
  under section 24.12 (with the reason when it is not the default, and the named trigger when it is `max`), `PATH_A`,
  thinking required, the section 24.3 dispatch record and the section 24.7 route admission result.
- Ask for the section 24.12 runtime block as the session's first output, from the session's own evidence (`CLAUDE.md`
  lists where Claude hosts expose it). Do not ask the model to infer identity from the picker, a settings file or the
  prompt itself.
- Control cost through scope and context, never by suppressing reasoning. When the remaining work is narrower than
  expected, the controller may fix a different offered literal for the next stage.
  [Claude Code model configuration](https://code.claude.com/docs/en/model-config#adjust-effort-level)

---

## 2. How to prompt Opus 5.5 for maximum value

A strong prompt gives the complete semantic boundary up front and lets the model finish the loop, in the twelve
section 24.6 fields (see the shared template in `docs/crypto_core/model_prompting_guide.md`).

### What NOT to do

- Do not write only "do everything", or ask for maximum thinking without a bounded objective.
- Do not give conflicting instructions or request repeated generic self-checks.
- Do not mix historical state with current facts, or ask Opus to infer live repository state.
- Do not ask for several competing prompts when one best contract is required.
- Do not hide merge authority inside a general permission.
- Do not split one coherent contract into micro-PRs, and do not feed a repair one finding at a time.
- Do not widen scope with "improve anything else you find".
- Do not restate section 24 rules in your own words; cite the clause.

### Behavior calibration to include in Opus mutation prompts

- **Scope:** close the whole declared boundary; make routine implementation judgements independently; when a
  materially better architecture requires scope expansion, report it and stop before unauthorized mutation.
- **Claim minimization:** add nothing the contract does not require (section 24.13).
- **Decision commitment:** select the strongest evidence-supported design and proceed; reopen a settled decision only
  when new repository or test evidence directly contradicts it.
- **Progress narration:** one concise sentence before the first tool call; afterwards only material findings,
  blockers, direction changes and phase transitions.
- **Verification:** run each deterministic gate once per unchanged head; rerun only after a relevant mutation or
  invalidating evidence.
- **Subagents:** default 0, within the section 24.12 limit; the primary agent validates every subagent conclusion.
- **Stopping:** the stage ends at its granted publication and exact-head handoff; on any interruption the model stops,
  reports its checkpoint and leaves the disposition to the controller (section 24.8).

---

## 3. Reusable prompt templates

Placeholders are `<angle-bracketed>`.

### 3.1 `OPUS5_IMPLEMENTATION`

```text
TASK_INTENT: IMPLEMENTATION
SEMANTIC_BOUNDARY: <one coherent contract, closed as the largest safe semantic closure: dependency closure,
  negative cases, tests, docs/provenance genuinely required, validation>
STATE_PIN: main @ <sha>, tree <tree>; clean worktree; <n> open PRs; branch <name> absent; snapshot <source, time>;
  §24.5 approval source if applicable
MODEL_RUNTIME_PROOF: route WRITER primary | MODEL_ID_REQUIRED claude-opus-5-5 | host <host> |
  MODEL_EFFORT_REQUESTED <literal> | PATH_A | THINKING ENABLED | MODEL_FALLBACK PROHIBITED |
  ROUTE_ADMISSION <§24.7 result: state, origin, resolved auditor> | runtime block first, per §24.12
ALLOWED_FILES: <exact files>
INVARIANTS: <fail-closed / digest / paper-only / determinism properties>
BLOCKER_INVENTORY: <inherited blocker identities, or NONE>
VALIDATION_MATRIX: <exact changed files, git diff --check, scope-specific checks under §24.5>
  <product: scoped Ruff/format, targeted tests via scripts/crypto_core/run_logged_command.ps1,
  full suite via scripts/crypto_core/run_full_tests_logged.ps1 with PYTEST_EXIT=0>
  <Markdown-only: applicable setup checks, affected rules, references and negative cases>
GITHUB_AUTHORIZATION: <branch, exact-path stage, commit, push and PR grants, including draft status>;
  merge NOT AUTHORIZED
FORBIDDEN: scope widening; product surfaces outside scope; direct main push; force-push; broad git add;
  self-approval; auto-merge; live/private API; orders; scheduler; BIST
STOP_CONDITIONS: runtime-block failure; dirty tree; head mismatch; open-PR collision; out-of-scope failure;
  readiness/connector transition; external-fact dependency; authorization gate
HANDOFF: AGENT_OS_HANDOFF_V1; EXECUTION_ACCOUNTING line; one next safe action
```

### 3.2 `OPUS5_ONE_CONSOLIDATED_REPAIR`

Only for the one consolidated repair after a complete independent audit (section 24.8) — never for a frozen
candidate, a second repair or one finding at a time.

```text
TASK_INTENT: REPAIR (the ONE consolidated repair of this candidate)
SEMANTIC_BOUNDARY: repair the complete set by root cause in one change on branch <branch> at head <sha>;
  the original contract is unchanged except for the defects; no opportunistic cleanup
STATE_PIN: PR <n> OPEN; head <sha> == local == origin; base <sha>; snapshot <source, time>; approval source if any
MODEL_RUNTIME_PROOF: <as 3.1>
ALLOWED_FILES: <exact files>; no new files unless named
INVARIANTS: <as 3.1; the original contract's invariants are unchanged by the repair>
BLOCKER_INVENTORY: <the COMPLETE audited P1/P2 set and any confirmed CI_GATE_BLOCKERS, verbatim, with identities
  and evidence>
VALIDATION_MATRIX: a regression proof per P1/P2 that fails before and passes after; for each CI_GATE_BLOCKER the
  confirmed correction with no suppression, dismissal or test weakening; then the full ladder of 3.1
GITHUB_AUTHORIZATION: one normal same-branch commit and push; new PR FORBIDDEN; amend/force FORBIDDEN;
  merge NOT AUTHORIZED; resolving review threads FORBIDDEN
FORBIDDEN: <as 3.1>; any change beyond the blocker set
STOP_CONDITIONS: a blocker cannot be reproduced; the repair needs files or authority outside the prompt; the
  finding disputes accepted design; head moved
HANDOFF: AGENT_OS_HANDOFF_V1 with before/after evidence per blocker; EXECUTION_ACCOUNTING line;
  next = the one whole-contract re-audit
```

### 3.3 `OPUS5_WRITER_RECOVERY`

Only for a recovery execution the controller dispatched under section 24.8 `WRITER_RECOVERY`.

```text
TASK_INTENT: RECOVERY of <IMPLEMENTATION | REPAIR> stage <n>
SEMANTIC_BOUNDARY: <the interrupted stage's boundary, unchanged>
STATE_PIN: disposition <D3 | D4> with evidence; checkpoint <published point K0 | K3 | K4, plus any K2 / K1 layers>
  = <PR n / remote head and tree; local commit and tree ids; uncommitted-content tree ids recorded by the interrupted
  execution>; prior execution <id, model> ended and cannot resume; open PRs <0 | exactly PR n>; snapshot <source, time>
MODEL_RUNTIME_PROOF: <as 3.1, with the §24.3 recovery selection and its D3/D4 evidence>; EXECUTION_ACCOUNTING
  <consumed, reserved (this execution), remaining>
ALLOWED_FILES: <the stage's exact files>
INVARIANTS: <the stage's invariants>
BLOCKER_INVENTORY: <the stage's inventory>; AUTHORSHIP_SET <every earlier writer of the lifecycle, surviving bytes or
  not, plus inherited authorship>
VALIDATION_MATRIX: re-prove every checkpoint component before the first mutation (fall back to the latest proven one;
  never reconstruct unpublished work); validate the whole final tree
GITHUB_AUTHORIZATION: <only the remaining publication steps the new grant names>; no duplicate PR;
  merge NOT AUTHORIZED
FORBIDDEN: <as 3.1>; repeating a completed publication step; re-creating a proven local commit
STOP_CONDITIONS: prior execution still active; checkpoint expectations of §24.8 unmet; no reserved recovery unit
HANDOFF: AGENT_OS_HANDOFF_V1 with the checkpoint used and the EXECUTION_ACCOUNTING line
```

---

## 4. Context and token efficiency

**Minimum sufficient context.** Read the authoritative setup files, the directly affected production/test files, the
immediate dependency interfaces and the relevant current PR/main evidence. Do not automatically read the whole
repository, every historical lesson, unrelated modules, stale archives, old prompts or generated output.

**Progressive disclosure.** Start with a narrow search. Expand only when a reference is unresolved, an invariant
crosses modules, a test exposes a dependency, or architecture cannot be proven locally — and say why.

**Context pins.** Use exact values: main SHA, branch, PR head, file paths, profile ids, digests, tests and the current
open-PR count. Never rely on conversational memory for live repository state.

**Report compression.** Keep full evidence in a temporary handoff file when it is long; return a compact evidence
block. Failure tails only, never full success logs.

**Tool-call efficiency.** Run one command at a time when command causality matters; batch only independent read-only
queries. Do not rerun a passed gate unless the relevant files changed, the head changed or new evidence invalidated it.
