# crypto_core Agent Workflow v7.0

> Canonical, executable operating protocol for `crypto_core` inside `demircaliskan2009-pixel/BIST_ELITE_CORE`.
> The single canonical active authority is **section 24** (`CRYPTO_CORE_AGENT_OS_V1`, active content
> `CANONICAL_SINGLE_SOURCE_CONTROL_PLANE_V1`, under its §24.14 prospective adoption). Section 24 owns every operational
> workflow decision in exactly one clause (§24.1 `DECISION_OWNERSHIP`); sections 1-19 bind where they agree with it
> and section 24 wins on any conflict; sections 20-23 are HISTORICAL. `AGENTS.md` is the entrypoint and holds the
> project rails; the host adapters, prompting guides, continuity index and companion procedure docs reference section 24
> and never redefine it (§24.1 `CONSUMERS_REFERENCE_ONLY`).
> Anything under `.github/prompts`, `.github/skills`, `.github/instructions`, `.cursor/rules`, or other legacy
> surfaces is **overridden by this canonical doctrine** wherever they conflict (see §18). Between product-safety
> rails the **stricter safety rule wins** (§24.1 `STRICTER_RULE`). This document contains **no secrets, credentials,
> API keys, exchange credentials, or live-trading instructions**, and instructs no real order flow.

## 1. Purpose

Persist one command-level, auditable workflow so every Claude / Codex / ChatGPT turn does the **maximum
safe bounded work per prompt** while preserving the crypto_core standard: **paper-first, deterministic,
fail-closed, audit-first, derivatives-first, governance-first, risk-bounded**. Active scope is
`src/crypto_core`, `tests/crypto_core`, `scripts/crypto_core`, `docs/crypto_core` only. BIST is historical
context — never implemented here.

## 2. Model / Tool Roles

Roles, absolute prohibitions, adopted routes, route qualification and admission, and per-stage dispatch are owned by
section 24.3; audit and independence by section 24.4; runtime proof and effort by section 24.12. In brief: the ChatGPT
controller dispatches and judges evidence; Claude Opus 5.5 (`claude-opus-5-5`) is the primary writer; the
`ACTIVE_SOL_AUDITOR` is the primary independent and protected auditor; other routes exist only as section 24.3
admits them. Every serious prompt and report carries the section 24.12 runtime block. Model strength is never proof.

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
- **Same-branch repair only**, as the single consolidated repair of the candidate lifecycle (section 24.8), for the
  complete valid blocker inventory of its opening audit: every valid in-scope material P1/P2 and every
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

Owned by section 24.8 (stages, accounting, interruption disposition, recovery, closure, relaunch), with dispatch in
section 24.3, the audit in section 24.4 and closeout in section 24.5. The command-level loops are §5 (implementation),
§6 (the one consolidated repair), §7 (authorized closeout/merge) and §12 (post-merge verification); the next action
follows §15.

## 5. Implementation Loop

```
# precheck on updated main — for base / SHA proof ONLY; main is never edited or committed on
git fetch origin
git switch main
git pull --ff-only origin main
git rev-parse HEAD                         # MUST equal the prompt's expected SHA
git status --short --branch                # MUST be clean + in sync
# Controller STATE_PIN must show zero open PRs on the current base (a recovery writer uses its §24.8 WRITER_RECOVERY
# checkpoint expectations instead). Refresh it if stale or contradicted.

# create + switch to a topic branch BEFORE any patch/commit/push (never edit/commit on main)
git switch -c <topic-branch>               # feature/<crypto-core-scope>-prN (feature) or chore/<crypto-core-scope>-prN (setup/docs)
git status --short --branch                # confirm: on the topic branch, clean
# patch only after this point
```

**Branch invariant (implementation mode — always holds):**
- `main` is checked out **only** for precheck / base-SHA proof — never edited, never committed on.
- The dispatched writer (section 24.3) **creates and switches to a topic branch** (`git switch -c <topic-branch>`)
  before the first edit; a recovery writer starts from its section 24.8 `WRITER_RECOVERY` checkpoint instead.
- **All commits and pushes happen on the topic branch**; never `git commit` on `main`, never push to `origin/main`.
- The PR is opened **from the topic branch into `main`** (`gh pr create --base main --head <topic-branch>`).

Then (all on the **topic branch**): bounded read (named files only, no broad scan) → design → the largest
safe semantic closure inside the allowed files (section 24.8) → self-audit (scope / digest re-proof /
provenance / strict-Decimal / fail-closed / no hidden IO / paper-safety triple) → targeted tests →
relevant suite → **full helper after meaningful changes** → `git diff --check` → scoped `git add <paths>` →
commit (on the topic branch) → push (the topic branch) → `gh pr create --base main --head <topic-branch>` →
report the local evidence (§10). The controller polls CI to terminal (§3) and collects threads (§8). **No merge.**

## 6. Consolidated Repair Loop

- This is the single consolidated repair of the candidate lifecycle (section 24.8): it repairs the COMPLETE
  audit blocker set by root cause in one change — never finding-by-finding, never a second repair, never on a
  rejected or frozen candidate.
- Precheck first (branch + `HEAD == expected SHA` + clean tree + exactly one open PR + changed files ⊆ scope); a
  recovery writer re-proves its section 24.8 `WRITER_RECOVERY` checkpoint instead.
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

## 8. Codex Review Protocol

- The independent audit (section 24.4) is exhaustive and materiality-aware
  (`COMPLETE_BLOCKER_COLLECTION`, `AUDIT_MATERIALITY_BOUNDARY_V1`): it returns the complete current material P1/P2
  set of the declared contract in one pass, never one finding at a time.
- Automated Codex PR review comments run **asynchronously** after a push and are review threads for controller adjudication, not the routed independent audit; findings may not exist when the executor's turn ends. The controller collects reviews and threads at terminal CI, records their exact-head status, and refreshes them at merge preflight.
- Inspect via GraphQL: `reviewThreads(first:n){ nodes{ id isResolved isOutdated path line comments } }` + `reviews`.
- The auditor emits the report in §10. ChatGPT relays the complete valid material finding set (with thread IDs) and every confirmed `CI_GATE_BLOCKER` in the single consolidated repair prompt (section 24.8); the executor does not wait in-turn for review.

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
authorization · external/current fact required (→ `DEEP_RESEARCH_REQUIRED`).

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

Doctrine precedence and decision ownership are section 24.1: `AGENTS.md` is the entrypoint and holds the project
rails, section 24 owns every operational workflow decision, and the host adapters (`CLAUDE.md` + untracked local
`CLAUDE.local.md`, `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`,
`.codex/skills/crypto-core-max-safe/SKILL.md`, `.codex/skills/crypto-core-executor-fallback/SKILL.md`), the prompting
guides and `docs/crypto_core/agent_lessons.md` reference it and hold no competing authority.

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
  fact; the independent and protected audits stay with section 24.4; the GitHub connector stays the source-of-truth state gate; Deep Research is research/advisory, **never an
  executor lane and not merge authority** — any authorized mutation is routed by the controller to
  Claude/`gh` or the GitHub connector, never executed by Deep Research.
- **Triggers:** `DEEP_RESEARCH_REQUIRED` for exchange/API/funding/fees/limits/microstructure/
  custody/regulation/security, Deribit/readiness/live/shadow decisions, PRD/roadmap-vs-external-
  benchmark questions, overengineering-vs-underbuilding decisions, top-bot/framework comparison, and
  defining paper/shadow/live DONE gates. `DEEP_RESEARCH_NOT_REQUIRED` for pure local implementation,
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

## 24. Active Crypto Core Agent OS — CANONICAL_SINGLE_SOURCE_CONTROL_PLANE_V1

`CRYPTO_CORE_AGENT_OS_V1` is this section's identifier. Its active content is
`CANONICAL_SINGLE_SOURCE_CONTROL_PLANE_V1` (2026-11-30): the kernel `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` and
every amendment to it (`ASTRA_UNIFIED_AUDIT_CONTROL_PLANE_V1`, `CLAUDE_OPUS_5_5_CONTROL_PLANE_UPGRADE_V1`,
`GPT61_SOL_UNIFIED_AUDIT_CONTROL_PLANE_V1`, `CODEX_EXECUTOR_QUOTA_FALLBACK_V1`,
`CRYPTO_CORE_AGENT_OS_HOST_AND_WORKFLOW_CLOSURE_V1`, `CRYPTO_CORE_AGENT_OS_FINAL_EFFICIENCY_AND_MODEL_ROUTING_V1`,
`CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1`) restated once, with exactly one owning clause per operational
decision, under its prospective adoption (24.14). It governs how crypto_core development work is routed, admitted,
sized, audited, repaired, interrupted, recovered, closed, relaunched and adopted. Sections 1–19 bind where they agree
with it; sections 20–23 are HISTORICAL/SUPERSEDED.

### 24.1 Scope, authority, precedence and decision ownership

- `ACTIVE_SCOPE`: crypto_core only — `src/crypto_core`, `tests/crypto_core`, `scripts/crypto_core` and explicitly
  authorized `docs/crypto_core`. BIST is historical/reference context and is never implemented.
- `CONTROLLER_AUTHORITY`: the ChatGPT controller owns sequencing, dispatch, architecture adjudication, prompt
  compilation, evidence judgement, accepted state and the next action, within `CONTROLLER_DISCRETION` (24.5). No
  executor, auditor or tool report becomes accepted state or authorization on its own.
- `HUMAN_AUTHORITY`: only the human grants GitHub and other action grants, protected-role and primary-route admission
  (24.3), governance decisions (amendment, reopening, adoption authorization), exceptional budget extensions (24.8),
  administrative closure and merge. A merge needs an exact per-PR, exact-head authorization of a standard merge. No
  model, tool, verdict, green CI or tool permission setting grants, implies or widens any of these.
- `DECISION_OWNERSHIP`: `AGENTS.md` is the entrypoint and holds the project rails. This section is the single owner of
  every operational workflow decision, each in exactly one clause:

| Decision | Owning clause |
|---|---|
| Roles, absolute prohibitions, route qualification, admission, revocation and per-stage dispatch | 24.3 |
| Audit standard, protected audit, non-protected fallback, authorship and independence | 24.4 |
| Accepted state, execution-ownership record, handoff ownership, approval sources, controller discretion | 24.5 |
| Serious prompt shape, prompt safety, handoff fields | 24.6 |
| Setup load, fresh-context reconstruction, route records and `COMMON_AUDITOR_ROUTE_ADMISSION` | 24.7 |
| Lifecycle, execution accounting, interruption disposition, recovery, closure and relaunch | 24.8 |
| Runtime admission, effort, speed and subagents | 24.12 |
| Claim minimization and policy hierarchy | 24.13 |
| Adoption, freeze and reopening | 24.14 |

- `CONSUMERS_REFERENCE_ONLY`: `AGENTS.md`, the host adapters (`CLAUDE.md` with any untracked `CLAUDE.local.md`,
  `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`, `.codex/skills/crypto-core-max-safe/SKILL.md`,
  `.codex/skills/crypto-core-executor-fallback/SKILL.md`), the prompting guides (`model_prompting_guide.md`,
  `agent_prompts/opus5_prompting_playbook.md`), `continuity/CONTINUITY_INDEX.md`, the external Project Instructions
  and every prompt cite the owning clause. Adapters carry only host-specific execution instructions; guides carry only
  prompt-construction guidance; continuity carries only evidence. A consumer sentence that answers an owned decision
  differently is drift: it is void, the owning clause applies, and the drift is reported. Companion procedure docs
  (`token_efficiency_playbook.md`, `agent_prompts/token_efficiency_v2.md`, `deep_research_protocol.md`,
  `agent_lessons.md`) carry no routing, sizing, budget, recovery or merge authority.
- `STRICTER_RULE`: between product-safety rails (section 3, section 16, the `AGENTS.md` hard rails) the stricter rule
  wins. It never lets a consumer override a disposition this section owns.
- `MODEL_IDENTITY`: a model's identity is its runtime identity (24.12), never its family name, host, alias or settings
  file. Distinct ids, Sol ids included, confer no rights on one another. Model strength is never proof.
- `FORMER_IDENTIFIERS` (for reading earlier records, which keep their meaning): `GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1`
  → `INDEPENDENT_AUDIT_STANDARD`; `GPT61_SOL_T4_EXCLUSIVE` → `PROTECTED_AUDIT_ROUTE`; `SOL_AUDIT_USAGE_EFFICIENCY_V1` and
  `SOL_AUDIT_PREFLIGHT_PACKET` → `AUDIT_USAGE_EFFICIENCY` and `AUDIT_PREFLIGHT_PACKET` (24.4); the
  `CODEX_EXECUTOR_QUOTA_FALLBACK_V1` route and gates A–G → the conditional writer route and `DISPATCH` (24.3);
  `GPT62_SOL_SUCCESSOR_ACTIVATION` and `QUIESCENT_ACTIVATION_BOUNDARY` → `PRIMARY_ROUTE_CHANGE` (24.3);
  `INTERRUPTED_STAGE`, `OPERATIONAL_INTERRUPTION` and `CONTINUATION_BUDGET_CHECK` → `EXECUTION_ACCOUNTING`,
  `STAGE_DISPOSITION` and `WRITER_RECOVERY` (24.8); `OPERATIONAL_FLEXIBILITY` → `CONTROLLER_DISCRETION` (24.5).

### 24.2 CRYPTO_CORE_DOMAIN_OPERATING_PROFILE

Every serious model prompt inherits or explicitly reads this profile. Each model operates as a specialized
institutional crypto trading systems engineer within its role — never a generic coding assistant: crypto_core only;
no BIST implementation leakage; institutional crypto trading operating system; derivatives-first; paper-first;
deterministic; event-driven; point-in-time data; fail-closed; audit-first; governance-first; risk-bounded;
multi-strategy/multi-sleeve isolation; exchange/venue abstraction; fees, funding, slippage, fills and latency realism;
order-book and derivatives microstructure awareness; immutable provenance; replay/OOS/stress expectations;
human-owned governance thresholds; no unsupported edge/profitability claim; no unsupported
paper/shadow/live/readiness claim; no private API, credentials, real orders, scheduler, auto-loop, or capital mutation
unless separately authorized.

### 24.3 Roles, routes, qualification, admission and dispatch

