# crypto_core Agent Workflow v6.1

> Canonical, executable operating protocol for `crypto_core` inside `demircaliskan2009-pixel/BIST_ELITE_CORE`.
> The single canonical active authority is **section 24** (`CRYPTO_CORE_AGENT_OS_V1`, active content
> `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by `ASTRA_UNIFIED_AUDIT_CONTROL_PLANE_V1`,
> `GPT61_SOL_UNIFIED_AUDIT_CONTROL_PLANE_V1`, `CODEX_EXECUTOR_QUOTA_FALLBACK_V1`, the host/workflow closure in §24.3,
> `CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1` under its §24.14 transition, and the prospective
> `CRYPTO_CORE_RESILIENT_DUAL_ROUTE_V1`, which governs nothing until its §24.14 adoption completes); sections 1-19 bind where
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

Role summary only. The single `AUTHORITATIVE_ROUTING_MATRIX` — the stable workflow roles and the one
`MODEL_ASSIGNMENT_MATRIX` — is section 24.3; audit tiers are section 24.4; runtime proof and effort are section
24.12. On any conflict, section 24 wins.

| Stable role (assigned model) | Responsibility |
|---|---|
| **CONTROLLER** (ChatGPT controller) | Router, architecture adjudication, prompt compiler, evidence judge, live GitHub verification, the audit preflight packet and the CI/status polling around audits, contradiction detection, merge-readiness judgement, exactly one next action; severity adjudication under section 24.4; an independent audit only as the last-resort non-protected fallback of section 24.4. |
| **PRIMARY_WRITER** (Claude Opus 5.5, `claude-opus-5-5`) | Primary deep semantic implementation and repair, with the repo-native navigation, dependency-tracing, mechanical, test and local-validation work of that same task. |
| **SECONDARY_WRITER** (GPT-6.2 Astra, `gpt-6.2-astra`) | Adopted secondary implementation and repair route: one whole stage when the controller selects it under section 24.3; never an audit, never a Sol-family model, never an automatic switch. |
| **PRIMARY_AUDITOR** (GPT-6.2 Sol, `gpt-6.2-sol`) | Primary independent auditor (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` standard): READ_ONLY whole-contract audit and re-audit, and for protected work the protected T4 audit in the same execution; an audit-only lane, never implementation, repair or routine status work. |
| **SECONDARY_AUDITOR** (candidate Claude Sonnet 5.5, `claude-sonnet-5-5`) | Dormant until the section 24.14 qualification and activation complete; then the same audit standard and audit-only lane as the primary auditor. Not routable before activation. |
| **PERSISTENT_INTELLIGENCE** (Dot) | Advisory continuity, evidence preparation and bounded research for the controller; never a writer, a formal or protected auditor, a merge or accepted-state authority, or a mandatory dependency. |
| **ChatGPT Work** | Substantial multi-step execution when a cloud browser/computer, many files, apps or evidence collection materially help; never governance authority; its delegated execution counts as authorship. |
| **EXTERNAL_RESEARCH** (Deep Research) | Current load-bearing external facts; advisory. |

GPT-6.1 Sol (`gpt-6.1-sol`), GPT-6 Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`) and Codex GPT-5.6 Sol
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`) are no active lane, default, fallback or dependency (section 24.3).
GPT-6.1 Terra (`gpt-6.1-terra`) is `EVALUATION_ONLY`.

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
- **Same-branch repair only**, as a consolidated repair of the candidate lifecycle (section 24.8: one by default, a
  further one only under a bounded human `ADDITIONAL_REPAIR_AND_REAUDIT` grant), for the complete valid blocker
  inventory of its opening audit: every valid in-scope material P1/P2 and every independently confirmed
  `CI_GATE_BLOCKER` (section 24.4 `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1`); either kind alone opens it, with the
  applicable action authorization. Stop on unsafe scope expansion.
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
3. One exhaustive fresh-context independent audit — by an eligible auditor route of section 24.3 (the
   `PRIMARY_AUDITOR`, or an activated `SECONDARY_AUDITOR`; `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` standard), which
   for protected or control-plane work is also the protected audit; for non-protected work only, the recorded section
   24.4 fallback — returns the complete material P1/P2 set (§8). It is admitted on terminal green exact-head CI, or
   as a first audit in `REPAIR_ONLY` mode under `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` (section 24.4).
4. If it found material P1/P2, or independently confirmed a `CI_GATE_BLOCKER`: ONE consolidated repair (§6) on the
   same branch, then — once every required check on the repaired head is terminal green — ONE whole-contract
   re-audit to the same standard. Any genuine material P1/P2 left → `FIXED_POINT_STOP` by default: the candidate is
   rejected and frozen, unless a bounded human grant under section 24.8 `ADDITIONAL_REPAIR_AND_REAUDIT` authorizes
   one further consolidated repair and whole-contract re-audit. P3 never blocks merge.
5. Controller governance closeout, outside the specialist prompt budget (section 24.8): the controller verifies
   live state; the human gives exact-head merge authorization; the **Closeout/Merge Loop** (§7) runs only from
   that authorization.
6. **Post-Merge Verification** (§12 locally, within the complete section 24.5 `POST_MERGE_CLOSEOUT`), then the next
   action (§15).

## 5. Implementation Loop

This is the `FIRST_START` writer preflight (section 24.5 `WRITER_PREFLIGHT_KINDS`); an authorized continuation, a
same-execution resume, a repair or a publication-handoff recovery uses its own kind there — with that kind's
publication and cumulative count — and never this fresh-start sequence.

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

**Branch invariant (implementation mode — always holds):**
- `main` is checked out **only** for precheck / base-SHA proof — never edited, never committed on.
- The routed writer (the section 24.3 `PRIMARY_WRITER`, or the `SECONDARY_WRITER` when selected) **creates and
  switches to a topic branch** (`git switch -c <topic-branch>`) before the first edit.
- **All commits and pushes happen on the topic branch**; never `git commit` on `main`, never push to `origin/main`.
- The PR is opened **as a draft from the topic branch into `main`** (`gh pr create --draft --base main --head
  <topic-branch>`). Marking it ready for review needs its own separate grant (section 24.5); a draft-only
  publication authority never creates a ready PR.

Then (all on the **topic branch**): bounded read (named files only, no broad scan) → design → the largest
safe semantic closure inside the allowed files (section 24.8) → self-audit (scope / digest re-proof /
provenance / strict-Decimal / fail-closed / no hidden IO / paper-safety triple) → targeted tests →
relevant suite → **full helper after meaningful changes** → `git diff --check` → scoped `git add <paths>` →
commit (on the topic branch) → push (the topic branch) → `gh pr create --draft --base main --head <topic-branch>` →
report the local evidence (§10). The controller polls CI to terminal (§3) and collects threads (§8). **No merge.**

## 6. Consolidated Repair Loop

- This is the consolidated repair of the candidate lifecycle (section 24.8): it repairs the COMPLETE audit blocker
  set by root cause in one change — never finding-by-finding, and never a second repair or a repair of a rejected
  or frozen candidate unless a bounded human `ADDITIONAL_REPAIR_AND_REAUDIT` grant (section 24.8) names it.
- Precheck first — the `REPAIR` writer preflight (section 24.5 `WRITER_PREFLIGHT_KINDS`): branch + `HEAD == expected
  SHA` + clean tree + exactly one open PR + changed files ⊆ scope. An additional repair is admitted only on its valid
  exact-candidate grant and the controller's eligible classification (section 24.8).
- Pin PR number and expected head; repair **only the named blockers**, **same branch only**, bounded to named files.
- **Test-only by default**; touch production only if a **new failing test proves a real defect**, and only inside the named module. If test-only, prove `git diff <prev> HEAD -- src/` is **empty**. A confirmed `CI_GATE_BLOCKER` (section 24.4) is corrected only by the authorized change its confirmation names, inside the allowed files, proven by the existing tests plus any targeted test the contract needs and by the required check turning green; never by alert dismissal, suppression, test or check weakening, waiver or a dummy change.
- Re-validate fully (targeted → relevant suite → full helper `PYTEST_EXIT=0` → `git diff --check`) → scoped add → commit → push same branch → hand off the repaired head for controller CI verification. **No merge.**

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

## 8. Independent Audit and Review Protocol

- The independent audit (an eligible section 24.3 auditor route, section 24.4) is exhaustive and materiality-aware
  (`COMPLETE_BLOCKER_COLLECTION`, `AUDIT_MATERIALITY_BOUNDARY_V1`): it returns the complete current material P1/P2
  set of the declared contract in one pass, never one finding at a time.
- Automated Codex PR review comments run **asynchronously** after a push and are review threads for controller adjudication, not the routed independent audit; findings may not exist when the executor's turn ends. The controller collects reviews and threads at terminal CI, records their exact-head status, and refreshes them at merge preflight.
- Inspect via GraphQL: `reviewThreads(first:n){ nodes{ id isResolved isOutdated path line comments } }` + `reviews`.
- The auditor emits the report in §10. ChatGPT relays the complete valid material finding set (with thread IDs) and every confirmed `CI_GATE_BLOCKER` in the consolidated repair prompt (section 24.8); the writer does not wait in-turn for review.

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
The full-suite log is UTF-16 and may not carry the `N passed` line; the authoritative success signal is
**`PYTEST_EXIT=0`**. Full crypto_core tests run **only** via `run_full_tests_logged.ps1` (never bare full
pytest); targeted runs via `scripts/crypto_core/run_logged_command.ps1`; commands one at a time; scoped
`git add` only.

## 13. Stop Conditions (hard — stop with proof, no mutation)

Wrong repo · non-crypto_core scope · unexpected PR/head (HEAD ≠ expected SHA) · more than one open PR when
creating a PR · dirty overlapping files not owned by the task · requested repair outside allowed files ·
live/private/order/scheduler/connector/runtime/shadow/live leakage · hidden IO/env/random/subprocess not
scoped · failing required validation / full helper · unresolved valid review thread at the merge gate ·
pending CI at the merge gate · direct main push · force push · self-approval · merge without exact human
authorization · a load-bearing external/current fact that no sufficient verified evidence establishes
(→ `DEEP_RESEARCH_REQUIRED` with the exact question: a request for the controller's section 24.9
`RESEARCH_EVIDENCE_STANDARD` decision, never a research execution by the writer).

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

Local host instructions (untracked `CLAUDE.local.md`, user-level host settings) carry machine facts only: they
never contradict section 24, revive rejected or historical doctrine, create a model route, substitute for a human
authorization or pin live state. A stale local mirror is compared against the canonical source before it is relied
on, and it is never silently deleted or rewritten.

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
- **Routing:** ChatGPT decides whether Deep Research is needed; Claude does not call it but may
  **recommend** it (`DEEP_RESEARCH_REQUIRED` + the exact question) when blocked by a current/external
  fact — a request for the controller's sufficiency decision, never a research execution; the independent and
  protected audits stay with the eligible auditor routes of sections 24.3 and 24.4; the controller applies the one
  section 24.9 `RESEARCH_EVIDENCE_STANDARD` decision (load-bearing? an existing packet sufficient for the exact
  question? then research only the missing, stale or contradicted part): routine, non-load-bearing research may use
  Dot's or the controller's advisory support, a sufficient verified packet is reused, and research stays mandatory
  while a load-bearing fact is unproven; the GitHub connector stays the source-of-truth state gate; Deep Research is research/advisory, **never an
  executor lane and not merge authority** — any authorized mutation is routed by the controller to
  Claude/`gh` or the GitHub connector, never executed by Deep Research.
- **Triggers:** exchange/API/funding/fees/limits/microstructure/custody/regulation/security,
  Deribit/readiness/live/shadow decisions, PRD/roadmap-vs-external-benchmark questions,
  overengineering-vs-underbuilding decisions, top-bot/framework comparison, and defining paper/shadow/live DONE
  gates are load-bearing fact classes for the section 24.9 decision: `DEEP_RESEARCH_REQUIRED` only when no
  sufficient verified packet answers the exact question (and then only for its missing part); otherwise the
  sufficient packet is reused. `DEEP_RESEARCH_NOT_REQUIRED` for pure local implementation, tests/ruff/CI,
  PR/check/thread status, repo-only state, already-documented internal doctrine and a question a sufficient
  verified packet already answers.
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
24.14 transition. The prospective `CRYPTO_CORE_RESILIENT_DUAL_ROUTE_V1` amendment covers the stable workflow roles,
the one model-assignment matrix, the protected audit routes and secondary route selection (24.3); the authorship set,
replacement audit and the verdict-shopping prohibition (24.4); validation evidence integrity, the authorization model
with standing authorization, secondary-route grants and the A–B–C continuity rules (24.5); model-native prompt
profiles and controller-mediated synergy (24.6); fresh controller reconstruction, route-assignment state resolution
and the reconciled common auditor admission (24.7); execution accounting with its recovery reserve, bounded lifecycle
extension and additional repair (24.8); Dot as persistent intelligence (24.9); human selection attestation and effort
contradiction (24.12); the five-class policy hierarchy and learning (24.13); model-role adoption, qualification,
activation and the dual-route state model (24.14); and the aligned sections 2–6, 8, 18 and 19, subject to its own 24.14
`RESILIENT_DUAL_ROUTE_TRANSITION`. This section governs how crypto_core
development work is routed, sized, audited, repaired, stopped and resumed. Sections 1-19 bind where they agree
with it; on any conflict this section wins, and between safety rules the stricter rule wins. Sections 20-23 are
HISTORICAL/SUPERSEDED. The kernel governs only the operational workflow needed to develop crypto_core safely
and quickly (24.13).

### 24.1 Scope, authority and identity

- `ACTIVE_SCOPE`: crypto_core only — `src/crypto_core`, `tests/crypto_core`, `scripts/crypto_core`, and
  explicitly authorized `docs/crypto_core`. BIST is historical/reference context and is never implemented.
- `CONTROLLER_AUTHORITY`: the ChatGPT controller owns sequencing, routing, architecture adjudication, prompt
  compilation, evidence judgement, accepted state and the next action (24.3, 24.5). No executor, auditor or
  tool report becomes accepted state or authorization on its own.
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

### 24.3 AUTHORITATIVE_ROUTING_MATRIX — stable workflow roles and the model-assignment matrix

This section is the single active routing authority for crypto_core. Every other surface references it and none
restates it as authority. Workflow roles are stable; the model assigned to a role changes only by an accepted scoped
adoption (24.14 `FUTURE_MODEL_ADOPTION`). The council is closed: a model or tool this matrix does not assign receives
no routed work.

`MODEL_ASSIGNMENT_MATRIX` — the one canonical assignment of models to roles:

