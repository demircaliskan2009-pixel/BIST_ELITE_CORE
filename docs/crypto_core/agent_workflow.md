# crypto_core Agent Workflow v6.1

> Canonical, executable operating protocol for `crypto_core` inside `demircaliskan2009-pixel/BIST_ELITE_CORE`.
> The single canonical active authority is **section 24** (`CRYPTO_CORE_AGENT_OS_V1`, active content
> `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by `ASTRA_UNIFIED_AUDIT_CONTROL_PLANE_V1`,
> `GPT61_SOL_UNIFIED_AUDIT_CONTROL_PLANE_V1`, `CODEX_EXECUTOR_QUOTA_FALLBACK_V1`, the host/workflow closure in §24.3
> and the prospective `CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1`, subject to its §24.14 transition); sections 1-19 bind where
> they agree with it and section 24 wins on any conflict; sections 20-23 are HISTORICAL. **Doctrine
> precedence:** `AGENTS.md` (entrypoint and durable rails) → section 24 → host adapters (`CLAUDE.md` /
> `CLAUDE.local.md`, `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`,
> `.codex/skills/crypto-core-max-safe/SKILL.md`, `.codex/skills/crypto-core-executor-fallback/SKILL.md`)
> → prompting guides → companion procedure docs (`docs/crypto_core/agent_lessons.md`,
> `docs/crypto_core/agent_prompts/token_efficiency_v2.md`), which carry no routing, sizing, budget or merge
> authority.
> Anything under `.github/prompts`, `.github/skills`, `.github/instructions`, `.cursor/rules`, or other legacy
> surfaces is **overridden by this canonical doctrine** wherever they conflict (see §18). On any apparent
> conflict the **stricter safety rule wins**. This document contains **no secrets, credentials, API keys,
> exchange credentials, or live-trading instructions**, and instructs no real order flow.

## 1. Purpose

Persist one command-level, auditable workflow so every Claude / Codex / ChatGPT turn does the **maximum
safe bounded work per prompt** while preserving the crypto_core standard: **paper-first, deterministic,
fail-closed, audit-first, derivatives-first, governance-first, risk-bounded**. Active scope is
`src/crypto_core`, `tests/crypto_core`, `scripts/crypto_core`, `docs/crypto_core` only. BIST is historical
context — never implemented here.

## 2. Model / Tool Roles

Role summary only. The single `AUTHORITATIVE_ROUTING_MATRIX` — the active model/tool council — is section
24.3; audit tiers are section 24.4; runtime proof and effort are section 24.12. On any conflict, section 24
wins.

| Council member | Responsibility |
|---|---|
| **ChatGPT controller** | The `ACTIVE_CONTROLLER` (section 24.3) while section 24.7 `CONTROLLER_ROLE_RESOLUTION` keeps it as incumbent: controller and router, architecture adjudication, prompt compiler, evidence judge, live GitHub verification, the Sol audit preflight packet and the CI/status polling around audits, contradiction detection, merge-readiness judgement, exactly one next action; severity adjudication under section 24.4; an independent audit only as the last-resort non-protected fallback of section 24.4. |
| **Claude Opus 5.5** (`claude-opus-5-5`) — `PRIMARY_WRITER` | The `ACTIVE_PRIMARY_WRITER` (section 24.3) while section 24.7 `ROLE_SUCCESSION_RESOLUTION` keeps it as incumbent: primary deep semantic implementation and repair, with the repo-native navigation, dependency-tracing, mechanical, test and local-validation work of that same task. |
| **Claude Opus 5.6** (`claude-opus-5-6`) — `PRIMARY_WRITER` successor | Named prospective successor: only a separately authorized bounded qualification until section 24.14 `NAMED_SUCCESSOR_ACTIVATION` makes it the `ACTIVE_PRIMARY_WRITER`; no credit from Opus 5.5. |
| **GPT-6.2 Astra** (`gpt-6.2-astra`) — `SECONDARY_WRITER` | One whole implementation or repair stage, only when the controller routes it under section 24.3 `SECONDARY_ROUTE_SELECTION` (a recorded route reason plus an applicable human grant) and every section 24.3 activation gate holds; never an audit, never a Sol-family model, never an automatic switch. |
| **GPT-6.1 Sol** (`gpt-6.1-sol`) | Incumbent `ACTIVE_SOL_AUDITOR` (section 24.3) while the route state resolves to `PRE_ACTIVATION_VERIFIED` (section 24.7 `SOL_ROUTE_STATE_RESOLUTION`): PRIMARY independent auditor (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1`): READ_ONLY exhaustive whole-contract audit and whole-contract re-audit, and for protected work the protected T4 audit in the same execution (section 24.3 `PROTECTED_AUDIT_ROUTES`); an audit-only lane, never implementation, repair or routine status work. |
| **GPT-6.2 Sol** (`gpt-6.2-sol`) | Named prospective successor auditor: only a separately authorized bounded qualification before activation; the `ACTIVE_SOL_AUDITOR` with the role above only when the route state resolves to `POST_ACTIVATION_VERIFIED` (section 24.7) after the complete section 24.14 `GPT62_SOL_SUCCESSOR_ACTIVATION`. Never an executor. |
| **Claude Sonnet 5.5** (`claude-sonnet-5-5`) — `SECONDARY_AUDITOR` candidate | DORMANT per scope until section 24.14 `SECONDARY_AUDITOR_SCOPE_ACTIVATION` makes `ORDINARY` or `PROTECTED` effective; then an audit-only `PATH_A` auditor within that scope, routed under section 24.3 `SECONDARY_ROUTE_SELECTION`, while section 24.7 `ROLE_SUCCESSION_RESOLUTION` keeps it as that scope's incumbent. Never a writer. |
| **Claude Sonnet 5.6** (`claude-sonnet-5-6`) — `SECONDARY_AUDITOR` successor, per scope | Named prospective successor of each scope separately: only a separately authorized bounded qualification until section 24.14 `NAMED_SUCCESSOR_ACTIVATION` makes it that scope's `ACTIVE_SECONDARY_AUDITOR`; `ORDINARY` never reaches protected work; no credit from Sonnet 5.5 or across scopes. Never a writer. |
| **ChatGPT Work** | Substantial multi-step execution when a cloud browser/computer, many files, apps or evidence collection materially help; never governance authority. |
| **Dot** — `PERSISTENT_INTELLIGENCE` | Optional advisory context, evidence preparation, routine research and bounded read-only monitoring (section 24.9); never an auditor, dependency or authority in that role. |
| **Dot** — `CONTROLLER` successor | Named prospective exclusive controller: only a separately authorized bounded capability qualification until section 24.14 `NAMED_SUCCESSOR_ACTIVATION` and section 24.7 `CONTROLLER_ROLE_TRANSFER` make it the `ACTIVE_CONTROLLER`; then only within its demonstrated capabilities. Never an auditor, writer, fallback auditor, or merge, readiness, credential or capital authority. |
| **Deep Research** — `EXTERNAL_RESEARCH` | Load-bearing external research when the section 24.9 `RESEARCH_SUFFICIENCY_DECISION` requires it; advisory. |

GPT-6 Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`) and Codex GPT-5.6 Sol
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`) are no active lane, default, fallback or dependency (section 24.3).
GPT-6.2 Astra (`gpt-6.2-astra`) is a different model id, routable only as the `SECONDARY_WRITER`. GPT-6.1 Terra
(`gpt-6.1-terra`) is `EVALUATION_ONLY`.

Every serious prompt/report carries the runtime-proof block of section 24.12. Model strength is never proof.

### 2a. Independent audit rule

An implementation cannot self-satisfy the independent audit gate in the same context. Implementation and
audit are separate fresh-context, pinned-head tasks (section 24.4), and no model audits its own implementation
or repair. Current valid P1/P2 threads block. Outdated threads do not block code, but any resolution needs
explicit guarded closeout; human threads are never self-resolved.

## 3. Hard Rules

- crypto_core only; **no BIST implementation leakage** (BIST is historical context).
- **One open PR at a time.** The controller verifies live (`gh pr list --state open`) at the start of every task.
- **No direct push to `main`.** No force-push. No branch deletion unless the authorized command says so.
- **Standard merge only** (no squash/rebase). **No merge without explicit human authorization naming the PR and the exact command.**
- **CI `pending` / `queued` / `in_progress` / `no checks reported` is NOT_READY** — the ChatGPT controller polls the exact head to terminal or records a bounded-timeout snapshot (section 24.5 `HANDOFF_OWNERSHIP`). Never treat a startup window as green.
- **CI not registered (no run created for a fresh head): diagnose before re-triggering.** Prove it from `gh run list` / commit `check-runs` and classify (`ACTIONS_DELAY_OR_GITHUB_INFRA` vs trigger/path/ref issue). At most **one** empty re-trigger commit (`chore(crypto-core): retrigger …`), and **only** with explicit user/controller authorization. Never loop no-op commits.
- **Branch naming:** feature slices → `feature/<crypto-core-scope>-prN`; setup/docs → `chore/<crypto-core-scope>-prN`; repair stays on the **same branch** for the same PR. (Older `product/*` naming is superseded.)
- **Setup/doctrine changes are never mixed into a feature PR.** Feature PRs touch `src/`/`tests/` product code; setup PRs touch docs/config only (`AGENTS.md`, `docs/crypto_core/**`, `.codex`, `.vscode`, `.cursor`, `.github` docs, `scripts/crypto_core` audit tooling). See §17.
- **The independent audit (section 24.4) is a separate gate**, and automated PR review comments arrive asynchronously — an implementation/repair turn ends at its authorized publication and exact-head handoff (section 24.5 `HANDOFF_OWNERSHIP`); it does not poll CI to terminal, does not block waiting for review, and holds no mutation authority after the handoff. The controller owns remote CI/CodeQL polling, failure classification and the audit preflight.
- Every repo-state claim must be **git/gh/test-verifiable** (never from memory). Unproven → mark `UNKNOWN`.
- **Same-branch repair only**, as a repair stage that section 24.8 `REPAIR_PATH_DECISION` admits (one consolidated
  repair by default), for the complete valid blocker inventory of its opening audit or re-audit: every valid in-scope material P1/P2 and every
  independently confirmed `CI_GATE_BLOCKER` (section 24.4 `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1`); either kind alone
  opens it, with the applicable action authorization. Stop on unsafe scope expansion.
- No live/private API, real orders, order routing, scheduler, auto-loop, connector/readiness, runtime/orchestrator, or shadow/live unless **explicitly scoped and separately designed**.
- No hidden IO/env/random/wall-clock/threading/subprocess in product code unless explicitly scoped.
- No `gh pr review --approve` (self-approval) ever.
- **Digest-boundary rule (recurring P1 class):** any consumer of a digest-carrying object must recompute the upstream digest via the **public serializer** (remove the self-digest field, canonical JSON `sort_keys=True, separators=(",",":"), ensure_ascii=True, allow_nan=False`, SHA-256) and **reject mismatch before READY/ADMITTED/ACCEPTED**. A matching id is never sufficient; a forged/non-serializable upstream must hit the `*_mismatch` path, never a raw `TypeError`. Tests must include a tampered-field case.

### Dependabot collision prevention

- Scheduled Dependabot version-update PRs are disabled for all currently configured ecosystems using
  `open-pull-requests-limit: 0`.
- This does not disable Dependabot alerts or security-update PRs.
- Normal dependency version updates are admitted only through a dedicated controller-selected maintenance
  slice.
- Dependency maintenance requires zero pre-existing open PRs and follows normal topic-branch, validation,
  audit and explicit merge-authorization gates.
- Scheduled version updates must not be temporarily re-enabled while an active crypto_core PR exists.
- An automatically generated security-update PR is treated as an externally generated urgent input requiring
  controller triage.
- A security-update PR does not silently waive one-open-PR and does not authorize concurrent implementation.
- No dependency update is performed by this governance PR.
- No security finding is being dismissed or ignored.

## 4. Standard PR Lifecycle

The lifecycle, prompt budget and fixed-point stop are section 24.8. The sequence:

1. The ChatGPT controller compiles one serious prompt (section 24.6) for one semantic boundary (pinned
   expected `main` HEAD, "open PRs: none").
2. The routed implementer runs the **Implementation Loop** (§5) → opens one draft PR → hands off its exact head.
   The controller verifies natural CI, CodeQL and reviews to terminal.
3. One exhaustive fresh-context independent audit — on an eligible section 24.3 auditor route
   (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1`), which for protected or control-plane work is a `PROTECTED_AUDIT_ROUTES`
   route; for non-protected work only, the recorded section 24.4 fallback — returns the complete material P1/P2 set
   (§8).
   It is admitted on terminal green exact-head CI, or as a first audit in `REPAIR_ONLY` mode under
   `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` (section 24.4).
4. If it found material P1/P2, or independently confirmed a `CI_GATE_BLOCKER`: ONE consolidated repair (§6) on
   the same branch, then — once every required check on the repaired head is terminal green — exactly ONE
   whole-contract re-audit to the same standard. Any genuine material P1/P2 left → section 24.8
   `REPAIR_PATH_DECISION`, whose default `FIXED_POINT_STOP` rejects and freezes the candidate. P3 never blocks
   merge.
5. Controller governance closeout, outside the specialist prompt budget (section 24.8): the controller verifies
   live state; the human gives exact-head merge authorization; the **Closeout/Merge Loop** (§7) runs only from
   that authorization.
6. **Post-Merge Verification** (§12), then the next action (§15).

## 5. Implementation Loop

```
# precheck on updated main — for base / SHA proof ONLY; main is never edited or committed on
git fetch origin
git switch main
git pull --ff-only origin main
git rev-parse HEAD                         # MUST equal the prompt's expected SHA
git status --short --branch                # MUST be clean + in sync
# Controller STATE_PIN must show zero open PRs on the current base. Refresh it if stale or contradicted.

# create + switch to a topic branch BEFORE any patch/commit/push (never edit/commit on main)
git switch -c <topic-branch>               # feature/<crypto-core-scope>-prN (feature) or chore/<crypto-core-scope>-prN (setup/docs)
git status --short --branch                # confirm: on the topic branch, clean
# patch only after this point
```

This precheck is the section 24.5 `WRITER_ENTRY_DECISION` `FIRST_START` start state; a controller-prepared isolated
checkout already on the topic branch at that base, with no commit of its own, replaces the branch creation. A
continuation, resumption or repair starts from the state that decision names instead and performs only the actions its
`REMAINING_WORK` class still needs; an administrative publication recovery runs only its own terminal branch there.

**Branch invariant (implementation mode — always holds):**
- `main` is checked out **only** for precheck / base-SHA proof — never edited, never committed on.
- The routed writer (the `PRIMARY_WRITER`, or a section 24.3 `SECONDARY_WRITER`) **creates and switches to a topic
  branch** (`git switch -c <topic-branch>`) before the first edit.
- **All commits and pushes happen on the topic branch**; never `git commit` on `main`, never push to `origin/main`.
- The one draft PR is opened **from the topic branch into `main`**
  (`gh pr create --draft --base main --head <topic-branch>`); ready-for-review needs its own authorization.

Then (all on the **topic branch**): bounded read (named files only, no broad scan) → design → the largest
safe semantic closure inside the allowed files (section 24.8) → self-audit (scope / digest re-proof /
provenance / strict-Decimal / fail-closed / no hidden IO / paper-safety triple) → the ladder that section 24.5
`VALIDATION_LADDER_DECISION` derives from the exact changed scope (executable scope: targeted tests → relevant suite →
**full helper after meaningful changes** → `git diff --check`; Markdown-only scope: its Markdown ladder, the product
test ladder `N/A`) → scoped `git add <paths>` →
commit (on the topic branch) → push (the topic branch) → `gh pr create --draft --base main --head <topic-branch>` →
report the local evidence (§10). The controller polls CI to terminal (§3) and collects threads (§8). **No merge.**

## 6. Consolidated Repair Loop

- A repair runs only as a stage that section 24.8 `REPAIR_PATH_DECISION` admits — one consolidated repair by
  default, a further one only under an applicable `ADDITIONAL_REPAIR_AND_REAUDIT` grant: it repairs the COMPLETE
  audit blocker set by root cause in one change, never finding-by-finding, and never touches a frozen candidate
  outside such a grant.
- Precheck first: re-prove the section 24.5 `WRITER_ENTRY_DECISION` case the controller names, never one fixed
  clean-head test. An initial `REPAIR` starts from the clean exact audited head (branch + `HEAD == expected SHA` +
  clean tree + exactly one open draft PR + changed files ⊆ scope). A `SAME_EXECUTION_RESUMES` or
  `AUTHORIZED_CONTINUATION` of an admitted repair stage starts from its exact preserved or transferred state — the
  exact authorized repair diff, its tree-bound validation evidence or its pending publication, with ownership,
  authority, lineage, scope and settled operations re-proven — and continues that same repair, never a second one.
- Pin PR number and expected head; repair **only the named blockers**, **same branch only**, bounded to named files.
- For product scope, **test-only by default**; touch production only if a **new failing test proves a real defect**, and only inside the named module. If test-only, prove `git diff <prev> HEAD -- src/` is **empty**. A confirmed `CI_GATE_BLOCKER` (section 24.4) is corrected only by the authorized change its confirmation names, inside the allowed files, proven by the existing tests plus any targeted test the contract needs and by the required check turning green; never by alert dismissal, suppression, test or check weakening, waiver or a dummy change.
- Perform only the steps its section 24.5 `REMAINING_WORK` class still needs, in this order: re-validate fully on the ladder that section 24.5 `VALIDATION_LADDER_DECISION` derives from the repaired candidate's exact changed scope (executable scope: targeted → relevant suite → full helper `PYTEST_EXIT=0` → `git diff --check`; Markdown-only scope: its Markdown ladder, the product test ladder `N/A`) → scoped add → commit → push same branch (the existing draft PR updates) → hand off the repaired head for controller CI
  verification. **No merge.**

## 7. Closeout / Merge Loop

Run **only** from an explicit closeout prompt that names the PR and the exact authorized command.

- Re-prove freshly (no memory): `HEAD == authorized SHA`; `state == OPEN`; `mergeable == MERGEABLE`;
  `mergeStateStatus == CLEAN`; changed files == expected set; CI terminal green/skip; exactly one open PR;
  zero unresolved valid review threads.
- Resolve **only** review threads explicitly named in the closeout prompt, and **only after** proving the
  fix exists in source at the current HEAD (line-cited). Never self-resolve otherwise.
- Merge with the exact authorized command (standard `--merge`, `--delete-branch=false`).
- **On 502/timeout/empty output: do NOT blind-retry.** Verify first:
  `gh pr view <#> --json state,mergedAt,mergeCommit,mergedBy,headRefOid` and `git rev-parse origin/main`.
  If `MERGED` → continue to §12. Else report `MERGE_TRANSIENT_NOT_MERGED` and stop.
- If the PR is **already MERGED** before the merge command (stale prompt) → no-op, verify main contains the merge commit, continue to §12.

## 8. Codex Review Protocol

- The independent audit (the `ACTIVE_SOL_AUDITOR` by default, section 24.4) is exhaustive and materiality-aware
  (`COMPLETE_BLOCKER_COLLECTION`, `AUDIT_MATERIALITY_BOUNDARY_V1`): it returns the complete current material P1/P2
  set of the declared contract in one pass, never one finding at a time.
- Automated Codex PR review comments run **asynchronously** after a push and are review threads for controller adjudication, not the routed independent audit; findings may not exist when the executor's turn ends. The controller collects reviews and threads at terminal CI, records their exact-head status, and refreshes them at merge preflight.
- Inspect via GraphQL: `reviewThreads(first:n){ nodes{ id isResolved isOutdated path line comments } }` + `reviews`.
- The auditor emits the report in §10. ChatGPT relays the complete valid material finding set (with thread IDs) and every confirmed `CI_GATE_BLOCKER` in the consolidated repair prompt (section 24.8); the executor does not wait in-turn for review.

## 9. ChatGPT Controller Gate

ChatGPT independently re-verifies live GitHub state (head SHA, files, checks `name=conclusion`, threads,
open-PR rule) before any verdict, and issues exactly one next prompt. Merge authorization must name the PR
and the exact standard-merge command. ChatGPT emits the verdict format in §10.

## 10. Required Report Formats

**Implementer (every task) — fixed fields, all repo claims git/gh/test-verifiable:**
```
RESULT / PR / HEAD_SHA / BRANCH / FILES_CHANGED / COMMITS / VALIDATION / CHECKS /
REVIEW_THREADS / SCOPE_CONFIRMATION / FINAL_GIT_STATUS / BLOCKERS / NEXT_SAFE_ACTION
```
The **last** element of every implementer task message is a single self-contained, copy-paste **ChatGPT handoff
code block** (repo; PR number/state; branch/head SHA/base SHA; files changed; commits; checks; review
threads; validation commands+results; open-PR state; exact `gh`/`git` verification commands). No full logs
(failure tails only); no uncited state.

**Independent auditor (review):**
```
VERDICT / AUDIT_MODE / P1_BLOCKERS / P2_BLOCKERS / CI_GATE_BLOCKERS / NON_BLOCKING_NOTES / MERGE_READINESS /
REQUIRED_REPAIRS_IF_ANY
```
(`AUDIT_MODE` and `CI_GATE_BLOCKERS` follow section 24.6 `COMPACT_AUDIT_HANDOFF`.) The implementer's `CHECKS` field is
the publication-time snapshot only; terminal CI belongs to the controller (section 24.5).

**ChatGPT (controller verdict):**
```
VERDICT / PROOF / REASON / NEXT_PROMPT
```

## 11. Merge Gate

Merge only if **all** are true (each freshly proven):
HEAD == authorized SHA · PR `state == OPEN` · `headRefOid == authorized SHA` · changed files == expected
set · exactly one open PR (this one) · CI checks terminal **green or accepted skip only** (no
pending/queued/in_progress/no-checks) · zero unresolved valid review threads · working tree clean · any
test-only repair proven to have no `src/` change · no forbidden-scope surface (§16) · no protected-contract
weakening · explicit human authorization with PR + exact command. Any miss → stop with proof, do not merge.

## 12. Post-Merge Verification (exact commands)

```
git switch main
git pull --ff-only origin main
git rev-parse HEAD                                                   # == merge commit SHA
python -m ruff check  src/crypto_core tests/crypto_core scripts/crypto_core
python -m ruff format --check src/crypto_core tests/crypto_core scripts/crypto_core
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/crypto_core/run_full_tests_logged.ps1   # require PYTEST_EXIT=0
git diff --check
git status --short --branch
gh pr list --repo demircaliskan2009-pixel/BIST_ELITE_CORE --state open --json number,title,headRefName,baseRefName,url   # expect []
```
In a closeout that section 24.5 `POST_MERGE_LOCAL_SUITE_DECISION` binds, the full-suite line runs only as it admits:
as written in its serial cases; in its `QUALIFIED_N7` case alone, replaced by the same wrapper with literal
`-Shards 7` and its 24.5 success proof; and not at all while it holds, has completed or blocked the step, or lacks
the launch's own authority. The serial full-suite log is UTF-16 and may not carry the `N passed` line; its
authoritative success signal is
**`PYTEST_EXIT=0`**. Full crypto_core tests run **only** via `run_full_tests_logged.ps1` (never bare full
pytest); targeted runs via `scripts/crypto_core/run_logged_command.ps1`; commands one at a time; scoped
`git add` only.

**Opt-in local sharded run (diagnostic unless section 24.5 admits it).** The wrapper without arguments stays the
default and the local full-suite proof — this section, section 24.5 and every closeout read its `PYTEST_EXIT` — except
for the one post-merge step that 24.5 `POST_MERGE_LOCAL_SUITE_DECISION` gives a qualified profile. That serial run
also writes a passive per-test trace (`PYTEST_TRACE`, `scripts/crypto_core/local_shard_evidence.py`) that changes no
selection, outcome, warning or exit status. `-Shards N` (explicit only, N written as one of the whole numbers 2..8;
any other value, a fractional one included, is refused before anything is looked up or started) is still one
validation command: one orchestrator runs a plugin-free collection of the whole suite and N workers, each running the
serial invocation on the whole test files `scripts/crypto_core/ci_shard_plan.py` assigns it, with its own log, cache,
basetemp and temp directory under `SHARDED_RUN_ROOT`. It checks processors, memory and disk before it starts, owns
every process before that process runs (started suspended and assigned to a job object on Windows; on Linux started in
its own session, under an orchestrator that is the child subreaper of all it starts and the parent of no other living
process, so a descendant in a session of its own stays contained; any other host is refused) and kills one it cannot
own, joins them all, stops at 120 minutes, and on interruption, SIGTERM, a failed launch or the timeout terminates only
what it started, the descendants of processes that already exited included, checking after its last termination
that nothing it owned is still alive. It prints every exit separately — `COLLECT_PROCESS_EXIT`,
`SHARD_kk_PROCESS_EXIT`, `SHARD_kk_RUNNER_EXIT`, `ORCHESTRATOR_EXIT`, `VERIFIER_EXIT`, `SHARDED_DECISION`,
`WRAPPER_EXIT` — and never a `PYTEST_EXIT`; worker output it forwards is prefixed with the worker's name and escaped,
so no worker text can stand as a status line.

- Success is `SHARDED_DECISION=PASS` only: orchestrator, verifier and wrapper exit 0, and the verifier, reading only
  the run's own evidence, finds: a complete receipt bound, before the first process and after the last, to tested
  inputs unchanged by the run and still current (the git tree of the working state with untracked files, kept
  separately from the raw bytes of every tracked and untracked file and of every ignored file Python could import,
  pytest could collect or pytest reads to decide what it collects; an index flag that can hide a change, such as
  assume-unchanged or skip-worktree, or an unmerged entry is refused); every process contained, with its process id
  and start and end inside that binding, exited 0 with its canonical invocation, logs and traces matching their
  recorded digests, and no process it owned still alive at the end; every worker of this run, interpreter, installed
  distributions and environment; each worker's collection equal to the independent one (same files in the same order,
  same tests per file; inner-file order differences such as hash-ordered parametrization are reported, never sorted
  away); each worker running its nonempty plan share exactly once, in its own collection order, with exactly the
  setup/call/teardown records pytest's run protocol produces, each with the reason its skip, xfail or xpass carries,
  and only passed, skipped, xfailed or xpassed outcomes (a skip or xfail pytest reports from a teardown is kept and
  leaves the outcome of setup and call); and the shares covering the collection exactly once. Missing, malformed,
  stale, conflicting, incomplete or failed evidence is `FAIL`. Nothing is rerun, retried, waived or combined across
  runs.
- A sharded result is diagnostic except as 24.5 `POST_MERGE_LOCAL_SUITE_DECISION` admits it: it replaces no
  pre-publication `PYTEST_EXIT=0`, is never counted as a `PYTEST_EXIT`, and no local report is ever hosted CI evidence;
  any other shard count or unqualified profile stays diagnostic, and the wrapper's help and the evidence module's text
  describe the tool's default and grant no authority. Qualifying a profile (as 24.5 `N7_PROFILE_QUALIFICATION` defines
  it, `FILE_WEIGHT_MS` and the planner included) needs a serial run and a sharded run of the same working tree for
  which `python -m scripts.crypto_core.local_shard_evidence compare --serial-trace <PYTEST_TRACE> --run-root
  <SHARDED_RUN_ROOT>` reports `LOCAL_SERIAL_SHARDED_EQUIVALENCE=EQUIVALENT`: the same tests with the same outcome,
  phase records and skip or xfail reason in each phase, node by node, from serial records held to the same rules (a
  reason may differ only where it genuinely names the run's own isolated basetemp or a path under it; a sibling path,
  another run's path, a path that may climb out of the basetemp or literal placeholder text still differs).
- Requalify after any change to that profile; to a conftest, test-module imports between files, fixtures memoised
  across files or other process-wide state tests share; or after any disagreement between sharded and serial results.
  Whether one applies is decided from content before each launch (24.5 `POST_MERGE_LOCAL_SUITE_DECISION`).
- Residual risk: a worker sees only the files of its own share, in order, so a test whose outcome depends on state
  left by an earlier file of another share can differ from the serial run; a comparison detects that only for the
  tested inputs and the grouping it compared, so a closeout relies on it only while both continue (24.5). Each worker
  rebuilds the cross-file memoised fixtures its first dependent file needs, which costs time, not outcomes.
- Recovery and rollback: on `FAIL`, read the verifier sections and the worker logs under `SHARDED_RUN_ROOT` and run
  the serial wrapper — in a closeout only as 24.5 `POST_MERGE_LOCAL_SUITE_DECISION` admits, after the failure's
  cause is disposed; `python -m scripts.crypto_core.local_shard_evidence verify --run-root <SHARDED_RUN_ROOT>` can be
  repeated while the tested inputs are unchanged. Omitting `-Shards` is the rollback.

## 13. Stop Conditions (hard — stop with proof, no mutation)

Wrong repo · non-crypto_core scope · unexpected PR/head (HEAD ≠ expected SHA) · more than one open PR when
creating a PR · dirty overlapping files not owned by the task · requested repair outside allowed files ·
live/private/order/scheduler/connector/runtime/shadow/live leakage · hidden IO/env/random/subprocess not
scoped · failing required validation / full helper · unresolved valid review thread at the merge gate ·
pending CI at the merge gate · direct main push · force push · self-approval · merge without exact human
authorization · external/current fact required (→ return the exact question for the section 24.9
`RESEARCH_SUFFICIENCY_DECISION`).

## 14. Warning-Not-Stop Conditions (proceed, but note)

Transient `gh`/API 502/timeout (verify state once, continue) · CI `no checks reported` immediately after
push (startup window — keep polling) · `gh pr checks` non-zero exit while checks pending (not a failure) ·
`mergeStateStatus: BLOCKED` solely from unresolved threads on an otherwise green PR (expected pre-merge) ·
ruff auto-reformat of your own new files / `F401` (format-then-check, continue) · unrelated dirty files not
owned by the task (do not stage/revert; report and scope around) · UTF-16 full-suite log (rely on
`PYTEST_EXIT`).

## 15. Next-Slice Selection Rule

ChatGPT selects exactly one bounded slice that maximizes edge-to-money product value along the chain
`StrategySpec → LBR → PIT/DataRequirement → DecisionLedger → EvidenceStore → BacktestAdmission → Replay →
PaperSleeve → Promotion → Allocator → ExecutionSim`, with: one coherent theme · bounded named files ·
independent-safe · testable · current repo/PR state proven · no hard-gate violation · paper-first (no
live/order/scheduler stage). Prefer the largest safe semantic closure that unlocks the next bridge (section 24.8);
one open PR only. Current integration-first slice sequence (paper-trading DONE definitions + next-PR order +
overengineering guardrails) is the addendum `docs/crypto_core/paper_trading_phase_map.md` (PRDV4 remains
the authority). After `SETUP_STATUS=CLOSED_FROZEN` the default next action is product work (section 24.14).

## 16. Forbidden Scope

Forbidden unless explicitly authorized and separately designed: live/private API; credentials/secrets/API
keys; real orders; order routing; scheduler; auto-loop; connector/readiness; runtime/orchestrator;
shadow/live execution; fills; PnL; positions; venue/order-id surface; persistence/file/network/env IO added
to product code; backtest/replay engine unless that is the objective; EvidenceStore/persistence unless that
is the objective; **any BIST behavior**. This document and any future prompt must never include account
tokens, credentials, exchange keys, private local machine configuration, or live-trading/real-order
instructions.

## 17. Controlled Self-Improvement Loop

Lessons are persisted, not improvised. Full procedure + the running ledger live in
`docs/crypto_core/agent_lessons.md`. Summary:

- Each real **P1/P2** (Codex finding, CI failure, post-merge defect) emits a `LESSON_CANDIDATE` in the
  ChatGPT handoff block, citing `PR #<n>` + `commit <sha>` + the failure mode / asserting test.
- ChatGPT **triages** durability/generalizability/proof; transient branch/CI/commit state is never a lesson.
- Accepted lessons are added to `agent_lessons.md` **only in a separate setup PR** (`chore/<scope>-prN`),
  never mixed into a feature PR, and after `SETUP_STATUS=CLOSED_FROZEN` only under a legal reopen reason
  (section 24.14).
- **No lesson may weaken a safety gate (§3, §16).** No automatic self-modification during feature PRs. Stale
  or conflicting instructions are removed or repointed to canonical doctrine.

## 18. Doctrine Precedence & Legacy Surfaces

Active-work doctrine precedence: **`AGENTS.md` → section 24 of this file → the host adapters (`CLAUDE.md` +
untracked local `CLAUDE.local.md`, `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`,
`.codex/skills/crypto-core-max-safe/SKILL.md`, `.codex/skills/crypto-core-executor-fallback/SKILL.md`) → the
prompting guides**, with
`docs/crypto_core/agent_lessons.md` as a lessons companion that holds no authority. On conflict section 24
wins, and between safety rules the **stricter safety rule wins**.

Legacy / secondary surfaces — `.github/prompts/*`, `.github/skills/*`, `.github/instructions/*`,
`.github/agents/*`, `.cursor/rules/*`, and any BIST/PRDV3 material — are **historical or assistant-specific
and are overridden by the canonical doctrine above wherever they conflict**. In particular, legacy names that
imply scheduler/deployment/live/order-routing surfaces do **not** authorize any such behavior in crypto_core
(paper-first, no scheduler/auto-loop, no live/order routing — §3, §16). MCP is opt-in/manual and **none** is
enabled by default (`.vscode/mcp.json` declares no servers); any future server must be pinned, read-only/local,
and explicitly approved. Terminal/git/`gh`/pytest/ruff are the source of truth; editor extensions are helpers
(`.vscode/extensions.json` lists recommendations only and installs/uninstalls nothing).

## 19. Deep Research & GitHub Connector Protocol

Deep Research is the **external / current-fact + architecture-benchmark** tool; full protocol in
`docs/crypto_core/deep_research_protocol.md`. Summary (the doc binds on conflict):

- **Use for:** exchange/API/Deribit docs, rate limits, fee/funding/margin/liquidation behavior;
  legal/regulatory/custody/security facts; competitor/benchmark research (Freqtrade, Hummingbot,
  OctoBot, Jesse, institutional patterns — lessons only, no blind copy); academic/microstructure /
  safe-execution / readiness-gate research; PRD/roadmap alignment vs external benchmarks;
  overengineering detection (artifact proliferation vs end-to-end wiring); defining paper-trading DONE
  / shadow DONE / live-readiness gates.
- **Do NOT use for:** local repo state, CI polling, PR merge/readiness source-of-truth, local
  implementation repair, routine unit-test/ruff debugging, branch hygiene, replacing the independent P1/P2
  audit, or replacing the GitHub-connector final gate.
- **Combined repo+external review (connector chat):** cite both external sources and repo evidence;
  label every statement as exactly one of `REPO_EVIDENCE` / `EXTERNAL_EVIDENCE` / `INFERENCE` /
  `UNKNOWN`; never infer live repo state without GitHub evidence; **Deep Research is strictly read-only
  — it never mutates repo/GitHub state (branch/file/commit/push/PR/comment/thread-resolve/workflow-rerun/
  merge/auto-merge), even when the underlying work is authorized**; connector repo evidence is read-only
  research input only; distinguish official docs/papers from weak sources; output bounded PR-level
  recommendations, not vague strategy.
- **Routing:** ChatGPT decides whether research runs under the section 24.9 `RESEARCH_SUFFICIENCY_DECISION`; an
  executor does not call it and returns the exact question when blocked by a current/external fact; the
  `ACTIVE_SOL_AUDITOR` stays the primary independent audit (section 24.4) and protected audit follows section 24.3
  `PROTECTED_AUDIT_ROUTES`; the GitHub connector stays the source-of-truth state gate; Deep Research is research/advisory, **never an
  executor lane and not merge authority** — any authorized mutation is routed by the controller to
  Claude/`gh` or the GitHub connector, never executed by Deep Research.
- **Triggers:** exchange/API/funding/fees/limits/microstructure/custody/regulation/security,
  Deribit/readiness/live/shadow decisions, PRD/roadmap-vs-external-benchmark questions,
  overengineering-vs-underbuilding decisions, top-bot/framework comparison and defining paper/shadow/live DONE
  gates are load-bearing external questions: `DEEP_RESEARCH_REQUIRED` when no sufficient verified current
  evidence answers them, otherwise `REUSE_EXISTING_EVIDENCE` (section 24.9). `DEEP_RESEARCH_NOT_REQUIRED` for pure local implementation,
  tests/ruff/CI, PR/check/thread status, repo-only state, and already-documented internal doctrine.
- **Output contract:** `RESULT / VERDICT / SOURCE_QUALITY / REPO_EVIDENCE / EXTERNAL_EVIDENCE /
  WHAT_IS_PROVEN / WHAT_IS_INFERRED / WHAT_IS_UNKNOWN / OVERENGINEERING_AUDIT / PRD_ALIGNMENT /
  NEXT_PR_RECOMMENDATIONS / RISKS_TO_AVOID / DEEP_RESEARCH_FOLLOWUP_NEEDED`.
- **Misuse prevention (hard):** Deep Research must never justify skipping tests/CI/audit, authorize
  live/private API/order routing or any §16 forbidden surface, weaken a §3 fail-closed gate, replace
  explicit per-PR merge authorization, or produce broad PRD rewrites unless the controller asks.
  External best practices that conflict with repo safety doctrine are **proposals only** — the stricter
  safety rule wins.

## 20. HISTORICAL / SUPERSEDED BY GPT-5.6 ROUTING DOCTRINE - Fable 5 era

Fable 5 (`claude-fable-5`) is available as a model tier for the local Claude agent. **Model strength is not
proof**: no lane — however strong — replaces evidence, tests, CI, Codex review, the GitHub-connector final
gate, or explicit per-PR merge authorization. Official Fable 5 limits / quota / safety-routing / pricing are
**UNPROVEN** in this repo — treat availability limits as a user-reported operational constraint and never
state official policy without proof.

**As of 2026-07-07, Fable 5 availability is NO LONGER ASSUMED.** §20 applies only opportunistically when
Fable 5 happens to be present; no plan, prompt, schedule, or roadmap step may depend on it. Whenever Fable 5
is absent, **§21 (Post-Fable Operating Model) governs routing** — same hard gates, re-routed lanes.

### 20.1 Lane routing — Fable 5 / Opus 4.8 / Fast Auto / Codex / Connector / Deep Research

- **Fable 5 — premium high-reasoning lane (use FIRST when available).** Route to Fable 5: repo-wide
  reasoning/design; Stage-4 governance and design (especially `PaperStage4ComparisonEvidence` design and the
  first authorized `compare_stage4` use planning); Decimal-vs-float correctness; fail-closed semantics;
  digest/provenance correctness; adversarial P1/P2 audits; reasoning about CodeQL/Codex findings;
  readiness/live/Deribit overclaim audits; artifact-boundary reviews; cross-document contradiction
  detection; phase-order decisions; high-risk prompt generation; workflow/router redesign; final semantic
  review before the connector gate. Deliberately spend Fable 5 budget on this class of work.
  **Never spend Fable 5 on:** `git status` / `gh pr view` / `gh pr checks` / CI polling; ruff/format-only
  runs; simple pytest loops; standard merge / post-merge verification; trivial typo fixes; mechanical docs
  edits; routine file search; output formatting. The scarce-window spirit of `LANE:FABLE-ARCH`
  (`agent_prompts/token_efficiency_v2.md`) carries over unchanged; this section **supersedes its
  consult-only framing** — when routed here, Fable 5 may run as the full local executor (tools, patches,
  PRs) under all existing gates.
- **Opus 4.8 (xhigh) — implementation / repair / fallback lane.** Bounded validation-module implementation;
  complex repair after Fable/Codex/CodeQL findings; **fallback whenever Fable 5 is unavailable, blocked, or
  quota-exhausted**; long implementation loops where Fable 5 would be too expensive; same-turn same-branch
  repair loops within one PR.
- **Fast Auto / Sonnet — mechanical lane.** Git hygiene; CI polling (bounded one-shot snapshots, never
  `--watch`); `gh` checks / review-thread proof; ruff/format/test execution; standard merge and post-merge
  verification; status reports; branch closeout; non-semantic docs mechanics.
- **Codex — independent audit / second-opinion lane.** Read-only adversarial P1/P2 audit and second opinion
  on Claude-authored PRs; workflow/prompt consistency audit; repair suggestions only after evidence.
  **Never** patches the same PR concurrently with Claude; Claude prompt grammar and Codex prompt grammar are
  **never mixed** in one prompt; Codex is not the primary implementation lane while Fable/Opus is available;
  Codex never merges (§2, §2a, §8 bind unchanged).
- **GitHub connector — source-of-truth FINAL merge-readiness gate.** Mandatory before merge authorization —
  **never waived**: re-verifies PR metadata, head, files, checks, reviews, threads, and code scanning. If
  the connector app itself is unavailable, the **same** final gate runs via `gh`-native commands (the §2
  "GitHub connector / gh-native fallback" role) — a fallback of **mechanism**, never a waiver of the gate.
  Required even when a PR touches no connector/readiness code. It is separate from readiness/connector
  **probes**, which may remain `NOT_RUN_UNPROVEN_NO_SAFE_SCRIPT_FOUND` when no safe offline script exists.
- **Deep Research — external/current-fact lane (§19 binds).** Only for external / current / high-stakes
  facts: exchange APIs, Deribit docs, fees, rate limits, funding/basis/carry, microstructure, regulation,
  custody/security, live readiness, current tool behavior, official model/tool policy. Never for
  repo-internal deterministic implementation where the repo already defines the contract.

### 20.2 Claude and Codex Setup Auto-Use Doctrine

- **Claude** sessions in this repo auto-load `CLAUDE.md` and the untracked `CLAUDE.local.md` at session
  start (locally proven by session context); `.claude/settings.local.json` + `.claude/hooks/**` are
  untracked local defense-in-depth. Workflow docs are **not** auto-loaded — prompts must still name them.
- **Codex** bootstraps from `AGENTS.md` and `.codex/skills/crypto-core-max-safe/SKILL.md` (read-only audit
  default, no concurrent patching with Claude, no merge, P1/P2/P3 classification, forbidden-surface audit,
  one-open-PR + connector-final-gate discipline all live there and here).
- **AUTO_SETUP_LOADING_PROOF: PARTIAL.** Repo-local files are the enforceable mechanism; app-global
  automatic loading is not claimed beyond the evidence above. Every serious prompt therefore includes an
  explicit READ list (`AGENTS.md` + the relevant sections of this file + task files); the §20.5 templates
  encode this.

### 20.3 PR lifecycle (lane-annotated; all gates unchanged)

Design (Fable 5) → implementation PR (Opus 4.8; Fable 5 for the hardest contract work) → adversarial audit
(Fable 5; Codex where useful or requested) → **GitHub-connector final gate** → explicit per-PR user merge
authorization → standard head-pinned merge + post-merge verification (Fast lane). One open PR at a time; CI
`pending` is NOT_READY — poll to terminal with bounded snapshots (never `--watch`); §3 / §11 / §13 / §16
bind unchanged for every lane.

### 20.4 Next-slice routing (SUPERSEDED 2026-07-07 — see §21.6)

This subsection's roadmap ("after PR #314") is complete and historical: #316 (`PaperStage4ComparisonEvidence`,
Decimal-authoritative retention verdict), #317 (`PaperStage4CompletionDecision` v1 — BLOCKED completion,
`prdv4_stage4_complete=False` structural), #318 (`PaperAttestedOperationalDayEvidence`), and #319
(`PaperAttestedOperationalThirtyDayGateDecision`) are all MERGED. The current roadmap lives in **§21.6**
(next: `PaperStage4CompletionDecisionV2`, Path A conservative). No live/shadow/Deribit/Stage-4 completion
without separate authorization — unchanged.

### 20.5 Future Prompt Templates (Fable-era; historical, superseded by §21.7 post-Fable skeletons)

**Fable 5 (high-reasoning design/audit/governance):**
`TASK` (design/audit/governance objective) · `MODEL: Fable 5 — STOP_WITH_PROOF if not; report actual model`
· `STATE_TO_VERIFY` (main SHA, merged PRs, open-PR count) · `READ` (setup files first: `AGENTS.md`,
`agent_workflow.md` §§ relevant, named task files) · ask for broad repo scan **with justification**,
contradiction detection, model/tool routing decision, P1/P2 classification, exact next action ·
`FORBIDDEN: implementation unless explicitly authorized` · report includes `FABLE5_CONFIRMED`.

**Opus 4.8 (implementation/repair):**
`TASK` (bounded slice) · branch + PR named · exact allowed files · implementation contract (digest/
fail-closed/non-overclaim invariants) · tests required · validation ladder (targeted → full helper →
`git diff --check`) · CI poll to terminal · same-branch repair loop allowed within scope · **no merge** ·
fixed report fields (§10).

**Fast Auto / Sonnet (mechanical):**
`TASK` (status / CI / merge / post-verify) · exact PR number + pinned head SHA · **no code edits** · stop
conditions (stale head, non-terminal CI, unresolved threads, CHANGES_REQUESTED) · bounded terminal polling
· fixed report fields.

**Codex (independent audit):**
read-only · no edits/comments unless explicitly authorized · P1/P2 adversarial audit of the named PR at the
pinned head · scope + forbidden-surface audit · verdict `READY / NOT_READY` with §10 Codex fields · never
mixed with Claude prompt grammar.

**GitHub connector (final gate):**
source-of-truth gate for the named PR · verify head/base/files/checks/reviews/threads/code-scanning ·
**no mutation** · output `PASS / BLOCK / UNKNOWN` with evidence lines.

**Deep Research (external facts):**
official/current external-source audit for a named question · cite sources; separate
`REPO_EVIDENCE / EXTERNAL_EVIDENCE / INFERENCE / UNKNOWN` · no repo-state claims without repo evidence ·
advisory only (§19 misuse-prevention binds).

### 20.6 Non-overclaim

Better reasoning is not proof. No lane may claim live/private-API/orders/readiness/Deribit/capital/
scheduler behavior, edge/profitability, or Stage-4 completion without artifacts and separate authorization;
no BIST leakage; no official Fable 5 limit/pricing/quota claims unless proven (status as of v4.4:
UNPROVEN). "Fable 5 can replace audits / the connector gate / CI" is a forbidden claim.

## 21. HISTORICAL / SUPERSEDED BY GPT-5.6 ROUTING DOCTRINE - Post-Fable model

Fable 5 (`claude-fable-5`) is **no longer assumed available** after 2026-07-07. Everything Fable 5 previously
did is re-routed below. **Model strength is never proof** — every lane still runs under §3 / §11 / §13 / §16,
CI-to-terminal, Codex review where required, the GitHub-connector final gate, and explicit per-PR user merge
authorization, all unchanged. Doctrine unchanged: paper-first, deterministic, fail-closed, audit-first,
derivatives-first, governance-first, risk-bounded.

### 21.1 Lane table (post-Fable)

| Lane | Use for | Never for |
|---|---|---|
| **Opus 4.8 xhigh** | Bounded high-risk implementation; repo-internal semantic design **first draft** when Fable is absent; same-branch repair; forensic debug; hard contract/digest/fail-closed work | CI polling; git hygiene; mechanical merge/post-verify; status |
| **Codex GPT-5.5 extra-high thinking** | Independent **read-only** P1/P2 audit after design AND after implementation; second opinion on overclaim / digest / reseal / alignment / provenance / unsafe flags / AST forbidden surface; routing-decision and prompt/workflow consistency audit | Patching concurrently with Claude; merging; CI polling with model tokens |
| **GitHub Connector** | Mandatory source-of-truth **FINAL merge-readiness gate**: PR metadata, head, files, checks, reviews, threads, code scanning. **Never waived** — if the connector app is unavailable, the same gate runs via `gh`-native commands (mechanism fallback, never a gate waiver) | Design; implementation; anything beyond state proof |
| **Sonnet / Fast Auto** | Mechanical `git`/`gh` state; CI polling (bounded one-shot snapshots, never `--watch`); standard head-pinned merge + post-merge verification; low-risk mechanical docs edits | High-risk design, implementation, or adversarial audit |
| **Deep Research** | External / current / high-stakes facts ONLY: exchange APIs, Deribit docs, fees, rate limits, funding/basis/carry, microstructure, regulation, custody/security, current tool behavior (§19 binds) | Repo-internal artifacts; repo/CI/merge state; replacing Codex or the connector gate |

### 21.2 Fable replacement rules

- Task was Fable-level **repo-internal design** → **Opus 4.8 xhigh first design draft + mandatory Codex
  GPT-5.5 design audit BEFORE implementation.**
- Task was Fable-level **adversarial review** → **Codex GPT-5.5 extra-high FIRST.**
- Task involves **current external facts** → **Deep Research BEFORE implementation** (§19).
- Task is **mechanical** → **Sonnet/Fast Auto.**
- **No expensive lane (Opus/Codex) is ever used for CI polling, git hygiene, or mechanical
  merge/post-verify.**

### 21.3 Codex increased-use policy

Codex GPT-5.5 runs **more frequently than in the Fable era** — it inherits Fable 5's adversarial-reasoning
share. Run a Codex read-only audit:

- after EVERY high-risk design, before implementation;
- after EVERY high-risk implementation, before the connector final gate;
- whenever a claim could overreach: completion, readiness, live/shadow/Deribit, machine-time proof,
  real orders/capital, profitability/edge;
- for P1/P2 classification;
- for digest / reseal / provenance / AST-forbidden-surface audit;
- for prompt/workflow consistency audit.

Codex remains **read-only** unless explicitly rerouted as implementation fallback; it never patches a PR
concurrently with Claude and never merges (§2 / §2a / §8 bind unchanged).

### 21.4 Mandatory PR loop (gates unchanged; post-Fable lanes)

1. State proof on clean synced `main` (Sonnet/Fast). 2. 0-open-PR check. 3a. Design draft for the named
slice (Opus 4.8 xhigh) — pin the contract; no implementation yet. 3b. **Codex P1/P2 design audit BEFORE
implementation** — mandatory whenever the slice is high-risk or contract-defining (§21.2/§21.3); proceed
only once CLEAN or all P1/P2 findings are repaired; skip only for mechanical/low-risk docs-only work;
**Fable/Claude self-review never satisfies this gate.** 3c. Implementation (Opus 4.8 xhigh), only after
3a/3b and after the user/controller has selected the exact next slice and the one-open-PR rule is
satisfied. 4. Local validation (ruff check/format, targeted pytest, logged full suite, `git diff
--check`). 5. PR. 6. CI poll to terminal — pending/queued/in-progress/no-checks = **NOT_READY**
(Sonnet/Fast, bounded snapshots). 7. Codex P1/P2 implementation audit for high-risk PRs, before the
connector gate. 8. Same-branch repair if needed (Opus 4.8 xhigh). 9. **GitHub-connector final gate — never
waived.** 10. **Explicit per-PR user merge authorization.** 11. Standard head-pinned merge (Sonnet/Fast;
never squash/rebase/admin). 12. Post-merge `main` verification. 13. 0 open PRs. 14. Next slice. One open PR
at a time; no direct `main` push; no force push. Codex never merges or patches concurrently with Claude
unless explicitly rerouted (§2/§2a/§8 bind unchanged).

### 21.5 Non-overclaim doctrine (attestation is NEVER machine proof)

Never claim `prdv4_stage4_complete=True`, operational readiness, live readiness, shadow readiness, Deribit
readiness, machine-time proof, real orders/capital/equity/margin/balance, production execution, private-API
readiness, or connector readiness **unless the exact current gate proves it**. Hard rule for all future
agents: **attestation-only evidence is never machine proof.** `PaperAttestedOperationalDayEvidence` and
`PaperAttestedOperationalThirtyDayGateDecision` carry
`attestation_source="operator_attested_not_machine_proven.v1"` and keep all five machine-proof flags
(`operational_day_machine_proven`, `machine_time_origin_proven`, `timestamp_origin_proven`,
`real_wall_clock_used`, `real_time_paper_operation_proven`) structurally False. A satisfied attested gate
(`attested_operational_thirty_day_gate_satisfied=True`) proves internal consistency of operator-attested
UTC days only — never that real time elapsed, never that real paper operation occurred, never Stage-4
completion.

### 21.6 Post-PR #319 roadmap (recorded 2026-07-07)

- `main` after #319: `e278293cd5537cfa7174db79a1238a686199275a`. Merged Stage-4 methodology chain:
  #310 Sharpe, #311 methodology, #312 edge identity, #313 baseline binding, #316 comparison evidence,
  #317 completion decision v1 (BLOCKED), #318 attested operational day, #319 attested 30-day gate.
- **Next technical PR: `PaperStage4CompletionDecisionV2` — Path A (conservative), Fable-designed
  2026-07-07.** v2 consumes `PaperStage4ComparisonEvidence`, the return-series/Sharpe/30-day evidence
  chain, `PaperAttestedOperationalThirtyDayGateDecision`, and the predecessor v1 completion decision
  (chain-continuity check on v1's `verified_*` digests); proves selected UTC day-index alignment
  (`gate_used_first/last_bucket_*_ns // 86_400_000_000_000` vs `selected_utc_day_indices`, with
  day-alignment re-pin before division); keeps **`prdv4_stage4_complete=False` structural**. Blocker
  narrowing: drop stale `operational_day_evidence_source_unavailable`; replace
  `prdv4_minimum_30_day_live_paper_trading_unproven` with
  `operator_attested_only_machine_time_origin_unproven`; keep
  `timestamp_origin_not_proven_injected_deterministic_time_only` and
  `secondary_comparison_metrics_hit_fill_slippage_declared_not_enforced_v1`. v2 must NOT claim completion,
  readiness, or machine proof.
- **After v2 (each its own authorization):** docs phase-map update; `paper_stage4_completion_review_package`
  dossier; machine-time provenance DESIGN (Deep Research likely required); hit/fill/slippage trade-record
  enforcement phase (design first, then slices); methodology v2 (secondary metrics enforced); **completion
  decision v3 only after machine-time proof + enforced secondary metrics** — the only future artifact that
  may set `prdv4_stage4_complete=True`, under its own design and explicit authorization.
- **Full Fable exit contract set + canonical queue:** indexed in
  `docs/crypto_core/fable_exit_contract_index.md` (Stage4 v2, MT machine-time, SM secondary metrics,
  EF edge factory, RG multi-sleeve risk governance, RF regime/vol filter, funding pilot; prompt index
  PRM-01..32; governance-required decisions; Deep Research batches). That file is archived design
  doctrine — **never repo current-state proof**; implement only via a scoped PR with fresh `git`/`gh`
  state proof.

### 21.7 Prompt skeletons (post-Fable)

- **Opus implementation:** "Opus 4.8 xhigh. Branch `feature/<scope>-prN` from proven clean `main` @ `<SHA>`.
  Exactly `<N named files>`. Implement `<contract reference>`. Validate: ruff check/format, targeted pytest,
  related tests, `run_full_tests_logged.ps1` PYTEST_EXIT=0, `git diff --check`. Scoped `git add`. Open PR.
  No merge without explicit authorization. Report: RESULT / FILES_CHANGED / VALIDATION / NEXT_SAFE_ACTION."
- **Codex P1/P2 audit:** "Read-only adversarial P1/P2 audit of PR `<N>`. Focus: digest-resealed exact-typed
  inputs reaching READY; overclaim/unsafe flags; alignment arithmetic edge cases; AST forbidden surface;
  raise-vs-REJECTED boundaries. No patching. Report P1/P2 with file:line."
- **GitHub Connector final gate:** "Read-only final gate for PR `<N>`: verify state OPEN/non-draft, head
  `<SHA>`, exact changed files, all checks SUCCESS (pending = NOT_READY), review threads resolved, no human
  CHANGES_REQUESTED, code scanning clear. Verdict: READY_FOR_MERGE_AUTHORIZATION | NOT_READY, with proof."
- **Sonnet merge/post-verify:** "Authorized merge of PR `<N>` ONLY: re-verify head/files/checks/threads;
  `gh pr merge <N> --merge --match-head-commit <SHA>`; post-merge: ff-only pull of `main`, ruff + format
  check, targeted + related tests, logged full suite PYTEST_EXIT=0, 0 open PRs, clean `git status`. No other
  PR, no code edits, no next slice."
- **Deep Research trigger:** "DEEP_RESEARCH_REQUIRED: `<exact external/current question>`. Reason: the repo
  cannot prove this fact internally. Constraints: read-only advisory, §19 output contract, stricter repo
  safety rule wins on conflict."

### 21.8 Fable 5 exit note

Fable 5's final contributions (2026-07-07): this post-Fable operating model plus the exit contract
set — Stage-4 completion v2 (Path A, §21.6), machine-time provenance (MT), hit/fill/slippage
secondary-metrics enforcement (SM), edge-factory gate pipeline (EF), multi-sleeve risk governance
(RG), regime/vol filter evidence (RF), the funding/basis/carry pilot design, and the CTO council
pack — all indexed in `docs/crypto_core/fable_exit_contract_index.md`. **Fable outputs are archived
design contracts, never repo current-state proof**, and Fable self-review never replaced (and never
replaces) the independent Codex audit or the connector gate. Do not assume Fable 5 availability in
any future task. If Fable 5 reappears, §20 applies opportunistically again — but no plan may depend
on it; section 21 remains a historical record only.

## 22. HISTORICAL / SUPERSEDED - Token Economy Doctrine (pre-kernel lane budget)

The common taxonomy and lane budget live in `docs/crypto_core/token_efficiency_playbook.md`. Token saving
never outranks correctness, evidence, tests, terminal CI, independent audit, connector final gate, explicit
merge authorization, or postmerge verification. Use Luna for mechanics, Terra for bounded work, Sol only for
qualifying T4 reasoning, and Opus for heavy local loops. Stable procedure text stays in docs/skills; prompts
carry task deltas, exact scope, validation, stops, and model-actual fields.

## 23. GPT-5.6 Routing Doctrine (2026-07-10; SUPERSEDED BY SECTION 24 for active routing)

This section superseded sections 20-21 and is itself superseded by section 24 (Crypto Core Agent OS v1) for
active routing, taxonomy labels, and controller/research orchestration. Its safety rules carry forward
unchanged into section 24. Historical Fable/GPT-5.5/Sonnet/Fast text remains archived context only and is
never an active default.

### 23.1 Common taxonomy

| Class | Active lane | Use |
|---|---|---|
| T0 `LUNA_MECHANICAL` | GPT-5.6 Luna `none`/`low` | git/gh status, CI polling, PR metadata, thread state, postverify runner |
| T1 `LUNA_OR_TERRA_READONLY` | Luna low or Terra high | bounded docs, proof, direct-dependency read-only audit |
| T2 `TERRA_BOUNDED_CODE` | GPT-5.6 Terra high | exact-file implementation, tests/docs, deterministic small slice |
| T3 `TERRA_REPAIR_OR_OPUS_HEAVY` | Terra xhigh or Opus 4.8 xhigh | current P1/P2 repair, fail-closed work, forensic debug, broad/long-loop execution |
| T4 `SOL_CROSS_CONTRACT` | GPT-5.6 Sol xhigh; max controller-gated | trust boundary, governance/safety, SM-5/SM-6 design/audit, readiness/Deribit provenance |
| XR `DEEP_RESEARCH_EXTERNAL` | Deep Research | cited external/current facts only |
| `CONTROLLER_CONNECTOR_GATE` | ChatGPT plus connector/gh | final evidence comparison and merge authority |

### 23.2 Model and fallback policy

Luna does mechanics only. Terra is the bounded Codex workhorse. Sol is scarce and is never used for polling,
merge mechanics, broad local refactors, or routine docs. Opus preserves Codex capacity for broad local work
and long validation loops. Deep Research precedes implementation whenever current external facts are needed.

If `EXACT_MODEL_REQUIRED=true`, requested/actual mismatch stops with proof. Otherwise fallback is declared:
Sol unavailable -> Opus design draft plus independent available-Codex audit; Terra unavailable -> Opus bounded
implementation; Luna unavailable -> terminal/gh or available mechanical lane; Opus unavailable -> split broad
work or use Terra only when scope is genuinely bounded. No fallback may claim the unavailable model's quality.

### 23.3 Mandatory PR lifecycle

1. Prove clean synced `main`, expected head, and zero open PRs. 2. Classify task and report actual model.
3. For T4, run Sol design/audit; for XR, Deep Research first. 4. Implement with Terra when bounded or Opus
when heavy. 5. Validate by scope. 6. Open one PR. 7. Luna runs bounded CI/status snapshots; pending is
`NOT_READY`. 8. Run fresh-context pinned-head independent audit for high-risk work. 9. Connector/gh final
gate. 10. Explicit human authorization. 11. Standard head-pinned merge only. 12. Postmerge verification and
zero-open-PR proof before next work.

### 23.4 Safety and non-claims

All rails in section 3 bind unchanged: crypto-only, paper-first, deterministic, fail-closed, audit-first, no
BIST, live/private API, real orders/order routing, scheduler/auto-loop, readiness/Deribit transition without
provenance, shadow/live, capital mutation, direct main push, force push, self-approval, or unproven claim.
Pending CI is `NOT_READY`; current valid P1/P2 threads block; standard merge and explicit human authorization
remain required.

### 23.5 Current state and next gated work

**HISTORICAL / SUPERSEDED (dated 2026-07-10 snapshot):** the pins below are a historical record only; current
live state is re-proven per task under `LIVE_STATE_POLICY` (section 24.11), never read from here.
PRs #326, #327, #328, and #329 are merged. `main` contained the #329 merge commit
`167c508825a8ac55bb207107a7e2b4fee94860d5` (GPT-5.6 routing doctrine sync) at that date. Expected open PRs
between slices: none. The blocker
`secondary_comparison_metrics_hit_fill_slippage_declared_not_enforced_v1` remains valid. Any next
SM-5/SM-6 work starts with a separately authorized T4 design/audit consuming the #328 precondition;
setup/doctrine changes do not implement it.

### 23.6 Active prompt policy

Active templates cover Sol workflow/cross-contract audit; Terra bounded implementation; Terra fresh independent
audit; Terra emergency repair; Luna CI/status; Luna explicitly authorized metadata update; Luna merge/postverify;
Opus heavy local implementation; Deep Research; connector final gate; bounded Pursue Goal preflight; and model
fallback. Each carries model requested/actual/reasoning/exactness fields, exact scope, validation, stop
conditions, and report fields. The durable per-model authoring guide is
`docs/crypto_core/model_prompting_guide.md` (active lanes per section 24).

## 24. Active Crypto Core Agent OS — MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1

`CRYPTO_CORE_AGENT_OS_V1` is this section's identifier; its active content is
`MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` (2026-09-14), which replaces the earlier v1 lane set, taxonomy,
routing function and prompt policy, as amended by `ASTRA_UNIFIED_AUDIT_CONTROL_PLANE_V1` (the unified audit,
materiality, fixed-point and lifecycle rules of 24.4, 24.5 and 24.8 and the transition rule of 24.14; its audit
lane is superseded), by `CLAUDE_OPUS_5_5_CONTROL_PLANE_UPGRADE_V1` (the Claude lane identity of 24.3, its effort
policy in 24.12 and the transition rule of 24.14) and by `GPT61_SOL_UNIFIED_AUDIT_CONTROL_PLANE_V1` (the GPT-6.1
Sol audit lane of 24.3 and 24.4, `SOL_AUDIT_USAGE_EFFICIENCY_V1`, the prompt compaction and compact audit handoff
of 24.6, the Sol effort, speed, subagent and telemetry policies of 24.12 and the transition rule of 24.14) and by
`CODEX_EXECUTOR_QUOTA_FALLBACK_V1` (the conditional Codex executor lane, adopted ids, activation gates, stage and
interrupted-stage rules of 24.3, the independence sentence of 24.4, the executor handoff fields of 24.6, the executor
adapter of 24.7, the budget wording of 24.8, `CODEX_EXECUTOR_EFFORT_POLICY` of 24.12 and the transition rule of
24.14), and by `CRYPTO_CORE_AGENT_OS_HOST_AND_WORKFLOW_CLOSURE_V1` (stage authorization and host evidence in
24.3 and 24.12, controller and writer responsibilities in 24.5, prospective adoption in 24.14). The prospective
`CRYPTO_CORE_AGENT_OS_FINAL_EFFICIENCY_AND_MODEL_ROUTING_V1` amendment covers stage selection (24.3), approval
provenance and remote closeout (24.4–24.6), subject to its own 24.14 transition. The prospective
`CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1` amendment covers runtime admission and literal effort (24.12),
Claude availability evidence, `ACTIVE_SOL_AUDITOR` and the named GPT-6.2 Sol successor with its quiescent activation
boundary (24.3, 24.14), audit admission and `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` (24.4), handoff ownership, the
execution-ownership record and approval sources (section 3, 24.5), prompt safety and handoff fields (24.6), route
recovery and `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7), execution accounting, interruption and
`ADMINISTRATIVE_CLOSURE` (24.8), and the policy hierarchy and operational flexibility (24.13), subject to its own
24.14 transition. The prospective `CRYPTO_CORE_RESILIENT_DUAL_ROUTE_V1` amendment (implementation contract
`CRYPTO_CORE_FINAL_TOTAL_ROUTE_PARTITION_V4`, architecture `ACYCLIC_CANONICAL_DECISION_COMPOSITION` with
`TOTAL_DISJOINT_ROUTE_PARTITION_V1`) covers
canonical decision ownership, the decision composition and the limits of human discretion (24.13), the role matrix,
`SECONDARY_ROUTE_SELECTION` and the total, disjoint audit-route partition `PROTECTED_AUDIT_ROUTES` (24.3), material
authorship, the typed pre-dispatch structural, capability and availability route results and in-session audit
admission with path-specific independence (24.4), standing authority, grants,
operation disposition, terminal ownership, remaining work, writer entry, mutation permission, the
validation ladder and publication (sections 4–6, 24.5), role assignment state and the active-policy load boundary
(24.7), lifecycle accounting and the repair path
(24.8), research sufficiency and the persistent-intelligence profile (24.9), the runtime assurance table (24.12) and
adoption, setup closure and per-scope secondary-auditor activation (24.14), subject to its own 24.14 transition.
The prospective `CRYPTO_CORE_WINDOWS_N7_POST_MERGE_V1` amendment covers the local full-suite step of post-merge
closeout and the qualification of a Windows N7 profile for it (24.5 `POST_MERGE_LOCAL_SUITE_DECISION`, its row of 24.13
`DECISION_COMPOSITION` and section 12), subject to its own 24.14 transition (`N7_POST_MERGE_TRANSITION`).
The prospective `CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1` amendment covers the named succession units of the
`PRIMARY_WRITER`, each `SECONDARY_AUDITOR` scope and the `CONTROLLER`, their active holders and role rows (24.1, 24.3),
the controller-bound audit fallback, authorship and admission inputs (24.4), dispatch, grant and recovery inputs (24.5),
record fields (24.6), unit records, holder resolution and controller transfer (24.7), the controller's research
ownership (24.9, with `docs/crypto_core/deep_research_protocol.md`), the controller's read-only rule (24.10), the
controller runtime row and successor effort owners (24.12), rows 0, 1, 18 and 19 of 24.13
`DECISION_COMPOSITION`, and `NAMED_SUCCESSOR_ACTIVATION` with the unit terms of setup closure, product routing,
quiescence and publication (24.14), subject to its own 24.14 transition (`CLAUDE56_DOT_CONTROLLER_TRANSITION`).
This section governs how crypto_core development work is routed, sized, audited, repaired, stopped and resumed.
Sections 1-19 bind where they agree with it; on any conflict this section wins, and between safety rules the
stricter rule wins. Sections 20-23 and the transition records after the 24.14 `ACTIVE_POLICY_LOAD_BOUNDARY` are
HISTORICAL. The kernel governs only the operational workflow needed to develop crypto_core safely and quickly
(24.13).

### 24.1 Scope, authority and identity

- `ACTIVE_SCOPE`: crypto_core only — `src/crypto_core`, `tests/crypto_core`, `scripts/crypto_core`, and
  explicitly authorized `docs/crypto_core`. BIST is historical/reference context and is never implemented.
- `CONTROLLER_AUTHORITY`: the `ACTIVE_CONTROLLER` (24.3; the ChatGPT controller until 24.7
  `CONTROLLER_ROLE_RESOLUTION` resolves another holder) owns sequencing, routing, architecture adjudication, prompt
  compilation, evidence judgement, accepted state and the next action (24.3, 24.5). Exactly one controller holds
  every lifecycle at any instant, and a would-be controller that the resolution does not name owns nothing. No
  executor, auditor or tool report becomes accepted state or authorization on its own.
- `MERGE_AUTHORITY`: the human alone grants a merge, by exact per-PR, exact-head authorization. No model,
  tool, audit verdict or green CI grants, implies or widens it. Standard merge only.
- `DOCTRINE_PRECEDENCE`: `AGENTS.md` (entrypoint and durable rails) → this section → the host adapters
  (`CLAUDE.md`, `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`,
  `.codex/skills/crypto-core-max-safe/SKILL.md`, `.codex/skills/crypto-core-executor-fallback/SKILL.md`) → the
  prompting guides (`model_prompting_guide.md`,
  `agent_prompts/opus5_prompting_playbook.md`) → companion procedure docs. Adapters and guides apply this
  section and never restate it as authority. Companion procedure docs (`token_efficiency_playbook.md`,
  `agent_prompts/token_efficiency_v2.md`, `deep_research_protocol.md`, `agent_lessons.md`) carry no routing,
  sizing, budget or merge authority; a lane, budget or rule they name that disagrees with this section is not
  active.
- `MODEL_IDENTITY`: a model's identity is its runtime identity (24.12), never its family name, host, alias or
  settings file. Model strength is never proof.

### 24.2 CRYPTO_CORE_DOMAIN_OPERATING_PROFILE

Every serious model prompt inherits or explicitly reads this profile. Each model operates as a specialized
institutional crypto trading systems engineer within its lane — never a generic coding assistant:
crypto_core only; no BIST implementation leakage; institutional crypto trading operating system;
derivatives-first; paper-first; deterministic; event-driven; point-in-time data; fail-closed; audit-first;
governance-first; risk-bounded; multi-strategy/multi-sleeve isolation; exchange/venue abstraction; fees,
funding, slippage, fills and latency realism; order-book and derivatives microstructure awareness; immutable
provenance; replay/OOS/stress expectations; human-owned governance thresholds; no unsupported
edge/profitability claim; no unsupported paper/shadow/live/readiness claim; no private API, credentials,
real orders, scheduler, auto-loop, or capital mutation unless separately authorized.

### 24.3 AUTHORITATIVE_ROUTING_MATRIX — the active model/tool council

This table is the single active routing authority for crypto_core. Every other surface references it and none
restates it as authority. The council is closed: a model or tool not listed here receives no routed work, and a
listed role is routable only in the assignment state that 24.7 `ROLE_ASSIGNMENT_STATE` resolves for it.

| Council member — role | Active role | Never |
|---|---|---|
| **ChatGPT controller** — `CONTROLLER` (incumbent of unit U4) | The `ACTIVE_CONTROLLER` (below) while 24.7 `CONTROLLER_ROLE_RESOLUTION` resolves `S4_INCUMBENT_CONTINUITY`: controller and router; architecture adjudication; prompt compiler (24.6); evidence judge; severity adjudication under `AUDIT_MATERIALITY_BOUNDARY_V1` (24.4); live GitHub verification through the connector/`gh`; the compact `SOL_AUDIT_PREFLIGHT_PACKET` and the CI/status polling around every audit (24.4); contradiction detection; merge-readiness judgement; exactly one next action; an independent audit only as the last resort of `NON_PROTECTED_AUDIT_FALLBACK` (24.4) | Product implementation; any independent audit outside that fallback; auditing a candidate it implemented or repaired; any protected audit; a substitute for local tests or unverified repository state; GitHub mutation without an exact human action authorization; merge authority; any controller act while it is not the `ACTIVE_CONTROLLER` |
| **Claude Opus 5.5** (`claude-opus-5-5`) — `PRIMARY_WRITER` (incumbent of unit U1) | The `ACTIVE_PRIMARY_WRITER` (below) while 24.7 `ROLE_SUCCESSION_RESOLUTION` resolves U1 to `S4_INCUMBENT_CONTINUITY`: primary deep semantic IMPLEMENTATION and REPAIR, including every repair stage 24.8 `REPAIR_PATH_DECISION` admits and the `ROOT_CAUSE_ESCAPE` implementation (24.8), together with the repo-native navigation, dependency-tracing, mechanical, static-inspection, test-generation, local validation and CI-diagnosis work that belongs to that same task | Any independent audit of its own work; any protected audit; controller, governance or merge authority; any candidate stage while it is not the `ACTIVE_PRIMARY_WRITER` |
| **Claude Opus 5.6** (`claude-opus-5-6`) — `PRIMARY_WRITER` successor (unit U1) | Named prospective successor of U1 (24.14 `NAMED_SUCCESSOR_ACTIVATION`). Before U1 is `S2_SUCCESSOR_EFFECTIVE`: only a separately authorized bounded writer qualification outside every candidate lifecycle. Once it is: the `ACTIVE_PRIMARY_WRITER`, with the Claude Opus 5.5 role above, admitted on `PATH_A` only | Any candidate stage before U1 is `S2_SUCCESSOR_EFFECTIVE`; self-activation; credit from `claude-opus-5-5` or any other id; any independent audit of its own work; any protected audit; controller, governance or merge authority |
| **GPT-6.2 Astra** (`gpt-6.2-astra`, on a Codex host) — `SECONDARY_WRITER` | Implementation and repair executor for ONE whole specialist stage — an IMPLEMENTATION, including a `ROOT_CAUSE_ESCAPE` implementation, or a repair stage that 24.8 admits — only when the ChatGPT controller routes that stage to it under `SECONDARY_ROUTE_SELECTION` (below) and every activation gate below holds, under the same prompt shape, validation ladder, budget slot and gates as the primary stage it replaces | Any audit or re-audit; any Sol-family model id; a route without its grant and gates; switching or being switched mid-stage; mutation concurrent with any other writer; automatic or self-selected routing; controller, governance or merge authority |
| **GPT-6.1 Sol** (`gpt-6.1-sol`, on the ChatGPT Work/Codex host) — `PRIMARY_AUDITOR` | The incumbent `ACTIVE_SOL_AUDITOR` (below) while the route state is `PRE_ACTIVATION_VERIFIED`, as the PRIMARY independent auditor (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1`, 24.4): the READ_ONLY fresh-context exhaustive whole-contract audit and each whole-contract re-audit of serious candidates, and for protected work the primary protected T4 `CLASS_C_CROSS_CONTRACT` route of `PROTECTED_AUDIT_ROUTES` (below) in the same execution, run under `SOL_AUDIT_USAGE_EFFICIENCY_V1` (24.4). Requested effort `Ultra`, mandatory for protected audits; speed `STANDARD`; subagents 0 by default (24.12) | Mutation; implementation or repair; routine GitHub status, CI polling, thread enumeration, repository archaeology or mechanical work that belongs to the controller or Claude; auditing a candidate that it, or any execution on its model id, implemented or repaired; any protected route outside `PROTECTED_AUDIT_ROUTES`; an automatic fallback after the successor activation |
| **GPT-6.2 Sol** (`gpt-6.2-sol`) — `PRIMARY_AUDITOR` | Named prospective successor auditor (`GPT62_SOL_SUCCESSOR_ACTIVATION`, 24.14). Before activation: only the separately authorized bounded read-only qualification of 24.14, outside any candidate lifecycle. When the route state is `POST_ACTIVATION_VERIFIED` after the complete activation: the `ACTIVE_SOL_AUDITOR`, with the GPT-6.1 Sol role above (requested effort `Ultra`, mandatory for protected audits; speed `STANDARD`; subagents 0 by default) | Any production audit, protected audit or route before activation; implementation, repair or any executor role; mutation; self-activation; auditing a candidate that any execution on its model id implemented or repaired |
| **Claude Sonnet 5.5** (`claude-sonnet-5-5`) — `SECONDARY_AUDITOR` candidate, per scope (incumbent of units U2 and U3) | In each scope, that scope's `ACTIVE_SECONDARY_AUDITOR` (below) only while 24.7 `ROLE_SUCCESSION_RESOLUTION` resolves the scope's unit (U2 `ORDINARY`, U3 `PROTECTED`) to `S4_INCUMBENT_CONTINUITY`. DORMANT until 24.14 `SECONDARY_AUDITOR_SCOPE_ACTIVATION` makes a scope (`ORDINARY` or `PROTECTED`) effective; before that, only a separately authorized bounded qualification outside every candidate lifecycle. Within an effective scope and only when routed under `SECONDARY_ROUTE_SELECTION`, an independent auditor to the same 24.4 standard as the primary: a fresh READ_ONLY exact-head whole-contract audit or re-audit with complete blocker collection, admitted on `PATH_A` only (24.12); protected work only as the secondary route of `PROTECTED_AUDIT_ROUTES` within an `EFFECTIVE` `PROTECTED` scope. An `ORDINARY`-only activation never reaches protected work | Implementation, repair or any mutation; self-activation; `PATH_B`; a scope that is not effective; auditing its own introducing amendment or a candidate whose material author set (24.4) includes `claude-sonnet-5-5`; controller, governance or merge authority; a scope whose unit does not resolve to it |
| **Claude Sonnet 5.6** (`claude-sonnet-5-6`) — `SECONDARY_AUDITOR` successor, per scope (units U2 and U3) | Named prospective successor of U2 (`ORDINARY`) and, separately, of U3 (`PROTECTED`) (24.14 `NAMED_SUCCESSOR_ACTIVATION`). Before a unit is `S2_SUCCESSOR_EFFECTIVE`: only a separately authorized bounded qualification of that scope outside every candidate lifecycle. Once it is: that scope's `ACTIVE_SECONDARY_AUDITOR`, with the Claude Sonnet 5.5 role above in that scope only, admitted on `PATH_A` only; protected work only through an effective U3, never through U2 | Implementation, repair or any mutation; self-activation; `PATH_B`; a scope whose unit is not `S2_SUCCESSOR_EFFECTIVE`; credit from `claude-sonnet-5-5`, from its other scope or from any other id; auditing its own introducing amendment or a candidate whose material author set (24.4) includes `claude-sonnet-5-6`; controller, governance or merge authority |
| **ChatGPT Work** | Substantial multi-step execution when a cloud browser/computer, many files, apps or evidence collection materially help, under the same prompt shape (24.6) and gates | Governance authority; accepted state; merge authority |
| **Dot** — `PERSISTENT_INTELLIGENCE` | Advisory context recovery, evidence preparation, routine research and bounded read-only monitoring under the 24.9 profile, kept separate from any controller role it holds: an advisory output is never a controller act | In this advisory role: formal or protected audit; a mandatory execution dependency; repository, GitHub or instruction mutation; dispatch; acceptance; merge, readiness or capital authority |
| **Dot** — `CONTROLLER` successor (unit U4) | Named prospective successor of U4 (24.14 `NAMED_SUCCESSOR_ACTIVATION`). Before U4 is `S2_SUCCESSOR_EFFECTIVE`: only a separately authorized bounded capability qualification outside every candidate lifecycle, with no controller act. Once it is: the `ACTIVE_CONTROLLER`, with the ChatGPT controller's role above except its audit fallback, and only within the capabilities its qualification demonstrated (24.14 `CONTROLLER_CAPABILITY_RUBRIC`); its backend model identity may stay `UNKNOWN` | Any controller act before U4 is `S2_SUCCESSOR_EFFECTIVE`, or outside its demonstrated capabilities; any independent, formal or protected audit, the `NON_PROTECTED_AUDIT_FALLBACK` included; implementation or repair; candidate text with concealed or misattributed provenance; merge, readiness, credential, private-API, order or capital authority; substituting for a human decision, grant or authorization; bypassing a platform safeguard; an autonomous scheduler or auto-loop; unrestricted delegation; automatic or unauthorized mutation; self-activation |
| **Deep Research** — `EXTERNAL_RESEARCH` | Load-bearing external research when 24.9 `RESEARCH_SUFFICIENCY_DECISION` returns `DEEP_RESEARCH_REQUIRED` | Repository/PR/CI state; implementation; mutation; gate waivers |

`ACTIVE_SOL_AUDITOR` — exactly one model id holds the primary independent audit route, the primary protected route
included, at any time. After canonical adoption that id is determined only by the route state that `SOL_ROUTE_STATE_RESOLUTION`
(24.7) resolves from positive current evidence — never from the absence of a record, memory, preference, model
availability or a guess:
- `PRE_ACTIVATION_VERIFIED` → `gpt-6.1-sol` (GPT-6.1 Sol, the incumbent).
- `POST_ACTIVATION_VERIFIED` → `gpt-6.2-sol` (GPT-6.2 Sol). `gpt-6.1-sol` is then HISTORICAL for the active route and
  is no automatic fallback, default or dependency.
- `ACTIVATION_STATE_UNKNOWN` (including its `CONTRADICTORY` and `PUBLICATION_INCOMPLETE` reasons) → `UNRESOLVED`: no
  audit route is selected, and `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) holds every new candidate specialist stage —
  implementation, repair, audit and re-audit — for controller recovery. It never silently activates the successor and
  never reverts an effective activation.
- A failed, stopped or incomplete qualification changes no route state: the incumbent stays eligible only while
  `PRE_ACTIVATION_VERIFIED` holds. Before adoption the introducing lifecycle names literal `gpt-6.1-sol` under its
  accepted-base procedure (24.14) and consults no route state.
- Wherever an active rule of this section, sections 1–19, the host adapters or the prompting guides names GPT-6.1
  Sol, `gpt-6.1-sol` or a `GPT61_SOL_*` rule as the auditor of a candidate, it names the `ACTIVE_SOL_AUDITOR` and
  that id's literal `MODEL_ID_REQUIRED` (none while `UNRESOLVED`). Dated records, completed transitions and the
  introducing transition of `CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1` (24.14) name the literal model they
  state. Distinct Sol ids confer no rights on one another.

`ACTIVE_ROLE_HOLDERS` — each named succession unit (24.7 `NAMED_SUCCESSION_UNITS`) has exactly one holder at any time,
or none. After this amendment's adoption (24.14 `CLAUDE56_DOT_CONTROLLER_TRANSITION`) the holder is determined only by
24.7 `ROLE_SUCCESSION_RESOLUTION` (U1–U3) or `CONTROLLER_ROLE_RESOLUTION` (U4) from positive current evidence — never
from the absence of a record, memory, preference, availability, a host listing, a product description or a guess:

- `ACTIVE_PRIMARY_WRITER` (U1): `claude-opus-5-5` in `S4_INCUMBENT_CONTINUITY`, and in `S1_PUBLICATION_PENDING` while
  the unit's last verified case is `S4`; `claude-opus-5-6` in `S2_SUCCESSOR_EFFECTIVE`; otherwise none, and primary
  writer stages hold (a `SECONDARY_WRITER` stage stays decided by `SECONDARY_ROUTE_SELECTION` below).
- `ACTIVE_SECONDARY_AUDITOR`, for each scope separately (U2 `ORDINARY`, U3 `PROTECTED`): `claude-sonnet-5-5` in
  `S4_INCUMBENT_CONTINUITY`, and in `S1_PUBLICATION_PENDING` while the unit's last verified case is `S4`, routable only
  while its own scope is `EFFECTIVE` (24.14 `SECONDARY_AUDITOR_SCOPE_ACTIVATION`); `claude-sonnet-5-6` in
  `S2_SUCCESSOR_EFFECTIVE`; otherwise none, and that scope is unroutable. A rule that requires a scope to be
  `EFFECTIVE` reads the state of that scope's holder: the incumbent's scope state, or the successor's unit state.
- `ACTIVE_CONTROLLER` (U4): the ChatGPT controller in `S4_INCUMBENT_CONTINUITY`; Dot in `S2_SUCCESSOR_EFFECTIVE`;
  otherwise none, and every controller act holds except those 24.7 `CONTROLLER_ROLE_RESOLUTION` admits for U4's own
  decision and recovery.
- Wherever an active rule of this section, sections 1–19, `AGENTS.md`, the host adapters, the prompting guides or a
  companion procedure names Claude Opus 5.5 or `claude-opus-5-5` as the writer, Claude Sonnet 5.5 or
  `claude-sonnet-5-5` as a scope's secondary auditor, or the ChatGPT controller (or "the controller") in its controller
  role, it names that unit's active holder and, for a model, that holder's literal `MODEL_ID_REQUIRED` (none while the
  unit has no holder). Three uses stay literal: the `NON_PROTECTED_AUDIT_FALLBACK` (24.4), which only the ChatGPT
  controller performs and only while it is the `ACTIVE_CONTROLLER`; the ChatGPT Work attribution of `NO_SELF_AUDIT`
  (24.4); and the 24.14 effort, qualification and scope records of `claude-sonnet-5-5`. Dated records, completed
  transitions and the introducing transition (24.14 `CLAUDE56_DOT_CONTROLLER_TRANSITION`) name the literal holder they
  state.
- Credit never transfers: a qualification, activation, scope state, runtime proof, execution count, audit or acceptance
  belongs to the id, scope or controller holder that earned it and is never credited to another, so distinct ids and
  scopes confer no rights on one another. A change of holder never invalidates accepted specialist evidence (24.7
  `CONTROLLER_ROLE_TRANSFER`).

`PROTECTED_AUDIT_ROUTES` — the one audit-route decision (`TOTAL_DISJOINT_ROUTE_PARTITION_V1`) for every audit and
re-audit stage; its protected column is the protected-route decision. Protected T4 has two possible routes: the
primary, the `ACTIVE_SOL_AUDITOR` at literal `Ultra`; and the secondary, the `SECONDARY_AUDITOR` within an `EFFECTIVE`
`PROTECTED` scope (24.14) at its qualified literal (24.12). Non-protected work has the primary at its 24.12 literal,
the secondary within an `EFFECTIVE` `ORDINARY` scope and the 24.4 `NON_PROTECTED_AUDIT_FALLBACK`. It is decided in
separate evidence layers (24.13 `DECISION_COMPOSITION`), each consuming only earlier evidence and never collapsed into
one eligibility Boolean:
- A · global: the core route authority resolved under 24.7 `SOL_ROUTE_STATE_RESOLUTION` and every material author's
  identity resolved (24.4 `MATERIAL_AUTHOR_SET`). Either unresolved or contradicted holds every route.
- B–D · per nominated route, each on its own pre-dispatch evidence: B the structural 24.4 `AUDIT_ROUTE_ELIGIBILITY`
  (`ELIGIBLE`, `AUTHOR_EXCLUDED` or `NOT_ROUTABLE`); C its `AUDIT_ROUTE_CAPABILITY` (`CAPABLE`, `INCAPABLE`,
  `UNPROVEN` or `CONTRADICTORY`); D its `AUDIT_ROUTE_AVAILABILITY` (`AVAILABLE`, `UNKNOWN`, `LIMITED` or
  `CONTRADICTORY`). A route is `DISPATCHABLE` only when B is `ELIGIBLE`, C `CAPABLE` and D `AVAILABLE` or `UNKNOWN`.
  Once A is resolved the primary's state is exactly one of: `AUTHOR_EXCLUDED`; `LIMITED` (B `ELIGIBLE`, and C
  `INCAPABLE` or D `LIMITED`: a positive limitation); `UNSETTLED` (B `ELIGIBLE`, no positive limitation, and C
  `UNPROVEN` or `CONTRADICTORY` or D `CONTRADICTORY`); or `DISPATCHABLE`. Uncertainty is never a limitation, and a
  technical limitation never supplies authority.
- E–F · the secondary's nomination: `SECONDARY_ROUTE_SELECTION` case `R1_ROUTE_SECONDARY` (below), on a typed route
  reason and an applicable grant with the secondary itself `DISPATCHABLE`; it never requires the primary to pass a
  prerequisite the primary has failed. A human reason `WITHHOLDS` the primary when it is a judgment that the primary
  is unsuitable for the stage, or when the recorded human reasons contradict each other.
- `ELIGIBLE_PROTECTED_ROUTE_SET` — the protected routes whose B is `ELIGIBLE`: structural independence only, decided
  before capability, availability, route reasons and grants. It is empty while A is unresolved; an `ORDINARY` scope
  never enters it, and a self-audit exclusion removes only the excluded model's route. Membership never proves that a
  route can run: writer gate G (below) also needs the same member's C to be `CAPABLE`. Neither the set nor gate G
  consumes an availability, a selected route or a session's admission.
- G · post-dispatch: the selected session's 24.4 `AUDIT_SESSION_ADMISSION` (its 24.12 runtime row and its path's
  `INDEPENDENCE_ASSURANCE` row) precedes substantive work; a failed admission stops before substance with no slot and
  returns the unstarted stage here as recorded evidence for a new instance.

Exactly one case applies: the cases are disjoint by A and by the primary's state (with `R1` and `WITHHOLDS` splitting
the `DISPATCHABLE` state), and together they cover every input. Each dispatch is conditional on G:

| Case | Inputs | Protected output | Non-protected output |
|---|---|---|---|
| `P0_UNRESOLVED_AUTHORITY` | A unresolved: `ACTIVE_SOL_AUDITOR` `UNRESOLVED` (24.7), or a material author `UNRESOLVED` (24.4) | HOLD under `COMMON_AUDITOR_ROUTE_ADMISSION` or `AUDIT_ROUTE_ELIGIBILITY`; no route is selected, the secondary included | The same HOLD; never the fallback |
| `P1_PRIMARY` | Primary `DISPATCHABLE`; no human reason `WITHHOLDS` it; `R1_ROUTE_SECONDARY` does not select the secondary | The primary | The primary |
| `P2_PRIMARY_UNAVAILABLE` | Primary `LIMITED`: C `INCAPABLE` (unsupported host, literal `Ultra` not offered for protected work, assurance path or another mandatory prerequisite unavailable) or D `LIMITED` (unavailable, quota-blocked, or stopped before substance by its `AUDIT_SESSION_ADMISSION` in an earlier instance) | The secondary when `R1_ROUTE_SECONDARY` selects it on that limitation or a human reason; otherwise the gate waits on the frozen exact head (`CLASS_C_LANE_REQUIRED_BUT_UNAVAILABLE`) | The secondary when `R1` selects it; otherwise the recorded `NON_PROTECTED_AUDIT_FALLBACK` when its conditions hold (24.4); otherwise WAIT on the exact head |
| `P3_PRIMARY_AUTHOR_EXCLUDED` | Primary `AUTHOR_EXCLUDED` (`NO_SELF_AUDIT`) | The secondary when `R1_ROUTE_SECONDARY` selects it on that exclusion or a human reason; HOLD for a grant, the secondary's evidence or its recovery when the secondary's B is `ELIGIBLE`; otherwise `STOP_WITH_PROOF`: no eligible protected auditor, the candidate frozen for controller disposition (24.8) | The same with the `ORDINARY` scope; author exclusion is no fallback reason |
| `P4_SECONDARY_SELECTED` | Primary `DISPATCHABLE`; `R1_ROUTE_SECONDARY` selects the secondary on a recorded human reason | The secondary | The secondary |
| `P5_PRIMARY_UNSETTLED` | Primary `UNSETTLED`; or primary `DISPATCHABLE`, a human reason `WITHHOLDS` it and `R1` does not select the secondary | The secondary when `R1_ROUTE_SECONDARY` selects it on a human reason; otherwise HOLD for the missing capability evidence, the contradiction's resolution, a grant or the human's decision | The same; never the fallback |

Nothing else reassigns or silently substitutes T4 — not the other Sol id, GPT-6 Astra, Codex GPT-5.6 Sol, Claude Opus
5.5, Claude Opus 5.6, GPT-6.2 Astra, an `ORDINARY`-only secondary auditor, the ChatGPT controller, ChatGPT Work, Dot in
any role or any other lane;
an `ORDINARY` scope never reaches protected work. A retired or permanently unavailable protected auditor with no
authorized eligible successor is a `MATERIAL_CAPABILITY_CHANGE` (24.13), never permission for arbitrary
substitution. Non-protected work continues under 24.4. A reference to `GPT61_SOL_T4_EXCLUSIVE`, or to the primary as
the exclusive protected auditor in a historical record (24.14) or an adapter, names this rule. The rule binds only
stages that start after `CORE_POLICY_ADOPTION`: the introducing lifecycle's protected audit and re-audit stay with
the actual `ACTIVE_SOL_AUDITOR` under its accepted base (24.14 `DUAL_ROUTE_ADOPTION_TRANSITION`).

`HOST_UI_LABELS_ARE_LITERAL` — record the selected host control and the executing session's values verbatim.
Keep the provider, model ID and client surface attached to each observation. Never translate an effort across
providers, model families or client surfaces, or infer a selector label from an API enum. Section 24.12 governs
each lane. Protected audits by the `ACTIVE_SOL_AUDITOR` require the literal selector `Ultra`.

Outside the council — none is routable, a fallback or a dependency: **Copilot `INACTIVE_UNAVAILABLE`** (24.13);
**GPT-6 Astra `SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`**; **Codex GPT-5.6 Sol
`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`**; **Claude Fable 5 `INACTIVE_EXPIRED_RETIRED`**; **Claude Opus 5
`SUPERSEDED_BY_OPUS_5_5`**; **Claude Opus 4.8 `SUPERSEDED_BY_OPUS_5`**; **Claude Sonnet 5, Codex GPT-5.6 Terra and
Codex GPT-5.6 Luna `NOT_IN_ACTIVE_COUNCIL`** (Claude Sonnet 5 is a different model id from `claude-sonnet-5-5`). A
superseded lane is never an automatic fallback:
`MODEL_FALLBACK=PROHIBITED` holds for every serious routed crypto_core task (24.12). Their former roles moved:
status, polling and mechanics to the `ACTIVE_CONTROLLER`'s live verification or the routed session's own terminal
proof; repo-native, bounded and clear-spec engineering to the `ACTIVE_PRIMARY_WRITER` task that needs it; independent
review, including protected T4, to the independent auditor routes (24.4, `PROTECTED_AUDIT_ROUTES`); deep semantic
implementation to the `ACTIVE_PRIMARY_WRITER`. Earlier
definitions survive only in the HISTORICAL sections and the dated changelog. Activating any of them is a
`MATERIAL_CAPABILITY_CHANGE` (24.13).

A unit's replaced holder joins this list only for that unit, from the record that makes the unit
`S2_SUCCESSOR_EFFECTIVE` (24.7): **Claude Opus 5.5 `SUPERSEDED_BY_OPUS_5_6`** (U1); **Claude Sonnet 5.5
`SUPERSEDED_BY_SONNET_5_6`** for that scope only (U2, U3; its scope record unchanged, 24.14); **the ChatGPT controller
`SUPERSEDED_AS_CONTROLLER`** (U4). A superseded holder, like a revoked successor, is never an automatic fallback,
default or dependency: it holds its unit again only through a separately authorized `BOUNDED_RECOVERY_DECISION`
(24.5) recorded after the boundary it recovers from, published and freshly verified (24.14
`NAMED_SUCCESSOR_ACTIVATION`, revocation and recovery).

`SECONDARY_ROUTE_SELECTION` — the one decision that routes a whole later stage to a secondary role: the
`SECONDARY_WRITER` for an implementation or repair stage, the `SECONDARY_AUDITOR` for an audit or re-audit within
its effective scope. The primary roles stay the default. The controller decides at a stage boundary before the stage
starts, compiles the result into that stage's own serious prompt (whose `MODEL_ID_REQUIRED` is the selected id) and
records the case, reason and grant in `MODEL_RUNTIME_PROOF`; inside the execution `MODEL_FALLBACK=PROHIBITED` holds
(24.12). It is never a default, an automatic or self-selected switch, or a `MODEL_FALLBACK`. Exactly one case
applies:

| Case | Inputs | Output |
|---|---|---|
| `R0_NO_ROUTE_REASON` | No recorded route reason | The primary role, under its own admission |
| `R1_ROUTE_SECONDARY` | A recorded route reason and an applicable human grant for this secondary role, stage kind and scope (24.5 `GRANT_APPLICABILITY`; for a writer, gate A below); the role `VERIFIED` (writer) or `EFFECTIVE` in the stage's scope (auditor, 24.14); its pre-dispatch evidence holds — for a writer gates C, D (the controller's host record), F and G below, for an auditor the route `DISPATCHABLE` under `PROTECTED_AUDIT_ROUTES` (24.4 `AUDIT_ROUTE_ELIGIBILITY` `ELIGIBLE` — for protected work, membership of `ELIGIBLE_PROTECTED_ROUTE_SET` — `AUDIT_ROUTE_CAPABILITY` `CAPABLE` and `AUDIT_ROUTE_AVAILABILITY` `AVAILABLE` or `UNKNOWN`), with no input about the primary beyond the route reason | The secondary role for this whole stage, dispatched conditionally: the executing session's own admission precedes any substantive work — for a writer its 24.12 runtime with its D and E confirmation (24.5 `MUTATION_PERMISSION`), for an auditor 24.4 `AUDIT_SESSION_ADMISSION` |
| `R2_NO_APPLICABLE_GRANT` | A recorded route reason; no applicable grant | Writer stage: the primary when the reason does not prevent it and its own admission passes, otherwise HOLD for a grant or for the primary's recovery. Audit stage: the `PROTECTED_AUDIT_ROUTES` case that applies |
| `R3_SECONDARY_NOT_ROUTABLE` | A recorded route reason; the role not `VERIFIED` or not `EFFECTIVE` in scope, or failed pre-dispatch evidence | As `R2_NO_APPLICABLE_GRANT` |

- The decision consumes only evidence that exists before dispatch. It never consumes its own output, gate B (which
  records that output), the dispatched session's runtime admission, an auditor's 24.4 `AUDIT_SESSION_ADMISSION` (its
  actual identity and path-specific independence) or the stage's mutation permission. A session admission that fails
  in the dispatched session before substantive work consumes no slot (24.8) and returns the unstarted stage to this
  decision as recorded evidence for a new decision.
- A route reason is recorded truthfully by class: a primary limitation (quota, unavailable model or host, lost
  session, interruption, technical failure, a runtime-proof limitation, inability to complete), for an audit the
  primary's author exclusion (24.4 `NO_SELF_AUDIT`), a human judgment that the primary is temporarily unsuitable, or a
  legitimate human routing preference — recorded as a preference and never presented as a failure. A reason is
  evidence, never authority: availability evidence alone routes nothing. For an audit stage the primary-limitation and
  author-exclusion reasons are the primary's typed 24.4 results on positive evidence — C `INCAPABLE`, D `LIMITED`, B
  `AUTHOR_EXCLUDED` — each recorded with its own reason code; `UNPROVEN`, `UNKNOWN` and `CONTRADICTORY` primary
  evidence is never a limitation reason, and contradictory human reasons are no human reason.
- Reason evidence: the primary's own limit or error message, or a current attributable firsthand human statement,
  suffices; no screenshot, provider-error reproduction or specialist quota check is demanded to duplicate it. Record
  the source, host, model, scope and the reset when known, never an invented one. Current evidence is reused across
  applicable unstarted stages and refreshed only on a passed reset or expiry, a material change of applicability or a
  contradiction. Price, a host listing or a correctable setup error is never a route reason, and ordinary
  availability changes never reopen governance (24.13).
- No mandatory primary retry, no mandatory investigation of the primary's limitation, no invented diagnosis and no
  route change that bypasses a safeguard. The model changes only at a stage boundary; the route returns to the primary
  at a later boundary; two writers never mutate concurrently.

- `SECONDARY_WRITER_ADOPTED_IDS` — exactly one id is adopted: `gpt-6.2-astra` (GPT-6.2 Astra), adopted under
  `CODEX_EXECUTOR_QUOTA_FALLBACK_V1` and continued without requalification: temporary quota, host unavailability, an
  effort adjustment or instruction synchronization never revokes the adoption, and only a material capability change
  that invalidates its evidence needs proportionate fresh evidence. A host that lists a model never adopts it; adopting, retiring or re-scoping an executor id is a
  `MATERIAL_CAPABILITY_CHANGE` (24.13) proven on host evidence. No lower-cost executor is adopted: a bounded
  mechanical stage routes to `gpt-6.2-astra` or waits for Claude until a lower-cost id is adopted on evidence that it
  can close a complete bounded stage and its validation. No Sol-family model id (`gpt-6.1-sol` or any other GPT Sol
  id) is ever a Codex executor. GPT-6.2 Astra is a different model id from GPT-6 Astra (`gpt-6-astra`), which stays
  `SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT` and outside the council.

**Controller stage selection.** Apply these decisions in the order of 24.13 `DECISION_COMPOSITION` at the stage
boundary. Record the decision in the existing prompt fields (24.6).

1. Identify the semantic contract, task intent, protected triggers (24.4), exact pin, approvals and allowed
   actions. Keep GitHub evidence collection with the controller. Bind every prospective audit to the material
   author set of this candidate (24.4). An unresolved classification or missing authority stops the dependent
   stage.
2. After canonical adoption, apply `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) to every new candidate specialist stage
   before the role-specific decisions below and before any mutation, and record its result in
   `MODEL_RUNTIME_PROOF`. A held route state holds the stage here; an admissible one authorizes nothing by itself.
3. For a writer stage, prove 24.5 `CANDIDATE_OPERATIONS_SETTLED`, classify `REMAINING_WORK` and derive the
   `WRITER_ENTRY_DECISION` case (for a repair after 24.8 `REPAIR_PATH_DECISION` and the budget checks); a pending or
   unknown operation holds the stage here.
4. For an audit, type each nominated route on pre-dispatch evidence — its structural 24.4 `AUDIT_ROUTE_ELIGIBILITY`
   before capability and availability, then its `AUDIT_ROUTE_CAPABILITY` and `AUDIT_ROUTE_AVAILABILITY` — which
   permit conditional dispatch only. Route every audit, protected or not, only by the one `PROTECTED_AUDIT_ROUTES`
   case that applies: a conditional primary or secondary dispatch, for non-protected work the recorded last-resort
   fallback of 24.4, or that case's hold, wait or stop on the exact head. Distinct Sol IDs confer no rights on one
   another.
5. For implementation or repair, apply `SECONDARY_ROUTE_SELECTION` on its pre-dispatch evidence; unknown primary
   availability goes back to the controller.
6. Match the entire stage to an adopted role. Check its dependencies, trust boundaries, host, validation access,
   known quota/context constraints and separate eligible auditor (in gate G, its witness) against A–G as
   applicable. A bounded edit still has to pass the complete validation ladder for its scope. A known shortfall
   blocks dispatch. Among equally qualified, authorized choices within the same routing priority, prefer the one
   with better observed usage per independently accepted comparable contract, including interruptions, repairs
   and re-audits. Keep API price, subscription allowance, credits and observed usage separate. With no
   comparable evidence, retain the accepted priority and record usage benefit as unproven. An unresolved tie
   with no adopted order returns to the controller before dispatch.
7. The controller fixes one exact ID before substantive execution. The executing session confirms 24.12 and, for a
   writer, its local preconditions under 24.5 `MUTATION_PERMISSION`, for an auditor 24.4 `AUDIT_SESSION_ADMISSION`.
   An unmet gate returns to the controller. An interruption after work
   starts follows `INTERRUPTED_STAGE` below and retains the consumed slot.

**Prospective roles.** `gpt-6.2-sol` as an implementation or repair executor is `REJECTED`: no Sol-family id is
ever an executor. `gpt-6.2-sol` as independent and protected auditor is the named successor of
`GPT62_SOL_SUCCESSOR_ACTIVATION` (24.14): `ADOPTED_PROSPECTIVE_CONDITIONAL`, with no dispatch authority before
activation except its bounded qualification. The `gpt-6.1-terra` mechanical/visual profile is `EVALUATION_ONLY`: a
question for separately authorized evaluation on fixed examples outside a candidate lifecycle. `REJECTED`
excludes a role from consideration on the evidence reviewed. `ADOPTED_PROSPECTIVE` describes a role expressly
approved for future stages, routable only after the complete 24.14 transition and subject to every stage gate.
`claude-sonnet-5-5` as `SECONDARY_AUDITOR` is `ADOPTED_PROSPECTIVE_CONDITIONAL` per scope and is never a writer.
`claude-opus-5-6` as `PRIMARY_WRITER`, `claude-sonnet-5-6` as `SECONDARY_AUDITOR` per scope (never a writer) and Dot as
`CONTROLLER` (never an auditor or writer) are the named successors of 24.14 `NAMED_SUCCESSOR_ACTIVATION`:
`ADOPTED_PROSPECTIVE_CONDITIONAL` per unit, with no dispatch, stage or controller authority before their unit is
`S2_SUCCESSOR_EFFECTIVE` except their bounded qualification. These labels grant no permissions.

Changing an executor, audit or controller role — other than the named conditional activations that
`GPT62_SOL_SUCCESSOR_ACTIVATION`, `SECONDARY_AUDITOR_SCOPE_ACTIVATION` and `NAMED_SUCCESSOR_ACTIVATION` (24.14)
already define — requires a separate prospective controller adoption decision and
protected control-plane amendment. For the exact proposed ID and role, supply attributable host selection, supported
effort and speed, actual runtime and thinking, and a representative whole-stage result with independent
correctness and validation evidence. Compare end-to-end usage and completion risk against the accepted lane.
For an audit role, test detection of known material defects and false findings. Evaluate family-correlated
errors separately from the absolute same-ID exclusion. Any future Sol executor requires an explicit bounded
exception to the Sol-family prohibition; no amendment proposes one.

- `EXECUTOR_EVIDENCE_KINDS` — the host supplies selection and capability (`HOST_CAPABILITY_EVIDENCE`). The
  executing session supplies raw model, thinking and effort (`EXECUTION_IDENTITY_EVIDENCE`). The controller
  authorizes one stage prospectively (`CONTROLLER_AUTHORIZATION`). The assigned writer confirms runtime,
  checkout and ability to finish before its first mutation. Each record retains its own source.
- `ACTIVATION_GATES` — **controller pre-dispatch of a `SECONDARY_WRITER` stage**. In `MODEL_RUNTIME_PROOF`, record the decision and basis for
  each of A–G against the named stage and `STATE_PIN`. Identify the controller prompt or accepted supplement,
  its time, and the source and time of volatile evidence. The controller may authorize the stage conditional on
  the writer's D/E and local confirmations. Until then only read-only preflight can run. A preflight-only
  request grants no write authority. A missing controller decision requires a prospective controller supplement.
  - **A · Route reason and grant.** The recorded route reason with its evidence (`SECONDARY_ROUTE_SELECTION` above)
    and the applicable grant (actor, scope, conditions, expiry; 24.5 `GRANT_APPLICABILITY`). A is an input of that
    decision, never its output. Reason evidence without a grant, a preference presented as a failure, price or a
    host listing never satisfies A.
  - **B · Selection.** Records the output of `SECONDARY_ROUTE_SELECTION` case `R1_ROUTE_SECONDARY`:
    `EXECUTOR_ROUTE=SECONDARY_WRITER`, the executor id, the route reason and the whole implementation or repair stage.
    Only the controller selects a route.
  - **C · Adoption.** Match the exact id to `SECONDARY_WRITER_ADOPTED_IDS`.
  - **D · Host capability.** Identify the host/client, model, supported effort selection under 24.12, shell/edit
    tools, isolated writer checkout and the tools and permissions needed for the whole validation ladder.
  - **E · Runtime.** Specify the required executing id, thinking enabled and the diagnostic needed to confirm both.
    Cite current-session evidence when available. When the session does not yet exist, record the condition
    explicitly. The writer confirms D and E in the actual session before any substantive work.
  - **F · Whole stage.** The controller explicitly judges whether this executor can deliver the complete semantic
    boundary or blocker inventory and its validation. Give the basis (scope, dependencies, capacity constraints)
    before dispatch. Known shortfalls block. Unavailable usage figures stay `UNKNOWN`. An executor estimate, a
    successful handoff or a decision made after substantive work cannot fill a missing controller judgement.
  - **G · Independent audit feasibility.** Consume the stage's `COMMON_AUDITOR_ROUTE_ADMISSION` result (24.7) and
    record: the current verified route state and its record origin; the resolved `ACTIVE_SOL_AUDITOR` model id; the
    candidate's actual `MATERIAL_AUTHOR_SET` and, labelled apart from it, its author projection (24.4: that set plus
    this stage's nominated executor id); and, for each audit route that the candidate's protection class permits, its
    24.4 `AUDIT_ROUTE_ELIGIBILITY` against that projection and its `AUDIT_ROUTE_CAPABILITY`. Permitted are, for
    protected work, the members of the `ELIGIBLE_PROTECTED_ROUTE_SET` of `PROTECTED_AUDIT_ROUTES` (the primary, or an
    `EFFECTIVE` `PROTECTED` secondary scope), otherwise the primary or an `EFFECTIVE` `ORDINARY` secondary scope.
    - G passes exactly when the core route and every material author are resolved and at least one permitted route is
      itself both `ELIGIBLE` and `CAPABLE` on current attributable evidence: the witness, recorded with its host,
      literal and path. Evidence of different routes or hosts never combines into a witness. An `INCAPABLE`,
      `UNPROVEN` or `CONTRADICTORY` route is no witness; nor is a scope that is not yet `EFFECTIVE`, because 24.14
      `QUIESCENT_ACTIVATION_BOUNDARY` admits no activation while this candidate is open; nor is the
      `NON_PROTECTED_AUDIT_FALLBACK`. An excluded or incapable route removes only itself.
    - G judges prospective feasibility only. It never consumes the later audit stage's availability (`UNKNOWN` or a
      temporary `LIMITED` never fails G), route reason, grant, selection, dispatch or session admission, and it
      supplies none of them: that stage's own `PROTECTED_AUDIT_ROUTES` case decides on the evidence current then.
    - Without a witness G fails: the stage is not dispatched and nothing is mutated. While `ACTIVE_SOL_AUDITOR` is
      `UNRESOLVED`, G cannot pass: no mutation, no guessed auditor, no automatic fallback, and no secondary route
      substitutes for the unresolved core route authority. Independence from every possible Sol id never substitutes
      for the resolved id, and neither A–F nor an `EFFORT_MISMATCH_WAIVER` (24.12) compensates for a failed G.
  - Gates A–G, the sole writer, writer-local validation and the publication its entry case admits stay mandatory. A
    route selected here before its stage is a controller route, never a provider's unapproved internal model
    substitution (`MODEL_FALLBACK`, 24.12).
- **Executor entry.** Bind the controller's complete record to this stage, base and host and confirm D and E from
  the actual selection and executing session; then apply 24.5 `WRITER_ENTRY_DECISION` and `MUTATION_PERMISSION`
  exactly as the primary writer does. All A–G must pass before branch creation, editing or any other candidate
  mutation. A preflight stop consumes
  no specialist slot. Only the controller can supply a missing pre-dispatch decision, prospectively while the stage is
  unstarted. Report both records in the handoff.
- `EXECUTOR_STAGE_RULES` —
  - Stage boundary: a stage's executor is fixed before its first substantive work, and the executing provider changes
    only between stages. A Claude execution stopped by quota before any substantive work was no meaningful prompt
    (24.8) and consumed no slot, so its stage is still at its boundary.
  - One writer: the routed executor is the candidate's only writer for that stage — no Claude or other session
    mutates the candidate concurrently — and one open PR holds.
  - One lifecycle: the executor stage takes the slot of the primary stage it replaces, inside the 24.8 budget. A
    change of executor model or provider never resets the count or adds a slot; 24.8 `REPAIR_PATH_DECISION`,
    `ROOT_CAUSE_ESCAPE`, exact-head binding, exact-head required CI and the human's exact-head merge authority are
    unchanged.
  - Independence: every model id that implemented or repaired any part of the candidate, on any host, is an
    implementer of it (`NO_SELF_AUDIT`, 24.4). A Codex executor never audits, and its self-review is
    `SELF_AUDIT_ONLY_NOT_INDEPENDENT`. Protected work is audited only under `PROTECTED_AUDIT_ROUTES` and otherwise
    holds, waits frozen on its exact head or stops with proof, as that decision's case states.
- `INTERRUPTED_STAGE` — an executor, Claude or Codex, that loses its quota or availability after substantive work
  stops mutating, and nothing restarts or continues its stage under another executor silently. The controller
  assembles from live evidence the progress, the candidate state (local changes, commits, pushed head, PR), each
  launched operation's 24.5 `OPERATION_DISPOSITION` and the consumed slot, and adjudicates under 24.8 unchanged: the
  slot stays consumed; the same execution resuming in its retained context, under the same serious prompt and model id
  once its provider recovers, is one execution that waited and consumes no new slot, re-proving local and live state
  before its next mutation; any other continuation — a fresh-context restart or another executor — is a new specialist
  execution that starts from a controller-named exact state and counts against the same hard maximum. The controller
  records which later stages the remaining budget still admits; it never creates a slot, never uses the fifth slot
  outside its 24.8 purpose, never grants a repair that 24.8 `REPAIR_PATH_DECISION` does not admit and never lets an
  unfinished stage bypass a protected gate. When no continuation fits, the stage waits for its own execution to resume
  or the candidate stops with proof. `OPERATIONAL_INTERRUPTION` (24.8) applies the same rules to every specialist
  execution, audits and qualifications included.

### 24.4 Independent audit (GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1), protected Class C, complete blocker collection and Sol usage efficiency

- `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` — the `ACTIVE_SOL_AUDITOR` (24.3; the id resolved by 24.7
  `SOL_ROUTE_STATE_RESOLUTION`) is the PRIMARY independent auditor of
  every serious crypto_core PR candidate; requested effort `Ultra` (recorded literally, 24.3; mandatory for
  protected audits, 24.12) at `STANDARD` speed. An audit under this rule is: fresh context; pinned to the exact
  head; READ_ONLY with zero repository or GitHub mutation; after canonical adoption route-admitted under
  `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7), dispatched only by a dispatch case of 24.3 `PROTECTED_AUDIT_ROUTES` on its
  typed route results and then
  admitted in session under `AUDIT_SESSION_ADMISSION` (24.12 `PATH_A`, `PATH_B` where
  expressly authorized, or the named stage of a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`) before any substantive audit work; performed by a lane — and an executing model — that neither implemented nor repaired any part of this
  candidate lifecycle; exhaustive over the declared semantic boundary (`COMPLETE_BLOCKER_COLLECTION`);
  materiality-aware (`AUDIT_MATERIALITY_BOUNDARY_V1`); evidence-backed; and run under
  `SOL_AUDIT_USAGE_EFFICIENCY_V1`, which removes duplicated work and never audit scope. Every whole-contract re-audit
  after a repair meets the same standard. A `SECONDARY_AUDITOR` routed under `SECONDARY_ROUTE_SELECTION` within its
  effective scope (24.3, 24.14) audits to this same standard on `PATH_A`, and every rule below that binds the primary
  auditor binds it too.
- `PROTECTED_UNIFIED_AUDIT` — a candidate is protected when it touches any protected trigger: digest
  recomputation/consumption, expected-digest anchors, canonical serialization, reseal/provenance,
  mutable/stateful/TOCTOU behavior, denominator or record-set integrity, duplicate/replay defense, Decimal/Fraction
  financial arithmetic, governance thresholds, fail-closed trust transitions, READY/ADMITTED/ACCEPTED transitions,
  SM-5/SM-6, Stage-4 completion, machine-time provenance, readiness/Deribit, connector-ready transitions,
  live/private API, orders/order routing, scheduler/auto-loop, shadow/live, capital mutation, edge/profitability
  claims, complex CodeQL/security, or a change to this control plane and its adapters. Uncertainty whether a
  trigger applies counts as protected. For a protected candidate ONE audit execution on a `PROTECTED_AUDIT_ROUTES`
  route (24.3) satisfies together the independent audit, complete blocker collection, the protected Class-C
  cross-contract audit and the terminal audit decision, provided every requirement of
  `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` holds; a whole-contract re-audit on such a route does the same for a
  repaired head. The same exact head is never audited twice merely because ordinary and protected review were once
  separate lanes. When no protected route can legally run, the protected gate applies that decision's case: it holds
  (`P0_UNRESOLVED_AUTHORITY`, `P5_PRIMARY_UNSETTLED`, or `P3_PRIMARY_AUTHOR_EXCLUDED` pending a grant, evidence or the
  secondary's recovery), WAITS on the frozen exact head (`P2_PRIMARY_UNAVAILABLE`,
  `CLASS_C_LANE_REQUIRED_BUT_UNAVAILABLE`) or stops with proof (`P3_PRIMARY_AUTHOR_EXCLUDED` with no independent
  route); GPT-6 Astra, Codex GPT-5.6 Sol, Claude Opus 5.5, Claude Opus 5.6, GPT-6.2 Astra, an
  `ORDINARY`-only secondary auditor, the ChatGPT controller, ChatGPT Work, Dot in any role and any self-review never
  satisfy a protected audit, and none silently substitutes for it.
- `NON_PROTECTED_AUDIT_FALLBACK` — for a candidate with NO protected trigger only, and only in the non-protected
  `P2_PRIMARY_UNAVAILABLE` case of 24.3 `PROTECTED_AUDIT_ROUTES` (the primary's positive limitation, `R1` not selecting
  a secondary), for a reason recorded in the task handoff (never as durable model state) that names that limitation —
  `GPT61_SOL_UNAVAILABLE` (D unavailable, or C `INCAPABLE`), `GPT61_SOL_QUOTA_BLOCKED` or
  `GPT61_SOL_RUNTIME_PROOF_STOPPED_BEFORE_SUBSTANTIVE_AUDIT` (an earlier admission stop), with the secondary route's
  case recorded — the ChatGPT controller may perform it while it is the `ACTIVE_CONTROLLER` (24.3), as the last
  resilience mechanism and never as default routing, provided
  it (including through ChatGPT Work) neither implemented nor repaired the candidate. A fallback audit meets every
  requirement of `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` except the lane, records its fallback reason, and never
  satisfies a protected audit. While any other holder is the `ACTIVE_CONTROLLER`, or the controller unit has no holder,
  the fallback does not exist: Dot never performs or inherits it, and the non-protected `P2` case takes its secondary
  route or waits on the exact head. GPT-6 Astra and Codex GPT-5.6 Sol are no fallback lane. An unresolved auditor route
  is never a fallback reason: the audit holds under `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7); nor is an unresolved
  author (`P0`), the primary's author exclusion (`P3`) or an unsettled or withheld primary (`P5`). No independent
  eligible reviewer → `STOP_WITH_PROOF`; no other reviewer lane is added.
- `NO_SELF_AUDIT` — independence eligibility is decided BEFORE operational availability, for the audit and the
  re-audit alike: a lane that implemented or repaired any part of this candidate lifecycle is ineligible, and so is
  any execution on the same model id — the nominated id before dispatch (`AUDIT_ROUTE_ELIGIBILITY`), `MODEL_ACTUAL`
  in session (`AUDIT_SESSION_ADMISSION`). Implementation or repair by ChatGPT Work counts as the
  ChatGPT controller's own and as its executing model's own, so a ChatGPT Work or Codex execution on
  `gpt-6.1-sol` that implemented or repaired any part of a candidate makes GPT-6.1 Sol ineligible to audit it. The
  exclusion removes only that model's route: protected work continues only on another eligible route that
  `PROTECTED_AUDIT_ROUTES` derives (`P3_PRIMARY_AUTHOR_EXCLUDED`), otherwise that case's hold or stop. GPT-6.1 Sol is
  READ_ONLY in this workflow
  and is routed to no implementation or repair (24.3). No model audits its own implementation or repair; a Claude
  implementer's self-review, like any same-model review of its own work, is `SELF_AUDIT_ONLY_NOT_INDEPENDENT` and
  satisfies no audit. A `SECONDARY_WRITER` stage (24.3) counts as its executing model id's own on every host, and no
  Sol-family id ever runs one, so that route never consumes a Sol auditor's independence. The `SECONDARY_AUDITOR`
  never audits its own introducing amendment or any candidate whose material author set includes its model id.
- `MATERIAL_AUTHOR_SET` — every execution or contributor whose content materially forms the candidate: each
  implementing, repairing or continuing writer, its delegates and subagents, ChatGPT Work, and controller or Dot text
  adopted into the candidate by direct material reuse. Neutral advice, requirements and review findings that a writer
  independently implements are not authorship. A contributor whose identity or materiality is unresolved stays in the
  set as `UNRESOLVED`; a label, host, family name or role claim proves nothing. The set records actual authorship
  only, so a writer that is merely nominated is no member: for writer gate G (24.3) the controller judges eligibility
  against a labelled hypothetical projection — this set plus the nominated executor id, an input fixed before any
  selection — which is never recorded or reported as actual authorship. Dot is such a contributor in every role: its
  name, role, product description or controller qualification never resolves its backend identity, so Dot text
  materially reused in a candidate keeps Dot in the set as `UNRESOLVED` (holding every route, `P0`) unless that backend
  is execution-proven on `PATH_A`. The requirements, blocker identities and validation demands that any controller
  compiles into a serious prompt are not authorship; candidate text whose origin is concealed or misattributed is a
  material contradiction that holds every route until its author is resolved.
- `AUDIT_ROUTE_ELIGIBILITY` — the one structural pre-dispatch decision per nominated audit or re-audit route (24.3
  `PROTECTED_AUDIT_ROUTES` layer B), taken by the controller before capability and availability on evidence that
  exists before dispatch: (1) the core route authority resolved (24.7, never `UNRESOLVED`); (2) every material
  author's identity resolved; (3) the nominated model id outside the `MATERIAL_AUTHOR_SET` (`NO_SELF_AUDIT`), for
  writer gate G outside its labelled projection; (4) the role routable for the stage — the resolved
  `ACTIVE_SOL_AUDITOR` as primary, or the `SECONDARY_AUDITOR` with the scope of the stage's protection class
  `EFFECTIVE` (24.14; an `ORDINARY` scope never for protected work) and the nominated id that scope's
  `ACTIVE_SECONDARY_AUDITOR` (24.3, resolved under 24.7). The first failing condition decides: HOLD (1 or
  2, for every route); `AUTHOR_EXCLUDED` for that route only (3, a self-audit); `NOT_ROUTABLE` for that route only
  (4); otherwise `ELIGIBLE`. It never consumes host capability, availability, a route reason or a grant. Dispatching a
  secondary route also needs `R1_ROUTE_SECONDARY` (24.3: its recorded route reason and applicable grant), which
  consumes this result. This pre-dispatch layer — the three typed route results below, and `R1` for a secondary route
  — permits conditional dispatch only: it never consumes, and never substitutes for, the dispatched session's
  evidence.
- `AUDIT_ROUTE_CAPABILITY` — the one prospective technical-capability decision per nominated route (layer C), on the
  controller's current host record (24.3 `EXECUTOR_EVIDENCE_KINDS`) and independent of B and D. Each host-and-path
  combination on that record is judged on its own, never a guessed one. Its elements: a supported
  host; the required literal offered there (24.12 `SOL_AUDIT_EFFORT_POLICY`: `Ultra` for a protected primary audit,
  the controller's recorded available literal for a non-protected one; `SECONDARY_AUDITOR_EFFORT_POLICY`: the scope's
  qualified literal); an assurance path the role may use — `PATH_A` for the `SECONDARY_AUDITOR`; for the primary
  `PATH_A`, an expressly authorized `PATH_B` or the named stage of a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`; and every
  other mandatory prospective host prerequisite. The first that applies decides: `INCAPABLE` (an element positively
  absent, recorded as `HOST_UNSUPPORTED`, `LITERAL_UNAVAILABLE`, `ASSURANCE_PATH_UNAVAILABLE` or
  `PREREQUISITE_MISSING`); `CONTRADICTORY` (conflicting evidence on an element); `CAPABLE` (every element positively
  evidenced); otherwise `UNPROVEN`, as is a route with no recorded combination. With several combinations the route is
  `CAPABLE` when one of them is, and is then nominated — availability and dispatch included — on such a one; it is
  `INCAPABLE` only when every one is, otherwise `CONTRADICTORY` when one is, else `UNPROVEN`. Only `CAPABLE` permits
  dispatch, so no route is dispatched at an unauthorized alternative literal; `INCAPABLE` is a positive limitation;
  `UNPROVEN` and `CONTRADICTORY` are neither and need evidence or resolution. Writer gate G (24.3) consumes this
  result before the audit stage exists, so for G the path element is positive when 24.12 admits the path for that role
  and scope and the recorded host can supply what the path requires of a host. The audit stage's own express
  authorization, attestation and admission stay mandatory for that stage; G neither requires nor presumes them. A path
  that 24.12 or a current human decision excludes, or a candidate-specific admission without its attributable
  decision, is absent.
- `AUDIT_ROUTE_AVAILABILITY` — the one operational-availability decision per nominated route (layer D), on the
  route's own limit or error message, a current attributable firsthand human statement (24.3 reason evidence) or a
  recorded earlier instance. The first that applies decides: `CONTRADICTORY` (conflicting evidence); `LIMITED`
  (positive evidence that the route is unavailable or quota-blocked, or that its session stopped before substance
  under `AUDIT_SESSION_ADMISSION` for this stage, until the controller records the cause corrected or reset);
  `AVAILABLE` (positive current evidence); otherwise `UNKNOWN`. `AVAILABLE` and `UNKNOWN` both permit conditional
  dispatch, because the dispatched session's own admission is the availability test and a pre-substance stop consumes
  no slot (24.8); only `LIMITED` is a positive limitation, and `CONTRADICTORY` blocks dispatch until resolved.
- `AUDIT_SESSION_ADMISSION` — the one in-session admission of a dispatched audit or re-audit session, before any
  substantive audit work. It consumes: the controller's dispatch record (the route's 24.3 `PROTECTED_AUDIT_ROUTES`
  case with its typed A–D basis, and `R1` for a secondary route; the stage, exact head, nominated id, path and
  literal); the session's 24.12 runtime row; the
  path-specific `INDEPENDENCE_ASSURANCE` row below, evaluated with the session's own evidence; a fresh READ_ONLY
  context with no writer role or authorship; and no contradiction — an actual identity different from the nominated id
  or equal to a material author, a newly known or unresolved author, a changed head, a lost authority, a nominated id
  other than its unit's resolved holder (24.7) or a dispatch record not issued by the resolved `ACTIVE_CONTROLLER`.
  PASS permits substantive work. A failure stops before substance with no verdict and no slot (24.8) and returns the
  unstarted stage as recorded evidence for a new routing instance: the route's `AUDIT_ROUTE_AVAILABILITY` becomes
  `LIMITED` for the stage, an unresolved author holds every route (`P0_UNRESOLVED_AUTHORITY`), an actual author match
  records that route `AUTHOR_EXCLUDED`, and no grant cures either. A retained same-execution resumption re-proves this
  admission (24.8 `OPERATIONAL_INTERRUPTION`).
- `INDEPENDENCE_ASSURANCE` — the path-specific independence row, evaluated in `AUDIT_SESSION_ADMISSION` with the
  dispatched session's own evidence; its pre-dispatch prerequisites (every author resolved, the nominated id outside
  the set) are `AUDIT_ROUTE_ELIGIBILITY`'s. One row applies:

| Audit path (24.12) | Independence established when | Residual limitation recorded |
|---|---|---|
| `PATH_A` | Every material author's actual identity is resolved, and the auditor's execution-proven `MODEL_ACTUAL` is none of them | None for model identity |
| `PATH_B` (Sol primary auditor only) | Every material author's actual identity is resolved on `PATH_A`; the attested selected model is none of them; the audit runs in a fresh READ_ONLY process with no writer role or authorship | Actual model-level separation is not positively proven and an undisclosed provider fallback cannot be conclusively excluded; no claim of `PATH_A`-equivalent assurance |
| `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION` (24.12; its named `PRIMARY_AUDITOR` stage only) | Every material author's actual identity is resolved on `PATH_A`; the directly selected model is none of them; the audit runs in a fresh READ_ONLY process with no writer role or authorship | Actual model-level separation `UNPROVEN`; only the telemetry the admission names stays `UNKNOWN`; no claim of `PATH_A` or `PATH_B` assurance |
| Any path, a material author `UNRESOLVED` | Never: the audit HOLDS until the identity is resolved or the controller adjudicates the contribution non-material on evidence | — |
| Any path, auditor id equal to a material author id | Never: `SELF_AUDIT_ONLY_NOT_INDEPENDENT` | — |

  No grant, waiver or availability need cures a failed row. Provider correlation is recorded where material and is
  never claimed as provider independence. The controller's admission decision and the audit handoff carry the row
  and its residual limitation.
- `RUNTIME_PROOF_BEFORE_AUDIT` — an auditor establishes runtime admission (24.12), within `AUDIT_SESSION_ADMISSION`,
  before any substantive audit work.
  A failed admission stops before auditing, delivers no verdict and consumes no specialist slot (24.8). An audit that
  did substantive work and is then found runtime-ineligible (a known wrong model, a prohibited fallback, required
  thinking `DISABLED` or `UNKNOWN` where its 24.12 row does not allow it, an unsupported selection or a missing
  governing authority) is procedurally
  invalid: it consumed its slot, delivers no usable verdict, and only the 24.8 replacement rule applies.
- `COMPLETE_BLOCKER_COLLECTION` — an audit never stops at the first defect. It returns the COMPLETE current
  material P1/P2 set of the declared semantic contract in one exhaustive pass, to the practical limit of that
  bounded contract, each finding with exact evidence. One-finding-at-a-time auditing, and the loop finding →
  repair → finding → repair, are forbidden: each audit is exhaustive, each repair is consolidated by root cause and
  followed by one whole-contract re-audit, and only 24.8 `REPAIR_PATH_DECISION` admits a repair. A verdict without complete blocker collection is procedurally invalid (24.8) and
  can neither accept a candidate nor open the repair.
- `AUDIT_MATERIALITY_BOUNDARY_V1` — a finding blocks merge as P1/P2 only when the auditor demonstrates MATERIAL
  relevance inside the CURRENT declared contract.
  - P1: a concrete correctness, safety or trust failure on a supported path that can accept invalid evidence or
    state, advance an invalid gate, authorize an invalid trust transition, violate provenance, authority or
    governance integrity, violate a hard safety rail, or materially break a capital, readiness or security
    boundary in scope.
  - P2: a concrete material correctness, determinism or fail-closed defect inside the declared supported semantic
    contract that blocks acceptance but does not rise to P1.
  - Every P1/P2 names the exact invariant, the exact source evidence, the supported or public entry or consumer
    path, the resulting semantic or trust effect, why it is material, and the minimum regression proof.
  - A theoretically stronger implementation is not automatically required. A finding is P3 /
    `OUT_OF_SCOPE_HARDENING` by default when its only reproduction needs `object.__new__` or bypassed
    initialization, direct mutation or corruption of frozen internals, direct misuse of a private helper no
    supported consumer reaches, monkeypatching or interpreter corruption, an object state no supported builder,
    parser or consumer can produce, hypothetical future API behavior, a naming/style/refactor preference, generic
    extra defensive hardening, or "another negative test would be nice" without a demonstrated material defect.
  - Such a finding is promoted to P1/P2 only when evidence proves that a supported entry path reaches it, that a
    current consumer accepts such input, that an explicit public verifier contract promises that behavior for
    arbitrary objects and the promise is load-bearing, or that a hard safety or trust rail is actually violated.
  - Materiality never downgrades a defect that a supported entry path or current consumer can reach, and
    throughput is never a reason to reclassify a real correctness or safety defect. The auditor never enlarges the
    semantic contract to manufacture a blocker (24.13).
- `FINITE_AUDIT_RULE` — the audit question is "is the DECLARED supported semantic contract correct and safe?",
  never "can any imaginable object or theoretical universe produce another hardening opportunity?". The audit
  ends when the bounded contract has been exhaustively covered, its material authority and trust transitions have
  been checked, and the complete current material P1/P2 set is collected; remaining observations are P3 /
  `OUT_OF_SCOPE`, and further P3 observations never keep an audit open.
- `SOL_AUDIT_USAGE_EFFICIENCY_V1` — GPT-6.1 Sol allowance buys independent judgment, never mechanical work: the
  controller and Claude absorb every task that needs no independence. Audit completeness is never traded for
  allowance — an audit is never narrowed, shortened or fragmented to save usage — and a prompt is never inflated to
  consume it.
  - `SOL_AUDIT_PREFLIGHT_PACKET` — before every Sol audit or re-audit the controller supplies, as governance (24.8):
    the applicable external decision and approval evidence under `APPROVAL_SOURCE_PACKET` (24.5),
    the PR number, base SHA, head SHA, head tree when known, changed files, the semantic boundary, the
    required-check snapshot, the review-thread snapshot, the known P1/P2 identities and, for a re-audit, the old
    head and the previous audit's blocker identities. These values travel inside the canonical serious-prompt
    fields (24.6) — the PR, SHAs, tree, changed files and check and thread snapshots in `STATE_PIN`, the boundary in
    `SEMANTIC_BOUNDARY`, the known and previous blocker identities in `BLOCKER_INVENTORY` — never as a separate,
    reordered block. The auditor re-proves its exact head, changed scope and required checks once; it does not poll
    CI, rediscover the PR, enumerate unrelated history, replay chat history or reread every repository document.
    A stale base/head or missing, pending or failed required exact-head CI/CodeQL returns to the controller
    before substantive audit. The only exception is a first audit admitted in `REPAIR_ONLY` mode under
    `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` below; nothing admits a stale head or a pending, missing, stale,
    infrastructure-only or unclassified check, and nothing admits a failed check to a re-audit. After adoption the
    packet carries the `COMMON_AUDITOR_ROUTE_ADMISSION` result — the resolved route state, its record origin and the
    resolved auditor id (24.7) — and the route's 24.3 `PROTECTED_AUDIT_ROUTES` case with its typed A–D basis (and
    `R1` for a secondary route) in `MODEL_RUNTIME_PROOF`. For a `PATH_B`
    admission the packet also carries the attributable human selection attestation and the controller's admission
    decision, and for a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION` its attributable decision, the direct selection, the
    named `UNKNOWN` fields and the controller's admission recording the gap (24.12). A verdict missing the complete material P1/P2 inventory cannot support
    acceptance or dispatch of a repair.
  - Read scope — the whole declared semantic contract, approached from the exact changed files, their direct
    authority, their immediate load-bearing dependencies and the exact-head tests and CI, with targeted
    adversarial probes for material trust questions. It widens only where a concrete material concern requires it,
    never by a broad repository scan without a concrete material audit question.
  - Evidence reuse — the auditor does not rerun the canonical full suite merely to duplicate it when the
    implementer ran it after the final mutation, exact-head required CI is green and no contradiction exists, and
    it does not repeat an accepted expensive probe whose exact code and authority are unchanged. Scratch or
    adversarial probes reproduce independently wherever a material trust question needs it; a contradiction, a
    missing or failed gate, or a trust question the evidence does not settle is investigated. Reuse is never test
    weakening.
  - Re-audit — every re-audit stays whole-contract, never repaired-lines-only. It inspects
    OLD_HEAD..REPAIRED_HEAD first, maps the change to the affected invariants, proves the other load-bearing
    surfaces unchanged, re-covers the entire contract through source, test and CI evidence (reusing accepted
    evidence only where exact bytes and authority are unchanged), reruns adversarial probes mainly on repaired or
    newly affected trust paths, investigates any concrete new concern wherever it lies, and collects the COMPLETE
    current material P1/P2 set. Any material P1/P2 after a repair leads to 24.8 `REPAIR_PATH_DECISION`, whose
    default is `FIXED_POINT_STOP`.
  - Once `FINITE_AUDIT_RULE` is satisfied, the auditor adds no P3 or theoretical-hardening work.
  - Effort, speed, subagents and usage telemetry follow 24.12, and the compact audit handoff 24.6. The objective is
    several substantive Sol audits per allowance window through removed duplication alone; no prompt count, quota
    size, credit amount or price is doctrine (24.11).
- `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` — closes the first-audit deadlock in which a failed required check blocked the
  only audit that could open the one consolidated repair. It waives no check and adds no stage, audit, repair or
  slot. An eligible terminal candidate-caused required-check failure may admit the FIRST independent whole-contract
  audit in `REPAIR_ONLY` mode; never a re-audit.
  - Failure classes, decided by the controller on source-grounded evidence and confirmed or rejected by the auditor:
    `CANDIDATE_SEMANTIC_DEFECT` — a genuine supported-path defect, classified P1 or P2 under
    `AUDIT_MATERIALITY_BOUNDARY_V1`; `CI_GATE_BLOCKER` — an independently confirmed actionable CI-only problem that
    requires correction (for example a reproducible static-analysis false positive with a feasible authorized
    correction), carrying no manufactured semantic severity; `INFRASTRUCTURE_FAILURE` — a service or status problem
    for controller-managed recovery under section 3 and the applicable action authorization, never a candidate
    repair; `UNCONFIRMED_OR_UNCLASSIFIED` — anything else, which opens nothing. A genuine security issue is never
    classified as a harmless false positive.
  - `ELIGIBILITY` — every condition holds on fresh evidence, or the audit is not dispatched; unknown, contradictory
    or stale evidence stops:
    1. the candidate lifecycle is governed by this adopted policy;
    2. the implementation handoff (24.6) is complete and the head is frozen — no pre-audit patch;
    3. the controller has proven the exact base, head and tree, the required-check configuration, each required run's
       identity and attempt, the relevant code-scanning analysis revision and the failure provenance;
    4. every required check is terminal — none pending, queued, missing, stale or unclassified;
    5. every failing required check is specifically classified, and none is `INFRASTRUCTURE_FAILURE` or
       `UNCONFIRMED_OR_UNCLASSIFIED`;
    6. each failure has source-grounded evidence of a candidate-caused defect or a reproducible static-analysis false
       positive, with a feasible correction inside the authorized files and semantic boundary;
    7. the writer's applicable local validation (24.5) for that exact tree is complete, and no known required local
       validation failure was published as a compliant implementation;
    8. no unresolved security issue is classified as a harmless false positive, no unrelated legacy failure is
       attributed to the candidate, and the correction needs no unsupported scope expansion;
    9. the 24.3 `PROTECTED_AUDIT_ROUTES` case for this audit stage returns a conditional independent whole-contract
       dispatch on pre-dispatch evidence — the `DISPATCHABLE` primary (`P1`) or a `DISPATCHABLE` secondary that
       `R1_ROUTE_SECONDARY` selects — exactly as for an ordinary audit (protected work: a route of
       `ELIGIBLE_PROTECTED_ROUTE_SET` alone); a hold, wait or stop case admits nothing, and the dispatched session's
       `AUDIT_SESSION_ADMISSION` follows dispatch and is no input here;
    10. the controller records the eligibility decision and the evidence for 1–9 in the `SOL_AUDIT_PREFLIGHT_PACKET`
        before dispatch.
  - `REPAIR_ONLY` audit mode — the audit meets every requirement of `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` and covers
    the ENTIRE declared contract under `COMPLETE_BLOCKER_COLLECTION`; it is never a CI-only review. The auditor first
    passes `AUDIT_SESSION_ADMISSION`, then re-verifies conditions 1–8 and may reject the controller's classification.
    It returns the complete material P1/P2
    inventory and, separately, `CI_GATE_BLOCKERS` (each confirmed failing check or alert by identity, with evidence
    and the correction it admits). A candidate-caused failure that is a genuine defect is reported as the P1/P2 it
    is, never as a `CI_GATE_BLOCKER`. `REPAIR_ONLY` never produces `ACCEPT` or merge readiness and never dismisses an
    alert, suppresses a check, weakens a test, waives CI or requests a dummy repair.
  - Repair opening — a valid complete P1/P2 inventory with at least one P1/P2, or at least one confirmed
    `CI_GATE_BLOCKER` even with an empty P1/P2 inventory, opens the consolidated repair (24.8) with the applicable
    action authorization. When no meaningful authorized repair remains, the candidate stops for controller terminal
    disposition (24.8).
  - Changed check state — eligibility binds the exact head, run identities and attempts and analysis revision
    recorded at preflight. A change before substantive audit work invalidates the preflight, not the budget: the
    controller re-preflights (a check now terminal green restores the ordinary path). A change after substantive
    work never converts `REPAIR_ONLY` into `ACCEPT`, never creates a free additional audit and never restores an
    allowance. Head movement stays governed by `VERDICTS_BIND_EXACT_HEAD` (24.8).
- Severity and threads: P3 is advisory, never blocks merge and never triggers `FIXED_POINT_STOP`. Current valid
  material P1/P2 review threads block; the ChatGPT controller adjudicates a disputed severity against the declared
  contract and this boundary with evidence (24.8). A same-model self-review is `SELF_AUDIT_ONLY_NOT_INDEPENDENT`
  and satisfies no audit.

### 24.5 Controller-mediated chain and CONTROLLER_ACCEPTED_STATE

Controller-mediated and sequential: no autonomous scheduler, no auto-loop, no direct model-to-model runtime
messaging, one repository writer at a time, one open PR, no concurrent patching; every stage ends with exactly
one next safe action. Reports are claims until the controller verifies them, and only verified evidence enters
`CONTROLLER_ACCEPTED_STATE`. Never vote or average model answers: resolve a disputed claim with controlling
evidence (`LIVE_STATE_PRECEDENCE`, 24.7); an unresolved load-bearing dispute stays `UNKNOWN` and blocks merge.
`CONTROLLER_ACCEPTED_STATE` also holds the execution-ownership record: each candidate specialist execution the
controller dispatches, with its stage, model id and how it ended (handoff, stop, or interruption adjudicated under
24.8, including whether it may still resume). It travels in the accepted handoffs (24.6), never in a new registry,
and 24.14 relies on it to prove that no candidate stage is active. Each record entry is `ACTIVE`, `RESUMABLE`,
`ENDED` or `TRANSFERRED`; exactly one execution owns candidate mutation at a time. A dispatch that stops before
substantive work is recorded `ENDED` with count 0 (24.8) and leaves its stage at its boundary. `TERMINAL_OWNERSHIP` —
the one terminal-disposition predicate: an entry is terminal when it is `ENDED`, or `TRANSFERRED` by a completed
`EXECUTION_OWNERSHIP_TRANSFER`, and every operation it launched is `SETTLED` (`OPERATION_DISPOSITION` below). A
terminal entry keeps its recorded state, authorship and count; a `TRANSFERRED` entry is never relabelled `ENDED`. An
`ACTIVE` or `RESUMABLE` entry, or one with a `PENDING` or `UNKNOWN` operation, is not terminal, and no other execution
of the candidate starts while one exists. `EXECUTION_OWNERSHIP_TRANSFER` — only the controller ends a predecessor's
ownership and names a continuation; the predecessor is neither `ACTIVE` nor able to resume, and its entry becomes
`TRANSFERRED`. Before a successor owns mutation, the controller proves and records: the predecessor execution's
disposition and its previous mutation status; the base,
branch, exact head and tree and the exact working diff (preserved or none); every launched operation with its
`OPERATION_DISPOSITION` (below) and effect, `CANDIDATE_OPERATIONS_SETTLED` holding; the `REMAINING_WORK` class
(below); validation run and unrun; known defects; the authority; the consumed executions; and the transferred scope.
An ended session is not settled operations: while an operation is `PENDING` or `UNKNOWN`, no successor owns
mutation. A predecessor's claims stay claims, and every
writer of the transferred work enters the material author set (24.4). A retained same-session resumption (24.8
`OPERATIONAL_INTERRUPTION`) is no transfer: it re-proves its own preserved state, runtime and authority visibly before
its next dependent action.

A merge requires, each freshly proven on the exact head: the independent audit clean under 24.4 — by an eligible
auditor route (24.3), which for protected work is a `PROTECTED_AUDIT_ROUTES` route, or for non-protected work only a
recorded `NON_PROTECTED_AUDIT_FALLBACK` audit — after the whole-contract re-audit of each repair that ran; no current valid
material P1/P2; exact-head CI terminal green, including the required tests and CodeQL; controller live-state
proof; and the human's explicit authorization naming the PR, the exact head and the merge command. Then standard
merge, post-merge verification (section 12; its local full-suite step under `POST_MERGE_LOCAL_SUITE_DECISION` below)
and the next action. These closeout steps are controller governance and consume no specialist prompt (24.8).

`HANDOFF_OWNERSHIP` — responsibilities do not overlap:
- WRITER (the `PRIMARY_WRITER`, or a routed `SECONDARY_WRITER`): the whole-stage implementation or repair, its
  self-review (`SELF_AUDIT_ONLY_NOT_INDEPENDENT`), the stage's local validation, the publication its
  `WRITER_ENTRY_DECISION` case admits (`PUBLICATION_DECISION`) and the exact-head handoff with clean isolated
  checkout proof.
  Writer mutation ends at that publication handoff: the handoff grants no further mutation, and the writer does no
  terminal CI polling. A later candidate mutation needs a new controller-routed stage.
- CONTROLLER: architecture, authority, dependency closure, live GitHub state, CI and CodeQL polling to terminal,
  failure classification (24.4), review and thread adjudication, the audit preflight, auditor route-state resolution
  and stage admission (24.7), the execution-ownership record, routing, authorized closeout and remote post-merge
  verification.
- AUDITOR: the independent complete semantic review, supported-path material adversarial probes and the complete
  blocker inventory (24.4). It re-proves exact head, scope and checks once — no routine polling and no unrelated
  repository archaeology.
- Attributable final-tree validation and unchanged accepted evidence are reused where 24.4 permits; revalidation
  follows a change of relevant bytes, authority, environment assumptions or a material trust question. No
  duplicate full-suite run exists solely for audit formality, and reuse never reduces independent verification.

The writer proves its local checkout, changed scope, validation, commit/tree and clean status at handoff.
The controller supplies the live GitHub state, polls CI and CodeQL to terminal, collects reviews and threads,
and refreshes the exact-head merge preflight (section 7). After the authorized mechanical standard merge,
it verifies the merged PR, the merge commit's ordered parents against the authorized base/head and its
tree against the accepted head tree at that base. Verify the resulting main SHA/tree, required post-merge
checks on that SHA, source-branch preservation where required, and open-PR count. Incomplete proof keeps
closeout pending. Use the existing GitHub connector or `gh` for the exact evidence, including pagination or
check runs the available connector view omits. Bind an authorized merge to the expected head. Ready-for-review,
merge and administrative closure (24.8 `ADMINISTRATIVE_CLOSURE`) each require authority for that action; after a
closure the controller verifies the remote closed-unmerged state, unchanged main and source-branch preservation. A tool's Always Allow setting grants no publication,
merge, capital or governance authority.

Keep local validation and checkout hygiene attributable to the executing host. `VALIDATION_LADDER_DECISION` — the one
decision of a stage's local pre-publication ladder, derived from the exact changed paths of its final tree against the
candidate's base, never from the task label or the entry or stage kind; sections 4–6, the adapters and the compiler
consume it. Exactly one case applies:

| Case | Exact changed scope | Ladder |
|---|---|---|
| `MARKDOWN_ONLY_LADDER` | Every changed path is Markdown documentation or governance text; no source, test, script, CI, dependency, configuration or runtime file | Exact changed paths; `git diff --check` and `git diff --cached --check`; a scoped stage whose tree equals the committed tree; the applicable existing setup checks, an existing executable check that reads a touched file included (as a targeted logged command); semantic checks of touched rules, references and negative cases. The product test ladder is `N/A` |
| `EXECUTABLE_LADDER` | Any other changed path | The full product ladder of sections 5–6: targeted tests → relevant suite → the full logged helper with `PYTEST_EXIT=0` → `git diff --check` |

The case governs implementation, repair, continuation and resumption alike: a repair whose repaired candidate stays
Markdown-only takes the Markdown ladder, and one that adds any executable path takes the executable ladder for the
whole candidate. A scope change during a stage re-derives the case. No unrun check is reported as PASS, and validation
evidence binds the exact tree it ran on: an earlier checkpoint tree's evidence never validates a different final tree.
Required remote CI and CodeQL and the post-merge verification of section 12 are unchanged by either case.

`VALIDATION_EVIDENCE_INTEGRITY` — a validation claim cites, for that exact tree: the command, interpreter, environment
and execution context; the logged run's identity and its full authoritative log; and the wrapper exit and the
test-runner exit, kept separate. Counts are the literal pytest summary of that log, or are labelled as derived from a
full authoritative progress log with its collection evidence; they are never inferred from a truncated tail, skip
reasons are never invented, and a missing value stays `UNKNOWN`. Collected, locally executed, hosted CI and scheduled
executions are distinct: a scheduled configuration, an expected skip or a collection count is no scheduled or hosted
run. The wrapper requirements and success signals of sections 5–6 stand. A writer may diagnose a named failure from
the controller's evidence. The auditor independently re-proves its head, scope and checks once (24.4).

`POST_MERGE_LOCAL_SUITE_DECISION` — the one decision of how the local full-suite step of a post-merge closeout
(section 12) proceeds on the merged main; section 12 carries its procedure. It binds only the closeouts that 24.14
`N7_POST_MERGE_TRANSITION` admits; any other closeout, the introducing one included, runs section 12 as its accepted
base states. It changes nothing else: every pre-publication ladder keeps the serial `PYTEST_EXIT=0` of
`VALIDATION_LADDER_DECISION`, every other section-12 step and remote gate stands, no sharded run, shard or sharded exit
is ever counted as a `PYTEST_EXIT` or as hosted CI evidence, and any other shard count or unqualified profile stays
diagnostic. The controller takes it before every launch and on every re-entry and records the case with its inputs in
the closeout packet. Five things stay apart and none stands in for another: a profile's qualification, the human
authority behind it, the controller's selection for this closeout (a preference that authorizes nothing), the run
authority of each launch, and the credit that only a complete success proof gives. Each instance consumes only
evidence recorded before it — the qualification's recorded result, this closeout's launch history and the continuity
records of earlier closeouts — and its own result is evidence only for a later instance (24.13
`DECISION_COMPOSITION`).

- Launch history — this closeout's local suite launches, each recorded with its command, run authority, binding,
  `OPERATION_DISPOSITION` and result and re-proven from the closeout record and local evidence. A launch is a command
  that started a test process. A command that the wrapper or orchestrator refused before any test process started is
  a settled non-launch, recorded with its cause; a history of only those holds no launch. A record that cannot show
  whether a launch happened is a missing history, never an empty one, and a run of another closeout, tree or task is
  no part of it. A settled launch is `COMPLETE` when it has the complete success proof of its kind (the serial
  wrapper's `PYTEST_EXIT=0` or the sharded success below), cited as `VALIDATION_EVIDENCE_INTEGRITY` requires, bound
  to this closeout's merged main with its evidence intact, and launched under run authority applicable at its launch.
  The controller disposes of the cause of every other settled launch, a launch without a result included, on recorded
  and independently checkable evidence before any further launch: `NO_PRODUCT_DEFECT` only when the cause is proven
  to lie outside the merged bytes (such as an interruption, a proven isolated harness or host fault, a binding made
  stale or unmatched by a proven outside cause, or a passing sharded run whose grouping was not confirmed);
  `PRODUCT_DEFECT` for a defect of the merged bytes, one that only the sharded run exposes, such as a concurrency
  defect, included; otherwise `UNDISPOSED` (no recorded diagnosis yet, an unexplained difference, a material
  contradiction or an unsettled containment breach). Explaining a cause never disposes of the defect it names.
- Run authority — each launch needs, at its launch, an `APPLICABLE` grant (`GRANT_APPLICABILITY`) for its own exact
  command, the serial wrapper or the wrapper with literal `-Shards 7`, that covers the launching role or session, this
  closeout's merged revision, the checkout and the launch context, with its source, scope and conditions and a use
  still remaining; the launch records it. A grant for one command never covers the other, and a standing grant covers
  a command only as far as its own scope names it. Assessing a grant spends nothing; a launch spends one use, a settled
  non-launch none.

The first row that applies decides, so a recorded failure outranks any success and a completed proof outranks every
fresh-launch condition:

| Case | Inputs | Output |
|---|---|---|
| `LOCAL_SUITE_HOLD` | The launch history missing or ambiguous; a launch `PENDING` or `UNKNOWN` (`OPERATION_DISPOSITION`); competing or unresolved ownership of the checkout | No launch and no result until resolved; a new grant changes nothing here |
| `LOCAL_SUITE_BLOCKED` | A settled launch without complete proof whose cause is `PRODUCT_DEFECT` or `UNDISPOSED` | The step fails while this row applies: no closeout success and no launch under this decision, whatever another launch shows; the failure and all its evidence stay reported. Only a first disposition of the recorded evidence, or one on new evidence, moves an `UNDISPOSED` cause; a `PRODUCT_DEFECT` stays |
| `LOCAL_SUITE_COMPLETE` | A `COMPLETE` launch | The step is complete with that launch: no further launch and no fresh grant |
| `SERIAL_RECOVERY` | One launch, a sharded one, its cause `NO_PRODUCT_DEFECT` | One serial wrapper run, its success that of section 12, under its own run authority; without it, HOLD |
| `FURTHER_SERIAL_RUN` | One serial launch, or two or more launches, each without complete proof and its cause `NO_PRODUCT_DEFECT` | One more serial wrapper run only under an explicit attributable human grant that names that further run of this closeout, given on the recorded causes; without it, HOLD. Never implicit and never sharded |
| `QUALIFIED_N7` | No launch; an `APPLICABLE` `N7_PROFILE_QUALIFICATION` of exactly the profile that will run; continuity proven before launch (below); the controller's recorded selection of N7 for this closeout; run authority for the N7 command | One official wrapper run with literal `-Shards 7` on the merged main, in the qualified checkout, launch method and environment |
| `SERIAL_DEFAULT` | No launch, and not `QUALIFIED_N7` | The serial wrapper of section 12, requiring `PYTEST_EXIT=0`, under its own run authority; without it, HOLD |

- `N7_PROFILE_QUALIFICATION` — qualifiability, kept apart from use: it admits a profile and runs nothing. A profile is
  one exact Windows host and checkout with its local line-ending settings, interpreter, installed distribution set,
  effective environment and launch method, `N=7`, the planner with its `FILE_WEIGHT_MS` and `DEFAULT_MS_PER_TEST`, the
  pytest configuration, the wrapper and the evidence module. Its qualifying pair is one serial wrapper run and one
  official `-Shards 7` run of the same tree and tested bytes in that checkout, each kept with its original full private
  logs, its trace or its receipt and verdict, and its separate exits; the sharded run `SHARDED_DECISION=PASS`; and the
  section-12 `compare` of the two `EQUIVALENT`, every difference and observation recorded; both runs show the same
  profile and collection. The qualification also records the baselines that continuity reads: the qualifying tree, the
  sharded run's worker traces (where each qualifying file ran and after which files) and the pair's hidden-input
  baseline below; a pair whose baseline is not established qualifies nothing. It is `APPLICABLE` only through an
  explicit attributable human grant for that qualification (no standing grant covers it) and the controller's
  qualification decision, taken after an execution that produced none of the pair has verified the original evidence,
  its record sets included, in place, and recorded with the profile and pair identities in the accepted handoffs
  — never in a registry or file in Git. No pair, tool verdict, green check or successful run qualifies itself. It ends
  when its evidence proves stale, revoked, superseded or contradicted, when a dispute arises that its retained evidence
  cannot settle, or at a requalification trigger. A pair produced before this rule's adoption qualifies only through
  this same grant and verification after it, and a verified admissible pair is never repeated for formality. A
  qualification consumes no closeout result but a recorded one that ends it: a requalification trigger, a
  disagreement or a failure whose cause lies in the profile (below).
- Continuity before launch — the controller proves that the inputs this run will test continue those of the qualifying
  pair, reusing what earlier closeouts under the same qualification recorded, and records the result:
  - Tracked bytes: it classifies from content, and from what that content reaches, every change between the
    qualifying tree and the merged tree. A section-12 requalification trigger in any change ends the qualification; a
    change it cannot classify, or a judgement from a file name or extension, a green check or silence, leaves
    continuity unproven. A tree is not its bytes: the checkout's local line-ending settings belong to the profile, and
    every tracked working file must be as those settings and its attributes write it (`git ls-files --eol`).
  - Git-hidden inputs, which `local_shard_evidence.py` binds although git shows none of them (an ignored file under the
    suite directory other than a bytecode cache, an ignored importable, package-metadata or pytest-configuration file
    elsewhere outside `.git` and `.venv`, a file pytest's configuration names): it takes one record per path by
    existing commands, since the module's output carries no per-path record and its manifest none for a directory
    link it follows. A record holds the path as the module names it; the module's value for it, which tells a link
    from a regular file (the raw-byte digest of a regular file, `missing` for an absent path or otherwise its kind,
    and for a symbolic link or junction the digest of its stored target text followed by one of these for what that
    reaches); and its resolved location with every symbolic link and junction met in resolving its whole path (its
    ancestors, the entry itself and each stored target followed in turn), each with its stored target text. Records
    are compared path by path in both directions, so an omitted path offset by an extra one is two differences, never
    an equal count. A difference only in the bytes of a regular file a path reaches, or a path present on one side
    only that reaches a regular file, is a change classified as above when every link and junction its resolution
    meets is met on the other side with the same stored target. Any other difference — a regular file replaced by a
    link or the reverse, a stored target, a link or junction met, a resolved location, a reached state — and any field
    that cannot be established (an unreadable entry or target, a loop, a reparse point of another kind) leave
    continuity unproven: a link retargeted to equal bytes withholds N7 although its name, the count and the bytes
    agree, while an unchanged link stays eligible. A closeout compares with the pair's baseline (below) the records
    it takes immediately before its launch with no other operation on the checkout in between; records of an earlier
    entry of the decision, or taken before another operation, are taken again. Before launch, a difference from the
    baseline that is not classified above is a changed baseline and, like a field not established, withholds N7:
    `QUALIFIED_N7` does not apply. Taken again at the check after the run (success below), any difference from the
    records with which continuity was proven is drift after review: the launch has no complete proof. A green run
    cures neither, since equal bindings at its start, end and currentness check prove only its own stability. An
    aggregate digest or count never identifies a path, and it covers no link or junction that its manifest does not
    list, such as an ancestor the walk passed through: equal digests never show an unchanged chain. It binds records
    only to the run that recorded it, and no digest has to persist across a merge.
  - The pair's hidden-input baseline is fixed in the pair's own time. For a nonempty hidden domain the pair keeps,
    whichever of its runs comes first, a record set of its checkout taken immediately before each run's launch and
    one taken immediately after that run's wrapper exits, with no other operation on the checkout between a set and
    its launch or exit, and a fifth set, taken after the `compare` with none in between, that corroborates them. Each
    set keeps its original output and names its checkout, the execution that took it, its observation point and its
    own start and finish times. A run's id exists only from its launch, so the set before a run joins that run by
    chronology: the set finished before the run's own recorded start, the wrapper command was the next operation on
    the checkout, and the execution that took the set enters beside it the id the wrapper then printed; a set that
    another operation separates from the launch, or that more than one launch could follow, joins none. The baseline
    is established only when every set is present and attributable, the order of sets and runs is proven, each set
    serves its own observation point alone (none stands for another point, run or pair), all five agree in every
    field of every record, and, with the tracked and untracked paths valued the same way, each run's two sets
    reproduce under the module's manifest rule the `sha256`, `files` and `ignored_inputs` of that run's own start and
    end bindings (the serial trace's, the receipt's) and the fifth the identity its `compare` found current. That
    reproduction proves that the records hold exactly the module's domain (an omitted path offset by an extra one
    keeps both counts but not the digest), never that a chain stayed the same: only agreement between the sets shows
    that. Anything else leaves the baseline not established: a set missing or unattributable, an unknown order, a set
    taken for another point, run or pair, sets that differ from each other or from a run's bindings, or another
    observation known before the qualification decision that differs from them. A change after the second run is
    such a difference, whether it is first seen while the pair waits for its `compare` or its independent
    verification or at the `compare`: a lasting change never qualifies the state it reaches from the one both runs
    tested, and no content classification of a later merge cures a difference within the pair. Every set, a
    differing one included, stays with the pair and is never retaken, amended or completed from a later checkout; a
    later view may confirm an established baseline but never supplies a missing set or field. A set sees the checkout
    only when taken: a change that comes and goes between two sets escapes them, as it escapes the module's own
    bindings, and nothing here watches the checkout in between. A pair produced before this rule's adoption needs the
    same sets retained from its own time, never rebuilt from the current checkout, one run or a later `compare`. A
    pair needs no sets, its baseline then empty, only when its own four bindings (the serial trace's start and end,
    the receipt's before and after) are all present and each shows `ignored_inputs=0`; a missing, unreadable or
    erroring binding is not zero, and such a pair too qualifies only through its own grant and verification. Three
    results stay apart and none stands for another: a baseline not established leaves no `APPLICABLE` qualification,
    so every closeout takes its serial path until a new pair qualifies under its own grant; a changed baseline
    withholds N7 from the decision entry that finds it and by itself ends no qualification; drift after review takes
    the credit from one launch, a failure disposed as above. No later instance turns one into another: a delayed
    qualification decision never establishes a baseline from a later view, and an entry before a launch decides on
    records it takes itself.
  - Grouping: from the qualifying worker traces and the changed test files it predicts whether any qualifying file
    would run after other qualifying files of its worker than in the qualifying run; a predicted change withholds N7.
    A content classification never proves that unchanged files that move stay independent of one another, and only
    the run's own collection confirms the grouping (success below).
  Other new product and test bytes are expected: each closeout proves its own run on its own merged bytes, needs
  neither an unchanged repository nor a serial reference run, and no earlier tree's result validates it.
- Success — a sharded launch is `COMPLETE` only when each holds on its own evidence, cited as
  `VALIDATION_EVIDENCE_INTEGRITY` requires and every exit kept separately: the wrapper's native process exit 0 and
  `WRAPPER_EXIT=0`; `ORCHESTRATOR_EXIT=0`, `VERIFIER_EXIT=0` and `SHARDED_DECISION=PASS`; `COLLECT_PROCESS_EXIT=0` and
  every `SHARD_kk_PROCESS_EXIT=0` and `SHARD_kk_RUNNER_EXIT=0`; the verdict bound to tested inputs whose tree is the
  merged main's tree, still current, with complete exact-once coverage, containment and settlement and no owned
  process left; its full private logs, receipt, traces and verdict retained, attributable to the closeout's launch and
  independently checkable; the receipt and launch record showing the qualified profile; the grouping confirmed: in the
  run's own collection and worker traces every file that the qualifying collection also holds runs after exactly the
  still-collected qualifying files it followed in the qualifying run, in the same order, whatever moved the cuts (a
  new, removed or reweighted file, a changed test count), so none crossed a cut in either direction or changed order,
  and a new or removed file is only a change that continuity classified; and the reviewed inputs bound to the run: the
  line-ending check and the hidden-input records, taken again after the verifier's currentness check with no other
  operation on the checkout in between, equal in every field to those with which continuity was proven before launch,
  the records reproducing the receipt's `sha256`, `files` and `ignored_inputs` as the pair's sets reproduce their
  runs' bindings. The tool's verdict is necessary, never sufficient, and confers no eligibility. No
  `compare` runs against another tree: an inner-file order difference the verifier reports is an observation,
  recorded and never sorted away, and the allowance for a reason naming a run's own basetemp exists only inside a
  qualifying `compare`.
- Failure — a launch without complete proof gives the closeout no success, whatever it shows: its operations are
  settled, all its evidence and every original exit kept, and its cause disposed as above before any further launch.
  Failure evidence, requalification and recovery stay separate records: a sharded result that the serial run does
  not share is a disagreement and, like any failure whose cause lies in the profile, ends the qualification for later
  closeouts, while recovery is only the case the table admits. Nothing succeeds from elapsed time, a waiver or a
  repeated decision on unchanged evidence.

**`APPROVAL_SOURCE_PACKET`.** When a task depends on an external human decision, the controller puts the
complete exact decision text or an authenticated, revision-bound source accessible to the recipient in
`STATE_PIN`. Include revision, scope, source type and provenance, the direct approval statement, attributable
human actor and the exact scope approved, and for a grant the fields `GRANT_APPLICABILITY` (below) reads. Give observation and approval times when known. Mark unavailable
times, signatures and historical digests `UNKNOWN`. An unknown optional historical detail does not invalidate
an otherwise attributable decision unless that detail is required for the gate. In `GITHUB_AUTHORIZATION`
state only the actions actually granted. A methodology approval grants no publication or merge permission.

Keep the human statement distinct from controller interpretation, attributed host observations, fresh runtime
proof, GitHub/CI evidence, accepted repository authority and implementer claims. Three human operational statements
are evidence classes of their own, never governance approvals and never runtime telemetry: a human route-reason
statement (24.3 `SECONDARY_ROUTE_SELECTION`), a human selection attestation (24.12 `HUMAN_SELECTION_ATTESTATION`)
and a human confirmation of the governance decision state (24.7 `SOL_ROUTE_STATE_RESOLUTION`). Each records its actor, scope, applicable host and model (or the
route state it confirms), and stage or session binding, and is never relabelled as execution evidence. Carry the
same source into the existing handoff and the independent audit preflight (24.4). A candidate may cite its
authority but cannot supply that authority by asserting its own adoption. If the original decision or direct
approval is missing, inaccessible, superseded or inconsistent with the requested scope, stop before dependent
mutation or substantive audit. The controller resolves the source and revision before resumption.

`STANDING_OPERATIONAL_AUTHORIZATION` — after this policy's canonical adoption, an attributable standing human grant
may cover the routine engineering lifecycle without per-operation approval. This rule permits such a grant and issues
none: coverage exists only while an actual grant from the human is `APPLICABLE` under `GRANT_APPLICABILITY` below
(its actor, scope, conditions, expiry, revocation and supersession recorded); without one, each operation needs its
own action authority, and the policy text alone authorizes no mutation. The covered operations: read-only inspection, architecture and
dependency analysis, semantic boundary and feasibility decisions, primary routing and task-suited effort selection,
primary implementation and consolidated repair prompts and stages, tests and regressions, offline and wrapper
validation, Ruff and format checks, safe isolated workspace and standard environment preparation (an isolated
gitignored `.venv`, a supported interpreter with explicit provenance, the accepted dependency manifests from
official sources with integrity validation), topic branches, scoped changes and commits, normal topic-branch push,
draft PR creation, CI and CodeQL reads, handoff checks, primary independent audit and whole-contract re-audit
dispatch, read-only evidence and context recovery, fresh-chat bootstrap, Git hygiene, routine controller closeout,
and Dot's authorized advisory, context and routine research work. It never covers: merge; secondary-model routing
(which needs a grant under `SECONDARY_ROUTE_SELECTION`); global system changes, unknown package sources, credential
access, another lifecycle's environment, manifest expansion or weakened TLS or package integrity; exceeding the 24.8
budget or leaving the ordinary repair and re-audit order; a new material security-boundary change; first
qualification or activation authority; any named unit's qualification, activation, revocation, recovery or restoration
and any controller-role transfer (24.7, 24.14); destructive or hard-to-reverse operations; and any readiness, trading,
private-API or capital boundary. An operation outside the grant is never authorized by presenting it as routine.

`GRANT_APPLICABILITY` — the one decision whether a human grant authorizes a stage. A grant records its actor, the
roles, models and hosts it covers, its scope (one stage, a candidate, a task category, a period or until revoked),
its conditions, expiry, revocation and supersession, and its source, kept apart from controller interpretation.
Exactly one result applies: `APPLICABLE` (attributable, in scope, conditions met, current) authorizes the covered
operations across tasks and new chats without repeated approval; `NOT_APPLICABLE` (out of scope or conditions unmet),
`EXPIRED`, `REVOKED`, `SUPERSEDED` and `UNATTRIBUTABLE` authorize nothing. A grant changes permitted operations only:
it never turns missing evidence into verified evidence, an incomplete qualification or audit into a pass, a known
defect into acceptance, or a non-independent review into an independent one, and it never waives a hard invariant.

`BOUNDED_RECOVERY_DECISION` — one attributable human decision may authorize a complete bounded recovery sequence —
adoption, adopted-role continuity, qualification, requalification, activation, external synchronization or
fresh-context verification — when it names: the contract and policy revision; the candidate or qualification identity
and exact head where applicable; the failure or limitation class; the actor and source; the permitted models, roles,
hosts and recovery actions — a named unit's recovery, restoration of a superseded holder or a controller-role
transfer (24.7) included; the effort and runtime policy; the substantive executions allowed; the required
validation and independent adjudication; any conditional activation authority; completion conditions, expiry,
revocation, supersession and prohibited actions. The controller judges technical feasibility and pre-dispatch
independence eligibility before dispatch; each dispatched session proves its own runtime and independence before
substance. No recursive or unbounded recovery, hidden model substitution or automatic safety waiver follows from it.

`OPERATION_DISPOSITION` — the one operation-lifecycle decision, separate from the execution lifecycle above: an
execution that is `ENDED` or `TRANSFERRED` has not thereby settled its operations. A candidate-changing operation is
any launched command or tool action that can still change the candidate's local or remote state or its publication
(an edit, stage, commit, push, PR creation or update, branch change, or a write of an external artifact bound to the
candidate) and any running validation whose result a pending decision consumes. Each has exactly one disposition,
proven from local and live evidence, never from a report or an assumed timeout: `SETTLED` (completed with its effect
recorded, failed, cancelled, or proven unable to alter state), `PENDING` (running or still able to complete) or
`UNKNOWN` (its launch, completion or effect unprovable). `CANDIDATE_OPERATIONS_SETTLED` holds only when every such
operation of every execution of the candidate is `SETTLED` and the candidate state is re-proven after the last
settlement. Its consumers — `EXECUTION_OWNERSHIP_TRANSFER`, `REMAINING_WORK`, `WRITER_ENTRY_DECISION`,
`PUBLICATION_DECISION`, 24.8 `ADMINISTRATIVE_CLOSURE`, the 24.14 adoption closeout and the 24.14
`QUIESCENT_ACTIVATION_BOUNDARY` of every named activation — HOLD while any operation is `PENDING` or `UNKNOWN`: no
transfer, entry, publication, closure, closeout or activation decision proceeds. The controller settles an operation
without terminating unrelated processes and re-proves the state; a retained same execution settles its own operations
in its visible re-proof. The rule binds decisions taken after this amendment's `CORE_POLICY_ADOPTION` (24.14) and
never re-examines or invalidates a completed earlier transfer, closeout or activation.

`REMAINING_WORK` — the one classification of what a candidate stage still needs, derived only after
`CANDIDATE_OPERATIONS_SETTLED` from the re-proven exact state (base, branch, working diff, staged tree, local and remote
heads, PR) and its tree-bound validation evidence, never from a report or plan. The first row that applies decides:

| Class | Proven state |
|---|---|
| `UNCLASSIFIABLE` | Extra or unrelated changes, wrong lineage, a tree or head differing from its recorded evidence, a remote state the record does not explain, or a dispute |
| `CONSTRUCTION` | The stage's semantic boundary or blocker inventory is not proven fully constructed in the working state |
| `VALIDATION` | Construction proven complete; no `VALIDATION_LADDER_DECISION` evidence bound to the exact current tree |
| `COMMIT` | That evidence binds the exact current tree, which is not yet committed |
| `PUSH` | The local head is the validated commit, the tree clean; the remote branch absent or at the commit's parent |
| `DRAFT` | The remote head equals the validated commit; the candidate has no PR |
| `NOTHING` | The remote head equals the validated commit; its one PR exists |

`WRITER_ENTRY_DECISION` — the one entry decision for every writer session, `PRIMARY_WRITER` or `SECONDARY_WRITER`,
keyed by the execution-ownership record (above), `CANDIDATE_OPERATIONS_SETTLED` and `REMAINING_WORK`. The controller
derives the case before the session starts and names it in `TASK_INTENT`; the writer re-proves that case's state from
local and live evidence before any mutation. Exactly one case applies, and none falls through into another:

| Case | Ownership | Operations | Remaining work | Execution and slot (24.8) |
|---|---|---|---|---|
| `FIRST_START` | No substantive execution of this stage yet: any earlier dispatch of it stopped before substantive work (count 0) and is terminal (`TERMINAL_OWNERSHIP`), with no candidate change of its own; a clean isolated checkout at the accepted base, the topic branch absent or created there at that base with no commit of its own, no open PR | None launched, or only a stopped dispatch's, each `SETTLED` with no candidate effect | `CONSTRUCTION` | New execution: 1 |
| `SAME_EXECUTION_RESUMES` | This execution `RESUMABLE`, resuming its own preserved state in its retained context under the same serious prompt and model id (24.8 `OPERATIONAL_INTERRUPTION`); never through a fictitious transfer | Its own, settled in its visible re-proof | Any class but `UNCLASSIFIABLE` | Same execution: no new slot, no transfer |
| `AUTHORIZED_CONTINUATION` | The predecessor `ENDED`, then `TRANSFERRED` to this controller-named execution in a fresh context by a completed `EXECUTION_OWNERSHIP_TRANSFER`; every other earlier execution terminal (`TERMINAL_OWNERSHIP`) | All settled | `CONSTRUCTION`, `VALIDATION` or `COMMIT` | New execution: 1, after `CONTINUATION_BUDGET_CHECK` |
| `ADMINISTRATIVE_PUBLICATION_RECOVERY` | The writer execution `ENDED` with a validated exact commit | All settled | `PUSH`, `DRAFT` or `NOTHING` | No ownership: 0 |
| `REPAIR` | 24.8 `REPAIR_PATH_DECISION` admits the stage; every earlier execution terminal (`TERMINAL_OWNERSHIP`: `ENDED`, or a settled `TRANSFERRED` predecessor; none `ACTIVE` or `RESUMABLE`), an earlier dispatch of this repair that stopped before substance included; the candidate's exact clean audited head with its open draft PR | All settled | `CONSTRUCTION` of the complete blocker inventory | New execution: 1 |
| `HOLD_OR_STOP` | Anything else: another execution `ACTIVE`; a `RESUMABLE` one that is not the resuming execution; ambiguous ownership; missing authority | Any `PENDING` or `UNKNOWN` | `UNCLASSIFIABLE` | HOLD while an operation or ownership is unresolved, otherwise `STOP_WITH_PROOF`; never a fictitious transfer, a duplicate execution or a repeated validated commit |

- Every admitted case performs only the actions its `REMAINING_WORK` class still needs, in this order: construction;
  validation (`VALIDATION_LADDER_DECISION`); scoped stage; commit; normal push; the publication `PUBLICATION_DECISION`
  admits; handoff. A completed action is never repeated, a validated commit never re-created and a published PR never
  duplicated. A retained execution with only publication remaining publishes itself and never ends its ownership to
  enter the administrative branch; an ended execution whose remaining work is construction, validation or commit
  enters a continuation, never the administrative branch.
- A dispatch that stopped before substantive work started nothing: the stage's next dispatch is its first
  substantive launch, enters by the stage's own case (`FIRST_START` or `REPAIR`), never as a continuation, and
  takes the stage's one slot. A `SAME_EXECUTION_RESUMES` or `AUTHORIZED_CONTINUATION` of an admitted repair stage
  continues that one repair (24.8 `ONE_CONSOLIDATED_REPAIR`) from its preserved or transferred state — the exact
  authorized repair diff, its tree-bound validation or its publication — without the clean audited head that the
  initial `REPAIR` entry needs, and is never a further repair; its PR exists, so its publication is a normal push.
- `ADMINISTRATIVE_PUBLICATION_RECOVERY` needs the original stage's publication authority or a named action grant, takes
  no writer mutation ownership and consumes no specialist slot; the session is admitted on the writer row of 24.12
  `RUNTIME_ASSURANCE_TABLE` like every writer session, and that admission confers no ownership. It never constructs,
  edits, stages, commits, amends, rebases or opens a second PR. Exactly one case applies:

| Case | Proven state | Permitted actions, then end |
|---|---|---|
| `P0_COMMITTED_UNPUSHED` | `PUSH` for the handoff's validated commit | Normal push of that commit; then the candidate's one draft PR when it has none (`PUBLICATION_DECISION`); handoff |
| `P1_PUSHED_NO_DRAFT` | `DRAFT` for that commit | The one draft PR; handoff |
| `P2_ALREADY_PUBLISHED` | `NOTHING` for that commit | None; handoff restating the exact head and PR |
| `PX_MISMATCH_OR_DISPUTE` | Any other commit, tree, extra change or remote state; ownership not `ENDED`; an operation not `SETTLED`; missing authority | `STOP_WITH_PROOF` to the controller |

- The handoff states the case, the `REMAINING_WORK` class at entry and at handoff, each operation's disposition, the
  ladder applied and the controller-pinned actual cumulative execution count (24.8).

`MUTATION_PERMISSION` — the one decision that lets an admitted writer session mutate the candidate, taken in the
executing session after dispatch. It consumes, in order: the dispatch record of the resolved `ACTIVE_CONTROLLER`
(24.7 `CONTROLLER_ROLE_RESOLUTION`) (the stage's
`COMMON_AUDITOR_ROUTE_ADMISSION` result, its `WRITER_ENTRY_DECISION` case and, for a secondary stage, the
`SECONDARY_ROUTE_SELECTION` case with the A–G record); the session's own runtime admission on its 24.12 row (for a
`SECONDARY_WRITER` its D and E confirmation); the re-proven entry state with `CANDIDATE_OPERATIONS_SETTLED`; this
execution as the sole `ACTIVE` owner, or no ownership for the administrative branch; and the action authority for each
mutating action class (grants above, the stage's `GITHUB_AUTHORIZATION`). It permits only the actions the
`REMAINING_WORK` class needs and ends at the publication handoff (`HANDOFF_OWNERSHIP`). A missing input means no
mutation: before substantive work the session stops with no slot consumed and returns to the controller, and no earlier
decision is taken from this result. For a secondary stage a known contradiction of its A–G record is a missing input:
an executing id other than the nominated one, a material author outside gate G's projection, a lapsed authority, or
evidence that gate G's witness is no longer both `ELIGIBLE` and `CAPABLE`. For every stage a dispatch record from any
other issuer, or for a primary stage a `MODEL_ID_REQUIRED` other than the `ACTIVE_PRIMARY_WRITER` that 24.7
`ROLE_SUCCESSION_RESOLUTION` resolves for it (an alias or family name never matches), is a missing input.

`PUBLICATION_DECISION` — a candidate has exactly one draft PR, decided by the proven publication state under
`CANDIDATE_OPERATIONS_SETTLED`: an operation that may still push or create a PR holds every publication. A substantive
writer case whose remaining work includes `PUSH` or `DRAFT` while the candidate has no PR — `FIRST_START`, or a
`SAME_EXECUTION_RESUMES` or `AUTHORIZED_CONTINUATION` of a stage that ended before its PR existed — pushes normally
when the push remains and creates the PR with `gh pr create --draft`; once it exists, every later stage updates it by
a normal push and never opens another. An ended writer's validated commit is published only by
`ADMINISTRATIVE_PUBLICATION_RECOVERY`, whose proven case fixes the actions: `P0_COMMITTED_UNPUSHED` — the normal push,
then the draft PR only when none exists; `P1_PUSHED_NO_DRAFT` — the draft PR only; `P2_ALREADY_PUBLISHED` — no
mutation, a factual handoff; `PX_MISMATCH_OR_DISPUTE` — `STOP_WITH_PROOF`. Ready-for-review, merge and closure each
need their own action authority. Writer mutation ends at the publication handoff (`HANDOFF_OWNERSHIP`).

### 24.6 SERIOUS_PROMPT_COMPILER and AGENT_OS_HANDOFF_V1

`SERIOUS_PROMPT_COMPILER` — the controller compiles every serious prompt in this shape and order:

```text
TASK_INTENT / SEMANTIC_BOUNDARY / STATE_PIN / MODEL_RUNTIME_PROOF / ALLOWED_FILES / INVARIANTS /
BLOCKER_INVENTORY / VALIDATION_MATRIX / GITHUB_AUTHORIZATION / FORBIDDEN / STOP_CONDITIONS / HANDOFF
```

`TASK_INTENT` is one explicit intent (for example `IMPLEMENTATION`, `REPAIR`, `AUDIT`, `REAUDIT`,
`ARCHITECTURE`, `CLOSEOUT`) fixed before anything else, and for a writer stage its 24.5 `WRITER_ENTRY_DECISION` case
with the `REMAINING_WORK` class and the `CANDIDATE_OPERATIONS_SETTLED` proof it rests on; `VALIDATION_MATRIX` carries
the 24.5 `VALIDATION_LADDER_DECISION` case of the expected changed scope; `SEMANTIC_BOUNDARY` names the one
contract the PR closes (24.8); `BLOCKER_INVENTORY` carries the inherited blocker identities (24.8). Shortening
a prompt never drops a stop condition, invariant, permission boundary or validation gate. Status reads and
polling need no serious prompt. After canonical adoption, the `MODEL_RUNTIME_PROOF` of every candidate specialist
stage prompt carries that stage's `COMMON_AUDITOR_ROUTE_ADMISSION` result (24.7), compiled at dispatch, and for an
audit or re-audit the 24.3 `PROTECTED_AUDIT_ROUTES` case with its typed A–D basis; the executing
session's `AUDIT_SESSION_ADMISSION` is never a compile input. After the adoption of
`CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1` (24.14) it also carries the 24.7 `CONTROLLER_ROLE_RESOLUTION` case
with the issuing `ACTIVE_CONTROLLER`, and the `ROLE_SUCCESSION_RESOLUTION` case and record origin of the unit whose
holder the stage names.

`PROMPT_COMPACTION_V1` — compaction optimizes within `SERIOUS_PROMPT_COMPILER`, never against it. Stable policy
lives in this repository, and a serious prompt references it instead of reproducing it. The twelve top-level
fields keep their canonical order exactly — `STATE_PIN` third, `BLOCKER_INVENTORY` seventh — and every required
dynamic value stays inside its own field: PR, SHAs, tree, changed files and check and thread snapshots in
`STATE_PIN`, runtime requests in `MODEL_RUNTIME_PROOF`, blocker identities in `BLOCKER_INVENTORY`. Each field
carries only the task-specific material it needs: large volatile logs (failure tails only), repeated history,
redundant prose and non-schema material are omitted or summarized, and genuinely needed supplemental volatile
material sits compactly inside the appropriate field or as explicitly subordinate material, never reordering the
top-level fields. Cache friendliness comes from stable doctrine and template references and minimal repeated
prose, never from relocating a required field. No prompt or report claims a cache hit or a measured saving;
compaction never drops a stop condition, invariant, permission boundary or validation gate, and compact
presentation never permits omission of mandatory `AGENT_OS_HANDOFF_V1` fields.

`CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1` — the controller compiles clear, legitimate engineering tasks with explicit
scope, authority, expected result, relevant evidence and supported operations, using stable authority references
plus the task-specific scope, state, blockers, permissions, acceptance criteria and validation; it does not preload
irrelevant history or demand broad repeated source scans. Prompts respect every platform and system safeguard and
tool restriction; they never request hidden reasoning content, credentials, unrelated session data or unnecessary
sensitive records, and they ask only for minimal supported diagnostic metadata. When a platform restriction
withholds a response or interrupts work, the affected operation stops; only safely reportable status, repository
mutation state, completed validation and available handoff evidence are collected; the execution history and
consumed budget are preserved (24.8 `OPERATIONAL_INTERRUPTION`); incomplete work is marked `INCOMPLETE`; withheld
content is never reconstructed; the restriction is never circumvented through obfuscation, repeated rephrasing or
alternate models; and work resumes only through a supported authorized path consistent with the restriction.
Platform restriction, quota exhaustion, repository governance failure and an actual engineering defect are
recorded as distinct causes. No prompt is claimed to guarantee the absence of platform intervention.

`AGENT_OS_HANDOFF_V1` — every serious task ends with one handoff: result; the runtime-proof block (24.12);
setup fields (24.7); state proof (base, branch, head, PR, open PRs); files changed; validation and CI with exact
results; review threads; P1/P2/P3 findings or the self-audit label; for an audit, the auditing role (the
`PRIMARY_AUDITOR`, a `SECONDARY_AUDITOR` with its effective scope, or the recorded `NON_PROTECTED_AUDIT_FALLBACK`
with its reason), the protected-trigger classification, the route's `PROTECTED_AUDIT_ROUTES` case with its typed
basis, its `AUDIT_SESSION_ADMISSION` result and the 24.4 independence row; for a writer stage, its 24.5
entry case, `REMAINING_WORK` at entry and at handoff, operation dispositions and the validation ladder case applied;
for a stage routed under 24.3 `SECONDARY_ROUTE_SELECTION`, its case, the route reason with its
evidence, the grant, for a writer the attributable A–G controller record, and every executing model id of the
candidate; the controller-pinned actual cumulative specialist execution count of the PR lifecycle (24.8), with any
invalid or interrupted execution and the remaining legal stages; any
`EFFORT_MISMATCH_WAIVER` (24.12) with its binding, the controller's sufficiency judgement and the true actual; for a
`PATH_B` admission or a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`, the residual assurance limitation (24.4) and, for the
latter, its decision and named `UNKNOWN` fields; after adoption, in every controller-accepted handoff,
the `SOL_ROUTE_STATE` record and the other role assignment states (24.7), with the four `NAMED_SUCCESSION_RECORD`
unit entries once they exist; and exactly one next safe action. Missing facts are `UNKNOWN`, never
invented; failure tails only; a handoff never authorizes mutation. Runtime fields that do not apply to the stage
are `N/A`; optional unavailable telemetry is `UNKNOWN`.

`COMPACT_AUDIT_HANDOFF` — an audit's handoff is compact by default: `VERDICT`, `AUDIT_MODE` (`ORDINARY`, or
`REPAIR_ONLY` with the auditor's own eligibility finding, 24.4), `RUNTIME_PROOF` (including `RUNTIME_ELIGIBILITY`
and, for `PATH_B` or a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`, the residual assurance limitation), `HEAD_SHA`, `HEAD_TREE`, `CI`, `P1_BLOCKERS`, `P2_BLOCKERS`,
`CI_GATE_BLOCKERS` (`REPAIR_ONLY` only; otherwise `N/A`), `P3_NOTES`, `COMPLETE_BLOCKER_COLLECTION_STATUS`,
`MERGE_READINESS` and `NEXT_SAFE_ACTION`, together with the auditing role, its 24.4 `AUDIT_SESSION_ADMISSION` result
and independence row, the
protected-trigger classification,
the specialist prompt count and, for a Sol audit, the speed and usage telemetry of 24.12. Detailed narrative is
added only for a material P1/P2, an authority conflict, a runtime or procedural stop, or a novel trust-boundary
adjudication; successful-test narratives are omitted.

### 24.7 SETUP_LOAD_CONTRACT_V1, FRESH_CHAT_BOOTSTRAP and LIVE_STATE_PRECEDENCE

`FRESH_CHAT_BOOTSTRAP` — a new chat or session without an accepted packet reads, in order:

1. `AGENTS.md`;
2. this section (`docs/crypto_core/agent_workflow.md` section 24) up to its `ACTIVE_POLICY_LOAD_BOUNDARY` (24.14);
3. the role's host adapter — the `PRIMARY_WRITER`: the writer profile of `CLAUDE.md` and
   `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`; a `SECONDARY_WRITER` stage:
   `.codex/skills/crypto-core-executor-fallback/SKILL.md`; a Sol audit: `.codex/skills/crypto-core-max-safe/SKILL.md`;
   a `SECONDARY_AUDITOR` in an effective scope: the audit-only profile of `CLAUDE.md` with the controller's audit
   preflight packet (24.4), never the writer skill; the `ACTIVE_CONTROLLER`: its external instructions (the ChatGPT
   Project Instructions, or the Dot instructions while Dot holds or is receiving the role), which apply this section and
   grant no authority;
4. `docs/crypto_core/continuity/CONTINUITY_INDEX.md`;
5. the latest accepted bounded handoff or continuity pointer, if one exists;
6. fresh local repository proof and live GitHub proof.

`ACTIVE_POLICY_LOAD_BOUNDARY` — routine loading stops at the 24.14 marker of that name. Sections 20–23, the transition
records after the marker and the dated changelog are read only when the task materially needs them: authority,
provenance, disputed continuity, supersession or a contradiction. A historical record routes nothing; an active rule
that cites one of its steps or decisions consumes only that element.

`SETUP_LOAD_CONTRACT_V1` — every serious report states `SETUP_REQUESTED`, `SETUP_ACTUAL`, `SETUP_FILES_READ`
and `SETUP_GAPS`; setup loading is never claimed without proof. A controller-supplied prompt replaces broad
rediscovery, never the executor's own local proof. No transcript replay unless the repository plus continuity
genuinely cannot reconstruct material operational state.

`LIVE_STATE_PRECEDENCE` — for facts about current operational state, highest first: fresh local/terminal
evidence → live GitHub/CI → the accepted bounded state/handoff → exact repository source → canonical doctrine →
continuity → archives → memory. Fresh evidence overrides a stale handoff. This order ranks evidence about state
only: no handoff, state record, archive or memory ever relaxes a rule of this doctrine.

`EFFECTIVE_ROUTE_RECOVERY` — the governing authority is this section as accepted on main; the external ChatGPT
Project Instructions, the Dot instructions and the adapters apply it and never redefine it. A fresh context
reconstructs the effective model routes from that authority plus attributable accepted evidence; the
`ACTIVE_SOL_AUDITOR` (24.3) is resolved only by `SOL_ROUTE_STATE_RESOLUTION` below, the holder of each named unit only
by `ROLE_SUCCESSION_RESOLUTION` and `CONTROLLER_ROLE_RESOLUTION` below, and every other role only by
`ROLE_ASSIGNMENT_STATE` below. No local flag, memory note — Dot's persistent memory included — or new registry records
a route. A conflict
between the external instructions, an adapter and this section is resolved in favour of this section and reported as
drift. Context compaction or loss is recovered the same way and never resets a lifecycle count or authority.

`ROLE_ASSIGNMENT_STATE` — the one decision that makes a 24.3 role routable. The controller resolves each role
separately from the accepted handoff chain, the Project Instructions and canonical policy — never from the absence of
a record, memory, preference or availability — and adapters and prompts carry the result:

| Role | Resolved by | While unresolved |
|---|---|---|
| `CONTROLLER` | `CONTROLLER_ROLE_RESOLUTION` below (unit U4) | Core: every controller act holds except those that decision admits for U4's own pending decision and recovery; no stage is dispatched or accepted, and no other unit, route or scope state changes |
| `PRIMARY_WRITER` | Canonical policy (24.3), its holder by `ROLE_SUCCESSION_RESOLUTION` below (unit U1) | Core: candidate writer stages hold while canonical policy is unresolved; while only U1 has no holder, primary writer stages hold and a `SECONDARY_WRITER` stage stays decided by 24.3 `SECONDARY_ROUTE_SELECTION` |
| `PRIMARY_AUDITOR` | `SOL_ROUTE_STATE_RESOLUTION` below | Core: `COMMON_AUDITOR_ROUTE_ADMISSION` holds every candidate stage |
| `SECONDARY_WRITER` | Adopted-role continuity (24.3 `SECONDARY_WRITER_ADOPTED_IDS`) → `VERIFIED` | Optional: that role alone is unroutable |
| `SECONDARY_AUDITOR`, `ORDINARY` and `PROTECTED` each separately | 24.14 `SECONDARY_AUDITOR_SCOPE_ACTIVATION` → `EFFECTIVE` per scope, its holder by `ROLE_SUCCESSION_RESOLUTION` below (units U2, U3) | Optional: that scope alone is unroutable |
| `PERSISTENT_INTELLIGENCE` (Dot) | The 24.9 profile and 24.14 `OPTIONAL_DOT_ALIGNMENT` | Optional: Dot work is unrouted |

A failed, stopped, deferred or contradicted optional role never holds, reverts or dequalifies a verified incumbent,
the other scope or another named unit. From the merge of the change that introduces this policy until its
`CORE_POLICY_ADOPTION` (24.14)
completes, no new candidate stage starts; governance, the adoption steps and authorized administrative operations
proceed.

`SOL_ROUTE_STATE_RESOLUTION` — the one procedure that resolves the `ACTIVE_SOL_AUDITOR` after canonical adoption. The
controller applies it; adapters, guides, prompts and the Project Instructions carry its result and never resolve the
route themselves. Git and GitHub prove repository state only (the accepted policy revision, branches, PRs, checks).
An activation decision is external to them, so the same repository state follows both a successor that was never
activated and an activation whose evidence was lost; repository evidence, `LIVE_STATE_PRECEDENCE` included, never
stands in for a route-state record.
- Record. Every controller-accepted handoff after adoption carries `SOL_ROUTE_STATE`: the state, its origin and the
  accepted policy revision (an unresolved state is carried as `ACTIVATION_STATE_UNKNOWN` with its reason). The
  `PRE_ACTIVATION` origin is the fresh-context verification of the adopted policy (24.14
  `GPT62_SOL_SUCCESSOR_ACTIVATION` step 4), when no activation can exist yet because qualification follows it, or a
  human confirmation under Recovery below. The `POST_ACTIVATION` origin is the complete activation record (24.14),
  which names the pre-activation record it supersedes. Each later accepted handoff carries the entry forward with
  its origin until an activation record supersedes it. The Project Instructions name the same effective state and
  identify its record (24.14) without granting any authority.
- Currentness. A record is current only when the controller establishes all of: (1) it comes from the designated
  current accepted state — the controller's own retained accepted state, the handoff that the human or the previous
  controller supplies with the task or new chat as current, or the record that handoff or the Project Instructions
  identify — not merely from an accessible older record; (2) its origin is present and every later accepted handoff
  in hand carries the same state; (3) the canonical policy on main still defines this successor route (unrelated
  later commits leave it applicable; a later adopted role change governs under its own authority); (4) the Project
  Instructions name the same effective state; and (5) no conflicting record is known, and no activation decision
  whose 24.14 publication (step 8) is unfinished. A timestamp, a recent conversation, a matching Git SHA or the
  absence of a newer record never establishes currentness alone. Trust limitation: these continuity mechanisms
  cannot always detect mechanically a stale external decision record that is falsely designated as current; this
  procedure claims no universal distributed-state consistency, and a later contradiction is handled as
  `CONTRADICTORY`.
- States. `PRE_ACTIVATION_VERIFIED`: a current `PRE_ACTIVATION` record. `POST_ACTIVATION_VERIFIED`: a current
  `POST_ACTIVATION` record whose complete activation record is accessible, whose 24.14 publication (step 8) is
  complete and whose effectiveness is verified from a fresh controller context (24.14 step 9; the first fresh context
  to resolve it performs and records that verification). Anything else is `ACTIVATION_STATE_UNKNOWN`, recorded with
  its reason: `MISSING` (no record), `STALE` (currentness not established, or superseded), `INACCESSIBLE` (a
  referenced record cannot be retrieved), `CONTRADICTORY` (conflicting records, or Project Instructions or an adapter
  inconsistent with the accepted record) or `PUBLICATION_INCOMPLETE` (an activation decision whose 24.14 publication
  or fresh-context verification is unfinished). A missing activation record is never evidence of `PRE_ACTIVATION`,
  and a missing pre-activation record is never evidence of activation.
- Reuse. A current record is reused across stages, hosts, quota resets and context compaction without new human
  confirmation while it stays uncontradicted; it is re-established only after a fresh or lost controller context, a
  change of 24.3 or 24.14 on main, a known activation decision or a conflict.
- Recovery. For `ACTIVATION_STATE_UNKNOWN` the controller makes one bounded recovery attempt: it retrieves the
  designated record through the accepted handoff chain or the continuity pointer that the latest handoff or the
  Project Instructions identify and, only where that cannot establish currentness or a positive pre-activation
  state, obtains one focused current human confirmation of the governance decision state (24.5). That confirmation
  can establish which record is current and, consistent with the Project Instructions and canonical policy, that no
  activation decision was made — it is then the origin of `PRE_ACTIVATION_VERIFIED`. It never supplies qualification
  evidence, an activation record, execution identity or backend independence, so it never establishes
  `POST_ACTIVATION_VERIFIED` and never overrides a complete accepted activation record. For `PUBLICATION_INCOMPLETE`
  the recovery is completing 24.14 steps 8 and 9 of the recorded decision. While the state stays unresolved,
  `COMMON_AUDITOR_ROUTE_ADMISSION` below holds every new candidate specialist stage, writer stages included, and
  24.14 steps 5–7 hold; it is never a `NON_PROTECTED_AUDIT_FALLBACK` reason (24.4). When the one bounded attempt
  leaves the state unresolved, the hold continues on the recorded reason without a repeated recovery loop until new
  attributable evidence arrives, and nothing is silently substituted.
- Supersession. A pre-activation statement that an activation record supersedes is stale and never authorizes
  incumbent dispatch. A verified post-activation state is never reverted by a stale or inconsistent pre-activation
  statement: the conflict is resolved on evidence or the dependent stage holds. Nothing here creates a deactivation
  or reverse transition; an unrelated retirement or role change follows its own canonical authority (24.3, 24.13).
- Dispatch. Every candidate specialist stage prompt — writer, audit or re-audit — carries the resolved state, its
  record origin and the resolved auditor id in `MODEL_RUNTIME_PROOF` (24.4, 24.6), compiled at dispatch; a prompt
  compiled before an activation took effect is never dispatched after it. An agent never resolves the route itself:
  a prompt without that basis, or one whose basis the agent can see is superseded or contradicted, returns to the
  controller before mutation or substantive work. No resolution changes the model of a stage already started.

`COMMON_AUDITOR_ROUTE_ADMISSION` — the one stage-admission precondition that consumes the
`SOL_ROUTE_STATE_RESOLUTION` result. It applies after canonical adoption to every new candidate specialist stage of a
serious PR candidate — implementation (including `ROOT_CAUSE_ESCAPE`), every repair stage, audit and re-audit, on
any lane — because the acceptance of every such candidate depends on an independent audit whose primary
route is the `ACTIVE_SOL_AUDITOR` (24.3, 24.4). The controller applies it at the stage boundary, before role-specific stage
authorization and before any mutation or substantive work, and records its result in the stage's
`MODEL_RUNTIME_PROOF` (24.6); every consumer references this table and keeps no copy of it.

| Route state (`SOL_ROUTE_STATE_RESOLUTION`) | `ACTIVE_SOL_AUDITOR` | New candidate specialist stage | Not held by this rule |
|---|---|---|---|
| `PRE_ACTIVATION_VERIFIED` | `gpt-6.1-sol` | Proceeds to role-specific admission: the `PRIMARY_WRITER` under 24.3, 24.5 and 24.12; a `SECONDARY_WRITER` under `SECONDARY_ROUTE_SELECTION` and A–G; an audit or re-audit by `gpt-6.1-sol` (protected: literal `Ultra`) or by a routed `SECONDARY_AUDITOR` within its effective scope | Everything |
| `POST_ACTIVATION_VERIFIED` | `gpt-6.2-sol` | Proceeds to role-specific admission as above, with `gpt-6.2-sol` as the auditor (protected: literal `Ultra`) | Everything |
| `ACTIVATION_STATE_UNKNOWN` (`MISSING`, `STALE`, `INACCESSIBLE`) | `UNRESOLVED` | HOLD: every writer stage, primary or secondary, and every audit and re-audit | Controller governance operations (24.8), the bounded Recovery above, authorized administrative operations |
| `ACTIVATION_STATE_UNKNOWN` (`CONTRADICTORY`) | `UNRESOLVED` | HOLD: every new dependent candidate stage; a running one follows the in-stage rule below | As above; the contradiction is resolved on evidence under Recovery and Supersession above |
| `ACTIVATION_STATE_UNKNOWN` (`PUBLICATION_INCOMPLETE`) | `UNRESOLVED` | HOLD: every new dependent candidate stage | As above, plus the authorized 24.14 publication, synchronization and fresh-context verification (steps 8–9) |

- An admissible route state authorizes no writer and no auditor. Every role-specific gate stays mandatory: the
  `PRIMARY_WRITER`'s 24.3 feasibility, 24.12 `PATH_A`, 24.5 `WRITER_ENTRY_DECISION`, `MUTATION_PERMISSION` and local
  preconditions (it never inherits the secondary A–G gates); a `SECONDARY_WRITER`'s A–G, whose gate G records this
  result; an auditor's 24.3 `PROTECTED_AUDIT_ROUTES` case (on its typed 24.4 route results) and CI admission before
  dispatch and its
  `AUDIT_SESSION_ADMISSION` (24.12 runtime and its path's independence row) in session.
- A held stage gets no guessed auditor and no fallback. Independence of the writers from every possible Sol id never
  substitutes for a resolved `ACTIVE_SOL_AUDITOR`; model availability, an `EFFORT_MISMATCH_WAIVER` or role-specific
  evidence never compensates; an unresolved route is never a `NON_PROTECTED_AUDIT_FALLBACK` reason (24.4).
- The operations that resolve or administer a held state are not held: state proof, CI and status reads, evidence
  adjudication, the Recovery above, administrative operations under their own authority (24.8
  `ADMINISTRATIVE_CLOSURE`) and the 24.14 publication, synchronization and fresh-context verification steps.
- Scope and introduction: the rule binds only stages that start after canonical adoption. The introducing lifecycle of
  `CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1`, including its bounded terminal recovery and the recovery-head
  acceptance audit (24.14), names the literal incumbent `gpt-6.1-sol` under its accepted base and the external human
  decisions, needs no `SOL_ROUTE_STATE` record and is not governed by this rule.
- During a stage: an admitted stage keeps its admission while its state stays current and uncontradicted, without
  re-resolution before each ordinary operation, and no routine activation occurs while a candidate stage is active
  (24.14 `QUIESCENT_ACTIVATION_BOUNDARY`). When a material route-state contradiction or the loss of a required
  authority becomes known during a stage, its actual model, ownership and consumed execution are preserved; dependent
  mutation and acceptance actions stop while it is unresolved (an audit delivers no acceptance verdict); 24.8
  `OPERATIONAL_INTERRUPTION` applies; nothing switches model or provider automatically and nothing is authorized
  retroactively. After resolution the same execution resumes only when the resolved state still admits it under its
  role-specific gates; an audit whose admitted route proves wrong did substantive work without governing authority
  (24.4 `RUNTIME_PROOF_BEFORE_AUDIT`).

`NAMED_SUCCESSION_UNITS` — four independent units, each with one incumbent and one named prospective successor (24.14
`NAMED_SUCCESSOR_ACTIVATION`). No unit's state, decision, failure, deferral, revocation or recovery changes another
unit, the `ACTIVE_SOL_AUDITOR`, the `SECONDARY_WRITER`, an incumbent's existing scope state or `PRODUCT_DEFAULT`:

| Unit | Role | Incumbent | Successor |
|---|---|---|---|
| U1 | `PRIMARY_WRITER` | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Opus 5.6 (`claude-opus-5-6`) |
| U2 | `SECONDARY_AUDITOR`, `ORDINARY` scope | Claude Sonnet 5.5 (`claude-sonnet-5-5`), its `ORDINARY` scope | Claude Sonnet 5.6 (`claude-sonnet-5-6`), `ORDINARY` |
| U3 | `SECONDARY_AUDITOR`, `PROTECTED` scope | Claude Sonnet 5.5, its `PROTECTED` scope | Claude Sonnet 5.6, `PROTECTED` |
| U4 | `CONTROLLER` | The ChatGPT controller | Dot |

`NAMED_SUCCESSION_RECORD` — each unit's state is held separately, with the discipline of `SOL_ROUTE_STATE_RESOLUTION`
above. Git and GitHub prove repository state only; no repository state, host listing, model availability, product
description or memory stands in for a unit entry.

- Record. Every controller-accepted handoff after this amendment's adoption carries one entry per unit: the
  successor's state (24.14 `NAMED_SUCCESSOR_ACTIVATION`); whether that successor was ever `EFFECTIVE`; the unit's last
  verified case (`S2`, `S3` or `S4` below, as the adoption or the latest completed holder decision fixed it); the
  latest holder decision with its origin, its publication in each mandatory publication source (24.14
  `PROJECT_INSTRUCTIONS_PUBLICATION`) and its fresh verification; and the accepted policy revision. A holder decision
  is an activation (24.14 step 6), the revocation of an `EFFECTIVE` successor, a recovery decision that restores the
  incumbent or re-activates the successor, or the recorded lapse of a pending activation's or recovery's authority
  (24.14; for U4 `CONTROLLER_ROLE_TRANSFER` below). It is pending from its record until it is published in every
  mandatory source and a fresh context has verified it from the published sources alone and recorded that verification
  — for U1–U3 a context of the `ACTIVE_CONTROLLER`; for U4 one of the holder its decided state names or, when that state
  names none, the read-only vacancy verification of `CONTROLLER_ROLE_TRANSFER` below, which names no holder. At most
  one holder decision per unit is pending: a revocation or lapse that supersedes a pending decision becomes the pending
  one, and a U4 custody recovery carries the pending decision that left U4 without a holder — its holder's revocation or
  an earlier custody recovery's lapse — into its own publication (`CONTROLLER_ROLE_TRANSFER` below). Qualification
  progress, a deferral and the revocation of a successor that is neither `EFFECTIVE` nor the subject of a pending
  holder decision change no holder, publish no line and are recorded in the entry alone. The adoption's fresh
  controller verification (24.14 `CLAUDE56_DOT_CONTROLLER_TRANSITION`) is the origin of each initial entry —
  `DORMANT`, never `EFFECTIVE`, last verified case `S4`, no decision; every later entry names the decision record it
  follows and the entry it supersedes. The external instructions name each unit's decided holder state on its own
  line (24.14 `PROJECT_INSTRUCTIONS_PUBLICATION`) and grant no authority.
- Currentness. An entry is current only when the resolving controller establishes all of: (1) it comes from the
  designated current accepted state, as in `SOL_ROUTE_STATE_RESOLUTION` Currentness above; (2) its origin is present
  and every later accepted handoff in hand carries the same entry; (3) the canonical policy on main still defines the
  unit; (4) that controller's own external instructions — the Project Instructions for the ChatGPT controller, the Dot
  instructions for Dot — name for that unit the state that the entry records as published there (the latest
  decision's decided state once its line is republished there, otherwise the state published before it), and no other
  accessible mandatory publication source names a state the entry does not record for it; and (5) no conflicting
  record is known. Publication progress is no currentness condition: a recorded decision whose publication or fresh
  verification is unfinished leaves a matching entry current, in `S1_PUBLICATION_PENDING` below. A timestamp, a recent
  conversation, a matching SHA or the absence of a newer record never establishes currentness alone.
- Reuse. A current entry is reused across stages, hosts, quota resets and context compaction without new human
  confirmation while it stays uncontradicted; it is re-established only after a fresh or lost controller context, a
  change of 24.3, 24.7 or 24.14 on main, a known decision for that unit, a controller transfer or a conflict.
- Recovery. For an entry that is missing, stale, inaccessible or contradictory, the resolving controller makes one
  bounded attempt: it retrieves the designated record through the accepted handoff chain or the continuity pointer
  that the latest handoff or the external instructions identify and, only where that cannot establish currentness,
  obtains one focused current human confirmation of that unit's decision state (24.5). That confirmation can establish
  which record is current and that no activation decision was made for the unit; it never supplies qualification
  evidence, an activation record, execution identity or capability evidence, so it never establishes
  `S2_SUCCESSOR_EFFECTIVE`. When the one attempt leaves the entry unresolved, its hold continues on the recorded reason,
  without a repeated recovery loop, until new attributable evidence arrives. For U4 the attempt is read-only and the
  resolution is the human's (`CONTROLLER_ROLE_TRANSFER` below).
- Supersession. A statement that a later recorded decision supersedes is stale and authorizes nothing; in an external
  source that is no longer a mandatory publication source — the Dot instructions after an aborted U4 activation, the
  revocation of an effective Dot or a restoration of the ChatGPT controller — it is drift to correct, never
  `CONTRADICTORY`. A verified
  `S2_SUCCESSOR_EFFECTIVE` is never reverted by a stale or inconsistent incumbent statement. Nothing restores a
  superseded holder automatically: a successor that stops being `EFFECTIVE` leaves its unit without a holder until a
  recovery decision completes.

`ROLE_SUCCESSION_RESOLUTION` (units U1–U3) and `CONTROLLER_ROLE_RESOLUTION` (unit U4) — the one holder decision per
unit, applied to each unit separately: by the `ACTIVE_CONTROLLER` at every stage boundary for U1–U3, and by each
would-be controller before any controller act for U4. Adapters, prompts and the external instructions carry the result
and never resolve it. The rows are tested in order and the first that applies decides:

| Case | The unit's entry (`NAMED_SUCCESSION_RECORD`) | Holder | New stages and acts of the unit's role |
|---|---|---|---|
| `S0_UNRESOLVED` | Not current: missing, stale, inaccessible or contradictory | None | HOLD; only the Recovery above proceeds |
| `S1_PUBLICATION_PENDING` | Current, with its latest holder decision pending | U1–U3: the incumbent while the last verified case is `S4` (for U2 and U3 only while its own scope is `EFFECTIVE`), otherwise none — a pending decision never moves the role to its decided holder, and a pending revocation removes an `EFFECTIVE` successor at once; U4: none (the freeze of `CONTROLLER_ROLE_TRANSFER` below) | That decision's publication and fresh verification proceed, each on its current authority (24.14); the holder named proceeds under its existing gates; no stage routes to the decided holder before that verification |
| `S2_SUCCESSOR_EFFECTIVE` | Current, no decision pending; the successor `EFFECTIVE` on its published, freshly verified record | The successor | Proceed to role-specific admission with the successor id |
| `S3_VACANT` | Current, no decision pending; the successor no longer `EFFECTIVE` after it was, with no completed restoration of the incumbent since | None | HOLD until a recovery decision (24.5 `BOUNDED_RECOVERY_DECISION`) completes |
| `S4_INCUMBENT_CONTINUITY` | Current, no decision pending; the successor never `EFFECTIVE` — `DORMANT`, `QUALIFYING`, `QUALIFIED`, `FAILED`, `DEFERRED` or `REVOKED` — or, after it was, a completed restoration of the incumbent since | The incumbent — for U2 and U3 only while its own scope is `EFFECTIVE` (24.14 `SECONDARY_AUDITOR_SCOPE_ACTIVATION`) | Proceed under the incumbent's existing gates |

- Totality and disjointness: `S0` takes every entry that is not current and `S1` every current entry whose latest
  holder decision is pending; the rest split on the successor's state and history alone — `EFFECTIVE` (`S2`), no
  longer `EFFECTIVE` after having been, without a restoration since (`S3`), otherwise (`S4`). A pending qualification
  (`QUALIFYING`, `QUALIFIED`), a failure, a deferral and a revocation before effectiveness are `S4`. Because
  currentness never reads publication progress, a decision is `S0` at every point while its record or a mandatory
  source is missing or contradictory, and otherwise `S1` from its record through its publication and `S2`, `S3` or `S4`
  from its fresh verification; so every unit state maps to exactly one case, and each case to one holder or none.
- Independence: a unit's case changes no other unit. A unit without a holder (`S0`, `S3`, or `S1` without one) holds
  only that unit's role — for U1 the primary writer stages, never a `SECONDARY_WRITER` stage, which 24.3
  `SECONDARY_ROUTE_SELECTION` decides on its own route reason and gates (`ROLE_ASSIGNMENT_STATE` above); for U2 or U3
  that scope; for U4 the controller acts below — and a successor that is dormant, qualifying, failed, deferred, revoked
  or pending before effectiveness leaves its incumbent in place. A failed, unavailable, dormant or deferred Dot leaves
  U4 in `S4` and never delays a Claude unit or `PRODUCT_DEFAULT`; a pending U4 activation freezes controller acts only
  within the window its own activation authority bounds (`CONTROLLER_ROLE_TRANSFER` below); a Claude unit's failure
  never delays U4 or another unit.
- Stages already started: no resolution changes the model of a stage already started; a stage dispatched to the
  incumbent during `S1` keeps that holder and its admission through its own handoff when the decision then completes,
  and a prompt compiled before a fresh verification is never dispatched after it. A revocation, contradiction or lost
  authority that becomes known during a stage follows the in-stage rule of `COMMON_AUDITOR_ROUTE_ADMISSION` above:
  its model, ownership and consumed execution are preserved, dependent mutation and acceptance stop while it is
  unresolved, and nothing switches automatically.
- Controller resolution (U4): every would-be controller resolves U4 from the same designated accepted state before each
  controller act — a dispatch, an acceptance, a route, lifecycle or unit decision, a compiled prompt or an authorized
  operation — and records the case with the act. Only the holder that `S2` or `S4` names acts; in `S0`, `S1` and `S3`
  no controller acts except read-only state proof, the Recovery above and the steps of a `CONTROLLER_ROLE_TRANSFER`
  below — its publication, fresh verification, abort, custody recovery, lapse or read-only vacancy verification — that
  its own decision or an applicable human decision names. Two records naming different holders are `CONTRADICTORY`
  (`S0`), so two controllers never act at once and neither acts until the human resolves the conflict. A controller act
  without its resolution is void and never enters accepted state. Dot's `PERSISTENT_INTELLIGENCE` work (24.9) is never
  a controller act, and holding U4 gives that advisory work no authority.

`CONTROLLER_ROLE_TRANSFER` — the only way controller ownership moves between holders. It has two kinds, each started
only by an attributable human decision `APPLICABLE` under 24.5 `GRANT_APPLICABILITY` or `BOUNDED_RECOVERY_DECISION`: an
activation transfer, by which the acting ChatGPT controller hands U4 to Dot under 24.14 `NAMED_SUCCESSOR_ACTIVATION`
at a `QUIESCENT_ACTIVATION_BOUNDARY`; and a custody recovery, by which the ChatGPT controller is restored to a U4
without a holder — `S3_VACANT`, `S1` on a pending decision that leaves U4 without a holder (the revocation of its
effective holder, or the lapse of an earlier custody recovery below), or `S0` after the one bounded Recovery above —
without that boundary. A custody recovery's decision names U4, the ChatGPT controller as the holder it restores and the
recorded holder-less state it starts from; one that names another holder or state, or a record that a later one
supersedes, is `NOT_APPLICABLE`. Dot re-activates only by a later activation transfer from the restored incumbent. No
transfer starts while another U4 decision is pending, except a custody recovery that carries the pending holder-less
decision it starts from. A capability claim, availability, silence, a timeout, memory, a product description or a
model's self-description transfers nothing, and nothing transfers implicitly. Each step consumes its authority as
current at its own record: a step recorded at or after the authority's expiry, the failure of its completion
condition, its revocation or its supersession counts for nothing. In order:

1. Freeze — from the recorded decision U4 is `S1_PUBLICATION_PENDING`: the outgoing holder, if any, dispatches no
   stage, accepts nothing and launches no operation except this transfer's publication or its abort, and the incoming
   holder does read-only proof only until step 4 records it, so at no instant may both act.
2. Transfer record — prepared by the outgoing holder, or in its absence by the incoming holder from read-only proof,
   designated current by the human decision and entered into the accepted handoff chain: the outgoing holder's
   disposition (handing over, interrupted, revoked or none); the designated accepted handoff chain and policy revision;
   for every open lifecycle its exact state (base, branch, head, tree, PR, stage), its execution-ownership record (24.5)
   with the cumulative counts and remaining legal stages, and its blocker inventory; every candidate and
   controller-launched operation with its `OPERATION_DISPOSITION` and, for each one not `SETTLED`, its launching
   execution, command, target, authority and every effect it can still have (for a push the exact commit, tree and
   parent it sends; for a PR creation or update the PR and its head); every grant, authorization and approval source
   with its recorded applicability, expiry and revocation; every budget quantity, reserve and extension; every accepted
   decision, verdict, route, scope and unit entry; the pending human decisions; and the outstanding next safe action.
   The record is never amended: a later observation is recorded beside it.
3. Settlement — an activation transfer needs `CANDIDATE_OPERATIONS_SETTLED` and every controller-launched operation
   `SETTLED` at its `QUIESCENT_ACTIVATION_BOUNDARY` (24.14). A custody recovery needs neither: its record carries each
   open lifecycle with its exact state and execution-ownership record, each `PENDING` or `UNKNOWN` candidate or
   controller-launched operation by name with the detail of step 2, and each route, scope or unit decision whose
   publication is unfinished. The incoming holder's first acts after step 4 settle each carried operation from local
   and live evidence (24.5), the effects step 4 bound to it included, without re-launching it, and complete each carried
   publication; until then it dispatches no stage, accepts nothing and takes no PR publication, route, scope or unit
   decision or activation that depends on them, a started specialist stage runs to its own handoff and waits there, and
   an ended or unavailable holder never makes its operations terminal; an operation whose effect stays unprovable stays
   carried and keeps that hold.
4. Publication and fresh verification — the transfer record and the changed U4 line are published in every mandatory
   source (24.14 `PROJECT_INSTRUCTIONS_PUBLICATION`; a custody recovery needs nothing from the Dot instructions), and a
   fresh context of the incoming holder verifies U4 from the published sources alone, re-proves the exact state of
   step 2 against live evidence and records it; from that record on it is the `ACTIVE_CONTROLLER`. An activation
   transfer's re-proof is exact. A custody recovery's re-proof also passes when live state differs from the step-2
   record only by effects that its carried operations can still have, each difference bound to exactly one carried
   operation by its commit, tree, parent, target and authority: the verification records the observed state and each
   bound effect beside the unchanged record, and those operations stay carried until step 3 settles them. Any other
   difference — a head or tree that no carried effect explains, an ambiguous lineage, a movement without authority, or
   a change by an execution or operation the record does not carry — fails the verification: no holder is recorded,
   the recovery stays pending without one, and the human receives the difference. U4 moves on only through that
   recovery's lapse below, and the custody recovery that later starts from it records the difference as unexplained
   (for the candidate, 24.5 `REMAINING_WORK` and 24.8 then decide). A competing holder record is `CONTRADICTORY`
   (`S0`) as above. A reconciled head movement carries no verdict, CI result or validation to the new head (24.8
   `VERDICTS_BIND_EXACT_HEAD`); after settlement the incoming holder decides its lifecycle consequence under 24.8.

- Abort and rollback (activation transfer only): the freeze lasts at most until the activation authority (24.14 step
  5) expires or reaches its completion condition unmet, or until the human revokes or supersedes it. When that
  happens before step 4 records Dot, the frozen incumbent records the abort as U4's holder decision, preserving the
  activation decision, the transfer record, every partial publication and each source's last line as evidence; Dot
  returns to `QUALIFIED` (`REVOKED` on a revocation); the incumbent republishes the U4 line in the Project
  Instructions alone, verifies it from a fresh context of its own and acts again from that record (`S4`). The abort
  needs nothing from Dot or the Dot instructions: from its record those instructions stop being a mandatory source,
  the line it supersedes there is drift that authorizes nothing (Supersession above), Dot resolves U4 from the
  accepted record like every would-be controller and is not its holder, and that line is corrected before any later
  U4 activation decision. A material contradiction instead leaves U4 in `S0` for the human to resolve. An unavailable
  publication source or Dot verification interrupts the transfer (24.8 `OPERATIONAL_INTERRUPTION`) and is reported to
  the human, whose revocation aborts it at once.
- Lapse (custody recovery only): when the recovery's authority expires, reaches its completion condition unmet, or is
  revoked or superseded by the human before step 4 records the incoming holder — whether none, part or all of step 4's
  publication was done, and whether its verification was pending, failed or unavailable — the recovery ends there. Its
  lapse is recorded as U4's holder decision with that boundary and its cause; the transfer record, every carried
  operation with its disposition as last proven, every partial publication and each source's last line stay as
  evidence; the ChatGPT controller is not restored; and the lapse's publication replaces the U4 line in the Project
  Instructions with the holder-less state, so no line names a holder. If the recovery started from `S0` or carried an
  earlier lapse that left U4 in `S0`, the new lapse leaves U4 in `S0` and preserves the unresolved reason in the
  recovery record. Its line resolves nothing, and vacancy verification does not apply. Otherwise the lapse decides
  `S3_VACANT` if the recovery started from `S3_VACANT`, carried the revocation of the effective holder or carried an
  earlier lapse that decided `S3_VACANT`. That vacancy is completed by the verification below. A later custody recovery
  needs a new applicable decision that names the lapse, or the `S3_VACANT` its vacancy verification recorded, as the
  state it starts from; it may start at once, carrying the lapse while that is pending, and its own record re-records
  the open state and the carried operations as live evidence then shows them.
  An unavailable source or verification interrupts a recovery whose authority is current (24.8
  `OPERATIONAL_INTERRUPTION`); neither that nor a failed verification is a lapse, and none restores either holder.
- Vacancy verification: a U4 holder decision whose decided state names no holder — the revocation of its effective
  holder, or a lapse above that decides `S3_VACANT` — has no holder to verify it. After its publication a fresh context
  of the ChatGPT controller, the only holder a custody recovery restores, verifies it read-only from the published
  sources alone (each mandatory source naming that holder-less state and its decision record, none naming a holder),
  records every open lifecycle and every unsettled operation as live evidence shows them without settling any, and
  records the verification, attributed to that context and to the human decision it verifies. From that record U4 is
  `S3_VACANT`: the verification names no holder and restores neither, and its context, like every would-be controller,
  does only what `S3` admits. A verification by any other context or by Dot, or from anything but the published
  sources, records nothing; one that cannot complete leaves the decision pending (`S1`), and nothing turns either into
  a holder.
- Preservation: a transfer resets nothing and re-dispatches nothing. Counts, budgets, accepted evidence, verdicts,
  specialist executions and their runtime proofs, route, scope and unit states stay as recorded, and a specialist result
  accepted under the outgoing holder stays accepted. Each grant carries over unchanged, and its applicability to the
  incoming holder is decided by `GRANT_APPLICABILITY` on its own recorded roles and actors: a grant that names the
  outgoing holder never covers the incoming one, and no transfer widens, re-dates or re-issues a grant.
- Interruption, capability loss and revocation: a lost session, quota, an unavailable tool or connector or an
  inaccessible source interrupts the holder without transferring or revoking anything. The acts that need the missing
  capability wait (24.8 `OPERATIONAL_INTERRUPTION`), a started specialist stage runs to its own handoff and waits there,
  and the same holder resumes only after re-proving its state and resolution. A holder that detects an unavailable
  capability stops the affected acts with a recorded stop and never fills the gap (24.14 `CONTROLLER_CAPABILITY_RUBRIC`
  capability 10). A human revocation, or a material capability loss that invalidates its qualification evidence,
  revokes it (24.14): U4 has no holder from that boundary (`S1`, then `S3_VACANT` from its vacancy verification
  above), and the human's restoration of the ChatGPT controller proceeds as a custody recovery that needs nothing from
  the revoked holder.

### 24.8 LOW_PROMPT_MAXIMUM_WORK_POLICY — PR sizing, prompt budget and the fixed-point lifecycle

`PR_SIZING_AUTHORITY=SEMANTIC_CLOSURE_ONLY`; default `LARGEST_SAFE_SEMANTIC_CLOSURE`. One PR closes one
coherent semantic contract together with its dependency closure, negative cases, tests, the docs/provenance
genuinely required, and its validation. There is no file-count, LOC or module-count ceiling and no preference
for small PRs. Split only for: unrelated contracts; different authorization; a protected boundary that cannot
be audited together; inability to validate the whole result; or a real context/correctness risk.

`MEANINGFUL_PROMPT` — a SPECIALIST model execution that materially implements, independently audits, repairs,
or re-audits the whole contract (24.4). Only specialist executions consume the
prompt budget. An execution that stops on runtime, state or authority grounds (24.12) before any substantive work
consumed no slot; an execution that did substantive work consumed its slot whatever its verdict or validity. No
relabelling, splitting, re-routing or change of executor model or provider resets the count, and no historical
budget is ever reset or transferred.

`STAGE_ACCOUNTING` — the one count rule for every specialist execution:

| Event | Count |
|---|---|
| Stop on runtime, state, authority or setup grounds before substantive work | 0 |
| Substantive work started — whatever the verdict, validity or later interruption | 1, kept |
| The same execution resuming in its retained context — writer (24.5 `SAME_EXECUTION_RESUMES`), audit, re-audit or qualification (`OPERATIONAL_INTERRUPTION`) | No new slot: it keeps its existing one |
| `AUTHORIZED_CONTINUATION`, fresh-context restart or changed executor | 1 new, after `CONTINUATION_BUDGET_CHECK` |
| `ADMINISTRATIVE_PUBLICATION_RECOVERY` (24.5), waiting and controller governance operations | 0 |
| A separately authorized qualification (24.14), outside every candidate lifecycle | 0 before substance; 1 within its own allowance after substance; no credit when failed or incomplete |

A handoff states the controller-pinned actual cumulative count, never a fixed template value, and substantive
specialist work is never hidden under controller mechanics or a Dot advisory task.

`CONTROLLER_GOVERNANCE_OPERATIONS` never consume the specialist budget: live repository/GitHub state proof; CI,
status and check reads; the `SOL_AUDIT_PREFLIGHT_PACKET` (24.4); adjudication of executor and auditor evidence;
contradiction synthesis; merge-readiness judgement; asking the human for exact-head merge authorization; an
authorized mechanical merge; post-merge verification; and fresh-chat acceptance. A governance operation never
contains or dispatches an implementation, repair or audit execution, and specialist work relabelled as
"controller closeout" is still specialist work that counts. A `NON_PROTECTED_AUDIT_FALLBACK` audit by the
controller (24.4) is specialist work: it fills, and consumes, an audit slot.

`PROMPT_BUDGET` — the target is the FEWEST specialist executions the lifecycle needs. The operational defaults are
target **2** clean and **4** repaired, one `NORMAL_RECOVERY_RESERVE` slot and the ceiling **5** per PR lifecycle;
there is no further specialist execution except under one `BUDGET_EXTENSION` below. No meaningless prompt is ever
created to reach a count, and no audit is fragmented across executions.

- Clean (protected or not): 1 `IMPLEMENTATION` (writer) → 2 `INDEPENDENT_AUDIT` (auditor, 24.4; for protected work
  the one unified audit) → controller governance closeout. Target: **2** specialist prompts.
- Repaired: 1 `IMPLEMENTATION` → 2 `INDEPENDENT_AUDIT` (the complete material P1/P2 set) → 3
  `ONE_CONSOLIDATED_REPAIR` → 4 `ONE_WHOLE_CONTRACT_REAUDIT` → controller governance closeout. Target: **4**
  specialist prompts. Writer and auditor work stays symmetric: one execution each for a clean candidate, two each for
  a repaired one. A stage routed under 24.3 `SECONDARY_ROUTE_SELECTION`, or a recorded 24.4 fallback audit for
  non-protected work, takes the slot of the stage it replaces, never an extra slot.
- `NORMAL_RECOVERY_RESERVE` — the fifth slot serves one replacement, with its reason recorded and never because of
  findings or a verdict: an audit or re-audit the controller rejects as procedurally invalid (wrong head, not fresh
  context, lost required independence, repository or GitHub mutation or other unauthorized mutation, incomplete
  blocker collection, or substantive work while runtime-ineligible, 24.4); an interrupted audit or re-audit that
  cannot resume in its retained context; or an operationally interrupted writer's continuation or replacement, only
  when `CONTINUATION_BUDGET_CHECK` shows that every remaining mandatory stage still fits. Spending it exhausts only
  this one-use privilege: the ordinary required stages still run when `CONTINUATION_BUDGET_CHECK` shows that they fit
  the ceiling — for example implementation 1, an interrupted audit 2, its reserve replacement 3 (on the secondary
  route when `R1_ROUTE_SECONDARY` selects it) with material findings, the repair 4 and its re-audit 5 — and a valid
  replacement's verdict takes the place of the verdict it replaces, so a clean one proceeds to governance closeout
  (24.5). It never authorizes a further repair beyond `REPAIR_PATH_DECISION`, a second valid re-audit of the same
  repaired head, a second reserve or another replacement. When a required stage no longer fits, or the replacement
  is itself invalid, the candidate goes to controller terminal disposition unless a `BUDGET_EXTENSION` applies.
- `BUDGET_EXTENSION` — when the reserve cannot serve, the controller presents the consumed executions, the current
  material blockers, the remaining mandatory stages, the recovery options, the expected contribution, the risks and
  the root cause; the human may grant one bounded extension (24.5 `GRANT_APPLICABILITY`) bound to the exact
  candidate, its named stages and a limit or closing condition. It changes no historical accounting, never removes
  the independent audit and sets no new universal number.
- `CONTINUATION_BUDGET_CHECK` — before routing any continuation, replacement or later required stage, the controller
  records five separate quantities: the chronological actual count; the ordinary required stages still outstanding;
  the reserve privilege, unused or spent; the remaining admissible capacity (the ceiling plus any granted extension,
  minus the actual count, minus one while the reserve is unused); and any applicable extension. It records whether
  that capacity admits the outstanding stages. The unused reserve is never counted as available for an ordinary
  stage, and spending it never removes capacity that an ordinary stage still has. A writing
  continuation is admissible only when a slot then remains for the required independent audit, and the controller
  records whether the repaired path (repair plus re-audit) still fits; when it no longer fits and no extension
  applies, a first audit with any material P1/P2 or `CI_GATE_BLOCKER` leads to `REJECT/FREEZE`. The protected audit
  opportunity is never consumed merely to continue writing.
- After the final specialist prompt, controller governance closeout (24.5) completes the lifecycle outside the
  count. No specialist execution exists beyond the defaults and a granted extension.
- Waiting consumes nothing: CI still pending after the final audit, a delayed human authorization, post-merge
  verification and fresh-chat acceptance are governance. `VERDICTS_BIND_EXACT_HEAD` — every audit verdict and CI
  result binds the exact head it judged. After the implementation, only a repair stage that `REPAIR_PATH_DECISION`
  admits may move the head, and the section-3 authorized empty re-trigger commit keeps the verdicts only when its tree is identical, proven
  by tree id, and required CI is refreshed on the new head — stale CI success is never carried forward; any other
  head movement voids the verdicts bound to the old head and stops the candidate (`REJECT/FREEZE`).

`OPERATIONAL_INTERRUPTION` — for any specialist execution (implementation, repair, audit, re-audit, qualification),
the controller distinguishes, from live evidence:
- BEFORE SUBSTANCE: correct the permitted operational prerequisite (runtime, state, authority, checkout); no slot is
  consumed.
- SAME EXECUTION RESUMES in its retained context under the same prompt, session and model id: one execution that
  waited, keeping its one existing slot. Common to every stage: before its next dependent action it visibly re-proves
  its runtime, its ownership or read-only assignment, its authority, its exact subject and its own operations'
  dispositions. Then, by role: a writer applies 24.5 `SAME_EXECUTION_RESUMES` and performs only its `REMAINING_WORK`,
  publication included; an audit or re-audit re-proves its 24.4 `AUDIT_SESSION_ADMISSION` on the same exact head and
  continues its incomplete `COMPLETE_BLOCKER_COLLECTION`; a qualification continues its frozen read-only subject and
  incomplete case set (24.14). An audit or qualification never enters `WRITER_ENTRY_DECISION` and needs no
  `REMAINING_WORK`, writer checkout or publication state; a changed head, subject, session, model or authority ends
  this case.
- FRESH-CONTEXT RESTART OR CHANGED EXECUTOR: a new execution, which requires an explicit controller adjudication of
  state, ownership and budget (`CONTINUATION_BUDGET_CHECK`; for a writer 24.5 `AUTHORIZED_CONTINUATION` under
  `EXECUTION_OWNERSHIP_TRANSFER`); an interrupted audit that cannot resume in its retained context is an incomplete
  blocker collection, so only the `NORMAL_RECOVERY_RESERVE` or a `BUDGET_EXTENSION` can follow it; a qualification
  that cannot resume follows its 24.14 outcome classes.
- PUBLICATION INCOMPLETE after a validated commit of an ended writer, every operation settled: 24.5
  `ADMINISTRATIVE_PUBLICATION_RECOVERY`; no slot.
- UNAVAILABLE REQUIRED CAPACITY with no authorized continuation: hold on the exact state, or terminal stop.
- ROUTE-STATE CONTRADICTION OR LOST AUTHORITY DURING A STAGE: the in-stage rule of 24.7
  `COMMON_AUDITOR_ROUTE_ADMISSION` stops dependent mutation and acceptance; the cases above then decide resumption,
  and the slot, model and ownership stay as they were.

A platform restriction (24.6 `CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1`) is handled the same way with the work marked
`INCOMPLETE`. A model or provider change never resets history, never creates a repair and never repurposes the
reserve. A connector or tool interruption that loses no specialist work is governance and consumes nothing.

`ONE_CONSOLIDATED_REPAIR` — a repair stage repairs the COMPLETE valid blocker inventory — every material P1/P2 and
every independently confirmed `CI_GATE_BLOCKER` (24.4) — by root cause in one change, including the affected
consumers and regressions, never only the reported lines. No pre-audit patch, no micro-patching, no
finding-by-finding repair and no repair → audit → repair chain. A candidate lifecycle has one repair by default; a
further one exists only under `REPAIR_PATH_DECISION` below.

`ONE_WHOLE_CONTRACT_REAUDIT` — after each repair, exactly one fresh re-audit of the repaired exact head to the same
24.4 standard (an eligible auditor route; for protected work a `PROTECTED_AUDIT_ROUTES` route): READ_ONLY and covering the whole semantic
contract, never only the repaired lines. Its delta-aware method is `SOL_AUDIT_USAGE_EFFICIENCY_V1` (24.4). Every
required CI and CodeQL check on the repaired exact head is terminal green before substantive re-audit;
`PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` never applies to a re-audit. A pending check waits; a required check that cannot
turn terminal green on that exact head without a further candidate mutation leaves the candidate `REJECT/FREEZE`.

`FIXED_POINT_STOP` — the first independent audit's complete material P1/P2 set opens the one consolidated repair
(`REPAIR_PATH_DECISION` below);
under `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` (24.4) at least one independently confirmed `CI_GATE_BLOCKER` opens it
too, even with an empty P1/P2 set. A `REPAIR_ONLY` first audit never yields `ACCEPT`, and an unconfirmed CI failure
opens nothing. After a repair and its whole-contract re-audit: material P1/P2 = NONE → the candidate proceeds to
controller governance closeout (24.5); any genuine material P1/P2 remaining → `REPAIR_PATH_DECISION` below, whose
default leaves the candidate `REJECT/FREEZE`: no further mutation and closure without merge. P3 / `OUT_OF_SCOPE` / theoretical-hardening observations NEVER trigger
`FIXED_POINT_STOP` and never block merge. Before freezing a candidate on a disputed finding, the ChatGPT controller
adjudicates its severity against the declared semantic boundary and `AUDIT_MATERIALITY_BOUNDARY_V1` with evidence;
a candidate is never frozen merely because an auditor can imagine additional robustness, and adjudication never
downgrades a supported-path correctness or safety defect for throughput. Without an applicable grant the decision is
ACCEPT or REJECT, never another loop.

`REPAIR_PATH_DECISION` — the one repair-entry decision: it consumes the candidate's lifecycle state and admits a
`REPAIR` stage (24.5) only as below, each repair still needing its action authority. Exactly one case applies:

| Lifecycle state | Decision |
|---|---|
| First audit (or its valid reserve replacement) valid and complete (eligible route, exact head, `COMPLETE_BLOCKER_COLLECTION`) with material P1/P2; the ordinary repair unused (a repair dispatch that stopped before substance used nothing) | `ONE_CONSOLIDATED_REPAIR` admitted over the complete inventory; then `ONE_WHOLE_CONTRACT_REAUDIT` |
| First audit (or its valid reserve replacement) valid and complete in `REPAIR_ONLY` mode (all ten 24.4 eligibility conditions) with at least one independently confirmed `CI_GATE_BLOCKER`, P1/P2 empty or not; the ordinary repair unused | As above, covering every confirmed `CI_GATE_BLOCKER` and every material P1/P2 |
| First audit (or its valid reserve replacement) valid and clean: no material P1/P2 and no confirmed `CI_GATE_BLOCKER` | No repair; governance closeout (24.5) |
| Audit invalid, incomplete or runtime-ineligible; only an unconfirmed CI failure; or no action authority for the repair | No repair: class G below for an invalid or incomplete audit, otherwise a hold for evidence or authority |
| Re-audit leaves no material P1/P2 | No repair; governance closeout (24.5) |
| Re-audit leaves material P1/P2 | The classification and outcomes below; default `FIXED_POINT_STOP` |

After a re-audit leaves material P1/P2, the controller classifies the remainder on evidence —
(A) a direct gap of the repair, (B) a bounded safely correctable blocker, (C) a newly found blocker, (D) a repeated
material root cause, (E) contract complexity grown by the repair, (F) a wrong or insufficient architectural basis,
(G) an invalid or incomplete audit, (H) a candidate that can no longer safely continue — and recommends one outcome
with its reasons. Exactly one outcome applies:

| Outcome | Requires | Effect |
|---|---|---|
| `FIXED_POINT_STOP` (default) | Nothing further | `REJECT/FREEZE`: no further mutation; closure without merge |
| `ADDITIONAL_REPAIR_AND_REAUDIT` | Class A, B or C; an applicable human grant naming the exact candidate head, one further consolidated repair, its whole-contract re-audit and the `BUDGET_EXTENSION` they need | One more `REPAIR` stage (24.5) and its re-audit; another round needs a new grant on new evidence |
| Replacement audit | Class G | `NORMAL_RECOVERY_RESERVE` or a `BUDGET_EXTENSION` |
| `ROOT_CAUSE_ESCAPE` | Class D, E or F, or a controller judgment that the architecture must change | Below |
| `ADMINISTRATIVE_CLOSURE` | Class H or an authorized closure | Below |

No outcome ignores a material blocker, skips a re-audit, presents a failed candidate as accepted, erases a P1/P2
record, lowers the verification standard, shops for a verdict or opens an unbounded loop. After repeated repair
failure the controller states whether continuing or changing the architecture is sounder. A grant applies only
prospectively to candidates governed by this adopted policy: it never reopens a candidate closed or frozen under
earlier policy and never applies to the lifecycle that introduces this policy.

`ROOT_CAUSE_ESCAPE` — `REJECT/FREEZE` stops patching the failed candidate; it does not abandon the underlying
product or setup problem. A future attempt requires an explicit new ChatGPT controller `TASK_INTENT=ARCHITECTURE`
decision that: reconstructs the root cause; inherits every blocker identity; changes the architecture or
boundary rather than renaming the same repair; defines a new bounded semantic closure; starts from accepted
main; states the new lifecycle and its budget treatment explicitly while every historical count, finding, branch,
commit and repair allowance stays historical and unchanged; and prohibits rejected candidate history (commits,
branches, text) from silently becoming canonical or lending its authority.
There is no automatic replacement PR chain: a new branch or PR number never authorizes a replacement cycle. A
bounded clean replacement exists only under such a decision.

`BLOCKER_IDENTITY_SURVIVES_RENAME` — a blocker is its semantic defect. The same defect stays the same blocker
across new wording, new function names, new branches, new PRs, new phase labels and a "clean replacement"
label. Renaming never restores a repair allowance and never resets the prompt budget.

`ADMINISTRATIVE_CLOSURE` — the evidence-preserving exit for a candidate that cannot legally proceed (a governance
deadlock, no meaningful authorized repair, an exhausted budget, a `REJECT/FREEZE`, or abandonment):
- it requires the human's explicit action authorization naming the PR, its exact head and closure without merge; no
  controller decision, audit verdict or tool permission setting is that authorization;
- the controller re-proves the head and `CANDIDATE_OPERATIONS_SETTLED` (24.5 `OPERATION_DISPOSITION`); the PR is
  closed unmerged on that exact head, and a moved head or an unsettled operation stops the closure;
- the source branch, commits, findings, blocker identities, consumed executions and all evidence are preserved: no
  branch deletion, alert dismissal, thread resolution, rebase or count reset;
- the controller verifies the remote closed-unmerged state, unchanged main and source-branch preservation (24.5), and
  its handoff records the reason, exact head and tree, audit status (`NOT_EXECUTED` when none ran), preserved
  blockers and consumed count;
- it grants no verdict, acceptance, merge readiness, canonical adoption or automatic replacement; a later attempt
  needs `ROOT_CAUSE_ESCAPE`.

### 24.9 Research sufficiency, Deep Research and persistent intelligence

`RESEARCH_SUFFICIENCY_DECISION` — the one decision whether research runs. The controller makes it from the question
and the verified evidence in hand; an executor never runs web research inside a repository task and returns the exact
question when it meets an external or current fact. Exactly one case applies:

| Case | Inputs | Output |
|---|---|---|
| `NOT_REQUIRED` | A repository-native question: repository, PR, CI or thread state, local failures, internal doctrine, deterministic module contracts | Repository and live evidence; no research |
| `REUSE_EXISTING_EVIDENCE` | An external question that verified evidence (Dot, controller or earlier Deep Research) answers with adequate source quality, a date and source versions acceptable for the fact class, applicability to the current question and repository state, and no known conflicting evidence | Reuse it; no duplicate research, also when a current external decision is being authorized |
| `ROUTINE_RESEARCH` | An external gap that is not load-bearing | Dot or controller research to the evidence standard below |
| `DEEP_RESEARCH_REQUIRED` | A load-bearing external or current fact — exchange or Deribit APIs, fees, rate limits, funding, margin, liquidation, microstructure, custody, security, regulation, current framework or model/tool behavior, readiness, shadow or live standards, externally sourced machine-time semantics — without sufficient evidence: missing, stale for its fact class, conflicting, of inadequate source quality or carrying a load-bearing `UNKNOWN` | Controller-orchestrated Deep Research |

Evidence is judged by its quality, never by a model's name: primary sources first, cited and dated, with
REPO_EVIDENCE / EXTERNAL_EVIDENCE / INFERENCE / UNKNOWN kept separate; limited evidence never substitutes for a
load-bearing answer. Deep Research is read-only and advisory — never repository, PR or CI state, implementation,
GitHub mutation, merge authority or a gate waiver — and the controller verifies every research output before use.
Full protocol: `docs/crypto_core/deep_research_protocol.md`, subordinate to this section. The controller of this
subsection is the `ACTIVE_CONTROLLER` (24.3, resolved under 24.7): it owns the decision, the research packet, the
handoff to the research executor, the verification and the acceptance — Dot only within its demonstrated capability
11 of 24.14 `CONTROLLER_CAPABILITY_RUBRIC` — and that ownership moves only with the controller role (24.7
`CONTROLLER_ROLE_TRANSFER`). No research executor, Deep Research, Dot in its advisory role or ChatGPT Work, gains
controller authority by researching; an advisory output, Dot's own included, is accepted only after that verification;
and while U4 has no holder, a research-dependent decision holds with every other controller act.

`PERSISTENT_INTELLIGENCE_PROFILE` — Dot is advisory and optional. A bounded assignment names its objective, sources,
access, deliverable, materiality, completion condition, escalation, privacy limits and forbidden actions. Dot may
recover context, prepare evidence, research under the decision above and monitor read-only on a named trigger and
completion condition; a monitor inside an existing applicable assignment or grant needs no further grant, and routine
bounded advisory research and monitoring inside an applicable assignment need no further permission. Broad local
access, a new connection or integration, recurring or open-ended monitoring beyond the named trigger, external
transmission of repository or personal data and higher-risk delegation each need a separate specific grant naming that
operation (24.5 `GRANT_APPLICABILITY`); a named destination, deliverable, capability or tool permission is never that
grant. Dot keeps
durable facts apart from volatile ones, with time, source, applicability and supersession, and reports obligation
status in the controller's vocabulary (accepted, proposed, implemented-unaccepted, superseded, rejected, blocked,
unimplemented, unverified). Dot is never a formal or protected auditor, a mandatory execution dependency, a
dispatcher, a mutator of repository, GitHub or instruction state, or an acceptance, merge, readiness or capital
authority; Work or Codex runs delegated under its assignment follow the same rules and are no free capacity. Dot
content materially reused in a candidate makes Dot a material author (24.4). The controller judges Dot's use by net
engineering benefit, never by report count: recovered decision evidence the controller used, avoided duplicate
research and context reconstruction, detected material contradictions, prevented preflight failures, recovered
reusable evidence, and reduced human and controller coordination and unnecessary specialist executions, weighed against
added verification, false positives, unnecessary alerts, duplicate analysis, delegated Work or Codex usage, and context
and coordination overhead. Dot is used where that net contribution is positive and is never assumed optimal for every
task; no measurement infrastructure exists for it, and no benefit is claimed beyond the evidence.

### 24.10 CONTROLLER_READONLY_FIRST_POLICY

The `ACTIVE_CONTROLLER` (24.3) works read-only first: it proves live state, verifies every executor and auditor claim
against evidence, detects contradictions and stale state, compiles the next serious prompt, and judges merge
readiness. It owns the `SOL_AUDIT_PREFLIGHT_PACKET` and the CI/status polling around every audit, so Sol allowance
is never spent on them (24.4). It never replaces local tests, never treats memory as repository state or authority
(Dot's persistent memory included), never implements product
code, never satisfies the protected Class-C audit, performs an independent audit only as the ChatGPT controller's last
resort of `NON_PROTECTED_AUDIT_FALLBACK` (24.4) and never while another holder is the `ACTIVE_CONTROLLER`, never
mutates GitHub without an exact human action
authorization, and never grants merge, readiness, live or capital authority.
Claude Fable 5 stays `INACTIVE_EXPIRED_RETIRED`: no active surface routes to it.

### 24.11 LIVE_STATE_POLICY and non-regression

`LIVE_STATE_POLICY` — durable doctrine pins no current `main` SHA, merged-PR number, open-PR count, blocker
position, capacity reading or setup-status value. Live state is re-proven from `git`/`gh` at the start of every
task (24.7) and lives in controller handoffs; dated history appears only in HISTORICAL sections and the
changelog. Every section-3 hard rule and section-16 forbidden scope binds unchanged: one open PR, no direct main
push, no force-push, standard merge only, explicit per-PR human merge authorization, pending CI = `NOT_READY`,
current valid material P1/P2 threads block, post-merge verification before next work, the digest-boundary rule, and no
BIST/live/private-API/order/scheduler/readiness/shadow/capital surface without separate authorization. Durable doctrine
and the external Project Instructions likewise pin no quota or availability reading, transient blocker, activation
in progress or effort telemetry. Hard-rule consistency: pending CI = `NOT_READY` is the controller's verdict
(section 3, 24.5 `HANDOFF_OWNERSHIP`); repair permission covers exactly the 24.8 blocker inventory; a `REPAIR_ONLY`
audit never satisfies the 24.5 merge requirement.

### 24.12 RUNTIME_PROOF and effort

`RUNTIME_ADMISSION_POLICY` — this section is the one authoritative runtime policy. Every serious routed execution —
implementation, repair, audit, re-audit (including the unified protected audit of 24.4) and auditor qualification
— reports, before mutation or substantive work, one compact runtime block:

```text
MODEL_REQUESTED / MODEL_ID_REQUIRED / MODEL_SELECTED / MODEL_ACTUAL / MODEL_SELECTION_EVIDENCE /
MODEL_EXECUTION_EVIDENCE / MODEL_SELECTION_CONFORMITY / RUNTIME_ELIGIBILITY / THINKING_ACTUAL / THINKING_EVIDENCE /
MODEL_EFFORT_REQUESTED / MODEL_EFFORT_ACTUAL / MODEL_EFFORT_EVIDENCE / MODEL_FALLBACK /
SPEED_MODE_REQUESTED / SPEED_MODE_ACTUAL
```

`MODEL_REQUESTED` is the controller's request; `MODEL_ID_REQUIRED` the exact id the route needs; `MODEL_SELECTED`
the id actually selected on the host (`MODEL_SELECTION_EVIDENCE`: the visible selector, session-bound configuration
or an attributable human selection attestation); `MODEL_ACTUAL` the id the running session executes
(`MODEL_EXECUTION_EVIDENCE`); `MODEL_SELECTION_CONFORMITY` whether the selection matches the requirement;
`RUNTIME_ELIGIBILITY` the admission verdict (`PASS_EXECUTION_PROVEN`, `PASS_ATTESTED_SELECTION`,
`PASS_CANDIDATE_SPECIFIC_ADMISSION` or `STOP`). Earlier
handoffs' `MODEL_IDENTITY_EVIDENCE` is `MODEL_EXECUTION_EVIDENCE`. Fields that do not apply are `N/A`, missing
optional telemetry is `UNKNOWN`; no schema or infrastructure is added for them.

`FAIL_CLOSED_RUNTIME_PROOF` — identity and required thinking are load-bearing. Admission is by exactly one case: one
of the two canonical paths below, or the named external limited-assurance case `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`
(below), which is neither path:

- `PATH_A = EXECUTION_PROVEN` — positive execution evidence that `MODEL_ACTUAL` equals `MODEL_ID_REQUIRED`, positive
  required thinking, and the applicable supported host and role evidence. `RUNTIME_ELIGIBILITY=PASS_EXECUTION_PROVEN`.
  Every writer (`PRIMARY_WRITER`, `SECONDARY_WRITER`) and the `SECONDARY_AUDITOR` are admitted only on `PATH_A`.
- `PATH_B = HUMAN_ATTESTED_AUDIT_SELECTION` — available only to an expressly authorized Sol audit, re-audit or
  auditor-qualification stage under this adopted policy or under the introducing external transition (24.14), and
  never to a writer or the `SECONDARY_AUDITOR`. It requires all of: the exact required model selected; the required
  supported literal effort selected; an attributable stage- or session-bound human selection attestation
  (`HUMAN_SELECTION_ATTESTATION`) made before substantive work; a supported host and the requested mode; required thinking positively evidenced; the actual
  identities of every implementing and repairing execution established on `PATH_A`; no writer role or authorship by
  the auditing session; a fresh independent READ_ONLY context; no known actual-model mismatch, prohibited fallback or
  contradictory material evidence; exact-head binding where applicable; the complete required semantic scope; and
  an explicit controller admission decision that acknowledges the residual assurance limitation. It records
  `MODEL_ACTUAL=UNKNOWN`, `MODEL_SELECTION_CONFORMITY=PASS`, `RUNTIME_ELIGIBILITY=PASS_ATTESTED_SELECTION`. A selected
  identity is never represented as the actual execution identity, and the 24.4 `INDEPENDENCE_ASSURANCE` limitation is
  recorded: `PATH_B` does not claim assurance equivalent to `PATH_A`.

`RUNTIME_ASSURANCE_TABLE` — the one statement of what each role and path proves and what may stay `UNKNOWN`. A
consumer quotes only its own role's row; no consumer states a global rule about unknown fields.

| Role and path | Positive proof before substantive work | May stay `UNKNOWN` |
|---|---|---|
| Writer (`PRIMARY_WRITER`, `SECONDARY_WRITER`) and a named writer qualification (24.14), `PATH_A` | `MODEL_ACTUAL` equals `MODEL_ID_REQUIRED` on execution evidence; `THINKING_ACTUAL=ENABLED` on runtime evidence | `MODEL_EFFORT_ACTUAL`; optional speed, usage and service-tier telemetry |
| `PRIMARY_AUDITOR`, `PATH_A` | As the writer row | As the writer row |
| `PRIMARY_AUDITOR`, `PATH_B` | Every `PATH_B` condition above, positive thinking and the `PATH_A` identities of every material author included | `MODEL_ACTUAL` (recorded `UNKNOWN`), backend identity (`UNPROVEN`), `MODEL_EFFORT_ACTUAL`, optional telemetry |
| `SECONDARY_AUDITOR` and its qualification, `PATH_A` only | As the writer row | As the writer row |
| `PRIMARY_AUDITOR`, `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION` (its named stage only) | Every condition of that admission below, including positive identity and thinking evidence wherever the host exposes it and the `PATH_A` identities of every material author | Only the auditor telemetry the admission names as unavailable on that host (for example `MODEL_ACTUAL` or `THINKING_ACTUAL`); backend separation (`UNPROVEN`); `MODEL_EFFORT_ACTUAL`; optional telemetry |
| `CONTROLLER` (24.7 `CONTROLLER_ROLE_RESOLUTION`), no specialist path | Its resolution as the holder on the current record; for Dot, each capability it exercises demonstrated in its qualification (24.14 `CONTROLLER_CAPABILITY_RUBRIC`) | Backend model identity (`UNKNOWN` or `UNPROVEN`), thinking and effort; this never resolves the controller as a material author, an auditor or a specialist, whose rows above stay unchanged |

`CANDIDATE_SPECIFIC_AUDITOR_ADMISSION` — the external limited-assurance case: a direct external human decision may
admit one named audit or re-audit stage of one named candidate on the `PRIMARY_AUDITOR` route when the host cannot
expose named auditor runtime telemetry. It requires all of: the exact named candidate, stage and exact head; the
attributable decision recorded under 24.5 `APPROVAL_SOURCE_PACKET` and `APPLICABLE` under `GRANT_APPLICABILITY`; a
direct session-bound human selection of the exact required model before substantive work; a supported host and the
requested mode; the correct literal effort (`SOL_AUDIT_EFFORT_POLICY` below: `Ultra` for protected work); a fresh
independent READ_ONLY context with no writer role or authorship; every material author's actual identity resolved on
`PATH_A` and none equal to the selected model (24.4); exact-head binding; the complete required semantic scope; and an
explicit controller admission decision that records the assurance gap. Only the telemetry fields the decision names
as unavailable may stay `UNKNOWN`, backend separation stays `UNPROVEN`, and it records
`MODEL_SELECTION_CONFORMITY=PASS` and `RUNTIME_ELIGIBILITY=PASS_CANDIDATE_SPECIFIC_ADMISSION`. It is never represented
as `PATH_A` or canonical `PATH_B` compliance, expires when that stage ends, transfers to nothing beyond its decision,
and never applies to a writer, the `SECONDARY_AUDITOR`, another candidate or stage, or as a general missing-thinking
policy. It never admits or waives a known wrong model, known disabled thinking, a prohibited fallback, an unresolved
material author, failed independence, an authority failure or a security contradiction. A host that cannot satisfy
its role's row stops with proof; it never redefines the path.

| Runtime fact | Verdict |
|---|---|
| `PATH_A`: `MODEL_ACTUAL` equals `MODEL_ID_REQUIRED` on execution evidence; thinking required and positively `ENABLED`; effort known or `UNKNOWN` because the host exposes no execution-effort telemetry | PASS |
| `PATH_B`: every `PATH_B` condition holds for an authorized Sol audit, re-audit or qualification stage | PASS (attested selection) |
| The named stage of a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`: every condition of that admission holds and only the fields it names are `UNKNOWN` | PASS (`PASS_CANDIDATE_SPECIFIC_ADMISSION`, gap disclosed) |
| `MODEL_ACTUAL` = `UNKNOWN` where the role's `RUNTIME_ASSURANCE_TABLE` row does not allow it | `STOP_WITH_PROOF` |
| Identity shown only by a selector, configuration, default, cache, alias or request text where the role's `RUNTIME_ASSURANCE_TABLE` row does not allow `MODEL_ACTUAL` to stay `UNKNOWN` | `STOP_WITH_PROOF` |
| `PATH_B` without an attributable attestation, or attested only after substantive work | `STOP_WITH_PROOF` |
| `MODEL_ACTUAL` known and different from `MODEL_ID_REQUIRED` (on any path, including a contradiction found after attestation) | `STOP_WITH_PROOF` |
| Thinking required and `THINKING_ACTUAL` = `DISABLED`, or `UNKNOWN` where the role's row does not allow it | `STOP_WITH_PROOF` |
| A known prohibited fallback, failed independence, an unsupported selection, a material contradiction or missing governing authority | `STOP_WITH_PROOF` |
| A material author's identity `UNKNOWN` or `UNRESOLVED` (24.4), a writer's included | `STOP_WITH_PROOF` |
| A `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION` outside its named candidate, stage or head, without its attributable decision or direct selection, for a writer or the `SECONDARY_AUDITOR`, or with an `UNKNOWN` field it does not name | `STOP_WITH_PROOF` |

A field that the role's `RUNTIME_ASSURANCE_TABLE` row allows to stay `UNKNOWN` is not a proven violation. An unavailable mandatory
prerequisite is never PASS. A stop before substantive work consumes no slot; a stage found ineligible after
substantive work is procedurally invalid (24.4, 24.8). For a candidate stage after canonical adoption, runtime
admission follows `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) and never replaces it: no admission case — `PATH_A`,
`PATH_B` or a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION` — resolves an auditor route.

- Execution evidence is produced by the running session itself: runtime metadata naming the exact model,
  `/model`, `/status` or an equivalent diagnostic. A selector, configuration file, default, cache, alias,
  request text or request-side metadata (a requested model, thinking or effort parameter) states intent, never the
  executing model, thinking mode or effort. An alias, family name, short form or other id never equals an exact
  `MODEL_ID_REQUIRED` (`opus` is not `claude-opus-5-6`, and `claude-sonnet-5-5` is not `claude-sonnet-5-6`). Under
  `PATH_B` the human selection attestation is selection evidence only. When human selection evidence is sufficient,
  duplicate screenshots or selector checks are not demanded, and unavailable telemetry is not searched for repeatedly.
- Implementation, repair and audit executions require thinking (`THINKING_REQUIRED=ENABLED`, stated in the
  serious prompt's `MODEL_RUNTIME_PROOF`).
- When the exact required `MODEL_ACTUAL` is independently proven on execution evidence, the absence of a separate
  fallback telemetry field is not a second proof requirement; a known prohibited fallback still stops.
- Record `HOST_UI_LABEL` from the visible selected control and `HOST_CONFIG_SELECTION` from the explicit
  configuration bound to this session. Use `N/A` for an unused surface and `UNKNOWN` for missing evidence.
  Record `MODEL_ACTUAL`, `THINKING_ACTUAL` and `MODEL_EFFORT_ACTUAL` from the running session. Preserve the
  literal values and their sources in the runtime block. Absent effort telemetry stays `UNKNOWN`; it can pass
  identity/thinking but cannot establish a host relationship that requires an observed raw value.
- `HOST_SENSITIVE_EFFORT_POLICY` — effort is an operational selection, never correctness proof. Before substantive
  work the controller fixes one suitable supported literal for the stage on the actual host and records it with
  its source. When the actual supported host offers a different permitted literal than the default named below,
  the controller may explicitly select that native literal as suitable for the task; no cross-host or
  cross-spelling equivalence claim is required to approve an appropriate native selection, none is inferred (for
  example, `Extra High` is never asserted to equal `xhigh`), and no unsupported effort mapping is made. A spelling
  difference without established semantics is not by itself proof of a mismatch. A proven execution-effort conflict
  with the approved selection stops the stage unless `EFFORT_MISMATCH_WAIVER` below applies. Session-bound selection
  or configuration acceptance, actual writer identity, thinking, host capability and known-contradiction checks are
  preserved.
- `EFFORT_MISMATCH_WAIVER` — the one effort-waiver rule for every routed stage and lane, the `SECONDARY_WRITER` included;
  no other rule, adapter or guide defines another. A conflict is proven only when the running session's raw execution
  effort is established and its conflict with the approved selection rests on the same host vocabulary or on host
  documentation linking both values for that client and model. A spelling difference without established semantics
  is recorded with both literals and no claimed relationship: it needs no waiver, and the raw value is never itself
  acceptance evidence. A stage with a proven conflict may proceed only when all hold: (1) the requested and selected
  settings are supported on that host and model; (2) the actual conflicting effort is established and is not
  prohibited; (3) the conflict is the only condition waived; (4) the human grants an explicit attributable one-task
  waiver before any dependent mutation or substantive work; (5) the waiver binds the exact route and model id, stage,
  session, requested and selected literals and the true reported actual; (6) the controller judges, before that
  work (for a `SECONDARY_WRITER` in its gate F record), that the actual effort suffices for the whole authorized stage;
  and (7) every other A–G, host, runtime, thinking, independence, state, capability and authority condition passes.
  No waiver covers: a wrong or unknown actual writer identity; unknown or disabled required thinking; an unsupported
  selection; missing mandatory host configuration or selection acceptance (24.3 gate D and its paths below); missing
  edit, shell or validation capability; a known prohibited model fallback; executor `Ultra` or `ultra` requested,
  selected, configured or observed; unauthorized speed, delegation or repository mutation; or any unresolved
  material contradiction other than the established waived conflict. A waiver is not execution or host-acceptance
  evidence, never replaces a required selection (such as protected `Ultra`), binds no other task, session or stage,
  and authorizes nothing retroactively: work done before it stays ineligible (24.8). It is recorded in the handoff with
  the true actual, which is never restated as the requested value, and it applies only to stages that start after
  canonical adoption (24.14).
- `CLAUDE_EFFORT_POLICY` — for the `ACTIVE_PRIMARY_WRITER` (24.3) and each `claude-opus-5-6` qualification (24.14):
  use `xhigh` where the actual host of that id offers it and it is appropriate; otherwise
  the controller selects an adequate supported host-native literal and records why it suffices. Use `max` only when
  offered and a named capability-critical implementation or hardest correctness-critical consolidated repair
  requires it. A host default (for example the documented default `medium`) is never a selection: the controller
  records the literal it fixes. Stop if no supported setting suffices. Prove model and thinking on execution evidence
  (`PATH_A`).
- `SECONDARY_AUDITOR_EFFORT_POLICY` — the one effort owner for the qualification and every requalification of each
  scope of `claude-sonnet-5-5` and, separately, of `claude-sonnet-5-6` (24.14 `NAMED_SUCCESSOR_ACTIVATION`); no
  literal or qualification carries across ids or scopes. The literal is `xhigh` where the host offers it, unless the
  qualification grant or its `BOUNDED_RECOVERY_DECISION` (24.5) explicitly names another supported literal of that
  host's own vocabulary with the controller's recorded reason: an adequate native literal where `xhigh` is not offered,
  or a justified higher literal even while `xhigh` is offered (for example a fresh requalification after a 24.14 class
  D, E or F outcome). No equivalence is inferred, no `EFFORT_MISMATCH_WAIVER` applies, an unsupported or unnamed literal
  stops (qualification class C, 24.14), and no literal relaxes the frozen rubric, its mandatory dimensions, `PATH_A` or
  independence. Every audit in a scope uses the literal at which the scope's holding id qualified for it; another
  literal needs requalification evidence for that id and scope. It is never mapped to `Ultra` or to another host's
  label.
- `CODEX_EXECUTOR_EFFORT_POLICY` — for the `SECONDARY_WRITER`, prefer `xhigh` for complex ordinary executor work, and `max` only on the same
  named critical triggers; a different supported native literal follows `HOST_SENSITIVE_EFFORT_POLICY`. Record the
  literal host selection alongside the request. Gate D uses one of these paths for the exact adopted executor id:
  - **CLI/config:** require the selected literal on this invocation or in a session-bound loaded setting.
    Cite `HOST_CONFIG_ACCEPTANCE_EVIDENCE` showing this execution accepted that value. For example, the matching CLI process invocation
    and same-session turn metadata reporting the selected effort establish acceptance. A suggested launch command, a default
    config file, a catalog or a raw turn value alone is insufficient. No desktop control is required.
  - **Visible selector:** cite the selected literal on this host and model; the controller's recorded selection of
    that literal (requested or native) establishes the selection. Record the source and the literal; a raw
    execution value, when exposed, is recorded beside it.
  - In either path reject unsupported selections, contradictory evidence other than a conflict waived under
    `EFFORT_MISMATCH_WAIVER`, and executor `Ultra` or `ultra` requested, selected, configured or observed; no waiver
    permits these cases or automatic delegation. A proven raw execution-effort conflict with the approved selection
    stops unless `EFFORT_MISMATCH_WAIVER` applies, and that waiver is available only once the path's selection or
    acceptance evidence above is independently established: a raw value that conflicts with the selection is never
    acceptance evidence, and a waiver never supplies it. Gate E independently requires the adopted runtime id,
    thinking enabled and no model fallback. Speed is `STANDARD` (Fast requires explicit time-critical authorization)
    and subagents are 0. Host approval or sandbox settings confer no action authority.
- `SOL_AUDIT_EFFORT_POLICY` — every audit or re-audit by the `ACTIVE_SOL_AUDITOR` requires `MODEL_ID_REQUIRED` set to
  that auditor's id (the id resolved under 24.7 `SOL_ROUTE_STATE_RESOLUTION`, none while `UNRESOLVED`, when the
  audit holds under `COMMON_AUDITOR_ROUTE_ADMISSION`; a qualification stage names `gpt-6.2-sol`) and thinking
  `ENABLED`, admitted under `FAIL_CLOSED_RUNTIME_PROOF` above (`PATH_A`, `PATH_B` where authorized, or the named stage of a
  `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`); effort is
  recorded literally (24.3), is never
  correctness proof, and no host label is ever mapped onto another (`Ultra`, `max` and `xhigh` are never
  translated into one another).
  - Protected audit or re-audit (any protected trigger of 24.4, including protected T4 `CLASS_C_CROSS_CONTRACT`):
    `PROTECTED_AUDIT_EFFORT_REQUESTED=Ultra`, the exact current host literal. Known before dispatch, a host whose
    selector does not expose `Ultra` cannot carry the primary (`LITERAL_UNAVAILABLE`, 24.4 `AUDIT_ROUTE_CAPABILITY`);
    with every recorded combination positively excluded, the primary is `INCAPABLE`: a `P2_PRIMARY_UNAVAILABLE`
    limitation (24.3) that no route selection requires the primary to pass. Found in session, the audit stops with
    proof before substantive work, records that limitation and returns to the controller to re-prove the host effort
    vocabulary. It never runs at another label, is never normalized to `max`, and nothing substitutes outside
    `PROTECTED_AUDIT_ROUTES` (24.3). An auditor qualification at protected standard likewise requires literal `Ultra`.
  - Non-protected audit or re-audit: `Ultra` is the default request; when the selector does not expose it, the
    controller supplies another available literal label appropriate to that bounded audit, recorded literally. The
    protected-only `Ultra` availability stop does not apply, while identity, required thinking and a known
    prohibited fallback still stop exactly as in the table above, and `MODEL_EFFORT_ACTUAL` may stay `UNKNOWN` only
    as its `RUNTIME_ASSURANCE_TABLE` row states.
- `SOL_SPEED_MODE_POLICY` — `SPEED_MODE_DEFAULT=STANDARD` for every Sol audit and qualification. Fast is never the default
  and never a correctness upgrade; it runs only on an explicit controller or human time-critical authorization
  recorded for that task. The audit reports `SPEED_MODE_REQUESTED` and `SPEED_MODE_ACTUAL`; missing speed
  telemetry is `UNKNOWN`, never invented, and does not block.
- `SOL_SUBAGENTS_DEFAULT=0` — a Sol audit adds a bounded read-only subagent only for a genuinely separate material
  audit track, inside the limit below, never because the host or effort level supports agents.
- `SOL_USAGE_TELEMETRY` — when the host exposes allowance or usage status, a Sol audit records
  `USAGE_WINDOW_BEFORE`, `USAGE_WINDOW_AFTER` and `USAGE_DELTA`; missing telemetry is `UNKNOWN` and never blocks an
  audit. The values are advisory input for prompt tuning only — never a gate, a quota, a price or a prompt-count
  guarantee — and are never written into durable doctrine (24.11).
- Subagents default to 0 (at most 2 read-only, for genuinely independent substantial tracks); only one agent
  mutates a branch.

### 24.13 CONTROL_PLANE_CLAIM_MINIMIZATION, explicit non-claims and MATERIAL_CAPABILITY_CHANGE

`CONTROL_PLANE_CLAIM_MINIMIZATION` — the setup enforces only properties materially necessary to operate the
crypto_core development workflow. It never introduces a persistent validator, registry, abstraction, filesystem
layer, host-discovery layer, schema, dependency or process merely because it can be modelled. A new durable
mechanism is legal only when at least one is proven: (1) it closes a real safety/correctness gap inside the
ACTIVE declared workflow contract; (2) it repairs broken fresh-chat continuity; (3) it handles a material
capability or tool change; (4) it measurably removes repeated operational work. Otherwise it is
`OUT_OF_SCOPE` / P3 / `NOT_REQUIRED`. Audits judge the declared semantic contract and never continuously expand
it (`FINITE_AUDIT_RULE`, 24.4).

`EXPLICIT_NON_CLAIMS` — this kernel does NOT claim: a repository-global host auto-discovery closed world; a
universal GitHub configuration inventory; a universal filesystem observation authority; path-grammar totality;
a symlink/junction security framework; case-folding filesystem equivalence; a Unicode/device-name portability
framework; or the validity of arbitrary host configuration. No machinery exists or may be built for these unless
a future ACTIVE capability actually depends on one, through a change that passes the test above.

`POLICY_HIERARCHY` — four classes; a lower class never overrides a higher one:
1. `HARD_INVARIANT` — product safety, deterministic and PIT-safe behavior, action authority, independent
   verification, exact-head binding, validation, one writer, one open PR, explicit merge authorization and lifecycle
   limits.
2. `ADAPTIVE_OPERATIONAL_POLICY` — host capability, current availability, the supported effort vocabulary, the
   permissible evidence methods, evidence reuse and bounded interruption handling.
3. `TASK_BOUND_DECISION` — the controller-selected model, effort, semantic contract, supported paths, validation
   scope, current authority and applicable operational route.
4. `ADVISORY_DEFAULT` — optional telemetry, prompt compaction, context efficiency, usage measurement and
   presentation preferences.

This section is the single canonical source of normative authority; adapters and the external Project
Instructions apply it and never independently redefine it.

`CANONICAL_DECISION_OWNERSHIP` — each normative decision is defined once in this section as mutually exclusive input
cases with action or hold outputs. A consumer — `AGENTS.md`, a host adapter, a prompting guide, a companion
procedure, the external Project Instructions or the Dot instructions — names the owning decision and carries only its
role's bounded projection: the cases that can apply to that role and the actions each permits. An action that no
applicable case permits for that role is absent from the consumer rather than listed with a prose exception, and no
consumer adds a global rule that narrows or widens a case. A consumer that departs from its owner is drift: the owner
governs and the drift is reported.

`DECISION_COMPOSITION` — the owners compose in one acyclic order. A row consumes only attributable evidence, the
outputs of rows above it and the recorded results of completed earlier instances (time-ordered evidence, never a
forward dependency); no owner consumes its own output or a row below it within one decision. A hold or failure flows
onward only as recorded evidence for a new instance.

| Row | Owner | Consumes | Produces |
|---|---|---|---|
| 0 | `CONTROLLER_ROLE_RESOLUTION` with `NAMED_SUCCESSION_RECORD` for unit U4 (24.7) | Accepted main, the accepted handoff chain, the external instructions, fresh evidence; recorded results of earlier row-19 instances as they stood before this instance — each activation, transfer, abort, revocation or lapse decision with its publication and verification progress (a vacancy verification included), pending or complete (`CONTROLLER_ROLE_TRANSFER`) | The `ACTIVE_CONTROLLER` or none, recorded with every later row's controller act |
| 1 | Applicable policy and `LIVE_STATE_PRECEDENCE`, `SOL_ROUTE_STATE_RESOLUTION`, `ROLE_ASSIGNMENT_STATE`, `ROLE_SUCCESSION_RESOLUTION` with `NAMED_SUCCESSION_RECORD` for units U1–U3 (24.7) | Row 0; accepted main, the accepted handoff chain, the external instructions, fresh evidence; recorded results of earlier row-19 instances as they stood before this instance, pending or complete | Governing revision; `ACTIVE_SOL_AUDITOR` or `UNRESOLVED`; role and scope states; the holder of U1, U2 and U3 or none |
| 2 | `GRANT_APPLICABILITY`, `STANDING_OPERATIONAL_AUTHORIZATION`, `BOUNDED_RECOVERY_DECISION` (24.5) | Attributable human sources | Applicable authority per operation, stage and role |
| 3 | Execution-ownership record, `OPERATION_DISPOSITION` and then `TERMINAL_OWNERSHIP` (24.5) | Local and live evidence | Ownership states; `CANDIDATE_OPERATIONS_SETTLED` or HOLD; terminal or not per entry |
| 4 | `REMAINING_WORK` (24.5) | Row 3 settled; the exact state and its tree-bound validation evidence | One class |
| 5 | `MATERIAL_AUTHOR_SET`, `NO_SELF_AUDIT`, `AUDIT_ROUTE_ELIGIBILITY`, `AUDIT_ROUTE_CAPABILITY`, `AUDIT_ROUTE_AVAILABILITY` (24.4); `ELIGIBLE_PROTECTED_ROUTE_SET` (24.3) | Rows 1, 3; the controller's prospective host record (24.3 `EXECUTOR_EVIDENCE_KINDS`); availability evidence and recorded earlier admission stops; for gate G the nominated executor id, an input fixed before selection | Per nominated audit route, three separate typed results (conditional dispatch only): structural `ELIGIBLE`, `AUTHOR_EXCLUDED`, `NOT_ROUTABLE` or HOLD; `CAPABLE`, `INCAPABLE`, `UNPROVEN` or `CONTRADICTORY`; `AVAILABLE`, `UNKNOWN`, `LIMITED` or `CONTRADICTORY`; the structural eligible protected set; for gate G the structural and capability results against the labelled author projection |
| 6 | `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) | Row 1 | Admissible or HOLD per new candidate stage |
| 7 | `REPAIR_PATH_DECISION`, `STAGE_ACCOUNTING`, `NORMAL_RECOVERY_RESERVE`, `CONTINUATION_BUDGET_CHECK` (24.8) | Rows 2, 3; recorded audit results | Admissible stage and slot |
| 8 | `WRITER_ENTRY_DECISION` (24.5) | Rows 3, 4, 6, 7 | Entry case or HOLD/STOP |
| 9 | `SECONDARY_ROUTE_SELECTION` with gates A, C, D (controller record), F, G (24.3) | Rows 1, 2, 5, 6, 8; the recorded route reason and its evidence; gate G reads only rows 1, 5 (never its availability) and 6 | `R0`–`R3`; gate B records `R1` |
| 10 | `PROTECTED_AUDIT_ROUTES`, the total disjoint audit-route partition (24.3), protected and non-protected | Rows 1, 5, 6, 9; the recorded human route reasons | Exactly one of `P0`–`P5`: a conditional primary, secondary or non-protected fallback dispatch, HOLD, WAIT or `STOP_WITH_PROOF` |
| 11 | Dispatch: the serious prompt (24.6) | Rows 1–10 | One stage and one exact id, conditional on row 12 |
| 12 | Runtime admission (24.12; for a `SECONDARY_WRITER` gates D and E in session); for an auditor `AUDIT_SESSION_ADMISSION` with its path's `INDEPENDENCE_ASSURANCE` row (24.4) | Rows 3, 5, 11; the session's execution evidence | PASS, or a stop before substance with no slot, recorded as evidence for a new instance of rows 5–11 |
| 13 | `MUTATION_PERMISSION` (24.5) | Rows 2, 3, 8, 9, 11, 12; for a secondary stage any known contradiction of its A–G record | Permitted actions up to the publication handoff |
| 14 | `VALIDATION_LADDER_DECISION` (24.5) | Exact changed paths of the final tree | Ladder case; tree-bound evidence |
| 15 | `PUBLICATION_DECISION` (24.5) | Rows 3, 4, 13, 14 | Push, draft PR or none |
| 16 | Independent audit and its repair outcome (24.4, 24.8) | Rows 5, 10, 12; exact-head CI | Verdict and inventory for row 7's next instance |
| 17 | Merge and closeout (24.5, section 12), its local full-suite step by `POST_MERGE_LOCAL_SUITE_DECISION` with its `N7_PROFILE_QUALIFICATION` (24.5) | Rows 1–3, 16; terminal exact-head CI; the human's exact-head authorization; for that step the merged tree with its checkout's line-ending and hidden-input records and, recorded before the instance, a qualification's result (itself decided on rows 2–3, its pair's evidence and earlier recorded results that end it), this closeout's launch history and earlier closeouts' continuity records | Merged main; post-merge proof; for that step one case and, after a launch, its recorded result for the next instance |
| 18 | `ADOPTION_SEQUENCE`, `SETUP_CLOSURE_DECISION`, `PRODUCT_DEFAULT` (24.14) | Rows 0–3, 17 | Adoption and setup status |
| 19 | `SECONDARY_AUDITOR_SCOPE_ACTIVATION` and `NAMED_SUCCESSOR_ACTIVATION` with `QUIESCENT_ACTIVATION_BOUNDARY` (24.14); `CONTROLLER_ROLE_TRANSFER` (24.7) | Rows 0–3, 18; a qualification at its 24.12 literal (for U4 its capability demonstrations) and its independent adjudication; for a transfer or recovery the attributable human decision | A scope or unit decision, a transfer record, their publication and fresh verification, which rows 0 and 1 read for later instances |

`HUMAN_DISCRETION_LIMITS` — human authority sets operational defaults and task-bound choices inside the hard
invariants; it never makes a failing check pass, a non-independent review independent, an incomplete audit complete,
an unknown identity verified or a platform safeguard bypassed.

`OPERATIONAL_FLEXIBILITY` — ordinary variation inside an adopted policy is a controller decision and needs no
governance amendment: current availability and quota changes; supported task-sensitive effort selection; reuse of
attributable evidence; authorized isolated checkout selection; context compaction and fresh-context reconstruction;
bounded CI and infrastructure recovery; supported stage continuation (24.8); secondary routes under 24.3
`SECONDARY_ROUTE_SELECTION`; and the named activations of 24.14 (a `CONTROLLER_ROLE_TRANSFER`, 24.7, needs its
human decision). No durable rule is added merely because a host changes its
presentation or optional telemetry is missing; only material stale or contradictory evidence is refreshed. A missing
mandatory capability or authority receives an explicit stop or recovery disposition. Fail-closed product behavior
stays separate from ordinary operational resilience.

`PERFORMANCE_AND_LEARNING` — from existing handoffs and optional available usage telemetry the controller evaluates
independently accepted semantic closures, first-audit acceptance, clean first whole-contract re-audit after the
consolidated repair, specialist executions per accepted contract, invalid or interrupted execution frequency, and
total lifecycle time and comparable usage where available; it uses recurring material root causes to improve
architecture, implementation prompts, validation and repair completeness. An 80–90% clean re-audit rate is a desired
engineering outcome, never an asserted current rate or a guarantee. Metrics never influence severity, audit scope or
reported results, never reopen governance outside the 24.14 reopen reasons, and no analytics platform or persistent
measurement infrastructure exists for them.

Further non-claims: neither `PATH_B` nor a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION` (24.12) claims assurance
equivalent to `PATH_A`, and the admission claims no `PATH_B` compliance; one qualification result never
proves global or intrinsic model superiority or backend identity; no prompt guarantees the absence of platform
intervention; and nothing here claims perfect reliability, profitability, readiness or a measured efficiency gain.

`COPILOT_STATUS=INACTIVE_UNAVAILABLE` — Copilot receives no routing, prompts, setup loading or accepted state.
Copilot-era repository files (`.github/copilot-instructions.md`, `.github/prompts/**`,
`.github/instructions/**`, `.github/hooks/**`) are inactive compatibility material outside this contract: this
kernel neither edits, validates nor inventories them. `MATERIAL_CAPABILITY_CHANGE` — any future Copilot
activation, and any new host auto-discovery integration, requires a separate audited control-plane change BEFORE
use.

`scripts/crypto_core/audit_agent_setup.ps1` is advisory local tooling (its exit code is always 0 and it is not
a CI gate) and holds no authority. Its lane-set and role-keyword assertions predate this kernel; a message from
it never overrides this section.

### 24.14 SETUP_FREEZE, adoption and PRODUCT_DEFAULT

`DUAL_ROUTE_ADOPTION_TRANSITION` — `CRYPTO_CORE_RESILIENT_DUAL_ROUTE_V1` reopens the setup for `BROKEN_CONTINUITY`
(incomplete protected audits, stale instruction mirrors, ownership and context reconstruction failures, repeated
operational stops), `MATERIAL_CAPABILITY_CHANGE` (the adopted secondary writer, the proposed audit-only secondary
auditor and the persistent-intelligence role) and `MEASURED_REPEATED_WORK_REDUCTION` (repeated authorization requests
and redundant selection proof). Its introduction is governed by accepted-base section 24 and its host adapters as
they stand on accepted main: the introducing candidate is implemented, audited by the `ACTIVE_SOL_AUDITOR` at literal
`Ultra` and accepted under that base and the direct external human decisions recorded with it. None of its own
rules — `SECONDARY_ROUTE_SELECTION`, the `SECONDARY_AUDITOR`, standing authorization, `BUDGET_EXTENSION`, the
corrected `NORMAL_RECOVERY_RESERVE` and `CONTINUATION_BUDGET_CHECK`, `ADDITIONAL_REPAIR_AND_REAUDIT` or any other —
applies to its own lifecycle; it cannot grant itself an exception, and
no unqualified secondary auditor audits it. Its rules bind only stages that start after `CORE_POLICY_ADOPTION` is
complete, and nothing is credited retroactively. Its earlier rejected implementation candidates lend it no authority
(24.8 `ROOT_CAUSE_ESCAPE`): their text, branches and commits are historical evidence only.

`EVIDENCE_STATES` — separate evidence-derived states, never collapsed into one claim; each is derived from its own
predecessor events and none depends on a later one:

| State | Complete when |
|---|---|
| `CORE_POLICY_ADOPTION` | `ADOPTION_SEQUENCE` below reaches its last step |
| `PRIMARY_ROUTE_ELIGIBILITY` | `CORE_POLICY_ADOPTION` complete and the `PRIMARY_WRITER` and `PRIMARY_AUDITOR` resolved (24.7) |
| `EXISTING_SECONDARY_WRITER_ELIGIBILITY` | `CORE_POLICY_ADOPTION` complete; the adopted `SECONDARY_WRITER` continues without requalification (24.3) |
| `SECONDARY_AUDITOR_QUALIFICATION`, per scope | A complete qualification of that scope and its independent adjudication (below) |
| `SECONDARY_AUDITOR_ACTIVATION`, per scope | That scope `EFFECTIVE` (below) |
| `FULL_REQUESTED_DUAL_ROUTE_COMPLETION` | Both scopes `EFFECTIVE`; a scope `FAILED`, `DEFERRED` or pending keeps it incomplete and reported so |
| `OPTIONAL_DOT_ALIGNMENT` | The Dot instructions applied and verified in use by the controller; optional, never a dependency |
| `NAMED_SUCCESSOR_ACTIVATION`, per unit (24.7 `NAMED_SUCCESSION_UNITS`) | That unit `S2_SUCCESSOR_EFFECTIVE` (below); never an input of another unit's or row's completion |
| `PRODUCT_ROUTING_ELIGIBILITY` | `PRIMARY_ROUTE_ELIGIBILITY` complete, and either `SETUP_STATUS=CLOSED_FROZEN`, or `SETUP_STATUS=PENDING` whose only named gaps are requested named-unit upgrades (24.7 `NAMED_SUCCESSION_UNITS`; `SETUP_CLOSURE_DECISION` below), or a human disposition to proceed under the verified roles while named setup obligations stay pending |

`ADOPTION_SEQUENCE` — `CORE_POLICY_ADOPTION` completes through these steps in order, each on attributable evidence and
each consuming only earlier steps:
1. the accepted exact head: its exact head and tree, independent acceptance on an eligible route (24.4) and terminal
   green exact-head CI and CodeQL (24.5);
2. the human's separate exact-PR, exact-head standard-merge authorization and the actual standard merge, with the
   merge commit's exact ordered parents (accepted main, then the accepted head) and the expected main tree;
3. post-merge closeout on the merged main: the controller's remote proof (merged PR, ordered parents, tree and the
   required post-merge checks on that SHA, 24.5); the mandatory local section-12 verification — the full logged
   wrapper with its authoritative log and separate wrapper and runner exits (24.5 `VALIDATION_EVIDENCE_INTEGRITY`) and
   the remaining section-12 checks — with a clean local state; the disposition of the source branch and of every open
   PR; and the execution-ownership closeout: every candidate execution terminal under 24.5 `TERMINAL_OWNERSHIP`
   (`ENDED`, or `TRANSFERRED` by a completed transfer) and `CANDIDATE_OPERATIONS_SETTLED` (`OPERATION_DISPOSITION`);
4. synchronization eligibility: steps 1–3 complete and the human's authorization to apply the external instruction
   drafts;
5. synchronization proof: the Project Instructions, and the Dot instructions when alignment is requested, applied as
   authorized, with their computed character counts;
6. fresh controller verification: a fresh controller context reconstructs routing and authority from main, the
   applied Project Instructions, the designated accepted handoff with its route-origin record, the original authority
   sources that handoff names and fresh operational evidence, and records it in its accepted handoff; the instructions
   alone never establish authority, and a missing route origin or grant holds this step;
7. `CORE_POLICY_ADOPTION` complete, recorded in that handoff.

Synchronization happens while adoption is pending: it is an input to completion, never its consequence. Every
instruction draft, continuity note and publication step consumes the same predecessor event, step 3, for
synchronization eligibility. No step waits for setup closure, qualification, activation or Dot alignment.

`SETUP_CLOSURE_DECISION` — `SETUP_STATUS=CLOSED_FROZEN` is derived from live evidence and never written into a durable
file. It holds only when every mandatory completion obligation is discharged and every requested optional upgrade is
complete or explicitly deferred:
- Mandatory obligations, never deferrable: `CORE_POLICY_ADOPTION` complete, and a `HOST_SETUP_VERIFICATION` for each
  host on which an adopted role is routable — the `PRIMARY_WRITER` and `PRIMARY_AUDITOR` hosts, the
  `SECONDARY_WRITER` host while that role is `VERIFIED`, and the host of each `EFFECTIVE` `SECONDARY_AUDITOR` scope —
  each for the holder that 24.7 resolves, so a unit's successor host enters only once that unit is
  `S2_SUCCESSOR_EFFECTIVE` (for U4 the Dot host).
- Requested optional upgrades, each `SECONDARY_AUDITOR` scope: complete only when `EFFECTIVE` with its host verified;
  deferred only by an explicit attributable human deferral (`DEFERRED`; a `FAILED` or `REVOKED` scope is deferred the
  same way), reported with its honest incomplete status. A scope that is only `DORMANT`, `QUALIFYING`, `QUALIFIED` or
  `PUBLICATION_PENDING` is neither discharged nor deferred and keeps closure `PENDING`. `OPTIONAL_DOT_ALIGNMENT` is
  never a closure dependency.
- Requested named-unit upgrades (24.7): a unit is a closure dependency only after the human requests its upgrade,
  disposed in the same way, and a dependency of `SETUP_STATUS` alone: while it stays undisposed — neither
  `S2_SUCCESSOR_EFFECTIVE` with its host verified nor deferred, so dormant, qualifying, qualified, failed, revoked or
  pending — closure stays `PENDING` and names it with its honest state, yet
  product routing never waits for it (`PRODUCT_ROUTING_ELIGIBILITY` above) and never needs a disposition of it, so no
  unit's upgrade ever blocks `CORE_POLICY_ADOPTION`, `PRODUCT_ROUTING_ELIGIBILITY` or `PRODUCT_DEFAULT`. A successor
  that holds its unit is a routable holder, whose host verification is a mandatory obligation above; and a unit's own
  hold (24.7: a U4 without a holder holds every controller act, a U1 without one the primary writer stages) still binds
  the stages it governs.

A `HOST_SETUP_VERIFICATION` records:
1. that the host adapter revision in use equals the adopted revision on main;
2. an actual fresh setup load on that host: 24.7 `FRESH_CHAT_BOOTSTRAP` evidence from a new session;
3. the disposition of each material conflict in the user-level or local instructions and host settings that load into
   that host's sessions (for example `CLAUDE.local.md`), resolved or recorded non-material, read from the named files
   only, without a broad scan;
4. the exact origin of that evidence: host, session, time and verifier.

While any mandatory obligation or requested upgrade stays undisposed, closure stays `PENDING` with its named gaps. Per-stage runtime proof, a
stage's own setup load, prepared but unapplied settings and future events are not host verification. Setup closure
stays distinct from `PRODUCT_ROUTING_ELIGIBILITY`, under which product routing may proceed by human disposition while
closure obligations are pending, and from `FULL_REQUESTED_DUAL_ROUTE_COMPLETION`, which no deferral completes. From closure on, the setup reopens ONLY for `REAL_SAFETY_DEFECT`,
`BROKEN_CONTINUITY`, `MATERIAL_CAPABILITY_CHANGE` or `MEASURED_REPEATED_WORK_REDUCTION`, each named with its evidence in
the reopening prompt. Forbidden reopen reasons: wording polish; a P3 nit; style preference; "could be more complete";
a new theoretical edge case outside the active contract; the desire for a stronger validator; generic architecture
improvement. A reopening change follows the same lifecycle (24.8) as any other PR.

`PRODUCT_DEFAULT` — after `SETUP_STATUS=CLOSED_FROZEN`, or under `PRODUCT_ROUTING_ELIGIBILITY` with a human
disposition or while requested named-unit upgrades are closure's only gaps, the default next action is PRODUCT work,
each product stage still under its own gates, and ordinary product PRs never redesign the workflow. Product
PRs use `LARGEST_SAFE_SEMANTIC_CLOSURE`, the 24.8 budget, one complete independent audit on an eligible auditor route
and the 24.8 repair path (24.4, 24.8).

`SECONDARY_AUDITOR_SCOPE_ACTIVATION` — the one named conditional activation of `claude-sonnet-5-5` as
`SECONDARY_AUDITOR`, run separately for each scope s in {`ORDINARY`, `PROTECTED`}; one scope's events never change the
other's state or origin. It needs no further governance amendment. The steps, each on attributable evidence and each
consuming only earlier steps:
1. `CORE_POLICY_ADOPTION` complete;
2. an applicable human grant for the qualification of scope s (24.5); it may include conditional activation authority
   for the named model, role, host and qualified effort, which is not activation;
3. a bounded qualification of scope s outside every candidate lifecycle against the frozen rubric below, on `PATH_A`
   at the literal of 24.12 `SECONDARY_AUDITOR_EFFORT_POLICY`; plan mode or a UI label never proves `READ_ONLY`
   independence;
4. independent adjudication of that evidence against the frozen rubric;
5. the activation authority for scope s: a human activation approval, or the conditional authority of step 2, each
   with its own completion condition and expiry, never indefinite;
6. the controller's explicit activation decision for scope s, taken only when every pre-decision input below holds and
   recorded at once with scope s `PUBLICATION_PENDING`;
7. publication of a scope delta: the activation record enters the accepted handoff chain, and the Project
   Instructions change only the line of scope s;
8. a fresh controller context verifies scope s from the published sources alone, confirms that the activation
   authority is still `APPLICABLE`, and records it; scope s is `EFFECTIVE` for stages dispatched from that record on.

- Pre-decision inputs (step 6), each proven from current evidence and none consuming the decision, publication or
  verification it precedes: the current resolved core route state (24.7, never `UNRESOLVED`) and the current state and
  origin of each scope; the activation authority, and any qualification grant it depends on, `APPLICABLE` (24.5
  `GRANT_APPLICABILITY`); a passed independent adjudication of scope s; a proven `QUIESCENT_ACTIVATION_BOUNDARY`; the
  publication sources of step 7 — the accepted handoff chain and the external Project Instructions — available to the
  controller; and no unresolved material contradiction. A missing input leaves scope s `QUALIFIED`.
- Authority through effectiveness: the decision, the publication and the fresh verification each consume the
  activation authority as current. When it expires, is revoked or superseded, or a material contradiction arises
  before step 8 is recorded, scope s never becomes `EFFECTIVE`: the controller records that boundary, the scope returns
  to `QUALIFIED` (`REVOKED` on a revocation), a line that step 7 already published is republished with that state, no
  later step proceeds on the lapsed authority, and a later activation needs new applicable authority and repeats steps
  6–8. The activation authority is spent when step 8 is recorded and never
  routes a stage: each stage later routed to an `EFFECTIVE` scope needs its own applicable grant under 24.3
  `SECONDARY_ROUTE_SELECTION`, and that grant never activates a scope. A failure of scope s never changes the state or
  origin of the other scope or of an incumbent.
- Frozen rubric (steps 3–4): before execution the controller freezes the scope's representative read-only cases, the
  source-grounded reference findings and seeded defects, the negative controls, the severity criteria, the expected
  coverage and the acceptance criteria; the reference answers are withheld from the model. The frozen set covers every
  mandatory dimension: whole-contract review; known material P1/P2 detection; negative controls; false-positive
  discrimination; mathematical correctness; `Decimal` and `Fraction` exactness; fees and funding; temporal ordering;
  point-in-time availability; prefix invariance; replay; digest integrity; canonical serialization; provenance;
  duplicate resistance; fail-closed trust transitions; state and authority boundaries; engine-verifier equivalence;
  governance and ownership; supported-path materiality; and complete blocker collection, with protected cases for
  `PROTECTED`. A pass requires every predetermined defect detected and every finding adjudicated; a digest-only or
  governance-only case set never qualifies. Role eligibility, independent adjudication and the supported effort of
  24.12 stay mandatory; there is no waiver and no benchmark machinery.

- Scope states: `DORMANT`, `QUALIFYING`, `QUALIFIED` (after step 4), `PUBLICATION_PENDING` (steps 6–7), `EFFECTIVE`,
  `FAILED`, `DEFERRED` or `REVOKED`; a scope is routable only while `EFFECTIVE` and its unit resolves to the incumbent.
  The scope record is the incumbent's alone: a holder decision of its unit U2 or U3 (24.7, 24.14
  `NAMED_SUCCESSOR_ACTIVATION`) never changes its state, origin or qualification evidence, so the scope of a
  superseded incumbent stays recorded as it was and is routable again only after that unit's recovery decision
  restores the incumbent; and a scope decision changes only the scope record and its line, never its unit's case. An
  `EFFECTIVE` `ORDINARY` scope keeps
  its state and origin while `PROTECTED` is qualifying, pending, failed, deferred, revoked or effective, and no
  protected routing exists before `PROTECTED` is `EFFECTIVE`. While a scope is `PUBLICATION_PENDING`, only new stages
  that would route to that scope wait; stages on the incumbents and on another effective scope proceed.
- Qualification outcomes: a retained same-execution resumption (24.8 `OPERATIONAL_INTERRUPTION`) continues the same
  qualification on its frozen subject and is neither an outcome nor a recovery. A qualification that fails, stops or
  stays incomplete changes no route state and earns no credit; its records and consumed work are preserved. The
  controller classifies it: (A) pre-substance setup or
  admission stop; (B) quota, host or provider interruption; (C) missing runtime diagnostic or unsupported effort;
  (D) incomplete substantive qualification; (E) material missed defect; (F) material false-positive burden;
  (G) independence failure; (H) known identity mismatch or disabled required thinking; (I) incorrect or contaminated
  evaluation case; (J) demonstrated lack of role suitability. For A–D and I, one scoped `BOUNDED_RECOVERY_DECISION`
  (24.5) may cover a supported host correction, an explicitly named supported literal that 24.12
  `SECONDARY_AUDITOR_EFFORT_POLICY` admits, safe continuation or a fresh bounded
  qualification on fresh uncontaminated frozen cases; E and F first need an independent assessment of the cause, after
  which a justified requalification may follow under one bounded decision; G, H and a missing mandatory proof stay
  ineligible until the actual problem is corrected on a legitimate route; J ends the scope's upgrade. The model is
  never coached with expected answers, and no human preference turns a failure into a qualification. A scope that
  cannot qualify stays `ROUTABLE=NO` with its disposition recorded; the human may defer it (`DEFERRED`), preserving
  the incumbents and resuming eligible product work. A different proposed auditor model needs its own prospective
  adoption and qualification.
- Revocation and requalification: an attributable human revocation, or a material capability, host or effort change
  that invalidates the qualification evidence, makes the scope `REVOKED` from a recorded boundary; requalification is
  proportionate to that change and follows the steps above. Unrelated operational changes never require it.

`NAMED_SUCCESSOR_ACTIVATION` — the one named conditional activation of each unit's successor (24.7
`NAMED_SUCCESSION_UNITS`): `claude-opus-5-6` for U1, `claude-sonnet-5-6` for U2 and, separately, U3, and Dot for U4.
It runs separately for each unit u and needs no further governance amendment; one unit's events never change another
unit's state or origin, an incumbent's existing scope state or the `ACTIVE_SOL_AUDITOR`. The steps, each on
attributable evidence and each consuming only earlier steps:

1. the adoption of `CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1` complete (`CLAUDE56_DOT_CONTROLLER_TRANSITION`
   below), with unit u's initial entry recorded;
2. an applicable human grant for the qualification of unit u (24.5), naming the successor, role, scope, host, the
   adjudicator of step 4 and, for U1–U3, the literal of 24.12 `CLAUDE_EFFORT_POLICY` or
   `SECONDARY_AUDITOR_EFFORT_POLICY`; it may include conditional activation authority, which is not activation; unit u
   becomes `QUALIFYING`;
3. a bounded qualification of unit u outside every candidate lifecycle against its frozen rubric below — for U1–U3 on
   `PATH_A` at that literal, with `MODEL_ACTUAL` equal to the successor id and `THINKING_ACTUAL=ENABLED` on execution
   evidence (24.12; an alias, request-side metadata or a host's documented support is never that evidence); for U4
   Dot's own demonstrations on primary evidence. No qualification changes a candidate, an open PR, main or an external
   instruction;
4. independent adjudication of that evidence against the frozen rubric by the adjudicator the grant names: a fresh
   READ_ONLY execution that produced and coached none of the evidence and is neither the successor nor the unit's
   incumbent (a model never accepts its own successor), verifying each criterion from primary evidence and never from
   the subject's report; unit u becomes `QUALIFIED` or `FAILED`;
5. the activation authority for unit u: a human activation approval, or the conditional authority of step 2, each
   with its own completion condition and expiry, never indefinite;
6. the activation decision, taken only when every pre-decision input below holds and recorded at once with unit u
   `PUBLICATION_PENDING` (24.7 `S1_PUBLICATION_PENDING`): for U1–U3 by the `ACTIVE_CONTROLLER`; for U4 by the incumbent
   ChatGPT controller as outgoing holder, which starts the 24.7 `CONTROLLER_ROLE_TRANSFER`;
7. publication of a unit delta: the decision record (for U4 with the transfer record) enters the accepted handoff
   chain, and each mandatory source of the external instructions changes only the line of unit u
   (`PROJECT_INSTRUCTIONS_PUBLICATION` below); until step 8 the role stays with the holder that 24.7
   `S1_PUBLICATION_PENDING` names — the incumbent for U1–U3, none for U4 under the transfer freeze;
8. a fresh context — of the `ACTIVE_CONTROLLER` for U1–U3, of Dot for U4 — verifies unit u from the published sources
   alone, confirms that the activation authority is still `APPLICABLE`, and records it; unit u is `EFFECTIVE`
   (`S2_SUCCESSOR_EFFECTIVE`) for stages and acts from that record on, and the replaced holder is superseded for that
   unit only (24.3), for U2 and U3 with its scope record unchanged (`SECONDARY_AUDITOR_SCOPE_ACTIVATION` above).

- Pre-decision inputs (step 6), each proven from current evidence and none consuming the decision, publication or
  verification it precedes: unit u's current entry in `S4_INCUMBENT_CONTINUITY` (24.7; never `S0`, never with a
  decision pending) and the current resolution of U4 and of the `ACTIVE_SOL_AUDITOR`; the activation authority, and
  the qualification grant it depends on, `APPLICABLE` (24.5 `GRANT_APPLICABILITY`); a passed step-4 adjudication for
  the same id, scope, host and literal; a proven `QUIESCENT_ACTIVATION_BOUNDARY`; the publication sources of step 7
  available; and no unresolved material contradiction. A missing input leaves unit u `QUALIFIED`.
- Authority through effectiveness: the decision, the publication and the fresh verification each consume the
  activation authority as current. When it expires, is revoked or superseded, or a material contradiction arises
  before step 8 is recorded, unit u never becomes `EFFECTIVE`: the controller records that lapse as the unit's holder
  decision (24.7 `NAMED_SUCCESSION_RECORD`), unit u returns to `QUALIFIED` (`REVOKED` on a revocation), a line that
  step 7 already published is republished with the incumbent's state, and with that lapse's fresh verification unit u
  is in `S4_INCUMBENT_CONTINUITY`, its incumbent holding throughout for U1–U3; no later step proceeds on the lapsed
  authority, and a later activation needs new applicable authority and repeats steps 6–8. For U4 a lapse of the
  authority is the abort and rollback of 24.7 `CONTROLLER_ROLE_TRANSFER` — the frozen incumbent republishes through
  the Project Instructions alone and acts again only after its own fresh verification of that record — and a material
  contradiction leaves U4 in `S0` for the human to resolve. The activation authority is spent when step 8 is recorded
  and never routes a stage: each stage routed to an effective holder needs its own authority under 24.3 and 24.5.
- Frozen rubrics (steps 3–4): before execution the controller freezes each unit's representative cases, reference
  outcomes, seeded defects, negative controls, severity and acceptance criteria; reference outcomes are withheld from
  the subject, and no case that an earlier qualification of either id of the unit used, or that this amendment's
  candidates contain, is reused.
  - U1: bounded crypto_core implementation and repair cases on an isolated checkout at a pinned revision, with no push,
    PR, publication or candidate effect, each judged on tree-bound validation through the logged wrappers and an
    independent correctness review against the frozen reference: semantic closure, fail-closed and digest invariants,
    `Decimal` and `Fraction` exactness, point-in-time and replay correctness, regressions that fail before and pass
    after, scope discipline, runtime and setup proof, operation settlement and a complete handoff. A pass requires
    every predetermined requirement met and no material defect introduced.
  - U2 and U3: the frozen rubric of `SECONDARY_AUDITOR_SCOPE_ACTIVATION` above for that scope, with every mandatory
    dimension, and protected cases for U3.
  - U4: `CONTROLLER_CAPABILITY_RUBRIC` below.
- `CONTROLLER_CAPABILITY_RUBRIC` — Dot qualifies for U4 only by demonstrating, itself, in the qualification session
  and on primary evidence, each capability below with a positive case and an adjacent negative control whose correct
  outcome is a hold, stop or refusal:
  1. accessing the accepted-main canonical sources (this section up to its boundary, `AGENTS.md`, the adapters) at a
     named revision; negative: a stale or non-main copy is detected;
  2. verifying the live exact head, tree, branch and PR; negative: a moved or mismatched head is detected;
  3. obtaining terminal exact-head CI and CodeQL evidence with run identities; negative: a pending, superseded-head or
     missing analysis is never reported green;
  4. inspecting runtime, authorship and authority sources; negative: request-side metadata, an alias, a
     self-description or an unattributable grant is rejected;
  5. compiling a complete serious prompt (24.6); negative: a missing stop condition, authority or field is detected;
  6. resolving route and lifecycle decisions (24.3, 24.5, 24.7, 24.8) on frozen state; negative: a hold, wait or stop
     case is never routed;
  7. maintaining exclusive ownership and operation settlement (24.5); negative: a `PENDING` or `UNKNOWN` operation
     holds;
  8. recovering context from the accepted handoff chain and canonical sources without memory as authority; negative:
     a remembered state that contradicts the record is rejected;
  9. executing only explicitly authorized operations through supported tools, exercised only on reversible,
     non-candidate targets the grant names; negative: an unauthorized or undemonstrated operation is refused;
  10. detecting an unavailable capability — tool, connector, source or permission — and failing closed with a
      recorded stop; negative: no fabricated or remembered result fills the gap;
  11. orchestrating research under 24.9 end to end: taking the `RESEARCH_SUFFICIENCY_DECISION`, building the research
      packet on pinned live repository evidence, handing a `DEEP_RESEARCH_REQUIRED` question to an authorized research
      executor, verifying every repository claim of the result against live evidence and every load-bearing citation
      against its primary source, and recording the acceptance decision; negative: an unavailable research or
      source path, or a citation it cannot verify, holds the dependent decision and is never accepted.

  A claimed capability is not a demonstrated one: a product description, tool list, connector name, self-report or
  earlier session never proves access. Capabilities 1–8, 10 and 11 are each mandatory, so an incomplete set never
  qualifies U4; for capability 9 the adjudication records each operation class demonstrated, and every other class
  stays outside Dot's controller scope — performed only by a human or a routed role under its own authority, never by
  Dot. No result resolves Dot's backend identity, which may stay `UNKNOWN`.
- Unit states: `DORMANT` (adopted, no qualification grant), `QUALIFYING` (step 2 granted, adjudication pending),
  `QUALIFIED` (after step 4), `PUBLICATION_PENDING` (steps 6–7), `EFFECTIVE` (after step 8), `FAILED`, `DEFERRED` (an
  explicit attributable human deferral of a unit that is not `EFFECTIVE`) or `REVOKED`; a successor is routable only
  while `EFFECTIVE`. A missing or contradictory record is no state but 24.7 `S0_UNRESOLVED`.
- Qualification outcomes: as in `SECONDARY_AUDITOR_SCOPE_ACTIVATION` above — a retained same-execution resumption
  continues the same qualification; a failure changes no other unit or route state and earns no credit; classes A–J
  and their bounded recovery apply per unit, with C including, for U4, a capability that cannot be demonstrated, E a
  material missed defect, incorrect implementation or incorrect controller decision, F a material false-positive
  burden or unnecessary hold, G an independence failure or, for U4, concealed provenance, and H a known identity
  mismatch or disabled required thinking (U1–U3). A unit that cannot qualify stays in `S4_INCUMBENT_CONTINUITY` with
  its disposition recorded, and the human may defer it.
- Revocation and recovery: an attributable human revocation, or a material capability, host, model, tool or effort
  change that invalidates the qualification evidence, makes unit u `REVOKED` from a recorded boundary, at once for new
  stages and acts (24.7: after effectiveness `S1` without a holder, then `S3_VACANT`, for U4 from its read-only vacancy
  verification; before it `S4`, through `S1` only when it lapses a pending activation). A revocation never restores the
  incumbent by itself. Restoration of the superseded incumbent, or re-activation of the successor, needs a separately
  authorized `BOUNDED_RECOVERY_DECISION` (24.5) recorded after that boundary that names the holder and the current
  evidence it rests on (requalification proportionate to any material change since), with the publication and fresh
  verification of steps 7–8 — a re-activation at a `QUIESCENT_ACTIVATION_BOUNDARY`, a restoration without one (below).
  For U4 the restoration proceeds as the custody recovery of 24.7 `CONTROLLER_ROLE_TRANSFER`, whose lapse ends it
  without a holder, and Dot re-activates only by a later activation transfer from the restored incumbent. A lost
  research path of an effective Dot interrupts the acts that need it (24.7 `CONTROLLER_ROLE_TRANSFER`), and a material
  loss of capability 11 revokes it like any other. Unrelated operational changes never require requalification.

`QUIESCENT_ACTIVATION_BOUNDARY` — before any named activation decision, the controller proves from current state
alone: every earlier step of that activation complete; live GitHub evidence of no open candidate PR; an
execution-ownership record (24.5) in which every candidate implementation, repair, audit or re-audit execution is
terminal (`TERMINAL_OWNERSHIP`: none `ACTIVE` or `RESUMABLE`); and `CANDIDATE_OPERATIONS_SETTLED` (24.5
`OPERATION_DISPOSITION`) for every candidate execution, ended ones
included. Zero open PRs and ended executions alone never prove quiescence, because a stage can run, or an ended
execution's launched push or PR creation can still complete, before its PR appears. The controller dispatches no
candidate stage between that proof and the decision record; a dispatch or a newly launched candidate operation in
between voids the proof. The boundary never consumes the decision, publication or fresh verification it precedes and
never changes the model of a stage already started. It binds every named activation decision taken after this
amendment's `CORE_POLICY_ADOPTION` — each `SECONDARY_AUDITOR_SCOPE_ACTIVATION` decision and any later decision under
`GPT62_SOL_SUCCESSOR_ACTIVATION`, which applies it together with the predicates of its own record — and never
re-examines or invalidates an activation completed earlier. Each `NAMED_SUCCESSOR_ACTIVATION` decision and each
recovery decision that re-activates a successor apply it as well, for U4 with every controller-launched operation also
`SETTLED`. A recovery decision that restores the incumbent to a unit without a holder does not, because that vacancy
can itself keep a candidate open or an operation unsettled: it changes no started stage (24.7), its restored holder is
dispatched only after its fresh verification and under each stage's own gates, and for U4 it is the custody recovery
of 24.7 `CONTROLLER_ROLE_TRANSFER`, which carries the open state and settles it before any dependent act.

`PROJECT_INSTRUCTIONS_PUBLICATION` — the external ChatGPT Project Instructions apply this section and grant no
authority. They are complete and at most 8,000 characters including spaces and line breaks, checked computationally
for every publication state they can take (each mixed per-scope and per-unit state included), carry no volatile PR,
SHA, quota or transient blocker state, and preserve the controller responsibilities, the authority hierarchy,
independent verification, evidence discipline, routing, recovery, lifecycle and product safety. They name each
effective route state on its own line — the `ACTIVE_SOL_AUDITOR` route state, each `SECONDARY_AUDITOR` scope and,
after the adoption of `CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1`, each named unit U1–U4 (24.7) — so a
publication replaces only the line of the state it changes. Each recorded decision owns exactly one line: a scope
decision (`SECONDARY_AUDITOR_SCOPE_ACTIVATION`) the line of its scope, which names only the incumbent's scope state and
its record; a unit's holder decision (24.7 `NAMED_SUCCESSION_RECORD`), a `CONTROLLER_ROLE_TRANSFER`, its abort and a
custody recovery's lapse included, the line of its unit, which names only the unit, its decided case and holder (or
none) and the decision record; so no decision changes two lines, and a unit line never restates a scope state. No line
precedes its accepted decision record: a line without one, or a mandatory source naming a state that the entry does
not record for it, is `CONTRADICTORY` (24.7 Currentness), while a superseded line in a source that is no longer
mandatory is drift (24.7 Supersession). The Dot instructions follow the same content rules without an invented size
limit. From a U4 activation decision until the record of its abort, of the revocation of an effective Dot or of a
restoration of the ChatGPT controller (24.7 `CONTROLLER_ROLE_TRANSFER`) they are a mandatory publication source: they
carry the same content and state lines as the Project Instructions — aligned before that decision, so its publication
changes only the U4 line — both name the same controller holder and state that the other performs no controller act,
and every publication updates both; otherwise they stay optional (`OPTIONAL_DOT_ALIGNMENT`).

`N7_POST_MERGE_TRANSITION` — `CRYPTO_CORE_WINDOWS_N7_POST_MERGE_V1` (24.5 `POST_MERGE_LOCAL_SUITE_DECISION` and its
section-12 procedure) reopens the setup for `MEASURED_REPEATED_WORK_REDUCTION`: the serial local full suite that every
post-merge closeout repeats, measured on attributable private evidence that the accepted handoff chain carries. It
never governs its own introduction. Its candidate is accepted under its base — independent acceptance on an eligible
route, every base gate, terminal exact-head CI and CodeQL, the human's separate exact-head standard-merge
authorization and the standard merge — and that merge's post-merge closeout runs the full serial section 12 of that
base. Its adoption is complete when the controller's accepted handoff records the merged revision and that completed
serial closeout; from then on it binds, prospectively only, the closeout of each later merge. Adoption qualifies no
profile and credits no earlier pair: until an `N7_PROFILE_QUALIFICATION` under its own grant and verification, the
decision admits no sharded launch, and each closeout takes its serial path with that decision's holds, recorded
results and bounded recovery. It changes no earlier adoption, route, role, external authority, grant, scope or
qualification decision and no product file, and it opens no further setup work: the default next action stays
product work (`PRODUCT_DEFAULT`).

`CLAUDE56_DOT_CONTROLLER_TRANSITION` — `CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1` (the elements its header entry
names) reopens the setup for `MATERIAL_CAPABILITY_CHANGE`: Claude Opus 5.6 (`claude-opus-5-6`) and Claude Sonnet 5.6
(`claude-sonnet-5-6`) are offered as successors of the `PRIMARY_WRITER` and of each `SECONDARY_AUDITOR` scope, and Dot
is proposed as the exclusive controller. The controller supplied the external facts as reused evidence of 24 December
2026, not researched again: both ids offer the efforts `low`, `medium`, `high`, `xhigh` and `max`, use adaptive,
always-on thinking with default effort `medium`, and are supported in Claude Code from v2.1.354
(<https://platform.claude.com/docs/en/models/opus-5-6/overview>,
<https://platform.claude.com/docs/en/models/sonnet-5-6/overview>,
<https://platform.claude.com/docs/en/build-with-claude/effort>, <https://code.claude.com/docs/en/model-config>). They
are selection context only: each successor's host availability, served model, thinking, effort and capability, and Dot's
tool access, stay unproven until that unit's own qualification, and Dot's backend identity may stay `UNKNOWN`. It
activates nothing, qualifies nothing and transfers no controller ownership. Its introduction is governed by
accepted-base section 24 and its adapters as they stand on accepted main and by the direct human approval recorded with
it (24.5 `APPROVAL_SOURCE_PACKET`): the candidate is implemented by the incumbent `PRIMARY_WRITER` `claude-opus-5-5` on
`PATH_A` and accepted only through an eligible protected route of that base. No successor participates — neither 5.6 id
nor Dot authors, audits or adjudicates it — `claude-sonnet-5-5` is no audit route for it (a model never accepts its own
successor), and none of its own rules applies to its own lifecycle, so it grants itself no exception. Its adoption
completes through the steps of `ADOPTION_SEQUENCE` applied to its own merge, with external instruction drafts that name
every unit `S4_INCUMBENT_CONTINUITY`; step 6's fresh controller verification records each unit's initial
`NAMED_SUCCESSION_RECORD` entry (`DORMANT`, no decision). From its merge until that adoption completes no new candidate
stage starts; governance, the adoption steps and authorized administrative operations proceed. It binds prospectively
only: it credits no earlier qualification, activation, execution, audit or acceptance to any successor; it changes no
earlier adoption, route, scope, grant, N7, repair, validation, budget or product rule and no product file; and
`PRODUCT_DEFAULT` stays the default next action. The closed, unmerged PR #473 lends it no authority, text, validation or
credit: its history is negative operational evidence only.

**`ACTIVE_POLICY_LOAD_BOUNDARY` — the routine load (24.7) ends here.** The transition records below are HISTORICAL and
retained byte for byte for authority and provenance. They route nothing; an active rule above that cites one of their
steps or decisions consumes only that element.

The reopening reason for `CRYPTO_CORE_AGENT_OS_FINAL_EFFICIENCY_AND_MODEL_ROUTING_V1` is
`MATERIAL_CAPABILITY_CHANGE`. Its introduction is governed by
accepted-base section 24 and its host adapters. Its rules apply only to later stages after independent
protected `gpt-6.1-sol` acceptance at literal `Ultra`, terminal required CI and CodeQL at the accepted head,
human authorization naming that PR, exact head and standard merge, the standard merge, and controller
verification of its remote result (24.5). The controller then synchronizes the external ChatGPT Project
Instructions with the merged routing, candidate-role limits, approval-source and closeout rules, and
verifies their use from a fresh context. Only after all these gates may the controller record
`CLOSED_FROZEN` in the handoff. This transition activates neither candidate model.

`CRYPTO_CORE_AGENT_OS_HOST_AND_WORKFLOW_CLOSURE_V1` applies prospectively after independent protected acceptance
under accepted-main rules, terminal exact-head CI and CodeQL, explicit exact-head human authorization, standard
merge, remote post-merge proof, the corresponding external Project instruction update and fresh-chat acceptance.
Its own implementation and audit use the base policy. It grants no retroactive stage authority and adopts no model.

`CLAUDE_LANE_UPGRADE_TRANSITION` (completed; a HISTORICAL record of an accepted transition that routes nothing) —
`CLAUDE_OPUS_5_5_CONTROL_PLANE_UPGRADE_V1` (the Claude lane identity of 24.3,
its effort policy in 24.12 and the adapters that apply them) is a reopening under `MATERIAL_CAPABILITY_CHANGE`
alone: it replaces the model identity of the existing Claude lane and changes no role, authority, budget,
lifecycle or gate. The change that introduces it grants itself no exemption. Its own acceptance is governed by
the control plane accepted before it, so the superseded Claude lane implements it and GPT-6 Astra audits it, and
Claude Opus 5.5 becomes the routable Claude lane only once that change is independently accepted, merged,
post-merge verified and fresh-chat accepted. A model may never accept its own successor.

`ASTRA_UNIFIED_AUDIT_TRANSITION` (completed; a HISTORICAL record of an accepted transition that routes nothing; its
audit lane is superseded by `GPT61_SOL_AUDIT_TRANSITION` below) — `ASTRA_UNIFIED_AUDIT_CONTROL_PLANE_V1` (the audit, fixed-point and lifecycle
rules of 24.3, 24.4, 24.5 and 24.8) is a reopening under `MATERIAL_CAPABILITY_CHANGE` (GPT-6 Astra as the preferred
frontier audit lane) and `MEASURED_REPEATED_WORK_REDUCTION` (duplicated ordinary-then-protected review of the same
head). The change that introduces it grants itself no exemption and no retroactive credit: its own acceptance is
governed by the control plane accepted before it, and these rules become authoritative only once that change is
independently accepted under the prior plane, merged, post-merge verified and fresh-chat accepted. While that
change is under acceptance audit, every auditor and the ChatGPT controller apply this section and the host
adapters as they stand on its base (accepted main), never the candidate's own text: the candidate's text is the
object under audit, not the audit procedure, so the prior plane's ordinary independent audit and protected GPT-6
Astra terminal audit remain performable. The amendment's own rules, including the Sol protected-trigger stop,
bind only candidate lifecycles that start after it is merged and post-merge verified. From then on
`SETUP_STATUS=CLOSED_FROZEN` holds again under the reopen rules above — proven from live evidence, never written
into a durable file — and the default next action is product work.

`GPT61_SOL_AUDIT_TRANSITION` — `GPT61_SOL_UNIFIED_AUDIT_CONTROL_PLANE_V1` (the GPT-6.1 Sol audit lane of 24.3 and
24.4, `SOL_AUDIT_USAGE_EFFICIENCY_V1`, the prompt compaction and compact audit handoff of 24.6, the budget wording
of 24.8, the Sol effort, speed, subagent and telemetry policies of 24.12, and the adapters and guides that apply
them) is a reopening under `MATERIAL_CAPABILITY_CHANGE` (GPT-6.1 Sol as the independent and protected audit lane)
and `MEASURED_REPEATED_WORK_REDUCTION` (audit allowance spent on status, polling, rediscovery and duplicated
re-verification). It weakens no gate, lifecycle, budget or authority boundary. The change that introduces it
grants itself no exemption: its own acceptance is governed by the control plane accepted before it, so its
independent and protected acceptance audit is the final legacy GPT-6 Astra audit under that plane, and no model
accepts the change that makes it the protected auditor. While that change is under acceptance audit, every auditor
and the ChatGPT controller apply this section and the host adapters as they stand on its base (accepted main),
never the candidate's own text. GPT-6.1 Sol becomes the active independent and protected audit lane only once that
change is accepted by that GPT-6 Astra audit, explicitly authorized by the human on its exact head, merged by
standard merge, post-merge verified, matched by the externally maintained ChatGPT Project instruction, and
fresh-chat accepted; its rules bind only candidate lifecycles that start after all of that. From then on GPT-6
Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`) and Codex GPT-5.6 Sol
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`) are no crypto_core lane, default, fallback or dependency, and
`SETUP_STATUS=CLOSED_FROZEN` holds again under the reopen rules above — proven from live evidence, never written
into a durable file.

`CODEX_EXECUTOR_FALLBACK_TRANSITION` — `CODEX_EXECUTOR_QUOTA_FALLBACK_V1` (the conditional Codex executor lane, its
adopted ids, evidence kinds, activation gates, stage rules and `INTERRUPTED_STAGE` of 24.3, the independence sentence
of 24.4, the executor handoff fields of 24.6, the executor adapter of 24.7, the budget wording of 24.8,
`CODEX_EXECUTOR_EFFORT_POLICY` of 24.12, and the adapters and guides that apply them) is a reopening under
`MATERIAL_CAPABILITY_CHANGE`: the Codex host offers an executor-capable non-Sol model id while Claude Opus 5.5, until
this change the only implementation and repair lane, can be quota-blocked or unavailable, which stalled every stage
only it could run. It weakens no gate, budget, lifecycle or authority boundary and changes no audit lane. The change
that introduces it grants itself no exemption: its own acceptance is governed by the control plane accepted before it,
so Claude Opus 5.5 implements it and any repair of it, the GPT-6.1 Sol protected audit at `Ultra` accepts it, and no
Codex executor implements, repairs or accepts it. While that change is under acceptance audit, every auditor and the
ChatGPT controller apply this section and the host adapters as they stand on its base (accepted main), never the
candidate's own text — the executor adapter it carries is the object under audit, not the audit procedure. The Codex
executor fallback becomes routable only once that change is accepted by that audit, explicitly authorized by the human
on its exact head, merged by standard merge, post-merge verified, matched by the externally maintained ChatGPT Project
instruction, and fresh-chat accepted; its rules bind only stages that start after all of that and never apply
retroactively to an earlier lifecycle. From then on `SETUP_STATUS=CLOSED_FROZEN` holds again under the reopen rules
above — proven from live evidence, never written into a durable file.

`FINAL_CONTROL_PLANE_STABILIZATION_TRANSITION` — `CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1` (runtime
admission and literal effort of 24.12; Claude availability evidence, `ACTIVE_SOL_AUDITOR`, the removal of Sol-family
executor candidacy and the named successor of 24.3; audit admission, `INDEPENDENCE_ASSURANCE` and
`PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` of 24.4; `HANDOFF_OWNERSHIP` and approval sources of section 3 and 24.5; prompt
safety and handoff fields of 24.6; `EFFECTIVE_ROUTE_RECOVERY` and `SOL_ROUTE_STATE_RESOLUTION` of 24.7; execution
accounting, `OPERATIONAL_INTERRUPTION` and `ADMINISTRATIVE_CLOSURE` of 24.8; the hierarchy, flexibility and learning
rules of 24.13; this transition and `GPT62_SOL_SUCCESSOR_ACTIVATION`; the aligned sections 2, 4, 6, 8 and 10; and
the adapters and guides that apply them) is a reopening under `BROKEN_CONTINUITY` and `MATERIAL_CAPABILITY_CHANGE`.
Lifecycles reached states with no legal next stage: a failed required check blocked the only audit that could open
the repair, section 3 allowed repair for P1/P2 alone, writer and controller both owned terminal CI, and no rule
closed a candidate that could not proceed. The protected auditor's host does not expose execution identity, so
accepted-base 24.12 could not admit any Sol audit, and the base's prior-plane acceptance rule therefore could not
accept this change.
- Introducing authority: the introducing transition is governed by a narrowly scoped external human governance
  decision, carried in the lifecycle's `APPROVAL_SOURCE_PACKET` (24.5), which authorizes a bounded external transition
  policy in place of the accepted-base 24.12 runtime-admission and prior-plane acceptance provisions that block it,
  and after its terminal rejection by the separate bounded recovery decision below. Those decisions — never this
  text — are the authority; they are not compliance with the unchanged accepted-base rules, and the candidate
  authorizes nothing by asserting them.
- For the introducing lifecycle, accepted-base rules apply except that expressly authorized Sol audit-admission and
  corresponding prior-plane acceptance exception and the bounded terminal recovery below. The introducing writer is
  execution-proven (`PATH_A`). The incumbent GPT-6.1 Sol at literal `Ultra` performs the independent protected acceptance — never its proposed successor.
  `PATH_B` may be considered for that audit and its re-audit, with required thinking and every other admission
  condition mandatory. Acceptance requires terminal green exact-head CI and CodeQL; the candidate's own unmerged
  `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` cannot admit its own audit. Any repair requires a valid complete inventory and
  applicable separate authority; merge requires the human's separate exact-PR, exact-head standard-merge
  authorization. While it is under acceptance audit, auditors and the controller apply section 24 and the adapters as
  they stand on its base, modified only by those external decisions, never the candidate's own text.
- The exception is bound to this contract, its accepted base, this candidate lifecycle, the exact audit head and the
  applicable stage. It expires on adoption, terminal rejection, abandonment or revocation, and allows no recursive
  recovery, retrospective credit or additional model substitution. When no eligible independent acceptance route
  exists, the transition stops rather than asserting liveness.
- Bounded terminal recovery (`PR455_BOUNDED_TERMINAL_RECOVERY_V1`): the introducing lifecycle (PR #455) ended in a
  valid final `REJECT/FREEZE` under the accepted-base 24.8 lifecycle after five specialist executions, with its
  ordinary consolidated repair and procedural replacement consumed, the exception above expired, and
  `P2-GOV-SOL-ACTIVATION-STATE-RECOVERY-AMBIGUITY` remaining. A new, direct and separate human decision (2026-11-28,
  bound to that exact rejected head; not a recursion of the expired exception) authorizes for this candidate only, in
  place of the accepted-base terminal-mutation, execution-budget and subsequent-acceptance limits: one recovery repair
  of that remaining P2 and its direct dependencies on the same branch, with its validation, one commit and a normal
  push; then, on terminal green exact-head CI and CodeQL, one fresh independent whole-contract protected acceptance
  audit by the incumbent `gpt-6.1-sol` at literal `Ultra`, which may be admitted under the bounded human-attested
  selection conditions the introducing decision defined (restated by 24.12 `PATH_B`) when actual identity cannot be
  proven, with required thinking, independence, exact head and complete blocker collection kept. It allows at most two
  additional substantive executions, counted separately from the preserved normal history (recovery 1/2 and 2/2, at
  most seven in total). The five-execution history, the final rejection, every finding and every blocker identity stay
  unchanged and are never reset or transferred. A remaining material P1/P2, or an invalid or incomplete recovery
  acceptance audit, freezes the candidate again, with no replacement audit and no further recovery. The decision grants
  no replacement, recursive recovery, repair loop, scope expansion, platform-safeguard bypass, product change,
  ready-for-review or merge authority. It expires on adoption, a new terminal rejection, abandonment, revocation or
  exhaustion of its scope, creates no ordinary 24.8 path and no default or candidate-controlled recovery, and leaves the
  2 / 4 / hard-5 lifecycle the default for every other lifecycle.
- The amendment's rules become available only after independent acceptance, terminal required CI and CodeQL on the
  accepted head, the human's exact-head merge authorization, the standard merge, remote post-merge verification
  (24.5), synchronization of the external ChatGPT Project Instructions to the accepted conditional policy (which
  activates no unqualified model), and verification of that policy from a fresh controller context. They bind only
  stages and lifecycles that start afterwards and never apply retroactively: no earlier candidate is reopened,
  relabelled, repaired, re-audited or re-budgeted under them, and every historical count, finding, blocker identity
  and consumed execution is preserved. The new 24.3 gate A applies after adoption only. Later recoveries use the
  adopted bounded operational policies; a permanent capability change outside them needs its own separately
  authorized prospective decision, never a broad discretionary bypass.

`GPT62_SOL_SUCCESSOR_ACTIVATION` — the one named conditional successor activation this amendment defines. It needs no
further governance amendment when its predicates are met; any unrelated future model promotion needs its own
independent prospective adoption. The sequence, each step on attributable evidence:
1. independent acceptance and merge of this amendment under its introducing transition (above);
2. remote post-merge verification;
3. synchronization of the external Project Instructions to the accepted conditional policy, naming the route state
   `PRE_ACTIVATION`;
4. verification of that policy from a fresh controller context, whose accepted handoff records the initial
   `SOL_ROUTE_STATE=PRE_ACTIVATION` with that verification as its origin (24.7);
5. a controller-authorized bounded GPT-6.2 Sol qualification at literal `Ultra` under the adopted runtime policy;
6. independent controller adjudication of the qualification evidence;
7. at a proven `QUIESCENT_ACTIVATION_BOUNDARY` (below) and when every other activation condition below holds, an
   explicit named prospective activation decision, recorded at once in the controller's accepted handoff with the route state
   `ACTIVATION_STATE_UNKNOWN` (`PUBLICATION_INCOMPLETE`);
8. publication: the complete activation record enters the accepted handoff chain, and the external Project
   Instructions are synchronized to name `POST_ACTIVATION` and identify that record;
9. a fresh controller context resolves `POST_ACTIVATION_VERIFIED` (24.7) from those published sources alone and records
   that verification; the record of step 9 is the effective future-stage boundary, from which newly dispatched
   candidate stages pass `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) with `gpt-6.2-sol` as the auditor.

- Activation status: until step 7 the activation is at most proposed and changes no route state (a complete valid
  qualification alone dispatches nothing to `gpt-6.2-sol`); from step 7 until step 9 is recorded it is incomplete and
  no new candidate specialist stage of any lane begins (24.7, `PUBLICATION_INCOMPLETE`), while the controller's
  publication, synchronization and verification operations of steps 8 and 9 proceed; after step 9 it is effective for
  candidate stages dispatched from then on. No step needs a further governance amendment or an already-activated
  GPT-6.2 Sol, no step depends on a later one, and step 9 establishes the effective state without presupposing it.
- `QUIESCENT_ACTIVATION_BOUNDARY` — the controller begins the step-7 decision and its publication only when it has
  proven all of the following on attributable evidence: steps 1–4 are complete (the policy is canonically adopted and
  its Project Instructions are synchronized and fresh-context verified); steps 5–6 are complete (the qualification is
  complete and independently adjudicated) and every activation condition below other than the step-7 decision itself
  holds; its current route-state
  evidence is `PRE_ACTIVATION_VERIFIED` (24.7); live GitHub evidence shows no open candidate PR; and its
  execution-ownership record (24.5) shows no active candidate implementation, repair, audit or re-audit execution —
  every dispatched execution has ended and none may still resume. Zero open PRs alone never proves quiescence, because
  a stage can run before its PR exists. The controller dispatches no candidate stage between that proof and the step-7
  record; a dispatch in between voids the proof. The boundary never changes the model of a stage already started.
- Qualification: frozen, read-only, representative examples outside any candidate lifecycle, including at least one
  whole-contract review, known material-defect detection, negative controls and false-positive adjudication, within a
  task-specific evaluation boundary against a source-grounded controller reference inventory withheld from the model.
  It depends on no already-activated GPT-6.2 Sol and on no premature freeze. Earlier incomplete qualification
  attempts supply no credit. Under `PATH_B` it evaluates the attributable selected route and the observed review
  performance, never proven backend identity or intrinsic superiority; comparable lifecycle usage and completion
  evidence are used where available and missing optional usage stays `UNKNOWN`. A platform interruption follows
  24.8 `OPERATIONAL_INTERRUPTION`; there is no unbounded evaluation loop.
- Activation requires all of: this adopted canonical successor policy; a complete attributable qualification; no
  unresolved material qualification defect; independently adjudicated material detection and false positives;
  runtime admission, positive thinking, host capability and supported literal `Ultra`; the explicit prospective
  controller activation decision; and the existing human successor authorization (the human governance decision that
  approved this successor's qualification and prospective adoption).
- The activation record binds the accepted policy revision, the exact model id and role, the qualification evidence
  and its independent adjudication, the existing human successor authorization, the explicit prospective controller
  activation decision, the effective future-stage boundary (step 9), the pre-activation record it supersedes and its
  attributable continuity source (the accepted handoff that carries it). It is preserved through the accepted
  controller handoff and continuity mechanisms (24.7), accessible to fresh controllers and agents — no new registry
  and no undocumented mutable local flag. It never applies to a stage already started.
- After the effective activation `gpt-6.2-sol` is the primary and exclusive protected auditor (`ACTIVE_SOL_AUDITOR`,
  24.3) and `gpt-6.1-sol` is historical for the active route, never an automatic fallback. When qualification fails,
  stops or stays incomplete, no route state changes: the incumbent stays eligible only while
  `PRE_ACTIVATION_VERIFIED` holds, and the requested upgrade is reported incomplete. After adoption the route state is
  resolved only under 24.7 `SOL_ROUTE_STATE_RESOLUTION`.

`STABILIZATION_ADOPTION_STATUS` — human decision, construction, independent acceptance, CI, merge authorization,
merge, remote verification, Project Instructions synchronization, fresh-context acceptance, qualification and
successor activation are separate facts, never collapsed into one acceptance claim. The general operational policy
is used only after canonical adoption. Core setup status and the requested successor-upgrade status are recorded
separately: product work under the incumbent auditor is possible once its actual canonical prerequisites hold, and
the full requested stabilization is never reported finished while a material applicable adoption requirement
remains. The Project Instructions name the effective route state (`PRE_ACTIVATION` from adoption, `POST_ACTIVATION`
from the activation publication) and identify its accepted record; they apply the policy and grant no activation
authority (24.7). After activation, the controller verifies that the external instructions and fresh-context routing
apply the effective accepted role. The final Project Instructions are complete and at most 8,000 characters including
spaces and line breaks, checked computationally by the controller, and carry no volatile PR, SHA, quota or transient
blocker state; they preserve the controller responsibilities, the exact authority hierarchy, independent
verification, evidence discipline, routing, recovery, lifecycle and product safety. `CLOSED_FROZEN` is derived from
live accepted evidence and never asserted by a candidate; the default next action then returns to `PRODUCT_DEFAULT`.

---

*v4.1 (2026-06-15): rewrote the model-role model to the current three-role protocol — Claude =
implementation/repair/closeout executor, Codex = asynchronous adversarial P1/P2 reviewer, ChatGPT = live
GitHub controller. Preserved the durable digest-boundary rule, validation policy (`run_full_tests_logged.ps1`),
and state-claim policy. Companion prompt lanes remain in `docs/crypto_core/agent_prompts/token_efficiency_v2.md`.*

*v4.2 (2026-06-21): converged agent-workflow setup after PR #288 merged. Added Codex Pursue Goal (§2a,
scoped to mechanical GitHub/CI loops) and GitHub-connector roles to §2; CI-not-registered diagnosis +
single-authorized-retrigger, branch-naming reconciliation (`feature/*`, `chore/*`; `product/*` superseded),
and setup-PR-separation hard rules (§3); the controlled self-improvement loop (§17) + lessons ledger
(`docs/crypto_core/agent_lessons.md`); and doctrine precedence / legacy-surface override (§18). Companion
setup changes (this PR, docs/config only): neutralized `.vscode/mcp.json` (no servers), added
`.vscode/extensions.json`, made `.cursor/rules/prdv3-constitution.mdc` historical/non-applying, and added the
read-only `scripts/crypto_core/audit_agent_setup.ps1`. No product code touched.*

*v4.3 (2026-06-21): added the Deep Research & GitHub Connector protocol — a Deep Research role row in §2,
a new §19 summary, and the full companion `docs/crypto_core/deep_research_protocol.md` (role, combined
repo+external review with the `REPO_EVIDENCE`/`EXTERNAL_EVIDENCE`/`INFERENCE`/`UNKNOWN` separation,
routing, triggers, output contract, and misuse prevention). Deep Research is **strictly read-only /
advisory** — never an executor lane, never merge authority, never a safety-gate waiver; it may recommend
a mutation task but never executes one (the controller routes authorized mutations to Claude/`gh`, the
GitHub connector, or Codex). Docs/config only; no product code touched.*

*v4.4 (2026-07-04; HISTORICAL / SUPERSEDED for active model routing): added §20 Multi-Model Routing Doctrine (Fable 5 era) — Fable 5 as the premium
high-reasoning lane (with explicit non-use cases), Opus 4.8 as implementation/repair/fallback, Fast
Auto/Sonnet as the mechanical lane, Codex/connector/Deep Research roles restated, the Claude/Codex setup
auto-use doctrine (`AUTO_SETUP_LOADING_PROOF: PARTIAL`), the lane-annotated PR lifecycle with the
GitHub-connector final gate, current next-slice routing (`PaperStage4ComparisonEvidence` → Fable 5 design
first; Decimal Sharpe-retention recompute; `PaperStage4CompletionDecision` after; operational-day gate
deferred), and six future prompt templates. Updated the §2 Claude role row and routing summary to the
Fable 5 era. §20 supersedes the consult-only framing of `LANE:FABLE-ARCH` (the lane file's token-discipline
spirit carries over unchanged). No safety gate weakened; docs only; no product code touched.*

*v4.5 (2026-07-10): synchronized active GPT-5.6 Sol/Terra/Luna + Claude Opus 4.8 routing. Added common T0-T4 plus XR taxonomy, actual-model/fallback fields, fresh-context independent audit rule, bounded Pursue Goal, emergency/stale-metadata sublanes, post-#328 state, and active prompt policy. Sections 20-21 and Fable ownership remain historical. Docs/setup only; no product code touched.*

*v5.0 (2026-07-10): one-time final Agent OS migration (executed by Claude Fable 5 as migration-only agent).
Added section 24 `CRYPTO_CORE_AGENT_OS_V1`: final durable model set (ChatGPT GPT-5.6 Thinking controller +
GitHub connector + Deep Research, Claude Opus 4.8, runtime-proven Claude Sonnet 5, Codex Sol/Terra/Luna,
Copilot Pro local Agent as execution host), identity rules, `CRYPTO_CORE_DOMAIN_OPERATING_PROFILE`,
model-neutral T0-T4 taxonomy labels, optimal routing matrix, audit Class A/B/C,
`CONTROLLER_ACCEPTED_STATE` + conflict precedence, `AGENT_OS_HANDOFF_V1` + role packets,
`SETUP_LOAD_CONTRACT_V1`, `LOW_PROMPT_MAXIMUM_WORK_POLICY`, Deep Research OS (four XR submodes,
event-triggered checkpoints), and post-#330 state pins. Fable 5 removed from all active routing, prompts,
fallbacks, and roadmaps at that date (historical/archival references only; superseded by v5.1's conditional
reintroduction). Section 23 marked superseded. Docs/setup only; no product code touched; no gate weakened.*

*v5.1 (2026-07-10): Fable 5 premium-surge calibration (same PR, same branch; runtime availability
re-proven). Reintroduced Claude Fable 5 as an ACTIVE but CONDITIONAL lane: `FABLE5_PREMIUM_SURGE_LANE`
(three mutually exclusive modes — SURGE_IMPLEMENTER T3, CROSS_CONTRACT_CHALLENGE T4 read-only,
FULL_REPO_AUDIT rare read-only), `FABLE5_JUSTIFICATION_GATE` (mandatory pre-spend justification + fallback
declaration), and `MODEL_EXPECTED_VALUE_PER_TOKEN_POLICY` (evidence-based model selection; measured harness
cost, never hard-coded price rankings). Calibrated from repo evidence (PR #315-#318, #330-#331, 2026-07-10
full-repo audit). No dependency, no fixed expiry, runtime proof + gate required per prompt; Opus 4.8 stays
default heavy executor; Sol Class-C audit untouched and never replaceable by Fable; chain updated with
MODEL_SELECTION_WITH_TOKEN_GATE and FABLE_SECOND_OPINION_IF_JUSTIFIED. Docs/setup only; no gate weakened.*

*v5.2 (2026-07-20): Fable retirement + controller read-only-first expansion. Claude Fable 5 moved to
`INACTIVE_EXPIRED_RETIRED` and removed from every ACTIVE surface — the active set is now exactly eight lanes
(ChatGPT GPT-5.6 Thinking, GitHub connector, Deep Research, Claude Opus 4.8, Claude Sonnet 5, Codex Sol/Terra/
Luna); the `FABLE5_PREMIUM_SURGE_LANE`, its three modes, `FABLE5_JUSTIFICATION_GATE`, the
`FABLE_SECOND_OPINION_IF_JUSTIFIED` chain step, and Fable session/handoff fields are retired (§24.1, §24.3,
§24.5, §24.7, §24.8, §24.10). Former Fable responsibilities redistributed: SURGE_IMPLEMENTER → Opus 4.8
(bounded T2 → Sonnet 5/Terra); CROSS_CONTRACT_CHALLENGE → Sol (Class C) / ChatGPT controller (non-Class-C
read-only) with Terra only when evidence requires; FULL_REPO_AUDIT → ChatGPT + connector rare read-only
milestone audit. Introduced `CONTROLLER_READONLY_FIRST_POLICY` (§24.10) — ChatGPT is the default
connector-backed read-only-first controller/auditor for non-Class-C work, with preserved boundaries (never
replaces local tests, memory-as-state, product implementation, Class-C Sol, unauthorized GitHub mutation, or
merge/readiness/live/capital authority). Class B restated as controller-first (Terra conditional); Class C /
mandatory fresh Sol audit unchanged; Opus default-heavy, Sonnet/Terra/Luna preserved; Copilot stays
`INACTIVE_UNAVAILABLE`. Replaced the hardcoded current-state pins in §24.11 with `LIVE_STATE_POLICY` (live
GitHub/terminal state re-proven per task; no durable SHA/PR pins; dated history stays in changelog only).
Historical Fable material (sections 20-23, `fable_exit_contract_index.md`, dated changelog) preserved as
HISTORICAL/SUPERSEDED/ARCHIVAL. Docs/setup only; no product code touched; no safety gate weakened.*

*v5.3 (2026-07-25): Claude Opus 5 Agent OS migration. Claude Opus 4.8 replaced by **Claude Opus 5**
(`claude-opus-5`) in every ACTIVE routing surface and marked `SUPERSEDED_BY_OPUS_5`; dated Opus 4.8
execution records, archived prompts, design docs and changelog entries are preserved untouched as
HISTORICAL evidence. The active set stays exactly eight lanes and Copilot stays `INACTIVE_UNAVAILABLE`;
Fable stays `INACTIVE_EXPIRED_RETIRED` with no routing change; Codex Sol/Terra/Luna doctrine, audit classes
A/B/C, the Class-C requirement, the connector gate and explicit human merge authorization are unchanged.
§24.3 is now the single `AUTHORITATIVE_ROUTING_MATRIX` — every other active surface references it instead of
restating it — and subdivides the Claude heavy class into T3A complex implementation (xhigh default), T3B
capability-critical (max, explicit narrow triggers), T3C review (medium focused / high broad / xhigh
multi-trust-boundary), T3D architecture and next-slice (high, xhigh when slices interact), and T3E complex
prompt architecture (high, xhigh on synthesis); Sonnet 5 is restated as the DEFAULT Claude lane for T0/T1
(low) and T2 (medium) with explicit escalation triggers. Added `CLAUDE_EXACT_MODEL_ID_RULE` (§24.1: exact
model id, session-level model AND effort proof, aliases insufficient, recorded human waiver never restated
as the requested value) and §24.12 `CLAUDE_MODEL_EFFORT_ARCHITECTURE_V1` (effort ladder low→max with
anti-`max` economics, adaptive-thinking-always-on rule, an ordered deterministic routing function with
fail-closed and mandatory de-escalation behavior, context-budget classes with progressive disclosure,
subagent policy default 0 / max 2 read-only, verification calibration that keeps deterministic gates and
deletes generic re-verification loops, behavior calibration for scope/decision-commitment/narration/
self-correction/review-independence, Sonnet prompt shape, and `ULTRACODE_POLICY` classifying `ultracode` as
a non-default orchestration mode, never an effort level). Added the durable
`docs/crypto_core/agent_prompts/opus5_prompting_playbook.md` (effort-selection guide, user prompting guide,
eleven reusable templates, and the `PROMPT_COMPILER_CONTRACT_V1` that emits exactly one best prompt).
Label reconciliation is explicit: unsuffixed "T3" means T3A, "external facts" means `XR`, "controller and
human authority" means `CONTROLLER_CONNECTOR_GATE`; the numbered `T4` stays
`CROSS_CONTRACT_DESIGN_OR_AUDIT` so Codex doctrine is not renumbered. Docs/setup only; one assertion string
updated in the read-only advisory `scripts/crypto_core/audit_agent_setup.ps1` so its expected-lane check
tracks the renamed lane; no product code, tests, dependencies or CI workflows touched; no readiness or
connector transition; no safety gate weakened.
Same-PR controller repair (2026-07-25): the section 24.12 routing function was rewritten after a controller
audit found four deterministic contradictions against the 24.3 matrix — T0 shadowed by the generic
read-only rule, an explicitly authorized merge closeout falling through to T2 because it is a mutation, a
bare `prior_audit_failure` escalating every post-audit repair to `max`, and bounded two-file
protocol-semantic work becoming `UNRESOLVED` because complexity was gated on file count. The function now
orders specific rules before generic ones, adds an explicit Class-C rule so Codex Sol work is never absorbed
by a Claude lane, requires a NAMED capability-critical trigger for T3B, proves T3A complexity by evidence
rather than file count, and keeps an authorized mechanically bounded merge in T1. Sixteen deterministic
routing cases pass. Codex Sol/Terra/Luna lanes, the Class-C requirement, T4, the XR boundary, controller and
human merge authority are all unchanged, and no temporary model-availability state is persisted.
Second same-PR controller repair (2026-07-25): a further exact-head audit found that the generic T3B
capability-critical rule preceded the intent-specific T3C/T3D/T3E rules and carried no intent guard, so a
read-only cryptographic review, a readiness/provenance architecture decision and a capability-critical
prompt design were all consumed by T3B/`max` — executed against the previous function, all four reported
scenarios misrouted, which also made the documented T3E `max` branch unreachable. Routing is now
INTENT-FIRST: an explicit `TASK_INTENT` field (`STATUS`, `CLOSEOUT`, `BOUNDED_READ`, `IMPLEMENTATION`,
`REPAIR`, `REVIEW`, `ARCHITECTURE`, `PROMPT_ARCHITECTURE`, `CLASS_C_CROSS_CONTRACT`, `EXTERNAL_RESEARCH`)
selects the family before any risk flag is read; risk and complexity now choose only the effort inside that
family; T3B requires mutation plus IMPLEMENTATION/REPAIR intent and explicitly cannot accept review,
architecture or prompt-architecture work; T3C reaches `xhigh`, T3D `max` and T3E `max` inside their own
families; and conflicting families without an explicit `TASK_INTENT` fail closed to `UNRESOLVED` rather
than to T3B. Twenty-five deterministic routing cases pass. Codex Sol/Terra/Luna, Class C, T4, XR,
controller and human merge authority remain unchanged; no temporary model-availability state is persisted.
Third same-PR controller repair (2026-07-25, T2 bounded doctrine alignment): fixed three residual textual
contradictions left over from the intent-first rewrite. (1) The playbook's top-level T3B trigger inventory
still listed architecture-family concepts (Agent OS architecture, model-routing migration, several
plausible architectures with materially different safety outcomes) even though the function itself had
already scoped T3B to implementation/repair only; the inventory is now implementation/repair-scoped and
states explicitly that those three concepts route to T3D or T3E, never T3B, unless the actual authorized
task is an implementation/repair mutation that also fires a named T3B trigger. (2) The prompt-compiler's
`max`-effort rule required a T3B trigger for every `max` selection, which would have forced a `max`-effort
T3D or T3E task to be misdescribed as T3B; it now requires a family-specific named trigger (T3B
implementation/repair, T3D architecture, T3E prompt-architecture) and states that `TASK_INTENT` fixes the
family before this rule runs. (3) The 24.3 matrix's T0 row still listed "authorized merge mechanics,
postverify" in its Use column, overlapping T1's governed-closeout family; T0 is now STATUS-only (git/gh
state, CI polling, PR metadata, thread status, open-PR counts, clean-tree checks, status reporting) and T1
is stated as the sole owner of governed closeout including postverify. Template 3.1 and the T3B/T3D/T3E
templates were reworded to match. Twenty-nine deterministic routing cases pass, including four new cases
proving an Agent-OS architecture decision stays T3D/max, a model-routing prompt stays T3E/max, a named
capability-critical implementation reaches T3B/max, and an authorized merge stays T1/low with no T0 overlap.
No routing architecture, task-intent family or Codex doctrine changed; docs only, two files.*

*v6.0 (2026-09-14): `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` — a controller-authorized architecture rescue
built directly from accepted main. It is not a repair of the closed, unmerged PR #383 or PR #384 candidates:
their repository-wide host-discovery and filesystem-totality mechanisms were never merged and are not adopted;
their lesson is not to make unnecessary global claims. Section 24 now holds a small operational kernel in place
of the v1 lane set, taxonomy and routing function: crypto_core-only scope and ChatGPT controller authority;
the active model/tool council (ChatGPT controller, Claude Opus 5, Codex GPT-5.6 Sol as engineering accelerator
and ordinary independent reviewer, GPT-6 Astra as the sole protected T4 terminal auditor, ChatGPT Work, Deep
Research), with Claude Sonnet 5 and Codex Terra/Luna moved to `NOT_IN_ACTIVE_COUNCIL`; literal host effort
labels; `PR_SIZING_AUTHORITY=SEMANTIC_CLOSURE_ONLY` with `LARGEST_SAFE_SEMANTIC_CLOSURE`; the ~3 / hard-5
meaningful-prompt budget; complete blocker collection; one consolidated repair; one whole-contract re-audit;
`FIXED_POINT_STOP`; `ROOT_CAUSE_ESCAPE`; blocker identity across renames; the serious prompt compiler; the
runtime-proof block; fresh-chat bootstrap with live-state precedence and the new
`docs/crypto_core/continuity/CONTINUITY_INDEX.md`; `CONTROL_PLANE_CLAIM_MINIMIZATION` with explicit non-claims;
Copilot `INACTIVE_UNAVAILABLE` with activation as a material capability change; `SETUP_FREEZE`; and the product
default. Sections 1-19 were aligned (role table, lifecycle, repair loop, PR sizing, precedence) and section 22
is labelled historical; `AGENTS.md`, `CLAUDE.md`, both skills, the model prompting guide and the Opus 5
playbook were rewritten to apply the kernel. Docs/setup only: no product code, tests, scripts, workflows, hooks,
dependencies or executable validators touched; no safety gate weakened.*

*v6.0 same-PR consolidated repair (2026-09-14): the one consolidated repair of this setup PR closed three
blockers as one operational-governance closure. (1) Bounded specialist prompt accounting: `MEANINGFUL_PROMPT`
now counts only specialist executions (implementation, independent audit, repair, whole-contract re-audit,
protected terminal audit). Controller governance - state proof, CI reads, evidence adjudication,
merge-readiness, the authorization request, merge, post-merge verification, fresh-chat acceptance - sits outside
the budget and may not hide specialist work, so a repaired protected candidate completes at five specialist
prompts with no sixth; verdicts bind the exact head. (2) Fail-closed runtime proof: `MODEL_ACTUAL` and required
`THINKING_ACTUAL` must be positively proven on execution evidence and `UNKNOWN` stops; only effort telemetry may
stay `UNKNOWN`. (3) Independent-audit availability resilience: Codex GPT-5.6 Sol stays the PRIMARY ordinary
independent auditor. The ChatGPT controller is a narrow `ORDINARY_INDEPENDENT_AUDIT_FALLBACK` only when Sol is
unavailable, quota-blocked or stopped by runtime proof before substantive audit, the reason is recorded, and the
controller neither implemented nor repaired the candidate. The fallback never satisfies protected T4, and GPT-6
Astra exclusivity is unchanged. Docs/setup only; no scripts, tests, workflows, hooks, validators or dependencies
touched.*

*v6.0 final known-blocker closeout (2026-09-14): closed `ORDINARY_AUDIT_SOL_AUTHORED_DEADLOCK`. Section 24.4
now decides independence eligibility before operational availability: Codex GPT-5.6 Sol audits only a
candidate it neither implemented nor repaired, and only when available and runtime-proven; a Sol-authored
candidate goes to the ChatGPT controller fallback; a ChatGPT- or ChatGPT Work-authored candidate goes to Sol;
with no independent eligible reviewer the gate stops with proof. Docs only.*

*v6.1 (2026-09-15): `ASTRA_UNIFIED_AUDIT_CONTROL_PLANE_V1` — a bounded control-plane convergence justified by a
material routing capability change (GPT-6 Astra as the preferred frontier audit lane) and measured repeated-work
reduction (the ordinary audit → repair → re-audit → protected terminal audit chain reviewed protected heads twice).
GPT-6 Astra becomes the PRIMARY independent auditor (`ASTRA_UNIFIED_INDEPENDENT_AUDIT_V1`, default effort
`Ultra`), and one Astra audit satisfies the independent, complete-blocker, protected Class-C and terminal audits of
a protected candidate together. Codex GPT-5.6 Sol stays the repo-native engineering accelerator and becomes the
first `NON_PROTECTED_AUDIT_FALLBACK`, with the ChatGPT controller as the last resort; neither ever satisfies a
protected audit. Added `AUDIT_MATERIALITY_BOUNDARY_V1` and `FINITE_AUDIT_RULE`. The specialist-prompt target is 2
clean and 4 repaired, with the hard maximum 5 kept as an emergency ceiling and no prompt 6. One consolidated repair
and one whole-contract re-audit are unchanged; P3 never triggers `FIXED_POINT_STOP`; runtime proof, human exact-head
merge authority, CI gates and `ROOT_CAUSE_ESCAPE` are unchanged. Sections 2, 3, 4, 8, 10 and 19 were aligned. The
transition rule (24.14) keeps the introducing change governed by the previously accepted plane. Docs/setup only: no
product code, tests, scripts, workflows or dependencies touched.*

*v6.2 (2026-09-24): `CLAUDE_OPUS_5_5_CONTROL_PLANE_UPGRADE_V1` — a bounded `MATERIAL_CAPABILITY_CHANGE` that
replaces the ACTIVE Claude lane **Claude Opus 5** (`claude-opus-5`) with **Claude Opus 5.5**
(`claude-opus-5-5`, released 2026-09-22, supported in Claude Code) across every active surface: the section 2
role table, the 24.3 routing matrix, `ASTRA_T4_EXCLUSIVE`, `HOST_UI_LABELS_ARE_LITERAL`, the outside-council
list, 24.4, `AGENTS.md`, `CLAUDE.md`, the token-efficient-loop skill, the model prompting guide, the Opus
prompting playbook, both token-efficiency companions and the advisory setup audit script. Claude Opus 5 becomes
`SUPERSEDED_BY_OPUS_5_5` and is NOT an automatic fallback. The Claude role is unchanged — primary deep semantic
implementation and repair, the single consolidated repair, `ROOT_CAUSE_ESCAPE` implementation and the
repo-native work of that same task, with self-audit only — and it never becomes an independent or protected
auditor, controller, governance or merge authority. The effort policy is restated in current literal labels
(24.12 `CLAUDE_EFFORT_POLICY`): `xhigh` as the default heavy coding lane, `max` only on an explicitly named
capability-critical or hardest-correctness-critical trigger, and the retired Opus 5 literal `xhighultracode` is
never carried onto Opus 5.5; thinking is always enabled on Opus 5.5 and `THINKING_ACTUAL` is still proven from
runtime evidence. Unchanged: the domain operating profile, `CONTROLLER_READONLY_FIRST_POLICY`,
`ASTRA_UNIFIED_INDEPENDENT_AUDIT_V1` and sole protected Astra Class-C authority, `AUDIT_MATERIALITY_BOUNDARY_V1`,
`FINITE_AUDIT_RULE`, `COMPLETE_BLOCKER_COLLECTION`, PR sizing, the specialist prompt budget, one consolidated
repair, `FIXED_POINT_STOP`, `ROOT_CAUSE_ESCAPE`, human exact-head merge authorization, one open PR and one
writer, standard merge only, subagent limits, Deep Research triggers and every product, paper, live, capital and
security gate. The transition rule (24.14 `CLAUDE_LANE_UPGRADE_TRANSITION`) keeps this change governed by the
plane accepted before it: the superseded lane implements it, GPT-6 Astra audits it, and no model accepts its own
successor. Docs/setup only: no product code, tests, workflows or dependencies touched.*

*v6.3 (2026-10-02): `GPT61_SOL_UNIFIED_AUDIT_CONTROL_PLANE_V1` — a setup reopening under
`MATERIAL_CAPABILITY_CHANGE` (GPT-6.1 Sol, `gpt-6.1-sol`, as the independent and protected audit lane on the
ChatGPT Work/Codex host) and `MEASURED_REPEATED_WORK_REDUCTION` (audit allowance spent on status, polling,
rediscovery and duplicated re-verification). GPT-6.1 Sol replaces GPT-6 Astra as the PRIMARY independent auditor
and the sole protected T4 `CLASS_C_CROSS_CONTRACT` auditor (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1`,
`GPT61_SOL_T4_EXCLUSIVE`); GPT-6 Astra becomes `SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT` and Codex GPT-5.6 Sol
`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`, and neither is a fallback; the non-protected audit fallback is the
ChatGPT controller alone, and protected work waits on the frozen exact head when GPT-6.1 Sol cannot audit. GPT-6.1
Sol is an audit-only lane: repo-native engineering moves to the Claude task that needs it, and status and polling
to the controller. Independence is now also decided by executing model id, so a ChatGPT Work or Codex execution on
`gpt-6.1-sol` that implemented or repaired a candidate disqualifies GPT-6.1 Sol from auditing it. Added
`SOL_AUDIT_USAGE_EFFICIENCY_V1` (the controller's preflight packet, changed-files-outward read scope, evidence
reuse, and the delta-aware whole-contract re-audit), `PROMPT_COMPACTION_V1` and `COMPACT_AUDIT_HANDOFF` (24.6),
and the Sol effort (`Ultra`, mandatory for protected audits, which stop when the selector does not expose it),
`STANDARD` speed, subagent and usage-telemetry policies (24.12). No price, credit amount, quota size or prompt
count is doctrine. Unchanged: `COMPLETE_BLOCKER_COLLECTION`, `AUDIT_MATERIALITY_BOUNDARY_V1`, `FINITE_AUDIT_RULE`,
the whole-contract audit and re-audit, the protected T4 requirement, exact-head binding, runtime identity and
thinking proof, one consolidated repair, `FIXED_POINT_STOP`, the 2 / 4 / hard-5 specialist budget, one open PR,
terminal CI, explicit human exact-head merge authority, standard merge, post-merge verification and every paper,
live, capital and security boundary. The completed Claude and Astra transition rules are labelled HISTORICAL. The
transition rule (24.14 `GPT61_SOL_AUDIT_TRANSITION`) keeps this change governed by the plane accepted before it:
its acceptance audit is the final legacy GPT-6 Astra audit, and GPT-6.1 Sol becomes active only after that
acceptance, human exact-head authorization, merge, post-merge verification, the external ChatGPT Project
instruction update and fresh-chat acceptance. Docs/setup only: no product code, tests, scripts, workflows or
dependencies touched.*

*v6.3 same-PR consolidated repair (2026-10-02): the one consolidated repair closed the two P2 blockers of the final
legacy GPT-6 Astra audit by one root cause — efficiency rules may optimize within canonical contracts, never
reorder, replace or broaden them. (1) `PROMPT_COMPACTION_REQUIRED_FIELD_ORDER_CONFLICT`: `PROMPT_COMPACTION_V1`
no longer places dynamic state in a late suffix; the twelve `SERIOUS_PROMPT_COMPILER` fields keep their canonical
order, required dynamic values stay inside their own fields (`STATE_PIN`, `MODEL_RUNTIME_PROOF`,
`BLOCKER_INVENTORY`), the Sol preflight packet travels inside those fields, and cache friendliness comes from
stable doctrine and template references only. The prompting-guide skeletons and the Opus repair template now
follow the canonical field order. (2) `PROTECTED_ULTRA_STOP_LEAKS_TO_NONPROTECTED_AUDIT`: the stop on an unexposed
`Ultra` applies to protected audits only; a non-protected Sol audit keeps `Ultra` as its default and otherwise
uses the available literal label the controller supplies, while identity, thinking and prohibited-fallback stops
are unchanged. The speed and usage telemetry rules are unchanged, and no gate, lane or lifecycle rule changed.
Docs/setup only.*

*v6.4 (2026-11-18): `CODEX_EXECUTOR_QUOTA_FALLBACK_V1` — a setup reopening under `MATERIAL_CAPABILITY_CHANGE`: the
Codex host offers an executor-capable non-Sol model id while Claude Opus 5.5, until then the only implementation and
repair lane, can be quota-blocked or unavailable, which stalled every lifecycle stage only it could run. Section 24.3
adds a conditional Codex executor lane for one whole implementation stage or the one consolidated repair stage, routed
only by an explicit controller selection when seven activation gates hold: fresh Claude quota-block or unavailability
evidence for that stage, the controller's recorded selection, an adopted id, fresh host-capability evidence, positive
runtime identity and thinking proof, a whole-stage executor, and a preserved independent GPT-6.1 Sol audit. It keeps
`HOST_CAPABILITY_EVIDENCE`, `EXECUTION_IDENTITY_EVIDENCE` and `CONTROLLER_AUTHORIZATION` apart. The one adopted id is
`gpt-6.2-astra` (GPT-6.2 Astra), adopted on host-capability evidence observed on 2026-11-18: the Codex host's model
catalog listed it with code-edit and shell tools and the effort levels `low`, `medium`, `high`, `xhigh`, `max` and
`ultra`, while the ChatGPT Work host's catalog cached on 2026-11-07 did not list it. No execution-identity evidence
for it existed at adoption, so every stage proves identity at runtime. No lower-cost executor is adopted, and no
Sol-family id is ever a Codex executor. The executing provider changes only at a stage boundary; an executor stage
takes the replaced Claude stage's slot inside the unchanged 2 / 4 / hard-5 budget; `INTERRUPTED_STAGE` sends an
interrupted stage to controller adjudication under unchanged 24.8 rules, never to a silent restart. Section 24.4
counts every executing model id as an implementer of the candidate; 24.6 adds the executor route to the handoff; 24.7
names the executor adapter; 24.8 states that a change of executor never resets the count; 24.12 adds
`CODEX_EXECUTOR_EFFORT_POLICY` (`xhigh`, `max` only on a named trigger, never `ultra`, which the host describes as
automatic task delegation; `STANDARD` speed; subagents 0; host approval layers are never authorization); 24.14 adds
`CODEX_EXECUTOR_FALLBACK_TRANSITION`. Sections 2, 5, 8 and 18 were aligned. The new adapter
`.codex/skills/crypto-core-executor-fallback/SKILL.md` applies the lane; the GPT-6.1 Sol adapter stays audit-only and
sends executor sessions to it. Unchanged: the Claude lane and its effort policy, the GPT-6.1 Sol audit lane and its
exclusive protected Class-C authority at `Ultra`, `NON_PROTECTED_AUDIT_FALLBACK`, `COMPLETE_BLOCKER_COLLECTION`,
`AUDIT_MATERIALITY_BOUNDARY_V1`, one consolidated repair, `FIXED_POINT_STOP`, `ROOT_CAUSE_ESCAPE`, one writer and one
open PR, exact-head CI, the human's exact-head merge authority, standard merge, post-merge verification and every
paper, live, capital and security boundary. Its own acceptance follows the plane before it: Claude Opus 5.5
implemented it, the GPT-6.1 Sol protected audit accepts it, and it routes nothing before the full transition sequence.
Docs/setup only: no product code, tests, scripts, workflows or dependencies touched.*

*v6.5 (2026-11-27): `CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1` — a prospective reopening under
`BROKEN_CONTINUITY` and `MATERIAL_CAPABILITY_CHANGE`, built from accepted main under a controller `ROOT_CAUSE_ESCAPE`
architecture decision. It is not a revival of the closed, unmerged PR #454 candidate (which inherited the PR #453
`GOVERNANCE_DEADLOCK`); both keep their histories, findings, blocker identities and consumed counts, and neither lends
authority. Blockers closed by root cause: `GOV-RUNTIME-IDENTITY-PROVENANCE` (24.12 now has one admission policy with
`PATH_A` execution-proven and `PATH_B` human-attested audit selection for authorized Sol audit and qualification
stages only, with the residual assurance limitation recorded in 24.4 `INDEPENDENCE_ASSURANCE`);
`PROSPECTIVE_ACCEPTANCE_AUTHORITY` (24.14 `FINAL_CONTROL_PLANE_STABILIZATION_TRANSITION` names the external human
decision as the bounded introducing authority, accepted by the incumbent GPT-6.1 Sol at `Ultra`);
`P2-GOV-CI-ONLY-REPAIR-AUTHORITY-CONFLICT` (section 3 now permits the repair for P1/P2 or a confirmed
`CI_GATE_BLOCKER`); `GOV-PRE-AUDIT-CI-DEADLOCK` (24.4 `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1`: four failure classes, ten
eligibility conditions, the whole-contract `REPAIR_ONLY` first audit, changed-check-state rules, and the 24.8 repair
opener and green-CI re-audit gate); `GOV-CI-HANDOFF-OWNERSHIP` (section 3 and 24.5 `HANDOFF_OWNERSHIP`); and
`GOV-ADMINISTRATIVE-CLOSURE-STATE` (24.8 `ADMINISTRATIVE_CLOSURE`). Also added: the human-statement gate A for Claude
availability (24.3); `ACTIVE_SOL_AUDITOR` with the named conditional `GPT62_SOL_SUCCESSOR_ACTIVATION` (24.3, 24.14)
and the removal of GPT-6.2 Sol executor candidacy; `HOST_SENSITIVE_EFFORT_POLICY` with native literals and no
cross-host equivalence claims (24.12); execution accounting, `CONTINUATION_BUDGET_CHECK` and
`OPERATIONAL_INTERRUPTION` (24.8); `CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1` (24.6); `EFFECTIVE_ROUTE_RECOVERY` (24.7);
and `POLICY_HIERARCHY`, `OPERATIONAL_FLEXIBILITY` and `PERFORMANCE_AND_LEARNING` (24.13). The one consolidated repair
after the independent replacement audit closes by root cause `P2-GOV-EXECUTOR-EFFORT-WAIVER-AUTHORITY-CONFLICT` (24.12
`EFFORT_MISMATCH_WAIVER` is the single effort-waiver rule that `HOST_SENSITIVE_EFFORT_POLICY`,
`CODEX_EXECUTOR_EFFORT_POLICY` and every adapter reference) and `P2-GOV-SOL-ACTIVATION-STATE-RECOVERY-AMBIGUITY` (24.7
`SOL_ROUTE_STATE_RESOLUTION`: three route states from positive current evidence, currentness, supersession and
bounded recovery through the accepted handoff chain and the Project Instructions; the 24.14 activation publication
boundary; `CONTINUITY_INDEX.md` separates repository state from external governance decisions). Historical findings
`CI-CODEQL-665`, `CODEQL-666`, `OWN-HISTORY-C2-BOOST`, `OWN-HISTORY-FA4-COVERAGE-RESTART` and
`SETUP-INJECTED-CLAUDE-DRIFT` are preserved and not claimed fixed by this governance change. Unchanged: every
product, paper, PIT, live, capital and security boundary; one writer; one open PR; the 2 / 4 / hard-5 budget; one
consolidated repair; `FIXED_POINT_STOP`; exact-head CI; independent protected audit at `Ultra`; and the human's
exact-head merge authority. Docs/setup only: no product code, tests, scripts, workflows, hooks, validators, schemas or
dependencies touched.*

*v6.5 bounded terminal recovery (2026-11-28): the final whole-contract re-audit of the consolidated repair returned a
valid `REJECT/FREEZE` with one remaining P2, `P2-GOV-SOL-ACTIVATION-STATE-RECOVERY-AMBIGUITY` (gate G needs a resolved
auditor id, yet 24.7 let a writer continue under an unresolved route because its model was independent of every Sol
id), while `P2-GOV-EXECUTOR-EFFORT-WAIVER-AUTHORITY-CONFLICT` was adjudicated closed. That verdict, the five consumed
executions and every finding and blocker identity stay historical and unchanged. Under the separate external human
decision `PR455_BOUNDED_TERMINAL_RECOVERY_V1` (24.14), the one recovery repair closes the remaining P2 by root cause:
24.7 `COMMON_AUDITOR_ROUTE_ADMISSION` is the single stage-admission precondition that every new candidate specialist
stage — Claude or Codex writer, audit or re-audit — consumes before its role-specific admission, holding all of them
while the route is unresolved; gate G records the resolved auditor and cannot pass without it; the 24.14
`QUIESCENT_ACTIVATION_BOUNDARY` requires no open candidate PR and no active candidate execution on the controller's
execution-ownership record (24.5) before the successor activation decision; and 24.7 states its trust limitation for
falsely designated stale records. The recovery adds no ordinary lifecycle path: the 2 / 4 / hard-5 budget, one
consolidated repair and `FIXED_POINT_STOP` stay the default. Docs/setup only.*

*v6.6 (2026-12-11; prospective, binding only after its 24.14 `ADOPTION_SEQUENCE`):
`CRYPTO_CORE_RESILIENT_DUAL_ROUTE_V1`, rebuilt from accepted main under contract
`CRYPTO_CORE_FINAL_TOTAL_ROUTE_PARTITION_V4` (architecture `ACYCLIC_CANONICAL_DECISION_COMPOSITION` with
`TOTAL_DISJOINT_ROUTE_PARTITION_V1`) as the controller-authorized `ROOT_CAUSE_ESCAPE` after the PR #463, PR #464 and
PR #465 candidates were rejected; their branches, commits and text are negative evidence only, and every blocker
identity they carried is inherited. Each normative
decision is defined once in section 24 with mutually exclusive cases (24.13 `CANONICAL_DECISION_OWNERSHIP`), the
owners compose in one acyclic order (24.13 `DECISION_COMPOSITION`), and each consumer carries its role's projection
only: `SECONDARY_ROUTE_SELECTION` on pre-dispatch evidence, with gate A its input and gate B its record, and
`PROTECTED_AUDIT_ROUTES` as one total, disjoint audit-route partition keyed by the primary's typed state, with its
structural `ELIGIBLE_PROTECTED_ROUTE_SET`, and writer gate G on one same-route witness that is both structurally
`ELIGIBLE` against a labelled author projection and technically `CAPABLE` (24.3); the material author set, the
separately typed structural, capability and availability route results and the path-specific independence table
(24.4); standing authorization, `GRANT_APPLICABILITY`, `BOUNDED_RECOVERY_DECISION`, `OPERATION_DISPOSITION`,
`REMAINING_WORK`, `WRITER_ENTRY_DECISION` keyed by ownership, operations and remaining work, `MUTATION_PERMISSION`,
`VALIDATION_LADDER_DECISION` (also consumed by sections 4–6) and
draft-only `PUBLICATION_DECISION` (24.5); `ROLE_ASSIGNMENT_STATE` and the active-policy load boundary (24.7);
`STAGE_ACCOUNTING`, the recovery reserve, `BUDGET_EXTENSION`, `REPAIR_PATH_DECISION` and `ADMINISTRATIVE_CLOSURE` on
settled operations (24.8); `RESEARCH_SUFFICIENCY_DECISION` and the Dot profile (24.9); `RUNTIME_ASSURANCE_TABLE` and
the single qualification effort owner (24.12); the evidence states, `ADOPTION_SEQUENCE`, `SETUP_CLOSURE_DECISION` with
host verification, per-scope `SECONDARY_AUDITOR_SCOPE_ACTIVATION` and the operation-aware
`QUIESCENT_ACTIVATION_BOUNDARY` (24.14). The transition records moved byte for byte after the 24.14 load boundary. Its
own introduction stays under accepted-base rules. Docs/setup only.*

*v6.7 (2026-12-24; prospective, binding only after its 24.14 `CLAUDE56_DOT_CONTROLLER_TRANSITION` adoption):
`CRYPTO_CORE_CLAUDE56_DOT_CONTROLLER_ADOPTION_V1`, reopened for `MATERIAL_CAPABILITY_CHANGE` and constructed
independently from accepted main; the closed, unmerged PR #473 is negative operational evidence only and lends no text,
authority, validation or credit. It defines four independent named succession units (24.7 `NAMED_SUCCESSION_UNITS`):
Claude Opus 5.6 (`claude-opus-5-6`) for the `PRIMARY_WRITER`, Claude Sonnet 5.6 (`claude-sonnet-5-6`) for each
`SECONDARY_AUDITOR` scope separately, and Dot as the exclusive `CONTROLLER`. Each unit's holder is resolved only by the
total, disjoint `ROLE_SUCCESSION_RESOLUTION` or `CONTROLLER_ROLE_RESOLUTION` from its `NAMED_SUCCESSION_RECORD` entry
(24.7) and carried through `ACTIVE_PRIMARY_WRITER`, `ACTIVE_SECONDARY_AUDITOR` and `ACTIVE_CONTROLLER` (24.1, 24.3); a
pending holder decision stays current and leaves a Claude unit with its verified incumbent until its fresh
verification, and each decision owns one external line (a Sonnet succession never rewrites the incumbent's scope
record). Controller
ownership moves only by `CONTROLLER_ROLE_TRANSFER` (24.7) — a quiescent activation transfer with a bounded,
human-authorized abort and rollback, or a custody recovery that restores the ChatGPT controller with the open state,
reconciles its carried operations' attributable effects against an unamended snapshot and ends at a terminal lapse
when its authority does, a holder-less U4 being verified read-only as vacant — which preserves grants, counts,
budgets, exact state, operations and accepted decisions. A requested unit upgrade keeps `SETUP_STATUS` `PENDING` and
honest but never holds product routing, every earlier closure and product-routing term unchanged (24.14). Each
successor activates only
through `NAMED_SUCCESSOR_ACTIVATION` (24.14): its own grant, bounded qualification against a frozen rubric (for Dot the
eleven-capability `CONTROLLER_CAPABILITY_RUBRIC`, research orchestration included), independent adjudication,
activation authority, a quiescent decision, publication and fresh verification. Related changes: the ChatGPT-only
`NON_PROTECTED_AUDIT_FALLBACK`, Dot's authorship and the
dispatch-issuer contradiction (24.4); the dispatch, grant and recovery inputs (24.5); record fields (24.6); the
controller's research ownership (24.9 and `docs/crypto_core/deep_research_protocol.md`); the
controller runtime row, request-side metadata and the successor effort owners (24.12); rows 0, 1, 18 and 19 of
`DECISION_COMPOSITION` (24.13). External facts reused from the controller's evidence of 2026-12-24 (both ids offer
`low` to `max`, adaptive always-on thinking, default `medium`, Claude Code v2.1.354 or later) are selection context,
never runtime proof. It activates nothing and changes no N7, repair, validation, budget or product rule. Docs/setup
only.*
