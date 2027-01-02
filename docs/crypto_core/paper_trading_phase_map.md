# crypto_core Paper Trading Phase Map (PRD Addendum)

> Lightweight, action-guiding **PRD addendum / phase map** — *not* a PRD rewrite. Persists the Deep
> Research benchmark decision (advisory input only) into the repo so product work pivots from isolated
> evidence/admission artifacts to **integration-first paper trading**. Companion to
> `docs/PRDV4_MULTI_MARKET_CRYPTO.md` (authority), `docs/crypto_core/deep_research_protocol.md`,
> `docs/crypto_core/agent_workflow.md`, and `docs/crypto_core/agent_lessons.md`. Paper-first,
> deterministic, fail-closed, audit-first. No secrets, credentials, API keys, or live-trading
> instructions. crypto_core only — BIST is historical context.

## 1. Status

- This is a **PRD addendum / phase map**, not a full PRD rewrite.
- **`docs/PRDV4_MULTI_MARKET_CRYPTO.md` remains the product-architecture authority** (6 invariants;
  validation pipeline §1.13 Backtest → Walk-Forward → Stress → Paper Trading → Live Scaled; roadmap §16
  Phase 4 = Paper Trading). Nothing here overrides PRDV4; on conflict the stricter safety rule wins.
- **PR #290** (`paper_evidence_admission_record`, merge `70d2208`) and **PR #291** (Deep Research
  protocol, merge `9e9e86a`) are incorporated as context.
- Deep Research benchmark conclusion (advisory): the build is **broad and mature**; the dominant risk is
  **artifact proliferation vs end-to-end wiring**, not lack of modules.

## 2. Current built substrate (proven from `git ls-files src/crypto_core`)

The realized-PnL → admission chain already exists as discrete, digest-bound modules:

```
paper_realized_pnl
  -> paper_realized_pnl_rollup
  -> paper_session_realized_pnl_bridge
  -> paper_session_realized_pnl_aggregate
  -> paper_session_realized_pnl_evidence_manifest
  -> paper_evidence_admission_record
```

Adjacent substrate that already exists (isolated, not yet proven as one loop):

- **Intent / fill / position / episode:** `paper_order_intent`, `paper_order_intent_admission`,
  `paper_allocator_intent_draft`, `paper_fill_simulator`, `execution/fill_pricer`, `portfolio/fills`,
  `paper_position_state`, `paper_episode_runner`, `paper_session_sequence`, `paper_capacity_gate`,
  `paper_trade_tick`.
- **Reports / replay:** `paper_pnl_report`, `paper_replay_result_report`(`_adapter`),
  `paper_replay_run_plan`, `paper_replay_intake`, `deterministic_replay_executor`,
  `paper_replay_promotion_readiness`, `paper_replay_governance_review_decision`.
- **Governor / promotion (paper-stage):** `audit/portfolio_governor_*`,
  `paper_sleeve_admission_review_readiness`, `paper_sleeve_promotion_candidate`,
  `paper_sleeve_promotion_readiness`, `paper_sleeve_risk_budget_decision`, `paper_sleeve_intent_ledger`.

**Out of scope for the minimum deterministic paper loop (reference-only):**

- `service/paper_shadow_session_controller`, `service/paper_live_service`, and any other shadow/live
  runtime service surface — **explicitly excluded** from the minimum deterministic paper-loop phase and
  from `feature/paper-run-report-pr1`; **not usable** until a separately authorized shadow/live phase
  (see §6). The deterministic paper loop **must not depend on** shadow/live service surfaces.
- `service/readiness` — a **live-readiness** surface (defines `PAPER_LIVE` / `SHADOW_LIVE` /
  `TINY_CAP_LIVE` levels and live-credential / live-data-feed criteria). It is **not** deterministic
  paper-stage substrate: reference-only and **excluded** from the minimum paper loop and from
  `feature/paper-run-report-pr1`. **The paper-run-report PR must not consume readiness/live/shadow
  service surfaces.**
- `execution/paper_adapter` — **non-canonical** for the minimum deterministic loop: it reads wall-clock
  time (`time.time_ns()`), conflicting with the no-hidden-wall-clock rule. **Not part of**
  `feature/paper-run-report-pr1`, and out of the deterministic loop until its timestamp behavior is
  explicitly hardened / injected / made deterministic. Use existing deterministic validation primitives
  (`paper_fill_simulator` + the paper position / realized-PnL chain) instead.

**Safety note (deterministic paper substrate):** the minimum deterministic paper loop must use only
deterministic, replayable validation modules — **no shadow/live service surface, no hidden
IO/thread/wall-clock/random runtime, no scheduler/auto-loop, no live/private API, and no real order
routing.** Anything outside that boundary is reference-only here and gated to a separately authorized phase.

**Implication:** the components for a minimum paper loop largely exist. The gap is **wiring + one proven
deterministic end-to-end path**, not more sibling modules.

## 3. Strategic pivot — integration-first

- **Stop** adding isolated evidence/admission/“sibling” artifacts without an integration seam.
- Next product work must **prove one full deterministic paper loop** end to end.
- **Integration-first now has priority** over artifact proliferation. A new artifact PR is justified
  **only** when it binds a real integration seam or closes a named loop gap (see §8).

## 4. Minimum deterministic paper-loop substrate milestone (NOT PRDV4 Stage 4 completion)

> **Scope:** this is a deterministic *substrate milestone* — it proves a replayable deterministic paper
> loop. It is **not** PRDV4 Stage 4 ("Paper Trading") completion. PRDV4 Stage 4 additionally requires
> **≥ 30 days paper trading**, **paper-vs-backtest metrics** (Sharpe, hit rate, slippage, fill rate),
> and the **paper-Sharpe ≥ 50%-of-backtest** rejection gate (PRDV4 §"Stage 4: Paper Trading"). Those
> remain **later** requirements and are **not** satisfied by this milestone.

One deterministic, replayable loop:

```
strategy / signal output
  -> normalized deterministic paper order intent      (paper_order_intent[_admission])
  -> deterministic paper fill                         (paper_fill_simulator + fill_pricer; existing deterministic validation primitives — NOT execution/paper_adapter, which uses wall-clock)
  -> paper position / realized PnL                     (paper_position_state / paper_realized_pnl[_rollup])
  -> session / aggregate / manifest                    (…_bridge / …_aggregate / …_evidence_manifest)
  -> evidence admission                                (paper_evidence_admission_record)
  -> paper run report / probe                          (paper_pnl_report / new paper run report)
```

Milestone DONE requires: **replayable deterministic digests** end to end (recompute == bound digest at
every seam); **fail-closed** on malformed/stale/insufficient input (typed error or REJECTED reason
codes); no hidden IO/network/persistence/wall-clock/random in product code. **No live/private API. No
real order routing. No scheduler/auto-loop.** (This is the substrate milestone above, not PRDV4 Stage 4.)

## 5. Institutional paper-substrate readiness target (NOT PRDV4 Stage 4/live readiness)

> **Scope:** an institutional-grade *paper-substrate* target — **not** live/shadow readiness and **not**
> PRDV4 Stage 5 / live readiness. It does **not** satisfy the PRDV4 Stage 4 completion gates (≥ 30-day
> paper trading, paper-vs-backtest metrics, Sharpe gate — see §4); those remain later requirements.

Builds on §4 and additionally requires:

- Multi-episode / multi-session management (`paper_session_sequence`, `paper_episode_runner`).
- Replay / stress / scenario evidence (`deterministic_replay_executor`, `paper_replay_*`).
- Paper-only **governor / risk decision artifact** (`paper_sleeve_risk_budget_decision`,
  `audit/portfolio_governor_*`) — paper-only, no real capital/equity/margin/balance/reservation.
- Operator-facing **report / probe** (readable run report; discrepancy surface).
- Digest-bound **promotion / readiness evidence** (`paper_replay_promotion_readiness`,
  `paper_sleeve_promotion_readiness`, `portfolio_governor_readiness*`) — paper-stage only.
- **Discrepancy detection** (replay vs original; expected vs actual) with fail-closed reporting.
- **Audit export / readability** (journal adapters; deterministic, reviewable evidence).
- **Shadow / live separation remains blocked** (no live promotion path activated here).

## 6. What NOT to build yet (hard blocks)

- Live / private API; credentials / API keys.
- Deribit active readiness / venue transition.
- Real order routing; venue/exchange/client-order-id; route_id / execution_instruction.
- Scheduler / auto-loop / shadow / live execution.
- Real capital / equity / margin / balance / reservation governor (paper-only artifacts only).
- Live reconciliation.
- MCP / AI live mutation of repo or trading state.
- **BIST implementation leakage.**

## 7. Next 5–8 PR sequence (integration-first)

Each is one bounded feature PR, full validation, one open PR at a time, no merge without explicit
authorization. Order holds unless repo evidence proves a step impossible. Several targets already have
isolated modules — these PRs **wire/bind** them, they do not rebuild from scratch.

1. `feature/paper-run-report-pr1` — bind existing episode / session / realized / manifest / admission
   digests into **one deterministic paper run report / probe** (operator-readable; recompute-verified).
2. `feature/strategy-signal-to-paper-intent-pr1` — deterministic fail-closed bridge from
   StrategySpec / signal output to **paper order intent**.
3. `feature/paper-end-to-end-episode-pr1` — one deterministic episode path **intent → fill → position →
   realized PnL** (proves §4 loop body).
4. `feature/paper-admission-ledger-bridge-pr1` — append admission records to an **existing** evidence
   journal / store (no new store proliferation).
5. `feature/paper-governor-decision-pr1` — **paper-only** risk / governor decision artifact; no real
   capital / margin / equity.
6. `feature/deterministic-paper-replay-harness-pr1` — replay the same paper run and **prove digest
   equality** (discrepancy = fail-closed).
7. `feature/paper-stage4-readiness-decision-pr1` — consume run report + admission + replay evidence for
   a **paper-substrate readiness decision only**; no live. (This is a paper-substrate readiness
   artifact — **NOT** PRDV4 Stage 4 completion, which still requires the §4 ≥30-day / paper-vs-backtest /
   Sharpe gates.)