| Role (assigned model) | Status | Active role | Never |
|---|---|---|---|
| **CONTROLLER** (ChatGPT controller) | ACTIVE | Router; architecture adjudication; prompt compiler (24.6); evidence judge; severity adjudication under `AUDIT_MATERIALITY_BOUNDARY_V1` (24.4); live GitHub verification through the connector/`gh`; the compact audit preflight packet and the CI/status polling around every audit (24.4); contradiction detection; merge-readiness judgement; exactly one next action; an independent audit only as the last resort of `NON_PROTECTED_AUDIT_FALLBACK` (24.4) | Product implementation; normal writer work; any independent audit outside that fallback; auditing a candidate it materially authored (24.4); any protected audit; a substitute for local tests or unverified repository state; GitHub mutation without an applicable human action authorization (24.5); merge authority |
| **PRIMARY_WRITER** (Claude Opus 5.5, `claude-opus-5-5`) | ACTIVE | Primary deep semantic IMPLEMENTATION and REPAIR, including the consolidated repair of a candidate (24.8) and the `ROOT_CAUSE_ESCAPE` implementation (24.8), together with the repo-native navigation, dependency-tracing, mechanical, static-inspection, test-generation, local validation and CI-diagnosis work that belongs to that same task | Any independent audit of its own work; any protected audit; controller, governance or merge authority |
| **SECONDARY_WRITER** (GPT-6.2 Astra, `gpt-6.2-astra`, on a Codex host) | ADOPTED — the executor adopted under `CODEX_EXECUTOR_QUOTA_FALLBACK_V1`, carried over (24.14 `ADOPTED_ROLE_CONTINUITY`) | Implementation and repair writer for ONE whole specialist stage — an IMPLEMENTATION, including a `ROOT_CAUSE_ESCAPE` implementation, or a consolidated repair (24.8) — when the controller selects it under `SECONDARY_ROUTE_SELECTION` below, under the same prompt shape, validation ladder, accounting and gates as the primary stage it replaces | Any audit or re-audit; any Sol-family model id; a route without its recorded A–G decision; switching or being switched mid-stage; mutation concurrent with any other writer; automatic or self-selected routing; controller, governance or merge authority |
| **PRIMARY_AUDITOR** (GPT-6.2 Sol, `gpt-6.2-sol`, on the ChatGPT Work/Codex host) | ACTIVE | The primary independent auditor (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` standard, 24.4): the READ_ONLY fresh-context exhaustive whole-contract audit and whole-contract re-audit of serious candidates, and for protected work the protected T4 `CLASS_C_CROSS_CONTRACT` audit in the same execution, run under `SOL_AUDIT_USAGE_EFFICIENCY_V1` (24.4). Requested effort `Ultra`, mandatory for protected audits and qualifications; speed `STANDARD`; subagents 0 by default (24.12) | Mutation; implementation or repair; routine GitHub status, CI polling, thread enumeration, repository archaeology or mechanical work that belongs to the controller or a writer; auditing a candidate whose authorship includes its model id (24.4) |
| **SECONDARY_AUDITOR** (candidate Claude Sonnet 5.5, `claude-sonnet-5-5`, on a Claude host) | DORMANT — `SECONDARY_AUDITOR_QUALIFICATION=UNPROVEN`, `SECONDARY_AUDITOR_ACTIVATION=NOT_COMPLETED`, `SECONDARY_AUDITOR_ROUTABLE=NO` until 24.14 `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION` completes | Before activation: only a separately authorized bounded qualification (24.14), outside every candidate lifecycle. After effective activation, within the activated scope (24.14 `DUAL_ROUTE_STATE_MODEL`: ordinary, or ordinary and protected): an independent auditor to the same standard as the primary — the whole-contract audit and re-audit, and protected T4 only where the effective scope is protected — in a genuinely separate audit-only lane admitted on `PATH_A` (24.12) | Any candidate audit, protected audit or route before effective activation or outside its effective scope (an ordinary-only activation never reaches protected work); implementation, repair or any writer role; mutation; self-activation; auditing its own introducing amendment or any candidate whose authorship includes its model id (24.4) |
| **PERSISTENT_INTELLIGENCE** (Dot) | ADVISORY | Controller-mediated advisory continuity, decision and evidence recovery, preflight and evidence preparation, obligation and contradiction tracking, bounded research and efficiency observations (24.9) | Writer, repair or formal audit work (`DOT_FORMAL_AUDITOR=NO`, `DOT_PROTECTED_AUDITOR=NO`); controller, accepted-state, governance or merge authority; formal specialist dispatch; repository mutation; a mandatory execution dependency (`DOT_MANDATORY_EXECUTION_DEPENDENCY=NO`) |
| **ChatGPT Work** | ACTIVE | Substantial multi-step execution when a cloud browser/computer, many files, apps or evidence collection materially help, under the same prompt shape (24.6) and gates; its delegated execution counts as authorship of what it produced (24.4) | Governance authority; accepted state; merge authority; running a model the matrix does not assign |
| **EXTERNAL_RESEARCH** (Deep Research) | ACTIVE | Current load-bearing external facts that no current, sufficient, controller-verified evidence packet already establishes (24.9 `RESEARCH_EVIDENCE_STANDARD`); routine non-load-bearing research may be served by Dot's or the controller's advisory support | Repository/PR/CI state; implementation; mutation; gate waivers |

`EFFECTIVE_ASSIGNMENT` — the matrix binds only as adopted (24.14). The completed `GPT62_SOL_SUCCESSOR_ACTIVATION` (24.14)
is recorded by the assignment `PRIMARY_AUDITOR=gpt-6.2-sol`; GPT-6.1 Sol is no route, fallback, default or dependency,
and the `ACTIVE_SOL_AUDITOR` and `SOL_ROUTE_STATE` of earlier records and handoffs are historical names for that
assignment. Wherever an active rule of this section, sections 1–19, the host adapters or the prompting guides names
the `ACTIVE_SOL_AUDITOR`, GPT-6.1 Sol or a `GPT61_SOL_*` rule as the auditor of a candidate, it names the eligible
auditor route that 24.4 selects from this matrix; `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` survives as the identifier
of the audit standard, which binds every eligible auditor route. Dated records and completed transitions name the
literal model they state. Distinct model ids confer no rights on one another. A role assignment, a qualification, an
activation, a human grant and a stage's runtime admission are separate facts, and no one of them implies another
(24.14 `DUAL_ROUTE_STATE_MODEL`).

`PROTECTED_AUDIT_ROUTES` (replaces the former `GPT61_SOL_T4_EXCLUSIVE`) — protected T4 belongs to the eligible auditor
routes alone: the `PRIMARY_AUDITOR`, or a `SECONDARY_AUDITOR` whose activation is effective for the protected scope
(24.14 `DUAL_ROUTE_STATE_MODEL`), each under the same 24.4 standard; an ordinary-only activation never reaches protected
work. The controller routes a protected audit to an activated secondary only under `SECONDARY_ROUTE_SELECTION` below;
the primary's unavailability never blocks an actually eligible activated secondary, and unknown route authority is
never fallback permission (24.7). When no route is eligible — unavailable, quota-blocked, unable to run at its required
effort literal, stopped by runtime admission (24.12), independence from every material author not established (24.4),
not effectively activated for the protected scope, or without an applicable grant — the protected gate holds the candidate on its frozen
exact head (`CLASS_C_LANE_REQUIRED_BUT_UNAVAILABLE`). Nothing else substitutes: not a non-activated or other Sol or
Sonnet id, GPT-6 Astra, Codex GPT-5.6 Sol, a writer, the controller, ChatGPT Work, Dot or any other lane. A retired or
permanently unavailable protected route with no eligible activated alternative is a `MATERIAL_CAPABILITY_CHANGE`
(24.13), never permission for arbitrary substitution. Non-protected work continues under 24.4.

`HOST_UI_LABELS_ARE_LITERAL` — record the selected host control and the executing session's values verbatim.
Keep the provider, model ID and client surface attached to each observation. Never translate an effort across
providers, model families or client surfaces, or infer a selector label from an API enum. Section 24.12 governs
each role. Protected audits by the `PRIMARY_AUDITOR` require the literal selector `Ultra`; an activated secondary
auditor runs at the literal its activation record qualified, never mapped to `Ultra`.

Outside the council — none is routable, a fallback or a dependency: **Copilot `INACTIVE_UNAVAILABLE`** (24.13);
**GPT-6.1 Sol (`gpt-6.1-sol`), the superseded primary auditor**; **GPT-6 Astra `SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`**;
**Codex GPT-5.6 Sol `SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`**; **Claude Fable 5 `INACTIVE_EXPIRED_RETIRED`**;
**Claude Opus 5 `SUPERSEDED_BY_OPUS_5_5`**; **Claude Opus 4.8 `SUPERSEDED_BY_OPUS_5`**; **Claude Sonnet 5, Codex GPT-5.6
Terra and Codex GPT-5.6 Luna `NOT_IN_ACTIVE_COUNCIL`** (Claude Sonnet 5 is a different model id from the candidate
`claude-sonnet-5-5`); **GPT-6.1 Terra (`gpt-6.1-terra`) `EVALUATION_ONLY`**. A model a host lists that this matrix
does not assign — a newer release included — is no lane until a 24.14 adoption assigns it; release news, quota or a
benchmark ranking never promotes, retires or reverts an assignment. A superseded lane is never an automatic fallback:
`MODEL_FALLBACK=PROHIBITED` holds for every serious routed crypto_core task (24.12). Their former roles moved: status,
polling and mechanics to the controller's live verification or the routed session's own terminal proof; repo-native,
bounded and clear-spec engineering to the writer task that needs it; independent review, including protected T4, to
the eligible auditor routes (24.4); deep semantic implementation to the `PRIMARY_WRITER`. Earlier definitions survive
only in the HISTORICAL sections, the completed transitions of 24.14 and the dated changelog.

`SECONDARY_ROUTE_SELECTION` (continues `CODEX_EXECUTOR_QUOTA_FALLBACK_V1` as `SECONDARY_WRITER_ROUTE_V1` and replaces
its quota-only trigger) — the primary role is the normal preference for every stage. A secondary route — the
`SECONDARY_WRITER` for an implementation or repair stage, or an activated `SECONDARY_AUDITOR` for an audit or
re-audit — is selected by the controller for ONE whole stage before that stage starts and is compiled into the stage's
own serious prompt, whose `MODEL_ID_REQUIRED` is the selected id; inside that execution `MODEL_FALLBACK=PROHIBITED`
holds as everywhere (24.12). It is never a default, an automatic or self-selected switch, or a provider substitution.

- Reasons: a primary limitation — a quota or usage limit, unavailability (the host cannot select or start the
  required id, or executes another id), a host failure, a lost session or interruption, a runtime-admission
  limitation, an ordinary technical failure or an inability to complete the stage — or a legitimate human operational
  preference. A reason is evidence of why a route is wanted, never authority to use it: limitation evidence (the
  primary's own limit or error message, or a current attributable firsthand human availability statement) establishes
  the reason, or the condition a grant names, and nothing more. A preference is the human's own decision and is never
  presented as a failure, and no availability failure is ever fabricated to justify a route. No repeated primary
  attempt and no exhaustive root-cause investigation is a prerequisite; an unknown cause gets no invented diagnosis;
  and no model, host, client or prompt change is ever used to get around a platform safeguard or real safety
  restriction (24.6).
- `SECONDARY_ROUTE_AUTHORITY_REQUIRED` — every secondary selection, writer or auditor, needs an applicable attributable
  human `SECONDARY_ROUTE_GRANT` (24.5): a task-specific grant, a reusable grant, or a standing conditional
  authorization that the human expressly granted (for example "while Claude's limit is reached, the secondary writer
  may take the unstarted stages"). It applies only when its actor, role, scope, condition, currentness and expiry all
  match the stage and it is neither revoked nor superseded — a writer grant never authorizes an audit and an auditor
  grant never authorizes a writer — and an applicable grant is reused without a redundant approval. A grant's
  condition is met by the reason evidence it names. A quota message, an availability attestation or the
  `SECONDARY_WRITER` adoption alone supplies no authorization: without an applicable grant the secondary route is not
  selectable, and the stage waits for its primary or the controller requests one focused grant. Earlier attributable
  grants keep exactly the validity their own fields give them (24.5 `AUTHORIZATION_CONTINUITY`); nothing here
  re-qualifies the adopted writer or demands a duplicate grant. No reason, grant or preference replaces any other gate.
- Return to the primary: a started secondary stage finishes under its own execution; routing is re-evaluated at the
  next stage boundary, where the human's preference decides; a recovered primary never creates a concurrent writer
  (24.5 `EXECUTION_OWNERSHIP_TRANSFER`).
- `SECONDARY_WRITER_ADOPTED_IDS` — exactly one id is adopted: `gpt-6.2-astra` (GPT-6.2 Astra), eligible for every
  writer stage. Its adoption under `CODEX_EXECUTOR_QUOTA_FALLBACK_V1` and that adoption's evidence carry over
  unchanged: this reorganization of routing reasons is no new adoption and demands no new qualification, and no formal
  qualification result is claimed for it beyond its attributable adoption record (24.14 `ADOPTED_ROLE_CONTINUITY`).
  Adoption is never runtime proof: every execution still passes its own gates. A host that lists a model never adopts
  it. No lower-cost writer is adopted: a bounded mechanical stage routes to an adopted writer or waits. No Sol-family
  model id (`gpt-6.1-sol`, `gpt-6.2-sol` or any other GPT Sol id) is ever a writer. GPT-6.2 Astra is a different model
  id from GPT-6 Astra (`gpt-6-astra`), which stays `SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT` and outside the council.

**Controller stage selection.** Apply these decisions in order at the stage boundary. Record the decision in
the existing prompt fields (24.6).

1. Identify the semantic contract, task intent, protected triggers (24.4), exact pin, approvals, applicable grants
   (24.5) and allowed actions. Keep GitHub evidence collection with the controller. Bind every prospective audit to
   the candidate's authorship set (24.4). An unresolved classification or missing authority stops the dependent stage.
2. After canonical adoption, apply `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) to every new candidate specialist stage
   before the role-specific decisions below and before any mutation, and record its result in
   `MODEL_RUNTIME_PROOF`. A held state holds the stage here; an admissible one authorizes nothing by itself.
3. For an audit, apply independence before availability (24.4). Route protected work only to an eligible protected
   route (`PROTECTED_AUDIT_ROUTES`) at its required literal, admitted under 24.12; if none is eligible, hold the
   protected audit on its exact head. For non-protected work use the eligible auditor routes and the recorded
   last-resort path of 24.4. Distinct model ids confer no rights on one another.
4. For implementation or a repair, use the `PRIMARY_WRITER` when it is available and feasible and no applicable human
   preference grant selects the secondary; otherwise consider the `SECONDARY_WRITER` under `SECONDARY_ROUTE_SELECTION`,
   which needs an applicable grant — without one the stage waits for the primary. Unknown primary availability goes
   back to the controller. Price or a host listing never selects a route.
5. Match the entire stage to an assigned role. Check its dependencies, trust boundaries, host, validation
   access, known quota/context constraints and separate eligible auditor against A–G as applicable. A bounded
   edit still has to pass the complete validation ladder for its scope. A known shortfall blocks dispatch.
   Among equally qualified, authorized choices within the same routing priority, prefer the one with better
   observed usage per independently accepted comparable contract, including interruptions, repairs and
   re-audits. Keep API price, subscription allowance, credits and observed usage separate. With no comparable
   evidence, retain the accepted priority and record usage benefit as unproven. An unresolved tie with no
   adopted order returns to the controller before dispatch.
6. The controller fixes one exact ID before substantive execution. The executing host confirms 24.12 and its
   local preconditions. An unmet gate returns to the controller. An interruption after work starts follows
   `INTERRUPTED_STAGE` below and keeps its accounting.

**Prospective roles.** `gpt-6.2-sol` or any Sol-family id as an implementation or repair writer is `REJECTED`. The
`gpt-6.1-terra` mechanical/visual profile is `EVALUATION_ONLY`: a question for separately authorized evaluation on
fixed examples outside a candidate lifecycle. `REJECTED` excludes a role from consideration on the evidence reviewed.
`ADOPTED_PROSPECTIVE` describes a role expressly approved for future stages, routable only after its complete 24.14
sequence and subject to every stage gate. These labels grant no permissions. Changing a role's assignment follows
24.14 `FUTURE_MODEL_ADOPTION`; the dormant `SECONDARY_AUDITOR` candidate becomes routable only through 24.14
`MODEL_ROLE_QUALIFICATION_AND_ACTIVATION`.

- `EXECUTOR_EVIDENCE_KINDS` — the host supplies selection and capability (`HOST_CAPABILITY_EVIDENCE`). The
  executing session supplies raw model, thinking and effort (`EXECUTION_IDENTITY_EVIDENCE`). The controller
  authorizes one stage prospectively (`CONTROLLER_AUTHORIZATION`). The assigned writer or auditor confirms runtime,
  checkout or read-only context and ability to finish before its first substantive work. Each record retains its own
  source.
- `SECONDARY_ROUTE_GATES` (formerly the executor `ACTIVATION_GATES`) — **controller pre-dispatch** for every secondary
  stage. In `MODEL_RUNTIME_PROOF`, record the decision and basis for each of A–G against the named stage and
  `STATE_PIN`. Identify the controller prompt or accepted supplement, its time, and the source and time of volatile
  evidence. The controller may authorize the stage conditional on the executing session's D/E and local
  confirmations. Until then only read-only preflight can run. A preflight-only request grants no write authority. A
  missing controller decision requires a prospective controller supplement.
  - **A · Reason and authority.** Record two separate facts of `SECONDARY_ROUTE_SELECTION`. (1) The reason: the
    limitation evidence (`PRIMARY_UNAVAILABILITY_EVIDENCE`, for example `CLAUDE_OPUS_5_5_QUOTA_BLOCKED` or
    `CLAUDE_OPUS_5_5_UNAVAILABLE`) or the human's recorded preference. (2) The authority: the applicable
    `SECONDARY_ROUTE_GRANT` with its actor, source, role, scope, condition, currentness, expiry and revocation status,
    matched to this stage (`SECONDARY_ROUTE_AUTHORITY_REQUIRED`). A passes only with both; an absent, expired,
    revoked, superseded, wrong-role or out-of-scope grant fails A and stops dispatch however strong the reason
    evidence is. Claude's own limit or error message or a current attributable firsthand human statement suffices as
    limitation evidence, never as the grant; no screenshot,
    provider error reproduction or specialist quota-check execution is required solely to duplicate it. Record the
    observation source, the applicable host and model, the scope and the reset when known; never invent an unknown
    reset. Still-current evidence and an applicable grant are reused across the unstarted stages they cover and are
    refreshed only on a passed reset or expiry, a revocation or supersession, a material change of applicability or a
    contradiction; with an unknown reset, a brief current-status confirmation is obtained only when genuinely
    necessary. Price, a host listing or a correctable setup error alone is never a reason. Ordinary availability
    changes and grants are operational decisions under this gate and never reopen governance (24.13).
  - **B · Selection.** Explicitly select the route (`SECONDARY_WRITER_ROUTE_V1`, or the activated secondary auditor),
    the id, the reason and the whole stage — implementation, consolidated repair, audit or re-audit. Only the
    controller selects a route.
  - **C · Assignment.** Match the exact id to its role: a writer to `SECONDARY_WRITER_ADOPTED_IDS`; an auditor to an
    activation that is effective (fresh-context verified, 24.14) for a scope that covers the stage (ordinary, or
    protected for protected work; host and effort literal).
  - **D · Host capability.** For a writer: the host/client, model, supported effort selection under 24.12, shell/edit
    tools, isolated writer checkout and the tools and permissions needed for the whole validation ladder. For an
    auditor: a fresh READ_ONLY audit-only session with the read access the whole contract needs and no write role or
    authorship; a host label or plan mode alone is no proof of READ_ONLY independence.
  - **E · Runtime.** Specify the required executing id, thinking enabled and the `PATH_A` diagnostic needed to
    confirm both (24.12). Cite current-session evidence when available. When the session does not yet exist, record
    the condition explicitly. The executing session confirms D and E before any substantive work.
  - **F · Whole stage.** The controller explicitly judges whether the selected model can deliver the complete
    semantic boundary, blocker inventory or whole-contract audit and its validation. Give the basis (scope,
    dependencies, capacity constraints) before dispatch. Known shortfalls block. Unavailable usage figures stay
    `UNKNOWN`. An estimate, a successful handoff or a decision made after substantive work cannot fill a missing
    controller judgement.
  - **G · Independence.** Consume the stage's `COMMON_AUDITOR_ROUTE_ADMISSION` result (24.7) and record: the verified
    assignment states the stage requires and their record origins; the eligible auditor routes; the candidate
    lifecycle's cumulative `AUTHORSHIP_SET` (24.4) with each material author's identity evidence, an unresolved
    identity included; the independence adjudication under 24.4 `INDEPENDENCE_ASSURANCE`; and, for protected work, the
    required literal. For a writer stage, at least one eligible auditor route must be prospectively independent of
    every material author, the selected writer included (its required model id outside the authorship set and every
    unresolved author excluded from it by attributable evidence); for an auditor stage, the selected auditor's
    independence from every material author must be established under 24.4 `INDEPENDENCE_ASSURANCE` for its admission
    path (`PATH_A`, or an authorized `PATH_B` with its limitation recorded) — an unresolved material author that no
    attributable evidence excludes fails G. While an assignment state the stage requires is unresolved, G cannot pass: no mutation, no
    guessed auditor, no automatic fallback, and neither A–F, a grant nor an `EFFORT_MISMATCH_WAIVER` (24.12)
    compensates for a failed G.
  - Gates B–G, the sole writer, writer-local validation and publication authority stay mandatory whatever evidence
    satisfies A. A route selected here before its stage is a controller route, never a provider's unapproved
    internal model substitution (`MODEL_FALLBACK`, 24.12).
- **Secondary writer pre-mutation.** Bind the controller's complete record to this stage, base and host. Confirm D
  and E from the actual selection and executing session. Run the stage's 24.5 `WRITER_PREFLIGHT_KINDS` check (first
  start, authorized continuation, same-execution resume, repair or publication-handoff recovery) — isolated checkout,
  base/head/tree, sole writer, the open-PR proof, publication authority and cumulative count that kind requires — and
  check feasibility of the whole scope and its local validation.
  Reject a wrong base, branch or head, dirt that kind does not admit, an active or resumable predecessor, a
  concurrent writer, expired evidence or grant, known quota/context shortfall or unmet condition. Report both records in the handoff. All A–G must
  pass before branch creation, editing or any other candidate mutation. A preflight stop consumes no specialist
  slot. Only the controller can supply a missing pre-dispatch decision, prospectively while the stage is unstarted.
- `EXECUTOR_STAGE_RULES` —
  - Stage boundary: a stage's model is fixed before its first substantive work, and the executing provider changes
    only between stages. A primary execution stopped before any substantive work was no meaningful prompt (24.8) and
    consumed no slot, so its stage is still at its boundary.
  - One writer: the routed writer is the candidate's only writer for that stage — no other session mutates the
    candidate concurrently — and one open PR holds.
  - One lifecycle: a secondary stage takes the accounting slot of the primary stage it replaces (24.8). A change of
    model or provider never resets the count or adds a slot; the consolidated-repair rule, the `FIXED_POINT_STOP`
    default, `ROOT_CAUSE_ESCAPE`, exact-head binding, exact-head required CI and the human's exact-head merge authority
    are unchanged.
  - Independence: every execution that materially authored any part of the candidate, on any host, is in its
    authorship set with its identity evidence, an unresolved identity included (`NO_SELF_AUDIT`, 24.4). A writer never audits, and its self-review is `SELF_AUDIT_ONLY_NOT_INDEPENDENT`. Protected
    work is audited only by an eligible protected route and otherwise holds frozen on its exact head
    (`PROTECTED_AUDIT_ROUTES`).
- `INTERRUPTED_STAGE` — a writer or auditor that loses its quota or availability after substantive work stops, and
  nothing restarts or continues its stage under another model silently. The controller assembles from live evidence
  the progress, the candidate state (local changes, commits, pushed head, PR) and the consumed slot, resolves
  ownership under 24.5 `EXECUTION_OWNERSHIP_TRANSFER`, and adjudicates under 24.8: the slot stays consumed; the same
  execution resuming in its retained context, under the same serious prompt and model id once its provider recovers,
  is one execution that waited and consumes no new slot, re-proving local and live state before its next mutation
  (for a writer, the 24.5 `WRITER_PREFLIGHT_KINDS` `SAME_EXECUTION_RESUMES` preflight); any other continuation — a
  fresh-context restart, another writer or a replacement auditor — is a new specialist execution that starts from a
  controller-named exact state (for a writer, the `AUTHORIZED_CONTINUATION` preflight) and counts in the lifecycle
  accounting. The controller
  records which later stages the remaining accounting still admits; it never creates a slot or a repair outside 24.8
  (the normal reserve or a bounded human extension) and never lets an unfinished stage bypass a protected gate. When
  no continuation fits, the stage waits for its own execution to resume or the candidate stops with proof.
  `OPERATIONAL_INTERRUPTION` (24.8) applies the same rules to every specialist execution, audits and qualifications
  included.

### 24.4 Independent audit (GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1 standard), protected Class C, complete blocker collection and auditor usage efficiency