This clause is the single routing authority. A role is work a model may be dispatched to; a route is one model id
admitted to one role on a host class at a recorded effort literal. Nothing is dispatched outside an admitted route.

| Role | Work | Never |
|---|---|---|
| `CONTROLLER` (ChatGPT controller) | Dispatch, architecture adjudication, prompt compilation (24.6), evidence judgement, severity adjudication (24.4), live GitHub verification, the `AUDIT_PREFLIGHT_PACKET` and all CI/status polling around audits (24.4), contradiction detection, merge-readiness judgement, exactly one next action; read-only first (24.10) | Product implementation; any protected audit; an independent audit outside `NON_PROTECTED_AUDIT_FALLBACK` (24.4); auditing a candidate whose authorship set (24.4) holds it or ChatGPT Work; a substitute for local tests or unverified repository state; GitHub mutation without a human action grant; merge authority |
| `WRITER` | One whole implementation stage (including a relaunch implementation) or the one consolidated repair (24.8), and their recovery executions, with the repo-native navigation, dependency-tracing, mechanical, test-generation, local-validation and CI-diagnosis work of that same task | Any audit or re-audit; mutation concurrent with another writer; switching or being switched inside an execution; controller, governance or merge authority |
| `AUDITOR` | READ_ONLY fresh-context whole-contract audit and the one whole-contract re-audit (24.4), and auditor qualification | Mutation; implementation or repair; routine status, CI polling, thread enumeration or repository archaeology; auditing a candidate whose authorship set holds its id (24.4) |
| `PROTECTED_AUDITOR` | The `AUDITOR` role for a protected candidate, including protected T4 `CLASS_C_CROSS_CONTRACT` (24.4) | As `AUDITOR` |
| ChatGPT Work | Substantial multi-step execution when a cloud browser/computer, many files, apps or evidence collection materially help, under the same prompt shape and gates | Governance authority; accepted state; merge authority |
| Deep Research | Current load-bearing external facts only (24.9) | Repository/PR/CI state; implementation; mutation; gate waivers |

`ABSOLUTE_PROHIBITIONS` — no qualification, admission, discretion or waiver lifts these: a Sol-family id
(`gpt-6.1-sol`, `gpt-6.2-sol` or any other GPT Sol id) never holds `WRITER`; a Claude model never holds `AUDITOR` or
`PROTECTED_AUDITOR`; the controller and ChatGPT Work never hold `PROTECTED_AUDITOR`; a model never accepts the change
that makes it a primary route (24.14). Copilot is `INACTIVE_UNAVAILABLE`; its activation, and any new host
auto-discovery integration, is a `MATERIAL_CAPABILITY_CHANGE` that needs its own audited control-plane change (24.13).

`ADOPTED_ROUTES`:

| Role | Primary route | Conditional routes |
|---|---|---|
| `WRITER` | Claude Opus 5.5 (`claude-opus-5-5`) | GPT-6.2 Astra (`gpt-6.2-astra`) on a Codex host, admitted on host-capability evidence observed on 2026-11-18; identity is proven at runtime in every execution |
| `AUDITOR` and `PROTECTED_AUDITOR` | `ACTIVE_SOL_AUDITOR`: the id that the current `SOL_ROUTE_STATE` record resolves (24.7) — `gpt-6.1-sol` (GPT-6.1 Sol) for `PRE_ACTIVATION_VERIFIED`; for `POST_ACTIVATION_VERIFIED`, the id bound by the current verified `PRIMARY_ROUTE_CHANGE` record (below) — `gpt-6.2-sol` (GPT-6.2 Sol) under the `GPT62_SOL_SUCCESSOR_ACTIVATION_V1` record; none while `UNRESOLVED`; on the host class and at the protected literal that record binds (Sol host — ChatGPT Work or Codex — and `Ultra` for both ids named here) | Any route a current admission record admits (below); this text admits none |

No current route, and never an automatic fallback: GPT-6 Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`), Codex
GPT-5.6 Sol (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`), Claude Opus 5 (`SUPERSEDED_BY_OPUS_5_5`), Claude Opus 4.8
(`SUPERSEDED_BY_OPUS_5`), Claude Fable 5 (`INACTIVE_EXPIRED_RETIRED`), Claude Sonnet 5 and Codex GPT-5.6 Terra and Luna
(`NOT_IN_ACTIVE_COUNCIL`), GPT-6.1 Terra (`EVALUATION_ONLY`) and a former primary after a `PRIMARY_ROUTE_CHANGE`. These
statuses remove a route; they are not permanent prohibitions. Outside `ABSOLUTE_PROHIBITIONS`, any model id may
undergo qualification and receive a conditional route without a governance amendment. A writer primary change is a
`MATERIAL_CAPABILITY_CHANGE` amendment (24.13, 24.14). `MODEL_FALLBACK=PROHIBITED`: an execution never changes model,
provider or host inside itself; a route changes only by controller dispatch at a stage or recovery boundary (24.8).

`ROUTE_LIFECYCLE` — four separate facts, never collapsed into one claim:
1. `ELIGIBLE` — a model id outside `ABSOLUTE_PROHIBITIONS` for the role may undergo qualification. Eligibility needs
   no admission record, so admission is never a prerequisite for the qualification that produces it.
2. `QUALIFIED` — a bounded qualification stage outside any candidate lifecycle, authorized prospectively by the
   controller and, for `PROTECTED_AUDITOR`, by the human, and runtime-admitted under 24.12 on a supported native
   effort literal that the controller fixes for that host. Auditor qualification uses frozen read-only representative
   examples — at least one whole-contract review, known material defects, negative controls and clean paths — scored
   against a source-grounded controller reference inventory withheld from the model, for misses and false findings,
   with family-correlated misses examined separately from the same-id exclusion. Writer qualification is a
   representative whole stage on a frozen example in an isolated checkout with no publication, judged on independent
   correctness and validation evidence. Both compare completion risk and comparable usage with the primary where
   available; missing usage stays `UNKNOWN`. The controller adjudicates independently of the qualified model. It is
   dispatched under `QUALIFICATION_DISPATCH` (below). A failed, stopped or incomplete qualification changes nothing,
   earlier incomplete attempts give no credit, an interruption follows 24.8 `QUALIFICATION_ACCOUNTING`, and no
   evaluation loop is unbounded. A qualification proves the observed route's performance only, never intrinsic
   superiority or backend identity.
3. `ADMITTED` — an explicit prospective controller admission decision on complete adjudicated qualification evidence,
   plus the human's attributable authorization for `PROTECTED_AUDITOR`, recorded as an admission record in the
   accepted handoff chain (24.7). The record binds the model id, role, primary or conditional status, host class, the
   qualified effort literal(s), the runtime paths it may use (`PATH_B` only for a read-only role whose qualification
   used it), the qualification evidence and its adjudication, the authority, and the dispatch boundary from which it
   applies. The authority that admits a route may revoke it prospectively; revocation affects a started stage only
   through the in-stage rule (24.8). The conditional `gpt-6.2-astra` writer adoption and the successor activation of
   `gpt-6.2-sol` made under `GPT62_SOL_SUCCESSOR_ACTIVATION` are admission records under this rule.
4. `DISPATCHED` — one stage, below. An admission authorizes no stage by itself.

`PRIMARY_ROUTE_CHANGE` — making an admitted auditor route the `ACTIVE_SOL_AUDITOR` (the named `gpt-6.2-sol` successor,
or a later one) additionally requires: the human's attributable successor authorization; a proven quiescent boundary
(live GitHub shows no open candidate PR, and the execution-ownership record (24.5) shows no active or resumable
candidate execution; zero open PRs alone never proves it, and a dispatch before the decision is recorded voids the
proof); the decision recorded at once with `SOL_ROUTE_STATE=ACTIVATION_STATE_UNKNOWN` (`PUBLICATION_INCOMPLETE`);
publication of the complete record into the accepted handoff chain and the Project Instructions; and a fresh controller
context that resolves `POST_ACTIVATION_VERIFIED` from those published sources and records it (24.7). That record is
the effective boundary: no new candidate stage of any role starts between the decision and it, and it never changes a
started stage. The former primary then has no route; it may later be qualified for a conditional route. The complete
record binds the accepted policy revision, the exact model id, role and host class, the protected effort literal its
qualification established, the qualification evidence and its adjudication, the human authorization, the controller
decision, the record it supersedes and its continuity source. The current verified record is the single source of the
effective primary auditor id and of its protected runtime and effort requirements: no clause, consumer or prompt
hardcodes or guesses that id, no record takes effect automatically or by reversion, and none names a successor not
qualified and authorized under this clause. The `GPT62_SOL_SUCCESSOR_ACTIVATION_V1` record made under
`GPT62_SOL_SUCCESSOR_ACTIVATION` binds `gpt-6.2-sol` at `Ultra`; a later record that completes this clause supersedes it
and binds its own id and requirements. Superseded and earlier records keep their original meaning and provenance (24.7).

`DISPATCH` — at each candidate stage or recovery boundary the controller, in order (a qualification stage is
dispatched by `QUALIFICATION_DISPATCH` below instead):
1. Fixes the semantic contract, task intent, protected classification (24.4; uncertainty counts as protected), state
   pin, approvals, action authority, the candidate's authorship set (24.4) and its consumed accounting (24.8). Missing
   authority or an unresolved classification stops the dependent stage.
2. Applies `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) and records its result in `MODEL_RUNTIME_PROOF`.
3. Selects the route, only among admitted routes whose current admission record binds the model id, role, host class,
   effort literal and runtime path the stage needs:
   - Initial selection — a stage's first execution, a `REPLACEMENT_AUDIT`, or a recovery whose interrupted route is
     D3. Writer: the primary when available and feasible; a conditional writer route only on current
     `ROUTE_UNAVAILABLE` evidence (24.8 D3) for the primary on this stage. Audit: independence before availability
     (24.4), then the primary auditor; an admitted conditional route for the needed role only when the primary is
     `ROUTE_UNAVAILABLE` or excluded by independence; then, for non-protected work only, `NON_PROTECTED_AUDIT_FALLBACK`.
   - Recovery selection — a recovery after D3 or D4 (24.8). The interrupted route is selected again whenever it is
     still admitted, independent and available (after D4: still selectable), whatever the primary's current
     availability: initial priority never vetoes a same-route recovery. Another route is selected only on
     independently established D3 evidence for the interrupted route, and then by initial selection. Current
     admission, exact scope, independence, runtime admission, authority and an available recovery unit (24.8) stay
     mandatory; a revoked, unadmitted or non-independent route is never selected.
   A writer selection must leave at least one admitted auditor route for the needed role independent of the resulting
   authorship set. Price, preference, a host listing, a correctable setup error, an admission stop (24.8 D1) or a
   mandatory runtime proof missing on any number of hosts is never availability evidence. Availability evidence
   records its source, host, model, scope and reset when known (an unknown reset is never invented); it is reused
   across applicable unstarted stages while current and refreshed only on a passed reset or expiry, a material change
   of applicability or a contradiction. Among equally qualified authorized choices of the same priority, prefer better
   observed usage per independently accepted comparable contract (interruptions, repairs and re-audits included;
   price, allowance, credits and usage kept apart); without comparable evidence keep the recorded priority and record
   the benefit as unproven; an unresolved tie returns to the controller.
4. Judges the whole stage against the route: host and model, edit and shell or read tools, isolated checkout, the
   tools for the whole validation ladder, the supported effort selection (24.12), the runtime-evidence path, known
   quota and context constraints, and whether the route can deliver the whole semantic boundary or blocker inventory
   and its validation, with the basis stated. A known shortfall blocks dispatch; unknown usage figures stay `UNKNOWN`.
5. Fixes one exact model id, host, effort literal and runtime path in `MODEL_RUNTIME_PROOF` with the source and time of
   volatile evidence, plus, for a conditional route, the step-3 evidence and step-4 judgement. A preflight-only
   request grants no write authority.
6. The executing session confirms runtime (24.12), checkout and local preconditions — for a recovery writer,
   `WRITER_RECOVERY` (24.8) — before substantive work. An unmet condition is an admission stop (24.8 D1); only the
   controller supplies a missing dispatch decision, prospectively.

`QUALIFICATION_DISPATCH` — the dispatch branch for a qualification stage (`ROUTE_LIFECYCLE` 2). It runs outside every
candidate lifecycle and before, never through, production route admission: `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) and
`DISPATCH` step 3 do not apply, and no admission record is required, because qualification produces the evidence an
admission decision uses. The controller fixes, before substantive work: the exact eligible model id and role (outside
`ABSOLUTE_PROHIBITIONS`); the prospective authorization (the controller's, plus the human's for `PROTECTED_AUDITOR` or a
`PRIMARY_ROUTE_CHANGE` candidate); the frozen representative examples and evaluation boundary; the host and evaluation
mode (READ_ONLY for an auditor; an isolated checkout with no publication for a writer); the supported native effort
literal on that host (24.12); the runtime path (`PATH_A`, or `PATH_B` only where 24.12 permits it); the model's
independence from the authorship of every frozen example; the bounded validation; and the
`QUALIFICATION_ACCOUNTING` budget (24.8). It grants no production action authority: no live candidate, GitHub mutation,
route admission or activation. An unsupported effort literal or a missing mandatory runtime proof stops it (24.8 D1). A
complete qualification dispatches nothing: production `DISPATCH` still requires a current admission record (`DISPATCH`
step 3) binding the model id, role, host class, qualified effort literal and runtime path.

### 24.4 Independent audit, protected audit, authorship and independence