8. *(optional, later)* `chore/crypto-core-test-wrapper-venv-python-pr1` — make the full-test wrapper use
   the repo `.venv` interpreter (or deterministic interpreter selection) so optional deps like
   `websocket-client` resolve consistently. (Observed: `run_full_tests_logged.ps1` calls bare `python`;
   on a PATH where that is system Python312 without `websocket-client`, full-suite collection fails on
   `data/ingestion/binance_ws_client.py`. The `.venv` has the dep.)

## 8. Overengineering guardrails

- Evidence / admission artifacts are allowed **only when they bind a real integration seam**.
- **No new “sibling artifact” PR** unless it closes a **named** paper-loop gap from §4/§5/§7.
- Prefer an **operator-readable run report / probe** over yet another internal record type.
- **No product-theater docs** that substitute for code/tests; this addendum guides code, it is not a
  deliverable in place of code.
- Reuse existing service surfaces / journals before adding new modules or stores.

## 9. Deep Research usage for milestone decisions

- Use Deep Research for **milestone / benchmark / current external facts** (paper-DONE vs institutional
  thresholds, framework benchmarks, exchange/readiness facts) per
  `docs/crypto_core/deep_research_protocol.md`.
- **Not** for local proof gates (tests/CI/repo state/merge readiness).
- Always **read-only / advisory** — never an executor lane, never merge authority, never a safety-gate
  waiver.
- Always bucket findings as `REPO_EVIDENCE` / `EXTERNAL_EVIDENCE` / `INFERENCE` / `UNKNOWN`; never infer
  live repo state without GitHub evidence.

## 10. Post-§7 checkpoint — paper-metrics phase (recorded after PR #299, `main` @ `fb800ab`)

> Planning checkpoint only. This is a **docs-only** phase decision — it adds **no** code, **no** test, and
> **no** runtime artifact, and authorizes none. It records the state after the §7 integration-first sequence
> and sequences the next bounded slices; each future slice still needs its own explicit authorization, full
> validation, one open PR, and merge only on explicit per-PR authorization (workflow §3/§7).

### 10.1 §7 completion (proven from `git log` / merged PRs)