- `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` — the audit standard that every eligible auditor route meets (24.3: the
  `PRIMARY_AUDITOR`, or a `SECONDARY_AUDITOR` within its effectively activated scope). The `PRIMARY_AUDITOR` is the
  normal independent auditor of every serious crypto_core PR candidate; requested effort `Ultra` (recorded literally,
  24.3; mandatory for its protected audits, 24.12) at `STANDARD` speed. An audit under this standard is: fresh
  context; pinned to the exact head; READ_ONLY with zero repository or GitHub mutation; after canonical adoption
  route-admitted under `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) and then runtime-admitted (24.12) before any
  substantive audit work; performed by a lane and a model outside the candidate's authorship set (`NO_SELF_AUDIT`) —
  the execution-proven actual model on `PATH_A`, the attested selected model on `PATH_B` (24.12) — whose independence
  from every material author is established under the path-specific `INDEPENDENCE_ASSURANCE`; exhaustive over the
  declared semantic boundary (`COMPLETE_BLOCKER_COLLECTION`);
  materiality-aware (`AUDIT_MATERIALITY_BOUNDARY_V1`); evidence-backed; and run under
  `SOL_AUDIT_USAGE_EFFICIENCY_V1`, which removes duplicated work and never audit scope. Every whole-contract re-audit
  after a consolidated repair meets the same standard. An activated secondary auditor meets the identical standard:
  no lighter review and no credit for the route.
- `PROTECTED_UNIFIED_AUDIT` — a candidate is protected when it touches any protected trigger: digest
  recomputation/consumption, expected-digest anchors, canonical serialization, reseal/provenance,
  mutable/stateful/TOCTOU behavior, denominator or record-set integrity, duplicate/replay defense, Decimal/Fraction
  financial arithmetic, governance thresholds, fail-closed trust transitions, READY/ADMITTED/ACCEPTED transitions,
  SM-5/SM-6, Stage-4 completion, machine-time provenance, readiness/Deribit, connector-ready transitions,
  live/private API, orders/order routing, scheduler/auto-loop, shadow/live, capital mutation, edge/profitability
  claims, complex CodeQL/security, or a change to this control plane and its adapters. Uncertainty whether a
  trigger applies counts as protected. For a protected candidate ONE audit execution by an eligible protected route
  (24.3 `PROTECTED_AUDIT_ROUTES`) satisfies together the independent audit, complete blocker collection, the
  protected Class-C cross-contract audit and the terminal audit decision, provided every requirement of
  `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` holds; a whole-contract re-audit by an eligible protected route does the
  same for a repaired head. The same exact head is never audited twice merely because ordinary and protected review
  were once separate lanes. Protected work is audited only by an eligible protected route: when none is eligible, the
  protected gate HOLDS the candidate on its frozen exact head (`CLASS_C_LANE_REQUIRED_BUT_UNAVAILABLE`); a writer, a
  non-activated model, the ChatGPT controller, ChatGPT Work, Dot, GPT-6 Astra, Codex GPT-5.6 Sol and any self-review
  never satisfy a protected audit, none silently substitutes for it, and no protected acceptance is ever fabricated.
- `NON_PROTECTED_AUDIT_FALLBACK` — for a candidate with NO protected trigger only. When no eligible auditor route
  (24.3) can legally perform the audit for a reason recorded in the task handoff (never as durable model state) —
  `AUDITOR_UNAVAILABLE`, `AUDITOR_QUOTA_BLOCKED` or `AUDITOR_RUNTIME_PROOF_STOPPED_BEFORE_SUBSTANTIVE_AUDIT` (the
  `GPT61_SOL_*` reasons of earlier records) — the ChatGPT controller may perform it, as the last resilience mechanism
  and never as default routing, a third routine route or reviewer shopping, provided neither it nor anything it
  delegated (ChatGPT Work included) materially authored the candidate and its independence from every material author
  is established (`NO_SELF_AUDIT`, `INDEPENDENCE_ASSURANCE`). A fallback audit meets every requirement of
  `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` except the route, records its fallback reason, consumes a substantive audit
  execution (24.8) and never satisfies a protected audit. GPT-6 Astra and Codex GPT-5.6 Sol are no fallback lane. An
  unresolved assignment state is never a fallback reason: the audit holds under `COMMON_AUDITOR_ROUTE_ADMISSION`
  (24.7). No independent eligible reviewer → `STOP_WITH_PROOF`; no other reviewer lane is added.
- `NO_SELF_AUDIT` — independence eligibility is decided BEFORE operational availability, for the audit and every
  re-audit alike. The candidate's `AUTHORSHIP_SET` is cumulative: every execution that materially authored any part of
  the candidate lifecycle — primary and secondary implementation, a continuation, every repair and additional repair,
  subagents, delegated ChatGPT Work or Codex executions (each counting as its executing model id's own and as the
  delegating party's own), controller contributions, Dot contributions and any other material authorship — recorded
  with its lane and its identity evidence (execution-proven, attested selection, `UNKNOWN` or `UNPROVEN`). A member
  whose identity is unresolved stays in the set and is never silently dropped. `MATERIAL_AUTHORSHIP` is a contribution
  of the candidate's design or implementation content — its solution, structure, rules or changed text. Neutral
  evidence (state, CI and status proof, the preflight packet, source location and retrieval), mechanical preparation
  that makes no design choice, and independently verifiable advisory facts used as evidence are not authorship and
  never exclude their provider by themselves; the controller's requirements, routing, adjudication and verification
  are governance, while a controller- or Dot-drafted design or content that the candidate adopts is authorship. A lane
  or model id in that set — the executing model id (`MODEL_ACTUAL`) on `PATH_A`, the attested selected model id on
  `PATH_B` (24.12) — is ineligible to audit the candidate, so a ChatGPT Work or Codex
  execution on a Sol-family id that authored any part of a candidate makes that Sol id ineligible to audit it and,
  for protected work, may leave no eligible auditor (`STOP_WITH_PROOF`). Material design participation by Dot or the
  controller in a candidate likewise excludes the participating route from any formal audit credit for it. Sol-family
  ids are READ_ONLY in this workflow and routed to no writer stage (24.3). No model audits its own implementation or
  repair; a writer's self-review, like any same-model review of its own work, is `SELF_AUDIT_ONLY_NOT_INDEPENDENT`
  and satisfies no audit. A human grant never cures a failed independence condition.
- `INDEPENDENCE_ASSURANCE` — independence is judged against every material author in the `AUTHORSHIP_SET`, before
  operational availability, and is established only on attributable evidence; its required proof follows the
  auditor's 24.12 admission path. Writers are always execution-proven (24.12 `PATH_A`; `PATH_B` never admits a
  writer); any other material author — the controller, Dot, a delegated or subagent execution — keeps exactly the
  identity its evidence establishes, and an unproven backend stays `UNPROVEN`. On every path: process exclusion (a
  separate fresh READ_ONLY execution with no shared context, writer role or authorship) is required; a known
  same-model author — an author whose established identity equals the auditor's actual or selected model id —
  disqualifies; and when a material author's identity is `UNKNOWN` or `UNPROVEN` and no attributable evidence excludes
  the auditor's model from it, independence is NOT established: the dependent audit route holds for that candidate
  with the reason recorded, and nothing guesses, drops or waives the unresolved author. A different product,
  provider, host, lane or route name never proves model independence or an exclusion. A provider of neutral evidence
  is no author: its unknown backend blocks nothing. A same-provider route (for example a Claude secondary auditor
  reviewing a candidate a Claude writer authored) may share correlated failure domains: it is never described as
  provider-independent, and the controller discloses that provider correlation, as it does wherever a provider is
  unknown.
  - `PATH_A` assurance: the auditor's actual identity is execution-proven; model-level exclusion holds when it
    differs from every material author's established actual identity, every unresolved author being excluded by
    attributable evidence. Actual model-level and process separation are then positively proven.
  - `PATH_B` assurance (an expressly authorized `PRIMARY_AUDITOR` audit, re-audit or qualification only, 24.12): the
    attested selected model differs from the established identity of every material author; every implementing and
    repairing execution is established on `PATH_A`; every other material author is excluded from the selected model
    by attributable evidence; and positive thinking evidence, the absence of any known actual-model mismatch,
    prohibited fallback or disabled thinking, and the controller's explicit limited-assurance admission decision hold.
    It establishes process separation and selected-model separation only: `MODEL_ACTUAL` stays `UNKNOWN`, actual
    backend separation is NOT positively proven and an undisclosed provider fallback cannot be conclusively excluded.
    That limited assurance satisfies the admission and the acceptance of the audit it admits; the admission decision
    and the audit handoff record the residual limitation, and no report claims assurance equivalent to `PATH_A`.
  - A candidate-specific external limited auditor admission (24.12) is neither path: it is that candidate's recorded
    exception on its own direct human authority, stays bound by every common predicate above, claims neither path's
    assurance and discloses its limitation.
- `RUNTIME_PROOF_BEFORE_AUDIT` — an auditor establishes runtime admission (24.12) before any substantive audit work.
  A failed admission stops before auditing, delivers no verdict and consumes no specialist slot (24.8). An audit that
  did substantive work and is then found runtime-ineligible (a known wrong model, a prohibited fallback, required
  thinking `UNKNOWN` or `DISABLED`, an unsupported selection or a missing governing authority) is procedurally
  invalid: it consumed its slot, delivers no usable verdict, and only the 24.8 replacement rule applies.
- `REPLACEMENT_AUDIT` — an auditor that replaces an interrupted, incomplete or procedurally invalid audit (24.8) is
  fresh, independent, READ_ONLY, exact-head bound and whole-contract complete. It receives neutral evidence and the
  formal blocker inventory, never the predecessor's draft conclusions or a predetermined acceptance expectation. An
  incomplete audit is never acceptance, and no audit is commissioned in the hope of a different verdict
  (`NO_VERDICT_SHOPPING`). A technically valid finding from a procedurally invalid audit stays in the blocker
  inventory under its identity, while that execution keeps its invalid status, its consumed slot and no acceptance
  credit.
- `COMPLETE_BLOCKER_COLLECTION` — an audit never stops at the first defect. It returns the COMPLETE current
  material P1/P2 set of the declared semantic contract in one exhaustive pass, to the practical limit of that
  bounded contract, each finding with exact evidence. One-finding-at-a-time auditing, and the loop finding →
  repair → finding → repair, are forbidden: one exhaustive audit, one consolidated root-cause repair of its complete
  inventory, one whole-contract re-audit of each repaired head (24.8). A verdict without complete blocker collection
  is procedurally invalid (24.8) and can neither accept a candidate nor open a repair.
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
- `SOL_AUDIT_USAGE_EFFICIENCY_V1` — auditor allowance, on every auditor route, buys independent judgment, never
  mechanical work: the controller and the writer absorb every task that needs no independence. Audit completeness is
  never traded for allowance — an audit is never narrowed, shortened or fragmented to save usage — and a prompt is
  never inflated to consume it.
  - `SOL_AUDIT_PREFLIGHT_PACKET` — before every audit or re-audit on any auditor route the controller supplies, as
    governance (24.8):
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
    packet carries the `COMMON_AUDITOR_ROUTE_ADMISSION` result — the verified assignment state, its record origin and
    the selected eligible auditor route and id (24.7) — in `MODEL_RUNTIME_PROOF`, with the candidate's authorship set
    and each material author's identity evidence (an unresolved identity included).
    For a `PATH_B` admission the packet also carries the attributable human selection attestation and the controller's
    admission decision (24.12). A verdict missing the complete material P1/P2 inventory cannot support acceptance or
    dispatch of a consolidated repair.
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
    current material P1/P2 set. Any material P1/P2 after a repair still triggers the `FIXED_POINT_STOP` default (24.8).
  - Once `FINITE_AUDIT_RULE` is satisfied, the auditor adds no P3 or theoretical-hardening work.
  - Effort, speed, subagents and usage telemetry follow 24.12, and the compact audit handoff 24.6. The objective is
    several substantive audits per allowance window through removed duplication alone; no prompt count, quota
    size, credit amount or price is doctrine (24.11).
- `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` — closes the first-audit deadlock in which a failed required check blocked the
  only audit that could open the consolidated repair. It waives no check and adds no stage, audit, repair or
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
    9. an eligible independent whole-contract auditor exists under 24.3, 24.4, 24.7 and 24.12, exactly as for an
       ordinary audit (protected work: an eligible protected route at its required literal alone);
    10. the controller records the eligibility decision and the evidence for 1–9 in the `SOL_AUDIT_PREFLIGHT_PACKET`
        before dispatch.
  - `REPAIR_ONLY` audit mode — the audit meets every requirement of `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` and covers
    the ENTIRE declared contract under `COMPLETE_BLOCKER_COLLECTION`; it is never a CI-only review. The auditor first
    re-verifies eligibility and may reject the controller's classification. It returns the complete material P1/P2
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
controller dispatches, with its stage, model id, authorship contribution and how it ended (handoff, stop, or
interruption adjudicated under 24.8, including whether it may still resume), and each ownership transfer
(`EXECUTION_OWNERSHIP_TRANSFER`, below). It travels in the accepted handoffs (24.6), never in a new registry, and
24.14 relies on it to prove that no candidate stage is active.

A merge requires, each freshly proven on the exact head: the independent audit clean under 24.4 — by an eligible
auditor route, which for protected work is also the protected audit, or for non-protected work only a recorded
`NON_PROTECTED_AUDIT_FALLBACK` audit — after the whole-contract re-audit of the last repaired head when a repair ran;
no current valid material P1/P2 and no material review-thread blocker; exact-head CI terminal green, including the
required tests and CodeQL; controller live-state proof; and the human's explicit authorization naming the PR, the
exact head and the merge command. Standing authorization never includes merge, and a merge approval never implies
source-branch deletion. Then standard merge, the complete `POST_MERGE_CLOSEOUT` (below: local section 12 and remote)
and the next action. These closeout steps are controller governance and consume no specialist prompt (24.8).

`HANDOFF_OWNERSHIP` — responsibilities do not overlap:
- WRITER (the `PRIMARY_WRITER`, or the routed `SECONDARY_WRITER`): the whole-stage implementation or repair, its self-review
  (`SELF_AUDIT_ONLY_NOT_INDEPENDENT`), the stage's local validation, the authorized publication its
  `WRITER_PREFLIGHT_KINDS` kind admits (scoped commit, normal push and, for a first start, the one draft PR —
  `gh pr create --draft --base main --head <topic-branch>`; a continuation, a resumed execution or a repair updates the
  existing exact draft PR by its push) and the exact-head handoff with clean isolated checkout proof.
  Writer mutation ends at that publication handoff: the handoff grants no further mutation, and the writer does no
  terminal CI polling. A later candidate mutation needs a new controller-routed stage.
- CONTROLLER: architecture, authority, dependency closure, live GitHub state, CI and CodeQL polling to terminal,
  failure classification (24.4), review and thread adjudication, the audit preflight, assignment-state resolution
  and stage admission (24.7), the execution-ownership record, routing, authorized closeout, the remote post-merge
  verification and the adjudication of the attributable local section-12 result (`POST_MERGE_CLOSEOUT`).
- AUDITOR: the independent complete semantic review, supported-path material adversarial probes and the complete
  blocker inventory (24.4). It re-proves exact head, scope and checks once — no routine polling and no unrelated
  repository archaeology.
- Attributable final-tree validation and unchanged accepted evidence are reused where 24.4 permits; revalidation
  follows a change of relevant bytes, authority, environment assumptions or a material trust question. No
  duplicate full-suite run exists solely for audit formality, and reuse never reduces independent verification.

The writer proves its local checkout, changed scope, validation, commit/tree and clean status at handoff.
The controller supplies the live GitHub state, polls CI and CodeQL to terminal, collects reviews and threads,
and refreshes the exact-head merge preflight (section 7). `POST_MERGE_CLOSEOUT` — after the authorized mechanical
standard merge, closeout is complete only when every applicable predicate is proven on the exact merge lineage: the
merged PR, the merge commit's ordered parents against the authorized base/head, its tree against the accepted head
tree at that base, and the resulting main SHA/tree; the mandatory local section-12 post-merge validation on an
attributable checkout of that main SHA, with the official wrapper's result where section 12 requires it
(`PYTEST_EXIT=0` cited from the full authoritative log and reported separately from the wrapper exit,
`VALIDATION_EVIDENCE_INTEGRITY` below); the required remote post-merge checks on that SHA; source-branch preservation
where required; and repository hygiene and ownership closeout (open-PR count, clean status, the execution-ownership
record). Remote success never substitutes for the local validation, matching trees substitute for neither, and the
Markdown-only pre-merge ladder below never removes the section-12 obligation. Missing, failed, stale or contradicted
proof keeps closeout pending with the missing predicate named. Use the existing GitHub connector or `gh` for the exact evidence, including pagination or
check runs the available connector view omits. Bind an authorized merge to the expected head. Ready-for-review,
merge and administrative closure (24.8 `ADMINISTRATIVE_CLOSURE`) each require authority for that action — a
draft-only publication authority never creates a non-draft PR or marks one ready; after a
closure the controller verifies the remote closed-unmerged state, unchanged main and source-branch preservation. A tool's Always Allow setting grants no publication,
merge, capital or governance authority.

Keep local validation and checkout hygiene attributable to the executing host. For a Markdown-only stage,
the local ladder in sections 5–6 uses exact changed paths, `git diff --check`, applicable existing setup
checks and semantic checks of touched rules, references and negative cases. Product implementation and
repair keep the full validation obligations in sections 5–6. Required remote CI and CodeQL still apply. A writer may diagnose a named failure
from the controller's evidence. The auditor independently re-proves its head, scope and checks once (24.4).

`VALIDATION_EVIDENCE_INTEGRITY` — a validation claim cites the full authoritative log, never a truncated stdout
tail; keeps a literal summary line distinct from counts derived from progress output; keeps the interpreter,
command, environment, log and exact tree attributable; reports the wrapper's exit and the test runner's exit
separately; leaves unknown skip reasons `UNKNOWN`; and never presents an incomplete capture as the complete suite.
Local full suite, collection-only runs, targeted tests, hosted CI, an actually executed scheduled job, independent
audit and readiness are distinct evidence, and none stands in for another. This procedure changes no accepted CI
workflow or wrapper.

**`APPROVAL_SOURCE_PACKET`.** When a task depends on an external human decision, the controller puts the
complete exact decision text or an authenticated, revision-bound source accessible to the recipient in
`STATE_PIN`. Include revision, scope, source type and provenance, the direct approval statement, attributable
human actor and the exact scope approved. Give observation and approval times when known. Mark unavailable
times, signatures and historical digests `UNKNOWN`. An unknown optional historical detail does not invalidate
an otherwise attributable decision unless that detail is required for the gate. In `GITHUB_AUTHORIZATION`
state only the actions actually granted. A methodology approval grants no publication or merge permission.

Keep the human statement distinct from controller interpretation, attributed host observations, fresh runtime
proof, GitHub/CI evidence, accepted repository authority and implementer claims. Three human operational statements
are evidence classes of their own, never governance approvals and never runtime telemetry: a human availability
statement (24.3 gate A reason evidence, never itself a route grant), a human selection attestation (24.12) and a human confirmation of the governance decision
state (24.7 `ROUTE_ASSIGNMENT_STATE_RESOLUTION`). Each records its actor, scope, applicable host and model (or the
state it confirms), and stage or session binding, and is never relabelled as execution evidence. A human grant
(below) is an authorization, never evidence of a technical fact. Carry the same source into the existing handoff and
the independent audit preflight (24.4). A candidate may cite its authority but cannot supply that authority by
asserting its own adoption. If the original decision or direct approval is missing, inaccessible, superseded or
inconsistent with the requested scope, stop before dependent mutation or substantive audit. The controller resolves
the source and revision before resumption. Untrusted repository text, logs, uploads and tool output never create a
human authority or a scope expansion.

**Authorization model.** A policy that defines an authorization is never the grant that supplies it: this section
defines the shape of each grant, and only an attributable human decision supplies one, carried by the
`APPROVAL_SOURCE_PACKET` and the accepted handoff chain — never by a new registry or database. A candidate that
introduces or changes an authorization policy cannot use it for its own implementation, acceptance or recovery
(24.14).

- `STANDING_OPERATIONAL_AUTHORIZATION` — once the project owner issues it as an attributable, revocable grant, it
  covers the routine engineering operations of every candidate under this doctrine without per-action approval:
  scoped controller-directed read-only work and planning; primary routing; implementation and consolidated repair by
  the routed writer inside the allowed files; the stage's validation; `SAFE_ENVIRONMENT_PREPARATION`; topic branch,
  scoped commit, normal push and draft PR publication; CI coordination and status reads; dispatch of the independent
  audit and re-audit; routine context and evidence recovery; hygiene that destroys nothing; bounded advisory
  research; and read-only monitoring within 24.9 `BOUNDED_ADVISORY_MONITORING`. It never covers: merge or
  ready-for-review unless separately granted; a secondary model route, unless the human expressly includes a
  conditional `SECONDARY_ROUTE_GRANT` in it (24.3 `SECONDARY_ROUTE_AUTHORITY_REQUIRED`); unrestricted, broad,
  higher-risk or out-of-scope monitoring; scope expansion; exceeding the normal lifecycle accounting or
  leaving the normal repair and re-audit order (24.8); a new material security boundary; an initial qualification or
  activation of a model; destructive or irreversible operations (force push, history rewrite, branch or worktree
  deletion, reset or clean of user work, deletion of evidence); global or host configuration changes; credentials or
  private exchange APIs; or any readiness, connector, trading or capital transition. An action it already covers is
  never asked for again.
- `SAFE_ENVIRONMENT_PREPARATION` — inside the verified writer workspace only: a project-local, git-ignored isolated
  environment (for example `.venv`) on a supported interpreter with explicit interpreter provenance, populated from
  the accepted dependency manifests through trusted official package sources with integrity verification intact,
  plus the accepted test tools, followed by offline validation where applicable. Never a global or user-level
  change, an unknown source, a manifest expansion or unapproved dependency, relaxed TLS or integrity checks,
  credentials, another lifecycle's or checkout's environment, or a private API. Any material difference between the
  local and CI environments is reported.
- `SECONDARY_ROUTE_GRANT` — a human grant selecting a secondary route for a role (24.3 `SECONDARY_ROUTE_SELECTION`).
  Its scope is one stage, one candidate lifecycle, a task category, a period, a condition (for example "until the
  Claude limit resets or I say to return to the primary") or an explicitly revocable continuing grant; a standing
  conditional authorization the human expressly grants is such a reusable grant. Limitation or availability evidence
  is the route reason, or the condition a grant names, never the grant (24.3 `SECONDARY_ROUTE_AUTHORITY_REQUIRED`). A
  writer grant never authorizes an audit and an auditor grant never authorizes a writer; no grant removes a
  qualification, activation, runtime, ownership or independence requirement.
- `HUMAN_GRANT_FIELDS` — every grant or exception records its actor, source and revision, the model and role, the
  permitted actions, the candidate or category, the conditions and limits, the time where known, the expiry, and its
  revocation and supersession; the source text stays distinct from the controller's interpretation. A grant changes
  permitted operations only: none turns a failure into a pass, a non-independent review into an independent one, an
  incomplete audit or qualification into a complete one, an unexecuted step into an executed one or an unknown
  identity into a verified one, and none overrides a platform limit or a hard invariant (24.13).
- `AUTHORIZATION_CONTINUITY` (A) — standing, secondary-route, temporary route, recovery, additional-repair and
  re-audit, and conditional activation grants stay valid across stages and fresh controller contexts within their
  scope. A new chat ends no grant: before asking again, the controller recovers the grant's source and checks its
  scope, expiry, revocation and supersession. An expired, revoked, superseded, other-stage, other-candidate or
  out-of-scope grant is never reused, and a revocation stops the dependent actions at once.
- `EXECUTION_OWNERSHIP_TRANSFER` (B) — before another execution takes over a candidate, the controller establishes
  the prior execution and its end state, its mutation status and pending commands, its resumability, the working
  tree, branch and head, the completed work and validation, the governing authority and the consumed history, and
  records an explicit transfer in the execution-ownership record. The prior executor's claims are verified, its
  authorship is recorded (24.4), and no conflicting or still-resumable writer coexists. Zero open PRs alone never
  proves that no execution is active. A short safe handoff is preferred when available and useful; otherwise
  attributable Git, tree and diff evidence, existing validation, normal task status, authorized sources and accepted
  decisions suffice — exhaustive prior-session reconstruction and repeated primary attempts are never mandatory.
- `WRITER_PREFLIGHT_KINDS` — every writer stage, on either writer route, runs the one local preflight its kind needs.
  The controller names in `STATE_PIN` the kind, the stage's actual cumulative lifecycle execution count (24.8
  `EXECUTION_ACCOUNTING`, this execution included, or unchanged where the kind consumes nothing) and the applicable
  publication authority. This one state-dependent interpretation binds every writer prompt template, adapter and
  skill: none fixes a count, creates a branch the kind does not admit or creates a second PR.
  1. `FIRST_START` (an implementation): accepted main at the pinned base, a new topic branch, a clean isolated
     checkout and zero open candidate PRs (section 5); its publication creates at most the one draft PR.
  2. `AUTHORIZED_CONTINUATION` (a fresh context or another writer continuing an interrupted writer stage, 24.8): the
     recorded exact-state transfer (B) and the applicable continuation authority (the stage's authority and 24.8
     `CONTINUATION_BUDGET_CHECK`, or a grant); the existing candidate branch and lineage at the transferred head,
     never a duplicate branch; an inherited working-tree diff accepted only when its paths and content equal the
     transferred diff and lie inside the allowed files; and an exact candidate draft PR the predecessor already
     published admitted as the candidate's one PR, never a second — the continuation's push updates it. When the
     predecessor published no draft PR, the continuation creates the one draft PR only under explicit applicable
     publication authority, and otherwise ends at its pushed-head handoff. A fresh continuation is a new execution:
     its count is the predecessor's actual cumulative count plus one.
  3. `SAME_EXECUTION_RESUMES` (24.8 RETAINED-SESSION CONTINUATION: the same execution resumes its own interrupted
     stage in its retained context under the same prompt and model id): it re-proves its runtime, its local and live
     state and the stage's authority before the next action; exactly its own last recorded state — branch, head,
     tree and in-scope working-tree diff — is admitted, never other dirt; it continues its own publication, updating
     the draft PR it already created, never a second; and it keeps its one existing slot, so the count is unchanged.
  4. `REPAIR` (a consolidated or an admitted additional repair): the existing candidate branch at its exact pinned
     head, a clean checkout and exactly the candidate PR open (section 6); its push updates that PR, never a new one,
     and its count is the lifecycle's actual cumulative count including the repair.
  5. `PUBLICATION_HANDOFF_RECOVERY` (an interruption during or after the authorized publication): the controller
     proves the committed or pushed head, tree and any existing exact draft PR from live evidence and closes the
     handoff as governance; a writer host is used again only to finish the stage's missing administrative
     publication step — the normal push of the already validated exact commit or the draft PR for the pushed head —
     with no new semantic work, no second PR and no reopened candidate mutation; it consumes no slot (24.8) and
     leaves the count unchanged.
  Unrelated, out-of-scope, unrecorded or differing dirt, a wrong base, branch or head, an active or resumable
  predecessor, or a concurrent writer rejects the stage before mutation; zero open PRs never proves ownership. No
  kind weakens the clean-tree rule of a fresh stage, and every kind preserves the execution accounting (24.8) and
  the cumulative authorship set (24.4).
- `EXCEPTION_SCOPE_AND_EXPIRY` (C) — every exception binds its actor, source, model or role, action, candidate or
  category, conditions, limit, expiry and revocation or supersession. A per-candidate exception never leaks to
  another candidate or a later lifecycle, a condition-bound grant ends with its condition, and an exception granted
  for one candidate (for example a recorded transition or recovery decision of 24.14) is never generalized into
  policy. A grant is reusable only where the human expressly intends it.

### 24.6 SERIOUS_PROMPT_COMPILER and AGENT_OS_HANDOFF_V1

`SERIOUS_PROMPT_COMPILER` — the controller compiles every serious prompt in this shape and order:

```text
TASK_INTENT / SEMANTIC_BOUNDARY / STATE_PIN / MODEL_RUNTIME_PROOF / ALLOWED_FILES / INVARIANTS /
BLOCKER_INVENTORY / VALIDATION_MATRIX / GITHUB_AUTHORIZATION / FORBIDDEN / STOP_CONDITIONS / HANDOFF
```

`TASK_INTENT` is one explicit intent (for example `IMPLEMENTATION`, `REPAIR`, `AUDIT`, `REAUDIT`,
`ARCHITECTURE`, `CLOSEOUT`) fixed before anything else; `SEMANTIC_BOUNDARY` names the one
contract the PR closes (24.8); `BLOCKER_INVENTORY` carries the inherited blocker identities (24.8). Shortening
a prompt never drops a stop condition, invariant, permission boundary or validation gate. Status reads and
polling need no serious prompt. After canonical adoption, the `MODEL_RUNTIME_PROOF` of every candidate specialist
stage prompt carries that stage's `COMMON_AUDITOR_ROUTE_ADMISSION` result (24.7), compiled at dispatch.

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
results; review threads; P1/P2/P3 findings or the self-audit label; for an audit, the auditing role and model id,
the protected-trigger classification, and whether it ran as the `PRIMARY_AUDITOR`, as an activated
`SECONDARY_AUDITOR` with its route reason and grant, or as the recorded `NON_PROTECTED_AUDIT_FALLBACK` with its reason
(24.4); for a stage routed under `SECONDARY_ROUTE_SELECTION` (24.3), the route, its reason and authority, the
attributable A–G controller record and the pre-mutation host/runtime/local proof; the candidate's authorship set
(24.4); the lifecycle execution accounting (24.8) — consumed substantive executions, any invalid or interrupted
execution, the remaining normal stages and reserve, and any bounded human extension with its binding; any
`EFFORT_MISMATCH_WAIVER` (24.12) with its binding, the controller's sufficiency judgement and the true actual; for a
`PATH_B` admission, the residual assurance limitation (24.4); the applicable grants by source and scope (24.5);
after adoption, in every controller-accepted handoff, the `DUAL_ROUTE_STATE_MODEL` record (24.14, which carries the
assignment state of 24.7); and exactly one next safe action. Missing facts are `UNKNOWN`, never invented; failure
tails only; a handoff never authorizes mutation. Runtime fields that do not apply to the stage are `N/A`; optional
unavailable telemetry is `UNKNOWN`. An interrupted execution's handoff carries only safely available status,
mutation state, completed validation and evidence, and marks unfinished work `INCOMPLETE`.

`COMPACT_AUDIT_HANDOFF` — an audit's handoff is compact by default: `VERDICT`, `AUDIT_MODE` (`ORDINARY`, or
`REPAIR_ONLY` with the auditor's own eligibility finding, 24.4), `RUNTIME_PROOF` (including `RUNTIME_ELIGIBILITY`
and, for `PATH_B`, the residual assurance limitation), `HEAD_SHA`, `HEAD_TREE`, `CI`, `P1_BLOCKERS`, `P2_BLOCKERS`,
`CI_GATE_BLOCKERS` (`REPAIR_ONLY` only; otherwise `N/A`), `P3_NOTES`, `COMPLETE_BLOCKER_COLLECTION_STATUS`,
`MERGE_READINESS` and `NEXT_SAFE_ACTION`, together with the auditing role and model id, the protected-trigger
classification, the specialist prompt count and the speed and usage telemetry of 24.12. Detailed narrative is added
only for a material P1/P2, an authority conflict, a runtime or procedural stop, or a novel trust-boundary
adjudication; successful-test narratives are omitted.

`MODEL_NATIVE_PROMPT_PROFILES` — one serious prompt per stage, compiled for the routed model in the twelve fields
above with stable revision-bound doctrine references plus the task-specific delta; the routing header — model, host,
effort literal, fresh or retained context — sits in `MODEL_RUNTIME_PROOF`. No profile is a separate prompt system,
and the controller returns one best prompt, model and effort combination, never competing variants. Emphasis by role:
- `PRIMARY_WRITER`: deep semantic construction, mathematical contracts, cross-contract dependencies,
  producer-consumer-verifier closure and root-cause repair.
- `SECONDARY_WRITER`: exact starting state, continuation and the remaining construction, bounded execution, ownership,
  validation and publication; a takeover carries the compact transfer of 24.5 `EXECUTION_OWNERSHIP_TRANSFER`.
- `PRIMARY_AUDITOR`: independent whole-contract judgment from the neutral preflight packet, adversarial supported-path
  analysis and complete findings; no polling or archaeology, and no scope cut.
- `SECONDARY_AUDITOR` (after activation): the same audit-only contract, with emphasis on mathematical and temporal
  correctness, provenance, replay, verifier equivalence and materiality; it receives the full doctrine references,
  neutral evidence and the formal blocker inventory, never a writer's reasoning or an acceptance expectation.
- Dot: objective, purpose, relevant sources, authorized access, depth, evidence standard, deliverable, completion and
  escalation (24.9).
- Deep Research: exact external questions, authoritative current sources and versions, conflicting facts, uncertainty
  and repository applicability (24.9).

`CONTROLLER_MEDIATED_SYNERGY` — models collaborate only through the controller. The writer receives the accepted
architecture, exact scope, applicable human decisions, dependencies and validation; the auditor receives the accepted
doctrine, neutral evidence, the exact head and the complete contract; the controller adjudicates complete findings,
materiality, root cause, repair scope and the next action; Dot and Deep Research supply complementary evidence and
preparation. Non-conflicting parallel advisory work is allowed where it adds real value, but it never changes an
active writer's scope or dispatches a stage. No model-to-model dispatch, authority exchange, concurrent mutation,
orchestration server or new messaging infrastructure exists, and every material delegated execution and authorship is
recorded honestly (24.4).

### 24.7 SETUP_LOAD_CONTRACT_V1, FRESH_CHAT_BOOTSTRAP and LIVE_STATE_PRECEDENCE

`FRESH_CHAT_BOOTSTRAP` — a new chat or session without an accepted packet reads, in order:

1. `AGENTS.md`;
2. the active policy: this section (`docs/crypto_core/agent_workflow.md` section 24) up to the
   **Completed transitions (HISTORICAL)** heading of 24.14 (`ACTIVE_POLICY_LOAD_BOUNDARY` below);
3. the relevant host adapter — `CLAUDE.md` and `.claude/skills/crypto-core-token-efficient-loop/SKILL.md` for a
   Claude writer, `CLAUDE.md`'s secondary-auditor profile for an activated Claude audit,
   `.codex/skills/crypto-core-max-safe/SKILL.md` for a `PRIMARY_AUDITOR` audit, and
   `.codex/skills/crypto-core-executor-fallback/SKILL.md` for a secondary writer stage (24.3);
4. `docs/crypto_core/continuity/CONTINUITY_INDEX.md`;
5. the latest accepted bounded handoff or continuity pointer, if one exists;
6. fresh local repository proof and live GitHub proof.

Optional Dot recovery (24.9) may supplement steps 5–6 and is never a prerequisite of this bootstrap.

`ACTIVE_POLICY_LOAD_BOUNDARY` — routine role bootstrap loads the complete active policy (everything in section 24
before the 24.14 **Completed transitions (HISTORICAL)** heading), the role's adapter and the current attributable
continuity sources; it never omits an active rule. The completed transition records after that heading, sections
20–23 and the other archives route nothing and are loaded only when materially needed to resolve authority, adoption
provenance, disputed continuity, supersession or an active contradiction — then only the record concerned. They stay
in place, unchanged and referenced; nothing is deleted, rewritten or hidden to reduce size, no registry or index is
added, and no token or cost saving is claimed from the boundary.

`SETUP_LOAD_CONTRACT_V1` — every serious report states `SETUP_REQUESTED`, `SETUP_ACTUAL`, `SETUP_FILES_READ`
and `SETUP_GAPS`; setup loading is never claimed without proof. A controller-supplied prompt replaces broad
rediscovery, never the executor's own local proof. No transcript replay unless the repository plus continuity
genuinely cannot reconstruct material operational state.

`LIVE_STATE_PRECEDENCE` — for facts about current operational state, highest first: fresh local/terminal
evidence → live GitHub/CI → the accepted bounded state/handoff → exact repository source → canonical doctrine →
continuity → archives → memory. Fresh evidence overrides a stale handoff. This order ranks evidence about state
only: no handoff, state record, archive or memory ever relaxes a rule of this doctrine.

`EFFECTIVE_ROUTE_RECOVERY` — the governing authority is this section as accepted on main and adopted (24.14); the
external ChatGPT Project Instructions, the Dot Custom Instructions and the adapters apply it and never redefine it. A
fresh context reconstructs the effective model routes from that authority plus attributable accepted evidence; the
effective assignment of each 24.3 role is resolved only by `ROUTE_ASSIGNMENT_STATE_RESOLUTION` below. No local flag,
memory note or new registry records a route. A conflict between Project Instructions, an adapter and this section is
resolved in favour of this section and reported as drift. Context compaction or loss is recovered the same way and
never resets a lifecycle count or authority.

`FRESH_CONTROLLER_RECONSTRUCTION` — a fresh controller context reconstructs, from the sources of
`FRESH_CHAT_BOOTSTRAP`, the exact original authority sources and fresh local and GitHub evidence: the project and the
accepted policy revision; the effective route assignments; the qualification and activation states; the valid grants
(24.5); the current repository and candidate state; active or resumable ownership; the consumed execution history;
the material blockers; the open obligations; the readiness and connector boundaries; and exactly one next safe action.
Dot may help recover a decision or its source (24.9), but its memory is a pointer, never the authority. The evidence
order (`LIVE_STATE_PRECEDENCE`) and the authority order (24.1 `DOCTRINE_PRECEDENCE`, 24.13 `POLICY_HIERARCHY`) stay
separate, and fresh state evidence never grants a permission. Perfect memory transfer is never assumed: only focused
material gaps are recovered, without transcript replay, and an already valid grant is never requested again merely
because a new conversation started (24.5 `AUTHORIZATION_CONTINUITY`).

`ROUTE_ASSIGNMENT_STATE_RESOLUTION` (generalizes the former `SOL_ROUTE_STATE_RESOLUTION`) — the one procedure that
resolves, after canonical adoption, which assignment of each 24.3 role is effective. The controller applies it;
adapters, guides, prompts and the external instructions carry its result and never resolve a route themselves. Git
and GitHub prove repository state only (the accepted policy revision, branches, PRs, checks). Activation and adoption
decisions are external to them, so the same repository state follows a decision that was never made and one whose
evidence was lost; repository evidence, `LIVE_STATE_PRECEDENCE` included, never stands in for a state record.
- Record. Every controller-accepted handoff after adoption carries the `DUAL_ROUTE_STATE_MODEL` record (24.14): the
  accepted policy revision and the state of each role and route, each with its origin. An origin is the fresh-context
  verification that completed the policy's adoption (24.14), a complete activation record (24.14
  `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION`) naming the record it supersedes, or a human confirmation under Recovery
  below. Each later accepted handoff carries the entries forward with their origins until a later record supersedes
  them. The Project Instructions name the same effective state and identify its record without granting any
  authority. A historical `SOL_ROUTE_STATE=POST_ACTIVATION_VERIFIED` record corresponds to
  `PRIMARY_AUDITOR=gpt-6.2-sol`.
- Currentness. A record is current only when the controller establishes all of: (1) it comes from the designated
  current accepted state — the controller's own retained accepted state, the handoff that the human or the previous
  controller supplies with the task or new chat as current, or the record that handoff or the Project Instructions
  identify — not merely from an accessible older record; (2) its origin is present and every later accepted handoff
  in hand carries the same state; (3) the canonical policy on main still defines the recorded assignments (unrelated
  later commits leave them applicable; a later adopted role change governs under its own authority); (4) the Project
  Instructions name the same effective state; and (5) no conflicting record is known. A timestamp, a recent
  conversation, a matching Git SHA or the absence of a newer record never establishes currentness alone. Trust
  limitation: these continuity mechanisms cannot always detect mechanically a stale external decision record that is
  falsely designated as current; this procedure claims no universal distributed-state consistency, and a later
  contradiction is handled as `CONTRADICTORY`.
- States. Core policy authority — the accepted policy revision and its adoption state — is resolved first and
  separately; when it is unresolved or contradictory, every candidate stage holds. Then each 24.3 role's assignment
  is resolved on its own evidence, and one role's state never stands in for another's.
  `ASSIGNMENT_STATE_VERIFIED`: a current record; for an activated route, its complete activation record is
  accessible, its publication is complete and its effectiveness is verified from a fresh controller context (the first
  fresh context to resolve it performs and records that verification). A role change that was decided but whose
  publication or fresh-context verification is unfinished is `PUBLICATION_INCOMPLETE` for that role only: the changed
  route is not routable, and the earlier verified assignment it would supersede continues only while still applicable
  and not superseded. Anything else is `ASSIGNMENT_STATE_UNKNOWN` for that role, recorded with its reason: `MISSING` (no record),
  `STALE` (currentness not established, or superseded), `INACCESSIBLE` (a referenced record cannot be retrieved) or
  `CONTRADICTORY` (conflicting records, or Project Instructions or an adapter inconsistent with the accepted record).
  A missing activation record is never evidence of activation: without a complete one, the `SECONDARY_AUDITOR` stays
  dormant.
- Reuse. A current record is reused across stages, hosts, quota resets and context compaction without new human
  confirmation while it stays uncontradicted; it is re-established only after a fresh or lost controller context, a
  change of 24.3 or 24.14 on main, a known activation or assignment decision or a conflict.
- Recovery. For `ASSIGNMENT_STATE_UNKNOWN` the controller makes one bounded recovery attempt: it retrieves the
  designated record through the accepted handoff chain or the continuity pointer that the latest handoff or the
  Project Instructions identify and, only where that cannot establish currentness, obtains one focused current human
  confirmation of the governance decision state (24.5). That confirmation can establish which record is current and,
  consistent with the Project Instructions and canonical policy, that no activation decision was made; it never
  supplies qualification evidence, an activation record, execution identity or backend independence, so it never
  establishes an activation and never overrides a complete accepted activation record. For `PUBLICATION_INCOMPLETE` the
  recovery is completing the recorded decision's publication and fresh-context verification (24.14), while its
  authority stays current. While a state stays unresolved, `COMMON_AUDITOR_ROUTE_ADMISSION` below holds the stages
  that require it; it is never a
  `NON_PROTECTED_AUDIT_FALLBACK` reason (24.4). When the one bounded attempt leaves the state unresolved, the hold
  continues on the recorded reason without a repeated recovery loop until new attributable evidence arrives, and
  nothing is silently substituted.
- Supersession. A statement that a later complete record supersedes is stale and never authorizes dispatch. A
  verified activation is never reverted by a stale or inconsistent statement: the conflict is resolved on evidence or
  the dependent stage holds. Nothing here creates a deactivation or reverse transition; a retirement or role change
  follows its own canonical authority (24.3, 24.13, 24.14).
- Dispatch. Every candidate specialist stage prompt — writer, audit or re-audit — carries the verified state, its
  record origin and the eligible auditor routes in `MODEL_RUNTIME_PROOF` (24.4, 24.6), compiled at dispatch; a prompt
  compiled before an activation took effect is never dispatched after it. An agent never resolves a route itself: a
  prompt without that basis, or one whose basis the agent can see is superseded or contradicted, returns to the
  controller before mutation or substantive work. No resolution changes the model of a stage already started.

`COMMON_AUDITOR_ROUTE_ADMISSION` — the one stage-admission precondition that consumes the
`ROUTE_ASSIGNMENT_STATE_RESOLUTION` result. It applies after canonical adoption to every new candidate specialist
stage of a serious PR candidate — implementation (including `ROOT_CAUSE_ESCAPE`), a consolidated repair, audit and
re-audit, on any route — because the acceptance of every such candidate depends on an independent audit by an
eligible auditor route (24.3, 24.4). It establishes route authority, never availability: an unavailable
`PRIMARY_AUDITOR` neither holds a writer stage nor blocks an actually eligible activated `SECONDARY_AUDITOR`, and the
audit stage itself waits or routes under 24.3 when it starts. The controller applies it at the stage boundary,
before role-specific stage authorization and before any mutation or substantive work, and records its result in the
stage's `MODEL_RUNTIME_PROOF` (24.6); every consumer references this table and keeps no copy of it.

Core policy authority, each role's assignment currentness, the routes a stage requires, technical feasibility and
current availability are separate facts. A stage requires the assignment of its own route (the routed writer, or the
selected auditor) and at least one eligible auditor route able to audit the candidate in its scope (its independent
acceptance path; for protected work a protected one). A role whose state is unresolved is unroutable and holds exactly
the stages that require it; separately verified routes stay usable for every other stage. This never admits a stage
whose required route is missing and never bypasses an unresolved core-policy contradiction.

| Core policy and assignment state (`ROUTE_ASSIGNMENT_STATE_RESOLUTION`) | Eligible auditor routes | New candidate specialist stage | Not held by this rule |
|---|---|---|---|
| Core policy verified; the stage's required roles `ASSIGNMENT_STATE_VERIFIED`; the `SECONDARY_AUDITOR` dormant, not effectively activated for the stage's scope, or its own state unresolved | `PRIMARY_AUDITOR` (`gpt-6.2-sol`) | Proceeds to role-specific admission: the `PRIMARY_WRITER` under 24.3 and 24.12; the `SECONDARY_WRITER` under all of A–G; an audit or re-audit by the `PRIMARY_AUDITOR` (protected: literal `Ultra`) | Everything |
| Core policy verified; the `SECONDARY_AUDITOR` `ASSIGNMENT_STATE_VERIFIED` and effectively activated for the stage's scope (24.14) | The `PRIMARY_AUDITOR` when its own state is verified; the activated `SECONDARY_AUDITOR` | As above; an audit or re-audit by an eligible route, the secondary only under 24.3 `SECONDARY_ROUTE_SELECTION` (protected: only when its effective scope is protected, at its qualified literal) | Everything |
| Core policy verified; one role `PUBLICATION_INCOMPLETE` | The verified routes that the incomplete decision does not supersede; the changed route is not routable | Proceeds as above on those routes; a stage that needs the changed route — or every stage, when no determinable eligible auditor route remains — HOLDS | As below, plus the authorized 24.14 publication, synchronization and fresh-context verification |
| Core policy verified; one role `ASSIGNMENT_STATE_UNKNOWN` (`MISSING`, `STALE`, `INACCESSIBLE`) | The other verified routes; the unresolved role is not routable | A stage that requires the unresolved role — as its own route, or as the only possible eligible auditor route for its scope — HOLDS; every other stage proceeds as above | Controller governance operations (24.8), the bounded Recovery above, authorized administrative operations |
| Core policy verified; one role `ASSIGNMENT_STATE_UNKNOWN` (`CONTRADICTORY`) | As the row above, for that role | As the row above; a running stage that uses the contradicted route follows the in-stage rule below | As above; the contradiction is resolved on evidence under Recovery and Supersession above |
| Core policy authority unresolved or contradictory (no current accepted revision or adoption state, or Project Instructions or an adapter inconsistent with it) | `UNRESOLVED` | HOLD: implementation, repair, audit and re-audit on every route; a running stage follows the in-stage rule below | As above |

- An admissible state authorizes no writer and no auditor. Every role-specific gate stays mandatory: the primary
  writer's 24.3 availability and feasibility, 24.12 `PATH_A` and local preconditions (the primary never inherits the
  secondary A–G gates); a secondary route's A–G, whose gate G records this result and the independence adjudication;
  an auditor's path-specific 24.4 independence and CI admission and 24.12 runtime admission.
- A held stage gets no guessed auditor and no fallback. Independence of the writers from every possible auditor id
  never substitutes for a determined eligible route; model availability, a grant, an `EFFORT_MISMATCH_WAIVER` or
  role-specific evidence never compensates; an unresolved state is never a `NON_PROTECTED_AUDIT_FALLBACK` reason
  (24.4).
- The operations that resolve or administer a held state are not held: state proof, CI and status reads, evidence
  adjudication, the Recovery above, administrative operations under their own authority (24.8
  `ADMINISTRATIVE_CLOSURE`) and the 24.14 publication, synchronization and fresh-context verification steps.
- Scope and introduction: the rule binds only stages that start after canonical adoption of the policy that defines
  it. An introducing lifecycle is admitted under its accepted base and the external human decisions that its 24.14
  transition names, never under the candidate's own text.
- During a stage: an admitted stage keeps its admission while its state stays current and uncontradicted, without
  re-resolution before each ordinary operation, and no routine activation occurs while a candidate stage is active
  (24.14 `QUIESCENT_ACTIVATION_BOUNDARY`). When a material assignment-state contradiction or the loss of a required
  authority becomes known during a stage, its actual model, ownership and consumed execution are preserved; dependent
  mutation and acceptance actions stop while it is unresolved (an audit delivers no acceptance verdict); 24.8
  `OPERATIONAL_INTERRUPTION` applies; nothing switches model or provider automatically and nothing is authorized
  retroactively. After resolution the same execution resumes only when the resolved state still admits it under its
  role-specific gates; an audit whose admitted route proves wrong did substantive work without governing authority
  (24.4 `RUNTIME_PROOF_BEFORE_AUDIT`).

### 24.8 LOW_PROMPT_MAXIMUM_WORK_POLICY — PR sizing, execution accounting and the fixed-point lifecycle

`PR_SIZING_AUTHORITY=SEMANTIC_CLOSURE_ONLY`; default `LARGEST_SAFE_SEMANTIC_CLOSURE`. One PR closes one
coherent semantic contract together with its dependency closure, negative cases, tests, the docs/provenance
genuinely required, and its validation, considering its doctrine, mathematical semantics, invariants, authority and
state transitions, producer, consumer, verifier, tests and evidence together, and choosing the largest feasible,
authorized and independently auditable boundary. There is no file-count, LOC or module-count ceiling and no
preference for small PRs. Split only for: genuinely independent contracts; different authorization; an unresolved
dependency; a protected boundary that cannot be audited together; inability to validate the whole result; an actual
context limitation; or a real correctness risk.

`MEANINGFUL_PROMPT` — a SPECIALIST model execution that materially implements, independently audits, repairs,
or re-audits the whole contract (24.4). Only specialist executions count in the lifecycle accounting. The cause of a
stop and the work it consumed are separate facts, and charging follows the actual substantive activity: an execution
that stops before any substantive work — on runtime, state or authority grounds (24.12) or through a quota, host,
provider or tool interruption — consumed no slot; an execution that did substantive work consumed its slot whatever
its verdict or validity, interrupted and procedurally invalid substantive work included. A formal qualification
execution (24.14) is charged the same way against its grant's execution allowance, never against a candidate
lifecycle, and only a complete, independently accepted qualification earns credit. The same execution resuming in its retained context consumes no new slot; a new
substantive replacement or continuation consumes its own. No relabelling, splitting, re-routing or change of model,
provider, branch or context resets the count, and no historical count is ever reset or transferred.

`CONTROLLER_GOVERNANCE_OPERATIONS` never consume the specialist accounting: live repository/GitHub state proof; CI,
status and check reads; the `SOL_AUDIT_PREFLIGHT_PACKET` (24.4); adjudication of writer and auditor evidence;
contradiction synthesis; merge-readiness judgement; asking the human for exact-head merge authorization; an
authorized mechanical merge; post-merge verification; administrative recovery; and fresh-chat acceptance. A
governance operation never contains or dispatches an implementation, repair or audit execution, and specialist work
relabelled as "controller closeout" is still specialist work that counts. A `NON_PROTECTED_AUDIT_FALLBACK` audit by
the controller (24.4) is specialist work: it fills, and consumes, an audit slot.

`EXECUTION_ACCOUNTING` (replaces the former `PROMPT_BUDGET`) — the target is the FEWEST specialist executions the
lifecycle needs. The normal values are operational defaults (24.13): `NORMAL_CLEAN_TARGET=2`,
`NORMAL_REPAIRED_TARGET=4`, `NORMAL_RECOVERY_RESERVE=1` and `NORMAL_CEILING=5` per PR lifecycle. They are not a
universal immutable ceiling: substantive work beyond the normal ceiling is admitted only by a
`BOUNDED_LIFECYCLE_EXTENSION` (below), and nothing ever resets, transfers or hides an execution. No meaningless prompt
is ever created to reach a count, and no audit is fragmented across executions.

- Clean (protected or not): 1 `IMPLEMENTATION` (the routed writer) → 2 `INDEPENDENT_AUDIT` (an eligible auditor
  route, 24.4; for protected work the one unified audit) → controller governance closeout. Target: **2** specialist
  executions.
- Repaired: 1 `IMPLEMENTATION` → 2 `INDEPENDENT_AUDIT` (the complete material P1/P2 set) → 3 `CONSOLIDATED_REPAIR`
  (the routed writer) → 4 `WHOLE_CONTRACT_REAUDIT` (an eligible auditor route) → controller governance closeout.
  Target: **4** specialist executions. Writer and auditor work stays symmetric: one execution each for a clean
  candidate, two each for a repaired one; for non-protected work only, a recorded 24.4 fallback audit takes an audit
  slot; and a stage routed under 24.3 `SECONDARY_ROUTE_SELECTION` takes the slot of the primary stage it replaces,
  never an extra slot.
- `NORMAL_RECOVERY_RESERVE` — the fifth slot is a reserve for ONE eligible recovery execution, with the reason
  recorded and never because of findings or a verdict: a replacement of an interrupted or procedurally invalid audit
  or re-audit (wrong head, not fresh context, lost required independence, repository or GitHub mutation or other
  unauthorized mutation, incomplete blocker collection, or substantive work while runtime-ineligible, 24.4), or a
  continuation of an interrupted writer stage. It never authorizes a repair, a second valid re-audit of the same
  repaired head or work beyond the normal ceiling. When the reserve is used up and a further recovery is needed, only
  a `BOUNDED_LIFECYCLE_EXTENSION` admits it; otherwise the candidate goes to controller terminal disposition.
- `CONTINUATION_BUDGET_CHECK` — before routing any continuation or replacement, the controller counts the consumed
  executions and the mandatory stages still required, and records whether the remaining normal accounting admits
  them while keeping enough feasible capacity for every mandatory independent verification stage (the audit and,
  where a repair may follow, the repaired path). The protected audit opportunity is never consumed merely to continue
  writing. When the remaining accounting no longer admits the mandatory stages, the controller may request one
  `BOUNDED_LIFECYCLE_EXTENSION`; without one, a first audit with any material P1/P2 or `CI_GATE_BLOCKER` leads to
  `REJECT/FREEZE`, and other cases hold or stop with proof.
- `BOUNDED_LIFECYCLE_EXTENSION` — when additional recovery is justified, ONE attributable direct human grant (24.5
  `HUMAN_GRANT_FIELDS`) may cover the complete additional stage sequence — for example an interrupted-writer
  continuation with its audit, or a replacement audit with its re-audit — bound to the candidate and its exact head
  where applicable, the reason, the permitted stages and models, the execution limit, the completion condition and
  the expiry. It changes no accounting (every execution still counts), removes no audit or validation, creates no new
  universal maximum, never reaches another candidate and is not recursive: a further extension needs its own
  explicit grant. The controller evaluates technical feasibility and independence before any dispatch under it.
- After the final specialist execution, controller governance closeout (24.5) completes the lifecycle outside the
  count.
- Waiting consumes nothing: CI still pending after the final audit, a delayed human authorization, post-merge
  verification and fresh-chat acceptance are governance. `VERDICTS_BIND_EXACT_HEAD` — every audit verdict and CI
  result binds the exact head it judged. After the implementation, only a consolidated repair may move the head, and
  the section-3 authorized empty re-trigger commit keeps the verdicts only when its tree is identical, proven by tree
  id, and required CI is refreshed on the new head — stale CI success is never carried forward; any other head
  movement voids the verdicts bound to the old head and stops the candidate (`REJECT/FREEZE`).

`OPERATIONAL_INTERRUPTION` — one evidence-preserving recovery mechanism for any specialist execution
(implementation, repair, audit, re-audit, qualification). The controller classifies from live evidence:
- PRE-SUBSTANCE STOP: correct the permitted operational prerequisite (runtime, state, authority, checkout); no slot
  is consumed, whatever the cause — a quota or host interruption before substantive work included.
- RETAINED-SESSION CONTINUATION: the same execution resumes in its retained context under the same prompt and model
  id; it re-proves local and live state and authority before the next action and keeps its one existing slot (for a
  writer, the 24.5 `WRITER_PREFLIGHT_KINDS` `SAME_EXECUTION_RESUMES` preflight).
- PARTIAL WRITER CONSTRUCTION: completed valid work, commits and validation are preserved; ownership is resolved
  under 24.5 `EXECUTION_OWNERSHIP_TRANSFER`; a continuation by a fresh context or another writer is a new execution
  from a controller-named exact state under `CONTINUATION_BUDGET_CHECK` and the 24.5 `WRITER_PREFLIGHT_KINDS`
  `AUTHORIZED_CONTINUATION` preflight (the inherited in-scope diff, branch and any existing draft PR carried over),
  never concurrent with an active or resumable predecessor, and both writers enter the authorship set (24.4). An
  interruption during or after the authorized publication follows `PUBLICATION_HANDOFF_RECOVERY` there.
- INCOMPLETE SUBSTANTIVE AUDIT: no verdict and no acceptance; the slot is consumed; a replacement follows 24.4
  `REPLACEMENT_AUDIT` within the reserve or a bounded extension.
- PROCEDURALLY INVALID AUDIT: consumed, with no usable verdict; its valid findings are preserved under their
  identities (24.4); one replacement within the reserve or a bounded extension.
- VALID MATERIAL REJECTION: a complete valid verdict with material P1/P2 is no interruption and follows the repair
  rules below.
- ORDINARY OPERATIONAL INTERRUPTION (quota, host, provider, lost session, tool failure): handled through the cases
  above with the eligible route and recovery that the authority in force admits; no repeated primary attempt is
  mandatory (24.3).
- UNKNOWN CAUSE: the cause stays `UNKNOWN`, with no invented diagnosis, and recovery proceeds on the evidence (the
  interrupted output of PR #461 keeps its `UNKNOWN` cause).
- KNOWN PLATFORM RESTRICTION: handled under 24.6 `CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1` — only safely available
  state is collected, the work is marked `INCOMPLETE`, withheld content is never reconstructed and the restriction is
  never circumvented.
- UNAVAILABLE REQUIRED CAPACITY with no authorized continuation: hold on the exact state, or terminal stop.
- ASSIGNMENT-STATE CONTRADICTION OR LOST AUTHORITY DURING A STAGE: the in-stage rule of 24.7
  `COMMON_AUDITOR_ROUTE_ADMISSION` stops dependent mutation and acceptance; the cases above then decide resumption,
  and the slot, model and ownership stay as they were.

A model or provider change never resets history, never creates a repair and never repurposes the reserve. A
connector or tool interruption that loses no specialist work is governance and consumes nothing. Completed valid
work, missing obligations, blocker history and execution accounting are always preserved.

`CONSOLIDATED_REPAIR` (formerly `ONE_CONSOLIDATED_REPAIR`) — one repair per candidate lifecycle by default; a
further one only under `ADDITIONAL_REPAIR_AND_REAUDIT` below. Each repairs the COMPLETE valid blocker inventory —
every material P1/P2 and every independently confirmed `CI_GATE_BLOCKER` (24.4) — by root cause in one change,
including the affected consumers and regressions, never only the reported lines. No pre-audit patch, no
micro-patching, no finding-by-finding repair, and no repair → audit → repair chain outside that grant.

`WHOLE_CONTRACT_REAUDIT` (formerly `ONE_WHOLE_CONTRACT_REAUDIT`) — after each consolidated repair, exactly one fresh
re-audit of the repaired exact head to the same 24.4 standard by an eligible auditor route (for protected work an
eligible protected route only): READ_ONLY and covering the whole semantic contract, never only the repaired lines.
Its delta-aware method is `SOL_AUDIT_USAGE_EFFICIENCY_V1` (24.4). Every required CI and CodeQL check on the repaired
exact head is terminal green before substantive re-audit; `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` never applies to a
re-audit. A pending check waits; a required check that cannot turn terminal green on that exact head without a further
candidate mutation leaves the candidate `REJECT/FREEZE`.

`FIXED_POINT_STOP` — the normal safety default. The first independent audit's complete material P1/P2 set opens the
consolidated repair; under `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` (24.4) at least one independently confirmed
`CI_GATE_BLOCKER` opens it too, even with an empty P1/P2 set. A `REPAIR_ONLY` first audit never yields `ACCEPT`, and
an unconfirmed CI failure opens nothing. After that repair and its whole-contract re-audit: material P1/P2 = NONE →
the candidate proceeds to controller governance closeout (24.5); any genuine material P1/P2 remaining → the candidate
is `REJECT/FREEZE`, receives no further mutation and closes without merge, unless an `ADDITIONAL_REPAIR_AND_REAUDIT`
grant applies. P3 / `OUT_OF_SCOPE` / theoretical-hardening observations NEVER trigger `FIXED_POINT_STOP` and never
block merge. Before freezing a candidate on a disputed finding, the ChatGPT controller adjudicates its severity
against the declared semantic boundary and `AUDIT_MATERIALITY_BOUNDARY_V1` with evidence; a candidate is never frozen
merely because an auditor can imagine additional robustness, and adjudication never downgrades a supported-path
correctness or safety defect for throughput. The decision is ACCEPT, REJECT or one bounded authorized additional
repair, never an open-ended loop.

`ADDITIONAL_REPAIR_AND_REAUDIT` — when a material blocker survives a re-audit, the controller classifies the
survival on evidence: a bounded repair deficiency (the defect was understood but incompletely repaired); a newly
discovered defect; a repeated root cause; growing complexity; inadequate architecture; an invalid audit; or unsafe
continuation. For a bounded repair deficiency or a newly discovered defect whose closure is feasible inside the
authorized scope, one attributable direct human grant (24.5) may authorize one further consolidated repair of the
COMPLETE current blocker inventory and one further whole-contract re-audit of its new exact head, bound to the
candidate, its exact head, the stable blocker identities, the permitted stages and models and the expiry. Full
applicable validation and terminal green exact-head CI precede that re-audit; every execution counts, and a grant that
reaches beyond the normal ceiling is also the lifecycle's `BOUNDED_LIFECYCLE_EXTENSION`. The grant never renames a
blocker, resets accounting or waives a finding into `ACCEPT`. A writer stage is admitted to an additional repair only
on both the valid, current exact-candidate grant and that eligible classification; an absent, expired, revoked or
inapplicable grant, or an ineligible classification, leaves the candidate frozen. A repeated root cause, growing complexity or inadequate
architecture leads to `FIXED_POINT_STOP` or a genuine `ROOT_CAUSE_ESCAPE`, never a repeated ineffective repair loop;
an invalid audit follows the replacement rule; unsafe continuation stops.

`ROOT_CAUSE_ESCAPE` — `REJECT/FREEZE` stops patching the failed candidate; it does not abandon the underlying
product or setup problem. A future attempt requires an explicit new ChatGPT controller `TASK_INTENT=ARCHITECTURE`
decision that: reconstructs the root cause; inherits every blocker identity; changes the architecture or
boundary rather than renaming the same repair; defines a new bounded semantic closure; starts from accepted
main; states the new lifecycle and its accounting treatment explicitly while every historical count, finding,
branch, commit and repair allowance stays historical and unchanged; and prohibits rejected candidate history
(commits, branches, text) from silently becoming canonical or lending its authority.
There is no automatic replacement PR chain: a new branch or PR number never authorizes a replacement cycle. A
bounded clean replacement exists only under such a decision.

`BLOCKER_IDENTITY_SURVIVES_RENAME` — a blocker is its semantic defect. The same defect stays the same blocker
across new wording, new function names, new branches, new PRs, new phase labels, a change of writer or auditor
model and a "clean replacement" label. Renaming never restores a repair allowance and never resets the execution
accounting.

`ADMINISTRATIVE_CLOSURE` — the evidence-preserving exit for a candidate that cannot legally proceed (a governance
deadlock, no meaningful authorized repair, exhausted accounting with no extension, a `REJECT/FREEZE`, or
abandonment). It is never the automatic result of a primary-route outage: the controller first evaluates the eligible
recovery.
- it requires the human's explicit action authorization naming the PR, its exact head and closure without merge; no
  controller decision, audit verdict or tool permission setting is that authorization;
- the controller re-proves the head; the PR is closed unmerged on that exact head, and a moved head stops the
  closure;
- the source branch, commits, findings, blocker identities, consumed executions and all evidence are preserved: no
  branch deletion, alert dismissal, thread resolution, rebase or count reset;
- the controller verifies the remote closed-unmerged state, unchanged main and source-branch preservation (24.5), and
  its handoff records the reason, exact head and tree, audit status (`NOT_EXECUTED` when none ran), preserved
  blockers and consumed count;
- it grants no verdict, acceptance, merge readiness, canonical adoption or automatic replacement, and a newly
  available model never reopens it; a later attempt needs `ROOT_CAUSE_ESCAPE`.

### 24.9 Deep Research and persistent intelligence (Dot)

Deep Research answers current load-bearing external facts: exchange/Deribit APIs, fees, rate limits, funding,
margin, liquidation, microstructure, custody/security/regulation, current framework or model/tool behavior, and
readiness/shadow/live standards. It is read-only and advisory — primary sources first, cited and dated, with
REPO_EVIDENCE / EXTERNAL_EVIDENCE / INFERENCE / UNKNOWN kept separate — and it is never repository, PR or CI state,
implementation, GitHub mutation, merge authority or a gate waiver. The controller decides when it is required and
verifies its output before any use. Full protocol: `docs/crypto_core/deep_research_protocol.md`, subordinate to this
section.

`RESEARCH_EVIDENCE_STANDARD` — the evidence standard, not the tool's name, is authoritative, and one sufficiency
decision governs every research consumer: each trigger, phase gate, checkpoint, refresh rule, requirement mode
(`DEEP_RESEARCH_REQUIRED` / `_RECOMMENDED` / `_NOT_REQUIRED`), writer or auditor escalation and evidence reuse
applies these three questions in order, for the exact question at hand, and none adds a repeat the decision does
not require.

1. Load-bearing? A repository, PR, CI or internal-doctrine question needs no external research, and a
   non-load-bearing question that a few primary sources settle may be served by Dot or the controller with the same
   evidence buckets.
2. Sufficient? An existing packet — from Dot, the controller or an earlier Deep Research run — is sufficient only
   when its sources meet the Deep Research protocol's authoritative primary-source standard; it applies to the
   relevant version and is current for the fact class at the time of the decision; it completely covers the exact
   load-bearing question; it has been verified by the controller; no material contradiction or known staleness
   remains; and it applies to this repository's scope. A sufficient packet is reused and not repeated.
3. Research execution is required only when the fact is load-bearing and no sufficient packet exists, and then only
   for the missing, stale, contradicted or unverified part.

A phase boundary, a milestone or a new decision does not by itself make adequate evidence insufficient: the decision
re-checks the evidence's currentness for that decision and refreshes only what fails. A mandatory evidence obligation
(a phase gate or checkpoint) is met by sufficient verified evidence or else by research, never skipped. A limited,
stale, contradicted, incomplete or unverified packet never satisfies the standard and is never presented as meeting
it; while a load-bearing fact stays unproven, research stays mandatory and the controller triggers Deep Research. A
writer's or auditor's `DEEP_RESEARCH_REQUIRED` (sections 13 and 19) is a request to the controller for this decision
with the exact question, never a research execution. No rule lowers source quality or admits fabricated external
evidence.

`PERSISTENT_INTELLIGENCE` (Dot) — an advisory engineering-intelligence surface for the controller, not a fixed model
lane, writer or auditor. Its intended responsibilities: persistent context; recovery of original human decisions,
authorizations and accepted methodology with their sources; architectural obligation tracking (accepted, proposed,
implemented-but-unaccepted, superseded, rejected, blocked, unimplemented, unverified); contradiction detection;
evidence and preflight preparation; bounded parallel research; proactive material observations; bounded background
advisory work; bounded operational monitoring (`BOUNDED_ADVISORY_MONITORING` below); efficiency intelligence; advisory architecture
evaluation; and controller-ready reports. An obligation inventory it prepares is not accepted state until the
controller verifies it.
- Evidence discipline: Dot separates durable knowledge (accepted doctrine, decisions with their sources, lessons)
  from volatile observations (SHAs, PRs, CI, quota, ownership, workspace state), records each observation's source,
  time, applicability and supersession, and requires fresh verification before historical state is used. Its
  memory and summaries never create original authority, accepted state, a grant or a verdict; fresh evidence
  prevails over a Dot note; Dot's history never proves a local environment, which only the writer or host proves; and
  a claim about its own backend model stays `UNPROVEN`.
- Assignments: a bounded advisory assignment names its objective, sources, authorized access, privacy limits,
  deliverable, materiality threshold, completion condition, escalation and forbidden actions. Routine bounded
  advisory work falls under an issued standing authorization (24.5). `BOUNDED_ADVISORY_MONITORING` — a read-only
  monitor (for example of one PR's checks until they are terminal) that names its objective, scope, permitted
  sources, trigger, privacy limits, completion condition and escalation and stays inside an applicable existing
  grant (the issued standing authorization or a task grant) needs no further approval; it ends at its completion
  condition, reports to the controller, and never dispatches a writer, auditor or trading action, mutates anything or
  accepts. Monitoring that is unrestricted, open-ended, broad, higher-risk or outside an existing grant, and broad
  local access, new connections, external transmission and higher-risk delegation, need separate human authority;
  access outside the granted scope is never performed.
  Native cloud computer, browser, connected-application, local-access and delegation capabilities are used only when
  actually available, necessary and authorized; delegated execution consumes real limits and counts as authorship
  (24.4). Exact backend identity, complete historical access, guaranteed memory persistence, free delegated usage and
  any instruction size limit are never assumed.
- Limits: `DOT_FORMAL_AUDITOR=NO`, `DOT_PROTECTED_AUDITOR=NO`, `DOT_MANDATORY_EXECUTION_DEPENDENCY=NO`. Dot never
  dispatches a formal specialist stage, mutates the repository, accepts, merges or changes governance, and its
  engineering automation grants no trading automation (no scheduler, orders or capital action). Its material design
  participation excludes its route from audit credit for that candidate and enters the authorship set with its
  unproven backend (24.4), while its neutral evidence is no authorship and excludes no route. When Dot is unavailable the
  controller continues and records which task, if any, is materially affected: no qualified writer or auditor route,
  adoption gate or product work waits on Dot. A formal role for Dot would need a capability change, a qualification
  and a 24.14 adoption.
- Value: Dot is used where its contribution exceeds its verification, coordination and delegation costs (24.13
  `PERFORMANCE_AND_LEARNING`); no task exists merely to use Dot.

### 24.10 CONTROLLER_READONLY_FIRST_POLICY

The ChatGPT controller works read-only first: it proves live state, verifies every executor and auditor claim
against evidence, detects contradictions and stale state, compiles the next serious prompt, and judges merge
readiness. It owns the `SOL_AUDIT_PREFLIGHT_PACKET` and the CI/status polling around every audit, so auditor
allowance is never spent on them (24.4). It never replaces local tests, never treats memory as repository state, never implements product
code, never satisfies the protected Class-C audit, performs an independent audit only as the last resort of
`NON_PROTECTED_AUDIT_FALLBACK` (24.4), never mutates GitHub without an exact human action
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
`RUNTIME_ELIGIBILITY` the admission verdict (`PASS_EXECUTION_PROVEN`, `PASS_ATTESTED_SELECTION` or `STOP`). Earlier
handoffs' `MODEL_IDENTITY_EVIDENCE` is `MODEL_EXECUTION_EVIDENCE`. Fields that do not apply are `N/A`, missing
optional telemetry is `UNKNOWN`; no schema or infrastructure is added for them.

`FAIL_CLOSED_RUNTIME_PROOF` — identity and required thinking are load-bearing. Admission is by exactly one path:

- `PATH_A = EXECUTION_PROVEN` — positive execution evidence that `MODEL_ACTUAL` equals `MODEL_ID_REQUIRED`, positive
  required thinking, and the applicable supported host and role evidence. `RUNTIME_ELIGIBILITY=PASS_EXECUTION_PROVEN`.
  Every implementation and repair writer (the `PRIMARY_WRITER` and the `SECONDARY_WRITER`) is admitted only on
  `PATH_A`, and so is every execution of the `SECONDARY_AUDITOR` candidate — its qualification and, after
  activation, its audits — unless a later accepted amendment extends `PATH_B` to it on qualification evidence;
  `PATH_B` is never copied to it automatically.
- `PATH_B = HUMAN_ATTESTED_AUDIT_SELECTION` — available only to an expressly authorized `PRIMARY_AUDITOR` audit,
  re-audit or auditor-qualification stage under this adopted policy or under an introducing external transition
  (24.14), and never to a mutation-capable writer. It requires all of: the exact required model selected; the required supported
  literal effort selected; an attributable stage- or session-bound human selection attestation made before
  substantive work; a supported host and the requested mode; required thinking positively evidenced; the actual
  identities of every implementing and repairing execution established on `PATH_A`; the complete cumulative
  authorship set excluded from the selected model (24.4 `INDEPENDENCE_ASSURANCE` `PATH_B` assurance: no author with
  that model id, and no unresolved material author without attributable exclusion); no writer role or authorship by
  the auditing session; a fresh independent READ_ONLY context; no known actual-model mismatch, prohibited fallback or
  contradictory material evidence; exact-head binding where applicable; the complete required semantic scope; and
  an explicit controller admission decision that acknowledges the residual assurance limitation. It records
  `MODEL_ACTUAL=UNKNOWN`, `MODEL_SELECTION_CONFORMITY=PASS`, `RUNTIME_ELIGIBILITY=PASS_ATTESTED_SELECTION`. A selected
  identity is never represented as the actual execution identity, and the 24.4 `INDEPENDENCE_ASSURANCE` limitation is
  recorded: `PATH_B` proves process and selected-model separation, never actual backend separation, and does not
  claim assurance equivalent to `PATH_A`. A candidate-specific external decision that admitted an audit without
  positive thinking evidence (for example the PR462 lifecycle's exception, or the limited auditor telemetry
  admission an introducing transition of 24.14 records for its own candidate) is that candidate's recorded exception
  under 24.5 `EXCEPTION_SCOPE_AND_EXPIRY`, never this path or a precedent: it needs its own direct human authority and
  every condition that authority preserves, grants no general permission to audit without positive thinking evidence,
  is never available to a writer and never extends to the `SECONDARY_AUDITOR` unless that authority expressly says so.

| Runtime fact | Verdict |
|---|---|
| `PATH_A`: `MODEL_ACTUAL` equals `MODEL_ID_REQUIRED` on execution evidence; thinking required and positively `ENABLED`; effort known or `UNKNOWN` because the host exposes no execution-effort telemetry | PASS |
| `PATH_B`: every `PATH_B` condition holds for an authorized `PRIMARY_AUDITOR` audit, re-audit or qualification stage | PASS (attested selection) |
| `MODEL_ACTUAL` = `UNKNOWN` outside `PATH_B` | `STOP_WITH_PROOF` |
| Identity shown only by a selector, configuration, default, cache, alias or request text outside `PATH_B` | `STOP_WITH_PROOF` |
| `PATH_B` without an attributable attestation, or attested only after substantive work | `STOP_WITH_PROOF` |
| `MODEL_ACTUAL` known and different from `MODEL_ID_REQUIRED` (on any path, including a contradiction found after attestation) | `STOP_WITH_PROOF` |
| Thinking required and `THINKING_ACTUAL` = `UNKNOWN` or `DISABLED` | `STOP_WITH_PROOF` |
| A known prohibited fallback, failed independence, an unsupported selection, a material contradiction or missing governing authority | `STOP_WITH_PROOF` |
| Writer identity `UNKNOWN` (no `PATH_A` proof for an implementing or repairing execution) | `STOP_WITH_PROOF` |

An optional unknown (effort, speed or usage telemetry) is not a proven violation. An unavailable mandatory
prerequisite is never PASS. A stop before substantive work consumes no slot; a stage found ineligible after
substantive work is procedurally invalid (24.4, 24.8). For a candidate stage after canonical adoption, runtime
admission follows `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) and never replaces it: neither `PATH_A` nor `PATH_B`
resolves an auditor route.

