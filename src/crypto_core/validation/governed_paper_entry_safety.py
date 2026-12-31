"""Governed paper entry safety (S1_PAPER_ENTRY_SAFETY_CLOSURE_V1): the PRDV4 §1.21 NO-TRADE and §1.9 Family B gate.

Design authority: ``docs/PRDV4_MULTI_MARKET_CRYPTO.md`` §1.21 (explicit NO-TRADE conditions) and §1.9 (funding edge
safety), applied to the governed paper path of ``docs/crypto_core/multi_sleeve_risk_governance_design.md`` section 7.
Paper-only, deterministic, point-in-time and fail-closed. It creates no order and proves no venue fact.

Entry. A decision of the authenticated decision run whose resulting direction is LONG or SHORT can produce an intent
that increases the magnitude of the position; every such decision is evaluated here at its own decision instant ``t``.
A decision whose resulting direction is FLAT can only exit or hold, so it is never an entry. The day seal lists the
decision sequences this gate refuses in the engine's admission schedule, and the engine refuses their entries only: an
exit or a reduction of an open position is never refused by this gate.

Evaluation. The 26 NO-TRADE ids that PRDV4 §1.21 enumerates (its heading declares 23; every enumerated id is evaluated
and none is dropped), in the published order Data → Risk → Regime → Edge → Execution → Temporal, then the seven §1.9
Family B gates. Every check is exactly one of:

* ``PASS`` or ``FAIL``: the published rule evaluated on inputs derived here at ``t``, with the observed value and the
  threshold recorded;
* ``BLOCKED_ON_MISSING_INPUT``: a required measurement the selected path does not produce, never read as a pass;
* ``BLOCKED_PROTECTION_UNREPRESENTABLE``: a mandatory §1.9 position-management protection the selected path cannot
  represent, so no entry may rely on it;
* ``PROVEN_NOT_APPLICABLE``: the rule cannot apply on the selected path, for the exact reason recorded.

The first check, in that order, that is neither ``PASS`` nor ``PROVEN_NOT_APPLICABLE`` refuses the entry with its id,
reason, observed value, threshold, instrument and PIT instant. There is no override.

Derived inputs (none is supplied by a caller): the latest order-book update visible at ``t`` and the marks visible at
``t`` and at ``t − 4h`` under the economics engine's own rules (``historical_execution_visible_observations``), the
genesis instant G, the governed simulation latency and its tier, the RG-2 envelope's declared sleeves and markets, the
EF-8 invalidation instant and the registered profile of the run. The rules evaluated on them:

* NT-D02: the age ``t − event_time`` of the latest visible book update FAILs when strictly above 10 s;
* NT-E02: an EF-8 DISABLED or QUARANTINE successor effective at or before ``t`` FAILs. Otherwise the check is BLOCKED:
  the PRDV4 edge state machine (§1.6, §1.22) is driven by the edge health score, which is not produced, and an ACTIVE
  EF-8 receipt is not that state machine;
* NT-M04: PROVEN_NOT_APPLICABLE when the paper portfolio (the RG-2 envelope) declares exactly one sleeve, the genesis
  sleeve, whose admitted universe the genesis proves to be the one genesis instrument: a single instrument has no
  pairwise correlation. Market caps are budget bounds, never positions. Otherwise BLOCKED;
* NT-X01: the governed simulated latency ``latency_ns``, the only latency of the paper path, FAILs when strictly above
  five times the §1.16 tier budget (tier T1, Funding (B): 100 ms);
* NT-T01: FAILs while ``t`` lies in the first five minutes after the paper engine start G;
* FB-ANTITREND: ``r_4h = m(t) / m(t − 4h) − 1`` over the engine's visible marks; a SHORT entry FAILs when
  ``r_4h > +2%`` and a LONG entry when ``r_4h < −2%``. The §1.9 override needs the composite microstructure signal
  (§1.2) and the cascade state (§1.3); neither is produced, so an anti-trend block is never overridden.

Every other check is BLOCKED with the missing measurement or protection named. Family B applies to the registered
``passive_funding_carry.v1``: it enters SHORT on a positive and LONG on a negative trailing mean of final funding
rates, the §1.1 Family B funding mean-reversion entry. Any other profile leaves every Family B check BLOCKED.

Protective position management (``PROTECTIVE_POSITION_LIFECYCLE_V1``, rule set v2). Rule set v1 above holds for every
evaluation without a protective context. When the day seal supplies one, the three §1.9 position-management gates are
evaluated against it, and the 26 NO-TRADE ids and the other four gates are unchanged. The context holds the verified
position-management policy the economics applies, its authenticated OHLC archive and the DEC-1 protective window:

* FB-MAX-HOLD PASSes when the protective window covers ``[t, t + 24 h + 2 x max_execution_delay_ns]``, the nominal
  horizon of the first protective attempt. The engine then enforces the close-only obligation itself; an unfilled
  obligation stays an auditable breach and never a successful protection. Otherwise the gate is
  BLOCKED_PROTECTION_UNREPRESENTABLE;
* FB-STOP PASSes when, in addition, the DEC-7 ATR_4h reading at ``t`` is available. The engine reads the same ATR for
  the entry it admits. An unavailable reading is BLOCKED_ON_MISSING_INPUT with its reason, among them a positive ATR
  below half a scale-18 unit (``atr_rounds_to_zero``): an available reading always renders positive, and that
  rendering is the observed value;
* FB-STOP-TIGHTENING stays BLOCKED_PROTECTION_UNREPRESENTABLE: its exact reading (DEC-9) needs a human approval no one
  has given, whether or not the policy executes the proposed reading.

Native portfolio measurement (``S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1``, rule set v3). Rule sets v1 and v2 hold for
every evaluation without a governed portfolio. When the day seal also supplies the replayed economics and the schedule
under evaluation, the one engine DERIVES the decision portfolio of that schedule
(``simulate_historical_execution_governed_paper_decision_portfolio``, information-time schedule v4 only): the paper
portfolio as known at each decision instant, before its admission. Under that schedule every admission, at a decision
and at a fill alike, reads the publication-visible equity: a funding settlement whose final rate is not yet visible
reaches no admission, position or snapshot before its publication. The NAV is the engine's own equity over the
economics policy's ``initial_equity``; no C5 or other C1-C9 approval is claimed or implied. Each snapshot also carries
the decision's candidate: the position its intent targets if admitted and filled in full. Three NO-TRADE ids are
evaluated on it, and only while the paper portfolio is exactly the genesis sleeve (otherwise BLOCKED):

* NT-R02 (daily loss limit): ``(NAV(t) − NAV(d)) / NAV(d)`` with ``d`` the UTC midnight that starts the decision's day
  and ``NAV(d)`` the engine's valuation at ``d`` (the initial one when the run starts exactly then). It FAILs when
  strictly below −2%; equality passes. The day-start NAV is never substituted: a partial first day, a decision exactly
  at the boundary or a non-positive day-start NAV is BLOCKED, and so is an unavailable NAV (an open position without
  a fresh visible mark, or an amount outside the numeric policy's representation domain);
* NT-R03 (open risk cap): PRDV4 defines no position-risk measure. The CURRENT open risk is measured only while there is
  no position and no order in flight, where it is exactly zero; an open position or an order in flight is BLOCKED. A
  candidate that increases the magnitude of the position is a PROSPECTIVE entry whose position risk has no approved
  measure, so it is BLOCKED (``prospective_entry_position_risk_measure_undefined``), with the current zero recorded as
  observed: a zero present risk never approves a new position's risk;
* NT-R04 (position concentration): on an available positive NAV, the current share ``|q| x mark(t) / NAV(t)`` FAILs when
  strictly above 25%. A candidate that increases the magnitude of the position FAILs when its own share at the decision
  instant, ``|candidate| x mark(t) / (NAV(t) − its taker fee at mark(t))``, is strictly above 25% (equality passes), and
  is BLOCKED without that projection. The projection is the decision-time reading only: the later fill executes at an
  unknown book, and the engine refuses there every exposure-increasing fill whose exact post-fill share of the
  publication-visible equity is strictly above 25% (``governed_paper_position_concentration_exceeded_at_fill``), so no
  admitted entry ever holds more than 25% of NAV at its fill.

The admissions are sequential: an entry is evaluated on the portfolio that the admitted entries before it produced. The
day seal finds the one schedule whose refusals are its own (``governed_paper_entry_safety_sequential_refusals``):
starting from every entry refused, each round re-derives the decision portfolio under the previous refusals. Because a
decision's portfolio depends only on the admissions before it, round k is exact for the first k entries, so the
fixed point exists, is unique and is reached in at most one round more than there are entries. Every other check is
unchanged, and a refusal never reaches an exit.

Native market-data integrity (``S1_MARKET_DATA_INTEGRITY_NATIVE_MEASUREMENT_CLOSURE_V1``, rule set v4). Rule sets v1-v3
hold for every evaluation without market data. When the day seal opts in, on top of the governed portfolio of rule set
v3, NT-D01, NT-D03, NT-D04 and NT-D05 are measured on the archive at ``t``
(``governed_paper_entry_safety_market_data``). The series are the registered LAST_TRADE and INDEX_PRICE series of
the genesis data contract, each the one final, immutable series of its key covering the instrument, read under PIT
visibility (available and final at or before ``t``, by native event time then native id). A public dataset can bypass
their only producer (``authenticated_pit_ingress``). So each series is selected (key and instrument coverage) and
judged on the dataset's own EF-3 manifest, reconstructed from its source-manifest binding and re-verified by the public
EF-3 verifier with its digest recomputed. Every registry 1.0 field that producer implements (source, event,
availability and finality times, price semantics, no sequence policy, finality policy, final-only, immutable) must hold
with its exact type, or the series is BLOCKED as unsupported. A dataset label never stands in for those semantics.

The kline feed is the protective context's OHLC archive only when its source DECLARES the ``exchange_kline`` origin,
last-trade bars and the 1-minute interval: trade-derived bars, an undeclared origin or any other source is never an
exchange kline feed. A
series the data contract does not declare is BLOCKED with that reason and never substituted (no mark, mid or book stands
in for a trade or an index). The thresholds are PRDV4 §1.21's, and equality passes:

* NT-D01 (feed gap), over the span from the open ``w`` of the latest completed UTC 5-minute window to ``t``: the
  largest observed gap of the trade stream, between consecutive visible trades from the latest one at or before ``w``
  and from the newest one to ``t`` (by native event time), FAILs strictly above 60 s; the largest gap of the 1-minute
  exchange klines, between consecutive visible bars from the latest one closing at or before ``w`` and from the newest
  close to ``t``, FAILs strictly above 5 minutes. A PASS needs both feeds observed back to ``w`` and the trade stream
  proven continuous there: one contiguous run of its DECLARED ``contiguous_trade_id.v1`` profile. Without the profile no
  continuity is claimed (BLOCKED), a native gap inside the span is BLOCKED, and a recent trade never repairs an
  unobserved span start;
* NT-D03 (trade/book timestamp divergence): ``|e_trade - e_book|`` between the latest visible trade and the latest
  visible L2 update (NT-D02's), both by native event time, FAILs strictly above 5 s. Receipt times only decide
  visibility and are never compared;
* NT-D04 (price vs index): the price is the latest visible trade's price (the versioned reading of "price"; never the
  mark or the mid) and ``|price - index| / index`` against the latest visible index FAILs strictly above 2%. Both must be
  current: the trade within NT-D01's 60 s trade-stream bound, the index inside the UTC second of its DECLARED
  ``index_one_per_utc_second.v1`` profile, where no later value can exist yet. No index freshness bound is invented: an
  index without that profile, or whose second has elapsed, is BLOCKED. The profile is re-proven on the index records
  visible at ``t``, as its producer enforces it. A stream that mixes declared and undeclared records is BLOCKED, and so
  are two distinct publications (native event time and value) in one declared second, whatever their values or order:
  no preferred value is ever chosen. An identical replay is one publication;
* NT-D05 (volume anomaly): the base-asset traded quantity of the latest completed UTC 5-minute window against the mean
  of the 8640 completed windows before it (30 days), the target excluded. Every window must be proven covered: one
  contiguous run of the declared trade profile from a visible trade strictly before the first window to one at or
  after the target window's end, so no unseen trade can lie inside and no unknown interval is read as zero volume. The
  mean must be strictly positive; the target FAILs strictly below 5% of it.

These facts read the archive alone and never the admission schedule, so the sequential admission is unchanged. A
declared capture profile is documented, never qualified (M1): a PASS proves software construction on the supplied
archive, never real market continuity, source rights or venue facts.

Proven kill-switch escalation (``S1_KILL_SWITCH_PROVEN_ESCALATION_CLOSURE_V1``, rule set v5). Rule sets v1-v4 hold for
every evaluation without it. When the day seal opts in, on top of rule set v4, the evaluation derives the proven
lower-bound PRDV4 §1.19 ladder of its own governed re-run (``governed_paper_kill_switch``). The ladder reads:
* the decision portfolio, the governed outcome and the exact values behind them, from the ONE engine re-run under the
  schedule under evaluation (the same re-run whose snapshots rule set v3 reads, never a supplied artifact);
* the archive's final funding series;
* the governed latency;
* the genesis envelope.
A reading there is a trigger proven TRUE; every other trigger is unproven, never FALSE. A decision at ``t`` reads the
ladder at its own DECISION phase: after the funding settlements and protective events of that nanosecond, before its
fills.

* NT-R01 (kill-switch active) FAILs exactly when the proven lower bound of the level at ``t`` is at least KS-2: two
  distinct standard triggers proven at ``t`` itself, or a KS-3 proven at or before ``t`` (absorbing without a governed
  recovery approval), with the triggers that prove it. Otherwise it is BLOCKED with that lower bound and every trigger
  neither proven TRUE at ``t`` nor proven not applicable. It never passes: an unmeasured trigger (no CVaR, liquidity,
  venue-health, BTC-identity, critical-feed, system-integrity or margin reading exists) may be active, so neither KS-0
  nor KS-1 is ever proven, and a KS-1 entry would also need the §1.19 KS-1 actions, which nothing represents;
* NT-T02 (post-kill-switch cool-down) stays BLOCKED: a cool-down state is exact only over a complete trigger history,
  and this one is not, so no absence of a cool-down is ever claimed.

The ladder at ``t`` reads only the portfolio the admissions before ``t`` produced, never a later phase of ``t``. So the
sequential admission of rule set v3 stays the unique causal fixed point, and a refusal still reaches an entry only,
never an exit or a protective close-only action. The evidence binds the ladder; every v1-v4 payload is unchanged.

Family B regime, trend and activation (``S1_FAMILY_B_REGIME_TREND_ACTIVATION_GATE_CLOSURE_V1``, rule set v6). Rule
sets v1-v5 hold for every evaluation without it. When the day seal opts in, on top of rule set v5, the evaluation derives
the frozen regime evidence of its horizon (``governed_paper_regime_state``). It comes from the regime policy, its
approval, the policy's MARK bar archive and the dataset's ORDER_BOOK series, never from a supplied regime state, and it
follows methodology S1_COMPLETE_ENTRY_METHODOLOGY_DECISION_V1 r2 (CL1-1..CL1-13 and CL2-1..CL2-7). A decision at ``t``
reads the evaluation whose knowledge instant ``g_m + 300 s`` is the latest at or before ``t``.

* FB-TREND, FB-REGIME and FB-REGIME-COOLDOWN are measured on that evaluation and its frozen history. FB-REGIME passes only
  when PRICE_CRISIS_V1 proves the absence of a price CRISIS, RANGE or HIGH_VOL is both the label and the confirmed
  state, and the whole 649-evaluation proof window is definite.
* NT-M03 fails on a pending price transition and is otherwise BLOCKED, because the funding, leverage and liquidity
  dimensions are not produced.
* Three Family B checks are appended after FB-STOP-TIGHTENING:
  - FB-ACTIVATION (PRDV4 §1.5 row B). It never passes: no paper fill-rate or exchange-health proof exists.
  - FB-REGIME-CELL (the §1.17 cell permission). It never passes: leverage and liquidity are not produced.
  - SYSTEM-STATE (§1.29 SS-0 for the T1 Family B). It is always BLOCKED.
* Only an approval the active table admits is used. The production table admits none, so in production every regime
  check is BLOCKED; tests alone install a test-only table for TEST_ONLY_SYNTHETIC approvals.

Every v1-v5 check outcome, payload and digest is unchanged, and a refusal still reaches an entry only.

Integrated risk and system safety (``S1_INTEGRATED_RISK_AND_SYSTEM_SAFETY_CLOSURE_V1``, rule set v7). Rule sets v1-v6 hold
for every evaluation without it. When the day seal opts in, on top of rule set v6, every fact below is derived from the
decision's own observation (``governed_paper_entry_safety_system_state_reading``), never supplied, and follows the
human-approved structural interpretations CL2-7, CL2-9, CL2-10 and CL2-11 of S1_COMPLETE_ENTRY_METHODOLOGY_DECISION_V1 r2:

* SYSTEM-STATE reads the PRDV4 §1.29 proven LOWER BOUND of the system state (``governed_paper_system_state``): from the
  kill-switch level and drawdown proofs, the decision's own NT-D and NT-X outcomes and the governed latency, with CVaR,
  liquidity, feature drift and margin utilization unmeasured. Family B is a T1 edge, so a proven state above SS-0 FAILs;
  otherwise the check is BLOCKED, because SS-0 needs an upper bound of every signal and is never proven;
* HZ-STOP (CL2-10) PASSes when the protective policy is a policy v2, whose engine applies the PRDV4 §1.27/§8.3 INTRADAY
  initial stop (1.5% from the opening fill price) beside the §1.9 ATR stop with the nearer binding, the protective window
  covers the horizon and the DEC-7 ATR_4h reading at ``t`` exists. A v1 policy is BLOCKED_PROTECTION_UNREPRESENTABLE;
* HZ-LIMITS (CL2-9) applies the §1.27 INTRADAY limits on NT-R04's own single-position measurement: the current share, then
  an entry candidate's share, FAILs strictly above 8% (the stricter of 8% and NT-R04's 25% binds). On the
  single-instrument paper portfolio the total exposure is that one position and at most one position is open, so the 40%
  and 8-position limits never bind first. The 20 trades per day has no defined reading, so the check never passes;
* SCALE-1 (CL2-11, fail-closed) refuses an entry whose allocation is proven reduced: a kill-switch lower bound of KS-1 or
  more (§9.2), a governed latency strictly above twice the tier budget (§1.16) or a proven state above SS-0 (§1.29). The
  §1.6 health, §1.7, §1.11, §1.15, §1.17, §1.26 and §1.28 multipliers have no reading, so it never passes.

The four checks read only the decision's own facts, so the sequential admission is unchanged, and every v1-v6 check
outcome, payload and digest stays byte-identical. Every S1 entry is still refused, first by NT-D01 on the accepted worlds
and by NT-R01 after a Data PASS.

Approved sizing chain (``S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1``, rule set v8). Rule sets v1-v7 hold for every
evaluation without it. When the day seal opts in, on top of rule set v7, the evaluation derives the sizing evidence of
its horizon (``governed_paper_sizing_chain``) from the genesis envelope, the run, the archive, the schedule v5 under
evaluation, the same engine re-run whose snapshots and exact NAVs rule set v3 reads, and the verified CTR source context
(none in production). It follows the human-approved doctrine D9, D15, A9' and items 2.1-2.3 and 3.1-3.2 of the approved
companion (§4.1-§4.7 and §5); every pending item (A_max, T_max, W_INC, item 1.7, HD-07, items 5.1-5.2, FCD-13, X-H1,
X-M1-C) stays unread.

* ENVELOPE-FIT (§4.6), inserted before SCALE-1: the genesis sleeve's eligibility and weight at ``t`` against the usage
  ``abs(q_pre) x mark(t) + u x L_k`` and the exact publication-visible NAV. No EHS, Sharpe_30d, activation proof or edge
  state machine is produced, so every allocation is BLOCKED: the check FAILs only on a usage above 40% of the NAV and is
  otherwise BLOCKED. No incubation basis exists, so it is never ``COLD_START_EXCEPTED``;
* SCALE-1 under A9' (§4.7): every rule set v7 FAIL, with its reason, first; then FAIL on any other multiplier proven below
  1 or an ENVELOPE_FIT FAIL; PASS only on an ENVELOPE_FIT PASS with every state-triggered multiplier proven 1 and the
  Kelly fit proven, which no reading here can prove; BLOCKED otherwise, naming every unproven term;
* CTR-DEPTH (§5, appended): FAILs on an order quantity at or above 2% of the exact visible depth within 5 bps on its
  side, PASSes only below 2% of the CTR-adjusted depth with a qualified, covered CTR reading, and is otherwise BLOCKED.
  The production approval table admits no qualification, so it never passes there.

The schedule v5 carries the fill-time bounds the engine enforces at every exposure-increasing fill: the exposure
envelopes (none while every allocation is BLOCKED) and the depth caps (none without a qualified source), so an entry
whose decision-time checks passed would still be refused at its fill unless both bounds are proven there. The bounds and
readings are facts of the inputs and of each decision's own snapshot, so the sequential admission keeps its unique fixed
point, and every v1-v7 check outcome, payload and digest stays byte-identical. Every S1 entry is still refused.

Protective obligation ledger v2 (``S1_PROTECTIVE_OBLIGATION_LEDGER_V2_ENGINE_CONSTRUCTION_V1``, rule set v9). Rule sets
v1-v8 hold for every evaluation without it. When the day seal opts in, on top of rule set v8, the evaluation derives the
v2 ledger of its horizon (``governed_paper_protective_ledger``) from the same engine re-run under schedule v6, its
kill-switch ladder, the §1.29 readings of its entries and the IR-2 integrity proofs the context carries (none in
production), and appends PROTECTIVE-LEDGER: it FAILs while any v2 obligation is open after the instant's child
derivation (approved companion §6.1 and §6.6 step 5: entries are refused while any obligation is open) and from the
earliest proven integrity trigger on (PRDV4 §1.19 KS-4 and §1.29 HALT: every engine disabled, so no new entry), and
otherwise PASSes. A system-state reading never reads the ledger, so the readings are derived first and the ledger after
them; the ledger at a decision reads only the re-run, the ladder and the readings up to that instant, so the sequential
admission keeps its unique fixed point. Every v1-v8 check outcome, payload and digest stays byte-identical, and every S1
entry is still refused.

Native risk measurement (``S1_NATIVE_RISK_MEASUREMENT_CONSTRUCTION_V1``, rule set v10). Rule sets v1-v9 hold for every
evaluation without it. When the day seal opts in, on top of rule set v9, the evaluation derives the RECORD B risk evidence
of its horizon (``governed_paper_risk_measurement``) from the risk policy, its approval, its MARK archive, the dataset and
the same engine re-run under schedule v7, and reads it in place and appended:

* NT-R03 (FCD-01 R-4, R-6, R-7), NT-R05 (FCD-02 C-9), NT-M01 (FCD-03 L-6) and NT-X03 (FCD-10 X-4) read the decision's
  RECORD B reading; HZ-LIMITS passes only when both 8% shares hold and the T-4 turnover reading (FCD-08) passes (T-5);
* NT-R01 reads the ladder v2 (T8 under L-7), and SYSTEM-STATE and SCALE-1 the system state v2 (S3 under C-11, S6 under
  L-8);
* HZ-CVAR (HZB-1: 2% of NAV for INTRADAY), EDGE-CVAR and MARGINAL-CVAR (BLOCKED: FCD-17 and H^(e) are pending),
  STRESS-HV, STRESS-CORR (not applicable on one instrument), STRESS-LIQ (LS-A) and OB-SPREAD (§7.2) are appended after
  PROTECTIVE-LEDGER.

The schedule v7 must carry exactly the CVaR bounds the context implies: the engine refuses at every exposure-increasing
fill a post-fill R-5 open risk above 4% or C-10 CVaR99* at or above 5%, whole and never resized, and refuses a fill
without a proven stop or bound. Only an approval the active risk table admits is used, and the production table admits
none: in production every RECORD B reading is BLOCKED and the schedule v7 declares no bound, so every exposure-increasing
fill is refused too. Every v1-v9 check outcome, payload and digest stays byte-identical, and every S1 entry is still
refused.

Kelly reading (``S1_KELLY_DEFINED_READING_CONSTRUCTION_V1``, rule set v11). Rule sets v1-v10 hold for every evaluation
without it. When the day seal opts in, on top of rule set v10, the evaluation derives the Kelly evidence of its horizon
(``governed_paper_kelly_reading``): RECORD A's KD-1..KD-13 with the KD-9 fit of the human decision
``S1_KELLY_DA1_DECISION_V1``, read on the closed trades of the same engine re-run under schedule v8 (each re-proven against
the sealed records) at every entry's exact FCD-01 R-4 stop-risk fraction (the one NT-R03 renders). SCALE-1 under A9'
reads it in place of its Kelly-fit term: a PASS proves the term, a FAIL is a proven reduction that refuses the fixed unit
(never a resize), and a BLOCKED reading leaves the term unproven. Every other multiplier and ENVELOPE_FIT stay binding,
so SCALE-1 still never passes. The schedule v8 refuses at every exposure-increasing fill an R-5 Kelly reading that is not
PASS, whole. No incubation record exists, so no reading is covered: every lineage starts with no known trade, every reading
is BLOCKED (``KELLY_RATIO_UNDEFINED``) and every S1 entry is still refused. Every v1-v10 check outcome, payload and
digest stays byte-identical.

Unified temporal incubation authority (``S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1``, rule set v12). Rule sets v1-v11
hold for every evaluation without it. When the day seal opts in, on top of rule set v11, the evaluation derives the ONE
point-in-time incubation authority of the lineage-edge key (``governed_paper_incubation_authority``) from the incubation
context known at its horizon, the authenticated genesis and the Kelly evidence's known trades, and evaluates the entries
in decision order: each decision reads the state at its own instant from knowledge at that instant and the attempts
admitted before it (r1, HD-INC-AUTH-1 r2).

* SCALE-1's Kelly-fit term is ``COLD_START_EXCEPTED`` exactly when the decision's state is ACTIVE, the record selects U5,
  class completion is not yet known and the Kelly reading is BLOCKED by ``KELLY_RATIO_UNDEFINED`` alone (KD-13). SCALE-1
  is ``COLD_START_EXCEPTED`` only when every other term is proven 1 and ENVELOPE_FIT passes; a proven reduction still
  FAILs first. No producer of the U1-U4 readings or of the INCUBATION_MEMBER eligibility (the activation and edge-health
  legs) exists, so no other check is ever excepted;
* a decision with every check PASS, PROVEN_NOT_APPLICABLE or ``COLD_START_EXCEPTED`` and at least one exception is
  permitted on the PAPER_INCUBATION basis only while its state is ACTIVE; it is one attempt at its decision instant. A
  ``COLD_START_EXCEPTED`` status outside an ACTIVE state never admits;
* the evidence binds the incubation evidence: the authority, every reading and the attempt ledger. The schedule v9 the
  day seal settles carries exactly its incubation decisions, fill segments and U5 coverage.

Every v1-v11 check outcome, payload and digest stays byte-identical. Every S1 entry is still refused: the production table
admits no row, basis, policy or C2 horizon, and SCALE-1's other terms are never proven.

Protective lifecycle (``S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1``, rule set v14; no rule set v13 exists on the accepted line).
Rule sets v1-v12 hold for every evaluation without it. When the day seal opts in, on top of rule set v12 and under a
position-management policy v3, the evaluation derives the lifecycle ledger of its horizon
(``governed_paper_protective_lifecycle_ledger``) in place of the v2 ledger: from the same engine re-run under schedule v11,
its kill-switch ladder, the system-state readings of its entries, the DEC-1 authority, the integrity proofs, the CTR source
and the market-volume source. PROTECTIVE-LEDGER then reads that ledger: it FAILs while an obligation of the position schedule
is open (a reduction, a full closure or an integrity flatten) and from the earliest proven integrity trigger on. The
protective window of the evaluation and that of its schedule must both be the window of the proven authority
(``GovernedPaperProtectiveAuthorityProof``); any other one, and one without a proof, is refused.

The evaluation is conditioned on the plan the schedule declares exactly as it is on the refusals the schedule declares: the
ledger states whether that plan is the one this evaluation's own ladder and readings imply, and the day seal settles both.
FB-STOP-TIGHTENING stays BLOCKED: the engine applies the milestones under a policy v3, and no human approved that policy.
A policy v3 without this rule set, and this rule set with another policy, are refused. Every v1-v12 check outcome, payload
and digest stays byte-identical, and every S1 entry is still refused.

Own history (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``, rule set v15). Rule sets v1-v14 hold for every evaluation without it.
When the day seal opts in, on top of rule set v14 and under schedule v12, the evaluation derives the own history of its
lineage (``governed_paper_own_history``) from the same replay, the qualified source and the EF-8 receipts, and reads it where
the earlier rule sets name a missing producer:

* NT-E01 and NT-E04 compare the edge health score with 0.30 and 0.50, exactly. NT-E04 can FAIL only while the genesis sleeve
  is the whole portfolio: the score of another sleeve is unknown;
* NT-E02 reads the edge state behind the EF-8 check: DISABLED and QUARANTINE FAIL, an established and enabled state PASSes;
* NT-X02 reads the fill rate of the last 10 orders. SYSTEM-STATE counts its FAIL as the proven condition it is;
* FB-ACTIVATION composes the volatility, liquidity, spread and modelled-latency columns of the regime evidence, the fill rate
  of the last 20 orders with its exact class (OPTIMAL, DEGRADED, IMPAIRED or HALTED once it is defined) and the exchange
  health (X-H1), which production leaves unproven;
* SCALE-1 reads its edge-health term (a score of at least 0.70) and its DE-WEIGHT term (no DECAY_ALERT), and ENVELOPE-FIT the
  decided allocation of ``governed_paper_sizing_chain``, whose limit is half the weight unless a DECAY_ALERT is proven absent;
* the incubation authority measures U1 to U4 on the same evidence (evidence v3). A check that only missing own history of
  covered classes leaves open is ``COLD_START_EXCEPTED`` under an ACTIVE record. A proven FAIL never is.

Every such reading is a fact of what precedes its decision in the replay, so the settled schedule stays unique. What nothing
qualified produces (X-H1 and the calibration, margin, crowding, capacity and leverage terms) keeps its BLOCKED outcome: every
S1 entry in production is still refused. Every v1-v14 check outcome, payload and digest stays byte-identical.

The evidence is digest-bound and paper-only. It proves no venue fact, edge, profitability, readiness or Stage-4
completion. Exact arithmetic, no float, no ``decimal`` context, and no IO, clock, randomness, network or environment.
"""

from __future__ import annotations

import bisect
from collections.abc import Callable, Sequence
from dataclasses import dataclass, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction

from crypto_core.data.requirements import DataRequirementKey
from crypto_core.validation.authenticated_pit_ingress import (
    INDEX_PRICE_VALUE_NAME,
    INDEX_UTC_SECOND_SLOT_VALUE_NAME,
    TRADE_PRICE_VALUE_NAME,
    TRADE_QUANTITY_VALUE_NAME,
    TRADE_RUN_FIRST_ID_VALUE_NAME,
    NativeIndexPublicationProfile,
    NativeTradeContinuityProfile,
)
from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    EdgeEvidenceStatus,
    EdgeGateVerdict,
    edge_authority_binding_snapshot,
    edge_canonical_json,
    edge_is_hex64,
    edge_payload_digest,
    edge_sha256_text,
)
from crypto_core.validation.edge_kill_quarantine_decision import EdgeKillQuarantineDecision
from crypto_core.validation.edge_source_packet_evidence import (
    EdgeSourceSeriesRecord,
    edge_source_packet_evidence_from_payload,
    edge_source_packet_evidence_payload_is_well_formed,
    verify_edge_source_packet_evidence,
)
from crypto_core.validation.governed_paper_allocation_envelope import (
    GovernedPaperAllocationError,
    GovernedPaperEnvelopeFitStatus,
)
from crypto_core.validation.governed_paper_ctr_qualification import GovernedPaperCtrDepthStatus, GovernedPaperCtrError
from crypto_core.validation.governed_paper_edge_activation import (
    GovernedPaperEdgeActivationError,
    GovernedPaperEdgeActivationLeg,
    GovernedPaperEdgeActivationLegName,
    GovernedPaperEdgeActivationStatus,
    compose_governed_paper_edge_activation,
    governed_paper_exchange_health_leg,
    governed_paper_fill_rate_activation_leg,
    governed_paper_regime_activation_leg,
)
from crypto_core.validation.governed_paper_execution_authority import GovernedPaperGenesisAuthority
from crypto_core.validation.governed_paper_incubation_authority import (
    GOVERNED_PAPER_INCUBATION_CONTRACT_ID,
    GOVERNED_PAPER_INCUBATION_DECISION_IDS,
    GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA,
    GovernedPaperIncubationAuthority,
    GovernedPaperIncubationContext,
    GovernedPaperIncubationCoverage,
    GovernedPaperIncubationError,
    GovernedPaperIncubationEvidence,
    GovernedPaperIncubationLineage,
    GovernedPaperIncubationReading,
    GovernedPaperIncubationState,
    build_governed_paper_incubation_evidence,
    build_governed_paper_incubation_reading,
    derive_governed_paper_incubation_authority,
    governed_paper_incubation_admitted_basis,
    governed_paper_incubation_evidence_to_dict,
    governed_paper_incubation_lineage,
    governed_paper_incubation_reading_digest,
)
from crypto_core.validation.governed_paper_kelly_reading import (
    GOVERNED_PAPER_KELLY_CONTRACT_ID,
    GOVERNED_PAPER_KELLY_COVERAGE,
    GOVERNED_PAPER_KELLY_DECISION_IDS,
    GOVERNED_PAPER_KELLY_PENDING_ITEMS,
    GOVERNED_PAPER_KELLY_RULE_DIGEST,
    GovernedPaperKellyError,
    GovernedPaperKellyEvidence,
    GovernedPaperKellyReading,
    GovernedPaperKellyStatus,
    derive_governed_paper_kelly_evidence,
    governed_paper_kelly_reading_digest,
)
from crypto_core.validation.governed_paper_kill_switch import (
    GOVERNED_PAPER_KILL_SWITCH_DECISION_PHASE,
    GOVERNED_PAPER_KILL_SWITCH_RULE_DIGEST,
    GOVERNED_PAPER_KILL_SWITCH_RULE_ID,
    GOVERNED_PAPER_KILL_SWITCH_TIER_LATENCY_BUDGET_NS,
    GOVERNED_PAPER_KILL_SWITCH_TRIGGER_IDS,
    GovernedPaperKillSwitchError,
    GovernedPaperKillSwitchLadder,
    derive_governed_paper_kill_switch_ladder,
    derive_governed_paper_kill_switch_risk_ladder,
    governed_paper_kill_switch_level_at,
    governed_paper_kill_switch_proven_at,
    governed_paper_kill_switch_unmeasured,
    governed_paper_kill_switch_unproven_at,
)
from crypto_core.validation.governed_paper_own_history import (
    GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID,
    GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA,
    GovernedPaperOwnHistoryCheckName,
    GovernedPaperOwnHistoryCheckStatus,
    GovernedPaperOwnHistoryError,
    GovernedPaperOwnHistoryEvidence,
    GovernedPaperOwnHistoryReading,
    GovernedPaperOwnHistoryTrigger,
    derive_governed_paper_own_history,
)
from crypto_core.validation.governed_paper_own_history_source import (
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistorySourceError,
    governed_paper_own_history_lineage,
)
from crypto_core.validation.governed_paper_protective_ledger import (
    GOVERNED_PAPER_PROTECTIVE_LEDGER_CONTRACT_ID,
    GOVERNED_PAPER_PROTECTIVE_LEDGER_RULE_DIGEST,
    GOVERNED_PAPER_PROTECTIVE_LEDGER_RULE_ID,
    GovernedPaperProtectiveLedgerContext,
    GovernedPaperProtectiveLedgerError,
    GovernedPaperProtectiveLedgerEvidence,
    derive_governed_paper_protective_ledger,
    governed_paper_protective_ledger_halted_at,
    governed_paper_protective_ledger_open_at,
)
from crypto_core.validation.governed_paper_protective_lifecycle_ledger import (
    GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_CONTRACT_ID,
    GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_DIGEST,
    GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_ID,
    GovernedPaperProtectiveLifecycleEvidence,
    GovernedPaperProtectiveLifecycleLedgerError,
    derive_governed_paper_protective_lifecycle_ledger,
    governed_paper_protective_lifecycle_halted_at,
    governed_paper_protective_lifecycle_open_at,
)
from crypto_core.validation.governed_paper_protective_plan import (
    GovernedPaperProtectiveAuthorityProof,
    GovernedPaperProtectiveLifecycleContext,
    GovernedPaperProtectivePlanError,
    GovernedPaperProtectiveSources,
)
from crypto_core.validation.governed_paper_regime_state import (
    GOVERNED_PAPER_REGIME_CHECK_IDS,
    GOVERNED_PAPER_REGIME_CONTRACT_ID,
    GOVERNED_PAPER_REGIME_EVIDENCE_SCHEMA,
    GOVERNED_PAPER_REGIME_IMPLEMENTED_ITEMS,
    GOVERNED_PAPER_REGIME_METHODOLOGY_ID,
    GOVERNED_PAPER_REGIME_METHODOLOGY_REVISION,
    GOVERNED_PAPER_REGIME_POLICY_SCHEMA,
    GovernedPaperRegimeApproval,
    GovernedPaperRegimeError,
    GovernedPaperRegimeEvidence,
    GovernedPaperRegimePolicy,
    GovernedPaperRegimeReading,
    GovernedPaperRegimeStatus,
    derive_governed_paper_regime_evidence,
    governed_paper_regime_activation_legs,
)
from crypto_core.validation.governed_paper_risk_measurement import (
    GOVERNED_PAPER_RISK_APPROVED_ITEMS,
    GOVERNED_PAPER_RISK_CONTRACT_ID,
    GOVERNED_PAPER_RISK_DECISION_ID,
    GOVERNED_PAPER_RISK_PENDING_ITEMS,
    GOVERNED_PAPER_RISK_RULE_DIGEST,
    GovernedPaperRiskContext,
    GovernedPaperRiskError,
    GovernedPaperRiskEvidence,
    GovernedPaperRiskReading,
    GovernedPaperRiskStatus,
    derive_governed_paper_risk_evidence,
    derive_governed_paper_risk_market,
    governed_paper_risk_fill_bounds,
    governed_paper_risk_reading_digest,
)
from crypto_core.validation.governed_paper_sizing_chain import (
    GOVERNED_PAPER_SIZING_CHAIN_CONTRACT_ID,
    GOVERNED_PAPER_SIZING_OWN_HISTORY_RULE_DIGEST,
    GOVERNED_PAPER_SIZING_OWN_HISTORY_RULE_ID,
    GOVERNED_PAPER_SIZING_RULE_DIGEST,
    GOVERNED_PAPER_SIZING_RULE_ID,
    GovernedPaperSizingContext,
    GovernedPaperSizingError,
    GovernedPaperSizingEvidence,
    GovernedPaperSizingOwnHistory,
    GovernedPaperSizingReading,
    derive_governed_paper_sizing_evidence,
    governed_paper_sizing_evidence_to_dict,
    governed_paper_sizing_reading_digest,
)
from crypto_core.validation.governed_paper_system_state import (
    GOVERNED_PAPER_SYSTEM_STATE_CONTRACT_ID,
    GOVERNED_PAPER_SYSTEM_STATE_RULE_DIGEST,
    GOVERNED_PAPER_SYSTEM_STATE_RULE_ID,
    GovernedPaperSystemStateEvidence,
    GovernedPaperSystemStateReading,
    build_governed_paper_system_state_evidence,
    derive_governed_paper_system_state_reading,
    governed_paper_system_state_id,
)
from crypto_core.validation.historical_decision_run import HistoricalDecisionRun
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_INCUBATION_SCHEDULE_SCHEMA_VERSIONS,
    HISTORICAL_EXECUTION_KELLY_FIT_SCHEDULE_SCHEMA_VERSIONS,
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_POSITION_CONCENTRATION_CAP,
    HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSIONS,
    HISTORICAL_EXECUTION_RISK_BOUND_SCHEDULE_SCHEMA_VERSIONS,
    HISTORICAL_EXECUTION_SIZING_BOUND_SCHEDULE_SCHEMA_VERSIONS,
    HistoricalExecutionAdmissionSchedule,
    HistoricalExecutionDecisionExactValues,
    HistoricalExecutionDecisionPortfolioSnapshot,
    HistoricalExecutionEconomicsError,
    HistoricalExecutionEconomicsResult,
    HistoricalExecutionGovernedPaperOutcome,
    HistoricalExecutionProtectiveWindow,
    HistoricalExecutionTradeExactValues,
    historical_execution_visible_observations,
    simulate_historical_execution_governed_paper_decision_portfolio,
)
from crypto_core.validation.historical_execution_economics_policy import (
    HistoricalExecutionEconomicsPolicy,
    historical_execution_decimal_is_canonical,
    historical_execution_render_amount,
    historical_execution_wire_int_is_valid,
)
from crypto_core.validation.historical_ohlc_bar_archive import (
    HistoricalOhlcBarArchive,
    HistoricalOhlcBarOrigin,
    HistoricalOhlcPriceSemantics,
    historical_ohlc_wilder_atr,
    verify_historical_ohlc_bar_archive,
)
from crypto_core.validation.historical_pit_dataset import (
    HistoricalPitDataset,
    HistoricalPitRecord,
    verify_historical_pit_dataset,
)
from crypto_core.validation.historical_position_management_policy import (
    INITIAL_STOP_FRACTION,
    MAX_HOLD_NS,
    POSITION_MANAGEMENT_V3_RULE_SET_DIGEST,
    POSITION_MANAGEMENT_V3_RULE_SET_ID,
    TIGHTENING_DEC9_READING_V1,
    HistoricalPositionManagementPolicy,
    historical_position_management_initial_stop_fraction,
    historical_position_management_protective_method,
    verify_historical_position_management_policy,
)
from crypto_core.validation.strategy_executable_profiles import (
    PASSIVE_FUNDING_CARRY_V1,
    get_strategy_executable_profile,
)

_SCHEMA_VERSION = "governed-paper-entry-safety-evidence.v1"
_PREFIX = "governed_paper_entry_safety"
_DIGEST_FIELD = "evidence_digest"
_NS_PER_SECOND = 1_000_000_000

# PRDV4 doctrine values: published thresholds, never governed parameters.
_BOOK_STALE_AFTER_NS = 10 * _NS_PER_SECOND  # NT-D02 (§1.21, §4.2)
_TIER_LATENCY_BUDGET_NS = GOVERNED_PAPER_KILL_SWITCH_TIER_LATENCY_BUDGET_NS  # §1.16 T1 Critical, < 100 ms: Funding (B)
_LATENCY_BREACH_MULTIPLE = 5  # NT-X01
_STARTUP_WARMUP_NS = 5 * 60 * _NS_PER_SECOND  # NT-T01
_RETURN_LOOKBACK_NS = 4 * 3600 * _NS_PER_SECOND  # §1.9 r_4h
_DAILY_LOSS_LIMIT = Fraction(-2, 100)  # NT-R02 (§1.21, §8.2): intraday PnL / NAV strictly below -2%
# NT-R04 (§1.21, §8.2): a single position strictly above 25% of NAV; the one constant the engine's fill-time bound reads
_CONCENTRATION_CAP = HISTORICAL_EXECUTION_POSITION_CONCENTRATION_CAP
_UTC_DAY_NS = 86_400 * _NS_PER_SECOND
_DAY_START_REASONS = ("partial_first_utc_day", "day_start_valued_after_the_decision", "day_start_nav_unrepresentable")
_NAV_REASONS = ("no_fresh_visible_mark", "nav_unrepresentable")
_CANDIDATE_REASONS = ("no_fresh_visible_mark", "nav_unavailable", "candidate_nav_unrepresentable")
_ZERO_RENDERING = "0.000000000000000000"  # the zero open risk of an empty portfolio, at the numeric policy's scale 18
_ANTI_TREND_BOUND = Fraction(2, 100)  # §1.9 anti-trend protection, ±2%
_ENTRY_DIRECTIONS = ("LONG", "SHORT")
# Rule set v4 (§1.21 Data): PRDV4's published thresholds and the windows of their versioned readings.
_TRADE_GAP_NS = 60 * _NS_PER_SECOND  # NT-D01: a trade stream gap strictly above 60 s
_KLINE_GAP_NS = 5 * 60 * _NS_PER_SECOND  # NT-D01: a kline feed gap strictly above 5 minutes
_KLINE_INTERVAL_NS = 60 * _NS_PER_SECOND  # the 1-minute exchange kline (§4.1) the NT-D01 kline reading consumes
_DIVERGENCE_NS = 5 * _NS_PER_SECOND  # NT-D03: |trade - book event time| strictly above 5 s
_INDEX_DEVIATION = Fraction(2, 100)  # NT-D04: |price - index| / index strictly above 2%
_WINDOW_NS = 5 * 60 * _NS_PER_SECOND  # NT-D05: UTC 5-minute windows (the NT-D01 span opens on one)
_BASELINE_WINDOWS = 30 * 24 * 12  # NT-D05: the 8640 completed windows of the 30 days before the target window
_VOLUME_FLOOR = Fraction(5, 100)  # NT-D05: target volume strictly below 5% of the 30-day mean
_INDEX_SLOT_NS = _NS_PER_SECOND  # index_one_per_utc_second.v1: at most one index value per UTC second
# Rule set v7: PRDV4 §1.27 INTRADAY per-horizon limits (CL2-9) and the §1.16 position-size halving (SCALE-1).
_HORIZON_POSITION_CAP = Fraction(8, 100)  # max single position 8% of NAV; the stricter of it and NT-R04's 25% binds
_HORIZON_EXPOSURE_CAP = Fraction(40, 100)  # max total exposure 40% of NAV
_HORIZON_CONCURRENT_POSITIONS = 8  # max concurrent positions
_HORIZON_TURNOVER_TRADES = 20  # max turnover per day: 20 trades
_SIZE_HALVING_LATENCY_MULTIPLE = 2  # §1.16 L > 2 x L_tier: reduce position size by 50%
_DATA_CHECK_IDS: tuple[str, ...] = tuple(f"NT-D0{index}" for index in range(1, 6))
_EXECUTION_CHECK_IDS: tuple[str, ...] = tuple(f"NT-X0{index}" for index in range(1, 5))
_IMMUTABLE = "immutable_after_finalization"
# The registry 1.0 semantics of the two market series, exactly as their only producer (authenticated_pit_ingress)
# implements and enforces them on the bound EF-3 series record, field by field and by exact type. A public dataset can
# bypass that producer, so the gate re-proves the same set on the dataset's own authenticated manifest.
_MARKET_SERIES_SEMANTICS: dict[DataRequirementKey, tuple[tuple[str, object], ...]] = {
    DataRequirementKey.LAST_TRADE: (
        ("registry_requirement_bound", True),
        ("finality", "finalized_only"),
        ("revision_policy", _IMMUTABLE),
        ("historical_source", "trade_history_v1"),
        ("event_time_policy", "trade_event_ns"),
        ("available_at_policy", "trade_available_ns"),
        ("finalized_at_policy", "trade_finalized_ns"),
        ("price_semantics", "last_trade"),
        ("sequence_policy", None),  # no native continuity is ever inferred: it is only a declared capture profile
        ("finality_policy", "trade_tick_final"),
    ),
    DataRequirementKey.INDEX_PRICE: (
        ("registry_requirement_bound", True),
        ("finality", "finalized_only"),
        ("revision_policy", _IMMUTABLE),
        ("historical_source", "index_price_history_v1"),
        ("event_time_policy", "index_event_ns"),
        ("available_at_policy", "index_available_ns"),
        ("finalized_at_policy", "index_finalized_ns"),
        ("price_semantics", "index_price"),
        ("sequence_policy", None),
        ("finality_policy", "index_snapshot_final"),
    ),
}

GOVERNED_PAPER_ENTRY_SAFETY_RULE_SET_ID = "governed-paper-entry-safety.v1"
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_RULE_SET_ID = "governed-paper-entry-safety.v2"
GOVERNED_PAPER_ENTRY_SAFETY_PORTFOLIO_RULE_SET_ID = "governed-paper-entry-safety.v3"
GOVERNED_PAPER_ENTRY_SAFETY_MARKET_DATA_RULE_SET_ID = "governed-paper-entry-safety.v4"
GOVERNED_PAPER_ENTRY_SAFETY_KILL_SWITCH_RULE_SET_ID = "governed-paper-entry-safety.v5"
GOVERNED_PAPER_ENTRY_SAFETY_REGIME_RULE_SET_ID = "governed-paper-entry-safety.v6"
GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET_ID = "governed-paper-entry-safety.v7"
GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_ID = "governed-paper-entry-safety.v8"
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID = "governed-paper-entry-safety.v9"
GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID = "governed-paper-entry-safety.v10"
GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID = "governed-paper-entry-safety.v11"
GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID = "governed-paper-entry-safety.v12"
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID = "governed-paper-entry-safety.v14"
GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID = "governed-paper-entry-safety.v15"

GOVERNED_PAPER_ENTRY_SAFETY_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    ("paper_only", True),
    ("execution_authorized", False),
    ("venue_orders_created", False),
    ("real_market_source_qualified", False),
    ("venue_facts_proven", False),
    ("timestamp_origin_proven", False),
    ("live_ready", False),
    ("shadow_ready", False),
    ("operational_readiness", False),
    ("stage4_complete", False),
    ("edge_proven", False),
    ("profitability_proven", False),
)


class GovernedPaperEntrySafetyError(EdgeArtifactError):
    """Malformed input or a binding defect: an entry-safety evaluation is never represented over it."""


class GovernedPaperEntrySafetyStatus(str, Enum):
    PASS = "PASS"  # noqa: S105 - check status label, not a credential.
    FAIL = "FAIL"
    BLOCKED_ON_MISSING_INPUT = "BLOCKED_ON_MISSING_INPUT"
    BLOCKED_PROTECTION_UNREPRESENTABLE = "BLOCKED_PROTECTION_UNREPRESENTABLE"
    PROVEN_NOT_APPLICABLE = "PROVEN_NOT_APPLICABLE"
    # Rule set v12 only: a check whose only non-PASS input is a covered reading undefined for missing own history under
    # an ACTIVE incubation record (r1); never a PASS and never admitting outside an ACTIVE state.
    COLD_START_EXCEPTED = "COLD_START_EXCEPTED"


class GovernedPaperEntrySafetyFamily(str, Enum):
    """The PRDV4 §1.21 evaluation families in their published order, then the §1.9 Family B gates."""

    DATA = "DATA"
    RISK = "RISK"
    REGIME = "REGIME"
    EDGE = "EDGE"
    EXECUTION = "EXECUTION"
    TEMPORAL = "TEMPORAL"
    FAMILY_B = "FAMILY_B"


_ADMITTING = (GovernedPaperEntrySafetyStatus.PASS, GovernedPaperEntrySafetyStatus.PROVEN_NOT_APPLICABLE)

# Rule set v4: why a market-data reading is unavailable (each a fixed vocabulary, never caller text).
_TRADE_SERIES_REASONS = (
    "last_trade_series_not_in_the_selected_data_contract",
    "last_trade_series_ambiguous",
    "last_trade_series_not_final_and_immutable",
    "last_trade_series_semantics_unsupported",
    "last_trade_record_malformed",
)
_TRADE_REASONS = (*_TRADE_SERIES_REASONS, "no_trade_visible_at_the_decision_instant")
_CONTINUITY_REASONS = ("trade_continuity_profile_not_declared", "trade_continuity_declaration_inconsistent")
_TRADE_GAP_REASONS = (
    *_TRADE_REASONS,
    *_CONTINUITY_REASONS,
    "trade_stream_not_observed_back_to_the_span_start",
    "trade_stream_continuity_broken_in_the_span",
)
_KLINE_GAP_REASONS = (
    "exchange_kline_feed_not_in_the_selected_data_contract",
    "kline_origin_undeclared",
    "kline_bars_trade_derived_not_an_exchange_kline_feed",
    "exchange_kline_bars_not_last_trade",
    "exchange_kline_1m_interval_not_declared",
    "exchange_kline_feed_of_another_instrument",
    "no_exchange_kline_bar_visible_at_the_decision_instant",
    "exchange_kline_feed_not_observed_back_to_the_span_start",
)
_INDEX_REASONS = (
    "index_price_series_not_in_the_selected_data_contract",
    "index_price_series_ambiguous",
    "index_price_series_not_final_and_immutable",
    "index_price_series_semantics_unsupported",
    "index_price_record_malformed",
    "index_publication_declaration_inconsistent",
    "index_publication_slot_conflict",
    "no_index_price_visible_at_the_decision_instant",
    "index_price_not_positive",
)
_VOLUME_REASONS = (
    *_TRADE_SERIES_REASONS,
    *_CONTINUITY_REASONS,
    "no_visible_trade_before_the_30d_baseline",
    "no_visible_trade_at_or_after_the_target_window_end",
    "trade_continuity_broken_inside_the_30d_baseline_and_target_windows",
    "volume_unrepresentable",
)


@dataclass(frozen=True)
class GovernedPaperEntrySafetyMarketData:
    """The native market-data facts of one decision at ``t`` (rule set v4), derived from the archive, never accepted.

    ``trade_reason`` is empty exactly when the LAST_TRADE series is usable and a trade is visible: the latest one (by
    native event time, then native id) gives the digest, event time and price. Each NT-D01 feed carries its largest
    observed gap over the span (None when nothing is observed), why the span is not proven continuous (empty when it
    is) and the digest of the records it read. ``index_*`` is the latest visible index likewise, ``index_slot_ns`` its
    declared publication second (None without the profile). NT-D05 carries the exact base-asset volumes of the target
    window and of the 8640 windows before it, present exactly when every window is proven covered.
    """

    trade_reason: str
    trade_record_digest: str | None
    trade_event_time_ns: int | None
    trade_price: str | None
    trade_gap_ns: int | None
    trade_gap_reason: str
    trade_gap_evidence: tuple[str, ...]
    kline_gap_ns: int | None
    kline_gap_reason: str
    kline_gap_evidence: tuple[str, ...]
    index_reason: str
    index_record_digest: str | None
    index_event_time_ns: int | None
    index_price: str | None
    index_slot_ns: int | None
    volume_target: str | None
    volume_baseline: str | None
    volume_reason: str
    volume_evidence: tuple[str, ...]


@dataclass(frozen=True)
class GovernedPaperEntrySafetyKillSwitch:
    """The kill-switch facts of one decision at ``t`` (rule set v5), derived from the evaluation's ladder, never accepted.

    ``level`` is the PROVEN LOWER BOUND of the PRDV4 §1.19 level at ``t``, never a proven level; ``transition_digest`` is
    the ladder transition that set it and ``proving_trigger_ids`` the triggers that prove it: those proven at ``t``, or
    for an absorbed KS-3 those proven when it was reached (both absent at 0). ``unproven_trigger_ids`` are the triggers
    neither proven TRUE at ``t`` nor proven not applicable, and ``unmeasured_trigger_ids`` those never read TRUE.
    """

    level: int
    proving_trigger_ids: tuple[str, ...]
    unproven_trigger_ids: tuple[str, ...]
    unmeasured_trigger_ids: tuple[str, ...]
    ladder_digest: str
    transition_digest: str | None


@dataclass(frozen=True)
class GovernedPaperEntrySafetyRegime:
    """The regime facts of one decision at ``t`` (rule set v6), read from its evaluation's derived regime evidence.

    ``reading`` holds the seven rule set v6 readings of the decision, and ``evidence_digest`` names the regime evidence
    that derived them. Never accepted from a caller: the evaluation derives both.
    """

    reading: GovernedPaperRegimeReading
    evidence_digest: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyRegimeContext:
    """The regime context of one evaluation (rule set v6), supplied by the day seal from verified lineage inputs.

    The policy, its approval and the policy's MARK bar archive. The regime evidence is derived from them and the
    evaluation's own dataset, never accepted.
    """

    policy: GovernedPaperRegimePolicy
    approval: GovernedPaperRegimeApproval
    archive: HistoricalOhlcBarArchive


@dataclass(frozen=True)
class GovernedPaperEntrySafetySizing:
    """The sizing facts of one decision at ``t`` (rule set v8), read from its evaluation's derived sizing evidence.

    ``reading`` holds the decision's ENVELOPE_FIT and CTR depth-cap readings and their facts, and ``evidence_digest``
    names the sizing evidence that derived them. Never accepted from a caller: the evaluation derives both.
    """

    reading: GovernedPaperSizingReading
    evidence_digest: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyProtectiveLedger:
    """The ledger facts of one decision at ``t``, read from its evaluation's derived ledger evidence: the v2 ledger's under
    rule sets v9 to v12, the lifecycle ledger's from rule set v14 on.

    ``open_obligation_ids`` are the obligations open after the child derivation of ``t``, ``halted`` whether a proven
    integrity trigger halts every exposure increase at ``t``, and ``evidence_digest`` names the ledger evidence. Never
    accepted from a caller: the evaluation derives them.
    """

    open_obligation_ids: tuple[str, ...]
    halted: bool
    evidence_digest: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyRisk:
    """The RECORD B facts of one decision at ``t`` (rule set v10), read from its evaluation's derived risk evidence.

    ``reading`` holds the decision's twelve risk readings and its S3/S6 severities, and ``evidence_digest`` names the risk
    evidence that derived them. Never accepted from a caller: the evaluation derives both.
    """

    reading: GovernedPaperRiskReading
    evidence_digest: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyKelly:
    """The RECORD A Kelly facts of one decision at ``t`` (rule set v11), read from its evaluation's derived Kelly evidence.

    ``reading`` is the decision's KD-1..KD-13 reading with the D-A1 fit at its FCD-01 R-4 fraction, and ``evidence_digest``
    names the Kelly evidence that derived it. Never accepted from a caller: the evaluation derives both.
    """

    reading: GovernedPaperKellyReading
    evidence_digest: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyIncubation:
    """The incubation facts of one decision at ``t`` (rule set v12), read from the evaluation's one derived authority.

    ``reading`` is the decision's state from knowledge at ``t`` and the attempts admitted before it, with its U5
    standing; ``authority_digest`` names the static authority the pass read. Never accepted from a caller.
    """

    reading: GovernedPaperIncubationReading
    authority_digest: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyOwnHistory:
    """The own-history facts of one decision at ``t`` (rule set v15), read from the evaluation's own derivations.

    ``reading`` is the decision's reading of the own-history evidence that ``evidence_digest`` names; ``market_state`` and
    ``exchange_health`` are the two legs of the activation at ``t`` that no own history proves. Never accepted from a caller.
    """

    reading: GovernedPaperOwnHistoryReading
    market_state: GovernedPaperEdgeActivationLeg
    exchange_health: GovernedPaperEdgeActivationLeg
    evidence_digest: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyOwnHistoryContext:
    """What rule set v15 measures a lineage's own history from, supplied by the day seal: the qualified source with its
    quarantine releases, and the EF-8 receipts of the lineage from its genesis on. The history itself is derived."""

    source: GovernedPaperOwnHistoryContext
    lifecycle: tuple[EdgeKillQuarantineDecision, ...]


@dataclass(frozen=True)
class GovernedPaperEntrySafetyObservation:
    """The point-in-time facts one decision is evaluated on (derived by this module, never caller authority)."""

    decision_sequence: int
    decision_time_ns: int
    decision_digest: str
    instrument: str
    target_direction: str
    family_b_applicable: bool
    genesis_start_ns: int
    latency_tier_id: str
    latency_ns: int
    single_instrument_portfolio: bool
    lifecycle_invalidated: bool
    book_update_record_digest: str | None
    book_update_event_time_ns: int | None
    mark_record_digest: str | None
    mark_price: str | None
    lookback_mark_record_digest: str | None
    lookback_mark_price: str | None
    protection_present: bool = False
    protective_window_covers: bool = False
    protective_authority_digest: str | None = None
    atr_available: bool = False
    atr_value: str | None = None
    atr_reason: str = ""
    atr_window_digest: str | None = None
    stop_tightening_method_id: str | None = None
    # Whether the protective policy is a policy v2 with the §1.27/§8.3 INTRADAY initial stop (read by rule set v7 only).
    initial_stop_represented: bool = False
    # Rule set v3 only: the governed decision portfolio of the decision (absent without one, as in rule sets v1/v2).
    portfolio_present: bool = False
    portfolio_snapshot_digest: str | None = None
    position_quantity: str | None = None
    order_in_flight: bool = False
    portfolio_mark_record_digest: str | None = None  # the snapshot's fresh visible mark, open position or not
    portfolio_mark_price: str | None = None
    portfolio_nav: str | None = None
    portfolio_nav_reason: str = ""
    day_start_ns: int | None = None
    day_start_nav: str | None = None
    day_start_reason: str = ""
    candidate_position_quantity: str | None = None
    candidate_nav: str | None = None
    candidate_nav_reason: str = ""
    # Rule set v4 only: the native market-data facts of the decision (absent without them, as in rule sets v1-v3).
    market_data: GovernedPaperEntrySafetyMarketData | None = None
    # Rule set v5 only: the proven kill-switch facts of the decision (absent without them, as in rule sets v1-v4).
    kill_switch: GovernedPaperEntrySafetyKillSwitch | None = None
    # Rule set v6 only: the regime facts of the decision (absent without them, as in rule sets v1-v5).
    regime: GovernedPaperEntrySafetyRegime | None = None
    # Rule set v7 only: the system-safety checks are evaluated on this decision (never in rule sets v1-v6). Their facts
    # are derived from the observation itself (``governed_paper_entry_safety_system_state_reading``), never supplied.
    system_safety: bool = False
    # Rule set v8 only: the sizing facts of the decision (absent without them, as in rule sets v1-v7).
    sizing: GovernedPaperEntrySafetySizing | None = None
    # Rule set v9 on: the ledger facts of the decision (absent without them, as in rule sets v1-v8).
    protective_ledger: GovernedPaperEntrySafetyProtectiveLedger | None = None
    # Rule set v10 only: the RECORD B risk facts of the decision (absent without them, as in rule sets v1-v9).
    risk: GovernedPaperEntrySafetyRisk | None = None
    # Rule set v11 on: the RECORD A Kelly facts of the decision (absent without them, as in rule sets v1-v10).
    kelly: GovernedPaperEntrySafetyKelly | None = None
    # Rule set v12 on: the incubation facts of the decision (absent without them, as in rule sets v1-v11).
    incubation: GovernedPaperEntrySafetyIncubation | None = None
    # Rule set v14 on: the position runs under a policy v3, and the ledger facts are the lifecycle ledger's.
    protective_lifecycle: bool = False
    # Rule set v15 only: the own-history facts of the decision (absent without them, as in rule sets v1-v14).
    own_history: GovernedPaperEntrySafetyOwnHistory | None = None


@dataclass(frozen=True)
class GovernedPaperEntrySafetyPortfolio:
    """The governed portfolio of one evaluation (rule set v3): the replayed economics and the schedule under evaluation.

    Supplied by the day seal. The decision portfolio itself is derived here by the one engine, never accepted; the
    schedule's entry refusals are the admissions the evaluation is conditioned on, and the seal proves they are the
    evaluation's own (``governed_paper_entry_safety_sequential_refusals``).
    """

    economics: HistoricalExecutionEconomicsResult
    schedule: HistoricalExecutionAdmissionSchedule


@dataclass(frozen=True)
class GovernedPaperEntrySafetyProtection:
    """The protective context of one evaluation (rule set v2): what the economics applies to an admitted entry.

    Supplied by the day seal from verified authorities: the position-management policy the replayed economics binds,
    its authenticated OHLC archive (known at the seal) and the DEC-1 protective window, or None when no protective
    authority covers the lineage. ``protective_authority`` (rule set v14 on) is the proof behind that window: the window
    must be the one it proves, and without a proof there is none.
    """

    position_management_policy: HistoricalPositionManagementPolicy
    ohlc_archive: HistoricalOhlcBarArchive
    protective_window: HistoricalExecutionProtectiveWindow | None
    protective_authority: GovernedPaperProtectiveAuthorityProof | None = None


@dataclass(frozen=True)
class GovernedPaperEntrySafetyCheck:
    """One evaluated check: its status, the observed value (empty when unavailable), the published threshold."""

    check_id: str
    family: GovernedPaperEntrySafetyFamily
    status: GovernedPaperEntrySafetyStatus
    observed: str
    threshold: str
    reason: str
    evidence_record_digests: tuple[str, ...]


@dataclass(frozen=True)
class GovernedPaperEntrySafetyDecision:
    """Every check of one entry decision, in evaluation order, and the first one that refuses the entry."""

    decision_sequence: int
    decision_time_ns: int
    decision_digest: str
    instrument: str
    target_direction: str
    checks: tuple[GovernedPaperEntrySafetyCheck, ...]
    entry_permitted: bool
    first_failure_check_id: str
    first_failure_reason: str