The §7 integration-first **deterministic paper-substrate** sequence is complete (PRs #293–#299, all merged):

```
strategy signal → paper order intent (#294) → end-to-end episode: intent→fill→position→realized PnL (#295)
  → evidence admission ledger bridge into the existing journal (#296) → paper governor decision (#297)
  → deterministic paper replay-equality harness (#298) → paper-substrate readiness decision (#299)
  (+ operator-readable paper run report, #293)
```

This is a **deterministic paper substrate**, recompute-verified and digest-bound at every seam, fail-closed,
with no hidden IO/wall-clock/random. It is **not** operational paper trading.

### 10.2 Substrate-complete vs product-incomplete (explicit)

- Deterministic paper substrate = **COMPLETE** (the §7 chain above).
- Paper trading **product** = **NOT complete** (no multi-session/30-day operational paper run system).
- PRDV4 **Stage 4** ("Paper Trading") = **NOT complete** — PRDV4 §"Stage 4: Paper Trading" still requires
  **≥30 days** paper trading, **paper-vs-backtest** metrics (Sharpe, hit rate, slippage, fill rate), and the
  **paper-Sharpe ≥ 50%-of-backtest** rejection gate. None are satisfied.
- Live / shadow / Deribit / operational readiness = **NOT started** (and remain hard-blocked, §6).
- Profitability / edge = **NOT proven**.

### 10.3 The deterministic-vs-time-series fork (the real next decision)

The §7 substrate is **single-run / episode-oriented, gross/count/provenance-oriented, deterministic, and
digest-bound** — it carries **no wall-clock and no return series**. PRDV4 Stage 4 evidence is **time-series /
multi-session**: a ≥30-day period, a paper-vs-backtest comparison, and annualized risk metrics (Sharpe / hit
rate / slippage / fill rate). The existing `src/crypto_core/validation/stage4_comparator.py` already encodes
this gate (`Stage4BacktestBaseline`, `Stage4PaperSummary`, `compare_stage4`) but its `Stage4PaperSummary`
requires a **computable `paper_sharpe`** and **`started_at_ns` / `stopped_at_ns`** (a session duration) — it
fails closed with `stage4:paper_sharpe_not_computable` / `stage4:paper_time_invalid` otherwise. The §7
substrate cannot produce these today, so feeding the comparator now is **premature/blocked**.

Decision rule for the post-§7 path: **no real wall-clock may be smuggled into deterministic validation
artifacts.** Any time / return-window evidence must come from **injected deterministic timestamps** or
explicitly bounded evidence packages — never `time`/`datetime.now`/`perf_counter`. The time/methodology model
is an explicit design decision, not an automatic continuation.

### 10.4 Proposed post-§7 product sequence (paper-metrics path)

One bounded feature PR each, integration-first (wire/bind existing artifacts; do **not** rebuild), paper-only,
deterministic, fail-closed, digest-bound, one open PR at a time, no merge without explicit authorization.
Order holds unless repo evidence proves a step impossible.

1. `feature/paper-session-metrics-summary-pr1` — a **deterministic, paper-only, time-free** session metrics
   summary: gross / count / session-aggregate descriptors (episode count, closed-units / realized-PnL gross
   totals, win/loss/flat counts) bound by digest from the **existing** session realized-PnL aggregate and the
   §7.7 readiness decision. **No Sharpe yet** (no time model). PRECHECK MUST first prove this is **not** already
   covered by `paper_session_realized_pnl_aggregate` — if it is, narrow or skip (§8 anti-proliferation).
2. `feature/paper-deterministic-time-window-adapter-pr1` — a deterministic **time/methodology adapter** using
   **injected timestamps only** (no wall-clock); defines return windows and sample-eligibility for metrics.
3. `feature/paper-vs-backtest-comparator-bridge-pr1` — a fail-closed **bridge that safely feeds the existing
   `stage4_comparator.py`** from the deterministic metrics + injected-time evidence; no live/shadow/readiness.
4. `feature/paper-30day-evidence-gate-pr1` — a deterministic **≥30-day paper-evidence gate** — only **after**
   deterministic time-series/session evidence exists; **may require Deep Research** for the gate methodology.
5. `feature/paper-stage4-review-package-pr1` — a **review-package artifact only** (operator-reviewable Stage-4
   evidence dossier). Still **no** live/shadow/Deribit activation; live/shadow remains a separately authorized
   phase (§6).

### 10.5 Optional §7.8 chore (deferred)

`chore/crypto-core-test-wrapper-venv-python-pr1` (§7 item 8) remains **optional and deferred** — it is test
wrapper interpreter **hygiene**, not product progression. It may be done opportunistically as a standalone
`chore/*` setup PR (docs/config/scripts only), never mixed into a feature PR.

### 10.6 Deep Research rule (this checkpoint)

- **Not required** for this planning checkpoint (it is repo-internal phase reconciliation).
- **Required later** if external / current methodology facts are needed for: Sharpe annualization convention,
  paper-vs-backtest methodology, the 30-day paper-gate design (§10.4.4), or any Deribit / live / shadow
  readiness or exchange-microstructure / current-venue facts. Deep Research stays read-only / advisory
  (`docs/crypto_core/deep_research_protocol.md`), never an executor lane or safety-gate waiver.

### 10.7 GitHub connector rule

- The GitHub connector remains the **read-only source-of-truth final PR gate** (PR/CI/threads/reviews/
  mergeability). **Not needed** for phase design unless the question is GitHub-state-specific.
- Every future §10.4 implementation PR still needs the connector final gate (or proven `gh` state) before any
  explicit per-PR merge authorization.

### 10.8 Guardrails reaffirmed (unchanged from §6/§8)

No `service/readiness`; no `execution/paper_adapter`; no venue / Deribit / live / shadow surfaces; no
scheduler / auto-loop; no real orders / order routing; no real capital / equity / margin / balance /
reservation; no BIST; no hidden IO / wall-clock / random; no PRDV4 Stage 4 completion claim; no
profitability / edge claim; no live / shadow / operational readiness claim.

### 10.9 Stop conditions for future §10.4 code

A future §10.4 feature PR must **stop with proof** if it would: require live / Deribit / readiness / service /
adapter surfaces; require real wall-clock; duplicate an existing aggregate / artifact; fail to prove public
digest binding (recompute == stored == anchor); blur a paper-substrate candidate with actual Stage-4
completion; or claim live / shadow / readiness / edge / profitability.

## 11. Stage-4 methodology chain status (post-PR #319, recorded 2026-07-07)

The §10.4 sequence is complete and the Stage-4 methodology chain continued past it. Merged (all standard
head-pinned merges; `main` @ `e278293cd5537cfa7174db79a1238a686199275a` after #319):

- #310 `paper_sharpe_evidence` → #311 `paper_vs_backtest_methodology` → #312 `paper_edge_identity_evidence`
  → #313 `paper_stage4_backtest_baseline_evidence` → #316 `PaperStage4ComparisonEvidence` (first authorized
  `compare_stage4` call; Decimal-authoritative retention verdict) → #317 `PaperStage4CompletionDecision` v1
  (**BLOCKED completion** — `prdv4_stage4_complete=False` structural, four digest-bound blockers) →
  #318 `PaperAttestedOperationalDayEvidence` → #319 `PaperAttestedOperationalThirtyDayGateDecision`.
- The #318/#319 attested chain is **operator-attested, not machine-proven**
  (`attestation_source="operator_attested_not_machine_proven.v1"`; all five machine-proof flags structurally
  False). A satisfied attested gate is **not** operational readiness, not machine-time proof, and not
  Stage-4 completion.
- **Next technical PR:** `PaperStage4CompletionDecisionV2` — Path A conservative
  (`docs/crypto_core/agent_workflow.md` §21.6): consumes the comparison/Sharpe/30-day chain, the attested
  30-day gate, and the predecessor v1 decision; proves selected UTC day-index alignment; keeps
  `prdv4_stage4_complete=False`; narrows blockers (drop stale `operational_day_evidence_source_unavailable`;
  add `operator_attested_only_machine_time_origin_unproven`; keep
  `timestamp_origin_not_proven_injected_deterministic_time_only` and the secondary-metrics blocker).
- **Remaining before any completion=True (v3, separately authorized):** machine-time origin proof (design
  first; Deep Research likely) and enforced hit/fill/slippage secondary metrics. §10.8 guardrails and §10.9
  stop conditions bind unchanged.
- **Canonical execution queue (ROADMAP ONLY — not current implementation state; every step needs its own
  authorization and fresh state proof):** PR #320 merge → `PaperStage4CompletionDecisionV2` → docs-sync →
  completion review dossier → design-doc chores `[SM-1, MT-1, EF-1, RG-1, RF-1]` → combined Deep Research
  `[PRM-07 + PRM-16]` → governance threshold approvals → SM-2..6 → EF-2..8 → RG-2..8 → RF-2..7 → MT-2..6 →
  funding pilot slices → completion decision **v3 only if all required proofs exist** (machine-proven
  30-day gate + enforced secondary metrics + explicit human authorization). Contract details:
  `docs/crypto_core/fable_exit_contract_index.md` (archived design doctrine, never current-state proof).

## 12. Governed paper execution (recorded 2026-10-16)

`GOVERNED_PAPER_TYPED_PROVENANCE_V2` connects the authenticated EF-7 v2 admitted variant to governed, sealed, paper-only
days on the one economics engine (design: `multi_sleeve_risk_governance_design.md` §7):

- built (SYNTHETIC CONSTRUCTION ONLY): the engine's two refuse-only admission hooks and governed outcome, the typed
  identity module, the genesis and per-cycle authority, the day seal and the lineage evidence;
- the generic paper chain is a verified pass-through projection of the engine, never a second economics; RG-3 consumes
  exactly the sealed projected history;
- REAL_PAPER_EXECUTION stays BLOCKED until the human commitments C1-C9 and the Deep Research result D1 exist
  (`governance_decision_framework.md` §6a); every test value is synthetic and every test approval a fixture;
- non-claims: no order, capital, venue fill, scheduler, live or shadow path, readiness or Stage-4 completion, and the
  `E_k` instants are injected UTC coordinates, not machine-time proof.

Entry safety (`S1_PAPER_ENTRY_SAFETY_CLOSURE_V1`, `governed_paper_entry_safety.py`):

- every S1 entry decision is evaluated against all 26 NO-TRADE ids that PRDV4 §1.21 enumerates (its heading says 23)
  and the seven §1.9 Family B gates; the first non-admitting check refuses the entry, and the engine refuses only that
  entry, never an exit;
- on the selected data contract (final funding, mark, L2 depth-50 book) NT-D01 and 21 further NO-TRADE conditions
  are BLOCKED_ON_MISSING_INPUT, three are enforced (NT-D02, NT-X01, NT-T01), NT-M04 is not applicable to a
  one-sleeve portfolio, and the §1.9 24-hour holding exit, 1.5 x ATR_4h stop and stop tightening are
  BLOCKED_PROTECTION_UNREPRESENTABLE. EVERY S1 paper entry is therefore refused: the governed path opens no position
  until those measurements and protections exist, which needs a separate design and authorization;
- this is fail-closed construction, not activation, a qualified source, Stage-4 completion or a profitability claim.
  The downstream fill mechanics are exercised only under an explicit test-only permissive rule table.

Protective position lifecycle (`PROTECTIVE_POSITION_LIFECYCLE_V1`, recorded 2026-10-24):

- the one economics engine applies an optional position-management policy (result schema v2): the 24 h maximum hold
  from the first opening fill, and the 1.5 x ATR_4h stop on PIT-visible marks with Wilder ATR(14) (DEC-7) over an
  authenticated offline OHLC bar archive. Each is a close-only standing obligation filled through the engine's own
  book, latency, spread, depth and fee model; an unfilled close stays an OUTSTANDING obligation with its breach
  duration, and a price gap never guarantees the stop price;
- governed paper uses the same engine semantics. A digest-bound, human-governed protective authority (DEC-1) lets a
  close-only protective action bypass the cycle direction ceilings, the cycle window and the post-invalidation entry
  ban. It never opens, increases or reverses a position, and a missing, expired or revoked authority refuses the
  attempt and leaves explicit breach evidence. Day seal v3 and lineage evidence v3 carry the excursion's deciding
  cycle and the pending protective attempt across day boundaries; legacy v1/v2 artifacts are byte-identical;
- entry gate rule set v2 passes FB-MAX-HOLD and FB-STOP only when the protective window covers the holding horizon
  (and, for FB-STOP, the ATR_4h reading exists). FB-STOP-TIGHTENING stays BLOCKED: the DEC-9 tightening reading needs
  a human approval no one has given, and it runs only under test-only synthetic approvals. Every S1 entry is still
  refused, first by NT-D01: the 22 missing NO-TRADE inputs and the other Family B gates are unchanged;
- REAL_PAPER_EXECUTION stays BLOCKED: no qualified OHLC source (M1), no accepted venue facts (D1) and no C1-C9
  decisions exist. Every bar, policy value and approval in the tests is synthetic.

Native NO-TRADE portfolio measurement (`S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1`, recorded 2026-10-26, repaired
2026-10-27 after its independent audit):

- the lineage re-runs under the information-time admission schedule v4: the settlement ledger still books a funding
  settlement at its liability instant from its final rate, but every admission, at a decision and at a fill alike,
  reads the publication-visible equity, which excludes each settlement whose final rate is not yet published. A
  final rate therefore reaches no intent, fill, position, protective record or snapshot before its publication;
- the governed re-run records, at each decision instant and before its admission, the exact governed portfolio then
  known (decision portfolio v1): the position, any order in flight, the fresh visible mark, the NAV and the NAV at the
  UTC midnight that starts the decision's day (both publication-visible; the unknown amounts are recorded nowhere),
  and the decision's candidate, the position its intent targets. A partial first day, or a decision at the midnight
  itself, has no day-start NAV, and none is substituted (no genesis or other baseline);
- entry gate rule set v3 evaluates that snapshot: NT-R02 FAILS strictly below -2% of the day-start NAV (equality does
  not trigger). NT-R04 FAILS strictly above 25% of NAV for the current position and for an entry candidate at the mark
  net of its own taker fee, and the engine refuses any exposure-increasing fill strictly above 25% of its exact
  post-fill publication-visible equity. NT-R03 measures zero current risk only with no position and no order in
  flight, and is BLOCKED for an open position and for every prospective entry (no position risk measure is defined),
  so it refuses every entry. Each is BLOCKED wherever the snapshot cannot support a reading, and only a one-sleeve
  paper portfolio is measured;
- admission is sequential: each entry is evaluated on the portfolio its admitted predecessors produce (the unique
  fixed point, never a neutral replay). Day seal v4 and lineage evidence v4 bind it for a lineage that opts in from
  day 0; v1-v3 artifacts, schedules v2/v3 and rule sets v1/v2 are byte-identical;
- every S1 entry is still refused first by NT-D01. The NT-R02 reading (current UTC day, day-start NAV) and the NT-R04
  readings are engineering adjudications, not governance values, and the engine's initial equity implies no C1-C9
  decision (C5 included). REAL_PAPER_EXECUTION stays BLOCKED. Every value and approval in the tests is synthetic.

Native market-data integrity measurement (`S1_MARKET_DATA_INTEGRITY_NATIVE_MEASUREMENT_CLOSURE_V1`, recorded
2026-10-28):

- the authenticated ingress (evidence v2) also takes source-neutral trades and index prices into the registered
  LAST_TRADE and INDEX_PRICE series with their unchanged registry 1.0 semantics (no sequence policy, so no continuity
  is ever inferred). A trade is identified by its native trade id; a capture may DECLARE the `contiguous_trade_id.v1`
  profile, under which ids and event times never regress, a native gap opens a new contiguous run and every record
  names its run. An index price is identified by its native event time; a capture may DECLARE the
  `index_one_per_utc_second.v1` profile (at most one value per UTC second). Conflicts reject, identical redeliveries are
  idempotent, and nothing is visible before its receipt. A capture without those streams keeps its v1 evidence and
  dataset byte-identical;
- an OHLC source may DECLARE its bar origin (archive schema v2): `exchange_kline` (the exchange's own kline feed) or
  `trade_derived`. A source of undeclared origin keeps its v1 payload and digest, and is never an exchange kline feed;
- entry gate rule set v4 measures, on the archive's own series at the decision instant: NT-D01 (the largest observed
  trade gap strictly above 60 s, or 1-minute exchange-kline gap strictly above 5 minutes, over the span from the open of
  the latest completed UTC 5-minute window; a PASS needs both feeds observed back to that open and one contiguous run of
  the declared trade profile), NT-D03 (|latest trade event time - latest L2 event time| strictly above 5 s), NT-D04
  (|latest trade price - index| / index strictly above 2%, only while the trade is within the 60 s trade bound and the
  index inside its declared UTC second; no index freshness bound is invented) and NT-D05 (the latest completed UTC
  5-minute base-asset volume strictly below 5% of the mean of the 8640 completed windows before it, only when one
  contiguous declared run proves every window covered and the mean is positive). Every unproven reading is BLOCKED with
  its reason, never a PASS and never a substitute series; day seal v5 and lineage evidence v5 bind it for a portfolio
  lineage that opts in from day 0, and every v1-v4 artifact, schedule and rule set is byte-identical;
- the accepted synthetic governed worlds declare no trade or index series in their genesis data contract, so each
  reading there is BLOCKED with exactly that reason and every S1 entry is still refused first by NT-D01; a measured
  PASS of the whole Data family is proven on authentic synthetic captures and still stops at NT-R01. M1 source
  qualification, D1 venue facts, source rights and C1-C9 stay open, a declared capture profile is documented, never
  qualified, and REAL_PAPER_EXECUTION stays BLOCKED. Every value in the tests is synthetic.

Proven kill-switch escalation (`S1_KILL_SWITCH_PROVEN_ESCALATION_CLOSURE_V1`, recorded 2026-10-30):

- a market-data lineage that opts in from day 0 (day seal v6, lineage evidence v6) evaluates entry gate rule set v5. Each
  sequential-admission round derives the proven LOWER BOUND of the PRDV4 §1.19 level (`governed_paper_kill_switch.py`).
  It reads the archive's final funding series, the governed latency, and the decision portfolio, governed outcome and
  exact values of one engine re-run. One read-only engine API derives all three, and none is ever accepted. Only
  triggers proven TRUE are read, each on the engine's exact values, never a rendered amount:
  - T1 intraday drawdown (the NT-R02 intraday base);
  - T2 and T11 drawdown from the running peak since G;
  - T5 five closed trades known losing (gross and net strictly negative, every settled funding record visible);
  - T6 four consecutive final rates strictly beyond 0.1% on an approved 8 h grid;
  - T7 the governed latency strictly above 10 x the T1 budget for more than 60 s.

  T4 is not applicable on the one-sleeve portfolio. T3 (CVaR), T8 (liquidity), T9 (exchange-API health), T10 (no
  authenticated BTC identity), T12 (no defined critical-feed membership), KS-4 and the §1.26 DTL input are never read
  TRUE or FALSE;
- the bound is the level of the DISTINCT triggers proven at each instant, and KS-3 from the instant it is proven
  (absorbing: no governed recovery approval exists). An instant is a nanosecond and one of the engine's equal-instant
  phases, and a decision reads its own instant at its DECISION phase, before its fills. No persistence below KS-3 is
  claimed, because §1.19's cool-down reads from the clearing or from the level's entry and the two disagree after an
  earlier unproven entry. NT-R01 FAILs exactly on a proven KS-2 or more and is otherwise BLOCKED, naming every unproven
  trigger; it never passes. NT-T02 stays BLOCKED, and no cool-down is claimed or denied. A refusal still reaches entries
  only, never a protective close-only exit;
- the seal binds the ladder digest and its run-independent prefix before `E_k` and `E_k+1`, and the prefix before `E_k`
  must equal the previous seal's (X1 for the ladder). Every v1-v5 artifact, rule sets v1-v4 and every accepted economic
  outcome stay byte-identical;
- every S1 entry is still refused (first by NT-D01 on the accepted worlds, by NT-R01 after a Data PASS). A PASS-capable
  NT-R01 stays blocked on H1-H6: an exchange-API health reading on the paper path, the CVaR and liquidity
  methodologies, the margin and DTL model, the KS-1 actions and the KS-2/KS-3 position mechanics. REAL_PAPER_EXECUTION
  stays BLOCKED. Every value in the tests is synthetic.

Family B regime, trend and activation (`S1_FAMILY_B_REGIME_TREND_ACTIVATION_GATE_CLOSURE_V1`, recorded 2026-11-02):

- `governed_paper_regime_state.py` implements methodology `S1_COMPLETE_ENTRY_METHODOLOGY_DECISION_V1` revision r2. The
  human approved CL1-1..CL1-13 and CL2-1..CL2-11 for construction only and excluded CL1-14, CL2-12 and CL2-13; this
  closure consumes CL1-1..CL1-13 and CL2-1..CL2-7. Every NEW value is an uncalibrated governance choice, a design
  approval is not production permission, PRICE_CRISIS_V1 guarantees no crisis coverage, and T10 stays unmeasured;
- a digest-bound policy (every r2 constant fixed) and its approval feed a frozen evaluation log, derived and never
  accepted, from the policy's authenticated 300 s MARK bar archive and the dataset's depth-50 ORDER_BOOK series.
  Evaluation m is computed once at its knowledge instant g_m + 300 s from the bars visible then and never revised; a
  book sample at s reads only the tips visible at s and fresh within 10 s; a decision at t reads the latest evaluation
  known at t, so its regime information is 300-600 s old, and one late bar blocks FB-REGIME for 649 evaluations (54 h);
- entry gate rule set v6 (on top of v5) measures FB-TREND, FB-REGIME and FB-REGIME-COOLDOWN on that log, which can
  PASS; NT-M03 FAILs on a pending price transition; FB-ACTIVATION, FB-REGIME-CELL and SYSTEM-STATE are appended. NT-M03
  and the three appended checks never PASS: no funding, leverage or liquidity regime dimension, paper fill-rate or
  exchange-health proof, or system-state engine exists. UNKNOWN never PASSes;
- only an approval the active approval table admits is used. The production table admits none, so in production every
  regime check is BLOCKED; tests alone install a test-only table for TEST_ONLY_SYNTHETIC approvals;
- day seal v7 and lineage evidence v7 bind the policy, approval, archive, regime evidence and the log's prefix before
  `E_k` and `E_k+1` (X1 for the regime), and the evidence refuses a rewritten or backfilled regime archive. Without a
  regime context every v1-v6 artifact, rule sets v1-v5 and every accepted economic outcome stay byte-identical;
- admission effect: none. Every S1 entry is still refused, first by NT-D01 on the accepted worlds and by NT-R01 after a
  Data PASS. M1 (a qualified MARK and depth-50 source), D1, rights, C1-C9, CL2-8..CL2-11 readings and the kill-switch
  H1-H6 stay open, and REAL_PAPER_EXECUTION stays BLOCKED. Every value in the tests is synthetic.

Integrated risk and system safety (`S1_INTEGRATED_RISK_AND_SYSTEM_SAFETY_CLOSURE_V1`, recorded 2026-11-04):

- it consumes the remaining structural interpretations of methodology r2 that need no external fact: CL2-7 (R29: Family
  B is T1 and needs a proven SS-0), CL2-9 (the §1.27 INTRADAY limits apply to S1), CL2-10 (the §1.27/§8.3 stop applies
  and the nearer stop binds) and CL2-11 (SCALE-1 fail-closed). CL2-8 (the funding-dimension interval) needs D1 and
  stays unread; CL1-14, CL2-12 and CL2-13 stay excluded. A design approval is not production permission;
- the one engine applies a position-management policy v2 (`historical-position-management.v2`): beside the §1.9
  `1.5 x ATR_4h` stop it applies the PRDV4 §1.27/§8.3 INTRADAY initial stop of 1.5% from the opening fill price, and at
  every milestone the nearer stop binds; the DEC-9 reading, where applied, tightens the ATR distance alone, and a LONG
  stop is always positive. The trigger, the close-only standing obligation and the fill model are unchanged, and every
  v1 policy, payload and economics result stays byte-identical;
- `governed_paper_system_state.py` is the ONE §1.29 system-state authority of the governed paper path: at each entry
  decision it derives only a proven LOWER BOUND of the state from the kill-switch level and drawdown proofs (S1, S2), the
  decision's own NT-D and NT-X outcomes (S4, S5) and the governed latency (S10), with the PRDV4 weights, entry thresholds
  and critical overrides. CVaR (S3), liquidity (S6), feature drift (S7) and margin utilization (S9: no paper wallet model,
  no D1 margin facts, NAV never substituted) have no reading, so SS-0 is never proven; no persistence and no state
  between decisions are claimed. Its per-state actions are recorded as obligations: entry refusals are enforced by the
  refusal itself, a reduced allocation is refused through SCALE-1, and every position, order or engine action (stop
  tightening, TWAP reduction or exit, cancellation, flattening, engine disable) is BLOCKED_UNREPRESENTABLE, never
  executed;
- entry gate rule set v7 (on top of v6) reads SYSTEM-STATE on that bound (FAIL above SS-0, otherwise BLOCKED) and appends
  HZ-STOP (PASSes only under a policy v2), HZ-LIMITS (NT-R04's single-position measurement against the stricter INTRADAY
  8%; the total-exposure and concurrency limits cannot bind first on the single-instrument portfolio; the 20 trades per
  day has no defined reading, so it never passes) and SCALE-1 (FAILs on a kill-switch lower bound of KS-1 or more, a
  latency above twice the tier budget or a proven state above SS-0; the §1.6 health, §1.7, §1.11, §1.15, §1.17, §1.26
  and §1.28 multipliers have no reading, so it never passes). Day seal v8 and lineage evidence v8 bind the system-state
  evidence; every v1-v7 artifact and rule sets v1-v6 stay byte-identical;
- admission effect: none. Every S1 entry is still refused, first by NT-D01 on the accepted worlds and by NT-R01 after a
  Data PASS. HZ-STOP is the only new PASS-capable check. The §1.27 turnover reading, the §1.12 M2 depth-sizing and
  §1.11 M2 readings, NT-R03, the CVaR, liquidity and drift methodologies, the paper wallet and margin model, BOOT-1 and the
  EHS, the KS-1..KS-3 and system-state position mechanics, M1, D1, rights and C1-C9 stay open, and
  REAL_PAPER_EXECUTION stays BLOCKED. Every value in the tests is synthetic.

Approved sizing chain (`S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1`, recorded 2026-11-07):

- it constructs the human-approved doctrine adopted by PR #433 (D9, D15 and A9'; approved companion §4.1-§4.7 and §5):
  `governed_paper_allocation_envelope.py` (ALLOCATION_ENVELOPE_V1: eligibility, top-five selection, share vector, BOOST,
  the exact KKT projection and ENVELOPE_FIT), `governed_paper_ctr_qualification.py` (the CTR_SOURCE_QUALIFICATION_V1
  consumer: qualification, revocation, capture, coverage and the 5 bps depth cap) and `governed_paper_sizing_chain.py`
  (each entry's decision-time readings and the schedule v5 fill-time bounds). Every pending item (A_max, T_max, W_INC,
  item 1.7, HD-07, items 5.1-5.2, FCD-13, X-H1, X-M1-C) stays unread, and a design approval is not production permission;
- the one engine's schedule v5 (the information-time schedule v4 with exposure envelopes and depth caps as exact
  rationals) refuses an exposure-increasing fill outside every proven envelope or strictly above its fraction of the
  publication-visible candidate equity, and one against a book and side without a proven cap or at or above it. The
  refusal is whole, never a resize, and no reduction or protective close reads the bounds;