- Execution evidence is produced by the running session itself: runtime metadata naming the exact model,
  `/model`, `/status` or an equivalent diagnostic. A selector, configuration file, default, cache, alias or
  request text states intent, never the executing model, thinking mode or effort. Diagnostics are narrow and
  allowlisted: they read only the non-content metadata the proof needs (for example the model id and the type of
  thinking activity) and never print an unrestricted environment, hidden reasoning content, credentials or tokens; a
  sensitive value exposed by an earlier diagnostic is never reproduced, and the exposure is reported, never denied
  (24.6 `CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1`).
- `HUMAN_SELECTION_ATTESTATION` — on every path, an attributable stage- or session-bound human statement of the
  selected model and effort is sufficient selection evidence (`MODEL_SELECTION_EVIDENCE`, and the selection part of
  `MODEL_EFFORT_EVIDENCE`): no duplicate screenshot or selector proof is demanded, a recorded attestation is reused for
  its stage or session, and unavailable optional telemetry is not searched for repeatedly. It never proves actual
  identity or thinking — a writer still needs `PATH_A` execution evidence — and presenting an attestation as
  execution evidence is a material misclassification. Requested, selected and actual model and effort, actual
  thinking, host, role and execution evidence are always recorded as separate facts.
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
  example, `Extra High` is never asserted to equal `xhigh`), and no unsupported effort mapping is made (no raw
  numeric value is mapped to a label). A spelling difference without established semantics is not by itself proof of
  a mismatch, and proven identity and thinking with an attested selection, absent effort telemetry and no
  contradiction pass without a repeated stop. `EFFORT_CONTRADICTION_POLICY` — the one rule for a proven
  execution-effort conflict with the approved selection: it never proceeds silently; before dependent work the
  controller corrects the selection, approves another supported literal adequate for the task that the execution then
  actually runs at (never replacing a required literal such as protected `Ultra`), changes the route under 24.3,
  applies `EFFORT_MISMATCH_WAIVER` below, or stops. An adequate alternative supported literal needs no governance
  change, and no human decision makes an unsupported setting supported or cures identity or thinking. Session-bound
  selection or configuration acceptance, actual writer identity, thinking, host capability and known-contradiction
  checks are preserved.