@dataclass(frozen=True)
class GovernedPaperEntrySafetyEvidence:
    """The entry-safety evaluation of every entry decision of one decision run; ``evidence_digest`` covers the rest."""

    schema_version: str
    rule_set_id: str
    rule_set_digest: str
    genesis_id: str
    genesis_digest: str
    run_digest: str
    dataset_digest: str
    economics_policy_digest: str
    instrument: str
    profile_id: str
    family_b_applicable: bool
    invalidated_from_ns: int | None
    decisions: tuple[GovernedPaperEntrySafetyDecision, ...]
    refused_decision_sequences: tuple[int, ...]
    evidence_digest: str
    paper_only: bool = True
    execution_authorized: bool = False
    venue_orders_created: bool = False
    real_market_source_qualified: bool = False
    venue_facts_proven: bool = False
    timestamp_origin_proven: bool = False
    live_ready: bool = False
    shadow_ready: bool = False
    operational_readiness: bool = False
    stage4_complete: bool = False
    edge_proven: bool = False
    profitability_proven: bool = False
    # Rule set v5 on: the proven lower-bound §1.19 ladder the evaluation read (never in a v1-v4 payload).
    kill_switch_ladder: GovernedPaperKillSwitchLadder | None = None
    # Rule set v6 on: the derived regime evidence the evaluation read (never in a v1-v5 payload).
    regime_evidence: GovernedPaperRegimeEvidence | None = None
    # Rule set v7 on: the derived §1.29 system-state lower bounds of its entries (never in a v1-v6 payload).
    system_state_evidence: GovernedPaperSystemStateEvidence | None = None
    # Rule set v8 on: the derived sizing evidence of its entries (never in a v1-v7 payload).
    sizing_evidence: GovernedPaperSizingEvidence | None = None
    # Rule sets v9 to v12: the derived v2 protective obligation ledger of its horizon (never in another payload).
    protective_ledger_evidence: GovernedPaperProtectiveLedgerEvidence | None = None
    # Rule set v10 on: the derived RECORD B risk evidence of its horizon (never in a v1-v9 payload).
    risk_evidence: GovernedPaperRiskEvidence | None = None
    # Rule set v11 on: the derived RECORD A Kelly evidence of its horizon (never in a v1-v10 payload).
    kelly_evidence: GovernedPaperKellyEvidence | None = None
    # Rule set v12 on: the derived incubation evidence of its horizon (never in a v1-v11 payload).
    incubation_evidence: GovernedPaperIncubationEvidence | None = None
    # Rule set v14 on: the derived protective lifecycle ledger of its horizon (never in a v1-v12 payload).
    protective_lifecycle_evidence: GovernedPaperProtectiveLifecycleEvidence | None = None
    # Rule set v15 only: the derived own history of its lineage (never in a v1-v14 payload).
    own_history_evidence: GovernedPaperOwnHistoryEvidence | None = None


# --- helpers -----------------------------------------------------------------------------------------------------------


def _reason(code: str) -> str:
    return f"{_PREFIX}:{code}"


def _fail(code: str) -> GovernedPaperEntrySafetyError:
    return GovernedPaperEntrySafetyError(_reason(code))


def _serialize(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        return _to_payload(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [_serialize(item) for item in value]
    return value


def _to_payload(artifact: object) -> dict[str, object]:
    return {item.name: _serialize(getattr(artifact, item.name)) for item in fields(artifact)}  # type: ignore[arg-type]


def _evidence_payload(evidence: GovernedPaperEntrySafetyEvidence) -> dict[str, object]:
    """The wire payload of one evaluation; a v1-v4 payload is exactly its accepted one and carries no ladder, a v1-v5
    payload carries no regime evidence, and a v1-v6 payload carries no system-state evidence. From v14 on a payload carries
    the lifecycle ledger where the v9-v12 ones carry the v2 ledger, and only a v15 one carries the own history.

    An evidence holding a fact its rule set does not have is never serialized (``ValueError``): a forged fact never hides
    behind it.
    """

    payload = _to_payload(evidence)
    if evidence.sizing_evidence is not None:  # its own wire payload: a reading before v3 has no exposure limit
        payload["sizing_evidence"] = governed_paper_sizing_evidence_to_dict(evidence.sizing_evidence)
    if evidence.incubation_evidence is not None:  # its own wire payload: a v1 evidence has no own-history field
        payload["incubation_evidence"] = governed_paper_incubation_evidence_to_dict(evidence.incubation_evidence)
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_KILL_SWITCH_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_REGIME_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.kill_switch_ladder is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_kill_switch_ladder")
        del payload["kill_switch_ladder"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_REGIME_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.regime_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_regime_evidence")
        del payload["regime_evidence"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.system_state_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_system_state_evidence")
        del payload["system_state_evidence"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.sizing_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_sizing_evidence")
        del payload["sizing_evidence"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
    ):
        if evidence.protective_ledger_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_protective_ledger_evidence")
        del payload["protective_ledger_evidence"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.risk_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_risk_evidence")
        del payload["risk_evidence"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.kelly_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_kelly_evidence")
        del payload["kelly_evidence"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.incubation_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_an_incubation_evidence")
        del payload["incubation_evidence"]
    if evidence.rule_set_id not in (
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    ):
        if evidence.protective_lifecycle_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_a_protective_lifecycle_evidence")
        del payload["protective_lifecycle_evidence"]
    if evidence.rule_set_id != GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID:
        if evidence.own_history_evidence is not None:
            raise ValueError(f"{_PREFIX}:legacy_rule_set_carries_an_own_history_evidence")
        del payload["own_history_evidence"]
    return payload


# --- the checks --------------------------------------------------------------------------------------------------------

_Status = GovernedPaperEntrySafetyStatus
_Family = GovernedPaperEntrySafetyFamily
_Observation = GovernedPaperEntrySafetyObservation


@dataclass(frozen=True)
class _Outcome:
    status: GovernedPaperEntrySafetyStatus
    observed: str
    reason: str
    evidence: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Check:
    check_id: str
    family: GovernedPaperEntrySafetyFamily
    clause: str
    threshold: str
    evaluate: Callable[[GovernedPaperEntrySafetyObservation], _Outcome]


def _missing(reason: str) -> Callable[[_Observation], _Outcome]:
    def evaluate(observation: _Observation) -> _Outcome:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason)

    return evaluate


def _family_b(evaluate: Callable[[_Observation], _Outcome]) -> Callable[[_Observation], _Outcome]:
    def gated(observation: _Observation) -> _Outcome:
        if not observation.family_b_applicable:
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "family_b_applicability_undetermined")
        return evaluate(observation)

    return gated


def _book_staleness(observation: _Observation) -> _Outcome:
    if observation.book_update_event_time_ns is None or observation.book_update_record_digest is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "no_order_book_update_visible_at_the_decision_instant")
    evidence = (observation.book_update_record_digest,)
    age = observation.decision_time_ns - observation.book_update_event_time_ns
    if age < 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, str(age), "order_book_update_after_the_decision", evidence)
    if age > _BOOK_STALE_AFTER_NS:
        return _Outcome(_Status.FAIL, str(age), "last_l2_update_older_than_10s", evidence)
    return _Outcome(_Status.PASS, str(age), "last_l2_update_within_10s", evidence)


_OWN_HISTORY_STATUS = {
    GovernedPaperOwnHistoryCheckStatus.PASS: _Status.PASS,
    GovernedPaperOwnHistoryCheckStatus.FAIL: _Status.FAIL,
    GovernedPaperOwnHistoryCheckStatus.INSUFFICIENT: _Status.BLOCKED_ON_MISSING_INPUT,
    GovernedPaperOwnHistoryCheckStatus.BLOCKED: _Status.BLOCKED_ON_MISSING_INPUT,
}


def _incubating(observation: _Observation) -> bool:
    facts = observation.incubation
    return facts is not None and facts.reading.state is GovernedPaperIncubationState.ACTIVE


def _excepted_classes(observation: _Observation) -> tuple[str, ...]:
    """The own-history classes the ACTIVE incubation record excepts at the decision (rule set v15); none otherwise."""

    if not _incubating(observation):
        return ()
    return tuple(
        item.covered_class
        for item in observation.incubation.reading.own_history  # type: ignore[union-attr]
        if item.coverage is GovernedPaperIncubationCoverage.COLD_START_EXCEPTED
    )


def _own_history(
    name: GovernedPaperOwnHistoryCheckName, quantity: str, legacy_reason: str
) -> Callable[[_Observation], _Outcome]:
    """One decided comparison of the decision's own history (rule set v15); without it (rule sets v1-v14) exactly the
    accepted missing-input outcome ``legacy_reason``. The certified bounds of ``quantity`` are shown, never compared."""

    def evaluate(observation: _Observation) -> _Outcome:
        facts = observation.own_history
        if facts is None:
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", legacy_reason)
        check, found = facts.reading.check(name), facts.reading.quantity(quantity)
        excepted = check.excepted_by(_excepted_classes(observation))
        observed = "" if found.lower is None or found.upper is None else f"{found.lower}..{found.upper}"
        return _Outcome(
            _Status.COLD_START_EXCEPTED if excepted else _OWN_HISTORY_STATUS[check.status],
            observed,
            check.reason,
            (facts.evidence_digest,),
        )

    return evaluate


_EDGE_HEALTH_ABOVE_0_50 = _own_history(
    GovernedPaperOwnHistoryCheckName.EDGE_HEALTH_ABOVE_0_50, "edge_health", "edge_health_score_not_produced"
)


def _valid_edge(observation: _Observation) -> _Outcome:
    """NT-E04: one edge above 0.50 is enough, and that there is none is proven only over the whole portfolio."""

    outcome = _EDGE_HEALTH_ABOVE_0_50(observation)
    if (
        observation.own_history is None
        or observation.single_instrument_portfolio
        or outcome.status is _Status.PASS
        or outcome.status is _Status.BLOCKED_ON_MISSING_INPUT
    ):
        return outcome
    reason = "edge_health_score_of_another_sleeve_not_produced"
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, outcome.observed, reason, outcome.evidence)


def _edge_state(observation: _Observation) -> _Outcome:
    if observation.lifecycle_invalidated:
        return _Outcome(_Status.FAIL, "EF8_DISABLED_OR_QUARANTINE", "edge_lifecycle_disabled_at_or_before_the_decision")
    facts = observation.own_history
    if facts is not None:  # rule set v15: the PRDV4 §1.6 state machine of the own history
        check = facts.reading.check(GovernedPaperOwnHistoryCheckName.EDGE_STATE_ENABLED)
        excepted = check.excepted_by(_excepted_classes(observation))
        status = _Status.COLD_START_EXCEPTED if excepted else _OWN_HISTORY_STATUS[check.status]
        return _Outcome(status, facts.reading.state.value, check.reason, (facts.evidence_digest,))
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "prdv4_edge_state_machine_not_produced")


def _correlation(observation: _Observation) -> _Outcome:
    if observation.single_instrument_portfolio:
        return _Outcome(
            _Status.PROVEN_NOT_APPLICABLE, "", "single_instrument_paper_portfolio_has_no_pairwise_correlation"
        )
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "cross_asset_correlation_not_measured")


def _latency(observation: _Observation) -> _Outcome:
    budget = _TIER_LATENCY_BUDGET_NS.get(observation.latency_tier_id)
    if budget is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "latency_tier_budget_unknown")
    observed = str(observation.latency_ns)
    if observation.latency_ns > _LATENCY_BREACH_MULTIPLE * budget:
        return _Outcome(_Status.FAIL, observed, "simulated_latency_above_five_times_the_tier_budget")
    return _Outcome(_Status.PASS, observed, "simulated_latency_within_five_times_the_tier_budget")


def _startup(observation: _Observation) -> _Outcome:
    elapsed = observation.decision_time_ns - observation.genesis_start_ns
    if elapsed < 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, str(elapsed), "decision_before_the_paper_engine_start")
    if elapsed < _STARTUP_WARMUP_NS:
        return _Outcome(_Status.FAIL, str(elapsed), "inside_the_first_5_minutes_after_the_paper_engine_start")
    return _Outcome(_Status.PASS, str(elapsed), "after_the_startup_warmup")


def _anti_trend(observation: _Observation) -> _Outcome:
    if observation.mark_price is None or observation.mark_record_digest is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "mark_unavailable_at_the_decision_instant")
    if observation.lookback_mark_price is None or observation.lookback_mark_record_digest is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "mark_unavailable_4h_before_the_decision_instant")
    evidence = (observation.lookback_mark_record_digest, observation.mark_record_digest)
    move = Fraction(observation.mark_price) / Fraction(observation.lookback_mark_price) - 1
    observed = historical_execution_render_amount(move)
    if observed is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "r_4h_unrepresentable", evidence)
    if observation.target_direction == "SHORT":
        triggered = move > _ANTI_TREND_BOUND
    else:
        triggered = move < -_ANTI_TREND_BOUND
    if triggered:
        return _Outcome(_Status.FAIL, observed, "anti_trend_entry_blocked_and_override_unprovable", evidence)
    return _Outcome(_Status.PASS, observed, "anti_trend_bound_not_crossed", evidence)


_HORIZON_NOT_COVERED = "protective_authority_does_not_cover_the_holding_horizon"


def _max_hold(observation: _Observation) -> _Outcome:
    if not observation.protection_present:
        return _Outcome(
            _Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", "holding_period_exit_not_representable_on_the_selected_path"
        )
    if not observation.protective_window_covers or observation.protective_authority_digest is None:
        return _Outcome(_Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", _HORIZON_NOT_COVERED)
    evidence = (observation.protective_authority_digest,)
    return _Outcome(_Status.PASS, "", "max_hold_close_only_obligation_enforced_by_the_engine", evidence)


def _stop(observation: _Observation) -> _Outcome:
    if not observation.protection_present:
        return _Outcome(
            _Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", "atr_4h_stop_exit_not_representable_on_the_selected_path"
        )
    if not observation.protective_window_covers or observation.protective_authority_digest is None:
        return _Outcome(_Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", _HORIZON_NOT_COVERED)
    if not observation.atr_available or observation.atr_value is None or observation.atr_window_digest is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", f"atr_4h_unavailable:{observation.atr_reason}")
    evidence = (observation.protective_authority_digest, observation.atr_window_digest)
    return _Outcome(_Status.PASS, observation.atr_value, "atr_4h_stop_enforced_by_the_engine", evidence)


def _tightening(observation: _Observation) -> _Outcome:
    if not observation.protection_present:
        return _Outcome(
            _Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", "stop_tightening_not_representable_on_the_selected_path"
        )
    if observation.protective_lifecycle:
        return _Outcome(
            _Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", "unified_protective_policy_requires_human_approval"
        )
    if observation.stop_tightening_method_id == TIGHTENING_DEC9_READING_V1:
        return _Outcome(
            _Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", "dec9_tightening_reading_requires_human_approval"
        )
    return _Outcome(_Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", "stop_tightening_not_applied_pending_dec9")


@dataclass(frozen=True)
class _Portfolio:
    """A measured governed portfolio: its snapshot evidence, its exact position and the decision's exact candidate."""

    evidence: tuple[str, ...]
    quantity: Fraction
    candidate: Fraction

    @property
    def entry(self) -> bool:
        """Whether the candidate increases the magnitude of the position: a prospective entry."""

        return abs(self.candidate) > abs(self.quantity)


def _measured_portfolio(observation: _Observation, legacy_reason: str) -> _Outcome | _Portfolio:
    """The BLOCKED outcome without a measured governed portfolio, else the measured portfolio.

    Without a governed portfolio (rule sets v1 and v2) the outcome is exactly the earlier missing-input outcome.
    """

    if not observation.portfolio_present:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", legacy_reason)
    if not observation.single_instrument_portfolio:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "paper_portfolio_holds_more_than_the_genesis_sleeve")
    digest, quantity = observation.portfolio_snapshot_digest, observation.position_quantity
    candidate = observation.candidate_position_quantity
    if digest is None or quantity is None or candidate is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "governed_portfolio_not_computed")
    return _Portfolio((digest,), Fraction(quantity), Fraction(candidate))


def _nav_unavailable(observation: _Observation) -> str:
    return f"nav_unavailable:{observation.portfolio_nav_reason}"


def _daily_loss(observation: _Observation) -> _Outcome:
    measured = _measured_portfolio(observation, "intraday_portfolio_pnl_and_nav_not_measured_at_the_decision_instant")
    if isinstance(measured, _Outcome):
        return measured
    evidence = measured.evidence
    start_text, nav_text = observation.day_start_nav, observation.portfolio_nav
    if start_text is None:
        reason = f"utc_day_start_nav_unavailable:{observation.day_start_reason}"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, evidence)
    if nav_text is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", _nav_unavailable(observation), evidence)
    start = Fraction(start_text)
    if start <= 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "utc_day_start_nav_not_positive", evidence)
    change = (Fraction(nav_text) - start) / start
    observed = historical_execution_render_amount(change)
    if observed is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "intraday_pnl_ratio_unrepresentable", evidence)
    if change < _DAILY_LOSS_LIMIT:
        return _Outcome(_Status.FAIL, observed, "intraday_loss_beyond_2pct_of_the_day_start_nav", evidence)
    return _Outcome(_Status.PASS, observed, "intraday_loss_within_2pct_of_the_day_start_nav", evidence)


_RISK_STATUS = {
    GovernedPaperRiskStatus.PASS: _Status.PASS,
    GovernedPaperRiskStatus.FAIL: _Status.FAIL,
    GovernedPaperRiskStatus.BLOCKED: _Status.BLOCKED_ON_MISSING_INPUT,
    GovernedPaperRiskStatus.PROVEN_NOT_APPLICABLE: _Status.PROVEN_NOT_APPLICABLE,
}


def _risk_outcome(observation: _Observation, check_id: str) -> _Outcome:
    """One rule set v10 check read from the decision's RECORD B reading, with its evidence and the reading digest."""

    facts = observation.risk
    if facts is None:  # pragma: no cover - the rule set v10 readers are reached only on a decision with risk facts
        raise _fail("observation_malformed:risk_check_without_risk_facts")
    item = facts.reading.check(check_id)
    evidence = (*item.evidence, facts.reading.reading_digest, facts.evidence_digest)
    return _Outcome(_RISK_STATUS[item.status], item.observed, item.reason, evidence)


def _risk_check(check_id: str, legacy_reason: str) -> Callable[[_Observation], _Outcome]:
    """A rule set v10 reading of ``check_id``; without risk facts (rule sets v1-v9) exactly the accepted missing-input
    outcome ``legacy_reason``."""

    def evaluate(observation: _Observation) -> _Outcome:
        if observation.risk is None:
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", legacy_reason)
        return _risk_outcome(observation, check_id)

    return evaluate


def _risk_tail(check_id: str) -> Callable[[_Observation], _Outcome]:
    def evaluate(observation: _Observation) -> _Outcome:
        return _risk_outcome(observation, check_id)

    return evaluate


def _open_risk(observation: _Observation) -> _Outcome:
    if observation.risk is not None:  # rule set v10: FCD-01 (NT_R03_OPEN_RISK_AT_STOP_V1, R-4, R-6, R-7)
        return _risk_outcome(observation, "NT-R03")
    measured = _measured_portfolio(observation, "portfolio_position_risk_not_measured_at_the_decision_instant")
    if isinstance(measured, _Outcome):
        return measured
    evidence = measured.evidence
    if measured.quantity != 0:
        reason = "position_risk_measure_undefined_for_an_open_position"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, evidence)
    if observation.order_in_flight:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "an_order_in_flight_may_open_exposure", evidence)
    nav_text = observation.portfolio_nav
    if nav_text is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", _nav_unavailable(observation), evidence)
    if Fraction(nav_text) <= 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "portfolio_equity_not_positive", evidence)
    # CURRENT_POSITION_MEASUREMENT: no position and no order in flight carry exactly zero open risk (the observed value).
    # PROSPECTIVE_ENTRY_ELIGIBILITY: the position an entry would open has no approved risk measure, so zero present risk
    # never approves it.
    if measured.entry:
        reason = "prospective_entry_position_risk_measure_undefined"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, _ZERO_RENDERING, reason, evidence)
    return _Outcome(_Status.PASS, _ZERO_RENDERING, "no_position_and_no_order_in_flight_carry_risk", evidence)


def _concentration(observation: _Observation) -> _Outcome:
    measured = _measured_portfolio(observation, "portfolio_position_concentration_not_measured_at_the_decision_instant")
    if isinstance(measured, _Outcome):
        return measured
    evidence = measured.evidence
    nav_text, mark_text = observation.portfolio_nav, observation.portfolio_mark_price
    if nav_text is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", _nav_unavailable(observation), evidence)
    nav = Fraction(nav_text)
    if nav <= 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "nav_not_positive", evidence)
    # an available NAV values an open position at its fresh visible mark; a flat portfolio holds no exposure
    share = Fraction(0) if mark_text is None else abs(measured.quantity) * Fraction(mark_text) / nav
    observed = historical_execution_render_amount(share)
    if observed is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "position_share_unrepresentable", evidence)
    if share > _CONCENTRATION_CAP:
        return _Outcome(_Status.FAIL, observed, "single_position_above_25pct_of_nav", evidence)
    if not measured.entry:
        return _Outcome(_Status.PASS, observed, "single_position_within_25pct_of_nav", evidence)
    # The prospective entry, at the decision mark net of its own taker fee; its fill is bounded exactly by the engine.
    candidate_text = observation.candidate_nav
    if candidate_text is None or mark_text is None:  # the canonical facts bind a candidate NAV to a fresh mark
        reason = f"candidate_nav_unavailable:{observation.candidate_nav_reason}"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, evidence)
    candidate_nav = Fraction(candidate_text)
    if candidate_nav <= 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "candidate_nav_not_positive", evidence)
    share = abs(measured.candidate) * Fraction(mark_text) / candidate_nav
    observed = historical_execution_render_amount(share)
    if observed is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "candidate_share_unrepresentable", evidence)
    if share > _CONCENTRATION_CAP:
        return _Outcome(_Status.FAIL, observed, "candidate_position_above_25pct_of_nav", evidence)
    return _Outcome(_Status.PASS, observed, "candidate_position_within_25pct_of_nav_and_bounded_at_its_fill", evidence)


def _gap_text(gap: int | None) -> str:
    return "unobserved" if gap is None else str(gap)


def _feed_gap(observation: _Observation) -> _Outcome:
    """NT-D01 (rule set v4): an observed gap above its bound FAILs; a PASS needs both feeds proven over the span."""

    data = observation.market_data
    if data is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "trade_and_kline_feeds_not_in_the_selected_data_contract")
    observed = f"trade_gap_ns={_gap_text(data.trade_gap_ns)};kline_gap_ns={_gap_text(data.kline_gap_ns)}"
    evidence = (*data.trade_gap_evidence, *data.kline_gap_evidence)
    if data.trade_gap_ns is not None and data.trade_gap_ns > _TRADE_GAP_NS:
        return _Outcome(_Status.FAIL, observed, "trade_stream_gap_above_60s", evidence)
    if data.kline_gap_ns is not None and data.kline_gap_ns > _KLINE_GAP_NS:
        return _Outcome(_Status.FAIL, observed, "kline_feed_gap_above_5min", evidence)
    for reason in (data.trade_gap_reason, data.kline_gap_reason):
        if reason:
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, observed, reason, evidence)
    return _Outcome(_Status.PASS, observed, "trade_and_kline_feeds_continuous_within_their_gap_bounds", evidence)


def _timestamp_divergence(observation: _Observation) -> _Outcome:
    """NT-D03 (rule set v4): native event times of the latest visible trade and L2 update, never receipt times."""

    data = observation.market_data
    if data is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "trade_stream_not_in_the_selected_data_contract")
    if data.trade_reason:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", data.trade_reason)
    book_event, book_digest = observation.book_update_event_time_ns, observation.book_update_record_digest
    if book_event is None or book_digest is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "no_order_book_update_visible_at_the_decision_instant")
    evidence = (data.trade_record_digest, book_digest)  # type: ignore[assignment]
    if book_event > observation.decision_time_ns:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "order_book_update_after_the_decision", evidence)  # type: ignore[arg-type]
    divergence = abs(data.trade_event_time_ns - book_event)  # type: ignore[operator]
    if divergence > _DIVERGENCE_NS:
        return _Outcome(_Status.FAIL, str(divergence), "trade_book_event_time_divergence_above_5s", evidence)  # type: ignore[arg-type]
    return _Outcome(_Status.PASS, str(divergence), "trade_book_event_time_divergence_within_5s", evidence)  # type: ignore[arg-type]


def _index_deviation(observation: _Observation) -> _Outcome:
    """NT-D04 (rule set v4): the latest trade price against the latest index, both proven current at ``t``."""

    data = observation.market_data
    if data is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "index_price_series_not_in_the_selected_data_contract")
    if data.trade_reason:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", data.trade_reason)
    instant = observation.decision_time_ns
    if instant - data.trade_event_time_ns > _TRADE_GAP_NS:  # type: ignore[operator]
        reason = "last_trade_not_current_beyond_the_nt_d01_60s_trade_bound"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, (data.trade_record_digest,))  # type: ignore[arg-type]
    if data.index_reason:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", data.index_reason)
    evidence = (data.trade_record_digest, data.index_record_digest)
    slot = data.index_slot_ns
    if slot is None:
        reason = "index_currency_unprovable_without_a_declared_publication_profile"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, evidence)  # type: ignore[arg-type]
    if instant >= (data.index_event_time_ns // slot + 1) * slot:  # type: ignore[operator]
        reason = "index_publication_second_elapsed_at_the_decision_instant"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, evidence)  # type: ignore[arg-type]
    index = Fraction(data.index_price)  # type: ignore[arg-type]
    deviation = abs(Fraction(data.trade_price) - index) / index  # type: ignore[arg-type]
    observed = historical_execution_render_amount(deviation)
    if observed is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "price_index_deviation_unrepresentable", evidence)  # type: ignore[arg-type]
    if deviation > _INDEX_DEVIATION:
        return _Outcome(_Status.FAIL, observed, "last_trade_deviates_from_the_index_beyond_2pct", evidence)  # type: ignore[arg-type]
    return _Outcome(_Status.PASS, observed, "last_trade_within_2pct_of_the_index", evidence)  # type: ignore[arg-type]


def _volume_anomaly(observation: _Observation) -> _Outcome:
    """NT-D05 (rule set v4): the latest completed 5-minute volume against the 30-day mean of proven-covered windows."""

    data = observation.market_data
    if data is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "volume_series_not_in_the_selected_data_contract")
    if data.volume_reason:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", data.volume_reason)
    evidence = data.volume_evidence
    baseline = Fraction(data.volume_baseline)  # type: ignore[arg-type]
    if baseline <= 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "thirty_day_mean_5min_volume_not_positive", evidence)
    mean = baseline / _BASELINE_WINDOWS
    share = Fraction(data.volume_target) / mean  # type: ignore[arg-type]
    observed = historical_execution_render_amount(share)
    if observed is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "volume_share_unrepresentable", evidence)
    if share < _VOLUME_FLOOR:
        return _Outcome(_Status.FAIL, observed, "volume_5min_below_5pct_of_the_30d_mean", evidence)
    return _Outcome(_Status.PASS, observed, "volume_5min_at_or_above_5pct_of_the_30d_mean", evidence)


def _trigger_text(ids: tuple[str, ...]) -> str:
    return "_".join(ids).lower() if ids else "none"


def _kill_switch_level(observation: _Observation) -> _Outcome:
    """NT-R01: FAIL only on a proven lower bound of KS-2 or more (rule set v5), BLOCKED otherwise, never PASS."""

    facts = observation.kill_switch
    if facts is None:  # rule sets v1-v4: exactly the earlier missing-input outcome
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "kill_switch_ladder_level_not_produced")
    evidence = (
        (facts.ladder_digest,) if facts.transition_digest is None else (facts.ladder_digest, facts.transition_digest)
    )
    if facts.level >= 2:
        reason = f"kill_switch_level_ge_2_proven_by_{_trigger_text(facts.proving_trigger_ids)}"
        return _Outcome(_Status.FAIL, str(facts.level), reason, evidence)
    reason = f"kill_switch_lower_bound_{facts.level}_unproven_{_trigger_text(facts.unproven_trigger_ids)}"
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, str(facts.level), reason, evidence)


def _kill_switch_cooldown(observation: _Observation) -> _Outcome:
    """NT-T02: BLOCKED under rule set v5 too; no absence of a cool-down is ever claimed."""

    facts = observation.kill_switch
    if facts is None:  # rule sets v1-v4: exactly the earlier missing-input outcome
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "kill_switch_cooldown_state_not_produced")
    reason = f"kill_switch_cooldown_history_unprovable_unmeasured_{_trigger_text(facts.unmeasured_trigger_ids)}"
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, (facts.ladder_digest,))


_REGIME_STATUS = {
    GovernedPaperRegimeStatus.PASS: _Status.PASS,
    GovernedPaperRegimeStatus.FAIL: _Status.FAIL,
    GovernedPaperRegimeStatus.BLOCKED: _Status.BLOCKED_ON_MISSING_INPUT,
}


def _regime(check_id: str, legacy_reason: str) -> Callable[[_Observation], _Outcome]:
    """One rule set v6 check read from the decision's regime facts; without them (rule sets v1-v5) exactly the accepted
    missing-input outcome ``legacy_reason``."""

    def evaluate(observation: _Observation) -> _Outcome:
        facts = observation.regime
        if facts is None:
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", legacy_reason)
        item = facts.reading.check(check_id)
        return _Outcome(_REGIME_STATUS[item.status], item.observed, item.reason, (facts.evidence_digest,))

    return evaluate


_ACTIVATION_STATUS = {
    GovernedPaperEdgeActivationStatus.PASS: _Status.PASS,
    GovernedPaperEdgeActivationStatus.FAIL: _Status.FAIL,
    GovernedPaperEdgeActivationStatus.COLD_START_EXCEPTED: _Status.COLD_START_EXCEPTED,
    GovernedPaperEdgeActivationStatus.BLOCKED: _Status.BLOCKED_ON_MISSING_INPUT,
}
_LEGACY_ACTIVATION = _regime("FB-ACTIVATION", "family_b_activation_not_produced")


def _activation(observation: _Observation) -> _Outcome:
    """FB-ACTIVATION: the §1.5 row B columns of the decision, with the fill rate of its own last 20 orders and the exchange
    health under rule set v15 (its price regime is FB-REGIME's); exactly the accepted regime reading otherwise. What is
    observed names the class of a defined fill rate beside its leg; the condition as a whole has none while X-H1 is open."""

    facts = observation.own_history
    if facts is None:
        return _LEGACY_ACTIVATION(observation)
    fill_rate = governed_paper_fill_rate_activation_leg(
        facts.reading.check(GovernedPaperOwnHistoryCheckName.FILL_RATE_20), _excepted_classes(observation)
    )
    found = compose_governed_paper_edge_activation((facts.market_state, fill_rate, facts.exchange_health))
    observed = ";".join(
        f"{item.name.value}={item.status.value}"
        + ("" if item.execution_class is None else f":{item.execution_class.value}")
        for item in found.legs
    )
    evidence = (observation.regime.evidence_digest, facts.evidence_digest)  # type: ignore[union-attr]
    return _Outcome(_ACTIVATION_STATUS[found.status], observed, found.reason, evidence)


# --- rule set v7: the §1.29 system state, the §1.27 INTRADAY stop and limits, and SCALE-1 --------------------------------


def governed_paper_entry_safety_system_state_reading(
    observation: GovernedPaperEntrySafetyObservation,
) -> GovernedPaperSystemStateReading:
    """The §1.29 proven lower bound of one rule set v7 decision, derived from its own observation (pure).

    S1 and S2 read the decision's kill-switch facts: its proven level, and the drawdown triggers 2 and 11 proven at the
    decision (a trigger outside ``unproven_trigger_ids`` is proven TRUE there; neither is ever not applicable). S4 and S5
    read the statuses of this very observation's NT-D and NT-X checks, evaluated by the same functions the gate records.
    S10 reads the governed latency against its tier budget, and S8 the single-instrument fact.
    """

    facts = observation.kill_switch
    if facts is None:
        raise _fail("observation_malformed:system_safety_without_the_kill_switch_facts")
    by_id = {item.check_id: item for item in _CHECKS}

    def status_of(check_id: str) -> str:
        """An exception of rule set v15 says nothing about the condition itself, which stays unknown here."""

        status = by_id[check_id].evaluate(observation).status
        return (_Status.BLOCKED_ON_MISSING_INPUT if status is _Status.COLD_START_EXCEPTED else status).value

    risk: dict[str, object] = {}
    if observation.risk is not None:  # rule set v10: S3 (C-11) and S6 (L-8) from the decision's RECORD B reading
        reading = observation.risk.reading
        risk = {
            "risk_measured": True,
            "cvar_severity": None if reading.cvar_severity is None else Fraction(reading.cvar_severity),
            "cvar_reason": reading.cvar_severity_reason,
            "liquidity_severity": None if reading.liquidity_severity is None else Fraction(reading.liquidity_severity),
            "liquidity_reason": reading.liquidity_severity_reason,
        }
    return derive_governed_paper_system_state_reading(
        decision_sequence=observation.decision_sequence,
        decision_time_ns=observation.decision_time_ns,
        kill_switch_level=facts.level,
        drawdown_beyond_10pct_proven="T2" not in facts.unproven_trigger_ids,
        drawdown_beyond_15pct_proven="T11" not in facts.unproven_trigger_ids,
        data_statuses=tuple((name, status_of(name)) for name in _DATA_CHECK_IDS),
        execution_statuses=tuple((name, status_of(name)) for name in _EXECUTION_CHECK_IDS),
        latency_ns=observation.latency_ns,
        latency_budget_ns=_TIER_LATENCY_BUDGET_NS.get(observation.latency_tier_id),
        single_instrument_portfolio=observation.single_instrument_portfolio,
        **risk,  # type: ignore[arg-type]
    )


def _system_state(observation: _Observation) -> _Outcome:
    """SYSTEM-STATE (rule set v7): FAIL on a proven state above SS-0 (Family B is T1), otherwise BLOCKED; never PASS."""

    reading = governed_paper_entry_safety_system_state_reading(observation)
    state = governed_paper_system_state_id(reading)
    observed = f"lower_bound={state};shs_upper_bound={reading.shs_upper_bound}"
    evidence = (reading.reading_digest,)
    if reading.state_lower_bound >= 1:
        reason = f"system_state_at_least_{state.lower()}_proven_by_{reading.state_reason}_family_b_t1_needs_ss0"
        return _Outcome(_Status.FAIL, observed, reason, evidence)
    unmeasured = "_".join(reading.unmeasured_signal_ids).lower()
    reason = f"ss0_unprovable_signals_{unmeasured}_have_no_reading_and_no_signal_has_an_upper_bound"
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, observed, reason, evidence)