- entry gate rule set v8 (on top of v7) inserts ENVELOPE-FIT before SCALE-1, reads SCALE-1 under A9' (every v7 FAIL first,
  then any other multiplier proven below 1 or an ENVELOPE_FIT FAIL; a PASS needs every multiplier and the Kelly fit
  proven, which nothing proves) and appends CTR-DEPTH. Day seal v9 and lineage evidence v9 bind the sizing evidence and
  the CTR source: one qualification per lineage, revocations append-only and effective inside their day, and a capture
  complete through each seal, never rewritten or backfilled. Every v1-v8 artifact, schedules v2-v4 and rule sets v1-v7
  stay byte-identical;
- admission effect: none. No EHS, Sharpe_30d, activation proof or edge state machine is produced, so every allocation is
  BLOCKED and the governed path proves no envelope; the production CTR table admits no qualification, so no depth cap is
  proven. Every S1 entry is still refused, first by NT-D01 on the accepted worlds, and an entry that passed every
  decision-time check would still be refused at its fill. REAL_PAPER_EXECUTION stays BLOCKED. Every value,
  qualification and capture in the tests is synthetic.

Protective obligation ledger v2 (`S1_PROTECTIVE_OBLIGATION_LEDGER_V2_ENGINE_CONSTRUCTION_V1`, recorded 2026-11-10):