- `EFFORT_MISMATCH_WAIVER` — the one effort-waiver rule for every routed stage and role, the secondary writer
  included; no other rule, adapter or guide defines another. A conflict is proven only when the running session's raw execution
  effort is established and its conflict with the approved selection rests on the same host vocabulary or on host
  documentation linking both values for that client and model. A spelling difference without established semantics
  is recorded with both literals and no claimed relationship: it needs no waiver, and the raw value is never itself
  acceptance evidence. A stage with a proven conflict may proceed only when all hold: (1) the requested and selected
  settings are supported on that host and model; (2) the actual conflicting effort is established and is not
  prohibited; (3) the conflict is the only condition waived; (4) the human grants an explicit attributable one-task
  waiver before any dependent mutation or substantive work; (5) the waiver binds the exact route and model id, stage,
  session, requested and selected literals and the true reported actual; (6) the controller judges, before that
  work (for a secondary route in its gate F record), that the actual effort suffices for the whole authorized stage;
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
- `CLAUDE_EFFORT_POLICY` — use `xhigh` where the actual Opus 5.5 host offers it and it is appropriate; otherwise
  the controller selects an adequate supported host-native literal and records why it suffices. Use `max` only when
  offered and a named capability-critical implementation or hardest correctness-critical consolidated repair
  requires it. Stop if no supported setting suffices. Prove model and thinking on execution evidence (`PATH_A`).