def _system_state_check(observation: _Observation) -> _Outcome:
    """SYSTEM-STATE: the §1.29 lower bound under rule set v7, exactly the accepted rule set v6 reading otherwise."""

    if observation.system_safety:
        return _system_state(observation)
    return _regime("SYSTEM-STATE", "system_state_not_produced")(observation)


def _initial_stop(observation: _Observation) -> _Outcome:
    """HZ-STOP (rule set v7, CL2-10): PASS only when the engine applies the §1.27/§8.3 initial stop beside the §1.9 stop."""

    if not observation.protection_present:
        return _Outcome(
            _Status.BLOCKED_PROTECTION_UNREPRESENTABLE,
            "",
            "intraday_initial_stop_not_representable_on_the_selected_path",
        )
    if not observation.protective_window_covers or observation.protective_authority_digest is None:
        return _Outcome(_Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", _HORIZON_NOT_COVERED)
    if not observation.initial_stop_represented:
        reason = "intraday_initial_stop_not_represented_by_the_position_management_policy"
        return _Outcome(_Status.BLOCKED_PROTECTION_UNREPRESENTABLE, "", reason)
    if not observation.atr_available or observation.atr_value is None or observation.atr_window_digest is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", f"atr_4h_unavailable:{observation.atr_reason}")
    evidence = (observation.protective_authority_digest, observation.atr_window_digest)
    reason = "nearer_of_the_1_5pct_initial_stop_and_the_atr_4h_stop_enforced_by_the_engine"
    return _Outcome(_Status.PASS, _render_threshold(INITIAL_STOP_FRACTION), reason, evidence)


def _horizon_limits(observation: _Observation) -> _Outcome:
    """HZ-LIMITS (rule set v7, CL2-9): the §1.27 INTRADAY limits; FAIL on a proven breach, otherwise BLOCKED.

    The single position is NT-R04's own measurement (the current share at the fresh mark, then an entry candidate's share
    at the mark net of its own taker fee) against the stricter INTRADAY 8%. On the single-instrument paper portfolio the
    total exposure is that one position (so 40% never binds before 8%) and at most one position is open (so 8 concurrent
    never binds). The 20 trades per day has no defined reading of a trade or of the day, so the check never passes.
    """

    measured = _measured_portfolio(observation, "portfolio_position_not_measured_at_the_decision_instant")
    if isinstance(measured, _Outcome):
        return measured
    evidence = measured.evidence
    nav_text, mark_text = observation.portfolio_nav, observation.portfolio_mark_price
    if nav_text is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", _nav_unavailable(observation), evidence)
    nav = Fraction(nav_text)
    if nav <= 0:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "nav_not_positive", evidence)
    share = Fraction(0) if mark_text is None else abs(measured.quantity) * Fraction(mark_text) / nav
    observed = historical_execution_render_amount(share)
    if observed is None:
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "position_share_unrepresentable", evidence)
    if share > _HORIZON_POSITION_CAP:
        return _Outcome(_Status.FAIL, observed, "single_position_above_the_intraday_8pct_of_nav", evidence)
    if measured.entry:
        candidate_text = observation.candidate_nav
        if candidate_text is None or mark_text is None:
            reason = f"candidate_nav_unavailable:{observation.candidate_nav_reason}"
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, evidence)
        candidate_nav = Fraction(candidate_text)
        if candidate_nav <= 0:
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "candidate_nav_not_positive", evidence)
        share = abs(measured.candidate) * Fraction(mark_text) / candidate_nav
        observed = historical_execution_render_amount(share)
        if observed is None:
            return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "candidate_share_unrepresentable", evidence)
        if share > _HORIZON_POSITION_CAP:
            return _Outcome(_Status.FAIL, observed, "candidate_position_above_the_intraday_8pct_of_nav", evidence)
    if observation.risk is None:  # rule sets v7-v9: no reading of the turnover limit exists
        reason = "intraday_turnover_of_20_trades_per_day_has_no_defined_reading"
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, observed, reason, evidence)
    # rule set v10, T-5: HZ-LIMITS passes iff both 8% shares hold and T-4 (HZ_TURNOVER_INTRADAY_V1) passes
    turnover = _risk_outcome(observation, "HZ-TURNOVER")
    observed = f"share={observed};{turnover.observed}" if turnover.observed else f"share={observed}"
    evidence = (*evidence, *turnover.evidence)
    if turnover.status is _Status.FAIL:
        return _Outcome(_Status.FAIL, observed, f"intraday_turnover_{turnover.reason}", evidence)
    if turnover.status is _Status.PASS:
        reason = f"single_position_within_the_intraday_8pct_and_intraday_turnover_{turnover.reason}"
        return _Outcome(_Status.PASS, observed, reason, evidence)
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, observed, f"intraday_turnover_{turnover.reason}", evidence)


def _scale(observation: _Observation) -> _Outcome:
    """SCALE-1 (rule set v7, CL2-11): FAIL on any allocation multiplier proven below 1, otherwise BLOCKED; never PASS.

    The reserved entry size is fixed, so no reduced allocation is representable: an entry is admissible only when every
    multiplier is proven 1. The proven ones read here are the §9.2 kill-switch multiplier (0.5 at KS-1, 0 from KS-2),
    the §1.16 halving of the position size above twice the tier latency budget and the §1.29 allocation of a state above
    SS-0. The §1.6 health multiplier needs an edge health score of at least 0.70, which nothing produces.
    """

    facts = observation.kill_switch
    if facts is None:  # pragma: no cover - rule set v7 always carries the kill-switch facts
        return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", "kill_switch_lower_bound_not_produced")
    if facts.level >= 1:
        reason = f"kill_switch_lower_bound_ks_{facts.level}_allocation_multiplier_below_1"
        return _Outcome(_Status.FAIL, str(facts.level), reason, (facts.ladder_digest,))
    budget = _TIER_LATENCY_BUDGET_NS.get(observation.latency_tier_id)
    if budget is not None and observation.latency_ns > _SIZE_HALVING_LATENCY_MULTIPLE * budget:
        reason = "latency_above_2x_the_tier_budget_halves_the_position_size"
        return _Outcome(_Status.FAIL, str(observation.latency_ns), reason)
    reading = governed_paper_entry_safety_system_state_reading(observation)
    if reading.state_lower_bound >= 1:
        state = governed_paper_system_state_id(reading)
        reason = f"system_state_at_least_{state.lower()}_reduces_the_allocation"
        return _Outcome(_Status.FAIL, state, reason, (reading.reading_digest,))
    reason = (
        "allocation_multipliers_unproven_edge_health_meta_layer_crowding_capacity_regime_dimensions_margin_and_kelly"
    )
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, "", reason, (facts.ladder_digest, reading.reading_digest))


# --- rule set v8: ENVELOPE_FIT, SCALE-1 under A9' and the CTR depth cap ---------------------------------------------------

_SIZING_STATUS = {
    "PASS": _Status.PASS,
    "FAIL": _Status.FAIL,
    "BLOCKED": _Status.BLOCKED_ON_MISSING_INPUT,
}
_PROVEN_ONE, _PROVEN_BELOW_ONE, _UNPROVEN = "PROVEN_ONE", "PROVEN_BELOW_ONE", "UNPROVEN"
_COLD_START = "COLD_START_EXCEPTED"  # rule set v12: a term undefined only for covered missing own history (KD-13)


def _sizing_facts(observation: _Observation) -> GovernedPaperEntrySafetySizing:
    facts = observation.sizing
    if facts is None:  # pragma: no cover - the rule set v8 checks are evaluated only on a decision with sizing facts
        raise _fail("observation_malformed:sizing_check_without_sizing_facts")
    return facts


def _envelope_fit(observation: _Observation) -> _Outcome:
    """ENVELOPE-FIT (rule set v8, §4.6) at the decision instant, read from the decision's derived sizing reading. An
    INCUBATION_MEMBER within its envelope (rule set v15) is excepted only while the record is ACTIVE at the decision."""

    reading = _sizing_facts(observation).reading
    status = _SIZING_STATUS.get(reading.envelope_status.value, _Status.BLOCKED_ON_MISSING_INPUT)
    if reading.envelope_status is GovernedPaperEnvelopeFitStatus.COLD_START_EXCEPTED and _incubating(observation):
        status = _Status.COLD_START_EXCEPTED
    return _Outcome(
        status,
        reading.envelope_observed,
        reading.envelope_reason,
        (reading.reading_digest,),
    )


def _ctr_depth(observation: _Observation) -> _Outcome:
    """CTR-DEPTH (rule set v8, §5) at the decision instant, read from the decision's derived sizing reading."""

    reading = _sizing_facts(observation).reading
    return _Outcome(
        _SIZING_STATUS[reading.depth_status.value],
        reading.depth_observed,
        reading.depth_reason,
        (reading.reading_digest,),
    )


def _own_history_term(
    observation: _Observation, name: GovernedPaperOwnHistoryCheckName, *, below: str, legacy: str
) -> tuple[str, str]:
    """One SCALE-1 multiplier the own history decides (rule set v15): 1, below 1, cold-start excepted, or unproven."""

    facts = observation.own_history
    if facts is None:
        return _UNPROVEN, legacy
    check = facts.reading.check(name)
    if check.excepted_by(_excepted_classes(observation)):
        return _COLD_START, check.reason
    if check.status is GovernedPaperOwnHistoryCheckStatus.FAIL:
        return _PROVEN_BELOW_ONE, below
    return _PROVEN_ONE if check.status is GovernedPaperOwnHistoryCheckStatus.PASS else _UNPROVEN, check.reason


def governed_paper_entry_safety_a9_multipliers(
    observation: GovernedPaperEntrySafetyObservation,
) -> tuple[tuple[str, str, str], ...]:
    """The SCALE-1 state-triggered multiplier inventory of one rule set v8 decision under A9' (§4.7), in order.

    Each entry is ``(term, status, reason)`` with status PROVEN_ONE, PROVEN_BELOW_ONE, UNPROVEN or (rule set v12 on)
    COLD_START_EXCEPTED, derived from the decision's own facts. The meta-layer weight is not a term: A9' replaces it by
    ENVELOPE_FIT. Pure.
    """

    facts = observation.kill_switch
    if facts is None or observation.sizing is None:
        raise _fail("observation_malformed:a9_multipliers_need_the_rule_set_v8_facts")
    budget = _TIER_LATENCY_BUDGET_NS.get(observation.latency_tier_id)
    reading = governed_paper_entry_safety_system_state_reading(observation)
    if facts.level >= 1:
        kill_switch = (_PROVEN_BELOW_ONE, f"kill_switch_lower_bound_ks_{facts.level}")
    else:
        kill_switch = (_UNPROVEN, "kill_switch_level_ks_0_never_proven")
    if budget is None:
        latency = (_UNPROVEN, "latency_tier_budget_unknown")
    elif observation.latency_ns > _SIZE_HALVING_LATENCY_MULTIPLE * budget:
        latency = (_PROVEN_BELOW_ONE, "latency_above_2x_the_tier_budget")
    else:
        latency = (_PROVEN_ONE, "latency_within_2x_the_tier_budget")
    if reading.state_lower_bound >= 1:
        state = (_PROVEN_BELOW_ONE, f"system_state_at_least_{governed_paper_system_state_id(reading).lower()}")
    else:
        state = (_UNPROVEN, "system_state_ss0_never_proven")
    if "T11" not in facts.unproven_trigger_ids:
        drawdown = (_PROVEN_BELOW_ONE, "combined_drawdown_beyond_15pct_proven")
    else:
        drawdown = (_UNPROVEN, "combined_drawdown_absence_unproven")
    if observation.single_instrument_portfolio:
        correlation = (_PROVEN_ONE, "single_sleeve_paper_portfolio_has_no_second_edge")
    else:
        correlation = (_UNPROVEN, "edge_return_correlation_not_measured")
    kelly_facts = observation.kelly
    if kelly_facts is None:  # rule sets v8-v10: no Kelly reading exists
        kelly = (_UNPROVEN, "kelly_fit_pending_items_5_1_and_5_2")
    elif kelly_facts.reading.status is GovernedPaperKellyStatus.PASS:
        kelly = (_PROVEN_ONE, "kelly_fit_proven_at_the_r4_fraction")
    elif kelly_facts.reading.status is GovernedPaperKellyStatus.FAIL:
        # KD-0 C-2: the Kelly-bounded size is proven below the fixed unit, which is refused, never resized
        kelly = (_PROVEN_BELOW_ONE, kelly_facts.reading.reason.lower())
    else:
        kelly = (_UNPROVEN, kelly_facts.reading.reason.lower())
    incubation = observation.incubation
    if (
        incubation is not None
        and incubation.reading.state is GovernedPaperIncubationState.ACTIVE
        and incubation.reading.u5 is GovernedPaperIncubationCoverage.COLD_START_EXCEPTED
    ):
        kelly = (_COLD_START, incubation.reading.u5_reason)
    alpha = _own_history_term(
        observation,
        GovernedPaperOwnHistoryCheckName.EDGE_HEALTH_AT_LEAST_0_70,
        below="edge_health_score_below_0_70",
        legacy="edge_health_score_not_produced",
    )
    decay = _own_history_term(
        observation,
        GovernedPaperOwnHistoryCheckName.NO_DECAY_ALERT,
        below="decay_alert_de_weight",
        legacy="decay_alert_not_produced",
    )
    return (
        ("edge_health_alpha_1_6", *alpha),
        ("de_weight_1_7", *decay),
        ("correlation_halving_1_7", *correlation),
        ("combined_drawdown_reduction_1_7", *drawdown),
        ("kill_switch_9_2", *kill_switch),
        ("latency_1_16", *latency),
        ("system_state_1_29", *state),
        ("crowding_1_11", _UNPROVEN, "crowding_not_produced"),
        ("capacity_tier_1_15", _UNPROVEN, "edge_capacity_not_produced"),
        (
            "regime_dimensions_and_leverage_1_17_0_2",
            _UNPROVEN,
            "funding_leverage_and_liquidity_dimensions_not_produced",
        ),
        ("calibration_1_24", _UNPROVEN, "ewma_execution_calibration_pending_hd_07"),
        ("margin_and_dtl_1_26", _UNPROVEN, "margin_and_dtl_bands_not_modeled"),
        ("kelly_fit_1_28", *kelly),
    )


def _scale_a9(observation: _Observation) -> _Outcome:
    """SCALE-1 under A9' (rule set v8, §4.7): ENVELOPE_FIT replaces the meta-layer term; every other term is kept.

    FAIL on any multiplier proven below 1 (the rule set v7 readings first, with their accepted reasons) or on an
    ENVELOPE_FIT FAIL; PASS only on an ENVELOPE_FIT PASS with every multiplier proven 1 and the Kelly fit proven, which
    no reading here can prove; BLOCKED otherwise. A proven multiplier below 1 refuses the entry: the fixed unit is never
    downsized. Under an ACTIVE record (rule set v12 on) it is COLD_START_EXCEPTED when every term that is not proven is
    excepted, ENVELOPE_FIT included.
    """

    v7 = _scale(observation)
    if v7.status is _Status.FAIL:  # the accepted rule set v7 FAIL dominates, with its reason
        return v7
    sizing = _sizing_facts(observation).reading
    terms = governed_paper_entry_safety_a9_multipliers(observation)
    kelly = observation.kelly
    incubation = observation.incubation
    evidence = (
        *v7.evidence,
        sizing.reading_digest,
        *(() if kelly is None else (kelly.reading.reading_digest, kelly.evidence_digest)),
        *(() if incubation is None else (incubation.reading.reading_digest,)),
        *(() if observation.own_history is None else (observation.own_history.evidence_digest,)),
    )
    below = [term for term in terms if term[1] == _PROVEN_BELOW_ONE]
    if below:
        name, _, why = below[0]
        return _Outcome(_Status.FAIL, name, f"{why}_reduces_the_allocation", evidence)
    if sizing.envelope_status is GovernedPaperEnvelopeFitStatus.FAIL:
        return _Outcome(
            _Status.FAIL, "ENVELOPE_FIT=FAIL", f"envelope_fit_fail_under_a9_prime:{sizing.envelope_reason}", evidence
        )
    unproven = [term[0] for term in terms if term[1] not in (_PROVEN_ONE, _COLD_START)]
    excepted = [term[0] for term in terms if term[1] == _COLD_START]
    fit = _envelope_fit(observation).status
    observed = f"ENVELOPE_FIT={sizing.envelope_status.value}"
    if fit is _Status.COLD_START_EXCEPTED:
        excepted.insert(0, "envelope_fit")
    elif fit is not _Status.PASS:
        unproven.insert(0, "envelope_fit")
    if not unproven:  # no reading of the calibration, margin, crowding or capacity terms exists outside a test control
        if excepted:  # rule set v12 on: everything else is proven and an ACTIVE record covers what is open
            return _Outcome(_Status.COLD_START_EXCEPTED, observed, "a9_prime_cold_start_excepted", evidence)
        return _Outcome(_Status.PASS, observed, "a9_prime_every_term_proven", evidence)
    reason = f"a9_prime_unproven_{'_'.join(unproven)}"
    return _Outcome(_Status.BLOCKED_ON_MISSING_INPUT, observed, reason, evidence)


_D, _R, _M, _E, _X, _T, _B = (
    _Family.DATA,
    _Family.RISK,
    _Family.REGIME,
    _Family.EDGE,
    _Family.EXECUTION,
    _Family.TEMPORAL,
    _Family.FAMILY_B,
)
_CHECKS: tuple[_Check, ...] = (
    _Check(
        "NT-D01",
        _D,
        "PRDV4 §1.21 NT-D01 OHLCV feed gap",
        "trade_stream_gap_gt_60s_or_kline_gap_gt_5min",
        _feed_gap,
    ),
    _Check("NT-D02", _D, "PRDV4 §1.21 NT-D02 order book stale", "last_l2_update_age_gt_10s", _book_staleness),
    _Check(
        "NT-D03",
        _D,
        "PRDV4 §1.21 NT-D03 trade/book timestamp divergence",
        "abs_trade_book_timestamp_divergence_gt_5s",
        _timestamp_divergence,
    ),
    _Check(
        "NT-D04",
        _D,
        "PRDV4 §1.21 NT-D04 price vs index deviation",
        "abs_price_minus_index_over_index_gt_2pct",
        _index_deviation,
    ),
    _Check(
        "NT-D05",
        _D,
        "PRDV4 §1.21 NT-D05 volume anomaly",
        "volume_5min_lt_5pct_of_the_30d_mean_5min_volume",
        _volume_anomaly,
    ),
    _Check(
        "NT-R01",
        _R,
        "PRDV4 §1.21 NT-R01 kill-switch active (§1.19)",
        "kill_switch_level_ge_2",
        _kill_switch_level,
    ),
    _Check(
        "NT-R02",
        _R,
        "PRDV4 §1.21 NT-R02 daily loss limit",
        "intraday_pnl_over_nav_lt_minus_2pct",
        _daily_loss,
    ),
    _Check(
        "NT-R03",
        _R,
        "PRDV4 §1.21 NT-R03 open risk cap",
        "sum_position_risk_over_equity_gt_4pct",
        _open_risk,
    ),
    _Check(
        "NT-R04",
        _R,
        "PRDV4 §1.21 NT-R04 position concentration",
        "any_position_gt_25pct_of_nav",
        _concentration,
    ),
    _Check(
        "NT-R05",
        _R,
        "PRDV4 §1.21 NT-R05 CVaR budget exhausted (§1.18)",
        "portfolio_cvar99_ge_5pct_of_nav",
        _risk_check("NT-R05", "portfolio_cvar99_not_produced"),
    ),
    _Check(
        "NT-R06",
        _R,
        "PRDV4 §1.21 NT-R06 margin utilization",
        "used_margin_gt_80pct_of_available",
        _missing("margin_utilization_not_modeled"),
    ),
    _Check(
        "NT-M01",
        _M,
        "PRDV4 §1.21 NT-M01 liquidity regime CRISIS (§1.17)",
        "liq_lt_0.15_sustained_gt_30min",
        _risk_check("NT-M01", "liquidity_regime_not_produced"),
    ),
    _Check(
        "NT-M02",
        _M,
        "PRDV4 §1.21 NT-M02 leverage regime EXTREME (§1.17)",
        "open_interest_over_market_cap_gt_0.10",
        _missing("open_interest_and_market_cap_not_in_the_selected_data_contract"),
    ),
    _Check(
        "NT-M03",
        _M,
        "PRDV4 §1.21 NT-M03 regime transition in progress",
        "any_regime_dimension_in_its_hysteresis_window",
        _regime("NT-M03", "regime_hysteresis_state_not_produced"),
    ),
    _Check(
        "NT-M04",
        _M,
        "PRDV4 §1.21 NT-M04 correlation breakdown",
        "mean_pairwise_correlation_gt_0.85",
        _correlation,
    ),
    _Check(
        "NT-E01",
        _E,
        "PRDV4 §1.21 NT-E01 edge health score (§1.6)",
        "edge_health_score_lt_0.30",
        _own_history(
            GovernedPaperOwnHistoryCheckName.EDGE_HEALTH_AT_LEAST_0_30, "edge_health", "edge_health_score_not_produced"
        ),
    ),
    _Check("NT-E02", _E, "PRDV4 §1.21 NT-E02 edge in DISABLED state", "edge_state_machine_disabled", _edge_state),
    _Check(
        "NT-E03",
        _E,
        "PRDV4 §1.21 NT-E03 edge capacity RED (§1.15)",
        "utilization_ge_80pct_of_kmax",
        _missing("edge_capacity_kmax_and_utilization_not_produced"),
    ),
    _Check(
        "NT-E04",
        _E,
        "PRDV4 §1.21 NT-E04 no valid edge for asset",
        "zero_edges_with_edge_health_score_gt_0.50",
        _valid_edge,
    ),
    _Check(
        "NT-X01",
        _X,
        "PRDV4 §1.21 NT-X01 latency breach (§1.16)",
        "latency_gt_5x_the_tier_budget_t1_100ms",
        _latency,
    ),
    _Check(
        "NT-X02",
        _X,
        "PRDV4 §1.21 NT-X02 fill rate degradation",
        "last_10_orders_fill_rate_lt_50pct",
        _own_history(
            GovernedPaperOwnHistoryCheckName.FILL_RATE_10,
            "fill_rate_10",
            "exchange_order_fill_rate_not_observable_on_the_paper_path",
        ),
    ),
    _Check(
        "NT-X03",
        _X,
        "PRDV4 §1.21 NT-X03 spread anomaly",
        "spread_gt_3x_the_30d_median",
        _risk_check("NT-X03", "thirty_day_median_spread_needs_proven_complete_book_coverage"),
    ),
    _Check(
        "NT-X04",
        _X,
        "PRDV4 §1.21 NT-X04 exchange maintenance",
        "scheduled_or_detected_maintenance_window",
        _missing("exchange_maintenance_schedule_not_produced"),
    ),
    _Check("NT-T01", _T, "PRDV4 §1.21 NT-T01 system startup", "first_5min_after_the_engine_start", _startup),
    _Check(
        "NT-T02",
        _T,
        "PRDV4 §1.21 NT-T02 post-kill-switch cool-down (§1.19)",
        "inside_the_kill_switch_cooldown",
        _kill_switch_cooldown,
    ),
    _Check(
        "NT-T03",
        _T,
        "PRDV4 §1.21 NT-T03 high-impact event window",
        "within_15min_of_a_known_macro_event",
        _missing("macro_event_calendar_not_produced"),
    ),
    _Check(
        "FB-TREND",
        _B,
        "PRDV4 §1.9 trend filter",
        "funding_extreme_and_trend_strength_aligned_ts_gt_1.5",
        _family_b(_regime("FB-TREND", "trend_strength_ema_atr_construction_not_defined_or_produced")),
    ),
    _Check(
        "FB-REGIME",
        _B,
        "PRDV4 §1.9 regime filter",
        "regime_not_range_or_high_vol_or_crisis",
        _family_b(_regime("FB-REGIME", "regime_state_not_produced")),
    ),
    _Check(
        "FB-REGIME-COOLDOWN",
        _B,
        "PRDV4 §1.9 regime filter transition cooldown",
        "trending_within_the_last_4h_suppresses_4h",
        _family_b(_regime("FB-REGIME-COOLDOWN", "trending_regime_history_not_produced")),
    ),
    _Check(
        "FB-ANTITREND",
        _B,
        "PRDV4 §1.9 anti-trend protection",
        "short_with_r4h_gt_plus_2pct_or_long_with_r4h_lt_minus_2pct",
        _family_b(_anti_trend),
    ),
    _Check(
        "FB-MAX-HOLD",
        _B,
        "PRDV4 §1.9 position management maximum holding period",
        "maximum_holding_period_24h",
        _family_b(_max_hold),
    ),
    _Check(
        "FB-STOP",
        _B,
        "PRDV4 §1.9 position management mandatory stop",
        "stop_at_1.5x_atr4h_from_entry",
        _family_b(_stop),
    ),
    _Check(
        "FB-STOP-TIGHTENING",
        _B,
        "PRDV4 §1.9 position management time-decay stop",
        "stop_tightened_by_20pct_every_8h",
        _family_b(_tightening),
    ),
)
# Rule set v6 only: evaluated after every check above, and only on a decision that carries regime facts.
_REGIME_CHECKS: tuple[_Check, ...] = (
    _Check(
        "FB-ACTIVATION",
        _B,
        "PRDV4 §1.5 edge activation matrix row B",
        "volatility_med_or_high_liquidity_deep_normal_or_thin_spread_stable_or_widening_execution_optimal_or_degraded",
        _family_b(_activation),
    ),
    _Check(
        "FB-REGIME-CELL",
        _B,
        "PRDV4 §1.17 regime tensor permission (no explicit permission means NO TRADE)",
        "the_cell_is_one_of_the_90_declared_family_b_cells",
        _family_b(_regime("FB-REGIME-CELL", "family_b_regime_cell_not_produced")),
    ),
    _Check(
        "SYSTEM-STATE",
        _B,
        "PRDV4 §1.29 global system state (Family B is T1, §1.16)",
        "system_state_ss0_normal",
        _family_b(_system_state_check),
    ),
)
# Rule set v7 only: evaluated after every check above, and only on a decision that carries the system-safety flag.
_SYSTEM_SAFETY_CHECKS: tuple[_Check, ...] = (
    _Check(
        "HZ-STOP",
        _B,
        "PRDV4 §1.27/§8.3 INTRADAY initial stop (CL2-10: the nearer stop binds)",
        "stop_loss_1.5pct_from_entry_the_nearer_of_the_initial_and_atr_stops_binds",
        _family_b(_initial_stop),
    ),
    _Check(
        "HZ-LIMITS",
        _B,
        "PRDV4 §1.27 INTRADAY per-horizon position limits (CL2-9)",
        "single_position_gt_8pct_or_total_exposure_gt_40pct_of_nav_or_more_than_8_positions_or_more_than_20_trades_per_day",
        _family_b(_horizon_limits),
    ),
    _Check(
        "SCALE-1",
        _B,
        "PRDV4 §1.5-§1.7, §1.11, §1.15-§1.19, §1.26, §1.28, §1.29 and §9 allocation multipliers (CL2-11: fail-closed)",
        "every_allocation_multiplier_proven_1",
        _family_b(_scale),
    ),
)
# Rule set v8 only: evaluated after every rule set v6 check, in place of the rule set v7 tail, and only on a decision that
# carries sizing facts. HZ-STOP and HZ-LIMITS are rule set v7's own checks; SCALE-1 is read under A9'.
_SIZING_CHAIN_CHECKS: tuple[_Check, ...] = (
    _SYSTEM_SAFETY_CHECKS[0],
    _SYSTEM_SAFETY_CHECKS[1],
    _Check(
        "ENVELOPE-FIT",
        _B,
        "PRDV4 §1.7 ALLOCATION_ENVELOPE_V1 ENVELOPE_FIT (D9; approved companion §4.6)",
        "member_usage_le_weight_times_nav_non_member_usage_zero_any_eligibility_usage_le_0_40_nav",
        _family_b(_envelope_fit),
    ),
    _Check(
        "SCALE-1",
        _B,
        "PRDV4 §1.6, §1.7, §1.11, §1.15-§1.17, §1.24, §1.26, §1.28, §1.29 and §9.2 allocation multipliers under A9' "
        "(amends CL2-11; FCD-07; approved companion §4.7)",
        "envelope_fit_pass_every_state_triggered_multiplier_proven_1_and_the_kelly_fit_proven",
        _family_b(_scale_a9),
    ),
    _Check(
        "CTR-DEPTH",
        _B,
        "PRDV4 §1.12 Mechanism 2 and §7.2 depth cap with the §1.2 A.4 CTR adjustment (D15; CTR_SOURCE_QUALIFICATION_V1; "
        "approved companion §5)",
        "order_quantity_lt_0.02_alpha_ctr_visible_depth_within_5bps_of_mid",
        _family_b(_ctr_depth),
    ),
)


def _protective_ledger_check(observation: _Observation) -> _Outcome:
    """PROTECTIVE-LEDGER (rule set v9 on): FAIL while a v2 obligation is open or a proven integrity trigger halts every
    exposure increase at ``t``; otherwise PASS. Read from the decision's derived ledger facts."""

    facts = observation.protective_ledger
    if facts is None:  # pragma: no cover - the rule set v9 check is evaluated only on a decision with ledger facts
        raise _fail("observation_malformed:protective_ledger_check_without_ledger_facts")
    if facts.halted:
        return _Outcome(
            _Status.FAIL, "HALTED", "proven_integrity_trigger_halts_every_exposure_increase", (facts.evidence_digest,)
        )
    if facts.open_obligation_ids:
        return _Outcome(
            _Status.FAIL,
            str(len(facts.open_obligation_ids)),
            "v2_protective_obligation_open_entries_refused",
            (facts.evidence_digest, *facts.open_obligation_ids),
        )
    return _Outcome(_Status.PASS, "0", "no_v2_obligation_open_and_no_integrity_halt", (facts.evidence_digest,))


# Rule set v14 states the same check over the lifecycle ledger.
_LIFECYCLE_LEDGER_CLAUSE = (
    "PRDV4 §1.19, §1.29 S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1 (unified protective doctrine OB-4; approved companion §6.1 and "
    "§6.6 step 5; §1.19 KS-4 and §1.29 HALT engine disable)"
)
# Rule set v9 only: rule set v8's tail with PROTECTIVE-LEDGER appended, only on a decision that carries ledger facts.
_PROTECTIVE_LEDGER_CHECKS: tuple[_Check, ...] = (
    *_SIZING_CHAIN_CHECKS,
    _Check(
        "PROTECTIVE-LEDGER",
        _R,
        "PRDV4 §1.19 D10 D11, §1.29 D13 D14 PROTECTIVE_OBLIGATION_LEDGER_V2 (approved companion §6.1 and §6.6 step 5; "
        "§1.19 KS-4 and §1.29 HALT engine disable)",
        "no_v2_obligation_open_after_the_instants_child_derivation_and_no_proven_integrity_halt",
        _protective_ledger_check,
    ),
)
# Rule set v10 only: rule set v9's tail with the RECORD B §1.18, §1.27 (HZB-1) and §7.2 checks appended, only on a decision
# that carries risk facts. NT-R03, NT-R05, NT-M01, NT-X03 and HZ-LIMITS read the same facts in place.
_RISK_MEASUREMENT_CHECKS: tuple[_Check, ...] = (
    *_PROTECTIVE_LEDGER_CHECKS,
    _Check(
        "HZ-CVAR",
        _B,
        "PRDV4 §1.27 HZB-1 per-horizon §1.18 CVaR99 limit: the INTRADAY 40% share of 5% of NAV per day (RECORD B C-12)",
        "intraday_horizon_cvar99_ge_2pct_of_nav",
        _family_b(_risk_tail("HZ-CVAR")),
    ),
    _Check(
        "EDGE-CVAR",
        _R,
        "PRDV4 §1.18 per-edge CVaR budget (RECORD B C-13; FCD-17 and H^(e) pending)",
        "edge_cvar99_above_its_budget",
        _risk_tail("EDGE-CVAR"),
    ),
    _Check(
        "MARGINAL-CVAR",
        _R,
        "PRDV4 §1.18 marginal CVaR (RECORD B C-14; the edge budget is undefined)",
        "delta_cvar99_gt_half_the_edge_budget",
        _risk_tail("MARGINAL-CVAR"),
    ),
    _Check(
        "STRESS-HV",
        _R,
        "PRDV4 §1.18 high-vol stress CVaR99 (RECORD B C-15)",
        "1_5_times_cvar99_ge_8pct_of_nav",
        _risk_tail("STRESS-HV"),
    ),
    _Check(
        "STRESS-CORR",
        _R,
        "PRDV4 §1.18 correlation breakdown stress CVaR99 (RECORD B C-16)",
        "correlation_stress_cvar99_ge_8pct_of_nav",
        _risk_tail("STRESS-CORR"),
    ),
    _Check(
        "STRESS-LIQ",
        _R,
        "PRDV4 §1.18 liquidity crisis stress CVaR99, depth x 0.2 (RECORD B C-17 with LS-A)",
        "cvar99_plus_the_stressed_exit_cost_over_nav_ge_8pct_or_the_holding_cannot_fill",
        _risk_tail("STRESS-LIQ"),
    ),
    _Check(
        "OB-SPREAD",
        _X,
        "PRDV4 §7.2 order-book-driven entry spread validation (RECORD B X-5)",
        "spread_ge_3x_the_30d_median",
        _risk_tail("OB-SPREAD"),
    ),
)