- it constructs the approved PR-B doctrine (approved companion `s1_approved_doctrine_adoption_v1.md` §0.4 and
  §6.1-§6.7): `governed_paper_protective_ledger.py` derives, and never accepts, one digest-chained ledger per open
  position from one engine re-run, the proven kill-switch ladder (KS3_CLOSE), the §1.29 system-state lower bounds
  (SS3_CLOSE) and IR-2 integrity trigger proofs (KS4_FLATTEN, SS4_FLATTEN). Each position's schedule is anchored once by
  its first obligation and never re-anchored or resized; its events are append-only and each identity is a content
  identity, so the ledger's prefix before `E_k` is replay-stable. Discharge needs a verified zero position;
- the pending methods stay undefined and unread: TARGET(t) (HC-11c), the impact measure (HC-11f), participation (HD-04)
  and the operator raise channel (HC-05d). A nonurgent KS3 or SS3 obligation therefore opens, keeps its deadline (the
  trigger + 30 minutes, the INTRADAY trigger + 15 minutes), records CAP_UNPROVEN, refuses every entry and records
  `UNFULFILLED_PROTECTIVE_OBLIGATION_V1` with its first failing link, but no nonurgent child is ever derived;
- an integrity trigger counts only when an independent verifier re-derives it from raw sealed inputs against an anchor
  that the active approval table admits and that was approved before the trigger. An executor's self-report never
  proves one, and the production table admits no anchor. A proven trigger halts every exposure increase from its
  instant. While every proof declares a complete threat scope that excludes the archive's own book source (IR-4), it
  also opens a flatten window whose demand is the whole remaining position (IR-5);
- the one engine's schedule v6 (schedule v5 with the exposure halt and the flatten windows) refuses every
  exposure-increasing intent and fill at or after the halt. Inside a flatten window with a DEC-1 protective window in
  force, it sends at most one engine-native close-only child through the one fill model. A v1 STOP or MAX_HOLD obligation
  keeps precedence, a governed refusal resumes at the next window and a book rejection retries at least 30 s later. A
  child without a book stays in flight across the replay's end (outcome v4), and no child ever reverses a position;
- entry gate rule set v9 (on top of v8) appends PROTECTIVE-LEDGER, which FAILs while a v2 obligation is open or a halt is
  proven and PASSes otherwise. Day seal v10 and lineage evidence v10 bind the ledger evidence, its prefix before `E_k`
  and `E_k+1` (X1 for the ledger), the integrity proof digests (append-only, each known inside the day that adds it), the
  pending child and the count of open obligations. Every v1-v9 artifact, schedules v2-v5, outcomes v2-v3 and rule sets
  v1-v8 stay byte-identical;
- admission effect: none. The production integrity table admits no anchor, so production has no halt and no flatten
  window. World G's integrated lineage never holds a position, so no KS3 or SS3 obligation opens there. Every S1 entry is
  still refused, first by NT-D01 on the accepted worlds. The end-to-end flatten of an open position runs only under
  test-only permissive entry and sizing tables. Of the KS-4 action (cancel all open orders, disable all engines) only the
  halt is represented: it refuses every exposure-increasing intent and fill, an entry in flight included, and no other
  order is cancelled. REAL_PAPER_EXECUTION stays BLOCKED. Every value, anchor and proof in the tests is synthetic.

## 13. S1 Kelly class completion — doctrine adoption (recorded 2026-11-16)

Contract `S1_KELLY_CLASS_COMPLETION_DOCTRINE_ADOPTION_V1` adopts the human-approved RECORD A
(`S1_KELLY_CLASS_COMPLETION_DECISION_V3`), effective only through its own adoption merge
(`docs/crypto_core/s1_kelly_class_completion_amendment_v1.md` section 0.1):

- adopted doctrine: A1 in PRDV4 §0.3 and §1.21, and `KELLY_CLASS_COMPLETION_WINDOW_V1`, which replaces the companion's
  §8.2. Under an ACTIVE PAPER_INCUBATION_V1 record the Kelly reading stays covered until the edge's known closed trades
  include a win and a loss, and never after that. The solvency condition `1 + rho_t * R_j > 0`, at the candidate's
  actual FCD-01 stop-risk fraction, is checked from the first known trade. KD-0: Kelly quantities are in FCD-01 risk
  units, `rho_t <= min(f, 0.04)` at the decision and at the exposure-increasing fill, and the fixed unit is never
  resized;
- approved for construction only, not implemented: KD-1..KD-13 as written in RECORD A (companion items 5.1 and 5.2).
  The exact variant of the relayed delta D-A1 to KD-9 is pending a human decision, so the Kelly fit of KD-9 is not
  construction-ready;
- unchanged: every rule set, schedule, seal and module. No incubation record can exist (items 1.4–1.7 pending) and no
  FCD-01 risk evidence exists, so the Kelly reading stays BLOCKED and every S1 entry is still refused.
  REAL_PAPER_EXECUTION stays BLOCKED;
- not claimed: ordinary admission, Kelly survival, Stage-4 eligibility or credit, readiness, profitability or edge;
- pending: the remaining lifecycle risks of the amendment's section 7, and RECORD B with HZB-1. No advisory proposal or
  value is adopted.

## 14. S1 native risk measurement — doctrine adoption (recorded 2026-11-17)

Contract `S1_NATIVE_RISK_MEASUREMENT_DOCTRINE_ADOPTION_V1` adopts the human-approved RECORD B
(`S1_NATIVE_RISK_MEASUREMENT_METHOD_DECISION_V3`) with its approved deltas D-B1, D-B2 and D-B3, effective only through
its own adoption merge (`docs/crypto_core/s1_native_risk_measurement_doctrine_adoption_v1.md` section 0.1):

- adopted doctrine: the horizon CVaR reading HZB-1 in PRDV4 §1.27. A horizon's §1.18 CVaR99 limit is its Risk Budget
  share of the daily budget of 5% of NAV, so 2% of NAV for INTRADAY; that is arithmetic on existing doctrine, not a new
  parameter;
- approved for construction only, not implemented: FCD-01 (NT_R03_OPEN_RISK_AT_STOP_V1); FCD-02
  (CVAR99_WEIGHTED_HS_DAILY_V2 with CVAR99_MC_V1, MC-8a, MC-10 and the D-B3 seed); the STRESS-LIQ method LS-A; FCD-03
  (LIQ_COMPOSITE_OBS_V3 with the D-B1 as-of tips and the D-B2 exactness rule); FCD-10 (NT_X03_AND_OB_SPREAD_V3 with the
  D-B1 as-of baseline); FCD-08 (HZ_TURNOVER_INTRADAY_V1); and the values V1-V4, which reach production only through a
  separately approved risk-policy digest;
- unchanged: every rule set, schedule, seal, module, policy artifact and approval table. NT-R03, NT-R05, NT-M01 and
  NT-X03 stay BLOCKED, HZ-LIMITS never passes, T8, S3 and S6 stay unmeasured, and the appended §1.18 and §7.2 checks do
  not exist yet, so every S1 entry is still refused. REAL_PAPER_EXECUTION stays BLOCKED;
- not claimed: a CVaR, liquidity, spread or turnover measurement, a qualified source, risk-policy production approval,
  readiness, Stage-4 eligibility or credit, profitability or edge;
- pending: FCD-17 (K_max, external ADV) and H^(e), so EDGE-CVAR and MARGINAL-CVAR stay BLOCKED; the D-B2 depth
  definition for an instrument whose depth-50 does not cover the band; the advisory items D-B4 and D-B5;
  MONITORING_CADENCE; M1, D1, C1-C9 and DEC-1; and RECORD A's D-A1. No advisory proposal or value is adopted.

## 15. S1 native risk measurement — construction (recorded 2026-11-17)

Contract `S1_NATIVE_RISK_MEASUREMENT_CONSTRUCTION_V1` constructs the RECORD B methods approved in §14 inside the existing
governed paper substrate: no new risk engine, admission system, policy artifact or approval-table entry.

- `governed_paper_risk_measurement.py` derives, and never accepts, the risk evidence of one evaluation. Its inputs are a
  risk policy that fixes every RECORD B constant (V1 = 172,800 s, V2 = 600 s, V3 = V4 = 300 s; the builder takes only the
  policy id, the instrument, the MARK source and the bar interval), the policy's approval, its daily MARK archive, the
  re-proven dataset and the engine re-run. FCD-02 reads the C-1 spans of 253 consecutive closes visible within V1, the
  exact lambda-weighted ES of C-4..C-7 and, below 50 tail scenarios, MC-8a `max(ES, CVaR_MC)` over the 10,000 D-B3-seeded
  paths, in exact fractions. FCD-03 reads one L-2 observation per 300 s grid instant: the D-B1 as-of tip, the D-B2 depth
  only when the minimum is attained on an exact side (else UNKNOWN), and arrivals only through one contiguous declared
  trade run, known at the latest visibility of its proving chain. LIQ needs exactly 8,640 baseline members, and NT-M01
  and T8 follow from it. FCD-10 gives NT-X03 and OB-SPREAD, FCD-08 the turnover reading T-1..T-6, and FCD-01 the open
  risk R-1..R-8 at the armed R-1 stop;