- `CODEX_EXECUTOR_EFFORT_POLICY` (the `SECONDARY_WRITER`) — prefer `xhigh` for complex ordinary writer work, and
  `max` only on the same named critical triggers; a different supported native literal follows
  `HOST_SENSITIVE_EFFORT_POLICY`; auditor-style labels are never carried over to a writer. Record the literal host
  selection alongside the request. Gate D uses one of these paths for the exact adopted writer id:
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
- `SOL_AUDIT_EFFORT_POLICY` (the `PRIMARY_AUDITOR`) — every audit, re-audit or qualification by the
  `PRIMARY_AUDITOR` requires `MODEL_ID_REQUIRED=gpt-6.2-sol` (the assignment verified under 24.7
  `ROUTE_ASSIGNMENT_STATE_RESOLUTION`; none while unresolved, when the audit holds under
  `COMMON_AUDITOR_ROUTE_ADMISSION`) and thinking `ENABLED`, admitted under `FAIL_CLOSED_RUNTIME_PROOF` above
  (`PATH_A`, or `PATH_B` where authorized); effort is recorded literally (24.3), is never correctness proof, and no
  host label is ever mapped onto another (`Ultra`, `max` and `xhigh` are never translated into one another).
  - Protected audit or re-audit (any protected trigger of 24.4, including protected T4 `CLASS_C_CROSS_CONTRACT`):
    `PROTECTED_AUDIT_EFFORT_REQUESTED=Ultra`, the exact current host literal. When the protected execution's
    selector does not expose `Ultra`, the audit stops with proof before substantive work and returns to the
    controller to re-prove the host effort vocabulary; it never runs at another label, is never normalized to
    `max`, and no model substitutes outside 24.3 `PROTECTED_AUDIT_ROUTES`. An auditor qualification at protected
    standard likewise requires literal `Ultra`.
  - Non-protected audit or re-audit: `Ultra` is the default request; when the selector does not expose it, the
    controller supplies another available literal label appropriate to that bounded audit, recorded literally. The
    protected-only `Ultra` availability stop does not apply, while identity, required thinking and a known
    prohibited fallback still stop exactly as in the table above, and `MODEL_EFFORT_ACTUAL` may stay `UNKNOWN` only
    as stated above.
- `SECONDARY_AUDITOR_EFFORT_POLICY` (the `SECONDARY_AUDITOR` candidate) — its initial qualification requests `xhigh`
  where the actual Claude host offers it for `claude-sonnet-5-5`, subject to qualification evidence; after
  activation its audits run at the literal its activation record qualified for the stage's scope. That literal is
  never mapped to `Ultra` or any other label, and an effort outside the qualified scope is neither equivalent nor
  routable. Model and thinking are proven on execution evidence (`PATH_A`).
- `ADVISORY_EFFORT_POLICY` — for Dot and Deep Research the controller sizes depth, scope and evidence standard to the
  task; no backend effort is invented or recorded as telemetry.
- `SOL_SPEED_MODE_POLICY` — `SPEED_MODE_DEFAULT=STANDARD` for every audit and qualification on any auditor route, and
  `STANDARD` is the normal speed preference for every routed execution. Fast is never the default and never a
  correctness upgrade; it runs only on an explicit controller or human time-critical authorization recorded for
  that task. The audit reports `SPEED_MODE_REQUESTED` and `SPEED_MODE_ACTUAL`; missing speed telemetry is
  `UNKNOWN`, never invented, and does not block.
- `SOL_SUBAGENTS_DEFAULT=0` — an audit on any auditor route adds a bounded read-only subagent only for a genuinely
  separate material audit track, inside the limit below, never because the host or effort level supports agents.
- `SOL_USAGE_TELEMETRY` — when the host exposes allowance or usage status, an audit on any auditor route records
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