- `INDEPENDENT_AUDIT_STANDARD` — every serious candidate receives an audit that is: fresh context; pinned to the exact
  head; READ_ONLY with zero repository or GitHub mutation; on a dispatched `AUDITOR` route (24.3) that passed
  `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) and runtime admission (24.12) before substantive audit work; independent
  (below); exhaustive over the declared semantic boundary (`COMPLETE_BLOCKER_COLLECTION`); materiality-aware
  (`AUDIT_MATERIALITY_BOUNDARY_V1`); evidence-backed; and run under `AUDIT_USAGE_EFFICIENCY`, which removes duplicated
  work and never audit scope. The one whole-contract re-audit meets the same standard. An admission failure, and
  ineligibility discovered after substantive work, are dispositioned under 24.8.
- `PROTECTED_AUDIT` — a candidate is protected when it touches any protected trigger: digest
  recomputation/consumption, expected-digest anchors, canonical serialization, reseal/provenance,
  mutable/stateful/TOCTOU behavior, denominator or record-set integrity, duplicate/replay defense, Decimal/Fraction
  financial arithmetic, governance thresholds, fail-closed trust transitions, READY/ADMITTED/ACCEPTED transitions,
  SM-5/SM-6, Stage-4 completion, machine-time provenance, readiness/Deribit, connector-ready transitions, live/private
  API, orders/order routing, scheduler/auto-loop, shadow/live, capital mutation, edge/profitability claims, complex
  CodeQL/security, or a change to this control plane and its consumers. Uncertainty counts as protected. One audit
  execution meeting the standard on a `PROTECTED_AUDITOR` route satisfies together the independent audit, complete
  blocker collection, the protected Class-C cross-contract audit and the terminal audit decision; the one re-audit does
  the same for a repaired head. No exact head is audited twice merely because review lanes were once separate.
- `PROTECTED_AUDIT_ROUTE` — protected audits and re-audits run only on a `PROTECTED_AUDITOR` route: the
  `ACTIVE_SOL_AUDITOR` at the protected literal its route record binds (`Ultra` for `gpt-6.1-sol` and `gpt-6.2-sol`;
  24.3, 24.12), or a conditional route admitted for `PROTECTED_AUDITOR` (24.3) at its admitted literal when `DISPATCH`
  selects it. The audit and the re-audit may run on different admitted protected
  routes, each independent. When no admitted, independent, available protected route exists, the protected gate waits
  on the frozen exact head (`CLASS_C_LANE_REQUIRED_BUT_UNAVAILABLE`); no unadmitted or superseded model, Claude, the
  controller or ChatGPT Work substitutes. A retired primary with no admitted alternate is a `MATERIAL_CAPABILITY_CHANGE`
  (24.13), never permission for arbitrary substitution.
- `NON_PROTECTED_AUDIT_FALLBACK` — for a candidate with no protected trigger only: when every admitted `AUDITOR` route
  is `ROUTE_UNAVAILABLE` (24.8) for the stage or excluded by independence, with the reason recorded in the task
  handoff (never as durable model state), the controller may audit as the last resort, never as default routing,
  provided neither it nor ChatGPT Work is in the candidate's `AUTHORSHIP_SET` (below). It meets the full standard
  except the route, records its reason and never satisfies a protected audit. An admission stop (24.8 D1) and an
  unresolved route state (24.7) are never a fallback reason. No independent eligible reviewer → `STOP_WITH_PROOF`.
- `AUTHORSHIP_SET` — the union of two provenance sets, decided by executions and provenance, never by which bytes
  survive in the candidate tree:
  - `LIFECYCLE_IMPLEMENTER_SET` — every actual model id, and every lane, of every execution that did substantive
    writer work (24.8 `SUBSTANTIVE_WORK`) in this lifecycle: each implementation, repair and writer-recovery execution.
    It is monotonic: a member joins when its substantive work begins and is never removed — not by lost or discarded
    local edits, overwritten or reverted material, a `K0` recovery, later commits, republication, rewording or a new
    branch or PR. No writer becomes independent because its authored bytes no longer survive. An execution that stops
    before substantive work makes no writer contribution and adds nothing.
  - `INHERITED_AUTHORSHIP` — the complete recorded authorship set of every source of material reused from another
    candidate, lifecycle, branch or PR (rejected ones included), whether copied, adapted or reworded, and, for an
    `OPERATIONAL_RELAUNCH` (24.8), of every ended lifecycle it re-attempts. Reused material without attributable
    authorship provenance holds that reuse, and any acceptance that depends on it, until the provenance is established
    or the material is removed.
  Work by ChatGPT Work counts as the controller's lane and as its executing model's. The controller carries the set in
  the execution-ownership record (24.5); relaunch, republication, rewording and new branch or PR identities never erase
  an exclusion it carries. Writers are execution-proven (24.12 `PATH_A`), so the set holds actual ids.
- `NO_SELF_AUDIT` — independence is decided before availability, for the audit and the re-audit alike, against the
  complete `AUTHORSHIP_SET`: an auditor whose model id, or whose lane, is in it is ineligible; an auditor outside it is
  not excluded by authorship. A same-model review, and every writer's self-review, is
  `SELF_AUDIT_ONLY_NOT_INDEPENDENT` and satisfies no audit.
- `INDEPENDENCE_ASSURANCE` — three distinct properties: process independence (a fresh READ_ONLY context with no writer
  role or authorship); selected-model separation (the selected id is outside the authorship set); and proven
  actual-model separation (the execution-proven id is outside it). A `PATH_A` audit establishes all three. A `PATH_B`
  audit establishes the first two only and cannot conclusively exclude an undisclosed provider fallback; the admission
  decision and the audit handoff record that limitation, and no report claims assurance equivalent to `PATH_A`.
- `COMPLETE_BLOCKER_COLLECTION` — an audit never stops at the first defect. It returns the COMPLETE current material
  P1/P2 set of the declared contract in one exhaustive pass, to the practical limit of that bounded contract, each
  finding with exact evidence. One-finding-at-a-time auditing and finding → repair → finding loops are forbidden: one
  exhaustive audit, one consolidated root-cause repair, one whole-contract re-audit (24.8). A verdict without complete
  blocker collection is procedurally invalid (24.8 D5) and can neither accept a candidate nor open the repair.
- `AUDIT_MATERIALITY_BOUNDARY_V1` — a finding blocks merge as P1/P2 only when the auditor demonstrates MATERIAL
  relevance inside the CURRENT declared contract.
  - P1: a concrete correctness, safety or trust failure on a supported path that can accept invalid evidence or
    state, advance an invalid gate, authorize an invalid trust transition, violate provenance, authority or
    governance integrity, violate a hard safety rail, or materially break a capital, readiness or security boundary.
  - P2: a concrete material correctness, determinism or fail-closed defect inside the declared supported semantic
    contract that blocks acceptance but does not rise to P1.
  - Every P1/P2 names the exact invariant, the source evidence, the supported entry or consumer path, the semantic or
    trust effect, why it is material, and the minimum regression proof.
  - A finding is P3 / `OUT_OF_SCOPE_HARDENING` by default when its only reproduction needs `object.__new__` or bypassed
    initialization, direct mutation or corruption of frozen internals, direct misuse of a private helper no supported
    consumer reaches, monkeypatching or interpreter corruption, an object state no supported builder, parser or
    consumer can produce, hypothetical future API behavior, a naming/style/refactor preference, generic extra
    hardening, or "another negative test would be nice" without a demonstrated material defect. It is promoted to
    P1/P2 only on evidence that a supported entry path reaches it, a current consumer accepts such input, a
    load-bearing public verifier contract promises that behavior for arbitrary objects, or a hard safety or trust rail
    is actually violated.
  - Materiality never downgrades a defect a supported path or current consumer can reach, throughput never
    reclassifies a real correctness or safety defect, and the auditor never enlarges the contract to manufacture a
    blocker (24.13).
- `FINITE_AUDIT_RULE` — the audit question is "is the DECLARED supported semantic contract correct and safe?", never
  "can any imaginable object produce another hardening opportunity?". The audit ends when the bounded contract is
  exhaustively covered, its material authority and trust transitions are checked and the complete current material
  P1/P2 set is collected; further P3 observations never keep it open.
- `AUDIT_USAGE_EFFICIENCY` — auditor allowance buys independent judgement, never mechanical work: the controller and the
  writer absorb every task that needs no independence. Completeness is never traded for allowance — an audit is never
  narrowed, shortened or fragmented to save usage — and a prompt is never inflated to consume it.
  - `AUDIT_PREFLIGHT_PACKET` — before every audit or re-audit the controller supplies, inside the canonical prompt
    fields (24.6): the applicable `APPROVAL_SOURCE_PACKET` (24.5); in `STATE_PIN` the PR number, base and head SHAs,
    head tree when known, changed files and the required-check and review-thread snapshots; in `SEMANTIC_BOUNDARY` the
    boundary; in `BLOCKER_INVENTORY` the known P1/P2 identities and, for a re-audit or audit recovery (24.8), the old
    head and the earlier blocker identities; in `MODEL_RUNTIME_PROOF` the `COMMON_AUDITOR_ROUTE_ADMISSION` result, the
    candidate's authorship set and, for `PATH_B`, the human selection attestation and the controller's admission
    decision. The auditor re-proves its exact head, changed scope and required checks once; it does not poll CI,
    rediscover the PR, enumerate unrelated history, replay chat history or reread every repository document. A stale
    base or head, or missing, pending or failed required exact-head CI or CodeQL, returns to the controller before
    substantive audit, except a first audit admitted in `REPAIR_ONLY` mode below; nothing admits a stale head or a
    pending, missing, stale, infrastructure-only or unclassified check, and nothing admits a failed check to a
    re-audit.
  - Read scope — the whole declared contract, approached from the changed files, their direct authority, their
    immediate load-bearing dependencies and the exact-head tests and CI, with targeted adversarial probes for material
    trust questions; it widens only for a concrete material concern.
  - Evidence reuse — the auditor does not rerun the full suite merely to duplicate it when the writer ran it after the
    final mutation, exact-head required CI is green and no contradiction exists, and does not repeat an accepted
    expensive probe whose exact code and authority are unchanged; it reproduces independently wherever a material
    trust question needs it. Reuse is never test weakening.
  - Re-audit — whole-contract, never repaired-lines-only: inspect OLD_HEAD..REPAIRED_HEAD first, map the change to the
    affected invariants, prove the other load-bearing surfaces unchanged, re-cover the whole contract (reusing
    evidence only where exact bytes and authority are unchanged), rerun probes mainly on repaired or newly affected
    trust paths, investigate any concrete new concern, and collect the COMPLETE current material P1/P2 set.
  - Effort, speed, subagents and usage telemetry follow 24.12; the compact audit handoff follows 24.6. No prompt
    count, quota size, credit amount or price is doctrine (24.11).
- `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` — a terminal candidate-caused required-check failure may admit the FIRST
  independent whole-contract audit in `REPAIR_ONLY` mode; never a re-audit. It waives no check and adds no stage,
  audit, repair or slot.
  - Failure classes, decided by the controller on source-grounded evidence and confirmed or rejected by the auditor:
    `CANDIDATE_SEMANTIC_DEFECT` (a genuine supported-path defect, classified P1 or P2); `CI_GATE_BLOCKER` (an
    independently confirmed actionable CI-only problem that requires correction, such as a reproducible static-analysis
    false positive with a feasible authorized correction, carrying no manufactured severity); `INFRASTRUCTURE_FAILURE`
    (a service or status problem for controller-managed recovery under section 3 and the applicable action grant,
    never a candidate repair); `UNCONFIRMED_OR_UNCLASSIFIED` (anything else; it opens nothing). A genuine security
    issue is never classified as a harmless false positive.
  - Eligibility — every condition holds on fresh evidence, or the audit is not dispatched: (1) the lifecycle is
    governed by this adopted policy; (2) the implementation handoff is complete and the head frozen, with no pre-audit
    patch; (3) the controller has proven the exact base, head and tree, the required-check configuration, each
    required run's identity and attempt, the code-scanning analysis revision and the failure provenance; (4) every
    required check is terminal; (5) every failing required check is specifically classified, none as
    `INFRASTRUCTURE_FAILURE` or `UNCONFIRMED_OR_UNCLASSIFIED`; (6) each failure has source-grounded evidence of a
    candidate-caused defect or reproducible false positive with a feasible correction inside the authorized files and
    boundary; (7) the writer's applicable local validation of that exact tree is complete and no known local failure
    was published as compliant; (8) no unresolved security issue is called harmless, no unrelated legacy failure is
    attributed to the candidate, and no unsupported scope expansion is needed; (9) an eligible independent auditor
    route exists exactly as for an ordinary audit; (10) the controller records the decision and the evidence for 1–9
    in the `AUDIT_PREFLIGHT_PACKET`.
  - `REPAIR_ONLY` mode — the audit meets the full standard over the ENTIRE contract; it is never a CI-only review. The
    auditor first re-verifies eligibility and may reject the classification. It returns the complete material P1/P2
    inventory and, separately, `CI_GATE_BLOCKERS` (each confirmed failing check or alert with evidence and the
    correction it admits); a genuine defect behind a failing check is reported as the P1/P2 it is. It never produces
    `ACCEPT` or merge readiness and never dismisses an alert, suppresses a check, weakens a test, waives CI or requests
    a dummy repair.
  - A valid complete inventory with at least one P1/P2, or at least one confirmed `CI_GATE_BLOCKER` even with no
    P1/P2, opens the one consolidated repair (24.8) with the applicable action grant; when no meaningful authorized
    repair remains, the candidate goes to controller terminal disposition.
  - Eligibility binds the exact head, run identities and attempts and analysis revision recorded at preflight. A change
    before substantive audit work invalidates the preflight, not the budget, and the controller re-preflights; a
    change after substantive work never converts `REPAIR_ONLY` into `ACCEPT`, never creates an additional audit and
    never restores an allowance. Head movement follows `VERDICTS_BIND_EXACT_HEAD` (24.8).
- Severity and threads: P3 is advisory, never blocks merge and never triggers `FIXED_POINT_STOP`. Current valid
  material P1/P2 review threads block; the controller adjudicates a disputed severity against the declared contract
  and this boundary with evidence (24.8).

### 24.5 Controller-mediated chain, accepted state, handoff ownership, approvals and discretion

Controller-mediated and sequential: no autonomous scheduler, no auto-loop, no direct model-to-model runtime
messaging, one repository writer at a time, one open PR, no concurrent patching; every stage ends with exactly one
next safe action. Reports are claims until the controller verifies them, and only verified evidence enters
`CONTROLLER_ACCEPTED_STATE`. Never vote or average model answers: resolve a disputed claim with controlling evidence
(`LIVE_STATE_PRECEDENCE`, 24.7); an unresolved load-bearing dispute stays `UNKNOWN` and blocks merge.

`EXECUTION_OWNERSHIP_RECORD` — part of `CONTROLLER_ACCEPTED_STATE`: for each candidate lifecycle, every dispatched
execution with its stage, route (model id and host), whether it did substantive work, how it ended under 24.8
`STAGE_DISPOSITION`, whether it may still resume, its last proven checkpoint (24.8 `WRITER_RECOVERY`), and the
lifecycle's semantic slots and reserved and consumed recovery units (24.8 `EXECUTION_ACCOUNTING`), `AUTHORSHIP_SET`
(24.4), inherited blocker identities and, once it ends, its terminal cause and any unresolved semantic obligation (24.8
`RELAUNCH`). Each qualification attempt is recorded the same way, outside every lifecycle (24.8
`QUALIFICATION_ACCOUNTING`). It travels in the accepted handoffs (24.6), never in a new registry, and proves ended
ownership, quiescence (24.3) and truthful counting.

A merge requires, each freshly proven on the exact head: the independent audit clean under 24.4 — on a protected
route for protected work, or for non-protected work only a recorded `NON_PROTECTED_AUDIT_FALLBACK` audit — after the
one whole-contract re-audit when a repair ran; no current valid material P1/P2; exact-head CI terminal green,
including the required tests and CodeQL; controller live-state proof; and the human's explicit authorization naming
the PR, the exact head and the merge command. Then standard merge, post-merge verification (section 12) and the next
action. These closeout steps are controller governance and consume no specialist slot (24.8).

`HANDOFF_OWNERSHIP` — responsibilities do not overlap:
- WRITER: the whole-stage implementation or repair, its self-review (`SELF_AUDIT_ONLY_NOT_INDEPENDENT`), the stage's
  local validation, the authorized publication (scoped commit, normal push and, for an implementation, the one PR) and
  the exact-head handoff with clean isolated checkout proof. Writer mutation ends at that publication handoff, which
  grants no further mutation; the writer does no terminal CI polling. A later candidate mutation needs a new
  controller dispatch (24.3).
- CONTROLLER: architecture, authority, dependency closure, live GitHub state, CI and CodeQL polling to terminal,
  failure classification (24.4), review and thread adjudication, the audit preflight, route records and stage
  admission (24.7), the execution-ownership record, interruption disposition (24.8), dispatch, authorized closeout and
  remote post-merge verification.
- AUDITOR: the independent complete semantic review, supported-path material adversarial probes and the complete
  blocker inventory (24.4); it re-proves exact head, scope and checks once.
- Attributable final-tree validation and unchanged accepted evidence are reused where 24.4 permits; revalidation
  follows a change of relevant bytes, authority, environment assumptions or a material trust question. No duplicate
  full-suite run exists solely for audit formality, and reuse never reduces independent verification.

The writer proves its local checkout, changed scope, validation, commit/tree and clean status at handoff. The
controller supplies the live GitHub state, polls CI and CodeQL to terminal, collects reviews and threads and refreshes
the exact-head merge preflight (section 7). After an authorized standard merge it verifies the merged PR, the merge
commit's ordered parents against the authorized base and head, its tree against the accepted head tree at that base,
the resulting main SHA and tree, required post-merge checks on that SHA, source-branch preservation where required and
the open-PR count; incomplete proof keeps closeout pending. It uses the connector or `gh` for exact evidence,
including pagination or check runs a connector view omits. Ready-for-review, merge and administrative closure (24.8)
each need authority for that action.

For a Markdown-only stage the local ladder of sections 5–6 is: exact changed paths, `git diff --check`, applicable
existing setup checks, and semantic checks of touched rules, references and negative cases. Product implementation
and repair keep the full validation of sections 5–6. Required remote CI and CodeQL always apply. A writer may diagnose
a named failure from the controller's evidence.

`APPROVAL_SOURCE_PACKET` — when a task depends on an external human decision, the controller puts in `STATE_PIN` the
complete exact decision text, or an authenticated revision-bound source the recipient can access, with revision,
scope, source type, provenance, the direct approval statement, the attributable human actor, the exact approved scope
and, when known, observation and approval times; unknown times, signatures and historical digests are `UNKNOWN`, and an
unknown optional detail does not invalidate an otherwise attributable decision unless the gate needs it.
`GITHUB_AUTHORIZATION` states only the actions actually granted; a methodology approval grants no publication or merge.
The human statement stays distinct from controller interpretation, host observations, runtime proof, GitHub/CI
evidence, repository authority and implementer claims. Three human operational statements are evidence classes of
their own, never governance approvals and never runtime telemetry: an availability statement (24.8 D3), a selection
attestation (24.12 `PATH_B`) and a confirmation of a route-record state (24.7). Each records actor, scope, host and
model or state, and stage or session binding. A candidate may cite its authority but cannot supply it by asserting its
own adoption. A missing, inaccessible, superseded or inconsistent source stops dependent mutation or substantive audit
until the controller resolves it.

`CONTROLLER_DISCRETION` — inside the adopted policy, and without a governance amendment or a new human decision, the
controller decides task by task: model availability and its evidence; selection among admitted routes (24.3);
supported effort literals (24.12); reuse of attributable evidence; context compaction and fresh-context
reconstruction; authorized isolated checkout and exact checkpoint selection (24.8); classification and disposition of
interruptions, including recovery executions within the allowance (24.8); bounded CI and infrastructure recovery;
feasibility, hold and stop decisions; and the authorization of qualification stages for non-protected roles. A host
presentation change or a missing optional telemetry value adds no durable rule; only material stale or contradictory
evidence is refreshed. Human-gated, always: action grants, protected-role and primary-route admission, governance
amendments, reopening and adoption authorization, exceptional budget extensions, administrative closure and merge
(24.1 `HUMAN_AUTHORITY`). A missing mandatory capability or authority receives an explicit stop or recovery
disposition (24.8). Fail-closed product behavior stays separate from operational resilience.

### 24.6 SERIOUS_PROMPT_COMPILER and AGENT_OS_HANDOFF_V1

`SERIOUS_PROMPT_COMPILER` — the controller compiles every serious prompt in this shape and order:

```text
TASK_INTENT / SEMANTIC_BOUNDARY / STATE_PIN / MODEL_RUNTIME_PROOF / ALLOWED_FILES / INVARIANTS /
BLOCKER_INVENTORY / VALIDATION_MATRIX / GITHUB_AUTHORIZATION / FORBIDDEN / STOP_CONDITIONS / HANDOFF
```

`TASK_INTENT` is one explicit intent (for example `IMPLEMENTATION`, `REPAIR`, `RECOVERY`, `AUDIT`, `REAUDIT`,
`QUALIFICATION`, `ARCHITECTURE`, `CLOSEOUT`) fixed before anything else; `SEMANTIC_BOUNDARY` names the one contract
the PR closes (24.8); `MODEL_RUNTIME_PROOF` carries the dispatch decision of 24.3, including the
`COMMON_AUDITOR_ROUTE_ADMISSION` result; `BLOCKER_INVENTORY` carries the inherited blocker identities (24.8).
Shortening a prompt never drops a stop condition, invariant, permission boundary or validation gate. Status reads and
polling need no serious prompt.

`INTAKE_PATHS` — besides the ordinary writer implementation and repair prompt, three distinct intake paths, fixed by
`TASK_INTENT`, fill the same twelve fields with their own required content; content that only another path requires is
`N/A` on this path, never a stop, and content this path requires is never relaxed:
- A. `QUALIFICATION` (24.3 `QUALIFICATION_DISPATCH`): in `STATE_PIN` the qualification authorization (with its
  `APPROVAL_SOURCE_PACKET` where a human authorized it) and the exact frozen examples and their revisions; in
  `SEMANTIC_BOUNDARY` the evaluation boundary; in `MODEL_RUNTIME_PROOF` the model id, role, host, evaluation mode,
  native effort literal, runtime path and the model's independence from the examples' authorship; `READ_ONLY` or the
  isolated no-publication checkout; no action grant; per-example findings for independent adjudication in `HANDOFF`.
  The reference inventory is withheld. A live PR, candidate CI, a candidate `AUTHORSHIP_SET` and the
  `COMMON_AUDITOR_ROUTE_ADMISSION` result are `N/A`.
- B. Production `AUDIT` or `REAUDIT` (24.4): the current admitted route with the `COMMON_AUDITOR_ROUTE_ADMISSION`
  result, the candidate's `AUTHORSHIP_SET`, the exact candidate head and tree, the applicable required exact-head CI and
  CodeQL, `READ_ONLY` action authority and the whole-contract scope, all carried in the `AUDIT_PREFLIGHT_PACKET` and
  judged by its rules (24.4); none is relaxed, and a missing or contradicted item stops the stage before substantive
  work (24.8 D1).
- C. `RECOVERY` (24.8): the applicable disposition (D3 or D4) and its evidence; the lifecycle's current
  `EXECUTION_ACCOUNTING`, including the recovery unit reserved for this execution; for a writer, the exact checkpoint
  (`WRITER_RECOVERY`) and the new action grant naming the remaining publication steps; for an audit, path B for the
  interrupted audit's exact head and preflight plus every finding identity it disclosed (`AUDIT_RECOVERY`). A
  qualification recovery is path A plus its disposition and `QUALIFICATION_ACCOUNTING`.
A retained continuation (24.8 D2) is no new intake: it keeps its original prompt, count and still-valid authority.

`PROMPT_COMPACTION_V1` — compaction optimizes within the compiler, never against it. Stable policy lives in this
repository and a prompt cites the owning clause instead of reproducing it. The twelve fields keep their order exactly
— `STATE_PIN` third, `BLOCKER_INVENTORY` seventh — and every required dynamic value stays in its own field. Each field
carries only the task-specific material it needs: failure tails only, no history replay, no redundant prose; genuinely
needed supplemental material sits compactly inside the appropriate field. Cache friendliness comes from stable
doctrine and template references, never from relocating a field. No prompt or report claims a cache hit or measured
saving, and compact presentation never permits omission of mandatory handoff fields.

`CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1` — the controller compiles clear, legitimate engineering tasks with explicit
scope, authority, expected result, relevant evidence and supported operations, using stable authority references plus
the task-specific scope, state, blockers, permissions, acceptance criteria and validation; it preloads no irrelevant
history and demands no broad repeated source scans. Prompts respect every platform and system safeguard and tool
restriction, never request hidden reasoning content, credentials, unrelated session data or unnecessary sensitive
records, and ask only for minimal supported diagnostic metadata. A platform restriction is dispositioned under 24.8
D7. Platform restriction, quota exhaustion, infrastructure failure, repository governance failure and an actual
engineering defect are recorded as distinct causes. No prompt is claimed to guarantee the absence of platform
intervention.

`AGENT_OS_HANDOFF_V1` — every serious task ends with one handoff: result; the runtime block (24.12); setup fields
(24.7); state proof (base, branch, head, tree, PR, open PRs); files changed; validation and CI with exact results;
review threads; P1/P2/P3 findings or the self-audit label; the route used (primary, conditional with its 24.3 step-3
evidence and step-4 judgement, or `NON_PROTECTED_AUDIT_FALLBACK` with its reason) and, for an audit, the
protected-trigger classification; the execution's `STAGE_DISPOSITION` and, for a writer, its checkpoint (24.8); the
lifecycle's `EXECUTION_ACCOUNTING` line and remaining legal stages (24.8); the `AUTHORSHIP_SET` and any reused material
with its provenance (24.4); any `EFFORT_MISMATCH_WAIVER` with its binding, the controller's sufficiency judgement and
the true actual (24.12); for `PATH_B`, the residual assurance limitation (24.4); in every controller-accepted handoff
after adoption, the current `SOL_ROUTE_STATE` and any admission record created or revoked (24.7); and exactly one next
safe action. Missing facts are `UNKNOWN`, never invented; fields that do not apply are `N/A`; failure tails only; a
handoff never authorizes mutation.

`COMPACT_AUDIT_HANDOFF` — an audit's handoff is compact by default: `VERDICT`, `AUDIT_MODE` (`ORDINARY`, or
`REPAIR_ONLY` with the auditor's own eligibility finding), `RUNTIME_PROOF` (with `RUNTIME_ELIGIBILITY` and, for
`PATH_B`, the residual limitation), `HEAD_SHA`, `HEAD_TREE`, `CI`, `P1_BLOCKERS`, `P2_BLOCKERS`, `CI_GATE_BLOCKERS`
(`REPAIR_ONLY` only; otherwise `N/A`), `P3_NOTES`, `COMPLETE_BLOCKER_COLLECTION_STATUS`, `MERGE_READINESS` and
`NEXT_SAFE_ACTION`, with the route, the protected-trigger classification, the `EXECUTION_ACCOUNTING` line and the speed
and usage telemetry of 24.12. Detailed narrative only for a material P1/P2, an authority conflict, a runtime or
procedural stop, or a novel trust-boundary adjudication.

### 24.7 SETUP_LOAD_CONTRACT_V1, fresh-context reconstruction and route records

`FRESH_CHAT_BOOTSTRAP` — a new chat or session without an accepted packet reads, in order: (1) `AGENTS.md`; (2) this
section; (3) the host adapter for its role and host — `CLAUDE.md` and `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`
for a Claude writer, `.codex/skills/crypto-core-executor-fallback/SKILL.md` for a Codex writer,
`.codex/skills/crypto-core-max-safe/SKILL.md` for an auditor or auditor qualification on a Codex or ChatGPT Work host;
(4) `docs/crypto_core/continuity/CONTINUITY_INDEX.md`; (5) the latest accepted bounded handoff or continuity pointer,
if one exists; (6) fresh local repository proof and live GitHub proof.

`SETUP_LOAD_CONTRACT_V1` — every serious report states `SETUP_REQUESTED`, `SETUP_ACTUAL`, `SETUP_FILES_READ` and
`SETUP_GAPS`; setup loading is never claimed without proof. A controller-supplied prompt replaces broad
rediscovery, never the executing session's own local proof. No transcript replay unless the repository plus
continuity genuinely cannot reconstruct material operational state.

`LIVE_STATE_PRECEDENCE` — for facts about current operational state, highest first: fresh local/terminal evidence →
live GitHub/CI → the accepted bounded state/handoff → exact repository source → canonical doctrine → continuity →
archives → memory. Fresh evidence overrides a stale handoff. The order ranks evidence about state only: no handoff,
state record, archive or memory relaxes a rule of this doctrine.

`EFFECTIVE_ROUTE_RECOVERY` — the governing authority is this section as accepted on main; the Project Instructions and
the consumers apply it and never redefine it. A fresh context reconstructs routes from this authority plus
attributable accepted records; context compaction or loss is recovered the same way and never resets a count or an
authority. A conflict between the Project Instructions, a consumer and this section is resolved in favour of this
section and reported as drift.

`ROUTE_RECORDS` — admission records (24.3) and the auditor route state `SOL_ROUTE_STATE` are external governance
decisions. They live only in the accepted handoff chain, identified by the Project Instructions; no local flag, memory
note or new registry records a route. Git and GitHub prove repository state only, so repository evidence,
`LIVE_STATE_PRECEDENCE` included, never stands in for a route record, and the same repository state follows both a
decision that was never made and one whose evidence was lost.
- Currentness. A record is current only when the controller establishes all of: (1) it comes from the designated
  current accepted state — the controller's own retained accepted state, the handoff the human or previous controller
  supplies with the task or new chat as current, or the record that handoff or the Project Instructions identify — not
  merely from an accessible older record; (2) its origin is present and every later accepted handoff in hand carries
  it unchanged; (3) the canonical policy on main still defines its role and route; (4) the Project Instructions name
  the same effective state; (5) no conflicting record, revocation or unpublished `PRIMARY_ROUTE_CHANGE` is known. A
  timestamp, a recent conversation, a matching SHA or the absence of a newer record never establishes currentness
  alone. Trust limitation: these mechanisms cannot always detect a stale external record falsely designated as
  current; no universal distributed-state consistency is claimed, and a later contradiction is handled as
  `CONTRADICTORY`.
- A conditional route whose record is missing, stale, revoked, inaccessible or contradictory is not admitted: it is
  not dispatchable, and the primary routes are unaffected.
- `SOL_ROUTE_STATE` records the primary auditor route with its origin and the accepted policy revision.
  `PRE_ACTIVATION_VERIFIED`: a current `PRE_ACTIVATION` record (origin: the fresh-context verification of the adopted
  policy, or a human confirmation under Recovery); it resolves `gpt-6.1-sol`. `POST_ACTIVATION_VERIFIED`: a current
  `POST_ACTIVATION` record whose complete `PRIMARY_ROUTE_CHANGE` record (24.3) is accessible, published and verified
  from a fresh controller context, naming the record it supersedes; it resolves the model id, host class and protected
  literal that this record binds — never an id assumed from the state name — so the `GPT62_SOL_SUCCESSOR_ACTIVATION_V1`
  record resolves `gpt-6.2-sol` and a later complete superseding record resolves its own id. Anything else is
  `ACTIVATION_STATE_UNKNOWN` with its reason: `MISSING`, `STALE`, `INACCESSIBLE`, `CONTRADICTORY` (conflicting records,
  or Project Instructions or a consumer inconsistent with the accepted record) or `PUBLICATION_INCOMPLETE`. A missing
  activation record is never evidence of `PRE_ACTIVATION`, and a missing pre-activation record never evidence of
  activation. Every controller-accepted handoff carries the entry forward with its origin until a later record
  supersedes it.
- Reuse. A current record is reused across stages, hosts, quota resets and context compaction without new human
  confirmation while uncontradicted; it is re-established only after a fresh or lost controller context, a change of
  24.3 or 24.14 on main, a known route decision or a conflict.
- Recovery. For `ACTIVATION_STATE_UNKNOWN` the controller makes one bounded attempt: it retrieves the designated record
  through the accepted handoff chain or the continuity pointer the latest handoff or the Project Instructions identify
  and, only where that cannot establish currentness or a positive pre-activation state, obtains one focused human
  confirmation of the governance decision state (24.5). That confirmation can establish which record is current and
  that no route change was decided — it is then the origin of `PRE_ACTIVATION_VERIFIED` — but never supplies
  qualification evidence, an admission or activation record, execution identity or backend independence, so it never
  establishes `POST_ACTIVATION_VERIFIED` and never overrides a complete accepted activation record. For
  `PUBLICATION_INCOMPLETE` the recovery is completing the publication and fresh-context verification. When the one
  attempt leaves the state unresolved, the hold continues on the recorded reason without a repeated loop until new
  attributable evidence arrives.
- Supersession. A pre-activation statement that an activation record supersedes is stale and never authorizes
  dispatch to the former primary; a verified post-activation state is never reverted by a stale or inconsistent
  statement — the conflict is resolved on evidence or the dependent stage holds. No reverse transition exists; a
  retirement or role change follows its own authority (24.3, 24.13).
- Dispatch. An agent never resolves a route itself: a prompt without the resolved basis, or one whose basis the agent
  can see is superseded or contradicted, returns to the controller before mutation or substantive work (24.8 D1). A
  prompt compiled before a route change took effect is never dispatched after it.

`COMMON_AUDITOR_ROUTE_ADMISSION` — the one stage-admission precondition that consumes `SOL_ROUTE_STATE`. It applies
to every new candidate specialist stage of a serious candidate — implementation, recovery, the one
repair, audit and re-audit, on any route — because every acceptance depends on an independent audit whose primary
route is the `ACTIVE_SOL_AUDITOR`. A qualification stage is no candidate stage and is dispatched without it (24.3
`QUALIFICATION_DISPATCH`). The controller applies it at the stage boundary, before role-specific dispatch and
before any mutation or substantive work, and records the result in `MODEL_RUNTIME_PROOF`; consumers reference this
table and keep no copy of it.

| `SOL_ROUTE_STATE` | `ACTIVE_SOL_AUDITOR` | New candidate specialist stage | Not held |
|---|---|---|---|
| `PRE_ACTIVATION_VERIFIED` | `gpt-6.1-sol` | Proceeds to `DISPATCH` (24.3) | Everything |
| `POST_ACTIVATION_VERIFIED` | The id the current verified activation record binds (`gpt-6.2-sol` for `GPT62_SOL_SUCCESSOR_ACTIVATION_V1`) | Proceeds to `DISPATCH` (24.3) | Everything |
| `ACTIVATION_STATE_UNKNOWN` (`MISSING`, `STALE`, `INACCESSIBLE`) | `UNRESOLVED` | HOLD every writer, audit and re-audit stage | Controller governance (24.8), the bounded Recovery above, authorized administrative operations |
| `ACTIVATION_STATE_UNKNOWN` (`CONTRADICTORY`) | `UNRESOLVED` | HOLD every new dependent stage; a running one follows the in-stage rule (24.8) | As above; the contradiction is resolved on evidence |
| `ACTIVATION_STATE_UNKNOWN` (`PUBLICATION_INCOMPLETE`) | `UNRESOLVED` | HOLD every new dependent stage | As above, plus the authorized publication and fresh-context verification |

An admissible state authorizes no writer and no auditor: every `DISPATCH` step (24.3) and runtime admission (24.12)
stays mandatory. A held stage gets no guessed auditor, no conditional auditor route and no fallback; availability, a
waiver or independence from every possible Sol id never compensates, and an unresolved state is never a
`NON_PROTECTED_AUDIT_FALLBACK` reason. An admitted stage keeps its admission while the state stays current and
uncontradicted, without re-resolution before each ordinary operation.

### 24.8 LOW_PROMPT_MAXIMUM_WORK_POLICY — sizing, execution accounting, disposition, recovery, closure and relaunch

`PR_SIZING_AUTHORITY=SEMANTIC_CLOSURE_ONLY`; default `LARGEST_SAFE_SEMANTIC_CLOSURE`. One PR closes one coherent
semantic contract together with its dependency closure, negative cases, tests, the docs/provenance genuinely
required, and its validation. There is no file-count, LOC or module-count ceiling and no preference for small PRs.
Split only for: unrelated contracts; different authorization; a protected boundary that cannot be audited together;
inability to validate the whole result; or a real context/correctness risk.

`SEMANTIC_STAGES` — a candidate lifecycle has at most these stages, each delivering one result:
1 `IMPLEMENTATION` → 2 `INDEPENDENT_AUDIT` (24.4) → controller governance closeout when clean (target **2**); or
1 → 2 → 3 `ONE_CONSOLIDATED_REPAIR` → 4 `ONE_WHOLE_CONTRACT_REAUDIT` → closeout (target **4**). The fifth stage,
`REPLACEMENT_AUDIT`, exists only for one audit or re-audit rejected as procedurally invalid (D5). The hard maximum is
**5** semantic stages; there is no sixth. The writer and auditor stages stay symmetric whichever admitted route fills
them, and a `NON_PROTECTED_AUDIT_FALLBACK` audit fills (and consumes) an audit stage.

`EXECUTION_ACCOUNTING` — an execution is one dispatched model run, recorded in the execution-ownership record (24.5).
- `SUBSTANTIVE_WORK` begins with a writer's first candidate edit, commit or publication, an auditor's first judgement
  of candidate content, or a qualification's first judgement of an example. State, setup, runtime, route, authority
  and checkpoint proof is not substantive, nor is a recovery writer's handoff of a publication already complete and
  validated (`WRITER_RECOVERY`).
- Every execution is recorded, whatever it consumes. An execution that stops before substantive work consumes
  nothing. The first substantive execution of a stage consumes that stage's semantic slot. A retained continuation
  (D2) consumes nothing more. A recovery execution (D3, D4) fills the same stage and never consumes a semantic slot; it
  uses a recovery unit under the one rule below.
- `OPERATIONAL_RECOVERY_ALLOWANCE` — at most **2** recovery units per candidate lifecycle across all stages, used at
  the controller's discretion only for a confirmed capacity or infrastructure failure after substantive work. One
  accounting rule applies identically at dispatch, disposition, recovery and handoff: a recovery dispatch reserves one
  available unit; the reserved unit is consumed when that recovery's substantive work begins; a recovery that ends
  before substantive work releases its reservation, consumes nothing and stays recorded. The remaining balance is the
  allowance minus consumed minus reserved units, and a recovery is dispatched only when it is at least 1, so concurrent
  reservations never oversubscribe the allowance. A further unit needs an explicit attributable prospective human
  extension naming the lifecycle and the number of units; it raises the allowance for later dispatches only. When the
  balance is 0 and no reserved recovery is under way the allowance is exhausted: the candidate holds on its exact state
  for that extension or `ADMINISTRATIVE_CLOSURE`.
- A pre-substance stop is never retried automatically: each redispatch after one is a recorded controller decision on
  a corrected prerequisite or new attributable evidence (a passed reset, a restored host), and an unchanged stop is not
  re-attempted.
- A recovery execution never re-runs a stage that delivered its result, never yields a second verdict on a head,
  never opens a second repair and never creates a `REPLACEMENT_AUDIT`. Nothing relabels, splits, resets or transfers a count; a
  change of model, provider or host never adds a semantic slot or a repair; historical counts are never reset.
- Every handoff reports `EXECUTIONS: semantic <n>/5 (<stages>), recovery consumed <r>/<allowance>, reserved <q>,
  remaining <m>, pre-substance stops <k> (not counted)`.
- `CONTROLLER_GOVERNANCE_OPERATIONS` consume nothing: live repository/GitHub state proof; CI, status and check reads;
  the `AUDIT_PREFLIGHT_PACKET`; adjudication of writer and auditor evidence; disposition decisions; contradiction
  synthesis; merge-readiness judgement; asking the human for authority; an authorized mechanical merge or closure;
  post-merge verification; fresh-context acceptance. Governance never contains or dispatches specialist work, and
  specialist work relabelled as governance still counts. Waiting consumes nothing.
- Before dispatching any later stage, recovery or replacement, the controller records the consumed semantic slots,
  the consumed and reserved recovery units, the stages still required, and whether they fit. Stages 1–4 serve
  ordinary work and the fifth only D5. When the repaired path no longer fits, a first audit with any material P1/P2
  or `CI_GATE_BLOCKER` leads to `REJECT/FREEZE`; the protected audit opportunity is never consumed to continue
  writing.

`STAGE_DISPOSITION` — the single disposition of every way an execution ends, for every stage including
qualification (`QUALIFICATION_ACCOUNTING` below). The controller classifies from live evidence; a cause is confirmed
only on attributable evidence (the provider's own limit or error message, a current attributable firsthand human
statement, host, tool or service failure records). Exactly one row applies: the first, in the order D7, D5, D6, D2,
D3, D4, D1, D8, whose predicate holds on that evidence. A result is not an interruption, and no outcome is relabelled
as another. Consumers apply this table and define no other.

| # | Outcome and predicate | Consumption | Next decision |
|---|---|---|---|
| D1 | `ADMISSION_STOP` — before substantive work, an admission prerequisite is established as unmet: runtime proof or the required supported selection (24.12), state pin, authority, checkout or checkpoint, route record, or the dispatch basis, including the stage's scope or feasibility as dispatched | None | Correct the prerequisite and redispatch the same route (`EXECUTION_ACCOUNTING` retry rule). An admission stop is never availability evidence and opens no other route and no fallback, however many hosts or attempts lack the same proof: D3 needs separately attributable evidence of its own predicate. |
| D2 | `RETAINED_CONTINUATION` — the same execution resumes in its retained context, where the host supports that, with the same model id (re-proved), the same task scope and its original authority still valid; a clarification may explain that authority, never widen it | Its existing slot or unit only | Re-prove local and live state and authority before the next action. Its original action grant and count stand, and it never repeats a completed publication step (`WRITER_RECOVERY`). A materially changed grant or task is never D2: the execution has ended under its own outcome, and where this table gives no lawful new execution the stage holds. |
| D3 | `ROUTE_UNAVAILABLE` — confirmed capacity failure, on attributable evidence of the route's own unavailability: quota or rate limit, or the host or selector refuses to select or start the required route — its id or host, or the protected literal it binds when that literal is persistently unavailable on every supported host (24.12). Missing runtime proof, an unsupported selection on one host or execution (D1) or exhausted proof sources never establish it | Before substance: none. After: the stage's slot stays consumed | Before substance: dispatch the stage under initial selection (24.3 `DISPATCH` step 3) or wait for the reset. After substance, when D2 is not possible: one recovery execution of the same stage — `WRITER_RECOVERY` or `AUDIT_RECOVERY` — on the route recovery selection gives (24.3), reserving one recovery unit (`EXECUTION_ACCOUNTING`). |
| D4 | `INFRASTRUCTURE_FAILURE` — confirmed host, tool, network, container, session or service failure, on attributable evidence, while the route stays selectable | As D3 | Before substance: redispatch the same route. After substance, when D2 is not possible: one recovery execution reserving one recovery unit, on the same route whenever recovery selection (24.3) still admits it, whatever the primary's availability; another route only if the interrupted route has meanwhile become D3 on its own evidence. A CI, GitHub or connector failure that loses no specialist work is governance and consumes nothing. |
| D5 | `PROCEDURAL_INVALIDITY` — after substantive work: wrong head, lost fresh context or independence, unauthorized or out-of-scope mutation, incomplete blocker collection, runtime ineligibility or missing governing authority, found during or after the execution | Slot consumed; no usable result | Audit or re-audit: one `REPLACEMENT_AUDIT` (fifth stage), reason recorded, never because of findings; an invalid replacement leaves no acceptance path. Writer: no acceptable candidate — the lifecycle ends (`ADMINISTRATIVE_CLOSURE` where a PR exists). Procedural invalidity is never an operational interruption: no recovery or `OPERATIONAL_RELAUNCH` follows it; a re-attempt is only a `ROOT_CAUSE_ESCAPE` (`RELAUNCH`). |
| D6 | Stage result, two exclusive outcomes. `COMPLETE_RESULT`: a complete, valid audit or re-audit verdict, or a writer's complete handoff after its granted publication (or after proving that publication already complete). `POST_SUBSTANCE_STOP`: after substantive work, the execution stops under its `STOP_CONDITIONS` or the in-stage rule below with its state proved, delivering no result — for a writer, a proved checkpoint and no publication handoff | Slot consumed | A result is never recovered, re-run or relaunched for a different result. `COMPLETE_RESULT` follows the lifecycle rules below (repair, re-audit, `FIXED_POINT_STOP`, closeout). `POST_SUBSTANCE_STOP` keeps the stage open on its state: the same execution continues as D2 only when the controller's resolution clarifies authority it already holds; a resolution that needs a materially changed grant or task opens no D2 and no recovery, and the stage holds for the human's `ADMINISTRATIVE_CLOSURE`, after which a re-attempt is only a `ROOT_CAUSE_ESCAPE`. |
| D7 | `PLATFORM_RESTRICTION` — a platform safeguard withholds a response or interrupts work, on attributable platform evidence | Before substance: none. After: slot consumed | Stop the affected operation; collect only safely reportable status, mutation state, completed validation and handoff evidence; mark the work `INCOMPLETE`; never reconstruct withheld content. No recovery execution, retry, rephrasing, obfuscation, alternate model, host, route or relaunch ever repeats the restricted operation. The same execution continues only where the platform itself permits, consistent with the restriction and every other authority requirement; otherwise the candidate holds for the human's decision, and a terminal D7 never grounds an `OPERATIONAL_RELAUNCH`. |
| D8 | `UNKNOWN_OR_CONTRADICTORY_CAUSE` — the residual outcome: the cause is unknown, contradictory or without attributable evidence, so no other predicate holds | Before substance: none. After: slot consumed | `UNKNOWN` stays `UNKNOWN`: hold on the exact state with no recovery execution, route change, fallback or relaunch. The controller makes one bounded classification attempt from live evidence; while the hold lasts only attributable evidence of another row's predicate reclassifies it — never a relabel, elapsed time or preference. Otherwise the hold is terminal for the stage until the human's `ADMINISTRATIVE_CLOSURE`, and a terminal D8 never grounds an `OPERATIONAL_RELAUNCH`. |

- In-stage loss: when a route-record contradiction (24.7) or the loss of a required authority becomes known during an
  execution, dependent mutation and acceptance actions stop at once and an audit delivers no acceptance verdict; the
  execution's model, ownership and consumption are preserved and nothing is authorized retroactively. After
  resolution it continues as D2 only when the resolved state still admits it; work done without governing authority
  is D5.
- `AUDIT_RECOVERY` — only for an interrupted audit or re-audit that delivered no verdict: a fresh-context
  whole-contract audit of the same exact head and preflight on an admitted independent route. Every finding identity
  the interrupted execution already disclosed enters its `BLOCKER_INVENTORY` and is confirmed or rejected with
  evidence, so a recovery never discards a finding. It is not a `REPLACEMENT_AUDIT`.

`QUALIFICATION_ACCOUNTING` — a qualification attempt (24.3 `QUALIFICATION_DISPATCH`) is one prospectively authorized,
bounded attempt outside every candidate lifecycle: it never consumes a candidate semantic slot or recovery unit, and no
outcome of it moves a candidate count. Its executions are recorded and dispositioned under `STAGE_DISPOSITION`. Before
substantive work, D1, D3 and D4 consume nothing and the same model and host are redispatched within the attempt once the
prerequisite is corrected or the reset passes; D2 continues the attempt. After substantive work, a confirmed D3 or D4
permits at most one qualification recovery execution within the attempt, prospectively authorized by the attempt's own
authority, on the same exact frozen examples and evaluation boundary with current runtime proof; the interrupted
execution's history is preserved and its partial output earns no credit. A `COMPLETE_RESULT` goes to the controller's
independent adjudication. D5, D7, D8, an unresolved `POST_SUBSTANCE_STOP`, a further interruption after that one
recovery, or a recovery not authorized ends the attempt incomplete; no recovery follows a platform restriction or an
unresolved unknown cause. An incomplete attempt grants no admission and no credit; another attempt needs a new
prospective authorization and never repeats an operation a platform restriction stopped.

`WRITER_RECOVERY` — the one procedure for continuing an interrupted writer stage (implementation or repair), whatever
route or host the continuation uses. A checkpoint is the stage's latest published point plus any local layers above
it, each bound to exact content, never to paths alone:

| Component | State | Proof the recovery writer re-proves | Usable by |
|---|---|---|---|
| `K0_NONE` (published point) | Nothing of this stage published | The stage's starting point: the base for an implementation (no PR, authorized remote branch absent); the candidate PR at its pre-repair head for a repair | Any recovery writer |
| `K3_PUSHED` (published point) | This implementation stage's commit(s) on the authorized remote branch; no PR yet | Remote branch head and tree | Any recovery writer |
| `K4_PR` (published point) | The candidate PR with this stage's commit(s) pushed to it | PR number, remote head and tree | Any recovery writer |
| `K2_LOCAL_COMMIT` (local layer) | Unpublished commit(s) above the published point | Each commit and tree id, in one linear chain whose first parent is the published point's head, with changed paths ⊆ allowed files | Only a writer in that same checkout |
| `K1_LOCAL_EDITS` (local layer) | Uncommitted content above the published point or the `K2` tip | Branch, base commit, changed paths ⊆ allowed files, and the content identity the interrupted execution recorded: the tree id of the complete working-tree content — staged, unstaged and new non-ignored files — written through a temporary index file outside the working tree (`GIT_INDEX_FILE` set to it; `git add -A`, then `git write-tree`), and the tree id of the real index (`git write-tree`) | Only a writer in that same checkout |

A checkpoint is named by its components: no surviving changes (`K0`), local edits (`K0+K1`), an unpublished commit
(`K0+K2`), a pushed branch without PR (`K3`), an existing PR at its published head (`K4`), or a published head with
later local work (`K3` or `K4` plus `K2`, `K1` or both, such as `K4+K2+K1`). The identities are recorded in the
interruption report and the handoff (24.6) with existing Git primitives only; no registry or validator is added.

- A retained continuation (D2) keeps its grant and count and resumes from its own state.
- A new recovery writer requires all of: (1) the controller's record that the prior execution has ended and cannot
  resume, so two writers never coexist; (2) a prospective human action grant for this execution naming the
  checkpoint, branch, allowed paths and the remaining publication actions — the prior grant never transfers; (3)
  dispatch under 24.3 recovery selection, where a different provider or route is admissible only as an admitted route
  selected on D3 evidence for the interrupted route, never as a silent substitution; (4) runtime admission on `PATH_A`
  (24.12); (5) exact-checkpoint provenance: the controller names the checkpoint, and before its first mutation the
  writer re-proves every component — local content identities, commits, remote head and tree, PR, sole ownership and
  remaining publication authority; a component it cannot prove, with every layer above it, is not used, and the
  recovery starts from the latest component it does prove; unproven local content is set aside unused, never
  published, reconstructed or asserted; (6) every earlier writer execution of the lifecycle stays in the
  `LIFECYCLE_IMPLEMENTER_SET` (24.4), whatever of its material survives; (7) full validation of the final tree as a
  whole, not only of its own edits; (8) a recovery unit reserved for it (`EXECUTION_ACCOUNTING`).
- For a recovery writer these checkpoint expectations replace the ordinary preflight's: open PRs are exactly the
  candidate PR whenever it exists (`K4`, and every checkpoint of a repair stage) and zero otherwise; the authorized
  remote branch is absent (implementation) or at the stage's starting head (repair) at a `K0` published point, and at
  the named head at `K3` or `K4`; local layers exist only in the named checkout. No ordinary preflight check,
  conditional-route condition or stage-boundary rule vetoes a recovery that satisfies this procedure.
- Publication never duplicates: proven local commits are pushed as they are, never re-created; at `K4` at most a
  normal push of new commits to the same branch, never a new PR; at `K3` the one PR only if it was never created and
  the grant names it; when the stage's publication is already complete and its final tree validated, the recovery
  writer produces only the handoff — no commit, push or PR — and, doing no substantive work, consumes no recovery unit.
  Commits a recovery adds belong to the same stage: an implementation stays one implementation and a repair stays the
  one consolidated repair.

`ONE_CONSOLIDATED_REPAIR` — at most one repair per candidate lifecycle. It repairs the COMPLETE valid blocker
inventory — every material P1/P2 and every independently confirmed `CI_GATE_BLOCKER` (24.4) — by root cause in one
change, including the affected consumers and regressions, never only the reported lines. No pre-audit patch, no
micro-patching, no finding-by-finding repair, no repair → audit → repair chains, and never a second repair.

`ONE_WHOLE_CONTRACT_REAUDIT` — after that repair, exactly one fresh re-audit of the repaired exact head to the 24.4
standard (protected work on a protected route), READ_ONLY and covering the whole contract, delta-aware under
`AUDIT_USAGE_EFFICIENCY`. Every required CI and CodeQL check on the repaired head is terminal green before substantive
re-audit; `PRE_AUDIT_CI_FAILURE_RESOLUTION_V1` never applies to a re-audit. A pending check waits; a required check that
cannot turn green on that head without a further candidate mutation leaves the candidate `REJECT/FREEZE`.

`FIXED_POINT_STOP` — the first audit's complete material P1/P2 set, or at least one confirmed `CI_GATE_BLOCKER`, opens
the one repair; a `REPAIR_ONLY` first audit never yields `ACCEPT`, and an unconfirmed CI failure opens nothing. After
the repair and its re-audit: no material P1/P2 → controller governance closeout (24.5); any genuine material P1/P2
remaining → `REJECT/FREEZE`, no further mutation, closure without merge. P3 / `OUT_OF_SCOPE` observations never
trigger it. Before freezing on a disputed finding the controller adjudicates its severity against the declared
boundary and `AUDIT_MATERIALITY_BOUNDARY_V1` with evidence; adjudication never downgrades a supported-path defect for
throughput. The decision is ACCEPT or REJECT, never another loop.

`VERDICTS_BIND_EXACT_HEAD` — every verdict and CI result binds the exact head it judged. Until the implementation
handoff is accepted, only that stage (with its recovery executions) moves the head; afterwards only the one
consolidated repair stage may. The section-3 authorized empty re-trigger commit keeps the verdicts only when its tree
is identical, proven by tree id, and required CI is refreshed on the new head; stale CI success is never carried
forward. Any other head movement voids the verdicts bound to the old head and stops the candidate (`REJECT/FREEZE`).

`BLOCKER_IDENTITY_SURVIVES_RENAME` — a blocker is its semantic defect. It stays the same blocker across new wording,
function names, branches, PRs, phase labels and a "clean replacement" label. Renaming never restores a repair
allowance and never resets a count.

`ADMINISTRATIVE_CLOSURE` — the evidence-preserving exit for a candidate that cannot legally proceed (`REJECT/FREEZE`,
no meaningful authorized repair, an exhausted budget or recovery allowance, a terminal D7 or D8 hold, a writer D5 or
an unresolved D6 `POST_SUBSTANCE_STOP`, a governance deadlock or abandonment):
- it requires the human's explicit action grant naming the PR, its exact head and closure without merge;
- the controller re-proves the head; the PR closes unmerged on that exact head, and a moved head stops the closure;
- the source branch, commits, findings, blocker identities, executions, authorship set and all evidence are preserved:
  no branch deletion, alert dismissal, thread resolution, rebase or count reset;
- the controller verifies the remote closed-unmerged state, unchanged main and source-branch preservation (24.5) and
  records the reason, the terminal cause under `STAGE_DISPOSITION`, any unresolved semantic obligation (`RELAUNCH`),
  exact head and tree, audit status (`NOT_EXECUTED` when none ran), preserved blockers and counts;
- it grants no verdict, acceptance, merge readiness, adoption or automatic replacement, and never discharges, resets
  or erases a completed verdict, a pending required repair, a pending re-audit or any count.

`RELAUNCH` — a later attempt at an ended lifecycle's contract is a new lifecycle with its own semantic stages and
recovery allowance. It starts from accepted main, inherits every blocker identity and, under 24.4, the authorship of
every source it reuses, keeps every historical count, finding, branch, commit and allowance historical and unchanged,
and never lets rejected candidate history (commits, branches, text) silently become canonical or lend authority. Each
relaunch needs a recorded controller decision and its own prospective human action grant naming it; a new branch or PR
number never authorizes one, no relaunch authorizes another, and there is no automatic chain. No relaunch of either
form repeats, rephrases or reconstructs an operation a platform restriction (D7) stopped. Eligibility follows the
ended lifecycle's recorded terminal cause (`STAGE_DISPOSITION`) and its semantic obligations, never a closure label
(`ADMINISTRATIVE_CLOSURE`, abandonment). A semantic obligation is unresolved when the lifecycle holds a valid complete
audit or re-audit verdict with any material P1/P2 or confirmed `CI_GATE_BLOCKER` that no clean whole-contract re-audit
followed — a pending required repair, a pending re-audit or `REJECT/FREEZE` — and no closure, abandonment or relaunch
erases it. Two forms:
- `ROOT_CAUSE_ESCAPE` — the only form after an unresolved semantic obligation (`REJECT/FREEZE` included), a writer
  D5, a `POST_SUBSTANCE_STOP` left unresolved, a terminal D7 or D8 hold, or any end without a confirmed operational
  cause: an explicit controller `TASK_INTENT=ARCHITECTURE` decision that reconstructs the root cause, changes the
  architecture or boundary rather than renaming the same repair or recovery, and defines a new bounded semantic
  closure and its budget treatment.
- `OPERATIONAL_RELAUNCH` — the same contract re-attempted, only when the ended lifecycle's terminal cause is a
  confirmed D3 or D4 (an exhausted recovery allowance qualifies only through the confirmed D3 or D4 it could not
  cover), it carries no unresolved semantic obligation, and it was closed by `ADMINISTRATIVE_CLOSURE` where a PR
  exists. The controller decision names that end, its evidence and its reason; findings already disclosed enter the
  relaunch's `BLOCKER_INVENTORY`; and the relaunch inherits the ended lifecycle's complete `AUTHORSHIP_SET` (24.4).

### 24.9 Deep Research

Deep Research answers current load-bearing external facts only: exchange/Deribit APIs, fees, rate limits,
funding, margin, liquidation, microstructure, custody/security/regulation, current framework or model/tool
behavior, and readiness/shadow/live standards. It is read-only and advisory — primary sources first, cited and
dated, with REPO_EVIDENCE / EXTERNAL_EVIDENCE / INFERENCE / UNKNOWN kept separate — and it is never repository,
PR or CI state, implementation, GitHub mutation, merge authority or a gate waiver. The controller decides when
it is required and verifies its output before any use. Full protocol: `docs/crypto_core/deep_research_protocol.md`,
subordinate to this section.

### 24.10 CONTROLLER_READONLY_FIRST_POLICY

The ChatGPT controller works read-only first: it proves live state, verifies every writer and auditor claim against
evidence, detects contradictions and stale state, compiles the next serious prompt and judges merge readiness. It
owns the `AUDIT_PREFLIGHT_PACKET` and the CI/status polling around every audit (24.4). Its role limits are those of
24.3: it never replaces local tests, never treats memory as repository state, never implements product code, never
performs a protected audit, audits only under `NON_PROTECTED_AUDIT_FALLBACK`, never mutates GitHub without an exact
human action grant, and never grants merge, readiness, live or capital authority.

### 24.11 LIVE_STATE_POLICY and non-regression

`LIVE_STATE_POLICY` — durable doctrine pins no current `main` SHA, merged-PR number, open-PR count, blocker
position, capacity reading, route state or setup-status value. Live state is re-proven from `git`/`gh` at the start of
every task (24.7) and lives in controller handoffs; dated history appears only in HISTORICAL sections and the
changelog. Every section-3 hard rule and section-16 forbidden scope binds unchanged: one open PR, no direct main push,
no force-push, standard merge only, explicit per-PR human merge authorization, pending CI = `NOT_READY`, current valid
material P1/P2 threads block, post-merge verification before next work, the digest-boundary rule, and no
BIST/live/private-API/order/scheduler/readiness/shadow/capital surface without separate authorization. Durable doctrine
and the Project Instructions likewise pin no quota or availability reading, transient blocker, route change in
progress or effort telemetry. Pending CI = `NOT_READY` is the controller's verdict (section 3, 24.5); repair permission
covers exactly the 24.8 blocker inventory; a `REPAIR_ONLY` audit never satisfies the 24.5 merge requirement.

### 24.12 RUNTIME_PROOF and effort

`RUNTIME_ADMISSION_POLICY` — the one runtime policy for every specialist execution: implementation, repair, recovery,
audit, re-audit and qualification. Four kinds of fact stay separate:
- Runtime facts, produced by the running session: `MODEL_ACTUAL`, `THINKING_ACTUAL`, `MODEL_EFFORT_ACTUAL`,
  `SPEED_MODE_ACTUAL`.
- Selection evidence: `MODEL_SELECTED`, `HOST_UI_LABEL` (the visible selected control), `HOST_CONFIG_SELECTION` (the
  explicit configuration bound to this session) and, for `PATH_B` only, the attributable human selection attestation.
- Admission: the controller fixes the requirement before dispatch (24.3 `DISPATCH`). The executing session reports the
  runtime block below as its first output, before any substantive work or mutation — never deferred to publication —
  and self-admits on `PATH_A` by matching its runtime facts to the requirement; `PATH_B` additionally needs the
  controller's explicit admission decision received before substantive work. A session that cannot fill a mandatory
  field stops there (24.8 D1), so no execution proceeds without knowing it lacks required evidence.
- Reporting: the same block travels in the handoff (24.6).

```text
MODEL_REQUESTED / MODEL_ID_REQUIRED / MODEL_SELECTED / MODEL_ACTUAL / MODEL_SELECTION_EVIDENCE /
MODEL_EXECUTION_EVIDENCE / MODEL_SELECTION_CONFORMITY / RUNTIME_ELIGIBILITY / THINKING_ACTUAL / THINKING_EVIDENCE /
MODEL_EFFORT_REQUESTED / MODEL_EFFORT_ACTUAL / MODEL_EFFORT_EVIDENCE / MODEL_FALLBACK /
SPEED_MODE_REQUESTED / SPEED_MODE_ACTUAL
```

`RUNTIME_ELIGIBILITY` is `PASS_EXECUTION_PROVEN`, `PASS_ATTESTED_SELECTION` or `STOP`. Earlier handoffs'
`MODEL_IDENTITY_EVIDENCE` is `MODEL_EXECUTION_EVIDENCE`. Fields that do not apply are `N/A`; missing optional
telemetry (effort, speed, usage) is `UNKNOWN` and is never a proven violation or an artificial stop; an unavailable
mandatory prerequisite is never PASS.

`FAIL_CLOSED_RUNTIME_PROOF` — identity and required thinking are load-bearing; thinking is required for every
specialist execution (`THINKING_REQUIRED=ENABLED` in `MODEL_RUNTIME_PROOF`). Admission is by exactly one path:
- `PATH_A = EXECUTION_PROVEN` — positive execution evidence that `MODEL_ACTUAL` equals `MODEL_ID_REQUIRED`, positive
  thinking, and the applicable host and role evidence. Every writer, recovery writer included, is admitted only on
  `PATH_A`.
- `PATH_B = HUMAN_ATTESTED_AUDIT_SELECTION` — only for an expressly authorized read-only audit, re-audit or auditor
  qualification stage on the `ACTIVE_SOL_AUDITOR` route, or on another auditor route whose admission record or
  qualification authorization permits it (24.3); never for a mutation-capable writer. It requires all of: the exact required model and the required supported literal effort
  selected; an attributable stage- or session-bound human selection attestation made before substantive work; a
  supported host and mode; thinking positively evidenced; every implementing and repairing identity execution-proven;
  no writer role or authorship by the auditing session; a fresh independent READ_ONLY context; no known actual-model
  mismatch, prohibited fallback or contradictory material evidence; exact-head binding where applicable; the complete
  required scope; and an explicit controller admission decision acknowledging the residual limitation (24.4
  `INDEPENDENCE_ASSURANCE`). It records `MODEL_ACTUAL=UNKNOWN`, `MODEL_SELECTION_CONFORMITY=PASS` and
  `RUNTIME_ELIGIBILITY=PASS_ATTESTED_SELECTION`; a selected identity is never reported as the actual one.

| Runtime fact | Verdict |
|---|---|
| `PATH_A`: `MODEL_ACTUAL` equals `MODEL_ID_REQUIRED` on execution evidence; thinking positively `ENABLED`; effort known or `UNKNOWN` for lack of telemetry | PASS |
| `PATH_B`: every condition above holds | PASS (attested selection) |
| `MODEL_ACTUAL` = `UNKNOWN` outside `PATH_B`, or identity shown only by a selector, configuration, default, cache, alias or request text | `STOP_WITH_PROOF` |
| `PATH_B` without an attributable attestation, or attested only after substantive work | `STOP_WITH_PROOF` |
| `MODEL_ACTUAL` known and different from `MODEL_ID_REQUIRED`, on any path, including a contradiction found after attestation | `STOP_WITH_PROOF` |
| Thinking `UNKNOWN` or `DISABLED` | `STOP_WITH_PROOF` |
| A known prohibited fallback, failed independence, an unsupported selection, a material contradiction or missing governing authority | `STOP_WITH_PROOF` |

A stop before substantive work is 24.8 D1; ineligibility found after substantive work is 24.8 D5. For a candidate stage
after adoption, runtime admission follows `COMMON_AUDITOR_ROUTE_ADMISSION` (24.7) and never resolves a route.

- Execution evidence comes from the running session itself: runtime metadata naming the exact model, `/model`,
  `/status` or an equivalent diagnostic. A selector, configuration file, default, cache, alias or request text states
  intent, never the executing model, thinking mode or effort. When the exact required `MODEL_ACTUAL` is proven on
  execution evidence, a missing separate fallback telemetry field is no second requirement; a known prohibited
  fallback still stops. When human selection evidence suffices, duplicate screenshots or selector checks are not
  demanded and unavailable telemetry is not searched for repeatedly.
- Record `HOST_UI_LABEL`, `HOST_CONFIG_SELECTION`, `MODEL_ACTUAL`, `THINKING_ACTUAL` and `MODEL_EFFORT_ACTUAL` literally
  with their sources; `N/A` for an unused surface, `UNKNOWN` for missing evidence. Absent effort telemetry can pass
  identity and thinking but cannot establish a host relationship that needs an observed raw value.

`HOST_SENSITIVE_EFFORT_POLICY` — effort is an operational selection, never correctness proof. Before substantive work
the controller fixes one supported literal for the stage on the actual host and records it with its source. Labels are
literal (`HOST_UI_LABELS_ARE_LITERAL`): record the selected control and session values verbatim with provider, model id
and client surface; never translate an effort across providers, families or surfaces, never infer a selector label from
an API enum, and never claim equivalence (`Extra High` is never asserted to equal `xhigh`; `Ultra`, `max` and `xhigh`
are never mapped onto one another). A spelling difference without established semantics is recorded with both literals
and is no mismatch. Per role:
- Claude writer: `xhigh` where the actual host offers it and it is appropriate; otherwise an adequate offered native
  literal with the reason it suffices. `max` only when offered and a named capability-critical implementation or
  hardest correctness-critical consolidated repair requires it. No supported adequate setting → D1.
- Codex conditional writer: `xhigh`; `max` only on the same named triggers; another supported native literal only by
  explicit controller selection. Never `ultra` or `Ultra` requested, selected, configured or observed: on that host it
  is automatic task delegation. Selection acceptance is proven on one path: CLI/config — the selected literal on this
  invocation or a session-bound loaded setting, with `HOST_CONFIG_ACCEPTANCE_EVIDENCE` that this execution accepted it
  (for example the matching CLI invocation plus same-session turn metadata reporting it; a suggested command, default
  config file, catalog or raw turn value alone is insufficient); or visible selector — the selected literal on this
  host and model, with any raw execution value recorded beside it.
- `ACTIVE_SOL_AUDITOR`: protected audit or re-audit at the protected literal its current route record binds (24.3
  `PRIMARY_ROUTE_CHANGE`) — the literal selector `Ultra` for `gpt-6.1-sol` and for `gpt-6.2-sol`. When the selector
  does not expose that literal the execution stops before substantive work (D1) and the controller re-proves the host
  vocabulary; it never runs at another label. Only a persistent loss of that literal on every supported host,
  confirmed by the controller from attributable selector evidence on each host and never from missing runtime proof,
  makes the route D3 for protected work. Non-protected audit: that literal by default, otherwise the available literal
  the controller supplies; the protected-only stop does not apply.
- Conditional auditor routes: the literal(s) their admission record names; a protected audit only at a literal that
  its qualification established for protected work.
- Qualification: the supported native literal the controller fixes when authorizing it, recorded literally; a
  qualification for the `ACTIVE_SOL_AUDITOR` role on a Sol host uses literal `Ultra`. No pre-existing admission is
  required (24.3 `QUALIFICATION_DISPATCH`); an unsupported literal or a missing mandatory runtime proof is D1.

`EFFORT_MISMATCH_WAIVER` — the one effort-waiver rule for every role. A conflict is proven only when the running
session's raw execution effort is established and its conflict with the approved selection rests on the same host
vocabulary or on host documentation linking both values for that client and model. A proven conflict may proceed only
when all hold: (1) the requested and selected settings are supported on that host and model; (2) the actual effort is
established and not prohibited; (3) the conflict is the only condition waived; (4) the human grants an explicit
attributable one-task waiver before any dependent mutation or substantive work; (5) the waiver binds the exact route,
model id, stage, session, the requested and selected literals and the true actual; (6) the controller judges before
that work that the actual effort suffices for the whole stage; (7) every other dispatch, runtime, thinking,
independence, state, capability and authority condition passes. No waiver covers a wrong or unknown actual identity,
unknown or disabled thinking, an unsupported selection, missing selection acceptance or capability, a known
prohibited fallback, executor `ultra`/`Ultra`, unauthorized speed, delegation or mutation, or any other unresolved
material contradiction. A waiver is not execution or acceptance evidence, never replaces a required selection (such as
protected `Ultra`), binds no other task, session or stage, authorizes nothing retroactively and is recorded with the
true actual, never restated as the requested value.

- `SPEED_MODE_DEFAULT=STANDARD` for every specialist execution. Fast is never a correctness upgrade and runs only on an
  explicit controller or human time-critical authorization recorded for that task; missing speed telemetry is
  `UNKNOWN` and never blocks.
- Subagents default to 0; at most 2 read-only subagents, each for a genuinely independent substantial track, never
  because the host or effort level supports agents; only one agent mutates a branch.
- `AUDIT_USAGE_TELEMETRY` — when the host exposes allowance or usage status an audit records `USAGE_WINDOW_BEFORE`,
  `USAGE_WINDOW_AFTER` and `USAGE_DELTA`; otherwise `UNKNOWN`. Advisory input for prompt tuning only — never a gate,
  quota, price or prompt-count guarantee, and never written into durable doctrine (24.11).

### 24.13 CONTROL_PLANE_CLAIM_MINIMIZATION, explicit non-claims and MATERIAL_CAPABILITY_CHANGE

`CONTROL_PLANE_CLAIM_MINIMIZATION` — the setup enforces only properties materially necessary to operate the
crypto_core development workflow. It never introduces a persistent validator, registry, abstraction, filesystem
layer, host-discovery layer, schema, dependency or process merely because it can be modelled. A new durable mechanism
is legal only when at least one is proven: (1) it closes a real safety/correctness gap inside the ACTIVE declared
workflow contract; (2) it repairs broken fresh-chat continuity; (3) it handles a material capability or tool change;
(4) it measurably removes repeated operational work. Otherwise it is `OUT_OF_SCOPE` / P3 / `NOT_REQUIRED`. Audits
judge the declared semantic contract and never continuously expand it (`FINITE_AUDIT_RULE`, 24.4).

`EXPLICIT_NON_CLAIMS` — this kernel does NOT claim: a repository-global host auto-discovery closed world; a
universal GitHub configuration inventory; a universal filesystem observation authority; path-grammar totality;
a symlink/junction security framework; case-folding filesystem equivalence; a Unicode/device-name portability
framework; the validity of arbitrary host configuration; assurance of `PATH_B` equivalent to `PATH_A`; that one
qualification proves global or intrinsic model superiority or backend identity; that any prompt guarantees the absence
of platform intervention; or perfect reliability, profitability, readiness or a measured efficiency gain. No machinery
exists or may be built for these unless a future ACTIVE capability depends on one through a change that passes the
test above.

`POLICY_HIERARCHY` — four classes; a lower class never overrides a higher one:
1. `HARD_INVARIANT` — product safety, deterministic and PIT-safe behavior, action authority, independent
   verification, exact-head binding, validation, one writer, one open PR, explicit merge authorization and the
   semantic lifecycle limits.
2. `ADAPTIVE_OPERATIONAL_POLICY` — routes and their admission, host capability, current availability, the supported
   effort vocabulary, permissible evidence methods, evidence reuse, interruption disposition and the bounded recovery
   allowance.
3. `TASK_BOUND_DECISION` — the controller's dispatch, effort, contract, supported paths, validation scope, checkpoint
   and disposition decisions under `CONTROLLER_DISCRETION` (24.5).
4. `ADVISORY_DEFAULT` — optional telemetry, prompt compaction, context efficiency, usage measurement and presentation.

`PERFORMANCE_AND_LEARNING` — from existing handoffs and optional usage telemetry the controller evaluates
independently accepted semantic closures, first-audit acceptance, clean first re-audit after the consolidated repair,
specialist and recovery executions per accepted contract, invalid or interrupted execution frequency, and total
lifecycle time and comparable usage where available; recurring material root causes improve architecture, prompts,
validation and repair completeness. An 80–90% clean re-audit rate is a desired outcome, never an asserted current rate
or guarantee. Metrics never influence severity, audit scope or reported results, never reopen governance outside the
24.14 reopen reasons, and no analytics platform or persistent measurement infrastructure exists for them.

`COPILOT_STATUS=INACTIVE_UNAVAILABLE` — Copilot receives no routing, prompts, setup loading or accepted state.
Copilot-era repository files (`.github/copilot-instructions.md`, `.github/prompts/**`, `.github/instructions/**`,
`.github/hooks/**`) are inactive compatibility material outside this contract: this kernel neither edits, validates
nor inventories them. `MATERIAL_CAPABILITY_CHANGE` — any future Copilot activation, any new host auto-discovery
integration, a writer primary-route change and a retired protected primary with no admitted alternate each require a
separate audited control-plane change BEFORE use.

`scripts/crypto_core/audit_agent_setup.ps1` is advisory local tooling (its exit code is always 0 and it is not a CI
gate) and holds no authority. Its lane-set and role-keyword assertions predate this kernel; a message from it never
overrides this section.

### 24.14 Adoption, SETUP_FREEZE and PRODUCT_DEFAULT

`PROSPECTIVE_ADOPTION` — the one adoption rule for every control-plane change, this content included:
- Its introducing lifecycle is governed by section 24 and the consumers as they stand on its accepted base, modified
  only by an external human decision carried in its `APPROVAL_SOURCE_PACKET`. Its own text is the object under audit,
  never the procedure, and authorizes nothing about its own implementation, audit or adoption.
- It is accepted only by an independent protected audit on a route its base admits, at the literal its base requires;
  no model accepts the change that makes it a primary route, and no model accepts its own successor. When no eligible
  independent acceptance route exists, the change stops rather than asserting liveness.
- It becomes adopted only after: that acceptance; terminal green required CI and CodeQL on the accepted head; the
  human's authorization naming that PR, exact head and standard merge; the standard merge; remote post-merge
  verification (24.5); synchronization of the external Project Instructions; and verification from a fresh controller
  context. Until then, stages are governed by section 24 as it stood at the parent of that merge, which Git preserves.
- Its rules bind only stages dispatched after adoption and never apply retroactively: no earlier candidate is
  reopened, relabelled, repaired, re-audited or re-budgeted under them, and every historical count, finding, blocker
  identity, execution and authorship record is preserved. Current route records (24.7) carry over unchanged.
- Human decision, construction, acceptance, CI, merge authorization, merge, remote verification, Project Instructions
  synchronization, fresh-context acceptance, qualification and route changes are separate facts, never collapsed into
  one acceptance claim; a requested upgrade is never reported finished while a material adoption requirement remains.

`PROJECT_INSTRUCTIONS` — the external ChatGPT Project Instructions apply this section, name the effective
`SOL_ROUTE_STATE` and identify its record and any current admission records, and grant no authority. They are complete
and at most 8,000 characters including spaces and line breaks, checked computationally by the controller, carry no
volatile PR, SHA, quota or transient blocker state, and preserve the controller responsibilities, the authority
hierarchy, independent verification, evidence discipline, routing, recovery, lifecycle and product safety.

`SETUP_FREEZE` — `SETUP_STATUS=CLOSED_FROZEN` holds once the current setup content is adopted; it is proven from live
evidence (24.11) and never written into a durable file or asserted by a candidate. The setup then reopens ONLY for
`REAL_SAFETY_DEFECT`, `BROKEN_CONTINUITY`, `MATERIAL_CAPABILITY_CHANGE` or `MEASURED_REPEATED_WORK_REDUCTION`, each
named with its evidence in the reopening prompt. Forbidden reopen reasons: wording polish; a P3 nit; style preference;
"could be more complete"; a new theoretical edge case outside the active contract; the desire for a stronger validator;
generic architecture improvement. Ordinary operational variation inside this section (24.5 `CONTROLLER_DISCRETION`) and
admission of a qualified conditional route (24.3) are never reopen reasons. A reopening change follows the same
lifecycle (24.8) as any other PR.

`PRODUCT_DEFAULT` — after `SETUP_STATUS=CLOSED_FROZEN` the default next action is PRODUCT work, and ordinary product
PRs never redesign the workflow. Product PRs use `LARGEST_SAFE_SEMANTIC_CLOSURE`, the semantic stage budget (target 2
clean / 4 repaired, hard maximum 5, no sixth), one complete independent audit, at most one consolidated repair and one
whole-contract re-audit (24.4, 24.8).

`HISTORICAL_TRANSITIONS` — completed or expired records that route nothing; their dated detail stays in the changelog
below: `CLAUDE_LANE_UPGRADE_TRANSITION`, `ASTRA_UNIFIED_AUDIT_TRANSITION`, `GPT61_SOL_AUDIT_TRANSITION`,
`CODEX_EXECUTOR_FALLBACK_TRANSITION`, `FINAL_CONTROL_PLANE_STABILIZATION_TRANSITION` with its bounded terminal recovery
(`PR455_BOUNDED_TERMINAL_RECOVERY_V1`), and the introducing transitions of
`CRYPTO_CORE_AGENT_OS_FINAL_EFFICIENCY_AND_MODEL_ROUTING_V1` and `CRYPTO_CORE_AGENT_OS_HOST_AND_WORKFLOW_CLOSURE_V1`.
Their substantive rules are restated once in this section; records made under them keep their meaning
(`FORMER_IDENTIFIERS`, 24.1).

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

*v7.0 (2026-11-30): `CANONICAL_SINGLE_SOURCE_CONTROL_PLANE_V1` — a prospective reopening under `BROKEN_CONTINUITY`,
built from accepted main under a controller `ROOT_CAUSE_ESCAPE` architecture decision (24.8). It is not a repair of
the closed, unmerged PR #457 (adaptive operational resilience) or of the closed PR #456; both keep their histories,
findings, blocker identities and consumed counts, and neither lends text or authority. Root cause: each operational
decision was defined in several places at once — section 24 subsections, `AGENTS.md`, the host adapters and the
prompting guides — so every amendment had to synchronize duplicated policy, and stale duplicated prose (the
stage-boundary executor rule, the Sol-only protected route, Sol-only `PATH_B`, the fifth-slot-only audit continuation,
the hard-5 count over operational restarts) vetoed outcomes the canonical text meant to allow. The change moves the
authority boundary instead of adding another overriding amendment: section 24 is restated with one owning clause per
decision (24.1 `DECISION_OWNERSHIP`); consumers carry only references, host-specific execution instructions,
prompt-construction guidance or evidence; and a consumer sentence that answers an owned decision differently is void
drift (24.1 `CONSUMERS_REFERENCE_ONLY`). New owning clauses: 24.3 roles, `ABSOLUTE_PROHIBITIONS`, `ADOPTED_ROUTES`,
`ROUTE_LIFECYCLE` (eligible → qualified → admitted → dispatched), `PRIMARY_ROUTE_CHANGE` and `DISPATCH`; 24.4
`PROTECTED_AUDIT_ROUTE`, `AUTHORSHIP_SET` and the three-part `INDEPENDENCE_ASSURANCE`; 24.5 `EXECUTION_OWNERSHIP_RECORD`
and `CONTROLLER_DISCRETION`; 24.7 `ROUTE_RECORDS`; 24.8 `SEMANTIC_STAGES`, `EXECUTION_ACCOUNTING` with a bounded
`OPERATIONAL_RECOVERY_ALLOWANCE`, `STAGE_DISPOSITION` D1–D8, `AUDIT_RECOVERY`, `WRITER_RECOVERY` checkpoints K0–K4 and
`RELAUNCH` (`ROOT_CAUSE_ESCAPE` or `OPERATIONAL_RELAUNCH`); 24.12 separated runtime facts, selection evidence, admission
and reporting, with `PATH_B` for any authorized read-only auditor route and native-literal qualification; 24.14 one
`PROSPECTIVE_ADOPTION` rule. Inherited blockers addressed, pending independent acceptance:
`P1-GOV-RELAUNCH-AUTHORSHIP`, `P2-GOV-RECOVERY-ACCOUNTING`, `P2-GOV-INTERRUPTION-COVERAGE`,
`P2-GOV-WRITER-RECOVERY-STATE`, `P2-GOV-QUALIFIED-ROUTE-VETO`, `P2-GOV-NATIVE-EFFORT-QUALIFICATION`,
`P2-GOV-RESILIENCE-PROMPTING-PLAYBOOK-DRIFT` and `P2-GOV-RUNTIME-STOP-FALLBACK`. Unchanged: every product, paper, PIT,
live, capital and security boundary; one writer; one open PR; the 2 / 4 / hard-5 semantic budget; one consolidated
repair; one whole-contract re-audit; `FIXED_POINT_STOP`; exact-head CI and CodeQL; the protected audit by the
`ACTIVE_SOL_AUDITOR` at literal `Ultra`; `PATH_A` for every writer; human action, admission, budget-extension and merge
authority; and every current route record. Sections 20–23 and every earlier changelog entry are preserved unchanged.
Docs/setup only: no product code, tests, scripts, workflows, hooks, validators, schemas or dependencies touched.*

*v7.0 consolidated repair (2026-11-30): the one consolidated repair of this lifecycle, after its first independent
protected audit returned a complete inventory of two P1 and eight P2 blockers; that verdict, its findings and every
count stay unchanged, and the single-source architecture is preserved. Closed by root cause at the owning clauses:
`P1-GOV-LIFECYCLE-AUTHORSHIP-ERASURE` (24.4 `AUTHORSHIP_SET` = the monotonic `LIFECYCLE_IMPLEMENTER_SET` plus
`INHERITED_AUTHORSHIP`, decided by executions and provenance, never by surviving bytes);
`P1-GOV-OPERATIONAL-RELAUNCH-BYPASS` (24.8 `RELAUNCH` eligibility by recorded terminal cause and unresolved semantic
obligation, never by a closure label; `OPERATIONAL_RELAUNCH` only after a confirmed D3 or D4 with no obligation);
`P2-GOV-RECOVERY-ACCOUNTING` (24.8 one reserve-consume-release rule and one remaining balance);
`P2-GOV-INTERRUPTION-COVERAGE` (24.8 D1–D8 predicates with one precedence order, `POST_SUBSTANCE_STOP` distinct from
`COMPLETE_RESULT`, and `QUALIFICATION_ACCOUNTING`); `P2-GOV-WRITER-RECOVERY-STATE` (24.8 content-bound checkpoints: a
published point plus local layers, with Git tree identities for uncommitted content); `P2-GOV-QUALIFIED-ROUTE-VETO`
(24.3 `DISPATCH` initial versus recovery selection); `P2-GOV-NATIVE-EFFORT-QUALIFICATION` (24.3
`QUALIFICATION_DISPATCH`); `P2-GOV-RESILIENCE-PROMPTING-PLAYBOOK-DRIFT` (24.6 `INTAKE_PATHS` and the consumers that
compile or execute them); `P2-GOV-RUNTIME-STOP-FALLBACK` (24.8 D1/D3 and 24.3: a runtime-proof stop is never
availability evidence); and `P2-GOV-PRIMARY-ROUTE-RECORD-CONTINUITY` (24.3 `PRIMARY_ROUTE_CHANGE`, 24.7: the current
verified activation record is the single source of the primary auditor id and its protected literal). The inherited
`P1-GOV-RELAUNCH-AUTHORSHIP` closure is preserved. No route, admission or activation changes; pending independent
acceptance. Docs/setup only.*