def governed_paper_entry_safety_rule_set(  # noqa: PLR0913
    *,
    protective: bool = False,
    portfolio: bool = False,
    market_data: bool = False,
    kill_switch: bool = False,
    regime: bool = False,
    system_safety: bool = False,
    sizing_chain: bool = False,
    protective_ledger: bool = False,
    risk_measurement: bool = False,
    kelly: bool = False,
    incubation: bool = False,
    protective_lifecycle: bool = False,
    own_history: bool = False,
) -> dict[str, object]:
    """The rule set this module evaluates: every check, in order, with its PRDV4 clause and published threshold.

    ``protective=True`` is rule set v2: the same checks, with the §1.9 position-management gates evaluated against the
    protective context of ``PROTECTIVE_POSITION_LIFECYCLE_V1`` (see the module docstring). ``portfolio=True`` (only
    with ``protective=True``) is rule set v3: rule set v2 with NT-R02, NT-R03 and NT-R04 evaluated on the governed
    decision portfolio of ``S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1``. ``market_data=True`` (only with
    ``portfolio=True``) is rule set v4: rule set v3 with NT-D01, NT-D03, NT-D04 and NT-D05 measured on the archive's
    market data (``S1_MARKET_DATA_INTEGRITY_NATIVE_MEASUREMENT_CLOSURE_V1``). ``kill_switch=True`` (only with
    ``market_data=True``) is rule set v5: rule set v4 with NT-R01 and NT-T02 read on the proven lower-bound §1.19 ladder
    (``S1_KILL_SWITCH_PROVEN_ESCALATION_CLOSURE_V1``). ``regime=True`` (only with ``kill_switch=True``) is rule set v6:
    rule set v5 with the Family B regime, trend and activation readings of the derived regime evidence and the three
    appended checks (``S1_FAMILY_B_REGIME_TREND_ACTIVATION_GATE_CLOSURE_V1``). ``system_safety=True`` (only with
    ``regime=True``) is rule set v7: rule set v6 with SYSTEM-STATE read on the §1.29 proven lower bound and HZ-STOP,
    HZ-LIMITS and SCALE-1 appended (``S1_INTEGRATED_RISK_AND_SYSTEM_SAFETY_CLOSURE_V1``). ``sizing_chain=True`` (only
    with ``system_safety=True``) is rule set v8: rule set v7 with ENVELOPE-FIT inserted before SCALE-1, SCALE-1 read under
    A9' and CTR-DEPTH appended (``S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1``). ``protective_ledger=True`` (only with
    ``sizing_chain=True``) is rule set v9: rule set v8 with PROTECTIVE-LEDGER appended
    (``S1_PROTECTIVE_OBLIGATION_LEDGER_V2_ENGINE_CONSTRUCTION_V1``). ``risk_measurement=True`` (only with
    ``protective_ledger=True``) is rule set v10: rule set v9 with NT-R03, NT-R05, NT-M01, NT-X03 and HZ-LIMITS read on the
    RECORD B risk evidence, the ladder v2 (T8) and the system state v2 (S3, S6), and HZ-CVAR, EDGE-CVAR, MARGINAL-CVAR,
    STRESS-HV, STRESS-CORR, STRESS-LIQ and OB-SPREAD appended (``S1_NATIVE_RISK_MEASUREMENT_CONSTRUCTION_V1``).
    ``kelly=True`` (only with ``risk_measurement=True``) is rule set v11: rule set v10 with SCALE-1's Kelly-fit term read on
    the RECORD A Kelly evidence (``S1_KELLY_DEFINED_READING_CONSTRUCTION_V1``). ``incubation=True`` (only with
    ``kelly=True``) is rule set v12: rule set v11 read under the one point-in-time incubation authority
    (``S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1``). ``protective_lifecycle=True`` (only with ``incubation=True``) is rule
    set v14: rule set v12 under a policy v3, with PROTECTIVE-LEDGER read on the lifecycle ledger that replaces the v2 ledger
    (``S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1``). ``own_history=True`` (only with ``protective_lifecycle=True``) is rule set
    v15: rule set v14 with NT-E01, NT-E02, NT-E04, NT-X02, FB-ACTIVATION, ENVELOPE-FIT and two SCALE-1 terms read on the
    lineage's own history (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``).
    """

    if own_history and not protective_lifecycle:
        raise _fail("own_history_rule_set_needs_the_protective_lifecycle_rule_set")
    if protective_lifecycle and not incubation:
        raise _fail("protective_lifecycle_rule_set_needs_the_incubation_rule_set")
    if incubation and not kelly:
        raise _fail("incubation_rule_set_needs_the_kelly_rule_set")
    if kelly and not risk_measurement:
        raise _fail("kelly_rule_set_needs_the_risk_measurement_rule_set")
    if risk_measurement and not protective_ledger:
        raise _fail("risk_measurement_rule_set_needs_the_protective_ledger_rule_set")
    if protective_ledger and not sizing_chain:
        raise _fail("protective_ledger_rule_set_needs_the_sizing_chain_rule_set")
    if sizing_chain and not system_safety:
        raise _fail("sizing_chain_rule_set_needs_the_system_safety_rule_set")
    if portfolio and not protective:
        raise _fail("portfolio_rule_set_needs_the_protective_rule_set")
    if market_data and not portfolio:
        raise _fail("market_data_rule_set_needs_the_portfolio_rule_set")
    if kill_switch and not market_data:
        raise _fail("kill_switch_rule_set_needs_the_market_data_rule_set")
    if regime and not kill_switch:
        raise _fail("regime_rule_set_needs_the_kill_switch_rule_set")
    if system_safety and not regime:
        raise _fail("system_safety_rule_set_needs_the_regime_rule_set")

    rule_set: dict[str, object] = {
        "rule_set_id": GOVERNED_PAPER_ENTRY_SAFETY_RULE_SET_ID,
        "contract_id": "S1_PAPER_ENTRY_SAFETY_CLOSURE_V1",
        "authorities": ["PRDV4 §1.21", "PRDV4 §1.9", "PRDV4 §1.16", "PRDV4 §1.1 Family B"],
        "entry_rule": "decisions_with_a_LONG_or_SHORT_resulting_direction_are_evaluated_and_only_a_magnitude_increasing_intent_is_refused",
        "first_failure_rule": "the_first_check_in_order_that_is_neither_PASS_nor_PROVEN_NOT_APPLICABLE_refuses_the_entry",
        "override_rule": "none",
        "prdv4_no_trade_count": "heading_declares_23_tables_enumerate_26_ids_every_enumerated_id_is_evaluated",
        "family_b_profiles": [PASSIVE_FUNDING_CARRY_V1],
        "visible_observation_rule": "historical_execution_visible_observations",
        "checks": [
            {"check_id": item.check_id, "family": item.family.value, "clause": item.clause, "threshold": item.threshold}
            for item in _CHECKS
        ],
    }
    if protective:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_RULE_SET_ID,
            contract_id="PROTECTIVE_POSITION_LIFECYCLE_V1",
            protective_rule={
                "FB-MAX-HOLD": "pass_when_the_dec1_protective_window_covers_t_to_t_plus_24h_plus_two_max_execution_delays",
                "FB-STOP": "pass_when_the_horizon_is_covered_and_the_dec7_atr_4h_reading_at_t_is_available",
                "FB-STOP-TIGHTENING": "blocked_dec9_tightening_reading_requires_human_approval",
                "max_hold_ns": MAX_HOLD_NS,
            },
        )
    if portfolio:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_PORTFOLIO_RULE_SET_ID,
            contract_id="S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1",
            portfolio_rule={
                "source": "historical_execution_governed_paper_decision_portfolio_v1_derived_by_the_one_engine",
                "schedule": "information_time_admission_schedule_v4_of_a_position_managed_baseline",
                "instant": "the_decision_instant_before_its_admission_after_same_instant_funding_and_protective_rules",
                "scope": "the_paper_portfolio_is_exactly_the_genesis_sleeve_otherwise_blocked",
                "nav": "initial_equity_plus_realized_minus_fees_plus_funding_plus_unrealized_at_the_fresh_visible_mark",
                "unavailable": "a_nav_without_a_fresh_visible_mark_or_an_amount_outside_the_numeric_domain_is_blocked",
                "funding_currency": "a_settlement_whose_final_rate_is_not_visible_reaches_no_decision_or_fill_admission",
                "candidate": "the_position_the_decision_intent_targets_if_admitted_and_filled_in_full",
                "NT-R02": "nav_minus_utc_day_start_nav_over_utc_day_start_nav_strictly_below_minus_2pct",
                "NT-R02_day_start": "the_engine_valuation_at_the_utc_midnight_otherwise_blocked_never_substituted",
                "NT-R03": "zero_current_open_risk_only_flat_without_an_order_in_flight_a_prospective_entry_is_blocked",
                "NT-R04": "the_current_share_and_an_entry_candidates_share_net_of_its_fee_at_the_mark_strictly_above_25pct",
                "NT-R04_fill": "the_engine_refuses_an_entry_fill_whose_exact_post_fill_share_is_strictly_above_25pct",
                "admission": "each_entry_on_the_portfolio_its_admitted_predecessors_produced_the_unique_fixed_point",
                "daily_loss_limit": _render_threshold(_DAILY_LOSS_LIMIT),
                "concentration_cap": _render_threshold(_CONCENTRATION_CAP),
            },
        )
    if market_data:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_MARKET_DATA_RULE_SET_ID,
            contract_id="S1_MARKET_DATA_INTEGRITY_NATIVE_MEASUREMENT_CLOSURE_V1",
            market_data_rule={
                "series": "the_one_final_immutable_last_trade_and_index_price_series_of_the_genesis_data_contract_"
                "covering_the_instrument_with_their_registry_1_0_semantics",
                "visibility": "a_record_is_read_once_available_and_final_at_or_before_t_latest_by_event_time_then_id",
                "substitution": "none_an_undeclared_series_is_blocked_and_no_mark_mid_or_book_stands_in_for_it",
                "kline_feed": "the_protective_ohlc_archive_only_when_its_source_declares_the_exchange_kline_origin_"
                "last_trade_bars_and_the_1m_interval",
                "NT-D01_span": "from_the_open_of_the_latest_completed_utc_5min_window_to_t",
                "NT-D01_trade": "largest_gap_of_consecutive_visible_trades_from_the_latest_at_or_before_the_span_start_"
                "and_from_the_newest_to_t_by_native_event_time_strictly_above_60s",
                "NT-D01_kline": "largest_gap_of_consecutive_visible_1m_exchange_klines_from_the_latest_closing_at_or_"
                "before_the_span_start_and_from_the_newest_close_to_t_strictly_above_5min",
                "NT-D01_pass": "both_feeds_observed_back_to_the_span_start_and_the_trades_one_contiguous_run_of_the_"
                "declared_trade_continuity_profile",
                "NT-D03": "abs_native_event_time_of_the_latest_visible_trade_minus_the_latest_visible_l2_update_"
                "strictly_above_5s",
                "NT-D04": "abs_latest_visible_trade_price_minus_the_latest_visible_index_over_the_index_strictly_"
                "above_2pct",
                "NT-D04_currency": "the_trade_within_the_nt_d01_60s_trade_bound_and_the_index_inside_the_utc_second_"
                "of_its_declared_publication_profile",
                "NT-D05": "base_asset_volume_of_the_latest_completed_utc_5min_window_strictly_below_5pct_of_the_mean_"
                "of_the_8640_completed_windows_before_it",
                "NT-D05_coverage": "one_contiguous_run_of_the_declared_trade_continuity_profile_from_a_visible_trade_"
                "strictly_before_the_first_window_to_one_at_or_after_the_target_window_end",
                "trade_continuity_profile": NativeTradeContinuityProfile.CONTIGUOUS_TRADE_ID_V1.value,
                "index_publication_profile": NativeIndexPublicationProfile.ONE_PER_UTC_SECOND_V1.value,
                "trade_gap_ns": _TRADE_GAP_NS,
                "kline_gap_ns": _KLINE_GAP_NS,
                "kline_interval_ns": _KLINE_INTERVAL_NS,
                "divergence_ns": _DIVERGENCE_NS,
                "index_deviation": _render_threshold(_INDEX_DEVIATION),
                "volume_window_ns": _WINDOW_NS,
                "baseline_windows": _BASELINE_WINDOWS,
                "volume_floor": _render_threshold(_VOLUME_FLOOR),
            },
        )
    if kill_switch:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_KILL_SWITCH_RULE_SET_ID,
            contract_id="S1_KILL_SWITCH_PROVEN_ESCALATION_CLOSURE_V1",
            kill_switch_rule={
                "ladder_rule_id": GOVERNED_PAPER_KILL_SWITCH_RULE_ID,
                "ladder_rule_digest": GOVERNED_PAPER_KILL_SWITCH_RULE_DIGEST,
                "source": "the_proven_lower_bound_ladder_of_the_decision_portfolio_and_governed_outcome_of_one_engine_"
                "re_run_under_the_schedule_under_evaluation",
                "NT-R01": "fail_exactly_when_the_proven_lower_bound_at_t_is_at_least_ks_2_otherwise_blocked_never_pass",
                "NT-R01_observed": "the_proven_lower_bound_of_the_kill_switch_level_never_a_proven_level",
                "NT-R01_blocked": "names_every_trigger_neither_proven_true_at_t_nor_proven_not_applicable",
                "NT-T02": "blocked_no_cooldown_state_is_exact_over_an_incomplete_trigger_history",
                "admission": "the_ladder_at_t_reads_only_the_admissions_before_t_the_sequential_fixed_point_is_unchanged",
            },
        )
    if regime:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_REGIME_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_REGIME_CONTRACT_ID,
            checks=[
                *rule_set["checks"],  # type: ignore[misc]
                *(
                    {
                        "check_id": item.check_id,
                        "family": item.family.value,
                        "clause": item.clause,
                        "threshold": item.threshold,
                    }
                    for item in _REGIME_CHECKS
                ),
            ],
            regime_rule={
                "methodology": f"{GOVERNED_PAPER_REGIME_METHODOLOGY_ID}:{GOVERNED_PAPER_REGIME_METHODOLOGY_REVISION}",
                "implemented_items": list(GOVERNED_PAPER_REGIME_IMPLEMENTED_ITEMS),
                "excluded_items": ["CL1-14", "CL2-12", "CL2-13"],
                "policy_schema": GOVERNED_PAPER_REGIME_POLICY_SCHEMA,
                "evidence_schema": GOVERNED_PAPER_REGIME_EVIDENCE_SCHEMA,
                "source": "the_regime_evidence_derived_from_the_policy_its_approval_the_policy_mark_bar_archive_and_"
                "the_dataset_order_book_series_never_a_supplied_regime_state",
                "approval": "only_an_approval_the_active_table_admits_the_production_table_admits_none",
                "decision_reads": "the_frozen_evaluation_whose_knowledge_instant_close_plus_300s_is_the_latest_at_or_"
                "before_t",
                "FB-TREND": "short_fails_on_a_strong_up_long_on_a_strong_down_ts_the_entry_signal_is_the_funding_"
                "extremity_unavailable_ts_is_blocked",
                "FB-REGIME": "fails_on_the_overlay_crisis_or_trending_pass_needs_range_or_high_vol_label_and_confirmed_"
                "state_proven_non_crisis_and_649_definite_labels",
                "FB-REGIME-COOLDOWN": "fails_on_trending_in_the_96_evaluation_union_window_pass_needs_385_definite_"
                "labels",
                "NT-M03": "fails_on_a_pending_price_transition_otherwise_blocked_never_pass",
                "FB-ACTIVATION": "fails_on_a_proven_forbidden_column_otherwise_blocked_never_pass_without_execution_"
                "proof",
                "FB-REGIME-CELL": "fails_on_a_price_state_outside_the_90_declared_cells_otherwise_blocked_never_pass",
                "SYSTEM-STATE": "blocked_family_b_is_t1_and_needs_a_proven_ss0",
                "regime_check_ids": list(GOVERNED_PAPER_REGIME_CHECK_IDS),
            },
        )
    if system_safety:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_SYSTEM_STATE_CONTRACT_ID,
            checks=[
                *rule_set["checks"],  # type: ignore[misc]
                *(
                    {
                        "check_id": item.check_id,
                        "family": item.family.value,
                        "clause": item.clause,
                        "threshold": item.threshold,
                    }
                    for item in _SYSTEM_SAFETY_CHECKS
                ),
            ],
            system_safety_rule={
                "methodology": f"{GOVERNED_PAPER_REGIME_METHODOLOGY_ID}:{GOVERNED_PAPER_REGIME_METHODOLOGY_REVISION}",
                "implemented_items": ["CL2-7", "CL2-9", "CL2-10", "CL2-11"],
                "unread_items": ["CL2-8"],
                "excluded_items": ["CL1-14", "CL2-12", "CL2-13"],
                "system_state_rule_id": GOVERNED_PAPER_SYSTEM_STATE_RULE_ID,
                "system_state_rule_digest": GOVERNED_PAPER_SYSTEM_STATE_RULE_DIGEST,
                "SYSTEM-STATE": "fails_on_a_proven_state_above_ss0_family_b_is_t1_otherwise_blocked_never_pass",
                "HZ-STOP": "pass_when_the_horizon_is_covered_the_policy_v2_applies_the_1_5pct_initial_stop_beside_the_"
                "atr_stop_the_nearer_binding_and_the_dec7_atr_4h_reading_at_t_is_available",
                "HZ-LIMITS": "fails_when_the_nt_r04_single_position_or_entry_candidate_share_is_strictly_above_8pct_"
                "otherwise_blocked_the_20_trades_per_day_has_no_defined_reading_never_pass",
                "HZ-LIMITS_implied": "on_the_single_instrument_paper_portfolio_the_total_exposure_is_the_one_position_"
                "and_at_most_one_position_is_open",
                "SCALE-1": "fails_on_a_kill_switch_lower_bound_of_ks_1_or_more_a_latency_above_twice_the_tier_budget_"
                "or_a_proven_state_above_ss0_otherwise_blocked_never_pass",
                "SCALE-1_unproven": "edge_health_alpha_meta_layer_weights_crowding_capacity_tiers_leverage_and_"
                "liquidity_impacts_margin_and_dtl_bands_and_kelly",
                "single_position_cap": _render_threshold(_HORIZON_POSITION_CAP),
                "total_exposure_cap": _render_threshold(_HORIZON_EXPOSURE_CAP),
                "concurrent_positions_cap": _HORIZON_CONCURRENT_POSITIONS,
                "turnover_trades_per_day_cap": _HORIZON_TURNOVER_TRADES,
                "initial_stop_fraction": _render_threshold(INITIAL_STOP_FRACTION),
                "size_halving_latency_multiple": _SIZE_HALVING_LATENCY_MULTIPLE,
                "admission": "the_new_checks_read_only_the_decisions_own_facts_the_sequential_fixed_point_is_unchanged",
            },
        )
    if sizing_chain:
        regime_checks = [
            {"check_id": item.check_id, "family": item.family.value, "clause": item.clause, "threshold": item.threshold}
            for item in (*_CHECKS, *_REGIME_CHECKS, *_SIZING_CHAIN_CHECKS)
        ]
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_SIZING_CHAIN_CONTRACT_ID,
            checks=regime_checks,
            sizing_chain_rule={
                "approved_doctrine": "PRDV4 §1.7 D9, §1.2 A.4 D15; s1_approved_doctrine_adoption_v1 §4.1-§4.7 and §5",
                "approved_items": ["D9", "D15", "2.1", "2.2", "2.3", "3.1", "3.2", "FCD-07"],
                "sizing_rule_id": GOVERNED_PAPER_SIZING_RULE_ID,
                "sizing_rule_digest": GOVERNED_PAPER_SIZING_RULE_DIGEST,
                "source": "the_sizing_evidence_derived_from_the_genesis_envelope_the_decision_run_the_archive_the_"
                "schedule_v5_the_one_engine_re_run_snapshots_and_exact_navs_and_the_verified_ctr_source_never_accepted",
                "ENVELOPE-FIT": "pass_member_usage_le_weight_times_nav_fail_member_above_non_member_positive_or_any_"
                "usage_above_0_40_nav_otherwise_blocked",
                "ENVELOPE-FIT_fill": "the_engine_refuses_an_exposure_increasing_fill_outside_every_proven_envelope_or_"
                "strictly_above_its_fraction_of_the_publication_visible_candidate_equity",
                "SCALE-1": "a9_prime_envelope_fit_replaces_the_meta_layer_term_rule_set_v7_fails_first_then_any_"
                "multiplier_proven_below_1_or_envelope_fit_fail_pass_never_without_every_term_and_the_kelly_fit",
                "SCALE-1_terms": [
                    "edge_health_alpha_1_6",
                    "de_weight_1_7",
                    "correlation_halving_1_7",
                    "combined_drawdown_reduction_1_7",
                    "kill_switch_9_2",
                    "latency_1_16",
                    "system_state_1_29",
                    "crowding_1_11",
                    "capacity_tier_1_15",
                    "regime_dimensions_and_leverage_1_17_0_2",
                    "calibration_1_24",
                    "margin_and_dtl_1_26",
                    "kelly_fit_1_28",
                ],
                "CTR-DEPTH": "fail_q_ge_0_02_d_on_an_exact_depth_pass_q_lt_0_02_alpha_d_with_a_qualified_covered_"
                "reading_otherwise_blocked",
                "CTR-DEPTH_fill": "the_engine_refuses_an_exposure_increasing_fill_against_a_book_and_side_without_a_"
                "proven_cap_or_at_or_above_it",
                "incubation": "cold_start_excepted_unavailable_item_1_7_pending",
                "fixed_unit": "a_proven_multiplier_below_1_refuses_the_entry_the_fixed_unit_is_never_resized",
                "admission": "the_readings_are_facts_of_the_inputs_and_of_each_decisions_own_snapshot_the_sequential_"
                "fixed_point_is_unchanged",
            },
        )
    if protective_ledger:
        ledger_checks = [
            {"check_id": item.check_id, "family": item.family.value, "clause": item.clause, "threshold": item.threshold}
            for item in (*_CHECKS, *_REGIME_CHECKS, *_PROTECTIVE_LEDGER_CHECKS)
        ]
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_PROTECTIVE_LEDGER_CONTRACT_ID,
            checks=ledger_checks,
            protective_ledger_rule={
                "approved_doctrine": "PRDV4 §1.19 D10 D11, §1.29 D13 D14; s1_approved_doctrine_adoption_v1 §6.1-§6.7 "
                "read with §0.4",
                "approved_items": ["4.1", "4.2", "FCD-11"],
                "ledger_rule_id": GOVERNED_PAPER_PROTECTIVE_LEDGER_RULE_ID,
                "ledger_rule_digest": GOVERNED_PAPER_PROTECTIVE_LEDGER_RULE_DIGEST,
                "source": "the_ledger_derived_from_the_one_engine_re_run_under_schedule_v6_its_kill_switch_ladder_the_"
                "entries_system_state_readings_and_the_admitted_ir_2_integrity_proofs_never_accepted",
                "PROTECTIVE-LEDGER": "fail_while_a_v2_obligation_is_open_after_the_instants_child_derivation_or_from_"
                "the_earliest_proven_integrity_trigger_otherwise_pass",
                "exposure_halt_fill": "the_engine_refuses_every_exposure_increasing_intent_and_fill_at_or_after_the_"
                "earliest_proven_integrity_trigger",
                "pending_never_read": ["HC-11c", "HC-11f", "HD-04", "HC-05d"],
                "admission": "the_ledger_at_a_decision_reads_the_re_run_ladder_and_readings_up_to_its_instant_the_"
                "sequential_fixed_point_is_unchanged",
            },
        )
    if risk_measurement:
        risk_checks = [
            {"check_id": item.check_id, "family": item.family.value, "clause": item.clause, "threshold": item.threshold}
            for item in (*_CHECKS, *_REGIME_CHECKS, *_RISK_MEASUREMENT_CHECKS)
        ]
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_RISK_CONTRACT_ID,
            checks=risk_checks,
            risk_measurement_rule={
                "approved_doctrine": "PRDV4 §1.27 HZB-1; s1_native_risk_measurement_doctrine_adoption_v1 sections 2-9 "
                "(RECORD B with MC-8a, MC-10, LS-A, D-B1, the D-B2 exactness rule, D-B3 and V1-V4)",
                "decision_id": GOVERNED_PAPER_RISK_DECISION_ID,
                "approved_items": list(GOVERNED_PAPER_RISK_APPROVED_ITEMS),
                "pending_never_read": list(GOVERNED_PAPER_RISK_PENDING_ITEMS),
                "risk_rule_digest": GOVERNED_PAPER_RISK_RULE_DIGEST,
                "source": "the_risk_evidence_derived_from_the_risk_policy_its_approval_its_mark_archive_the_dataset_"
                "and_the_one_engine_re_run_snapshots_exact_values_and_outcome_never_accepted",
                "approval": "only_an_approval_the_active_table_admits_the_production_table_admits_none",
                "NT-R03": "fcd01_r4_r6_r7_fail_iff_rho_gt_0_04_blocked_without_every_input",
                "NT-R05": "fcd02_c9_fail_iff_cvar99_star_ge_0_05",
                "NT-M01": "fcd03_l6_pass_non_crisis_within_30min_fail_crisis_run_beyond_30min_within_v2",
                "NT-X03": "fcd10_x4_fail_iff_spread_gt_3_times_the_exact_30d_median",
                "HZ-LIMITS": "t5_pass_iff_both_8pct_shares_hold_and_the_t4_turnover_reading_passes",
                "NT-R01": "the_ladder_v2_reads_t8_under_l7",
                "SYSTEM-STATE": "the_system_state_v2_reads_s3_c11_and_s6_l8",
                "HZ-CVAR": "hzb1_fail_iff_cvar99_star_ge_2pct_of_nav",
                "EDGE-CVAR": "blocked_fcd17_kmax_and_h_e_pending",
                "MARGINAL-CVAR": "blocked_the_edge_budget_is_undefined",
                "STRESS-HV": "c15_fail_iff_1_5_cvar99_star_ge_0_08",
                "STRESS-CORR": "c16_proven_not_applicable_on_one_instrument",
                "STRESS-LIQ": "ls_a_fail_iff_cvar99_star_plus_the_stressed_exit_cost_over_e_ge_0_08_or_no_full_fill",
                "OB-SPREAD": "x5_fail_iff_spread_ge_3_times_the_exact_30d_median",
                "fill": "the_engine_schedule_v7_refuses_an_entry_fill_whose_r5_rho_exceeds_0_04_or_whose_c10_cvar99_"
                "star_reaches_0_05_or_without_a_proven_stop_or_cvar_bound",
                "admission": "every_reading_is_a_fact_of_the_inputs_and_of_each_decisions_own_snapshot_the_sequential_"
                "fixed_point_is_unchanged",
            },
        )
    if kelly:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_KELLY_CONTRACT_ID,
            kelly_rule={
                "approved_doctrine": "s1_kelly_class_completion_amendment_v1 sections 2, 4.1 and 5.1 (A1.3, KD-0 with "
                "C-1 and C-2, KD-1..KD-13) with the KD-9 of s1_kelly_da1_doctrine_adoption_v1 section 2.1",
                "decision_ids": list(GOVERNED_PAPER_KELLY_DECISION_IDS),
                "kelly_rule_digest": GOVERNED_PAPER_KELLY_RULE_DIGEST,
                "source": "the_kelly_evidence_derived_from_the_one_engine_re_run_its_closed_trades_re_proven_against_"
                "the_sealed_records_and_each_entrys_exact_fcd01_r4_fraction_never_accepted",
                "SCALE-1": "under_a9_prime_the_kelly_fit_term_reads_the_decisions_kd12_reading_pass_proves_it_fail_is_"
                "a_proven_reduction_that_refuses_the_fixed_unit_blocked_leaves_it_unproven",
                "coverage": GOVERNED_PAPER_KELLY_COVERAGE,
                "pending_never_read": list(GOVERNED_PAPER_KELLY_PENDING_ITEMS),
                "fill": "the_engine_schedule_v8_refuses_an_exposure_increasing_fill_whose_r5_kelly_reading_is_not_pass_"
                "whole_and_never_resized",
                "admission": "every_reading_is_a_fact_of_the_re_run_before_its_decision_the_sequential_fixed_point_is_"
                "unchanged",
            },
        )
    if incubation:
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_INCUBATION_CONTRACT_ID,
            incubation_rule={
                "approved_doctrine": "s1_paper_incubation_doctrine_adoption_v1 (r1 items 1.4-1.8) with "
                "s1_incubation_authority_registry_doctrine_adoption_v1 (HD-INC-AUTH-1 r2 A1-A9, O1-O4)",
                "decision_ids": list(GOVERNED_PAPER_INCUBATION_DECISION_IDS),
                "authority": "one_point_in_time_half_open_interval_authority_per_lineage_edge_key_knowledge_from_each_"
                "publication_instant_bases_a3_a6_intersected_truncated_at_the_first_known_end_signal_termination_or_"
                "graduation",
                "decision": "active_iff_the_decision_instant_lies_in_a_base_segment_and_fewer_than_a_max_attempts_were_"
                "admitted_before_it",
                "fill": "the_engine_schedule_v9_permits_an_incubation_basis_fill_only_inside_a_fill_segment_the_base_"
                "segments_cut_at_the_attempt_exhaustion_and_within_w_inc_0_08_of_its_candidate_equity",
                "SCALE-1": "the_kelly_fit_term_is_cold_start_excepted_iff_active_u5_selected_class_completion_unknown_"
                "and_the_reading_blocked_by_kelly_ratio_undefined_alone",
                "covered_never_excepted": "u1_u2_u3_u4_and_incubation_member_eligibility_have_no_producer",
                "admission": "permitted_on_the_paper_incubation_basis_iff_active_every_check_pass_proven_not_applicable_"
                "or_cold_start_excepted_and_at_least_one_exception_one_attempt_at_its_decision_instant",
                "values": {"A_max": 21, "T_max_utc_days": 91, "W_INC": "0.08"},
                "production": "the_production_table_admits_no_row_basis_policy_or_c2_horizon",
            },
        )
    if protective_lifecycle:
        del rule_set["protective_ledger_rule"]  # the v2 ledger is not derived under this rule set
        rule_set.update(
            rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID,
            contract_id=GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_CONTRACT_ID,
            checks=[
                {**item, "clause": _LIFECYCLE_LEDGER_CLAUSE} if item["check_id"] == "PROTECTIVE-LEDGER" else item
                for item in rule_set["checks"]  # type: ignore[attr-defined]
            ],
            protective_rule={
                **rule_set["protective_rule"],  # type: ignore[dict-item]
                "FB-STOP-TIGHTENING": "blocked_the_policy_v3_applies_the_milestones_and_no_human_approved_that_policy",
            },
            protective_lifecycle_rule={
                "approved_doctrine": "s1_unified_protective_doctrine_adoption_v2 with amendments A1 and A2",
                "position_management_rule_set_id": POSITION_MANAGEMENT_V3_RULE_SET_ID,
                "position_management_rule_set_digest": POSITION_MANAGEMENT_V3_RULE_SET_DIGEST,
                "ledger_rule_id": GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_ID,
                "ledger_rule_digest": GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_DIGEST,
                "source": "the_lifecycle_ledger_derived_from_the_one_engine_re_run_under_schedule_v11_its_kill_switch_"
                "ladder_the_entries_system_state_readings_the_admitted_ir_2_integrity_proofs_the_ctr_source_and_the_"
                "market_volume_source_never_accepted",
                "protective_authority": "the_window_of_the_evaluation_and_of_its_schedule_is_that_of_the_dec1_authority_"
                "proven_from_its_own_inputs_and_revocations_any_other_is_refused",
                "PROTECTIVE-LEDGER": "fail_while_an_obligation_of_the_position_schedule_is_open_after_the_protective_"
                "transitions_of_the_instant_or_from_the_earliest_proven_integrity_trigger_otherwise_pass",
                "schedule": "v11_carries_every_bound_of_v5_to_v9_and_the_declared_protective_plan_only_with_a_policy_v3",
                "plan": "the_evaluation_is_conditioned_on_the_declared_plan_as_on_the_declared_refusals_the_ledger_says_"
                "whether_it_is_the_derived_one_and_the_day_seal_settles_both",
                "without_a_producer": ["liquidity_state", "compliant_splitting_construction", "HC-05d"],
                "admission": "a_decision_reads_the_admissions_before_it_and_the_triggers_up_to_its_instant_the_settled_"
                "refusals_and_plan_are_unique",
            },
        )
    if own_history:
        _own_history_rules(rule_set)
    return rule_set