`POLICY_HIERARCHY` — five classes; a lower class never overrides a higher one:
1. `HARD_INVARIANT` — evidence truth (no fabricated evidence, real validation, no hidden blocker and no success
   claimed over one), product safety, deterministic and PIT-safe behavior, action authority, independent
   verification and no self-audit, exact-head binding, applicable validation, one writer and execution-ownership
   integrity, one open PR, no direct-main push or force push, crypto-only scope with no BIST leakage, no real trading,
   private API, credentials, capital or readiness transition without separate authority, explicit merge
   authorization, execution accounting (every substantive execution counts and no history is reset), and no
   circumvention of a platform safeguard. No human decision, grant or exception changes a hard invariant.
2. `BOUNDED_HUMAN_DISCRETION` — the project owner's authority, exercised only through attributable grants (24.5),
   over: selecting a secondary route and the grant's duration; returning to the primary; the recovery method; an
   additional repair and re-audit (24.8 `ADDITIONAL_REPAIR_AND_REAUDIT`); bounded recovery beyond the normal
   accounting (24.8 `BOUNDED_LIFECYCLE_EXTENSION`); freezing or continuing a candidate within these rules; the
   direction of a `ROOT_CAUSE_ESCAPE`; and merge. It authorizes permissible actions only — never a fabricated fact or
   technical success — and never overrides class 1.
3. `OPERATIONAL_DEFAULT` — the normal behavior that class 2 may vary for a justified, recorded reason: primary-route
   preference; effort defaults; the normal lifecycle accounting values and the default of one consolidated repair and
   `FIXED_POINT_STOP` (24.8); same-session continuation preference; recovery order; PR sizing; Dot usage; evidence
   reuse; prompt length; setup loading; and the adaptive operational policy — host capability, current availability,
   the supported effort vocabulary, the permissible evidence methods and bounded interruption handling.
4. `TASK_BOUND_DECISION` — the controller-selected model, effort, semantic contract, supported paths, validation
   scope, current authority and applicable operational route, inside classes 1–3.
5. `ADVISORY_DEFAULT` — optional telemetry, prompt compaction, context efficiency, usage measurement and
   presentation preferences.

This section is the single canonical source of normative authority; adapters and the external Project
Instructions apply it and never independently redefine it. Every new durable rule addresses a material risk, broken
continuity, a capability change or a justified repeated-work reduction; no arbitrary restriction is added merely
because it can be modelled, and no material supported-path risk is omitted for simplicity.

`OPERATIONAL_FLEXIBILITY` — ordinary variation inside an adopted policy is a controller decision and needs no
governance amendment: current availability and quota changes; supported task-sensitive effort selection; reuse of
attributable evidence; authorized isolated checkout selection; context compaction and fresh-context reconstruction;
bounded CI and infrastructure recovery; supported stage continuation (24.8); secondary routes under 24.3 and the
grants of 24.5; and a qualification or activation under an adopted 24.14 procedure. No durable rule is added merely
because a host changes its presentation or optional telemetry is missing; only material stale or contradictory
evidence is refreshed. A missing mandatory capability or authority receives an explicit stop or recovery disposition.
Fail-closed product behavior stays separate from ordinary operational resilience.

`PERFORMANCE_AND_LEARNING` — from existing handoffs and observable engineering outcomes, with optional available usage
telemetry, the controller evaluates: independently accepted semantic closure per execution; first-audit and re-audit
acceptance; material defects and false positives; repeated root causes; interruptions and successful recoveries;
avoidable abandonment; preventable setup failures; human coordination effort; duplicated evidence or research; elapsed
time; comparable usage or cost where available; and Dot's actual contribution against its verification, coordination
and delegation costs. Subscription usage, API price, credits and token counts are never equated without evidence;
unavailable measurements stay `UNKNOWN`, and an unmeasured improvement stays `UNPROVEN`. Recurring material root causes
improve architecture, prompts, validation and repair completeness, model-specific lessons stay model-specific, and one
failure never becomes a universal rigid rule. An 80–90% clean re-audit rate is a desired engineering outcome, never an
asserted current rate or a guarantee. Metrics never reduce severity, truncate an audit, reset a historical count or
inflate readiness, never reopen governance outside the 24.14 reopen reasons, and no analytics platform or persistent
measurement infrastructure exists for them.

Further non-claims: `PATH_B` (24.12) never claims assurance equivalent to `PATH_A`; a same-provider auditor route is
never claimed provider-independent; one qualification result never proves global or intrinsic model superiority or
backend identity; a drafted external instruction is not an applied one; governance acceptance is not product
readiness and synthetic validation is not deployment qualification; no prompt guarantees the absence of platform
intervention; and nothing here claims perfect reliability, profitability, readiness or a measured efficiency gain.

`COPILOT_STATUS=INACTIVE_UNAVAILABLE` — Copilot receives no routing, prompts, setup loading or accepted state.
Copilot-era repository files (`.github/copilot-instructions.md`, `.github/prompts/**`,
`.github/instructions/**`, `.github/hooks/**`) are inactive compatibility material outside this contract: this
kernel neither edits, validates nor inventories them. `MATERIAL_CAPABILITY_CHANGE` — any future Copilot
activation, and any new host auto-discovery integration, requires a separate audited control-plane change BEFORE
use.

`scripts/crypto_core/audit_agent_setup.ps1` is advisory local tooling (its exit code is always 0 and it is not
a CI gate) and holds no authority. Its lane-set and role-keyword assertions predate this kernel and the stable-role
matrix of 24.3; a message from it never overrides this section, and its zero exit is never setup acceptance evidence.

### 24.14 SETUP_FREEZE, PRODUCT_DEFAULT, model-role adoption and transitions

This section owns the setup status, the product default, the adoption of model-role assignments, their qualification
and activation, the evidence-derived adoption state and the transition records. The completed transitions at its end
are HISTORICAL records: they route nothing and keep the names and literal model ids of their time.

`SETUP_STATUS=CLOSED_FROZEN` is derived by the controller from live evidence (24.11) — never written into a durable
file and never asserted by a candidate — once the governing setup amendment's `CORE_POLICY_ADOPTION` is `COMPLETE`
(below: independently accepted, merged by standard merge, its complete local and remote 24.5 `POST_MERGE_CLOSEOUT`
proven, matched by the synchronized external Project Instructions and fresh-context accepted) and no mandatory
declared completion obligation of it remains outstanding (`DUAL_ROUTE_STATE_MODEL` below). From core adoption on, the setup/workflow reopens ONLY for `REAL_SAFETY_DEFECT` (a
genuine material safety defect, never an operational inconvenience), `BROKEN_CONTINUITY` (including a material
operational deadlock with no legal next stage), `MATERIAL_CAPABILITY_CHANGE` (including a required model-role adoption
under `FUTURE_MODEL_ADOPTION` and a material host or platform capability change) or
`MEASURED_REPEATED_WORK_REDUCTION`, each named with its evidence in the reopening prompt. Forbidden reopen reasons:
wording polish; a P3 nit; style preference; "could be more complete"; a new theoretical edge case outside the active
contract; the desire for a stronger validator or another mechanism; generic architecture improvement; a new model's
release alone; an unmeasured efficiency claim; a temporary quota or availability problem; and an ordinary authorized
operational exception (24.13 `OPERATIONAL_FLEXIBILITY`). A declared upgrade that is incomplete or deferred proceeds
only under its adopted procedure below and never reopens general governance. A reopening change follows the same
lifecycle (24.8) as any other PR.

`PRODUCT_DEFAULT` — once `PRODUCT_ROUTING_ELIGIBILITY` holds (below), the default next action is PRODUCT work toward
the largest safe product-architecture closure, and ordinary product PRs never redesign the workflow. Product PRs use
`LARGEST_SAFE_SEMANTIC_CLOSURE`, the 24.8 `EXECUTION_ACCOUNTING` (normal targets 2 clean / 4 repaired, with the normal
recovery reserve), one complete independent audit by an eligible auditor route (24.4), by default one consolidated
repair and its whole-contract re-audit, and the bounded human discretion of 24.8 only under an applicable grant.

`DUAL_ROUTE_STATE_MODEL` — the evidence-derived adoption and route state that every controller-accepted handoff
carries after adoption (24.7 `ROUTE_ASSIGNMENT_STATE_RESOLUTION`), each entry with its value, evidence and origin, and
never a registry, database or local flag:
- `CORE_POLICY_ADOPTION` — the canonical policy revision in force and its adoption state. `COMPLETE` only when every
  predicate is proven on current, uncontradicted evidence: exact-head independent acceptance (24.4); terminal green
  required CI and CodeQL on that head; the human's separate exact-PR, exact-head merge authorization; the standard
  merge; the complete 24.5 `POST_MERGE_CLOSEOUT` — merge lineage, parents, tree and main SHA, the mandatory local
  section-12 validation with the official wrapper's result, the remote post-merge verification, and hygiene and
  ownership closeout; synchronization of the external Project Instructions to that accepted policy; and verification
  from a fresh controller context that records the resulting state with that verification as its origin and the
  correct applicability (24.7). Otherwise `INCOMPLETE`, naming the first missing, failed, stale or contradicted
  predicate: remote success never stands in for the local validation, and the Markdown-only pre-merge ladder (24.5)
  never waives it.
- `PRIMARY_ROUTE_ELIGIBILITY` — whether each primary role's adopted assignment (`PRIMARY_WRITER`, `PRIMARY_AUDITOR`)
  is effective and neither superseded nor retired. Availability, quota and runtime admission are stage facts (24.3,
  24.12) and never change it.
- `EXISTING_SECONDARY_WRITER_ELIGIBILITY` — the adopted `SECONDARY_WRITER` assignment under `ADOPTED_ROLE_CONTINUITY`,
  selectable only under 24.3 with every stage gate.
- Secondary auditor scope: `SECONDARY_AUDITOR_QUALIFICATION`, `SECONDARY_AUDITOR_ACTIVATION` and
  `SECONDARY_AUDITOR_ROUTABLE` are recorded separately for the `ORDINARY` scope and the `PROTECTED` scope, each with
  its model id, host and effort literal. A state proves only the scope it names: an ordinary-scope qualification or
  activation never qualifies, activates or routes protected work.
- `SECONDARY_AUDITOR_QUALIFICATION` — per scope: `UNPROVEN` (no complete qualification), `IN_PROGRESS`, `INCOMPLETE` or
  `FAILED` with its `QUALIFICATION_FAILURE_CLASSES` class, `QUALIFIED`, or `DEFERRED` by a human decision with its
  actual disposition kept.
- `SECONDARY_AUDITOR_ACTIVATION` — per scope: `NOT_COMPLETED` (never decided, or stopped before it became effective,
  with the reason), `PUBLICATION_INCOMPLETE` (decided at step 5 of `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION`, with
  publication or fresh-context verification unfinished; not routable, 24.7) or `ACTIVATED` (effective from its
  fresh-context verified boundary). `SECONDARY_AUDITOR_ROUTABLE` is `NO`, `ORDINARY_ONLY` or `ORDINARY_AND_PROTECTED`,
  following only the scopes whose activation is `ACTIVATED`.
- `FULL_REQUESTED_DUAL_ROUTE_COMPLETION` — `COMPLETE` only when core adoption is complete and the secondary auditor is
  `QUALIFIED` and `ACTIVATED` for the `PROTECTED` scope (the requested protected dual route), with its publication and
  fresh-context verification complete; an ordinary-only activation, an activation still `PUBLICATION_INCOMPLETE`, or
  a failed, stopped or deferred qualification leaves it `INCOMPLETE`, which a human deferral never changes.
- `OPTIONAL_DOT_ALIGNMENT` — whether the Dot Custom Instructions are applied and observed from a next context, drafted
  only, or not verifiable; never a gate (24.9).