- the one engine's schedule v7 is schedule v6 with fill-time CVaR bounds: one per C-1 readable span, with the exact unit
  CVaR99* of each side. It refuses an exposure-increasing fill whole, never resized, when its FCD-01 open risk at the
  armed stop exceeds 4% of equity (R-5), when its CVaR99* would reach 5% of equity (C-10), or when no stop is armed or no
  span is readable;
- entry gate rule set v10 (on top of v9) reads NT-R03, NT-R05, NT-M01, NT-X03 and HZ-LIMITS (T-5) on the risk evidence.
  It consumes the kill-switch ladder v2 (T8) and the system state v2 (S3, S6), and appends HZ-CVAR (HZB-1), EDGE-CVAR,
  MARGINAL-CVAR, STRESS-HV, STRESS-CORR, STRESS-LIQ (LS-A on the engine's own fill model) and OB-SPREAD. Day seal v11
  and lineage evidence v11 bind the risk policy, approval and archive, the risk evidence, and its prefix before `E_k` and
  `E_k+1` (X1 for the risk evidence). A lineage keeps one policy and one approval; its archive is known at each seal and
  is never rewritten or backfilled. Every v1-v10 artifact, schedules v2-v6, outcomes v2-v4, ladder v1, system state v1
  and rule sets v1-v9 stay byte-identical;
- engineering readings of this construction, to be confirmed by the independent audit (not doctrine): C-12, C-15 and
  C-17 use the holdings and NAV of C-9; the LS-A exit cost is the stressed fill's slippage from the mid plus its taker
  fee; an order in flight counts toward T-3; an entry that does not start from flat leaves NT-R03 BLOCKED; a malformed
  trade record blocks every L-2 window proven at or after its visibility, and an event-time regression invalidates the
  whole trade series;
- admission effect: none. The production risk table admits no policy, and even a listed policy would need an
  M1-qualified archive, which no archive is. In production every risk reading is therefore BLOCKED, the schedule carries
  no CVaR bound (C-10 refuses every entry fill), and T8, S3 and S6 stay unmeasured. World G, sealed under the TEST-ONLY
  table, still refuses every entry, first by NT-D01. REAL_PAPER_EXECUTION stays BLOCKED. Every policy, approval, archive
  and reading in the tests is synthetic;
- pending, so BLOCKED or UNKNOWN: FCD-17 (K_max, external ADV) and H^(e), so EDGE-CVAR and MARGINAL-CVAR stay BLOCKED;
  the D-B2 alternative depth definition; D-B4 and D-B5; MONITORING_CADENCE, so nothing is measured between decisions;
  FCD-05, FCD-13, FCD-14 and HD-07; M1, D1, C1-C9 and DEC-1, so the §1.18 de-risk duty stays unrepresentable; RECORD A's
  D-A1; risk-policy production approval; incubation and the 100-trade Kelly bootstrap; and Stage-4.

## 16. S1 Kelly D-A1 — doctrine adoption (recorded 2026-11-19)

Contract `S1_KELLY_DA1_DOCTRINE_ADOPTION_V1` adopts the human decision `S1_KELLY_DA1_DECISION_V1` of 2026-11-19,
effective only through its own adoption merge (`docs/crypto_core/s1_kelly_da1_doctrine_adoption_v1.md` section 0.1):

- approved for construction only (Tier III), not implemented: D-A1 Alternative 1 as KD-9 of RECORD A, in the
  decision's exact wording (adoption document section 2.1). The candidate's FCD-01 `rho_t` times `max(1, Lbar)`, with
  `Lbar` the mean of `abs(R_j)` over the KD-1 window's losses, must not exceed `f_cap` at the decision (R-4) and at the
  exposure-increasing fill (R-5); otherwise FAIL, with no resize, and missing or invalid evidence stays BLOCKED.
  Alternative 2 is not selected. KD-9 is a conservative fit constraint, not a quarter-Kelly identity for every outcome
  distribution;
- unchanged: KD-0 risk units, FCD-01, KD-1..KD-8, KD-10..KD-13, PRDV4 (generic multi-edge Kelly included), RECORD B,
  the companion and the RECORD A amendment, byte for byte; every rule set, schedule, seal, module, policy artifact and
  approval table. The Kelly reading stays BLOCKED (no FCD-01 evidence in production, no incubation record, the KD-7
  bootstrap at 100 trades) and SCALE-1 keeps the Kelly fit unproven, so every S1 entry is still refused.
  REAL_PAPER_EXECUTION stays BLOCKED;
- not claimed: Kelly survival, ordinary admission, Stage-4 eligibility or credit, readiness, profitability or edge;
- pending: the construction of RECORD A's methodology with this KD-9 (a separately authorized implementation contract
  with its own protected audit); the 100-trade Kelly bootstrap; HC-16a, HC-16c and HC-16d; incubation (companion items
  1.4–1.8); RECORD B's pending items; M1, D1, risk-policy production approval, C1-C9 and DEC-1; and Stage-4.

## 17. S1 Kelly defined reading — construction (recorded 2026-11-19)

Contract `S1_KELLY_DEFINED_READING_CONSTRUCTION_V1` constructs RECORD A's KD-1..KD-13 with the KD-9 adopted in §16
inside the existing governed paper substrate. It is an implementation candidate: its protected independent audit is
pending, and it adds no policy artifact, approval-table entry or admission path.

- one exact arithmetic, `historical_execution_kelly_fit`, serves the engine and the evidence. It reads the KD-1 window
  (latest 100 known closed trades), the KD-4 EWMA (19/20)^j with j = 0 the newest, KD-5..KD-8, the adopted KD-9
  `rho * max(1, Lbar) <= f_cap`, the A1.3 solvency domain on every known outcome, and the KD-10 product over the latest
  60, compared as one exact rational and never rendered. f* <= 0, a KD-9 excess, a ruinous outcome and a product <= 1
  FAIL. An undefined window, n_w = 100 (the undecided bootstrap), an unproven R_j or rho, and a closed trade whose
  outcome is not yet known BLOCK. A proven FAIL dominates BLOCKED;
- the one engine's schedule v8 is schedule v7 with the Kelly fit at every exposure-increasing fill: its own R-5 risk over
  its candidate equity, on the run's closed trades known at its decision instant. A refusal is whole, never a resize.
  Exits, reductions and protective close-only fills never reach it. Each closed trade carries its exact net PnL, its
  opening fill's R-5 risk and its knowledge instant (the close, or its last settlement's final-rate visibility), in
  memory only; outcomes stay v4;
- `governed_paper_kelly_reading.py` derives the Kelly evidence of one evaluation and never accepts it. Every closed
  trade's net PnL, knowledge instant and KD-10a risk (opening fill, its protection's stop, the fill-instant mark, the
  policy's taker fee and slippage floor) is recomputed from the sealed records and must equal the engine's exact value.
  Each entry decision is read at its exact FCD-01 R-4 fraction, the one NT-R03 renders. Values are recorded at scale 18
  (ROUND_HALF_EVEN), and an unrepresentable value BLOCKS;
- entry gate rule set v11 (on top of v10) reads SCALE-1's Kelly-fit term (§1.28) in place: PASS proves it one, FAIL is a
  proven reduction that refuses the entry, and BLOCKED leaves it unproven. Every other A9′ term is unchanged. Day seal
  v12 and lineage evidence v12 bind the Kelly evidence and its run-independent prefix before `E_k` and `E_k+1` (X1). A
  Kelly lineage starts at day 0 or never, and only on a risk lineage. Every v1-v11 artifact, schedules v2-v7, outcomes
  v2-v4 and rule sets v1-v10 stay byte-identical;
- admission effect: none. KD-13 never covers, because no PAPER_INCUBATION_V1 record is ACTIVE, so under schedule v8 the
  first entry's empty window refuses it and no trade can open. The production risk table admits no policy, so every
  reading is BLOCKED and C-10 refuses every entry fill first. World G, sealed under the TEST-ONLY table, still refuses
  every entry. REAL_PAPER_EXECUTION stays BLOCKED. Every trade, policy and reading in the tests is synthetic;
- pending: the KD-7 100-trade bootstrap (n_w = 100 stays BLOCKED); HC-16a, HC-16c and HC-16d; incubation (companion
  items 1.4–1.8); FCD-17 and H^(e); M1; D1; risk-policy production approval; C1-C9; DEC-1; and Stage-4.

## 18. S1 paper incubation — doctrine adoption candidate (decision of 2026-11-21)

The [S1 paper incubation adoption record](s1_paper_incubation_doctrine_adoption_v1.md) gives the forward-only
disposition of companion items 1.4–1.8 under human decision packet r1. Its adoption conditions govern when the
methodology takes effect. RECORD A supplies the U5 class-completion boundary. Section 17 describes the existing
executable behavior. Separate policy artifacts, individual record approval and product construction are still
required. REAL_PAPER_EXECUTION and Stage-4 remain blocked.

## 19. S1 incubation authority registry — doctrine adoption candidate (decision of 2026-11-22)

The [S1 incubation authority registry adoption record](s1_incubation_authority_registry_doctrine_adoption_v1.md) records
human decision `HD-INC-AUTH-1` revision `r2`. It names one versioned registry as the positive authority index for
`PAPER_INCUBATION_RECORD_V1`. A row, digest or label never proves an approver, a complete revocation view or
currentness on its own. Without qualified per-decision currentness, revocation-completeness and temporal provenance
bases, production `ACTIVE` stays unreachable and every incubation entry refuses. Its adoption conditions govern when it
takes effect. The registry, the policy artifact, every record approval and product construction
(`S1_PAPER_INCUBATION_RECORD_V1_CONSTRUCTION`) remain separate. REAL_PAPER_EXECUTION and Stage-4 remain blocked.

## 20. S1 unified temporal incubation authority — construction candidate (2026-11-24)

`S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1` constructs the methodology of sections 18 and 19 from accepted main. It is
a root-cause escape of the rejected incubation candidate. It is not a repair of that candidate, and it inherits three
blocker identities: `INCUBATION_FUTURE_APPROVAL_REWRITES_PAST`,
`INCUBATION_KNOWN_SIGNAL_BLOCK_DELAYED_UNTIL_EFFECTIVE_TIME` and `INCUBATION_ACTIVE_WITH_EMPTY_FILL_WINDOW`. Pending
protected independent audit, exact-head CI and human merge authorization:

- `governed_paper_incubation_authority.py` derives ONE point-in-time authority per lineage-edge key. It uses half-open
  intervals. Each row and basis is knowledge only from its own publication. The base segments are `[S, X)` intersected
  with the A3, A4, A5 and A6 basis unions, each clipped to its publication. They are cut at the first known end signal,
  termination or graduation. A decision is ACTIVE when its instant lies in a base segment and fewer than 21 attempts
  came before it. An incubation-basis fill is permitted only inside a fill segment: the same base segments, cut at the
  21st attempt (O4);
- an end signal blocks at its publication. Only an admitted end row with a terminal cause is final: `REVOKED`, or
  `TERMINATED` for `VALIDATION_NOT_CURRENT`. A generic `ADVERSE_SIGNAL` blocks but keeps the record in HOLD, because it
  proves no terminal cause. Every final event is dated no earlier than the first approval's publication `P_A`, so an
  end row is final at `max(P, E, P_A)`. A retroactive or second approval terminates the record. U5 graduates at the
  first known win and loss, but never before `max(P_A, S)`. U1-U4 have no producer, so a record selecting them never
  graduates and never yields an exception;
- the record's static validation identities are the lineage's own: the EF-5 sealed preregistration, the EF-7 v2 PASS
  decision and the trial-count chain head. They are re-derived from the verified genesis authority's EF-7 decision
  through the accepted public serializers and verifiers. A record naming other identities is TERMINATED. A lineage
  without that proof refuses every record. The attempt ledger names each admitted decision once, in strictly
  increasing sequence at its reading's own instant, and a replayed or reordered identity is refused before counting;
- the engine's schedule v9 is schedule v8 plus three declared fields: the incubation decisions, the fill segments and U5
  coverage. A fill outside a fill segment is refused, and so is a fill whose post-fill exposure exceeds `W_INC = 0.08` of
  candidate equity. KD-13 admits a Kelly reading BLOCKED only by `KELLY_RATIO_UNDEFINED` for such an intent. Entry gate
  rule set v12 reads each decision on the authority with the attempts before it. Day seal v13 and lineage evidence v13
  bind the policy, rows, bases, evidence and attempt count. They also bind the knowledge-stable prefix before `E_k` and
  `E_k+1` (X1). Every v1-v12 artifact, schedules v2-v8 and rule sets v1-v11 stay byte-identical;
- admission effect: none. The production table admits no row, basis, policy or C2 horizon. SCALE-1's other terms are
  never proven. World G's 30-day horizon refuses every 91-day record. REAL_PAPER_EXECUTION and Stage-4 remain blocked.
  Every record, row and basis in the tests is synthetic.

## 21. S1 own-history measurement — doctrine adoption candidate (decision of 2026-11-25)

The [S1 own-history measurement adoption record](s1_own_history_measurement_doctrine_adoption_v1.md) records human
decision `S1_OWN_HISTORY_MEASUREMENT_METHOD_DECISION_V1` (D1–D7). It selects the measurement methodology of FCD-13
`EHS_V1` and FCD-14 `PAPER_EXECUTION_QUALITY_V1` with HC-13a..c and HC-14a..b: the edge's own daily NAV returns for
Sharpe_30d and Sharpe_90d, zero variance BLOCKED, the signal coefficient of variation, the PRDV4 edge health score and
state machine replayed in event time, and the equal-weighted fill rate of the latest 10 and 20 governed-paper orders.
Its adoption conditions govern when it takes effect. The section 20 construction merged as `main` `56218b20`. Its
statement that U1–U4 have no producer is unchanged. The signal population, temporal completeness, state-machine start
and quarantine, the order submission boundary, the drawdown input and the hit-rate trade population remain pending
human decisions. Every producer, policy artifact, record approval and product construction remains separate. No entry
is admitted by this record. REAL_PAPER_EXECUTION and Stage-4 remain blocked.

## 22. S1 own-history residual methodology — doctrine adoption candidate (decision of 2026-11-26)

The [S1 own-history residual adoption record](s1_own_history_residual_doctrine_adoption_v1.md) records human decision
`S1_OWN_HISTORY_RESIDUAL_METHOD_DECISION_V1` (P-1 to P-6). It resolves the six items that section 21 left pending: the
exact signed mean of `passive_funding_carry.v1` over every scheduled evaluation as the signal population; one
knowledge-time order over the engine's unchanged equal-instant phases, with proven completeness; the state machine's
start, recovery and quarantine, beside an independent EF-8; a logical simulated-submission boundary inside the one
engine for the fill rate; the edge's own NAV high-water mark from genesis for the drawdown; and closed excursions for
the hit rate. Its adoption conditions govern when it takes effect. D1–D7 and every independent gate are unchanged.
Every producer (C-1 to C-7), source qualification, provenance basis, policy artifact, record approval and product
construction remains separate. The representation of an irrational edge health score or Sharpe reading at a rational
allocation consumer remains a pending human decision. No entry is admitted by this record. REAL_PAPER_EXECUTION and
Stage-4 remain blocked.

## 23. S1 protective nonurgent methods — doctrine adoption candidate (decision of 2026-11-30)

The [S1 protective nonurgent method adoption record](s1_protective_nonurgent_method_doctrine_adoption_v1.md) records
human decision `S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1` revision r1, relayed by the controller. It resolves
companion items 4.4 and 4.5 as methodology for the S1 nonurgent v2 protective path (record sections 2 and 3). HC-11c:
one cumulative position-level target on the immutable schedule anchor, ANCHOR_Q0 times the elapsed share, at most 1, of
the interval from the anchor to the earliest open nonurgent deadline, with demand equal to that target less the
verified attributed close-only fills, and no fixed grid or minimum spacing. HC-11f: the impact of each verified nonzero
child fill against its authenticated decision mid; strictly above 1% it blocks nonurgent child derivation for 300
seconds of injected time after the fill. Whether the instant exactly 300 seconds after the fill lies inside the block
remains a pending human decision (PE-1). Its adoption conditions govern when it takes effect. The section 12 ledger
construction is unchanged and reads neither method. HD-04, DEC-1, HC-05d, HC-11a, HC-11b, HC-11e, C1–C9 and every
source qualification remain pending, so no nonurgent protective child is derived. No entry is admitted by this record.
REAL_PAPER_EXECUTION and Stage-4 remain blocked.

## 24. S1 participation method and impact-pause end — doctrine adoption candidate (decision of 2026-12-01)

The [S1 HD-04 and PE-1 method adoption record](s1_hd04_pe1_method_doctrine_adoption_v1.md) records human decision
`S1_HD04_PE1_METHOD_DECISION_V1` revision r1, given directly in the executing session. It resolves companion item 4.3
and the pause end instant that section 23 left pending, as methodology for the S1 INTRADAY nonurgent v2 protective path
(record sections 2 and 3). HD-04: participation arithmetic in one exact instrument-native quantity unit; an ADV frozen
at the schedule anchor as the mean of 30 complete, final UTC days of verified trades of the exact venue and instrument;
the KS-3 cap of the rate r(t) times ADV times the elapsed share of a day; the separate §1.14 and §7.8 cap of r(t) times
the complete verified market volume since the anchor, applicable only when the anchor quantity exceeds one twentieth of
ADV; r(t) of 1/50, or 1/100 in CRISIS or an unknown liquidity regime; and one shared consumption of verified v2 child
fills against every applicable cap. PE-1: the impact block covers [t_f, t_f + 300 s), so exactly 300 seconds after the
fill it has expired, which by itself authorizes no child. Its adoption conditions govern when it takes effect. The
section 12 ledger construction is unchanged and reads none of these methods. No source is qualified and no policy
artifact holds the 30-day window; DEC-1, HC-05d, HC-11a, HC-11b, HC-11e, C1–C9 and every source qualification remain
pending, so no nonurgent protective child is derived. No entry is admitted by this record. REAL_PAPER_EXECUTION and
Stage-4 remain blocked.

## 25. S1 unified protective doctrine — doctrine adoption candidate (recorded 2026-12-17)

The [S1 unified protective doctrine adoption record](s1_unified_protective_doctrine_adoption_v2.md) adopts three human
decisions, each at revision r1, as methodology for open S1 INTRADAY / Family B positions:
`S1_TRAILING_STOP_METHOD_DECISION_V1` (DEC-9 and HC-11a), `S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1` (HC-11b) and
`S1_PROTECTIVE_EXIT_METHOD_DECISION_V1` (HC-11e). Its rules are written independently; the decision records are
identified by digest and traced item by item.

- Stop: the ATR distance shrinks to 4/5 of itself at 8 and again at 16 hours after the opening fill. The stop trails the
  best eligible mark at the tightest of the 1.5%, time-decay, KS and SS widths, only ever tightens, and triggers at
  equality.
- Reduction: KS-2 demands half of the anchored position at once, SS-2 the same half over 30 minutes; the larger target
  binds, not the sum. When KS-3 or SS-3 joins later, full closure runs from a second fixed reference on the same
  schedule and shares the participation already consumed.
- Exit: every protective exit is a simulated close-only taker instruction on the one engine. Obligation, attempt, fill
  and discharge stay separate, and only a verified zero position discharges.

The record's section 0.1 governs when it takes effect. Nothing is built: the accepted engine, stop policy and ledger are
unchanged, and the KS-1, KS-2, SS-1 and SS-2 position actions and FB-STOP-TIGHTENING stay blocked. HC-05d, DEC-1, the
participation, depth and CTR sources, INTRADAY splitting above 1% of ADV, venue-native cancellation, the successor's
causal order and verifier, C1–C9 and every production approval remain open. No entry is admitted by this record.
REAL_PAPER_EXECUTION and Stage-4 remain blocked.

## 26. S1 unified protective doctrine amendment A1 (MB-1, MB-2) — doctrine adoption candidate (recorded 2026-12-23)

Amendment A1 of the [S1 unified protective doctrine adoption record](s1_unified_protective_doctrine_adoption_v2.md)
adopts the human decision `S1_UNIFIED_PROTECTIVE_MB1_MB2_METHODOLOGY_DECISION_V1` as methodology, in place in that
record:

- MB-1: a proven `KS4_FLATTEN` or `SS4_FLATTEN` attempt asks for the whole remaining position. Neither the strict
  request bound of 2% of depth within 5 bps nor its CTR reading cuts that request. Whether it is admitted to the fill
  model at all still depends on every other gate, the splitting gate of MB-2 included. The authenticated book, the
  spread limit and the fill model's depth cap still bound what fills, and a partial fill leaves the obligation open.
  STOP, MAX_HOLD, KS-2, SS-2, KS-3 and SS-3 keep every limit they had.
- MB-2: the INTRADAY splitting test of PRDV4 §1.27 compares the immutable parent quantity of each reference, Q0 or
  Q_full, with that reference's frozen HD-04 ADV, strictly above ADV / 100 and once per reference. P-B applies only
  above ADV / 20, so every P-B case also meets the splitting gate. While no compliant splitting construction exists, or
  while the test is unproven, no nonurgent child is derived for such a parent and no proven `KS4_FLATTEN` or
  `SS4_FLATTEN` attempt is admitted to the fill model: its whole remaining position stays demanded and the obligation
  open. IR-5 exempts that class from pacing, participation and the impact pause, not from splitting. The P-B figures,
  HD-04 HP-16 among them, are conditional arithmetic.

The record's section 0.4 governs when A1 takes effect. Nothing is built: the accepted engine, stop policy and ledger are
unchanged. Section 25 stays true of its date; A1 restates its open item on INTRADAY splitting, which stays open. HC-05d,
DEC-1, the participation, depth and CTR sources, a compliant splitting construction, venue-native cancellation, the
successor's causal order and verifier, C1–C9 and every production approval remain open. No entry is admitted by this
record. REAL_PAPER_EXECUTION and Stage-4 remain blocked.

## 27. S1 unified protective doctrine amendment A2 (EX-9, EX-10) — doctrine adoption candidate (recorded 2026-12-27)

Amendment A2 of the [S1 unified protective doctrine adoption record](s1_unified_protective_doctrine_adoption_v2.md)
adopts the human decision `S1_PROTECTIVE_EX9_EX10_METHOD_DECISION_V1`, revision r1, with the human's clarification of
2026-12-27, as methodology, in place in that record. It settles two points that A1 had left with the construction:

- EX-9, which exits the strict request bound of 2% of depth within 5 bps and its CTR reading gate. They gate every KS-2,
  SS-2, KS-3 and SS-3 child, at decision and again at execution; equality fails, a missing reading refuses, and a
  refused request is not resized. They do not gate a STOP, trailing or not, or a MAX_HOLD, which keep asking for the
  whole remaining position. PRDV4 §1.12 Mechanism 2 now holds a scoped exception for that request, for paper simulation
  only; entries stay under §7.2 as written. Nor do they gate a proven `KS4_FLATTEN` or `SS4_FLATTEN`, as A1 already
  said. The fill model's depth cap bounds what fills in every class.
- EX-10, which reason a deadline missed behind the INTRADAY splitting gate records in a successor:
  `ENGINE_UNREPRESENTABLE` where the gate is proven to apply and no compliant splitting construction is proven,
  `CAP_UNPROVEN` where the gate itself is unproven. The accepted reasons keep their order. Each record shows the gate's
  result and keeps every other proven cause, a participation cap or a size bound that binds included. This holds for a
  missed SS-2, KS-3 or SS-3 deadline while a proven `KS4_FLATTEN` or `SS4_FLATTEN` is open as well, because the
  exemption of that class is its own. The record admits, fills and discharges nothing; the obligation and its demand
  stay open. The gate also binds the execution of a nonurgent child that is in flight when a reference starts: unless
  that gate is proven not to apply, as at equality, or a proven compliant construction answers it, the child is refused
  there. A fill that came before the start stands.

The record's section 0.5 governs when A2 takes effect, its exception in PRDV4 included. Nothing is built: the accepted
engine, stop policy and ledger, the ledger's reasons and their order included, are unchanged. No splitting method is
adopted, and whether the splitting duty reaches STOP or MAX_HOLD stays undecided. Sections 25 and 26 stay true of their
dates. As long as no CTR source is qualified, no KS-2, SS-2, KS-3 or SS-3 child passes the strict bound. HC-05d, DEC-1,
the participation, depth and CTR sources, a compliant splitting construction, venue-native cancellation, the successor's
causal order and verifier, C1–C9 and every production approval remain open. No entry is admitted by this record.
REAL_PAPER_EXECUTION and Stage-4 remain blocked.

## 28. S1 unified protective lifecycle — construction candidate (2026-12-29)

`S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1` builds the doctrine of sections 25 to 27 from accepted main, on the one paper
engine. The [construction record](s1_unified_protective_construction_v1.md) holds the module chain, the order within one
nanosecond, the missed-deadline record, the open items, and the coverage of all 103 requirements and of WC-1 to WC-95.
Repaired once (2026-12-30) after its first independent audit; pending a second one, exact-head CI and human merge
authorization:

- position-management policy v3 states every adopted number, and the engine's schedule v11 runs it: the trailing stop with
  its state factors, the KS-2 and SS-2 reductions, the KS-3 and SS-3 closures, and the proven KS-4 and SS-4 flatten, with
  one position schedule and at most one attempt in flight;
- `governed_paper_protective_plan.py` proves the evaluation's DEC-1 authority with its revocations, and derives the
  facts that schedule declares from the run's own kill-switch ladder, system-state readings, integrity proofs, CTR
  source and market-volume source. `governed_paper_market_volume.py` reads the frozen ADV and the complete market volume
  of HD-04 from one qualified source;
- `governed_paper_protective_lifecycle_ledger.py` (ledger rule v4) takes no protective window but that of the proven
  authority, rebuilds every step with arithmetic of its own, and records each missed deadline with every cause that was
  true of it. Entry rule set v14 reads that ledger; day seal v15 and lineage evidence v15 bind it. Every earlier policy,
  schedule, outcome, rule set and seal keeps its bytes;
- admission effect: none. The production tables for market volume, CTR and integrity proofs are empty, four methods of
  policy v3 await human approval, no compliant splitting construction exists, and cancelling orders and disabling engines
  at a halt are recorded as not represented. REAL_PAPER_EXECUTION and Stage-4 remain blocked. Every record, proof and
  approval in the tests is synthetic.

## 29. S1 own history — construction candidate (2026-12-31)

`S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1` builds the items C-1 to C-7 that the two own-history doctrines leave to a
construction, on the one paper engine. The [construction record](s1_own_history_construction_v1.md) holds the module
chain, the coordinate and knowledge of every fact, the one causal fixed point, the open gates, and the coverage of every
decision, reading and acceptance row. It was repaired once after its first independent audit. Pending the re-audit,
exact-head CI and human merge authorization:

- the engine's schedule v12 runs exactly as v11 and also reports every submitted order and every change of the exact
  equity. `governed_paper_own_history.py` derives from them the NAV path, both Sharpe ratios, signal stability, hit rate,
  drawdown, edge health score, fill rates and the instants at which U1 to U4 are complete, with a public verifier that
  rebuilds every field from the re-run; `governed_paper_edge_state.py` runs the PRDV4 §1.6 states over them;
- `governed_paper_own_history_source.py` holds what a replay cannot prove by itself: the qualified source, its coverage,
  its revocation and the release of a quarantine;
- a drawdown breach needs two NAVs that an admitted source verifies, the fill rate of 20 orders names its class OPTIMAL,
  DEGRADED, IMPAIRED or HALTED, and a sealed prefix holds no amount whose final rate was published after it;
- incubation evidence v3 measures U1 to U4 and ends each exception for good once its history is complete. Rule set v15
  reads the own history in NT-E01, NT-E02, NT-E04, NT-X02, FB-ACTIVATION, ENVELOPE-FIT and two terms of SCALE-1. The
  allocation gives one proven member the exact weight 0.40, and an exposure limit that is half of it unless a DECAY_ALERT
  is proven absent. Day seal v16 and lineage evidence v16 bind the source, the evidence and its prefixes. Every earlier
  schedule, outcome, evidence, rule set and seal keeps its bytes;
- admission effect: none. No source, release or statement of exchange health is approved in production, the weights of
  two or more members stay blocked (R-1), and R-2, R-3, E-1 to E-3 and G-1 stay open. REAL_PAPER_EXECUTION and Stage-4
  remain blocked. Every source, approval, release and statement of exchange health in the tests is synthetic.

## 30. S1 source to EF-6, segment-global conformance — doctrine adoption candidate (recorded 2027-01-02)

`S1_AUTHENTICATED_SOURCE_TO_EF6_PROVENANCE_SEGMENT_GLOBAL_V1` decides how a later construction proves that an EF-6
out-of-sample result came from authenticated captures and that no capture of its chain would have changed it. The
[doctrine record](s1_source_ef6_global_conformance_doctrine_adoption_v1.md) holds the list of everything a segment
reads, requirements SG-1 to SG-14, the acceptance cases and the limits. It replaces no accepted text. Pending the
protected independent audit, exact-head CI and human merge authorization:

- today EF-6 binds the dataset digest of each segment, but not its ingress or capture, and never asks whether another
  capture of the same chain holds a record the segment should have read;
- each segment is run again over everything the chain's captures know, with the same builders, bounds, parameters and
  policy. All selected records and booked results of the whole segment must be identical, the mark read by an order that
  the risk check refused included;
- evaluations, books and marks wait for the receipt of a record. A funding settlement is booked when it falls due, as
  the accepted engine does, also when it is received later or after the end;
- the verdict is `CONFORMANT`, `NOT_CONFORMANT` or `UNPROVEN`, and only for the whole segment. Neither a note about one
  order nor its time limits decide it, because a later order can read what an earlier one could not. The chain is linked
  only if every segment of every window and registered variant is `CONFORMANT`;
- ingress to EF-7 v2 keep their versions, bytes and meaning. The chain evidence is a separate artifact, an EF-7 v3 that
  carries it is opt-in, and the five readers of EF-7 v2 refuse v3. Position-managed runs are not supported;
- admission effect: none. The seven source gates stay open, a linked chain still waits for external facts, and every
  observation behind the record is synthetic. REAL_PAPER_EXECUTION and Stage-4 remain blocked. Nothing is built.