def _own_history_rules(rule_set: dict[str, object]) -> None:
    """Rule set v15 over the built rule set v14: the readings of the own history, and every earlier statement they replace."""

    regime: dict[str, object] = rule_set["regime_rule"]  # type: ignore[assignment]
    sizing: dict[str, object] = rule_set["sizing_chain_rule"]  # type: ignore[assignment]
    lifecycle: dict[str, object] = rule_set["protective_lifecycle_rule"]  # type: ignore[assignment]
    incubation: dict[str, object] = dict(rule_set["incubation_rule"])  # type: ignore[call-overload]
    del incubation["covered_never_excepted"]
    rule_set.update(
        rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
        contract_id=GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID,
        regime_rule={
            **regime,
            "FB-ACTIVATION": "the_regime_evidence_proves_the_volatility_liquidity_spread_and_modelled_latency_columns_the_"
            "other_legs_are_the_own_history_rules",
        },
        sizing_chain_rule={
            **sizing,
            "sizing_rule_id": GOVERNED_PAPER_SIZING_OWN_HISTORY_RULE_ID,
            "sizing_rule_digest": GOVERNED_PAPER_SIZING_OWN_HISTORY_RULE_DIGEST,
            "source": "the_sizing_evidence_derived_as_before_with_the_decided_allocation_of_the_own_history_the_regime_"
            "evidence_and_the_incubation_authority_never_accepted",
            "ENVELOPE-FIT": "pass_member_usage_le_limit_times_nav_the_weight_halved_unless_decay_alert_is_proven_absent_"
            "cold_start_excepted_incubation_member_usage_le_0_08_nav_under_an_active_record_fail_above_the_weight_the_limit_"
            "of_a_proven_decay_alert_or_0_08_non_member_positive_or_any_usage_above_0_40_nav_otherwise_blocked",
            "incubation": "one_incubation_member_within_w_inc_under_an_active_record",
        },
        incubation_rule={
            **incubation,
            "evidence_schema": GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA,
            "fill": "the_engine_schedule_v12_permits_an_incubation_basis_fill_only_inside_a_fill_segment_the_base_segments_"
            "cut_at_the_attempt_exhaustion_and_within_w_inc_0_08_of_its_candidate_equity",
            "graduation": "at_the_latest_end_of_every_selected_reading_u1_to_u4_at_the_first_instant_whose_decision_finds_"
            "their_own_history_complete_u5_at_the_first_known_win_and_loss_never_undone",
            "own_history": "a_selected_u1_to_u4_reading_is_excepted_iff_active_not_ended_and_its_own_history_is_proven_"
            "insufficient_missing_disputed_or_undefined_history_is_ordinary",
        },
        protective_lifecycle_rule={
            **lifecycle,
            "source": str(lifecycle["source"]).replace("under_schedule_v11", "under_schedule_v12"),
            "schedule": "v12_carries_every_bound_of_v11_and_records_the_own_history_facts_of_the_same_replay",
        },
        own_history_rule={
            "approved_doctrine": "s1_own_history_measurement_doctrine_adoption_v1 D1-D7 with "
            "s1_own_history_residual_doctrine_adoption_v1 P-1-P-6 and RD-1-RD-15",
            "evidence_schema": GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA,
            "source": "the_own_history_derived_from_the_one_engine_re_run_under_schedule_v12_the_qualified_source_its_"
            "releases_and_the_ef8_receipts_from_the_genesis_on_never_accepted",
            "comparison": "exact_never_on_a_rendering",
            "NT-E01": "fail_iff_the_edge_health_score_is_below_0_30_under_every_completion_of_a_missing_sharpe_30d",
            "NT-E02": "an_ef8_refusal_first_then_fail_in_disabled_or_quarantine_pass_in_an_established_enabled_state_with_"
            "no_unknown_observation_that_may_hide_a_disable",
            "NT-E04": "pass_iff_the_score_is_above_0_50_fail_only_while_the_genesis_sleeve_is_the_whole_portfolio",
            "NT-X02": "fail_iff_the_equal_weight_mean_fill_fraction_of_the_last_10_orders_by_submission_is_below_0_50_"
            "under_every_completion_blocked_with_an_unresolved_order_in_the_window",
            "FB-ACTIVATION": "pass_iff_every_column_is_proven_allowed_the_last_20_orders_fill_rate_is_above_0_70_and_the_"
            "exchange_health_is_proven_fail_on_any_proven_refusal",
            "fill_rate_class": "of_a_defined_last_20_orders_fill_rate_optimal_above_0_90_degraded_above_0_70_to_0_90_"
            "impaired_from_0_50_to_0_70_halted_below_0_50_none_while_it_is_undefined",
            "drawdown": "a_missing_exact_drawdown_refuses_only_on_two_navs_the_source_verifies_5_percent_or_more_apart",
            "SCALE-1": "alpha_edge_is_1_iff_the_score_is_at_least_0_70_and_de_weight_is_1_iff_decay_alert_is_proven_absent",
            "SYSTEM-STATE": "counts_a_proven_nt_x02_condition_an_exception_proves_nothing_about_a_condition",
            "cold_start": "a_check_is_excepted_iff_missing_own_history_of_classes_the_active_record_excepts_is_all_that_"
            "leaves_it_open_a_proven_fail_never",
            "lifecycle": "the_receipts_are_one_chain_from_the_genesis_and_refuse_from_the_invalidation_of_the_evaluation",
            "unproven": ["X-H1", "R-1_two_or_more_members", "R-2", "R-3", "E-2"],
            "production": "the_production_table_admits_no_source_and_no_release_so_no_reading_is_defined_no_nav_is_verified_"
            "and_only_a_fill_rate_no_completion_lifts_refuses",
            "admission": "every_reading_is_a_fact_of_what_precedes_its_decision_in_the_replay_the_settled_refusals_bounds_"
            "envelopes_and_plan_are_unique",
        },
    )


def _render_threshold(value: Fraction) -> str:
    rendered = historical_execution_render_amount(value)
    if rendered is None:  # pragma: no cover - the PRDV4 thresholds are representable
        raise _fail("threshold_unrepresentable")
    return rendered


def governed_paper_entry_safety_rule_set_digest(  # noqa: PLR0913
    *,
    protective: bool = False,
    portfolio: bool = False,
    market_data: bool = False,
    kill_switch: bool = False,
    regime: bool = False,
    system_safety: bool = False,
    sizing_chain: bool = False,
    protective_ledger: bool = False,
    risk_measurement: bool = False,
    kelly: bool = False,
    incubation: bool = False,
    protective_lifecycle: bool = False,
    own_history: bool = False,
) -> str:
    return edge_sha256_text(
        edge_canonical_json(
            governed_paper_entry_safety_rule_set(
                protective=protective,
                portfolio=portfolio,
                market_data=market_data,
                kill_switch=kill_switch,
                regime=regime,
                system_safety=system_safety,
                sizing_chain=sizing_chain,
                protective_ledger=protective_ledger,
                risk_measurement=risk_measurement,
                kelly=kelly,
                incubation=incubation,
                protective_lifecycle=protective_lifecycle,
                own_history=own_history,
            )
        )
    )


GOVERNED_PAPER_ENTRY_SAFETY_RULE_SET = governed_paper_entry_safety_rule_set()
GOVERNED_PAPER_ENTRY_SAFETY_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest()
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_RULE_SET = governed_paper_entry_safety_rule_set(protective=True)
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(protective=True)
GOVERNED_PAPER_ENTRY_SAFETY_PORTFOLIO_RULE_SET = governed_paper_entry_safety_rule_set(protective=True, portfolio=True)
GOVERNED_PAPER_ENTRY_SAFETY_PORTFOLIO_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True, portfolio=True
)
GOVERNED_PAPER_ENTRY_SAFETY_MARKET_DATA_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True, portfolio=True, market_data=True
)
GOVERNED_PAPER_ENTRY_SAFETY_MARKET_DATA_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True, portfolio=True, market_data=True
)
GOVERNED_PAPER_ENTRY_SAFETY_KILL_SWITCH_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True, portfolio=True, market_data=True, kill_switch=True
)
GOVERNED_PAPER_ENTRY_SAFETY_KILL_SWITCH_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True, portfolio=True, market_data=True, kill_switch=True
)
GOVERNED_PAPER_ENTRY_SAFETY_REGIME_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True, portfolio=True, market_data=True, kill_switch=True, regime=True
)
GOVERNED_PAPER_ENTRY_SAFETY_REGIME_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True, portfolio=True, market_data=True, kill_switch=True, regime=True
)
GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True, portfolio=True, market_data=True, kill_switch=True, regime=True, system_safety=True
)
GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True, portfolio=True, market_data=True, kill_switch=True, regime=True, system_safety=True
)
GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
    incubation=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
    incubation=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
    incubation=True,
    protective_lifecycle=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
    incubation=True,
    protective_lifecycle=True,
)


GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET = governed_paper_entry_safety_rule_set(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
    incubation=True,
    protective_lifecycle=True,
    own_history=True,
)
GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_DIGEST = governed_paper_entry_safety_rule_set_digest(
    protective=True,
    portfolio=True,
    market_data=True,
    kill_switch=True,
    regime=True,
    system_safety=True,
    sizing_chain=True,
    protective_ledger=True,
    risk_measurement=True,
    kelly=True,
    incubation=True,
    protective_lifecycle=True,
    own_history=True,
)


# --- one decision ------------------------------------------------------------------------------------------------------


def _optional_text(value: object, name: str) -> None:
    if value is not None and (type(value) is not str or value == ""):
        raise _fail(f"observation_malformed:{name}")


def _canonical_observation(observation: object) -> GovernedPaperEntrySafetyObservation:
    if type(observation) is not GovernedPaperEntrySafetyObservation:
        raise _fail("observation_malformed")
    for name in ("decision_sequence", "decision_time_ns", "genesis_start_ns", "latency_ns"):
        if not historical_execution_wire_int_is_valid(getattr(observation, name), minimum=0):
            raise _fail(f"observation_malformed:{name}")
    if not edge_is_hex64(observation.decision_digest):
        raise _fail("observation_malformed:decision_digest")
    for name in ("instrument", "latency_tier_id"):
        value = getattr(observation, name)
        if type(value) is not str or value == "":
            raise _fail(f"observation_malformed:{name}")
    if type(observation.target_direction) is not str or observation.target_direction not in _ENTRY_DIRECTIONS:
        raise _fail("observation_malformed:target_direction")
    for name in ("family_b_applicable", "single_instrument_portfolio", "lifecycle_invalidated"):
        if type(getattr(observation, name)) is not bool:
            raise _fail(f"observation_malformed:{name}")
    event = observation.book_update_event_time_ns
    if event is not None and not historical_execution_wire_int_is_valid(event, minimum=0):
        raise _fail("observation_malformed:book_update_event_time_ns")
    for name in ("book_update_record_digest", "mark_record_digest", "lookback_mark_record_digest"):
        value = getattr(observation, name)
        if value is not None and not edge_is_hex64(value):
            raise _fail(f"observation_malformed:{name}")
    for name in ("mark_price", "lookback_mark_price"):
        value = getattr(observation, name)
        _optional_text(value, name)
        if value is not None and (not historical_execution_decimal_is_canonical(value) or Fraction(value) <= 0):
            raise _fail(f"observation_malformed:{name}")
    _canonical_protection_facts(observation)
    _canonical_portfolio_facts(observation)
    _canonical_market_data(observation)
    _canonical_kill_switch(observation)
    _canonical_regime(observation)
    if type(observation.system_safety) is not bool:
        raise _fail("observation_malformed:system_safety")
    if observation.system_safety:
        if observation.regime is None or not observation.portfolio_present:
            raise _fail("observation_malformed:system_safety_without_the_regime_facts")
        # a drawdown beyond 15% is beyond 10%: the ladder proves trigger 11 only together with trigger 2
        unproven = observation.kill_switch.unproven_trigger_ids  # type: ignore[union-attr]
        if "T11" not in unproven and "T2" in unproven:
            raise _fail("observation_malformed:kill_switch_drawdown_proofs_inconsistent")
    _canonical_sizing(observation)
    _canonical_protective_ledger(observation)
    _canonical_risk(observation)
    _canonical_kelly(observation)
    _canonical_incubation(observation)
    if type(observation.protective_lifecycle) is not bool:
        raise _fail("observation_malformed:protective_lifecycle")
    if observation.protective_lifecycle and observation.incubation is None:
        raise _fail("observation_malformed:protective_lifecycle_without_the_incubation_facts")
    _canonical_own_history(observation)
    return observation