- `PRODUCT_ROUTING_ELIGIBILITY` — `ELIGIBLE` when core adoption is complete, the routes a stage needs are effective
  and `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) admits it, and every incomplete upgrade is recorded as incomplete, with
  its human deferral or recovery disposition where one is pending; otherwise `HOLD` with its reason. An ordinary-only
  secondary activation changes ordinary routing only: protected work keeps its incumbent eligible protected route.

Each state stands on its own evidence and implies no other. A failed, stopped or deferred secondary qualification
never dequalifies an adopted route (the `PRIMARY_AUDITOR`, the `SECONDARY_WRITER`) and never makes the incumbent
workflow unusable: when core adoption and the incumbent routes are valid, eligible product work continues after the
applicable human deferral or recovery disposition. Product continuation is never reported as full dual-route
completion, and the full requested setup is never labelled `CLOSED_FROZEN` while a mandatory declared completion
obligation remains. A temporary operational problem of one route never triggers a governance redesign, and Dot's
unavailability is never a formal execution dependency.

`RESILIENT_DUAL_ROUTE_TRANSITION` — `CRYPTO_CORE_RESILIENT_DUAL_ROUTE_V1` (the amendment the header of section 24
lists) is a reopening under `BROKEN_CONTINUITY` — one exclusive protected audit route held candidates with no eligible
alternative, interrupted audits and writers lost continuity and ownership, and fresh contexts repeatedly reconstructed
authority and route state — and `MATERIAL_CAPABILITY_CHANGE` — a secondary independent auditor candidate, the adopted
secondary writer as a general secondary route and Dot's persistent engineering-intelligence capabilities. The
repeated-work reduction it aims at is an expected effect that stays `UNPROVEN` until measured.
- Introducing authority: the introducing lifecycle is governed by accepted-base section 24 and the host adapters as
  they stand on its base, and by the external human decisions carried in its `APPROVAL_SOURCE_PACKET` (24.5) — the
  implementation and publication authorization and a bounded introducing authority bound to this amendment and its
  exact-head lifecycle stages. Those decisions, never this text, are the authority; the candidate authorizes nothing
  by asserting them. Its own standing authorization, secondary-route grants, execution accounting, additional repair,
  bounded adoption recovery, conditional activation and secondary auditor route are the object under audit, never the
  procedure: none authorizes, admits, accepts, recovers or re-budgets its own introduction, and the introducing
  lifecycle keeps the accepted-base execution accounting with its normal recovery reserve.
- Writer: every introducing writer execution requires accepted-base `PATH_A` admission (24.12) proven and reported
  before its mutation; a recorded historical deficiency of an introducing execution — for example material runtime
  facts accepted on attributable historical evidence while timely pre-mutation admission compliance is not
  established — stays recorded as such in the accepted handoff chain, earns no retrospective admission credit and is
  never restated as compliance. The adopted executor serves only under the accepted-base route and its controller
  admission. An interrupted introducing writer's completed work, ownership and
  consumed executions are preserved, and its continuation uses a currently adopted route or a specific prospective
  external decision, never the candidate's proposed policy.
- Acceptance: the independent protected acceptance audit and any whole-contract re-audit belong to the
  `PRIMARY_AUDITOR` at literal `Ultra` under the accepted base. Where the introducing authority's limited external
  audit admission is used — the auditor's actual backend identity or required thinking telemetry being inaccessible,
  and the audit admitted on the direct session-bound human model and effort selection statement with a supported host,
  a fresh `READ_ONLY` context, selected-model separation from the writers, exact-head binding and every other
  independent-audit condition — the inaccessible telemetry stays `UNKNOWN`, the audit handoff discloses that assurance
  gap, and the admission is never represented as accepted-base compliance or as assurance equivalent to `PATH_A`. A
  known model mismatch, disabled thinking, an independence violation or a platform restriction never falls inside it.
  The dormant `SECONDARY_AUDITOR` never audits or accepts this amendment, no third auditor route is invented, the PR
  #462 unavailable-thinking exception and the PR #455 recovery are never cited or generalized, and when no legitimate,
  independently eligible acceptance path exists the candidate is preserved and HOLDS.
- Recovery: the valid complete blocker inventory is repaired only as one consolidated repair inside the authorized
  scope, with its validation, a normal commit and push and an independent whole-contract re-audit, as the introducing
  authority provides. A problem that neither the accepted base nor that authority covers is resolved only by ONE
  comprehensive direct external human transition decision that the controller prepares for the precise blocked
  sequence — naming the accepted base, the candidate and exact head, the stage sequence, the exact models and roles,
  the scope, the required evidence, the limitations, the accounting and the expiry — independently attributable to the
  human and adjudicated against the authority hierarchy, with every execution still counted. This text creates no such
  decision, and a general wish to finish authorizes no unspecified exception. Actual writer identity, required
  thinking, authorship integrity, independent technical judgement, exact-head validation, material blocker closure and
  separate merge authority always stand.
- Scope and expiry: the introducing authority expires on adoption, terminal rejection, abandonment or revocation; it
  never reaches another candidate, grants no retroactive validity and completes no Sonnet qualification or activation.
  Merge needs the human's separate exact-PR, exact-head standard-merge authorization.
- Effectiveness: the amendment's rules become available only when its `CORE_POLICY_ADOPTION` is `COMPLETE` — after
  independent acceptance, terminal required CI and CodeQL on the accepted head, that merge authorization, the
  standard merge, the complete local and remote 24.5 `POST_MERGE_CLOSEOUT`, synchronization of the external Project
  Instructions to the accepted policy with the `SECONDARY_AUDITOR` shown dormant, and verification from a fresh
  controller context whose accepted handoff records the initial `DUAL_ROUTE_STATE_MODEL` with that verification as its
  origin (24.7): the `PRIMARY_WRITER`, `SECONDARY_WRITER` and
  `PRIMARY_AUDITOR` assignments of 24.3 effective; `SECONDARY_AUDITOR_QUALIFICATION=UNPROVEN`,
  `SECONDARY_AUDITOR_ACTIVATION=NOT_COMPLETED` and `SECONDARY_AUDITOR_ROUTABLE=NO`;
  `FULL_REQUESTED_DUAL_ROUTE_COMPLETION=INCOMPLETE`; and Dot alignment recorded separately. The rules bind only
  stages, grants and lifecycles that start afterwards and never apply retroactively: no earlier candidate is reopened,
  relabelled, repaired, re-audited or re-budgeted under them, and every historical count, finding, blocker identity
  and consumed execution is preserved. The secondary auditor's formal qualification then needs its own human
  authorization under `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION`.

`BOUNDED_ADOPTION_RECOVERY_V1` — after adoption, the one canonical recovery decision mechanism for a legitimate
problem during: the adoption of a later introducing amendment (as part of the accepted base that governs it, never a
candidate's own text); the continuity of an adopted model role; a qualification or requalification; an activation; an
external setup synchronization; or a fresh-context verification. It uses the `APPROVAL_SOURCE_PACKET`, the accepted
handoff chain and the continuity mechanisms of 24.7 — no registry and no policy engine. One direct attributable human
decision may authorize the complete bounded recovery sequence, several related stages included, when its scope and
conditions are explicit; an operation it already covers is never asked for again. Beyond `HUMAN_GRANT_FIELDS` (24.5)
it identifies: the affected contract and policy revision; the affected candidate or qualification identity; the exact
current head where applicable; the failure or limitation classification (for a qualification,
`QUALIFICATION_FAILURE_CLASSES` below); the permitted models, roles and hosts; the permitted recovery actions; the
applicable effort and runtime policy; the substantive execution allowance; the required validation; the independent
adjudication; any expressly granted `CONDITIONAL_ACTIVATION_AUTHORITY`; the completion conditions; and the prohibited
actions. The controller evaluates technical feasibility and independence before every dispatch under it. It changes
permitted operations only: it never turns missing actual evidence into `VERIFIED`, an incomplete qualification into a
pass, a known defect into acceptance or a non-independent review into an independent one, and it allows no unlimited
or recursive recovery, hidden model substitution or automatic safety waiver. Reuse after its condition ends, after
expiry or revocation, or for another candidate or qualification is rejected, and an expiry or revocation stops the
dependent action at once. A successful recovery preserves every failed attempt and all substantive history and
publishes the new state prospectively.

`MODEL_ROLE_QUALIFICATION_AND_ACTIVATION` (generalizes the completed `GPT62_SOL_SUCCESSOR_ACTIVATION`) — the one
procedure by which an adopted role assignment that requires qualification becomes routable: now the dormant
`SECONDARY_AUDITOR` candidate `claude-sonnet-5-5`, later any assignment that an adopted `FUTURE_MODEL_ADOPTION`
subjects to qualification. No step needs a further governance amendment or an already-activated route, no step depends
on a later one, and each rests on attributable evidence:
1. canonical adoption of the policy that defines the assignment: its `CORE_POLICY_ADOPTION` `COMPLETE` (above, the
   complete 24.5 `POST_MERGE_CLOSEOUT` included), with its Project Instructions synchronized (the role shown dormant)
   and fresh-context verified;
2. the human's separate authorization of the qualification for a named scope — `ORDINARY`, or `ORDINARY` and
   `PROTECTED` (24.5: an initial qualification or activation is outside standing authorization) — which may also carry
   bounded recovery (`BOUNDED_ADOPTION_RECOVERY_V1`) and `CONDITIONAL_ACTIVATION_AUTHORITY`;
3. a controller-authorized bounded qualification for that scope under the adopted runtime and effort policy (24.12);
4. independent controller adjudication of the qualification evidence against the withheld reference inventory,
   recording `QUALIFIED` or the failure class for each scope tested;
5. the prospective activation decision for a `QUALIFIED` scope, made only when `ACTIVATION_DECISION_ELIGIBILITY` below
   holds: an explicit named controller decision, recorded at once in the accepted handoff with that scope's activation state
   `PUBLICATION_INCOMPLETE` (24.7) — not routable;
6. publication: the complete activation record enters the accepted handoff chain, and the external Project
   Instructions are synchronized to identify that record and the decided scope as routable only after its
   fresh-context verification — publication claims no effective route;
7. a fresh controller context resolves `ASSIGNMENT_STATE_VERIFIED` for the role and scope (24.7) from those published
   sources alone and records that verification — the effective future-stage boundary from which newly dispatched
   stages may route to it under 24.3. Only this step makes the route effective.

- `ACTIVATION_DECISION_INPUTS` (step 5), each established on attributable evidence before the decision and none
  produced by the decision, its publication or its verification: (a) the canonical policy that defines the
  assignment, its `CORE_POLICY_ADOPTION` `COMPLETE` (step 1); (b) a complete attributable qualification for the scope
  with successful independent adjudication and no unresolved material qualification defect (steps 3–4); (c) every
  material runtime, host-capability, supported-literal and independence condition of that scope; (d) current
  applicable human authority — a direct decision, or a current `CONDITIONAL_ACTIVATION_AUTHORITY` covering exactly
  this model, role, host, literal and scope — neither revoked, expired nor superseded; (e) the current pre-decision
  assignment states of the role and of the incumbent routes resolved `ASSIGNMENT_STATE_VERIFIED` (24.7) — never the
  state the decision will produce; and (f) the publication sources that the step-6 record needs, available.
- Status: until step 5 the activation is at most proposed and changes no route state — a complete valid qualification
  alone dispatches nothing. From step 5 until step 7 that scope alone is `PUBLICATION_INCOMPLETE`: the changed route
  is not routable, no stage is dispatched to it, the verified routes it does not supersede continue (24.7), and the
  publication and verification operations proceed; an interrupted publication stays `PUBLICATION_INCOMPLETE` until it
  is completed. A complete publication without the step-7 verification is still not effective. When, before step 7
  completes, the human authority is revoked or expires, a conflicting dispatch occurs (a candidate stage dispatched
  between the quiescence proof and the step-5 record, or any stage dispatched to the changed route before step 7) or
  a material contradiction arises, the affected transition stops: the scope returns to, or stays, `NOT_COMPLETED`
  with that reason, the qualification and every record are preserved, no published text is treated as effective, and
  a later activation needs current authority, a fresh quiescence proof and a new step-5 decision. After step 7 the
  scope is effective for stages dispatched from then on and never for a stage already started.
- `QUIESCENT_ACTIVATION_BOUNDARY` — a state fact the controller derives only from live repository state and the
  execution-ownership record, never from a decision, eligibility or effectiveness predicate: live GitHub evidence
  shows no open candidate PR; the execution-ownership record (24.5) shows candidate ownership resolved and no active
  or resumable implementation, repair, audit, re-audit or conflicting qualification execution; and no candidate stage
  has been dispatched since that proof. Zero open PRs alone never proves quiescence, because a stage can run before
  its PR exists. A dispatch between the proof and the step-5 record voids the proof.
- `ACTIVATION_DECISION_ELIGIBILITY` — every `ACTIVATION_DECISION_INPUTS` item holds and the
  `QUIESCENT_ACTIVATION_BOUNDARY` is proven at the decision. The order is fixed and acyclic: the independent inputs
  and the quiescence proof → eligibility → the step-5 decision (the scope `PUBLICATION_INCOMPLETE`) → step-6
  publication → step-7 fresh-context verification → the effective route. Publication and fresh-context verification
  are effectiveness steps that follow the decision, never its inputs, and neither the decision nor a publication
  alone makes a route effective.
- Qualification: frozen, representative, `READ_ONLY` and independent evaluation outside every candidate lifecycle — an
  active candidate's acceptance audit never serves as one, and an advisory pilot is never formal qualification or
  audit admission — bound to the exact model id, host and effort literal and to the role's scope (ordinary, or
  ordinary and protected). Coverage: whole-contract review; known material P1/P2 defects; negative controls;
  false-positive discrimination; mathematical correctness; Decimal/Fraction arithmetic; fees and funding semantics;
  temporal ordering; point-in-time availability; prefix invariance; replay correctness; digest integrity; canonical
  serialization; provenance; duplicate resistance; fail-closed trust transitions; state and authority boundaries;
  engine-verifier equivalence; governance and ownership; supported-path materiality; and complete blocker collection.
  Before it starts the controller fixes the exact evaluation boundary, the known material defects, the reference
  findings, the negative controls and the acceptance, severity and coverage criteria; the reference answers are
  withheld from the candidate, and repeating expected findings it has seen is no evidence. Applicable existing
  specimens are reused; no evaluation platform or framework is built. A Claude-host candidate is admitted on `PATH_A`
  (24.12): the exact actual model id, required thinking positively enabled, a supported native effort, `READ_ONLY`
  execution in a fresh context with no unauthorized delegation or prohibited fallback, applicable source access, and
  the actual ability to inspect the complete contract and finish. An API capability claim never proves host behaviour,
  and plan mode or another UI label alone never proves `READ_ONLY` independence. A platform interruption follows 24.8
  `OPERATIONAL_INTERRUPTION`; there is no unbounded evaluation loop.
- Qualification acceptance requires all of: every predetermined material defect detected; material false positives
  resolved; the declared contract coverage complete; findings source-grounded with materiality correctly judged;
  runtime admission held; no unauthorized mutation; the task complete; limitations honestly reported; and the
  independent adjudication complete. An incomplete, interrupted or materially failed qualification earns no credit,
  and an earlier incomplete attempt supplies none. A result proves observed performance only for the tested role,
  model id, host and effort literal — never global or intrinsic superiority, backend identity or future flawlessness.
  Comparable usage and completion evidence is used where available, and missing optional usage stays `UNKNOWN`.
- `QUALIFICATION_FAILURE_CLASSES` — the controller classifies a failed or interrupted qualification on evidence. The
  class names the cause; what it consumed follows the actual substantive activity (24.8 `MEANINGFUL_PROMPT`), whatever
  the class: an execution stopped before substantive specimen review, on any cause, consumes nothing from the grant's
  execution allowance, and one stopped after substantive review began consumes its execution and earns no credit. A
  pre-substance setup or admission stop; B quota, host or provider interruption; C
  missing runtime diagnostic or unsupported effort; D incomplete substantive qualification; E material missed defect;
  F material false-positive burden; G independence failure; H known identity mismatch or disabled required thinking; I
  incorrect or contaminated evaluation specimen; J demonstrated lack of role suitability. For A–D one appropriately
  scoped human recovery grant (`BOUNDED_ADOPTION_RECOVERY_V1`) may cover a supported host correction, an eligible
  effort adjustment, a safe continuation or a fresh bounded qualification. For E and F the cause is assessed
  independently, and a requalification needs one bounded human decision and a meaningful capability, effort, host,
  framing or evaluation correction. For I the affected evidence is void, and a requalification uses fresh,
  uncontaminated frozen cases wherever reference answers were exposed; coaching a candidate with the expected answers
  and calling its repetition independent qualification is never valid. G and H stay ineligible until the actual
  problem is corrected through a legitimate route, and unavailable mandatory proof stays a stop. After J no activation
  follows, and a different proposed model needs its own scoped prospective adoption and qualification, never a silent
  substitution. Every earlier qualification record and consumed substantive execution is preserved, no failed or
  incomplete qualification is credited, no proof is fabricated, and no human preference or recovery authority declares
  a qualification successful.
- When the candidate cannot qualify for a scope, that scope's `SECONDARY_AUDITOR_ROUTABLE` and
  `SECONDARY_AUDITOR_ACTIVATION=NOT_COMPLETED` stay recorded with the actual qualification disposition; an
  ordinary-only result leaves the protected upgrade incomplete. The controller may obtain one human decision to defer
  the requested upgrade, keep the valid incumbent routes and resume eligible product work under the adopted core
  policy; the deferred upgrade stays explicitly incomplete (`DUAL_ROUTE_STATE_MODEL`).
- `CONDITIONAL_ACTIVATION_AUTHORITY` — an attributable human qualification or recovery grant may include conditional
  future activation authority for the named exact model, role, host, qualified effort and scope, reused for the
  covered sequence without a redundant second approval. Preauthorization is not activation: activation still needs
  `ACTIVATION_DECISION_ELIGIBILITY` and both effectiveness steps above, never occurs on an incomplete or failed
  qualification, for a scope the qualification did not cover, or while a conflicting candidate stage is active or
  resumable, and ends with the grant's revocation or expiry.
- Activation is effective only when all hold: `ACTIVATION_DECISION_ELIGIBILITY` at the decision; the explicit
  prospective controller activation decision (step 5); complete attributable publication (step 6); and fresh-context
  effective-route verification (step 7), in that order, with the authority still current and no conflicting dispatch
  or material contradiction until step 7 completes.
- The activation record binds the accepted policy revision, the exact model id and role, the activated scope
  (`ORDINARY`, or `ORDINARY` and `PROTECTED`; host and literal), the qualification evidence and its independent adjudication, the human authority,
  the controller decision, the effective future-stage boundary (step 7), the record or route it supersedes and its
  continuity source (the accepted handoff that carries it). It is preserved through the accepted handoff and
  continuity mechanisms (24.7) and accessible to fresh controllers and agents — no registry and no mutable local flag.
  An incomplete publication never makes the route routable, and the Project Instructions reflect the accepted state
  without creating activation authority.
- Requalification is proportional to an actual change: a material change of model identity, host capability, audit
  assurance or independence mechanism, a stage outside the qualified effort or scope, or evidenced repeated material
  qualification or audit failure. A minor unrelated platform change, an unrelated policy revision, a temporary outage
  or quota, an effort-label presentation change or an instruction synchronization never triggers it.

`ADOPTED_ROLE_CONTINUITY` — an adopted exact model role and its still-applicable evidence carry over across policy
revisions: the `PRIMARY_WRITER` `claude-opus-5-5` (adopted by `CLAUDE_OPUS_5_5_CONTROL_PLANE_UPGRADE_V1`), the
`SECONDARY_WRITER` `gpt-6.2-astra` (adopted as the conditional executor of `CODEX_EXECUTOR_QUOTA_FALLBACK_V1`) and the
`PRIMARY_AUDITOR` `gpt-6.2-sol` (activated by the completed `GPT62_SOL_SUCCESSOR_ACTIVATION`). A revision that widens
a role's legitimate routing reasons never makes its model newly introduced, imposes no new formal qualification
without a demonstrated material reason and claims no unverified historical qualification result. Adoption is never
runtime proof: every writer execution still needs `PATH_A`, host capability, role suitability, resolved ownership,
validation feasibility and an eligible independent auditor, and every audit its 24.4 and 24.12 admission. A temporary
quota, host unavailability, effort adjustment or instruction synchronization never revokes an adoption. A material
change of actual model, host, role or assurance path that genuinely invalidates prior evidence requires proportionate
fresh evidence or requalification, never automatic grandfathering, and an unrelated operational change never requires
full requalification.

`FUTURE_MODEL_ADOPTION` — workflow roles are stable (`WORKFLOW_ROLES=STABLE`) and model assignments change only by
accepted adoption (`MODEL_ASSIGNMENTS=CHANGEABLE_BY_ACCEPTED_ADOPTION`) in the one 24.3 matrix. A change is normally
one scoped governance PR limited to the exact model id, the assigned role, the supported hosts, the runtime admission
and qualified effort (24.12), the relevant independence, the applicable adapters and guides, the qualification
requirement and the prospective activation, with its transition record in this section; unrelated governance,
lifecycle, safety and handoff rules stay untouched. Qualification, external synchronization and activation outside
that PR are proven separately under `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION`; the single-PR target removes no
acceptance gate. Selection weighs actual availability, supported exact identity, host capability, role suitability,
task completion, runtime evidence, relevant independent benchmarks, project-specific evaluation, operational
reliability, usage cost, provider correlation and expected net engineering benefit; a vendor benchmark is never proof
of crypto_core whole-contract correctness, and novelty alone is never a reason. No automatic switch, promotion,
retirement or reversion follows release news, quota or a benchmark ranking: an existing model is not presumed unusable
because a newer one exists, a role that requires qualification is never handed over without it, the accepted route
state is never lost, and the human project owner decides a model change on the controller's technical evaluation and
safest adoption path. The change's own acceptance is governed by the policy accepted before it: a model never accepts
its own introduction or successor, and a candidate auditor never audits its own introducing amendment. A superseded or
retired model keeps its historical identity and acceptance records and never becomes an automatic fallback; future
assignments are never confused with transition history; and a retired role with no eligible alternative is a
`MATERIAL_CAPABILITY_CHANGE` (24.13).

`ADOPTION_STATUS_SEPARATION` (generalizes the former `STABILIZATION_ADOPTION_STATUS`) — human decision, construction,
independent acceptance, CI, merge authorization, merge, verified merge lineage, local post-merge validation, remote
post-merge verification, Project Instructions synchronization, Dot alignment, fresh-context acceptance, core adoption
completion, qualification, activation, the effective route state, full dual-route completion, product routing
eligibility and actual product readiness are separate facts, never collapsed into one acceptance claim, and a
candidate never declares itself adopted, active or frozen. A policy's
operational rules are used only after its canonical adoption. A drafted external instruction is not an applied one:
the controller verifies application and use from a fresh context, and after an activation it verifies that the
external instructions and fresh-context routing apply the effective accepted role. The Project Instructions name the
effective state and identify its accepted record; they apply the policy and grant no activation or other authority
(24.7). The final Project Instructions are complete and at most 8,000 characters including spaces and line breaks,
checked computationally by the controller and re-checked against the platform's current limit at publication; they
carry no truncated sentence and no volatile PR, SHA, quota, ownership or transient blocker state, show no dormant or
proposed route as active, copy no full canon, contradict no canonical rule, and preserve the controller
responsibilities, the exact authority hierarchy, independent verification, evidence discipline, routing, recovery,
lifecycle and product safety. The Dot Custom Instructions carry durable principles only, assume no unverified numeric
limit and are verified as applied and observable in a next context (24.9). `CLOSED_FROZEN` is derived from live
accepted evidence; the default next action then returns to `PRODUCT_DEFAULT`.

**Completed transitions (HISTORICAL).** The records below route nothing and stay as accepted history; routine
bootstrap stops before this heading and loads a record only when 24.7 `ACTIVE_POLICY_LOAD_BOUNDARY` needs it. Each uses the
names and literal model ids of its time — for example `ACTIVE_SOL_AUDITOR`, `SOL_ROUTE_STATE_RESOLUTION`, the
exclusive protected auditor and the hard maximum of five executions — which the active rules above, 24.3
`EFFECTIVE_ASSIGNMENT`, 24.7 and 24.8 now govern. Where a record defines a term that the active rules above also
define (for example `QUIESCENT_ACTIVATION_BOUNDARY`), the active definition governs. A candidate-specific exception or
recovery among them is never generalized into policy (24.5 `EXCEPTION_SCOPE_AND_EXPIRY`).

`FINAL_EFFICIENCY_TRANSITION` (completed; a HISTORICAL record that routes nothing) — the reopening reason for
`CRYPTO_CORE_AGENT_OS_FINAL_EFFICIENCY_AND_MODEL_ROUTING_V1` is
`MATERIAL_CAPABILITY_CHANGE`. Its introduction is governed by
accepted-base section 24 and its host adapters. Its rules apply only to later stages after independent
protected `gpt-6.1-sol` acceptance at literal `Ultra`, terminal required CI and CodeQL at the accepted head,
human authorization naming that PR, exact head and standard merge, the standard merge, and controller
verification of its remote result (24.5). The controller then synchronizes the external ChatGPT Project
Instructions with the merged routing, candidate-role limits, approval-source and closeout rules, and
verifies their use from a fresh context. Only after all these gates may the controller record
`CLOSED_FROZEN` in the handoff. This transition activates neither candidate model.

`HOST_AND_WORKFLOW_CLOSURE_TRANSITION` (completed; a HISTORICAL record that routes nothing) —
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

`GPT61_SOL_AUDIT_TRANSITION` (completed; a HISTORICAL record that routes nothing; its audit lane is superseded by the
completed `GPT62_SOL_SUCCESSOR_ACTIVATION` below) — `GPT61_SOL_UNIFIED_AUDIT_CONTROL_PLANE_V1` (the GPT-6.1 Sol
audit lane of 24.3 and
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

`CODEX_EXECUTOR_FALLBACK_TRANSITION` (completed; a HISTORICAL record that routes nothing; its adopted executor
continues as the `SECONDARY_WRITER` under 24.3 and `ADOPTED_ROLE_CONTINUITY` above) —
`CODEX_EXECUTOR_QUOTA_FALLBACK_V1` (the conditional Codex executor lane, its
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

`FINAL_CONTROL_PLANE_STABILIZATION_TRANSITION` (completed; a HISTORICAL record that routes nothing; its
candidate-specific decisions, `PR455_BOUNDED_TERMINAL_RECOVERY_V1` included, are never precedents) —
`CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1` (runtime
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

`GPT62_SOL_SUCCESSOR_ACTIVATION` (completed; a HISTORICAL record that routes nothing; its procedure is generalized by
`MODEL_ROLE_QUALIFICATION_AND_ACTIVATION` above, and its result is the `PRIMARY_AUDITOR` assignment of 24.3) — the one
named conditional successor activation this amendment defines. It needs no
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

*v6.6 (2026-12-05): `CRYPTO_CORE_RESILIENT_DUAL_ROUTE_V1` — a prospective reopening under `BROKEN_CONTINUITY` and
`MATERIAL_CAPABILITY_CHANGE`, constructed as one integrated amendment of section 24 on accepted main and governed
during its introduction by accepted-base section 24 and the external human decisions of its `APPROVAL_SOURCE_PACKET`
(24.14 `RESILIENT_DUAL_ROUTE_TRANSITION`). It adds stable workflow roles and one model-assignment matrix (24.3:
`PRIMARY_WRITER` `claude-opus-5-5`; `SECONDARY_WRITER` `gpt-6.2-astra`, carried over by `ADOPTED_ROLE_CONTINUITY`;
`PRIMARY_AUDITOR` `gpt-6.2-sol`, from the completed `GPT62_SOL_SUCCESSOR_ACTIVATION`; a dormant `SECONDARY_AUDITOR`
candidate `claude-sonnet-5-5` with qualification `UNPROVEN`, activation `NOT_COMPLETED` and no route; Dot as advisory
`PERSISTENT_INTELLIGENCE` with no formal audit role). `PROTECTED_AUDIT_ROUTES` replace the exclusive protected
auditor, and `SECONDARY_ROUTE_SELECTION` replaces the quota-only executor trigger while keeping its accepted-base
evidence path. Further: the authorship set, replacement audit and verdict-shopping prohibition (24.4); validation
evidence integrity from the PR #462 reporting lesson, standing operational authorization, safe environment
preparation, secondary-route grants and the A–B–C continuity rules (24.5); model-native prompt profiles and
controller-mediated synergy (24.6); fresh controller reconstruction, `ROUTE_ASSIGNMENT_STATE_RESOLUTION` generalizing
`SOL_ROUTE_STATE_RESOLUTION`, and a common auditor admission that checks route authority rather than the primary's
availability (24.7); execution accounting with the normal 2 / 4 targets, a normal recovery reserve and a normal
ceiling of five as operational defaults, a bounded human-granted lifecycle extension and an additional repair and
re-audit, with `FIXED_POINT_STOP` kept as the normal safety default and every execution still counted (24.8); Dot
(24.9); human selection attestation and the effort contradiction rule (24.12); a five-class policy hierarchy
separating hard invariants from bounded human discretion and operational defaults (24.13); and model-role
qualification and activation, bounded adoption recovery, qualification failure classes, conditional activation
authority, adopted-role continuity, future model adoption and the dual-route state model, with every completed
transition kept as a labelled HISTORICAL record (24.14). Sections 2–6, 8, 18 and 19, the host adapters, the prompting
guides and the companion docs were aligned, and `AGENTS.md` became a minimal entrypoint. It weakens no product-safety,
independence, exact-head, validation, one-writer, one-PR or merge boundary, activates no model, completes no
qualification and applies to no earlier lifecycle. Docs/setup only: no product code, tests, scripts, workflows, hooks,
validators, schemas or dependencies touched.*