def _canonical_own_history(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The rule set v15 facts are exact types and this very decision's, and exist exactly beside the U1 to U4 standings of
    the incubation facts and only on top of rule set v14."""

    facts = observation.own_history
    standings = () if observation.incubation is None else observation.incubation.reading.own_history
    if (facts is None) is not (standings == ()):
        raise _fail("observation_malformed:own_history_facts_and_standings_mismatch")
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetyOwnHistory or not edge_is_hex64(facts.evidence_digest):
        raise _fail("observation_malformed:own_history")
    if not observation.protective_lifecycle:
        raise _fail("observation_malformed:own_history_without_the_protective_lifecycle")
    reading, instant = facts.reading, observation.decision_time_ns
    if (
        type(reading) is not GovernedPaperOwnHistoryReading
        or reading.trigger is not GovernedPaperOwnHistoryTrigger.DECISION
        or reading.decision_sequence != observation.decision_sequence
        or (reading.time_ns, reading.effective_from_ns) != (instant, instant)
        or type(reading.checks) is not tuple
        or [item.name for item in reading.checks] != list(GovernedPaperOwnHistoryCheckName)
        or any(type(item.status) is not GovernedPaperOwnHistoryCheckStatus for item in reading.checks)
        or not all(item.execution_class_fits() for item in reading.checks)
    ):
        raise _fail("observation_malformed:own_history_reading")
    for leg, name in (
        (facts.market_state, GovernedPaperEdgeActivationLegName.MARKET_STATE),
        (facts.exchange_health, GovernedPaperEdgeActivationLegName.EXCHANGE_HEALTH),
    ):
        if (
            type(leg) is not GovernedPaperEdgeActivationLeg
            or leg.name is not name
            or type(leg.status) is not GovernedPaperEdgeActivationStatus
            or leg.execution_class is not None
        ):
            raise _fail("observation_malformed:own_history_activation_leg")


def _canonical_incubation(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The rule set v12 facts are exact types and the authentic reading of this very decision over its own Kelly
    reading, and exist only on top of rule set v11."""

    facts = observation.incubation
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetyIncubation:
        raise _fail("observation_malformed:incubation")
    if observation.kelly is None:
        raise _fail("observation_malformed:incubation_without_the_kelly_facts")
    if not edge_is_hex64(facts.authority_digest):
        raise _fail("observation_malformed:incubation_authority_digest")
    reading = facts.reading
    if (
        type(reading) is not GovernedPaperIncubationReading
        or reading.decision_sequence != observation.decision_sequence
        or reading.decision_time_ns != observation.decision_time_ns
        or reading.target_direction != observation.target_direction
        or type(reading.state) is not GovernedPaperIncubationState
        or type(reading.u5) is not GovernedPaperIncubationCoverage
        or reading.kelly_reading_digest != observation.kelly.reading.reading_digest
    ):
        raise _fail("observation_malformed:incubation_reading")
    try:
        recomputed = governed_paper_incubation_reading_digest(reading)
    except (TypeError, ValueError) as exc:
        raise _fail("observation_malformed:incubation_reading") from exc
    if recomputed != reading.reading_digest:
        raise _fail("observation_malformed:incubation_reading_digest")


def _canonical_kelly(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The rule set v11 facts are exact types and the authentic reading of this very decision, and exist only on top of
    rule set v10."""

    facts = observation.kelly
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetyKelly:
        raise _fail("observation_malformed:kelly")
    if observation.risk is None:
        raise _fail("observation_malformed:kelly_without_the_risk_facts")
    if not edge_is_hex64(facts.evidence_digest):
        raise _fail("observation_malformed:kelly_evidence_digest")
    reading = facts.reading
    if (
        type(reading) is not GovernedPaperKellyReading
        or reading.decision_sequence != observation.decision_sequence
        or reading.decision_time_ns != observation.decision_time_ns
        or reading.target_direction != observation.target_direction
        or type(reading.status) is not GovernedPaperKellyStatus
        or type(reading.reason) is not str
    ):
        raise _fail("observation_malformed:kelly_reading")
    try:
        recomputed = governed_paper_kelly_reading_digest(reading)
    except (TypeError, ValueError) as exc:
        raise _fail("observation_malformed:kelly_reading") from exc
    if recomputed != reading.reading_digest:
        raise _fail("observation_malformed:kelly_reading_digest")


def _canonical_risk(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The rule set v10 facts are exact types and the authentic reading of this very decision, and exist only on top of
    rule set v9."""

    facts = observation.risk
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetyRisk:
        raise _fail("observation_malformed:risk")
    if observation.protective_ledger is None:
        raise _fail("observation_malformed:risk_without_the_protective_ledger_facts")
    if not edge_is_hex64(facts.evidence_digest):
        raise _fail("observation_malformed:risk_evidence_digest")
    reading = facts.reading
    if (
        type(reading) is not GovernedPaperRiskReading
        or reading.decision_sequence != observation.decision_sequence
        or reading.decision_time_ns != observation.decision_time_ns
        or reading.target_direction != observation.target_direction
        or type(reading.checks) is not tuple
        or any(type(item.status) is not GovernedPaperRiskStatus for item in reading.checks)
    ):
        raise _fail("observation_malformed:risk_reading")
    for severity in (reading.cvar_severity, reading.liquidity_severity):
        if severity is not None:
            try:
                value = Fraction(severity)
            except (TypeError, ValueError, ZeroDivisionError) as exc:
                raise _fail("observation_malformed:risk_severity") from exc
            if str(value) != severity or not 0 <= value <= 1:
                raise _fail("observation_malformed:risk_severity")
    try:
        recomputed = governed_paper_risk_reading_digest(reading)
    except (TypeError, ValueError) as exc:
        raise _fail("observation_malformed:risk_reading") from exc
    if recomputed != reading.reading_digest:
        raise _fail("observation_malformed:risk_reading_digest")


def _canonical_protective_ledger(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The ledger facts (rule set v9 on) are exact types and exist only on top of rule set v8."""

    facts = observation.protective_ledger
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetyProtectiveLedger:
        raise _fail("observation_malformed:protective_ledger")
    if observation.sizing is None:
        raise _fail("observation_malformed:protective_ledger_without_the_sizing_facts")
    if not edge_is_hex64(facts.evidence_digest) or type(facts.halted) is not bool:
        raise _fail("observation_malformed:protective_ledger_facts")
    ids = facts.open_obligation_ids
    if type(ids) is not tuple or any(not edge_is_hex64(item) for item in ids) or len(set(ids)) != len(ids):
        raise _fail("observation_malformed:protective_ledger_open_obligations")


def _canonical_sizing(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The rule set v8 facts are exact types and the authentic reading of this very decision, and exist only on top of
    rule set v7."""

    facts = observation.sizing
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetySizing:
        raise _fail("observation_malformed:sizing")
    if not observation.system_safety:
        raise _fail("observation_malformed:sizing_without_the_system_safety_facts")
    if not edge_is_hex64(facts.evidence_digest):
        raise _fail("observation_malformed:sizing_evidence_digest")
    reading = facts.reading
    if (
        type(reading) is not GovernedPaperSizingReading
        or reading.decision_sequence != observation.decision_sequence
        or reading.decision_time_ns != observation.decision_time_ns
        or reading.target_direction != observation.target_direction
        or type(reading.envelope_status) is not GovernedPaperEnvelopeFitStatus
        or type(reading.depth_status) is not GovernedPaperCtrDepthStatus
        or (reading.exposure_limit is not None and observation.own_history is None)
        or any(type(text) is not str for text in (reading.envelope_observed, reading.depth_observed))
        or any(type(text) is not str or text == "" for text in (reading.envelope_reason, reading.depth_reason))
    ):
        raise _fail("observation_malformed:sizing_reading")
    try:
        recomputed = governed_paper_sizing_reading_digest(reading)
    except (TypeError, ValueError) as exc:
        raise _fail("observation_malformed:sizing_reading") from exc
    if recomputed != reading.reading_digest:
        raise _fail("observation_malformed:sizing_reading_digest")


_PORTFOLIO_FACTS = (
    "portfolio_snapshot_digest",
    "position_quantity",
    "portfolio_mark_record_digest",
    "portfolio_mark_price",
    "portfolio_nav",
    "day_start_ns",
    "day_start_nav",
    "candidate_position_quantity",
    "candidate_nav",
)


def _canonical_portfolio_facts(observation: GovernedPaperEntrySafetyObservation) -> None:  # noqa: C901, PLR0912
    """The portfolio facts are exact types and one consistent snapshot, and absent without a governed portfolio."""

    if type(observation.portfolio_present) is not bool:
        raise _fail("observation_malformed:portfolio_present")
    if type(observation.order_in_flight) is not bool:
        raise _fail("observation_malformed:order_in_flight")
    reason = observation.day_start_reason
    if type(reason) is not str or (reason != "" and reason not in _DAY_START_REASONS):
        raise _fail("observation_malformed:day_start_reason")
    nav_reason = observation.portfolio_nav_reason
    if type(nav_reason) is not str or (nav_reason != "" and nav_reason not in _NAV_REASONS):
        raise _fail("observation_malformed:portfolio_nav_reason")
    candidate_reason = observation.candidate_nav_reason
    if type(candidate_reason) is not str or (candidate_reason != "" and candidate_reason not in _CANDIDATE_REASONS):
        raise _fail("observation_malformed:candidate_nav_reason")
    snapshot = observation.portfolio_snapshot_digest
    if not observation.portfolio_present or snapshot is None:
        if any(getattr(observation, name) is not None for name in _PORTFOLIO_FACTS) or observation.order_in_flight:
            raise _fail("observation_malformed:portfolio_facts_without_a_snapshot")
        if reason or nav_reason or candidate_reason:
            raise _fail("observation_malformed:portfolio_facts_without_a_snapshot")
        if observation.portfolio_present and not observation.protection_present:
            raise _fail("observation_malformed:portfolio_without_a_protective_context")
        return
    if not observation.protection_present:
        raise _fail("observation_malformed:portfolio_without_a_protective_context")
    if not edge_is_hex64(snapshot):
        raise _fail("observation_malformed:portfolio_snapshot_digest")
    for name in (
        "position_quantity",
        "portfolio_mark_price",
        "portfolio_nav",
        "day_start_nav",
        "candidate_position_quantity",
        "candidate_nav",
    ):
        value = getattr(observation, name)
        if value is not None and not historical_execution_decimal_is_canonical(value):
            raise _fail(f"observation_malformed:{name}")
    if observation.position_quantity is None:
        raise _fail("observation_malformed:position_quantity")
    if observation.candidate_position_quantity is None:
        raise _fail("observation_malformed:candidate_position_quantity")
    mark_digest, mark_price = observation.portfolio_mark_record_digest, observation.portfolio_mark_price
    if (mark_digest is None) is not (mark_price is None) or (
        mark_digest is not None and not edge_is_hex64(mark_digest)
    ):
        raise _fail("observation_malformed:portfolio_mark")
    if mark_price is not None and Fraction(mark_price) <= 0:
        raise _fail("observation_malformed:portfolio_mark_price")
    if (observation.portfolio_nav is None) is not (nav_reason != ""):
        raise _fail("observation_malformed:portfolio_nav_reason")
    quantity = Fraction(observation.position_quantity)
    # a flat portfolio is valued without a mark; an open position exactly when the fresh mark exists
    if (nav_reason == "no_fresh_visible_mark") is not (quantity != 0 and mark_price is None):
        raise _fail("observation_malformed:portfolio_nav_inconsistent")
    _canonical_candidate_facts(observation, quantity, candidate_reason)
    day = observation.day_start_ns
    if (
        not historical_execution_wire_int_is_valid(day, minimum=0)
        or day % _UTC_DAY_NS != 0  # type: ignore[operator]
        or not day <= observation.decision_time_ns < day + _UTC_DAY_NS  # type: ignore[operator]
    ):
        raise _fail("observation_malformed:day_start_ns")
    if (observation.day_start_nav is None) is not (reason != ""):
        raise _fail("observation_malformed:day_start_reason")


def _canonical_candidate_facts(
    observation: GovernedPaperEntrySafetyObservation, quantity: Fraction, reason: str
) -> None:
    """The candidate never reverses the position, and its projected NAV exists exactly for an entry it can value."""

    candidate = Fraction(observation.candidate_position_quantity)  # type: ignore[arg-type]
    if quantity != 0 and candidate != 0 and (candidate > 0) is not (quantity > 0):
        raise _fail("observation_malformed:candidate_reverses_the_position")
    if abs(candidate) <= abs(quantity):  # no entry: nothing is projected
        if observation.candidate_nav is not None or reason:
            raise _fail("observation_malformed:candidate_nav_without_an_entry")
        return
    if (observation.candidate_nav is None) is not (reason != ""):
        raise _fail("observation_malformed:candidate_nav_reason")
    if observation.portfolio_mark_price is None:
        consistent = reason == "no_fresh_visible_mark"
    elif observation.portfolio_nav is None:
        consistent = reason == "nav_unavailable"
    else:
        consistent = reason in ("", "candidate_nav_unrepresentable")
    if not consistent:
        raise _fail("observation_malformed:candidate_nav_inconsistent")


def _canonical_protection_facts(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The protective facts are exact types, consistent, and absent (their defaults) without a protective context."""

    for name in ("protection_present", "protective_window_covers", "atr_available", "initial_stop_represented"):
        if type(getattr(observation, name)) is not bool:
            raise _fail(f"observation_malformed:{name}")
    for name in ("protective_authority_digest", "atr_window_digest"):
        value = getattr(observation, name)
        if value is not None and not edge_is_hex64(value):
            raise _fail(f"observation_malformed:{name}")
    value = observation.atr_value
    if value is not None and (not historical_execution_decimal_is_canonical(value) or Fraction(value) <= 0):
        raise _fail("observation_malformed:atr_value")
    if type(observation.atr_reason) is not str:
        raise _fail("observation_malformed:atr_reason")
    method = observation.stop_tightening_method_id
    if method is not None and (type(method) is not str or method == ""):
        raise _fail("observation_malformed:stop_tightening_method_id")
    available = observation.atr_value is not None and observation.atr_window_digest is not None
    if observation.atr_available is not available or (observation.atr_reason == "") is not (
        available or not observation.protection_present
    ):
        raise _fail("observation_malformed:atr_reading_inconsistent")
    if observation.protective_window_covers and observation.protective_authority_digest is None:
        raise _fail("observation_malformed:protective_window_without_authority")
    if not observation.protection_present and (
        observation.protective_window_covers
        or observation.protective_authority_digest is not None
        or observation.atr_available
        or method is not None
        or observation.initial_stop_represented
    ):
        raise _fail("observation_malformed:protective_facts_without_a_protective_context")
    if observation.protection_present and method is None:
        raise _fail("observation_malformed:stop_tightening_method_id")


def _canonical_reason(value: object, vocabulary: tuple[str, ...], name: str) -> str:
    if type(value) is not str or (value != "" and value not in vocabulary):
        raise _fail(f"observation_malformed:{name}")
    return value


def _canonical_latest(
    reason: str, digest: object, event: object, price: object, *, instant: int, positive: bool, name: str
) -> None:
    """A latest visible record: absent exactly with a reason, else a digest, an event at or before ``t`` and a price."""

    if reason:
        if digest is not None or event is not None or price is not None:
            raise _fail(f"observation_malformed:{name}_without_a_visible_record")
        return
    if not edge_is_hex64(digest) or not historical_execution_wire_int_is_valid(event, minimum=0) or event > instant:  # type: ignore[operator]
        raise _fail(f"observation_malformed:{name}_record")
    if not historical_execution_decimal_is_canonical(price) or (positive and Fraction(price) <= 0):  # type: ignore[arg-type]
        raise _fail(f"observation_malformed:{name}_price")


def _canonical_feed(gap: object, reason: str, evidence: object, *, name: str) -> None:
    """One NT-D01 feed: an observed gap binds the digest of what it read; an unobserved feed carries its reason."""

    if gap is not None and not historical_execution_wire_int_is_valid(gap, minimum=0):
        raise _fail(f"observation_malformed:{name}_gap_ns")
    if type(evidence) is not tuple or any(not edge_is_hex64(item) for item in evidence):
        raise _fail(f"observation_malformed:{name}_gap_evidence")
    if (gap is None) is not (evidence == ()) or (gap is None and not reason):
        raise _fail(f"observation_malformed:{name}_gap_inconsistent")


def _canonical_market_data(observation: GovernedPaperEntrySafetyObservation) -> None:  # noqa: C901
    """The rule set v4 facts are exact types and one consistent reading, and exist only with a governed portfolio."""

    data = observation.market_data
    if data is None:
        return
    if type(data) is not GovernedPaperEntrySafetyMarketData:
        raise _fail("observation_malformed:market_data")
    if not observation.portfolio_present:
        raise _fail("observation_malformed:market_data_without_a_governed_portfolio")
    instant = observation.decision_time_ns
    trade_reason = _canonical_reason(data.trade_reason, _TRADE_REASONS, "trade_reason")
    _canonical_latest(
        trade_reason,
        data.trade_record_digest,
        data.trade_event_time_ns,
        data.trade_price,
        instant=instant,
        positive=True,
        name="trade",
    )
    trade_gap_reason = _canonical_reason(data.trade_gap_reason, _TRADE_GAP_REASONS, "trade_gap_reason")
    _canonical_feed(data.trade_gap_ns, trade_gap_reason, data.trade_gap_evidence, name="trade")
    if trade_reason and (data.trade_gap_ns is not None or trade_gap_reason != trade_reason):
        raise _fail("observation_malformed:trade_gap_without_a_visible_trade")
    if not trade_reason and (data.trade_gap_ns is None or trade_gap_reason in _TRADE_REASONS):
        raise _fail("observation_malformed:trade_gap_of_a_visible_trade")
    kline_gap_reason = _canonical_reason(data.kline_gap_reason, _KLINE_GAP_REASONS, "kline_gap_reason")
    _canonical_feed(data.kline_gap_ns, kline_gap_reason, data.kline_gap_evidence, name="kline")
    # an observed kline feed can only lack the proof that it reaches back to the span start
    if data.kline_gap_ns is not None and kline_gap_reason not in (
        "",
        "exchange_kline_feed_not_observed_back_to_the_span_start",
    ):
        raise _fail("observation_malformed:kline_gap_inconsistent")
    index_reason = _canonical_reason(data.index_reason, _INDEX_REASONS, "index_reason")
    _canonical_latest(
        index_reason,
        data.index_record_digest,
        data.index_event_time_ns,
        data.index_price,
        instant=instant,
        positive=True,
        name="index",
    )
    if data.index_slot_ns is not None and (data.index_slot_ns != _INDEX_SLOT_NS or index_reason):
        raise _fail("observation_malformed:index_slot_ns")
    volume_reason = _canonical_reason(data.volume_reason, _VOLUME_REASONS, "volume_reason")
    volumes = (data.volume_target, data.volume_baseline)
    evidence = data.volume_evidence
    if type(evidence) is not tuple or any(not edge_is_hex64(item) for item in evidence):
        raise _fail("observation_malformed:volume_evidence")
    if volume_reason:
        if volumes != (None, None) or evidence != ():
            raise _fail("observation_malformed:volume_without_its_coverage")
        return
    if len(evidence) != 3 or any(
        not historical_execution_decimal_is_canonical(value) or Fraction(value) < 0  # type: ignore[arg-type]
        for value in volumes
    ):
        raise _fail("observation_malformed:volume")


def _canonical_trigger_ids(value: object, name: str) -> tuple[str, ...]:
    """Distinct §1.19 trigger ids in PRDV4 order, exact str."""

    if type(value) is not tuple or any(type(item) is not str for item in value):
        raise _fail(f"observation_malformed:{name}")
    if list(value) != [item for item in GOVERNED_PAPER_KILL_SWITCH_TRIGGER_IDS if item in value] or len(
        set(value)
    ) != len(value):
        raise _fail(f"observation_malformed:{name}")
    return value  # type: ignore[return-value]


def _canonical_kill_switch(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The rule set v5 facts are exact types and one consistent ladder reading, and exist only on top of rule set v4."""

    facts = observation.kill_switch
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetyKillSwitch:
        raise _fail("observation_malformed:kill_switch")
    if observation.market_data is None:
        raise _fail("observation_malformed:kill_switch_without_the_market_data_facts")
    level = facts.level
    if type(level) is not int or not 0 <= level <= 3:
        raise _fail("observation_malformed:kill_switch_level")
    proving = _canonical_trigger_ids(facts.proving_trigger_ids, "kill_switch_proving_trigger_ids")
    unproven = _canonical_trigger_ids(facts.unproven_trigger_ids, "kill_switch_unproven_trigger_ids")
    unmeasured = _canonical_trigger_ids(facts.unmeasured_trigger_ids, "kill_switch_unmeasured_trigger_ids")
    if not edge_is_hex64(facts.ladder_digest):
        raise _fail("observation_malformed:kill_switch_ladder_digest")
    transition = facts.transition_digest
    if (transition is None) is not (level == 0) or (transition is not None and not edge_is_hex64(transition)):
        raise _fail("observation_malformed:kill_switch_transition")
    # a positive bound always rests on proven triggers, and a zero bound on none
    if (level == 0) is not (not proving):
        raise _fail("observation_malformed:kill_switch_proving_trigger_ids")
    if not set(unmeasured) <= set(unproven):
        raise _fail("observation_malformed:kill_switch_unmeasured_trigger_ids")


def _canonical_regime(observation: GovernedPaperEntrySafetyObservation) -> None:
    """The rule set v6 facts are exact types and the reading of this very decision, and exist only on top of rule set
    v5."""

    facts = observation.regime
    if facts is None:
        return
    if type(facts) is not GovernedPaperEntrySafetyRegime:
        raise _fail("observation_malformed:regime")
    if observation.kill_switch is None:
        raise _fail("observation_malformed:regime_without_the_kill_switch_facts")
    if not edge_is_hex64(facts.evidence_digest):
        raise _fail("observation_malformed:regime_evidence_digest")
    reading = facts.reading
    if (
        type(reading) is not GovernedPaperRegimeReading
        or reading.decision_sequence != observation.decision_sequence
        or reading.decision_time_ns != observation.decision_time_ns
        or reading.target_direction != observation.target_direction
        or type(reading.checks) is not tuple
        or tuple(getattr(item, "check_id", None) for item in reading.checks) != GOVERNED_PAPER_REGIME_CHECK_IDS
    ):
        raise _fail("observation_malformed:regime_reading")
    for item in reading.checks:
        if (
            type(item.status) is not GovernedPaperRegimeStatus
            or type(item.observed) is not str
            or type(item.reason) is not str
            or item.reason == ""
        ):
            raise _fail("observation_malformed:regime_reading")


def evaluate_governed_paper_entry_safety(
    observation: GovernedPaperEntrySafetyObservation,
) -> GovernedPaperEntrySafetyDecision:
    """Evaluate every check of one entry decision in order (pure); the first non-admitting check refuses the entry."""

    observation = _canonical_observation(observation)
    checks: list[GovernedPaperEntrySafetyCheck] = []
    first: GovernedPaperEntrySafetyCheck | None = None
    tail: tuple[_Check, ...] = ()
    if observation.risk is not None:
        tail = _RISK_MEASUREMENT_CHECKS
    elif observation.protective_ledger is not None:
        tail = _PROTECTIVE_LEDGER_CHECKS
    elif observation.sizing is not None:
        tail = _SIZING_CHAIN_CHECKS
    elif observation.system_safety:
        tail = _SYSTEM_SAFETY_CHECKS
    admitting: tuple[GovernedPaperEntrySafetyStatus, ...] = _ADMITTING
    incubation = observation.incubation
    if incubation is not None and incubation.reading.state is GovernedPaperIncubationState.ACTIVE:
        admitting = (*_ADMITTING, _Status.COLD_START_EXCEPTED)  # r1: only under an ACTIVE record
    for item in (*_CHECKS, *(_REGIME_CHECKS if observation.regime is not None else ()), *tail):
        outcome = item.evaluate(observation)
        check = GovernedPaperEntrySafetyCheck(
            check_id=item.check_id,
            family=item.family,
            status=outcome.status,
            observed=outcome.observed,
            threshold=item.threshold,
            reason=_reason(f"{item.check_id}:{outcome.reason}"),
            evidence_record_digests=outcome.evidence,
        )
        checks.append(check)
        if first is None and outcome.status not in admitting:
            first = check
    return GovernedPaperEntrySafetyDecision(
        decision_sequence=observation.decision_sequence,
        decision_time_ns=observation.decision_time_ns,
        decision_digest=observation.decision_digest,
        instrument=observation.instrument,
        target_direction=observation.target_direction,
        checks=tuple(checks),
        entry_permitted=first is None,
        first_failure_check_id="" if first is None else first.check_id,
        first_failure_reason="" if first is None else first.reason,
    )


# --- the evidence of one decision run ----------------------------------------------------------------------------------


def _single_instrument_portfolio(authority: GovernedPaperGenesisAuthority) -> bool:
    """The paper portfolio is exactly the genesis sleeve (its universe is the one genesis instrument)."""

    genesis, envelope = authority.genesis, authority.portfolio_risk_envelope
    return len(envelope.sleeve_caps) == 1 and envelope.sleeve_caps[0].sleeve_id == genesis.sleeve_id


def _canonical_protection(
    protection: object, *, instrument: str, lifecycle: bool
) -> GovernedPaperEntrySafetyProtection | None:
    if protection is None:
        return None
    if type(protection) is not GovernedPaperEntrySafetyProtection:
        raise _fail("protection_malformed")
    policy, archive, window = (
        protection.position_management_policy,
        protection.ohlc_archive,
        protection.protective_window,
    )
    if (
        type(policy) is not HistoricalPositionManagementPolicy
        or not verify_historical_position_management_policy(policy).intact
        or type(archive) is not HistoricalOhlcBarArchive
        or not verify_historical_ohlc_bar_archive(archive).intact
    ):
        raise _fail("protection_not_authentic")
    if policy.instrument != instrument or archive.source.instrument != instrument:
        raise _fail("protection_not_of_the_genesis_instrument")
    if (
        policy.atr_interval_ns not in archive.source.bar_intervals_ns
        or archive.source.price_semantics is not policy.atr_bar_price_semantics
    ):
        raise _fail("protection_archive_not_of_the_policy")
    if window is not None and (
        type(window) is not HistoricalExecutionProtectiveWindow
        or not edge_is_hex64(window.authority_digest)
        or not historical_execution_wire_int_is_valid(window.window_start_ns, minimum=0)
        or not historical_execution_wire_int_is_valid(window.window_end_ns, minimum=0)
        or window.window_end_ns <= window.window_start_ns
    ):
        raise _fail("protective_window_malformed")
    proof = protection.protective_authority
    if not lifecycle:
        if proof is not None:
            raise _fail("protective_authority_proof_without_the_protective_lifecycle")
        return protection
    if proof is not None and type(proof) is not GovernedPaperProtectiveAuthorityProof:
        raise _fail("protective_authority_proof_malformed")
    if window != (None if proof is None else proof.window):
        raise _fail("protective_window_not_of_the_proven_authority")
    return protection


def _protection_facts(
    protection: GovernedPaperEntrySafetyProtection | None, *, instant: int, max_execution_delay_ns: int
) -> dict[str, object]:
    """The protective facts of one entry at ``instant`` (rule set v2), derived exactly as the engine will apply them."""

    if protection is None:
        return {}
    policy, window = protection.position_management_policy, protection.protective_window
    horizon = instant + MAX_HOLD_NS + 2 * max_execution_delay_ns
    reading = historical_ohlc_wilder_atr(
        protection.ohlc_archive,
        interval_ns=policy.atr_interval_ns,
        at_ns=instant,
        max_bar_age_ns=policy.atr_max_bar_age_ns,
    )
    return {
        "protection_present": True,
        "protective_window_covers": window is not None
        and window.window_start_ns <= instant
        and horizon < window.window_end_ns,
        "protective_authority_digest": None if window is None else window.authority_digest,
        "atr_available": reading.available,
        "atr_value": reading.rendered_value,
        "atr_reason": reading.reason,
        "atr_window_digest": reading.window_digest,
        "stop_tightening_method_id": policy.stop_tightening_method_id,
        "initial_stop_represented": historical_position_management_initial_stop_fraction(policy) is not None,
    }


@dataclass(frozen=True)
class _Trade:
    trade_id: int
    event_ns: int
    visible_ns: int
    price: str
    quantity: Fraction
    run_first: int | None
    digest: str


@dataclass(frozen=True)
class _Index:
    event_ns: int
    sequence_id: int
    visible_ns: int
    price: str
    slot: int | None
    digest: str


@dataclass(frozen=True)
class _Bar:
    open_ns: int
    close_ns: int
    visible_ns: int
    digest: str


def _record_values(record: HistoricalPitRecord, names: tuple[frozenset[str], ...]) -> dict[str, str] | None:
    """The record's values when their name set is one of ``names``, else None (a malformed record)."""

    values = {value.name: value.value for value in record.values}
    return values if frozenset(values) in names else None


def _continuity_reason(trades: Sequence[_Trade]) -> str:
    """Whether the visible trades DECLARE the contiguous-id profile: every one names its run (none visible declares
    nothing either way, so the coverage itself is what is missing)."""

    declared = {item.run_first is not None for item in trades}
    if declared in (set(), {True}):
        return ""
    if declared == {True, False}:
        return "trade_continuity_declaration_inconsistent"
    return "trade_continuity_profile_not_declared"


def _whole_number(text: str) -> int | None:
    value = Fraction(text)
    return value.numerator if value.denominator == 1 and value >= 0 else None


def _authenticated_series(dataset: HistoricalPitDataset) -> tuple[EdgeSourceSeriesRecord, ...]:
    """The dataset's own EF-3 series records, reconstructed from its source-manifest binding and re-proven by the public
    EF-3 verifier with the digest recomputed. A series is selected and judged on them, never on a dataset label."""

    snapshot = edge_authority_binding_snapshot(dataset.source_manifest_binding)
    if not edge_source_packet_evidence_payload_is_well_formed(snapshot):
        raise _fail("market_data_archive_not_authentic")
    manifest = edge_source_packet_evidence_from_payload(snapshot)
    verification = verify_edge_source_packet_evidence(manifest)
    if (
        not verification.intact
        or verification.recomputed_digest != dataset.source_manifest_digest
        or manifest.status is not EdgeEvidenceStatus.READY
    ):
        raise _fail("market_data_archive_not_authentic")
    return manifest.series


def _registry_semantics_hold(record: EdgeSourceSeriesRecord, key: DataRequirementKey) -> bool:
    """Whether an authenticated EF-3 series record carries exactly the producer's registry 1.0 semantics of ``key``."""

    return all(
        type(getattr(record, name)) is type(value) and getattr(record, name) == value
        for name, value in _MARKET_SERIES_SEMANTICS[key]
    )


def _market_series(
    authenticated: Sequence[EdgeSourceSeriesRecord], key: DataRequirementKey, label: str, instrument: str
) -> tuple[str, str]:
    """``(reason, series id)``: among the ``authenticated`` EF-3 series, the one final, immutable series of ``key``
    covering the instrument, carrying the producer's registry 1.0 semantics, or why there is none."""

    candidates = [
        record
        for record in authenticated
        if record.data_requirement_key == key.value and instrument in record.instrument_coverage
    ]
    if not candidates:
        return f"{label}_series_not_in_the_selected_data_contract", ""
    if len(candidates) > 1:
        return f"{label}_series_ambiguous", ""
    record = candidates[0]
    if record.finalized_only is not True or record.revision_policy != _IMMUTABLE:
        return f"{label}_series_not_final_and_immutable", ""
    if not _registry_semantics_hold(record, key):
        return f"{label}_series_semantics_unsupported", ""
    return "", record.series_id


_TRADE_NAMES = (
    frozenset({TRADE_PRICE_VALUE_NAME, TRADE_QUANTITY_VALUE_NAME}),
    frozenset({TRADE_PRICE_VALUE_NAME, TRADE_QUANTITY_VALUE_NAME, TRADE_RUN_FIRST_ID_VALUE_NAME}),
)
_INDEX_NAMES = (
    frozenset({INDEX_PRICE_VALUE_NAME}),
    frozenset({INDEX_PRICE_VALUE_NAME, INDEX_UTC_SECOND_SLOT_VALUE_NAME}),
)


def _trade_of(record: HistoricalPitRecord, visible: int) -> _Trade | None:
    """One well-formed trade record (positive price and quantity; a run that starts at or before it), else None."""

    values = _record_values(record, _TRADE_NAMES)
    if values is None:
        return None
    price, quantity = Fraction(values[TRADE_PRICE_VALUE_NAME]), Fraction(values[TRADE_QUANTITY_VALUE_NAME])
    run = values.get(TRADE_RUN_FIRST_ID_VALUE_NAME)
    first = None if run is None else _whole_number(run)
    if price <= 0 or quantity <= 0 or (run is not None and (first is None or first > record.sequence_id)):
        return None
    return _Trade(
        record.sequence_id,
        record.event_time_ns,
        visible,
        values[TRADE_PRICE_VALUE_NAME],
        quantity,
        first,
        record.record_digest,
    )


def _index_of(record: HistoricalPitRecord, visible: int) -> _Index | None:
    """One well-formed index record (a declared second, when named, is its own UTC second), else None."""

    values = _record_values(record, _INDEX_NAMES)
    if values is None:
        return None
    text = values.get(INDEX_UTC_SECOND_SLOT_VALUE_NAME)
    slot = None if text is None else _whole_number(text)
    if text is not None and slot != record.event_time_ns // _INDEX_SLOT_NS:
        return None
    return _Index(
        record.event_time_ns,
        record.sequence_id,
        visible,
        values[INDEX_PRICE_VALUE_NAME],
        slot,
        record.record_digest,
    )


def _series_entries(
    dataset: HistoricalPitDataset, series: str, instrument: str, parse: Callable[[HistoricalPitRecord, int], object]
) -> tuple[int | None, list[object]]:
    """``(the first instant a malformed record is visible, the well-formed entries)`` of one series and instrument.

    A final-required series never shows a record before its finality; a malformed record only matters from the instant
    it is visible, so no reading at ``t`` depends on a record unknown at ``t``.
    """

    malformed: int | None = None
    entries: list[object] = []
    for record in dataset.records:
        if record.series_id != series or record.instrument != instrument or record.finalized_at_ns is None:
            continue
        visible = max(record.available_at_ns, record.finalized_at_ns)
        entry = parse(record, visible)
        if entry is None:
            malformed = visible if malformed is None else min(malformed, visible)
        else:
            entries.append(entry)
    return malformed, entries


def _kline_index(archive: HistoricalOhlcBarArchive | None, instrument: str) -> tuple[str, tuple[_Bar, ...]]:
    """``(reason, 1-minute bars by open time)``: the archive is a kline feed only by its DECLARED exchange origin."""

    if archive is None:
        return "exchange_kline_feed_not_in_the_selected_data_contract", ()
    source = archive.source
    if source.bar_origin is None:
        return "kline_origin_undeclared", ()
    if source.bar_origin is not HistoricalOhlcBarOrigin.EXCHANGE_KLINE:
        return "kline_bars_trade_derived_not_an_exchange_kline_feed", ()
    if source.price_semantics is not HistoricalOhlcPriceSemantics.LAST_TRADE:
        return "exchange_kline_bars_not_last_trade", ()
    if _KLINE_INTERVAL_NS not in source.bar_intervals_ns:
        return "exchange_kline_1m_interval_not_declared", ()
    if source.instrument != instrument:
        return "exchange_kline_feed_of_another_instrument", ()
    return "", tuple(
        _Bar(bar.open_time_ns, bar.close_time_ns, max(bar.available_at_ns, bar.finalized_at_ns), bar.bar_digest)
        for bar in archive.bars
        if bar.interval_ns == _KLINE_INTERVAL_NS
    )


def _span_digest(digests: Sequence[str]) -> str:
    return edge_sha256_text(edge_canonical_json(list(digests)))


def _publication_profile(indexes: Sequence[_Index]) -> tuple[int | None, int | None]:
    """When the index records first break ``index_one_per_utc_second.v1`` as its producer enforces it: ``(the first
    instant declared and undeclared records are both visible, the first instant two distinct publications of one
    declared UTC second are)``. A publication is a native event time and its value, so an identical replay is the same
    publication, known from its earliest visibility. Order-free, and nothing visible after ``t`` breaks it at ``t``."""

    declared = [item.visible_ns for item in indexes if item.slot is not None]
    undeclared = [item.visible_ns for item in indexes if item.slot is None]
    mixed = max(min(declared), min(undeclared)) if declared and undeclared else None
    seconds: dict[int, dict[tuple[int, Fraction], int]] = {}
    for item in indexes:
        if item.slot is not None:
            known = seconds.setdefault(item.slot, {})
            publication = (item.event_ns, Fraction(item.price))
            known[publication] = min(known.get(publication, item.visible_ns), item.visible_ns)
    conflicts = [sorted(known.values())[1] for known in seconds.values() if len(known) > 1]
    return mixed, min(conflicts, default=None)


def _contiguous(trades: Sequence[_Trade]) -> bool:
    """One contiguous run of the declared profile: one run, consecutive native ids, every one visible."""

    first = trades[0]
    return all(
        item.run_first is not None and item.run_first == first.run_first and item.trade_id == first.trade_id + offset
        for offset, item in enumerate(trades)
    )


def _trade_feed(
    trades: Sequence[_Trade], reason: str, continuity: str, instant: int, start: int
) -> tuple[int | None, str, tuple[str, ...]]:
    """NT-D01 trade reading over ``[start, t]``: the largest observed gap and why the span is not proven continuous."""

    if reason:
        return None, reason, ()
    events = [item.event_ns for item in trades]
    witness = bisect.bisect_right(events, start) - 1
    chosen = trades[max(witness, 0) :]
    gaps = [later.event_ns - earlier.event_ns for earlier, later in zip(chosen, chosen[1:], strict=False)]
    gap = max((*gaps, instant - chosen[-1].event_ns))
    if witness < 0:
        reason = "trade_stream_not_observed_back_to_the_span_start"
    elif continuity:
        reason = continuity
    elif not _contiguous(chosen):
        reason = "trade_stream_continuity_broken_in_the_span"
    return gap, reason, (_span_digest([item.digest for item in chosen]),)


def _kline_feed(bars: Sequence[_Bar], reason: str, instant: int, start: int) -> tuple[int | None, str, tuple[str, ...]]:
    """NT-D01 kline reading over ``[start, t]``: a missing 1-minute bar is a gap of the delivered kline feed."""

    if reason:
        return None, reason, ()
    visible = [bar for bar in bars if bar.visible_ns <= instant]
    if not visible:
        return None, "no_exchange_kline_bar_visible_at_the_decision_instant", ()
    witness = bisect.bisect_right([bar.close_ns for bar in visible], start) - 1
    chosen = visible[max(witness, 0) :]
    gaps = [later.open_ns - earlier.close_ns for earlier, later in zip(chosen, chosen[1:], strict=False)]
    gap = max((*gaps, instant - chosen[-1].close_ns))
    reason = "" if witness >= 0 else "exchange_kline_feed_not_observed_back_to_the_span_start"
    return gap, reason, (_span_digest([bar.digest for bar in chosen]),)


def _volume(
    trades: Sequence[_Trade], reason: str, continuity: str, start: int
) -> tuple[str | None, str | None, str, tuple[str, ...]]:
    """NT-D05 reading for the target window opening at ``start``: ``(target, baseline, reason, evidence)``."""

    if reason or continuity:
        return None, None, reason or continuity, ()
    first, end = start - _BASELINE_WINDOWS * _WINDOW_NS, start + _WINDOW_NS
    events = [item.event_ns for item in trades]
    before = bisect.bisect_left(events, first) - 1  # the latest visible trade strictly before the first window
    after = bisect.bisect_left(events, end)  # the earliest visible trade at or after the target window's end
    if before < 0:
        return None, None, "no_visible_trade_before_the_30d_baseline", ()
    if after >= len(trades):
        return None, None, "no_visible_trade_at_or_after_the_target_window_end", ()
    chosen = trades[before : after + 1]
    if not _contiguous(chosen):
        return None, None, "trade_continuity_broken_inside_the_30d_baseline_and_target_windows", ()
    baseline = sum((item.quantity for item in chosen if first <= item.event_ns < start), Fraction(0))
    target = sum((item.quantity for item in chosen if start <= item.event_ns < end), Fraction(0))
    rendered = historical_execution_render_amount(target), historical_execution_render_amount(baseline)
    if None in rendered:
        return None, None, "volume_unrepresentable", ()
    evidence = (chosen[0].digest, chosen[-1].digest, _span_digest([item.digest for item in chosen]))
    return rendered[0], rendered[1], "", evidence


class _MarketData:
    """The rule set v4 facts of one verified archive, instrument and kline feed; every query reads only what is visible
    at its instant and never the admission schedule."""

    def __init__(
        self, dataset: HistoricalPitDataset, *, instrument: str, kline: HistoricalOhlcBarArchive | None
    ) -> None:
        authenticated = _authenticated_series(dataset)
        self._trade_reason, series = _market_series(
            authenticated, DataRequirementKey.LAST_TRADE, "last_trade", instrument
        )
        self._trade_malformed, trades = _series_entries(dataset, series, instrument, _trade_of)
        # The archive's own integrity: native ids never run backwards in event time, so id order is event-time order.
        self._trades: tuple[_Trade, ...] = tuple(sorted(trades, key=lambda item: item.trade_id))  # type: ignore[attr-defined]
        self._index_reason, series = _market_series(
            authenticated, DataRequirementKey.INDEX_PRICE, "index_price", instrument
        )
        self._index_malformed, indexes = _series_entries(dataset, series, instrument, _index_of)
        self._indexes: tuple[_Index, ...] = tuple(sorted(indexes, key=lambda item: (item.event_ns, item.sequence_id)))  # type: ignore[attr-defined]
        self._index_mixed, self._index_conflict = _publication_profile(self._indexes)
        self._kline_reason, self._bars = _kline_index(kline, instrument)

    def facts_at(self, instant: int) -> GovernedPaperEntrySafetyMarketData:  # noqa: C901
        if not historical_execution_wire_int_is_valid(instant, minimum=1):
            raise _fail("market_data_instant_invalid")
        start = (instant // _WINDOW_NS - 1) * _WINDOW_NS  # the open of the latest completed UTC 5-minute window
        series_reason = self._trade_reason
        if not series_reason and self._trade_malformed is not None and self._trade_malformed <= instant:
            series_reason = "last_trade_record_malformed"
        trades = [] if series_reason else [item for item in self._trades if item.visible_ns <= instant]
        trade_reason = series_reason or ("" if trades else "no_trade_visible_at_the_decision_instant")
        continuity = _continuity_reason(trades)
        latest = None if trade_reason else trades[-1]
        trade_gap = _trade_feed(trades, trade_reason, continuity, instant, start)
        kline_gap = _kline_feed(self._bars, self._kline_reason, instant, start)
        index_reason, index = self._index_reason, None
        for since, broken in (
            (self._index_malformed, "index_price_record_malformed"),
            (self._index_mixed, "index_publication_declaration_inconsistent"),
            (self._index_conflict, "index_publication_slot_conflict"),
        ):
            if not index_reason and since is not None and since <= instant:
                index_reason = broken
        if not index_reason:
            index = next((item for item in reversed(self._indexes) if item.visible_ns <= instant), None)
            if index is None:
                index_reason = "no_index_price_visible_at_the_decision_instant"
            elif Fraction(index.price) <= 0:
                index_reason, index = "index_price_not_positive", None
        target, baseline, volume_reason, volume_evidence = _volume(trades, series_reason, continuity, start)
        return GovernedPaperEntrySafetyMarketData(
            trade_reason=trade_reason,
            trade_record_digest=None if latest is None else latest.digest,
            trade_event_time_ns=None if latest is None else latest.event_ns,
            trade_price=None if latest is None else latest.price,
            trade_gap_ns=trade_gap[0],
            trade_gap_reason=trade_gap[1],
            trade_gap_evidence=trade_gap[2],
            kline_gap_ns=kline_gap[0],
            kline_gap_reason=kline_gap[1],
            kline_gap_evidence=kline_gap[2],
            index_reason=index_reason,
            index_record_digest=None if index is None else index.digest,
            index_event_time_ns=None if index is None else index.event_ns,
            index_price=None if index is None else index.price,
            index_slot_ns=None if index is None or index.slot is None else _INDEX_SLOT_NS,
            volume_target=target,
            volume_baseline=baseline,
            volume_reason=volume_reason,
            volume_evidence=volume_evidence,
        )


def governed_paper_entry_safety_market_data(
    dataset: HistoricalPitDataset,
    *,
    instrument: str,
    decision_time_ns: int,
    kline_archive: HistoricalOhlcBarArchive | None = None,
) -> GovernedPaperEntrySafetyMarketData:
    """The rule set v4 market-data facts of ``instrument`` at ``decision_time_ns``, exactly as the gate derives them.

    The archive must be authentic, READY and advancing, and the kline archive (the kline feed candidate, None for none)
    authentic; both are verified here. Malformed or non-authentic input raises ``GovernedPaperEntrySafetyError``. Pure.
    """

    if (
        type(dataset) is not HistoricalPitDataset
        or not verify_historical_pit_dataset(dataset).intact
        or dataset.status is not EdgeEvidenceStatus.READY
        or dataset.advances is not True
    ):
        raise _fail("market_data_archive_not_authentic")
    if kline_archive is not None and (
        type(kline_archive) is not HistoricalOhlcBarArchive
        or not verify_historical_ohlc_bar_archive(kline_archive).intact
    ):
        raise _fail("market_data_kline_archive_not_authentic")
    if type(instrument) is not str or instrument == "":
        raise _fail("market_data_instrument_invalid")
    return _MarketData(dataset, instrument=instrument, kline=kline_archive).facts_at(decision_time_ns)


def governed_paper_entry_safety_portfolio_facts(
    snapshot: HistoricalExecutionDecisionPortfolioSnapshot | None,
) -> dict[str, object]:
    """The rule set v3 observation facts of one decision: its governed decision snapshot, or none when not computed."""

    if snapshot is None:
        return {"portfolio_present": True}
    if type(snapshot) is not HistoricalExecutionDecisionPortfolioSnapshot:
        raise _fail("portfolio_snapshot_malformed")
    return {
        "portfolio_present": True,
        "portfolio_snapshot_digest": snapshot.snapshot_digest,
        "position_quantity": snapshot.position_quantity,
        "order_in_flight": snapshot.order_in_flight,
        "portfolio_mark_record_digest": snapshot.mark_record_digest,
        "portfolio_mark_price": snapshot.mark_price,
        "portfolio_nav": snapshot.nav,
        "portfolio_nav_reason": snapshot.nav_reason,
        "day_start_ns": snapshot.day_start_ns,
        "day_start_nav": snapshot.day_start_nav,
        "day_start_reason": snapshot.day_start_reason,
        "candidate_position_quantity": snapshot.candidate_position_quantity,
        "candidate_nav": snapshot.candidate_nav,
        "candidate_nav_reason": snapshot.candidate_nav_reason,
    }


def governed_paper_entry_safety_kill_switch_facts(
    ladder: GovernedPaperKillSwitchLadder, time_ns: int
) -> GovernedPaperEntrySafetyKillSwitch:
    """The rule set v5 observation facts of the decision at ``time_ns``, read from its evaluation's ladder at that
    decision's own DECISION phase: after the funding and protective events of its nanosecond, before its fills."""

    phase = GOVERNED_PAPER_KILL_SWITCH_DECISION_PHASE
    level, setting = governed_paper_kill_switch_level_at(ladder, time_ns, phase=phase)
    bound = level > 0 and setting is not None
    # below KS-3 the bound is the level of the triggers proven at the instant; an absorbed KS-3 rests on its escalation
    proving = (
        setting.proven_trigger_ids  # type: ignore[union-attr]
        if level == 3
        else governed_paper_kill_switch_proven_at(ladder, time_ns, phase=phase)
    )
    return GovernedPaperEntrySafetyKillSwitch(
        level=level,
        proving_trigger_ids=proving if bound else (),
        unproven_trigger_ids=governed_paper_kill_switch_unproven_at(ladder, time_ns, phase=phase),
        unmeasured_trigger_ids=governed_paper_kill_switch_unmeasured(ladder),
        ladder_digest=ladder.ladder_digest,
        transition_digest=setting.transition_digest if bound else None,  # type: ignore[union-attr]
    )


@dataclass(frozen=True)
class _GovernedRun:
    """The one engine re-run of an evaluation (rule set v3 on): its snapshots by decision and, under rule set v5, the
    ladder derived from that same re-run."""

    snapshots: dict[int, HistoricalExecutionDecisionPortfolioSnapshot]
    ladder: GovernedPaperKillSwitchLadder | None
    exact: dict[int, HistoricalExecutionDecisionExactValues]
    # Rule set v5 on: the governed outcome of that same re-run (the v2 ledger of rule set v9 reads it).
    outcome: HistoricalExecutionGovernedPaperOutcome | None = None
    # Rule set v5 on: the exact Kelly inputs of every closed trade of that same re-run (rule set v11 reads them).
    trade_exact: tuple[HistoricalExecutionTradeExactValues, ...] = ()


def _governed_run(
    portfolio: object,
    *,
    run: HistoricalDecisionRun,
    economics_policy_digest: str,
    protection: GovernedPaperEntrySafetyProtection | None,
    ladder: tuple[HistoricalExecutionEconomicsPolicy, HistoricalPitDataset, bool, GovernedPaperRiskContext | None]
    | None,
) -> _GovernedRun | None:
    """The decision snapshots the one engine derives for this evaluation (rule set v3), keyed by decision sequence.

    ``ladder`` (rule set v5) is the economics policy, the archive, the single-instrument fact the kill-switch ladder
    reads and (rule set v10) the risk context its T8 reads. The ladder then derives the decision portfolio from the same
    ONE engine re-run whose snapshots are read here (``derive_governed_paper_kill_switch_ladder``). Only an
    information-time schedule v4 has a decision portfolio: any other schedule is ``portfolio_not_derivable``.
    """

    if portfolio is None:
        return None
    if type(portfolio) is not GovernedPaperEntrySafetyPortfolio:
        raise _fail("portfolio_malformed")
    if protection is None:
        raise _fail("portfolio_without_a_protective_context")
    economics = portfolio.economics
    if type(economics) is not HistoricalExecutionEconomicsResult:
        raise _fail("portfolio_economics_malformed")
    if (
        economics.run_digest != run.run_digest
        or economics.economics_policy_digest != economics_policy_digest
        or economics.position_management_policy_digest != protection.position_management_policy.policy_digest
        or economics.ohlc_archive_digest != protection.ohlc_archive.archive_digest
    ):
        raise _fail("portfolio_economics_not_of_this_evaluation")
    derived_ladder: GovernedPaperKillSwitchLadder | None = None
    exact: dict[int, HistoricalExecutionDecisionExactValues] = {}
    outcome: HistoricalExecutionGovernedPaperOutcome | None = None
    trade_exact: tuple[HistoricalExecutionTradeExactValues, ...] = ()
    try:  # derived, never accepted: the engine re-proves the economics and re-runs it under the schedule
        if ladder is None:
            derived = simulate_historical_execution_governed_paper_decision_portfolio(
                economics, expected_result_digest=economics.result_digest, schedule=portfolio.schedule
            )
        else:
            policy, dataset, single, risk = ladder
            derivation = (
                derive_governed_paper_kill_switch_ladder(
                    policy=policy,
                    dataset=dataset,
                    economics=economics,
                    schedule=portfolio.schedule,
                    single_instrument_portfolio=single,
                )
                if risk is None
                else derive_governed_paper_kill_switch_risk_ladder(
                    policy=policy,
                    dataset=dataset,
                    economics=economics,
                    schedule=portfolio.schedule,
                    single_instrument_portfolio=single,
                    risk=risk,
                )
            )
            derived, derived_ladder, outcome = derivation.portfolio, derivation.ladder, derivation.outcome
            exact = {item.decision_sequence: item for item in derivation.exact_values}
            trade_exact = derivation.trade_exact_values
    except HistoricalExecutionEconomicsError as exc:
        raise _fail("portfolio_not_derivable") from exc
    except GovernedPaperKillSwitchError as exc:
        raise _fail("kill_switch_ladder_not_derivable") from exc
    return _GovernedRun(
        {item.decision_sequence: item for item in derived.snapshots}, derived_ladder, exact, outcome, trade_exact
    )


def governed_paper_entry_safety_entry_sequences(run: HistoricalDecisionRun) -> tuple[int, ...]:
    """The decisions this gate evaluates, in time order: every one whose resulting direction is LONG or SHORT."""

    if type(run) is not HistoricalDecisionRun:
        raise _fail("decision_run_or_archive_malformed")
    return tuple(item.decision_sequence for item in run.decisions if item.resulting_direction in _ENTRY_DIRECTIONS)


def governed_paper_entry_safety_sequential_refusals(
    entries: tuple[int, ...], refusals_under: Callable[[tuple[int, ...]], tuple[int, ...]]
) -> tuple[int, ...]:
    """The refusals of rule set v3's sequential admission: the unique schedule that refuses exactly its own refusals.

    ``entries`` are the entry decisions in time order; ``refusals_under(refused)`` evaluates every entry on the decision
    portfolio of the schedule refusing ``refused``. Starting from every entry refused, each round replaces the refusals
    by the evaluation under them. A decision's portfolio depends only on the admissions before it, so round k is exact
    for the first k entries and the rounds settle on the fixed point within ``len(entries) + 1`` evaluations. A
    non-converging evaluation (impossible for a causal one) raises ``GovernedPaperEntrySafetyError``.
    """

    refused = entries
    for _ in range(len(entries) + 1):
        following = refusals_under(refused)
        if following == refused:
            return refused
        refused = following
    raise _fail("sequential_admission_not_converged")


def governed_paper_entry_safety_incubation_basis(decision: GovernedPaperEntrySafetyDecision) -> bool:
    """Whether a decision is admitted on the PAPER_INCUBATION basis (rule set v12): permitted, with at least one check
    ``COLD_START_EXCEPTED``. Such a decision is one incubation attempt."""

    if type(decision) is not GovernedPaperEntrySafetyDecision:
        raise _fail("decision_malformed")
    return decision.entry_permitted and governed_paper_incubation_admitted_basis(
        [check.status.value for check in decision.checks]
    )


@dataclass(frozen=True)
class _Incubation:
    """The one incubation authority of an evaluation before any attempt, and exactly what it was derived from."""

    context: GovernedPaperIncubationContext
    lineage: GovernedPaperIncubationLineage
    horizon_ns: int
    trades: tuple[tuple[int, str], ...]
    own_history: GovernedPaperOwnHistoryEvidence | None
    authority: GovernedPaperIncubationAuthority


def _incubation_facts(
    context: GovernedPaperIncubationContext,
    *,
    genesis_authority: GovernedPaperGenesisAuthority,
    horizon_ns: int,
    kelly_evidence: GovernedPaperKellyEvidence,
    own_history: GovernedPaperOwnHistoryEvidence | None = None,
) -> _Incubation:
    try:
        # the verified genesis authority's canonical reconstructions: the static validation identities a record must
        # bind are re-derived from its EF-7 decision, never read from the record
        lineage = governed_paper_incubation_lineage(genesis_authority)
        trades = tuple((item.knowledge_ns, item.trade_class) for item in kelly_evidence.trades)
        authority = derive_governed_paper_incubation_authority(
            context, lineage=lineage, horizon_ns=horizon_ns, known_trades=trades, own_history=own_history
        )
    except GovernedPaperIncubationError as exc:
        raise _fail("incubation_evidence_not_derivable") from exc
    return _Incubation(context, lineage, horizon_ns, trades, own_history, authority)


def _incubation_pass(
    pending: list[GovernedPaperEntrySafetyObservation],
    *,
    facts: _Incubation,
    kelly_readings: dict[int, GovernedPaperKellyReading],
) -> tuple[list[GovernedPaperEntrySafetyDecision], GovernedPaperIncubationEvidence]:
    """Rule set v12 on: every entry in decision order on the one incubation authority, each reading the attempts admitted
    before it; then the evidence over the completed attempt ledger."""

    context, authority, own_history = facts.context, facts.authority, facts.own_history
    try:
        decisions: list[GovernedPaperEntrySafetyDecision] = []
        readings: list[GovernedPaperIncubationReading] = []
        ledger: list[tuple[int, int]] = []
        for item in pending:
            reading = build_governed_paper_incubation_reading(
                authority,
                kelly=kelly_readings[item.decision_sequence],
                attempts_before=tuple(instant for _, instant in ledger),
                context=context,
                own_history=own_history,
            )
            decision = evaluate_governed_paper_entry_safety(
                replace(item, incubation=GovernedPaperEntrySafetyIncubation(reading, authority.authority_digest))
            )
            readings.append(reading)
            decisions.append(decision)
            if governed_paper_entry_safety_incubation_basis(decision):
                ledger.append((decision.decision_sequence, decision.decision_time_ns))
        evidence = build_governed_paper_incubation_evidence(
            context,
            lineage=facts.lineage,
            horizon_ns=facts.horizon_ns,
            known_trades=facts.trades,
            readings=readings,
            attempts=ledger,
            own_history=own_history,
        )
    except GovernedPaperIncubationError as exc:
        raise _fail("incubation_evidence_not_derivable") from exc
    return decisions, evidence


def build_governed_paper_entry_safety_evidence(
    *,
    authority: GovernedPaperGenesisAuthority,
    run: HistoricalDecisionRun,
    dataset: HistoricalPitDataset,
    invalidated_from_ns: int | None,
    protection: GovernedPaperEntrySafetyProtection | None = None,
    portfolio: GovernedPaperEntrySafetyPortfolio | None = None,
    market_data: bool = False,
    kill_switch: bool = False,
    regime: GovernedPaperEntrySafetyRegimeContext | None = None,
    system_safety: bool = False,
    sizing: GovernedPaperSizingContext | None = None,
    protective_ledger: GovernedPaperProtectiveLedgerContext | None = None,
    risk: GovernedPaperRiskContext | None = None,
    kelly: bool = False,
    incubation: GovernedPaperIncubationContext | None = None,
    protective_lifecycle: GovernedPaperProtectiveLifecycleContext | None = None,
    own_history: GovernedPaperEntrySafetyOwnHistoryContext | None = None,
) -> GovernedPaperEntrySafetyEvidence:
    """Evaluate every entry decision of ``run`` over the archive ``dataset`` it was built from (see the module docstring).

    The run must be the genesis's own READY + PASS run over this archive and the archive the genesis's; the visible
    observations re-verify the archive and the economics policy. ``protection`` (rule set v2) is the verified protective
    context the day seal derives; without it the evaluation is rule set v1, unchanged. ``portfolio`` (rule set v3, only
    with ``protection``) is the replayed protective economics of this run and the schedule under evaluation, from which
    the one engine derives the decision portfolio. ``market_data=True`` (rule set v4, only with ``portfolio``) measures
    NT-D01, NT-D03, NT-D04 and NT-D05 on the archive's own market-data series and the protective context's OHLC
    archive as the kline feed candidate. ``kill_switch=True`` (rule set v5, only with ``market_data``) reads NT-R01 and
    NT-T02 on the proven lower-bound §1.19 ladder of the same governed re-run. ``regime`` (rule set v6, only with
    ``kill_switch``) is the verified regime context the day seal supplies: the evaluation derives its regime evidence over
    ``[G, run end)`` from it and the archive, and reads every entry's regime facts from that evidence.
    ``system_safety=True`` (rule set v7, only with ``regime``) evaluates SYSTEM-STATE on the §1.29 proven lower bound and
    appends HZ-STOP, HZ-LIMITS and SCALE-1; the evidence binds the derived system-state readings of every entry.
    ``sizing`` (rule set v8, only with ``system_safety``) is the verified sizing context the day seal supplies: the
    schedule under evaluation must be the schedule v5 carrying exactly the derived fill-time bounds, the evaluation derives
    every entry's ENVELOPE_FIT and CTR depth-cap readings from the same engine re-run, reads SCALE-1 under A9' and binds
    the sizing evidence. ``protective_ledger`` (rule set v9, only with ``sizing``) is the verified v2 ledger context the
    day seal supplies (its IR-2 integrity proofs): the schedule under evaluation must be the schedule v6 carrying exactly
    the halt and flatten windows the context implies, the evaluation derives the v2 ledger from the same engine re-run,
    its ladder and the entries' system-state readings, appends PROTECTIVE-LEDGER and binds the ledger evidence. ``risk``
    (rule set v10, only with ``protective_ledger``) is the RECORD B risk context the day seal supplies: the schedule under
    evaluation must be the schedule v7 carrying exactly the CVaR bounds the context implies, the ladder reads T8, the
    evaluation derives every entry's risk readings from the same engine re-run, reads NT-R03, NT-R05, NT-M01, NT-X03,
    HZ-LIMITS and the system state v2 on them, appends the §1.18, HZB-1 and §7.2 checks and binds the risk evidence.
    ``kelly=True`` (rule set v11, only with ``risk``): the schedule under evaluation must be the schedule v8, the evaluation
    derives every entry's RECORD A Kelly reading from the same engine re-run at its exact FCD-01 R-4 fraction, reads
    SCALE-1's Kelly-fit term on it and binds the Kelly evidence. ``incubation`` (rule set v12, only with ``kelly``) is the
    incubation context the day seal supplies: the schedule under evaluation must be a schedule v9, the evaluation derives
    the one incubation authority of the genesis's lineage-edge key, evaluates the entries in decision order on it with the
    attempts admitted before each, and binds the incubation evidence. ``protective_lifecycle`` (rule set v14, only with
    ``incubation`` and a policy v3) names the market-volume source the day seal supplies: the schedule under evaluation must
    be a schedule v11, the evaluation derives the lifecycle ledger from the same engine re-run, its ladder, the entries'
    system-state readings and the sources, reads PROTECTIVE-LEDGER on it and binds it in place of the v2 ledger; the
    ``protection`` then carries the proof of the DEC-1 authority behind its window. ``own_history`` (rule set v15, only with
    ``protective_lifecycle``) is the own-history context the day seal supplies: the schedule under evaluation must be a
    schedule v12, the evaluation derives the own history of the lineage from its replay, reads the edge-health, edge-state,
    fill-rate, activation, allocation and incubation checks on it and binds it; the EF-8 receipts it carries must refuse from
    ``invalidated_from_ns``. A malformed or foreign input raises ``GovernedPaperEntrySafetyError``. Pure.
    """

    if type(authority) is not GovernedPaperGenesisAuthority:
        raise _fail("genesis_authority_malformed")
    if type(run) is not HistoricalDecisionRun or type(dataset) is not HistoricalPitDataset:
        raise _fail("decision_run_or_archive_malformed")
    if invalidated_from_ns is not None and not historical_execution_wire_int_is_valid(invalidated_from_ns, minimum=0):
        raise _fail("invalidated_from_ns_invalid")
    if type(market_data) is not bool:
        raise _fail("market_data_flag_malformed")
    if type(kill_switch) is not bool:
        raise _fail("kill_switch_flag_malformed")
    if kill_switch and not market_data:
        raise _fail("kill_switch_without_the_market_data_rule_set")
    if regime is not None and type(regime) is not GovernedPaperEntrySafetyRegimeContext:
        raise _fail("regime_context_malformed")
    if regime is not None and not kill_switch:
        raise _fail("regime_without_the_kill_switch_rule_set")
    if type(system_safety) is not bool:
        raise _fail("system_safety_flag_malformed")
    if system_safety and regime is None:
        raise _fail("system_safety_without_the_regime_rule_set")
    if sizing is not None and type(sizing) is not GovernedPaperSizingContext:
        raise _fail("sizing_context_malformed")
    if sizing is not None and not system_safety:
        raise _fail("sizing_without_the_system_safety_rule_set")
    if protective_ledger is not None and type(protective_ledger) is not GovernedPaperProtectiveLedgerContext:
        raise _fail("protective_ledger_context_malformed")
    if protective_ledger is not None and sizing is None:
        raise _fail("protective_ledger_without_the_sizing_chain_rule_set")
    if risk is not None and type(risk) is not GovernedPaperRiskContext:
        raise _fail("risk_context_malformed")
    if risk is not None and protective_ledger is None:
        raise _fail("risk_without_the_protective_ledger_rule_set")
    if type(kelly) is not bool:
        raise _fail("kelly_flag_malformed")
    if kelly and risk is None:
        raise _fail("kelly_without_the_risk_measurement_rule_set")
    if incubation is not None and type(incubation) is not GovernedPaperIncubationContext:
        raise _fail("incubation_context_malformed")
    if incubation is not None and not kelly:
        raise _fail("incubation_without_the_kelly_rule_set")
    if protective_lifecycle is not None and type(protective_lifecycle) is not GovernedPaperProtectiveLifecycleContext:
        raise _fail("protective_lifecycle_context_malformed")
    if protective_lifecycle is not None and incubation is None:
        raise _fail("protective_lifecycle_without_the_incubation_rule_set")
    if own_history is not None and (
        type(own_history) is not GovernedPaperEntrySafetyOwnHistoryContext
        or type(own_history.lifecycle) is not tuple
        or not own_history.lifecycle
    ):
        raise _fail("own_history_context_malformed")
    if own_history is not None and protective_lifecycle is None:
        raise _fail("own_history_without_the_protective_lifecycle_rule_set")
    genesis = authority.genesis
    protection = _canonical_protection(
        protection, instrument=genesis.instrument, lifecycle=protective_lifecycle is not None
    )
    # The engine re-runs a schedule v11 or v12 under a policy v3 and no other schedule under one, so this settles that the
    # schedule is one of the two; which of them follows with the own history below.
    if protection is not None and (
        historical_position_management_protective_method(protection.position_management_policy) is not None
    ) is not (protective_lifecycle is not None):
        raise _fail("protective_lifecycle_policy_and_rule_set_mismatch")
    if run.status is not EdgeEvidenceStatus.READY or run.gate_verdict is not EdgeGateVerdict.PASS:
        raise _fail("decision_run_not_ready")
    if (
        run.dataset_digest != dataset.dataset_digest
        or run.executable_binding_digest != genesis.executable_binding_digest
        or run.instrument != genesis.instrument
        or run.evaluation_start_ns != genesis.genesis_start_ns
        or dataset.source_manifest_digest != genesis.source_manifest_digest
        or dataset.data_requirement_registry_digest != genesis.data_requirement_registry_digest
    ):
        raise _fail("decision_run_or_archive_not_of_the_genesis")
    policy = authority.economics_policy
    single = _single_instrument_portfolio(authority)
    governed = _governed_run(
        portfolio,
        run=run,
        economics_policy_digest=genesis.economics_policy_digest,
        protection=protection,
        ladder=(policy, dataset, single, risk) if kill_switch else None,
    )
    snapshots = None if governed is None else governed.snapshots
    if market_data and snapshots is None:
        raise _fail("market_data_without_a_governed_portfolio")
    if governed is not None and (
        portfolio.schedule.schema_version in HISTORICAL_EXECUTION_SIZING_BOUND_SCHEDULE_SCHEMA_VERSIONS  # type: ignore[union-attr]
    ) is not (sizing is not None):
        raise _fail("sizing_schedule_and_rule_set_mismatch")
    if governed is not None and (
        portfolio.schedule.schema_version in HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSIONS  # type: ignore[union-attr]
    ) is not (protective_ledger is not None):
        raise _fail("protective_ledger_schedule_and_rule_set_mismatch")
    if governed is not None and (
        portfolio.schedule.schema_version in HISTORICAL_EXECUTION_RISK_BOUND_SCHEDULE_SCHEMA_VERSIONS  # type: ignore[union-attr]
    ) is not (risk is not None):
        raise _fail("risk_schedule_and_rule_set_mismatch")
    if (
        governed is not None
        and (
            portfolio.schedule.schema_version in HISTORICAL_EXECUTION_KELLY_FIT_SCHEDULE_SCHEMA_VERSIONS  # type: ignore[union-attr]
        )
        is not kelly
    ):
        raise _fail("kelly_schedule_and_rule_set_mismatch")
    if governed is not None and (
        portfolio.schedule.schema_version in HISTORICAL_EXECUTION_INCUBATION_SCHEDULE_SCHEMA_VERSIONS  # type: ignore[union-attr]
    ) is not (incubation is not None):
        raise _fail("incubation_schedule_and_rule_set_mismatch")
    if governed is not None and (
        portfolio.schedule.schema_version == HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION  # type: ignore[union-attr]
    ) is not (own_history is not None):
        raise _fail("own_history_schedule_and_rule_set_mismatch")
    risk_evidence: GovernedPaperRiskEvidence | None = None
    risk_readings: dict[int, GovernedPaperRiskReading] = {}
    kelly_evidence: GovernedPaperKellyEvidence | None = None
    kelly_readings: dict[int, GovernedPaperKellyReading] = {}
    if risk is not None:
        entries = tuple(
            (item.decision_sequence, item.decision_time_ns, item.resulting_direction)
            for item in run.decisions
            if item.resulting_direction in _ENTRY_DIRECTIONS
        )
        try:  # derived, never accepted: the policy, approval, archive, dataset and re-run facts are re-proven
            market = derive_governed_paper_risk_market(
                risk,
                dataset=dataset,
                instrument=genesis.instrument,
                start_ns=genesis.genesis_start_ns,
                horizon_ns=run.evaluation_end_ns,
            )
            if portfolio.schedule.cvar_bounds != governed_paper_risk_fill_bounds(market):  # type: ignore[union-attr]
                raise _fail("risk_schedule_bounds_not_the_derived_bounds")
            risk_evidence = derive_governed_paper_risk_evidence(
                risk,
                dataset=dataset,
                instrument=genesis.instrument,
                start_ns=genesis.genesis_start_ns,
                horizon_ns=run.evaluation_end_ns,
                decisions=entries,
                snapshots=snapshots,  # type: ignore[arg-type]
                exact_values=governed.exact,  # type: ignore[union-attr]
                outcome=governed.outcome,  # type: ignore[union-attr]
                economics_policy=policy,
                position_management_policy=protection.position_management_policy,  # type: ignore[union-attr]
                position_management_archive=protection.ohlc_archive,  # type: ignore[union-attr]
                single_instrument_portfolio=single,
            )
        except GovernedPaperRiskError as exc:
            raise _fail("risk_evidence_not_derivable") from exc
        risk_readings = {item.decision_sequence: item for item in risk_evidence.readings}
        if kelly:
            try:  # derived, never accepted: the producer re-proves the replay authority and reads only its own facts
                kelly_evidence = derive_governed_paper_kelly_evidence(
                    result=portfolio.economics,  # type: ignore[union-attr]
                    expected_result_digest=portfolio.economics.result_digest,  # type: ignore[union-attr]
                    outcome=governed.outcome,  # type: ignore[union-attr,arg-type]
                    trade_exact_values=governed.trade_exact,  # type: ignore[union-attr]
                    dataset=dataset,
                    economics_policy=policy,
                    position_management_policy=protection.position_management_policy,  # type: ignore[union-attr]
                    position_management_archive=protection.ohlc_archive,  # type: ignore[union-attr]
                    risk=risk,
                    instrument=genesis.instrument,
                    start_ns=genesis.genesis_start_ns,
                    horizon_ns=run.evaluation_end_ns,
                )
            except GovernedPaperKellyError as exc:
                raise _fail("kelly_evidence_not_derivable") from exc
            kelly_readings = {item.decision_sequence: item for item in kelly_evidence.readings}
            if set(kelly_readings) != set(risk_readings):  # pragma: no cover - both read every entry of the same run
                raise _fail("kelly_evidence_not_derivable")
    own_evidence: GovernedPaperOwnHistoryEvidence | None = None
    incubation_facts: _Incubation | None = None
    if own_history is not None:
        try:  # derived, never accepted: the replay, the source, its releases and the receipts are re-proven by the derivation
            own_evidence = derive_governed_paper_own_history(
                own_history.source,
                lineage=governed_paper_own_history_lineage(authority),
                lifecycle=own_history.lifecycle,
                result=portfolio.economics,  # type: ignore[union-attr]
                expected_result_digest=portfolio.economics.result_digest,  # type: ignore[union-attr]
                outcome=governed.outcome,  # type: ignore[union-attr,arg-type]
                dataset=dataset,
            )
        except (GovernedPaperOwnHistoryError, GovernedPaperOwnHistorySourceError) as exc:
            raise _fail("own_history_not_derivable") from exc
        if own_evidence.lifecycle_refused_from_ns != invalidated_from_ns:
            raise _fail("own_history_lifecycle_not_of_the_evaluation")
        incubation_facts = _incubation_facts(
            incubation,  # type: ignore[arg-type]
            genesis_authority=authority,
            horizon_ns=run.evaluation_end_ns,
            kelly_evidence=kelly_evidence,  # type: ignore[arg-type]
            own_history=own_evidence,
        )
    observations = historical_execution_visible_observations(dataset, policy=policy, instrument=genesis.instrument)
    # the archive is verified just above and the kline feed candidate in ``_canonical_protection``
    market = (
        _MarketData(dataset, instrument=genesis.instrument, kline=protection.ohlc_archive)  # type: ignore[union-attr]
        if market_data
        else None
    )
    registered = get_strategy_executable_profile(PASSIVE_FUNDING_CARRY_V1)
    family_b = (
        run.profile_id == registered.profile_id and run.profile_semantics_digest == registered.profile_semantics_digest
    )
    ladder = None if governed is None else governed.ladder
    regime_evidence: GovernedPaperRegimeEvidence | None = None
    readings: dict[int, GovernedPaperRegimeReading] = {}
    entries: tuple[tuple[int, int, str], ...] = ()
    if regime is not None:
        entries = tuple(
            (item.decision_sequence, item.decision_time_ns, item.resulting_direction)
            for item in run.decisions
            if item.resulting_direction in _ENTRY_DIRECTIONS
        )
        try:  # derived, never accepted: the policy, approval, bars and books are re-proven by the derivation
            regime_evidence = derive_governed_paper_regime_evidence(
                policy=regime.policy,
                approval=regime.approval,
                archive=regime.archive,
                dataset=dataset,
                instrument=genesis.instrument,
                genesis_start_ns=genesis.genesis_start_ns,
                horizon_ns=run.evaluation_end_ns,
                decisions=entries,
                latency_ns=policy.latency_ns,
            )
        except GovernedPaperRegimeError as exc:
            raise _fail("regime_evidence_not_derivable") from exc
        readings = {item.decision_sequence: item for item in regime_evidence.readings}
    sizing_evidence: GovernedPaperSizingEvidence | None = None
    sizing_readings: dict[int, GovernedPaperSizingReading] = {}
    if sizing is not None:
        try:  # derived, never accepted: the bounds, readings and CTR source are re-proven by the derivation
            sizing_evidence = derive_governed_paper_sizing_evidence(
                authority=authority,
                run=run,
                dataset=dataset,
                schedule=portfolio.schedule,  # type: ignore[union-attr]
                snapshots=snapshots,  # type: ignore[arg-type]
                exact_values=governed.exact,  # type: ignore[union-attr]
                context=sizing,
                own_history=None
                if incubation_facts is None
                else GovernedPaperSizingOwnHistory(own_evidence, regime_evidence, incubation_facts.authority),  # type: ignore[arg-type]
            )
        except (
            GovernedPaperSizingError,
            GovernedPaperCtrError,
            GovernedPaperAllocationError,
            GovernedPaperEdgeActivationError,
            GovernedPaperRegimeError,
            GovernedPaperIncubationError,
        ) as exc:
            raise _fail("sizing_evidence_not_derivable") from exc
        sizing_readings = {item.decision_sequence: item for item in sizing_evidence.readings}
    own_facts: dict[int, GovernedPaperEntrySafetyOwnHistory] = {}
    if own_evidence is not None:
        try:
            legs = governed_paper_regime_activation_legs(regime_evidence, tuple(item[1] for item in entries))  # type: ignore[arg-type]
        except GovernedPaperRegimeError as exc:  # pragma: no cover - the evidence derived just above over these entries
            raise _fail("regime_evidence_not_derivable") from exc
        for (sequence, _, _), (_, market_state) in zip(entries, legs, strict=True):
            own_facts[sequence] = GovernedPaperEntrySafetyOwnHistory(
                own_evidence.reading_of(sequence),
                governed_paper_regime_activation_leg(GovernedPaperEdgeActivationLegName.MARKET_STATE, market_state),
                governed_paper_exchange_health_leg(),
                own_evidence.evidence_digest,
            )
    pending: list[GovernedPaperEntrySafetyObservation] = []
    for decision in run.decisions:
        if decision.resulting_direction not in _ENTRY_DIRECTIONS:
            continue
        instant = decision.decision_time_ns
        book = observations.latest_book_update(instant)
        mark = observations.latest_mark(instant)
        lookback = observations.latest_mark(instant - _RETURN_LOOKBACK_NS) if instant >= _RETURN_LOOKBACK_NS else None
        observation = GovernedPaperEntrySafetyObservation(
            decision_sequence=decision.decision_sequence,
            decision_time_ns=instant,
            decision_digest=decision.decision_digest,
            instrument=genesis.instrument,
            target_direction=decision.resulting_direction,
            family_b_applicable=family_b,
            genesis_start_ns=genesis.genesis_start_ns,
            latency_tier_id=policy.latency_tier_id,
            latency_ns=policy.latency_ns,
            single_instrument_portfolio=single,
            lifecycle_invalidated=invalidated_from_ns is not None and invalidated_from_ns <= instant,
            book_update_record_digest=None if book is None else book[0],
            book_update_event_time_ns=None if book is None else book[1],
            mark_record_digest=None if mark is None else mark[0],
            mark_price=None if mark is None else mark[1],
            lookback_mark_record_digest=None if lookback is None else lookback[0],
            lookback_mark_price=None if lookback is None else lookback[1],
            **_protection_facts(  # type: ignore[arg-type]
                protection, instant=instant, max_execution_delay_ns=policy.max_execution_delay_ns
            ),
            **(  # type: ignore[arg-type]
                {}
                if snapshots is None
                else governed_paper_entry_safety_portfolio_facts(snapshots.get(decision.decision_sequence))
            ),
            market_data=None if market is None else market.facts_at(instant),
            kill_switch=None if ladder is None else governed_paper_entry_safety_kill_switch_facts(ladder, instant),
            regime=None
            if regime_evidence is None
            else GovernedPaperEntrySafetyRegime(readings[decision.decision_sequence], regime_evidence.evidence_digest),
            system_safety=system_safety,
            sizing=None
            if sizing_evidence is None
            else GovernedPaperEntrySafetySizing(
                sizing_readings[decision.decision_sequence], sizing_evidence.evidence_digest
            ),
            risk=None
            if risk_evidence is None
            else GovernedPaperEntrySafetyRisk(risk_readings[decision.decision_sequence], risk_evidence.evidence_digest),
            kelly=None
            if kelly_evidence is None
            else GovernedPaperEntrySafetyKelly(
                kelly_readings[decision.decision_sequence], kelly_evidence.evidence_digest
            ),
            own_history=own_facts.get(decision.decision_sequence),
        )
        pending.append(observation)
    # The same derivation the decisions' SYSTEM-STATE and SCALE-1 read; it never reads the ledger, so it comes first.
    system_states = (
        [governed_paper_entry_safety_system_state_reading(item) for item in pending] if system_safety else []
    )
    ledger_evidence: GovernedPaperProtectiveLedgerEvidence | None = None
    lifecycle_evidence: GovernedPaperProtectiveLifecycleEvidence | None = None
    if protective_lifecycle is not None:
        try:  # derived, never accepted: the sources, re-run, ladder and readings are re-proven by the derivation
            lifecycle_evidence = derive_governed_paper_protective_lifecycle_ledger(
                GovernedPaperProtectiveSources(
                    genesis_digest=genesis.genesis_digest,
                    dataset=dataset,
                    economics=portfolio.economics,  # type: ignore[union-attr]
                    economics_policy=policy,
                    management_policy=protection.position_management_policy,  # type: ignore[union-attr]
                    ohlc_archive=protection.ohlc_archive,  # type: ignore[union-attr]
                    authority=protection.protective_authority,  # type: ignore[union-attr]
                    integrity=protective_ledger,  # type: ignore[arg-type]
                    ctr=sizing.ctr_source,  # type: ignore[union-attr]
                    market_volume=protective_lifecycle.market_volume_source,
                ),
                outcome=governed.outcome,  # type: ignore[union-attr,arg-type]
                ladder=ladder,  # type: ignore[arg-type]
                system_states=system_states,
            )
        except (GovernedPaperProtectivePlanError, GovernedPaperProtectiveLifecycleLedgerError) as exc:
            raise _fail("protective_lifecycle_not_derivable") from exc
        pending = [
            replace(
                item,
                protective_ledger=GovernedPaperEntrySafetyProtectiveLedger(
                    governed_paper_protective_lifecycle_open_at(lifecycle_evidence, item.decision_time_ns),
                    governed_paper_protective_lifecycle_halted_at(lifecycle_evidence, item.decision_time_ns),
                    lifecycle_evidence.evidence_digest,
                ),
                protective_lifecycle=True,
            )
            for item in pending
        ]
    elif protective_ledger is not None:
        try:  # derived, never accepted: the re-run, ladder, readings and IR-2 proofs are re-proven by the derivation
            ledger_evidence = derive_governed_paper_protective_ledger(
                genesis_digest=genesis.genesis_digest,
                instrument=genesis.instrument,
                start_ns=genesis.genesis_start_ns,
                outcome=governed.outcome,  # type: ignore[union-attr,arg-type]
                ladder=ladder,  # type: ignore[arg-type]
                system_states=system_states,
                decision_instants=tuple(item.decision_time_ns for item in run.decisions),
                context=protective_ledger,
                book_source_digest=dataset.source_manifest_digest,
                depth_cap_fraction=policy.visible_depth_cap_fraction,
            )
        except GovernedPaperProtectiveLedgerError as exc:
            raise _fail("protective_ledger_not_derivable") from exc
        pending = [
            replace(
                item,
                protective_ledger=GovernedPaperEntrySafetyProtectiveLedger(
                    governed_paper_protective_ledger_open_at(ledger_evidence, item.decision_time_ns),
                    governed_paper_protective_ledger_halted_at(ledger_evidence, item.decision_time_ns),
                    ledger_evidence.evidence_digest,
                ),
            )
            for item in pending
        ]
    incubation_evidence: GovernedPaperIncubationEvidence | None = None
    if incubation is None:
        decisions = [evaluate_governed_paper_entry_safety(item) for item in pending]
    else:
        if incubation_facts is None:
            incubation_facts = _incubation_facts(
                incubation,
                genesis_authority=authority,
                horizon_ns=run.evaluation_end_ns,
                kelly_evidence=kelly_evidence,  # type: ignore[arg-type]
            )
        decisions, incubation_evidence = _incubation_pass(
            pending, facts=incubation_facts, kelly_readings=kelly_readings
        )
    protective, measured = protection is not None, snapshots is not None
    seed = GovernedPaperEntrySafetyEvidence(
        schema_version=_SCHEMA_VERSION,
        rule_set_id=GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID
        if own_history is not None
        else GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_ID
        if protective_lifecycle is not None
        else GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_ID
        if incubation is not None
        else GOVERNED_PAPER_ENTRY_SAFETY_KELLY_RULE_SET_ID
        if kelly
        else GOVERNED_PAPER_ENTRY_SAFETY_RISK_MEASUREMENT_RULE_SET_ID
        if risk is not None
        else GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_ID
        if protective_ledger is not None
        else GOVERNED_PAPER_ENTRY_SAFETY_SIZING_CHAIN_RULE_SET_ID
        if sizing is not None
        else GOVERNED_PAPER_ENTRY_SAFETY_SYSTEM_SAFETY_RULE_SET_ID
        if system_safety
        else GOVERNED_PAPER_ENTRY_SAFETY_REGIME_RULE_SET_ID
        if regime is not None
        else GOVERNED_PAPER_ENTRY_SAFETY_KILL_SWITCH_RULE_SET_ID
        if kill_switch
        else GOVERNED_PAPER_ENTRY_SAFETY_MARKET_DATA_RULE_SET_ID
        if market_data
        else GOVERNED_PAPER_ENTRY_SAFETY_PORTFOLIO_RULE_SET_ID
        if measured
        else GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_RULE_SET_ID
        if protective
        else GOVERNED_PAPER_ENTRY_SAFETY_RULE_SET_ID,
        rule_set_digest=governed_paper_entry_safety_rule_set_digest(
            protective=protective,
            portfolio=measured,
            market_data=market_data,
            kill_switch=kill_switch,
            regime=regime is not None,
            system_safety=system_safety,
            sizing_chain=sizing is not None,
            protective_ledger=protective_ledger is not None,
            risk_measurement=risk is not None,
            kelly=kelly,
            incubation=incubation is not None,
            protective_lifecycle=protective_lifecycle is not None,
            own_history=own_history is not None,
        ),
        genesis_id=genesis.genesis_id,
        genesis_digest=genesis.genesis_digest,
        run_digest=run.run_digest,
        dataset_digest=dataset.dataset_digest,
        economics_policy_digest=genesis.economics_policy_digest,
        instrument=genesis.instrument,
        profile_id=run.profile_id,
        family_b_applicable=family_b,
        invalidated_from_ns=invalidated_from_ns,
        decisions=tuple(decisions),
        refused_decision_sequences=tuple(
            sorted(item.decision_sequence for item in decisions if not item.entry_permitted)
        ),
        evidence_digest="",
        kill_switch_ladder=ladder,
        regime_evidence=regime_evidence,
        system_state_evidence=build_governed_paper_system_state_evidence(
            instrument=genesis.instrument, readings=system_states, risk_measured=risk is not None
        )
        if system_safety
        else None,
        sizing_evidence=sizing_evidence,
        protective_ledger_evidence=ledger_evidence,
        risk_evidence=risk_evidence,
        kelly_evidence=kelly_evidence,
        incubation_evidence=incubation_evidence,
        protective_lifecycle_evidence=lifecycle_evidence,
        own_history_evidence=own_evidence,
    )
    return replace(seed, evidence_digest=edge_payload_digest(_evidence_payload(seed), _DIGEST_FIELD))


def governed_paper_entry_safety_evidence_to_dict(evidence: GovernedPaperEntrySafetyEvidence) -> dict[str, object]:
    """Canonical JSON-ready mapping of the evidence, including its self-digest."""

    return _evidence_payload(evidence)


def governed_paper_entry_safety_evidence_digest(evidence: GovernedPaperEntrySafetyEvidence) -> str:
    """Recompute the canonical evidence digest, excluding only ``evidence_digest``."""

    return edge_payload_digest(_evidence_payload(evidence), _DIGEST_FIELD)
