"""Deterministic historical execution economics (DETERMINISTIC_HISTORICAL_EXECUTION_ECONOMICS_V2).

A ``HistoricalExecutionEconomicsResult`` turns one authenticated ``HistoricalDecisionRun`` (P1) into raw, digest-bound
historical economic authority under one governed ``HistoricalExecutionEconomicsPolicy`` and its approval:

authenticated decision trace → target-delta intents → next-observation simulated fills (fill-ratio model, spread,
participation impact, slippage floor, taker fee) → signed position transitions → final funding settlements → mark-to-
market valuations and equity observations → closed/open trade records → terminal state.

Authority. The run is re-proven through its public verifier against the caller's anchor (same correlation, READY);
its own PIT dataset snapshot is the ONLY source of market observations (no separate execution dataset, no transplant
seam). The StrategySpec is re-derived from the run's executable binding → EF-4 admission → spec snapshot and must hash
to the run's ``strategy_spec_digest``. The policy is re-proven against its anchor. The approval must match the exact
policy digest, spec digest, instrument, market type, DataRequirementRegistry digest, quantity semantics and execution/
funding identity digests. The P1 decisions are consumed as frozen facts; no decision is re-computed or altered.

Accounting representation (``EXACT_INTERNAL_COST_BASIS_NEVER_ROUNDED_FOR_STATE``). Internal accounting state is one
exact pair — signed ``quantity`` and signed ``cost_basis`` — plus exact cumulative realized, fee and funding totals.
The average entry price is DERIVED exactly as ``cost_basis / quantity`` and is never stored, never rounded and never
read back from a rendered field. Every scale-18 string this module emits (average entry price, realized and
unrealized PnL, equity, fees, funding, notionals, ratios and bps) is ARTIFACT OUTPUT rendered once from exact state,
and no emitted string is ever converted back into accounting authority. Exactly two values are quantized once as an
ECONOMIC rule rather than for display — the executed price (ROUND_HALF_EVEN onto the scale-18 price grid) and the
executable quantity (truncated toward zero) — and both are produced by exact integer arithmetic that returns the grid
value and its canonical text together, so the artifact text and the number used by the economics are the same value.
Because rendering is output only, rendered components of an identity need not sum bit-exactly to the rendered total:
the identities hold EXACTLY on the exact state, and each field carries one ROUND_HALF_EVEN rendering of its own exact
value (never a re-rounded one). Every closed trade additionally re-proves its own economics against the signed fill
cashflows it was built from (``trade_cashflow_reconciliation_failed`` otherwise).

Leverage authority is exact. ``max_leverage`` is consumed only as a positive native ``int``; a ``float``, ``bool``,
string, ``Decimal`` or any other representation is refused with ``strategy_max_leverage_representation_unsupported``
and there is no coercion through ``repr``, ``float`` or a decimal context.

Outcomes. Integrity failure → ``REJECTED``/``NOT_EVALUATED``. A non-advancing run or policy propagates its verdict.
Missing external facts → ``NEEDS_EXTERNAL_FACTS``; missing/mismatched approval → ``NEEDS_GOVERNANCE_APPROVAL``; an
economic incompatibility or data insufficiency → ``FAIL``. Only ``READY`` + ``PASS`` carries economics; every other
outcome carries empty ledgers and no terminal state (nothing is fabricated).

Execution semantics (linear USDT perpetual, base-asset quantity):

* intent: target = resulting_direction × unit_size (FLAT → 0); delta = target − actual simulated position; delta 0 →
  no intent; a delta that would cross zero is clamped to close-only (an opposite entry can only follow at a later
  decision instant);
* observation: the first order-book record, ordered by PIT visibility (``max(available_at, finalized_at)``), then event
  time, sequence and digest, whose visibility is ``>= decision_time + latency_ns`` and whose event time is strictly
  after the decision; it must be visible within ``max_execution_delay_ns`` of the decision and before the next decision
  (or evaluation end), otherwise the intent is ``UNFILLED``;
* gates: positive prices and quantities, ask > bid, spread <= ``max_spread_bps``, positive visible side depth;
* fill ratio (``visible_depth_linear_v1``): filled = min(requested, cap × visible side depth), truncated to scale 18;
  the remainder is cancelled; zero → ``REJECTED``;
* price: mid × (1 ± max(slippage_floor_bps, half_spread_bps + coefficient × participation_pct) / 10 000), where
  mid = (bid + ask) / 2, spread_bps = (ask − bid) / mid × 10 000 and participation_pct = filled / depth × 100;
* risk: an exposure-increasing fill is ``REJECTED`` (``risk_limit_exceeded``, never clipped) when its EXACT candidate
  post-fill equity — including this fill's own fee and its mark-to-market at the fill mark, computed from the exact
  candidate cost basis — is not positive, or when post-fill |q| × mark exceeds spec ``max_leverage`` × that candidate
  equity; one shared exact transition preview serves the decision and the applied transition, so a rejected fill
  leaves no fee, no transition and no state change;
* fee: every fill is taker; fee = fill_price × filled × taker_fee_bps / 10 000, always a cost;
* funding: each final settlement at most once; liability time = event_time + funding_interval_ns; the liable position
  is the one before any fill at the same nanosecond; cashflow = −q × mark(liability) × rate (positive rate: LONG pays,
  SHORT receives); the settlement grid must be spaced by the approved interval and EVERY governed grid liability
  inside EVERY liable interval — leading, interior and trailing alike — must be an actual settlement
  (``funding_coverage_incomplete``); a record whose ``finalized_at_ns`` precedes its own liability instant is ``FAIL``
  (``funding_finalized_before_cycle_close``), because under the authenticated ``funding_cycle_closed`` finality a
  final rate cannot exist before its own cycle closed; settlement itself stays at the governed liability instant even
  when the archive finalizes or publishes the record later (ex-post settlement accounting);
* valuation: latest visible mark (by event time) not older than ``max_mark_staleness_ns``; observations at the initial
  anchor, every fill, every settlement, every UTC day boundary (integer nanoseconds) and evaluation end;
  equity = initial_equity + realized gross − fees + funding + unrealized;
* terminal: no forced close; an open excursion is an OPEN trade with its unrealized MTM.

Canonical event order: time, then class (FUNDING_SETTLEMENT < DECISION < FILL < UTC_DAY_BOUNDARY < EVALUATION_END), then
sequence. An unrepresentable derived value is ``FAIL`` (``economic_value_out_of_representation:<field>``). There is no
``decimal`` context and no float.

The result proves deterministic simulated historical economics under the approved policy only: not venue fill truth,
not edge, profitability, performance metrics or readiness. One assembly path serves the builder and verifier
reassembly; ``verify_historical_execution_economics`` re-proves every authority and re-derives every ledger. Total.

Stage-3 synthetic stress (``STRESS_PIT_TRANSFORM_V1``). ``simulate_historical_execution_stress`` re-runs THIS engine —
the same frozen decision trace, policy, fill model, fees, funding and valuation rules — over a declared, digest-bound
transformation of the authenticated observations of one READY + PASS result. It is a modeled synthetic scenario,
never an authenticated market event, and it never mutates or replaces the authenticated dataset. The historical
simulation itself is unchanged: its only six hooks (the mark and book observations it is constructed over, the
effective slippage, the observed book and the two admission hooks below) are identities.

* HIGH_VOLATILITY: every observed price is moved so that its log-deviation from the anchor mark ``m0`` (the latest mark
  visible at the evaluation start) is multiplied by exactly 3/2: ``p' = p × g`` with ``g = sqrt(p / m0)`` rendered once
  by exact integer square root at scale 18 (ROUND_HALF_EVEN with an exact tie); a book is moved by the ``g`` of its own
  mid, so its spread in bps is unchanged; depth and funding rates are unchanged; the effective slippage is multiplied
  by the governed slippage multiplier;
* LOW_LIQUIDITY: every visible side depth is multiplied by the governed depth multiplier (truncated toward zero on the
  quantity grid) and the effective slippage by the governed slippage multiplier;
* FLASH_CRASH: the shock instant ``tau`` is the earliest UTC day-boundary valuation of the authenticated result with
  the maximal gross leverage ``|q| × mark / equity``; every price observed in ``[tau, tau + recovery)`` is moved by the
  governed gap against the position held at ``tau`` (long: down, short: up), every book observed there has its depth
  multiplied by the governed depth multiplier and its effective slippage by the governed slippage multiplier, and the
  original path resumes at ``tau + recovery``. No liquidation is executed and no venue liquidation rule is modeled: a
  valuation inside the window whose exact equity is below the governed maintenance fraction × gross notional is
  recorded as a maintenance-zone breach. Without any exposure at a day boundary no shock is applied.

A stress outcome records the scenario, its anchors, the breach and the daily endpoint equities; it carries no pass or
fail and proves no venue mechanics, liquidation behavior or real-market stress.

Governed paper admission (``GOVERNED_PAPER_ADMISSION_HOOKS_V1``). ``simulate_historical_execution_governed_paper``
re-runs THIS engine over one authenticated READY + PASS result under one neutral ``HistoricalExecutionAdmissionSchedule``
(ordered disjoint windows, each with long and short post-fill ceilings and a reservation price, an optional
invalidation instant and the decision sequences whose entries are refused); the engine never learns which governance
produced the schedule. The two hooks only refuse:

* at the decision instant ``t0``: no window contains ``t0`` (``governed_paper_no_cycle_authority``), the schedule is
  invalidated at or before ``t0`` (``governed_paper_lifecycle_invalidated``), the window's ceiling on the intent's own
  side is zero, so that side is not permitted at all, exits included (``governed_paper_direction_not_authorized``), the
  intent adds to an open position on its own side (``governed_paper_same_side_add_unsupported``), the intent increases
  the magnitude of the position (an entry) and the schedule lists its decision sequence among the refused entries
  (``governed_paper_entry_safety_refused``; an exit or a reduction is never refused by that list), or its post-fill
  position exceeds the window's long or short ceiling (``governed_paper_unit_ceiling_exceeded``); the intent is
  ``REJECTED`` before any book is selected;
* at the fill instant ``tf``: no window contains ``tf`` (``governed_paper_no_cycle_authority_at_fill``), the schedule is
  invalidated at or before ``tf`` (``governed_paper_lifecycle_invalidated_before_fill``), the windows from the one that
  contained ``t0`` to the one that contains ``tf`` are not contiguous, so some intervening instant had no authority
  (``governed_paper_cycle_authority_discontinuous``), or ``filled × fill_price`` exceeds ``requested × L``, where ``L``
  is the reservation price of the window that contained ``t0`` (``governed_paper_price_ceiling_exceeded``); the fill is
  ``REJECTED`` exactly like a risk refusal: no fee, no transition and no state change.

Every ceiling and instant is the caller's declared value. The intent of the LAST decision, left ``UNFILLED`` only
because the evaluation end closed its window (``execution_window_closed``) or no later book exists in the dataset
(``no_eligible_book_observation``), is reported as PENDING: the evaluation end, not the market, ended it.
``historical_execution_governed_paper_prefix_digest`` is the content identity of every event strictly before one instant
with the run-derived identifiers removed, so a longer replay can prove that it preserved a shorter one. This engine
stays independent of every consumer: the governed outcome's public verifier belongs to the governed paper execution
contract, which re-proves it by typed identity against a re-run. ``build_historical_execution_economics`` and
``verify_historical_execution_economics`` never consult a schedule, and a governed outcome proves no venue fill,
execution permission or readiness.

Protective position management (``PROTECTIVE_POSITION_LIFECYCLE_V1``). A result built with a
``HistoricalPositionManagementPolicy`` and its authenticated ``HistoricalOhlcBarArchive`` is schema v2. The policy is
bound like the run and the economics policy (snapshot + anchor, re-proven) and applied identically by
``build_historical_execution_economics`` (the backtest), by the verifier and by every governed re-run, which derives it
from the result's own bindings. A result without one is schema v1, and its payload and digest are exactly the accepted
v1 ones. Under the policy:

* entry: an intent that opens a position from FLAT is admitted only when the DEC-7 ATR_4h reading at its decision
  instant is available (``position_management_atr_unavailable:<reason>``). Its opening fill must leave a positive LONG
  stop (``position_management_stop_price_not_positive``). That fill arms the excursion's protection: the basis is the
  opening fill price, the stop distance is ``1.5 x ATR_4h``, and the 24 h deadline is the opening fill instant + 24 h.
  Later fills of the same excursion never move the anchor, the basis or the stop. Under the DEC-9 reading the distance
  becomes ``d0 x 0.8^k`` after each complete 8 h period (k = 1, 2), so the stop never loosens. No human has approved
  that reading: a ``HUMAN_GOVERNANCE`` approval of a policy that applies it needs governance, so it runs only under a
  ``TEST_ONLY_SYNTHETIC`` position-management approval. A policy v2 adds the PRDV4 §1.27/§8.3 INTRADAY initial stop
  (CL2-10): at every milestone the effective distance is the lesser of the ATR distance and 1.5% of the basis, so the
  nearer stop binds, the DEC-9 reading tightens the ATR distance alone, and a LONG stop is always positive. A v1 policy
  keeps exactly the ATR distance, and every v1 result stays byte-identical;
* triggers: the deadline itself, and a PIT-visible fresh mark at or beyond the stop in force (LONG: at or below, SHORT:
  at or above). The stop is evaluated at the opening fill, at every later mark visibility and at every tightening
  milestone. A trigger opens one close-only obligation per excursion; a later deadline is appended to an obligation
  a stop opened. A trigger is never a fill;
* attempts: at most one order is in flight at a time. An attempt is the whole open position, close-only, under the
  unchanged fill model (latency, next eligible book, spread, depth cap, slippage, impact, taker fee). It is a standing
  obligation: ``max_execution_delay_ns`` bounds the staleness of a decision intent, so an attempt waits for the first
  eligible book instead of expiring. A rejected or partial fill is re-attempted at its own instant. A governed refusal is
  re-attempted at the next protective window, and a book that only arrives at or after the evaluation end leaves the
  attempt pending (still in flight). A gap never fills at the stop price;
* decisions: while an attempt is in flight, every decision intent is refused
  (``position_management_protective_close_in_flight``). While an obligation is outstanding, an exposure-increasing
  intent or fill is refused (``position_management_protective_obligation_outstanding`` / ``..._at_fill``). A decision
  intent waiting for its book defers a triggered attempt until it resolves: at its fill, or, when unfilled, at
  ``min(decision + max_execution_delay_ns, its window end)``. Re-entry after a protective close is a fresh entry under
  every rule above, never an inherited one;
* ledgers: every excursion protection, obligation (its triggers, its attempts, how and when it was discharged, or that
  it is still outstanding, with the exact breach duration) and attempt, digest-bound. Protective fills share the fill,
  fee, transition, valuation and trade ledgers; a protective fill's ``decision_digest`` is the id of the obligation it
  serves.

Equal-instant order under the policy (``funding_then_protective_then_decision_then_fill_then_valuation_v1``):
funding settlement, then protective rules (deadline, tightening, stop, attempt), then decisions, then fills, then the
day-boundary and end valuations. A settlement therefore always binds the position held before any fill at its
nanosecond, as in v1. In a governed re-run, schedule v3 adds the neutral protective windows (DEC-1): a protective
attempt and its fill need a protective window, never a cycle window, a direction ceiling, the reservation price, the
entry refusals or the absence of an invalidation; outcome v3 carries the protective ledgers and the pending attempt.
The synthetic stress method does not support position-managed results and refuses them.

Information-time admission (``S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1``, schedule v4). The settlement ledger books a
funding settlement at its liability instant from its final rate, also when the archive publishes that rate later
(ex-post settlement accounting, unchanged): its cashflow, valuations, trades and terminal state. A liability and the
knowledge of its amount are different facts, so a governed re-run under schedule v4 (the v3 schedule of a
position-managed baseline) ADMITS on information time: at every admission instant ``t`` it reads the booked equity
minus every settlement whose final rate is not visible at ``t`` (the publication-visible equity), the same view the
decision portfolio records. An exposure-increasing fill is

* ``risk_limit_exceeded`` under the risk rule above, evaluated on that publication-visible candidate equity;
* refused (``governed_paper_position_concentration_exceeded_at_fill``) when its post-fill |q| × fill mark strictly
  exceeds 25% of that candidate equity (PRDV4 §1.21 NT-R04 and §8.2; equality admits). The bound reads the quantity
  actually filled, the execution price, this fill's own taker fee and the mark of the fill instant. It never reaches a
  reduction, a close or a protective close-only fill.

A final rate therefore reaches no intent, fill, transition, fee, protective record or snapshot before it is visible:
before its publication, two archives that differ only in that rate produce the same admissions and the same snapshots
(a booked amount outside the representation domain fails the whole run closed, like every ledger amount). Schedules v2
and v3 keep the accepted admission on the booked equity, unchanged.

Fill-time sizing bounds (``S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1``, schedule v5). Schedule v5 is the information-time
schedule v4 with two neutral declared bounds, each an exact rational (canonical ``str(Fraction)`` text, never a rounded
decimal); the engine never learns which governance derived them. After every earlier rule admitted it, an
exposure-increasing fill is

* refused (``governed_paper_exposure_envelope_unproven_at_fill``) when no declared exposure envelope contains its
  instant, and (``governed_paper_exposure_envelope_exceeded_at_fill``) when its exact post-fill |q| × fill mark strictly
  exceeds the envelope's fraction of the publication-visible candidate equity the NT-R04 bound reads (equality admits);
* refused (``governed_paper_depth_cap_unproven_at_fill``) when no depth cap is declared for the book record it executes
  against and its side, and (``governed_paper_depth_cap_exceeded_at_fill``) when the order's requested quantity is at or
  above that cap (an order must stay strictly below it).

A refusal is ``REJECTED`` like every fill refusal: no fee, no transition and no state change, never a partial resize. The
bounds never reach a reduction, a close or a protective close-only fill, and a schedule v2-v4 carries neither bound,
so its payload, digest and re-run are exactly the accepted ones.

Fill-time risk bounds (``S1_NATIVE_RISK_MEASUREMENT_CONSTRUCTION_V1``, schedule v7). Schedule v7 is schedule v6 with the
declared CVaR bounds, each an ordered, disjoint window with the exact signed CVaR99* of a unit LONG and a unit SHORT
holding (canonical ``str(Fraction)`` texts; a negative value is a tail expected gain); its re-run's outcome is v4. After
every earlier rule admitted it, an exposure-increasing fill is

* refused (``governed_paper_open_risk_exceeded_at_fill``) when its FCD-01 open risk at the stop strictly exceeds 4% of the
  publication-visible candidate equity (PRDV4 §1.21 NT-R03, §8.2; RECORD B R-5, equality admits): on the exact post-fill
  position, the stop the fill arms (basis = its executed price; distance = the lesser of 1.5 x the opening decision's
  ATR_4h and 1.5% of the basis, the policy v2's milestone-0 stop), the fill mark and the policy's taker fee plus slippage
  floor. A fill without such a stop (a policy v1, no ATR reading) is refused (``governed_paper_open_risk_unproven_at_fill``);
* refused (``governed_paper_cvar_budget_exhausted_at_fill``) when its post-fill CVaR99*, the declared unit value of its
  side times ``|q| x fill mark / candidate equity``, is at or above 5% (§1.21 NT-R05, §1.18; RECORD B C-10), and
  (``governed_paper_cvar_unproven_at_fill``) when no declared bound contains its instant or the candidate equity is not
  positive (C-20: no CVaR fraction exists).

A refusal is whole, never a resize; the bounds never reach a reduction, a close or a protective close-only fill, and a
schedule v2-v6 carries no CVaR bound, so its payload, digest and re-run are exactly the accepted ones.
``historical_execution_close_only_exit_quote`` exposes this fill model, pure, for one close-only order of a whole position
against one book with its visible quantities scaled as the LOW_LIQUIDITY transform scales them (RECORD B LS-A).

Fill-time Kelly fit (``S1_KELLY_DEFINED_READING_CONSTRUCTION_V1``, schedule v8). Schedule v8 is schedule v7: it carries
exactly the v7 fields and nothing more, and its re-run's outcome is v4. After every earlier rule admitted it, the R-5 and
C-10 bounds included, an exposure-increasing fill is evaluated under RECORD A's Kelly reading (KD-1..KD-12, with the KD-9
fit of the human decision ``S1_KELLY_DA1_DECISION_V1``) on the run's own closed excursions and on the fill's own FCD-01
stop-risk fraction ``rho = R-5 risk / publication-visible candidate equity``, by the one pure exact arithmetic
``historical_execution_kelly_fit``:

* a closed excursion counts once it is known at the decision instant of the fill's intent: its closing fill at or before
  that instant and the final rate of every settlement it carries visible by then. A closed excursion not yet known
  refuses the fill as unproven (``governed_paper_kelly_unproven_at_fill``), and so does every other undefined reading: no
  known win or no known loss in the KD-1 window, an unproven opening-fill risk, or the undecided 100-trade bootstrap;
* a defined component that fails refuses it: ``f* <= 0`` (``governed_paper_kelly_non_positive_at_fill``), the fit
  ``rho * max(1, Lbar) > f_cap`` (``governed_paper_kelly_fit_exceeded_at_fill``), a known outcome with ``1 + rho * R_j <= 0``
  (``governed_paper_kelly_log_domain_ruin_at_fill``), and a product of the G window's ``1 + rho * R_j`` that is not above 1
  (``governed_paper_kelly_log_utility_non_positive_at_fill``).

Every closed excursion of a schedule v7 or v8 re-run carries, in memory only, its exact realized net PnL, the exact FCD-01
R-5 risk of its opening fill and its knowledge instant (``HistoricalExecutionTradeExactValues``, read through
``simulate_historical_execution_governed_paper_derivation``); no ledger, payload or digest carries them. No incubation
record exists, so no reading is ever covered and a re-run that starts flat refuses its first exposure-increasing fill. A
refusal is whole, never a resize, and never reaches a reduction, a close or a protective close-only fill; a schedule v2-v7
never evaluates the fit, so its payload, digest and re-run are exactly the accepted ones.

Fill-time incubation authority (``S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1``, schedule v9). Schedule v9 is schedule v8
with three declared fields its contract derives from ONE point-in-time incubation authority
(``governed_paper_incubation_authority``): ``incubation_decision_sequences``, the decisions admitted on the incubation
basis; ``incubation_fill_windows``, the half-open FILL segments of that authority (the same segments a decision is ACTIVE
in, cut at the attempt exhaustion); and ``incubation_kelly_covered``, whether the record selects U5. Its re-run's outcome is
v4. After every earlier rule admitted it, an exposure-increasing fill of an intent decided on the incubation basis is
refused unless its fill instant lies in a fill window (``governed_paper_incubation_fill_not_permitted``) and its exact
post-fill exposure ``|q_post| x fill mark`` is at most ``W_INC = 0.08`` of the publication-visible candidate equity
(``governed_paper_incubation_envelope_exceeded_at_fill``, equality admitted). Its Kelly fit then takes KD-13's one
exception: a reading BLOCKED only by ``KELLY_RATIO_UNDEFINED`` (no failure, no other undefined component) is admitted for
such an intent when U5 is covered, the fill lies in a fill window and no closed win and closed loss are both known at its
decision instant. Every other fill, and every v2-v8 schedule, is unchanged; a refusal is whole and never reaches a
reduction, a close or a protective close-only fill.

Unified protective lifecycle (``S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1``: policy v3, result v3, schedule v11, outcome v6).
The policy v3 carries every number of the unified protective doctrine, and ``historical_protective_lifecycle`` its pure
arithmetic. A result built under it is schema v3. A governed re-run of it needs a schedule v11 and no other result admits
one, so every v1 and v2 result and every v2-v9 schedule is exactly the accepted one.

* Stop. The basis, the opening instant and the ATR reading of the opening fill stay fixed for the excursion. The favourable
  reference starts at the basis and follows every visible, fresh and positive mark observed after the opening. The width is
  the least of the initial limit (1.5% of the basis), the ATR distance after its milestones, and the opening width times the
  factor of each risk state proven at that coordinate; the stop in force only ever moves in the position's favour. Reaching
  it opens the accepted STOP obligation. A historical run proves no risk state, so none narrows its stop.
* Transitions. A nanosecond has at most two: one in the PROTECTIVE phase, before its decisions and fills, and one after the
  last of its fills. A declared fact acts only in the transition its order names, so a reading of the DECISION phase never
  reaches the PROTECTIVE phase of its nanosecond. A proof whose order against the fills of its nanosecond is unproven acts
  after them, and no nonurgent child is derived in the transition before it. Where a fill shares that nanosecond the parent
  quantity of a reference it starts is unproven too, whatever both possible quantities would answer. In one transition the
  v1 triggers and their attempt come first, then the declared triggers in the policy's order, then at most one child.
* Schedule. A reduction trigger (KS-2, SS-2) opens the position's schedule or adds its target to it, a closure (KS-3,
  SS-3) and a proven integrity trigger (KS-4, SS-4) ask for everything, and a repeat of an open kind adds nothing. The
  first of them fixes the anchor quantity and instant, the first full closure fixes a second reference, and neither ever
  moves. A reduction under an outstanding v1 obligation or an open closure is recorded as covered. Every close-only fill
  since the anchor counts once against the targets, a child's also against the participation budget. Only a zero position
  discharges the schedule. While it is open no fill increases the position: a decision may only exit.
* Children. One order is in flight at a time, and a v1 obligation keeps that place until the position is zero. An integrity
  child asks for the whole remainder inside a flatten window. A nonurgent child is the least of the demand, the remainder,
  every participation allowance and the declared strict request bound of its decision book, cut to the quantity grid. It is
  derived only where a book becomes visible, where a trigger acts, or where a refused or book-rejected child may recur.
  Without a declared bound, reference ADV or book none is derived. Without a declared liquidity window the lower
  participation rate applies.
* Splitting gate. A reference whose quantity exceeds a hundredth of its frozen ADV needs a construction nobody approved, so
  no nonurgent child is derived and no child, an integrity one included, is admitted at execution. An unproven ADV or parent
  quantity refuses the same. The refusal of an integrity child is recorded once per remainder.
* Execution. A child waits for its first eligible book, then needs a protective window (an integrity child a flatten window
  as well), an open gate, and, when nonurgent, its request, as it was sent, strictly below the bound of THAT book at THAT
  instant. A refusal is whole (``governed_paper_protective_refused:<reason>``): no fee, no transition, no resize. After an
  unusable book the next attempt waits 30 s, after a missing authority it waits for the next window, and after any other
  refusal it needs a later coordinate. A nonurgent fill beyond 1% of its decision mid pauses further ones for 300 s.
* Cancelled quantity. Everything but the strict bound is asked of a protective order before the fill model reads the book, a
  v1 attempt's window included. An order that is refused, or still pending at the end, was never judged by the model, so its
  record states nothing as cancelled. Only what the model leaves of an order it did judge is cancelled: the rest of a
  partial fill, or the whole request where it rejects the book.

The engine executes under what the schedule declares, its DEC-1 windows and its plan included, and proves none of it.
``governed_paper_protective_plan`` proves those facts, and ``governed_paper_protective_lifecycle_ledger`` rebuilds this whole
path independently on them, missed deadlines included, which this engine does not record.

Own-history facts (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``, schedule v12). Schedule v12 is schedule v11 under another
identity: the same fields, admissions, ledgers and outcome v6, so whatever this module says of a schedule v11 holds for it
too. Its derivation also carries two facts of the same one re-run, in memory only and empty under every other schedule.
Neither changes an execution.

* ``order_observations``. A logical simulated submission exists from the coordinate where an order has passed every
  admission asked before the pending path, with its requested quantity fixed: a decision intent in its DECISION, a v1 attempt
  or a schedule child in the transition that issued it. An order refused before that has no observation, whatever its ledgers
  say. Its end is recorded where the engine resolves it: at the fill event of its book, or, for an intent that found none, at
  the close of its window (the earlier of its delay bound and the next decision) in the PROTECTIVE phase, where the engine
  itself frees the one in-flight place. An order still open at the evaluation end has no end. The absence of a book is what
  this dataset shows; whether the source held one is not known here.
* ``equity_path``. The exact own equity after every economic change and at every day boundary, and, while a position is open,
  at every mark publication and at the instant its mark goes stale, by the one valuation rule above. Each point says from
  which instant all of its inputs are visible: a settlement is booked at its liability and known with its final rate.

Governed decision portfolio. ``simulate_historical_execution_governed_paper_decision_portfolio`` (schedule v4 only) is the
same governed re-run, which also records, at every decision of the frozen trace, the portfolio as known at that instant
BEFORE the decision is admitted (after the funding settlements and protective rules of the same nanosecond, before its
fills). Its outcome is byte-identical to ``simulate_historical_execution_governed_paper`` under the same schedule, and
the recording changes no ledger. One snapshot holds:

* the exact position, and whether an order (a decision intent or a protective attempt) is still in flight;
* the latest fresh visible mark of the instant, open position or not (none when none is fresh and positive);
* the NAV as known then: the publication-visible equity, with an open position valued at that mark (none needed while
  flat). ``unpublished_settlement_count`` counts the excluded settlements; their amounts are unknown at the instant, so
  the snapshot records none of them. The NAV is unavailable, with its ``nav_reason``, for an open position without a
  fresh mark and for an exact NAV outside the numeric policy's representation domain;
* the NAV at the start of the decision's UTC day, as known at the decision instant: the engine's own valuation at that
  UTC midnight (the initial valuation when the run starts exactly then, a day-boundary valuation otherwise), with the
  same unpublished settlements excluded. It is unavailable, never substituted, on a partial first day (the run started
  after that midnight), for a decision exactly at the boundary (the boundary valuation follows the decision) and when
  it lies outside the representation domain;
* the candidate: the position the decision's intent targets if admitted and filled in full (the current position when
  the decision makes no intent; a clamped intent targets flat) and, when it increases the magnitude of the position,
  its projected NAV: the NAV minus the candidate's own taker fee at that mark. The projection is unavailable, with its
  reason, without a fresh mark, without a NAV or outside the representation domain. It is the decision-time reading of
  the candidate; the fill-time bound above is the exact one.

Only admitted economic transitions earlier in the event order reach a snapshot: a rejected or unfilled intent leaves no
state, and no later mark, fill, rate or admission is read. Each amount is rendered once from exact state.
``simulate_historical_execution_governed_paper_derivation`` returns that portfolio together with the governed outcome of
the same one re-run, the exact values behind every rendered NAV of its snapshots and the equal-instant phase
(``HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES``) of every trade close, all in memory only: a consumer that compares a
strict threshold or orders one nanosecond's events (the kill-switch ladder) reads the engine's own exact state, never a
rendered amount or a timestamp alone.
"""

from __future__ import annotations

import bisect
import heapq
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction

from crypto_core.strategy.spec import StrategySpec, strategy_spec_digest, validate_strategy_spec
from crypto_core.validation.edge_artifact_core import (
    EDGE_STRUCTURAL_NON_CLAIM_FLAGS,
    EdgeArtifactError,
    EdgeAuthorityBinding,
    EdgeEvidenceStatus,
    EdgeEvidenceVerification,
    EdgeGateVerdict,
    build_edge_authority_binding,
    edge_authority_binding_snapshot,
    edge_authority_binding_to_payload,
    edge_canonical_json,
    edge_payload_digest,
    edge_scope_violation,
    edge_sha256_text,
    parse_edge_authority_binding,
    require_edge_authority_binding,
    resolve_edge_gate_verdict,
    verify_edge_artifact_total,
)
from crypto_core.validation.edge_strategy_spec_admission import edge_strategy_spec_admission_from_payload
from crypto_core.validation.historical_decision_run import (
    HistoricalDecisionRecord,
    HistoricalDecisionRun,
    historical_decision_run_from_payload,
    historical_decision_run_payload_is_well_formed,
    historical_decision_run_to_dict,
    verify_historical_decision_run,
)
from crypto_core.validation.historical_execution_economics_policy import (
    HISTORICAL_EXECUTION_MAX_WIRE_INT,
    HistoricalExecutionApprovalKind,
    HistoricalExecutionConformance,
    HistoricalExecutionEconomicsApproval,
    HistoricalExecutionEconomicsPolicy,
    HistoricalExecutionEconomicsPolicyError,
    canonical_historical_execution_economics_approval,
    historical_execution_decimal_is_canonical,
    historical_execution_economics_approval_mismatches,
    historical_execution_economics_policy_from_payload,
    historical_execution_economics_policy_payload_is_well_formed,
    historical_execution_economics_policy_to_dict,
    historical_execution_quantize_price,
    historical_execution_quantize_quantity,
    historical_execution_render_amount,
    historical_execution_wire_int_is_valid,
    verify_historical_execution_economics_policy,
)
from crypto_core.validation.historical_ohlc_bar_archive import (
    HistoricalOhlcAtrReading,
    HistoricalOhlcBarArchive,
    historical_ohlc_bar_archive_from_payload,
    historical_ohlc_bar_archive_payload_is_well_formed,
    historical_ohlc_bar_archive_to_dict,
    historical_ohlc_wilder_atr,
    verify_historical_ohlc_bar_archive,
)
from crypto_core.validation.historical_pit_dataset import (
    HistoricalPitDataset,
    HistoricalPitRecord,
    historical_pit_dataset_from_payload,
    verify_historical_pit_dataset,
)
from crypto_core.validation.historical_position_management_policy import (
    HISTORICAL_PROTECTIVE_CLOSURE_KINDS,
    HISTORICAL_PROTECTIVE_INTEGRITY_KINDS,
    HISTORICAL_PROTECTIVE_NONURGENT_KINDS,
    HISTORICAL_PROTECTIVE_REDUCTION_KINDS,
    MAX_HOLD_NS,
    STOP_ATR_MULTIPLE,
    TIGHTENING_FACTOR,
    TIGHTENING_PERIOD_NS,
    HistoricalPositionManagementApproval,
    HistoricalPositionManagementPolicy,
    HistoricalPositionManagementPolicyError,
    HistoricalProtectiveObligationKind,
    canonical_historical_position_management_approval,
    historical_position_management_approval_from_payload,
    historical_position_management_approval_mismatches,
    historical_position_management_initial_stop_fraction,
    historical_position_management_methods_requiring_human_approval,
    historical_position_management_policy_from_payload,
    historical_position_management_policy_payload_is_well_formed,
    historical_position_management_policy_to_dict,
    historical_position_management_protective_method,
    historical_position_management_tightening_applied,
    verify_historical_position_management_policy,
)
from crypto_core.validation.historical_protective_lifecycle import (
    HistoricalProtectiveNumbers,
    HistoricalProtectiveScheduleState,
    historical_protective_impact,
    historical_protective_numbers,
    historical_protective_opening_stop,
    historical_protective_request,
    historical_protective_stop_levels,
)
from crypto_core.validation.strategy_executable_binding import (
    StrategyExecutableParameterApproval,
    strategy_executable_binding_from_payload,
)

_SCHEMA_VERSION = "historical-execution-economics.v1"
_POSITION_MANAGED_SCHEMA_VERSION = "historical-execution-economics.v2"
_STOP_PATH_SCHEMA_VERSION = "historical-execution-economics.v3"
_STRESS_SCHEMA_VERSION = "historical-execution-stress-outcome.v1"
_STRESS_METHOD_ID = "STRESS_PIT_TRANSFORM_V1"
_REASON_PREFIX = "historical_execution_economics"
_SELF_DIGEST_FIELD = "result_digest"
_STRESS_DIGEST_FIELD = "outcome_digest"
# HIGH_VOLATILITY multiplies log-price deviations from the anchor by exactly 3/2 (the PRDV4 §1.13 Stage 3 ``returns ×
# 1.5``), implemented as one exact scale-18 square root; no other return multiplier is representable in this method.
_HIGH_VOLATILITY_RETURN_MULTIPLIER = Fraction(3, 2)
_STRESS_SCALE_FACTOR = 10**18
_UTC_DAY_NS = 86_400_000_000_000
_BPS = Fraction(10_000)
_HUNDRED = Fraction(100)

# Equal-instant class order. Without a position-management policy there is no protective event, so the v1 order
# (funding < decision < fill < day boundary < end) is unchanged.
_PRIORITY_FUNDING = 0
_PRIORITY_PROTECTIVE = 1
_PRIORITY_DECISION = 2
_PRIORITY_FILL = 3
_PRIORITY_DAY_BOUNDARY = 4
_PRIORITY_END = 5
# The name of each equal-instant class, indexed by its priority: the phase a consumer orders one nanosecond's events by.
HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES: tuple[str, ...] = (
    "FUNDING",
    "PROTECTIVE",
    "DECISION",
    "FILL",
    "UTC_DAY_BOUNDARY",
    "EVALUATION_END",
)
_CURRENT_PROTECTION = 0  # the owner of a wake event: whichever protection is open when it fires
# Policy v3 has two protective transitions per nanosecond: the PROTECTIVE phase, and one after every fill of the nanosecond
# (a FILL-phase event whose index follows every fill's). A record names the one it was made in.
_AFTER_FILLS = 1 << 62
_BEFORE_FILLS_TRANSITION = "BEFORE_FILLS"
_AFTER_FILLS_TRANSITION = "AFTER_FILLS"
_FILL_TRANSITION = "FILL"  # not a transition: the closing fill itself, which discharges a schedule

HISTORICAL_EXECUTION_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    *EDGE_STRUCTURAL_NON_CLAIM_FLAGS,
    ("pbo_passed", False),
    ("stress_passed", False),
    ("performance_metrics_computed", False),
    ("external_archive_truth_proven", False),
    ("venue_fill_truth_proven", False),
    ("venue_facts_proven", False),
    ("semantic_equivalence_machine_proven", False),
    ("venue_orders_created", False),
)
_FLAG_NAMES = frozenset(name for name, _ in HISTORICAL_EXECUTION_NON_CLAIM_FLAGS)


class HistoricalExecutionEconomicsError(EdgeArtifactError):
    """Raised on malformed caller input, a non-serializable upstream object, or a forbidden scope token."""


class HistoricalExecutionIntentAction(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    CLOSE_LONG = "CLOSE_LONG"
    CLOSE_SHORT = "CLOSE_SHORT"


class HistoricalExecutionSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class HistoricalExecutionFillOutcome(str, Enum):
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    REJECTED = "REJECTED"
    UNFILLED = "UNFILLED"


class HistoricalExecutionTransitionKind(str, Enum):
    OPEN = "OPEN"
    INCREASE = "INCREASE"
    REDUCE = "REDUCE"
    CLOSE = "CLOSE"


class HistoricalExecutionValuationKind(str, Enum):
    INITIAL = "INITIAL"
    FILL = "FILL"
    FUNDING_SETTLEMENT = "FUNDING_SETTLEMENT"
    UTC_DAY_BOUNDARY = "UTC_DAY_BOUNDARY"
    EVALUATION_END = "EVALUATION_END"


class HistoricalExecutionTradeStatus(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"


@dataclass(frozen=True)
class HistoricalExecutionIntent:
    """Deterministic target-delta intent for one P1 decision. Never an order; binds its decision digest."""

    intent_id: str
    decision_sequence: int
    decision_digest: str
    decision_time_ns: int
    resulting_direction: str
    target_quantity: str
    actual_quantity: str
    delta_quantity: str
    requested_quantity: str
    action: HistoricalExecutionIntentAction
    side: HistoricalExecutionSide
    close_only_clamped: bool
    earliest_execution_time_ns: int
    intent_digest: str


@dataclass(frozen=True)
class HistoricalExecutionFill:
    """Deterministic simulated fill outcome of one intent (filled, partial, rejected or unfilled).

    ``cancelled_quantity`` is what is left of the request. Under a policy v3 a protective order states only what the fill
    model cancelled of it: zero where an admission refused the order or the evaluation ended before its book.
    """

    fill_id: str
    intent_id: str
    intent_digest: str
    decision_digest: str
    outcome: HistoricalExecutionFillOutcome
    reason: str
    side: HistoricalExecutionSide
    requested_quantity: str
    filled_quantity: str
    cancelled_quantity: str
    fill_ratio: str
    book_record_digest: str | None
    book_event_time_ns: int | None
    execution_time_ns: int | None
    best_bid_price: str | None
    best_ask_price: str | None
    mid_price: str | None
    spread_bps: str | None
    half_spread_bps: str | None
    side_visible_quantity: str | None
    max_executable_quantity: str | None
    participation_pct: str | None
    impact_bps: str | None
    effective_slippage_bps: str | None
    fill_price: str | None
    fill_notional: str | None
    fill_digest: str


@dataclass(frozen=True)
class HistoricalExecutionPositionTransition:
    """Signed position change produced by one executed fill; realized gross PnL on the closed part.

    ``prior_average_entry_price`` and ``post_average_entry_price`` are RENDERED VIEWS of the exact internal cost
    basis. The economics never read them back.
    """

    transition_id: str
    fill_digest: str
    transition_kind: HistoricalExecutionTransitionKind
    time_ns: int
    prior_quantity: str
    prior_average_entry_price: str | None
    delta_quantity: str
    post_quantity: str
    post_average_entry_price: str | None
    closed_quantity: str
    realized_gross_pnl: str
    transition_digest: str


@dataclass(frozen=True)
class HistoricalExecutionFeeCashflow:
    """Taker fee of one executed fill; ``fee_amount`` is always a non-negative cost."""

    fee_id: str
    fill_digest: str
    time_ns: int
    taker_fee_bps: str
    fill_notional: str
    fee_amount: str
    fee_digest: str


@dataclass(frozen=True)
class HistoricalExecutionFundingCashflow:
    """One final funding settlement applied to the liable signed position (positive rate: LONG pays)."""

    cashflow_id: str
    funding_record_digest: str
    funding_series_id: str
    funding_sequence_id: int
    funding_event_time_ns: int
    liability_time_ns: int
    funding_rate: str
    position_quantity: str
    mark_record_digest: str
    mark_price: str
    funding_notional: str
    cashflow_amount: str
    cashflow_digest: str


@dataclass(frozen=True)
class HistoricalExecutionValuation:
    """Mark-to-market equity observation at one canonical instant (every amount rendered from exact state)."""

    valuation_sequence: int
    valuation_kind: HistoricalExecutionValuationKind
    time_ns: int
    trigger_digest: str | None
    position_quantity: str
    average_entry_price: str | None
    mark_record_digest: str | None
    mark_price: str | None
    unrealized_pnl: str
    cumulative_realized_gross_pnl: str
    cumulative_fees: str
    cumulative_funding: str
    equity: str
    valuation_digest: str


@dataclass(frozen=True)
class HistoricalExecutionTrade:
    """One excursion FLAT → nonzero → ... → FLAT (CLOSED) or still open at evaluation end (OPEN)."""

    trade_id: str
    status: HistoricalExecutionTradeStatus
    direction: str
    start_time_ns: int
    end_time_ns: int | None
    entry_fill_digests: tuple[str, ...]
    exit_fill_digests: tuple[str, ...]
    fee_digests: tuple[str, ...]
    funding_cashflow_digests: tuple[str, ...]
    realized_gross_pnl: str
    total_fees: str
    total_funding: str
    realized_net_pnl: str
    unrealized_pnl: str | None
    terminal_valuation_digest: str | None
    trade_digest: str


@dataclass(frozen=True)
class HistoricalExecutionTerminalState:
    """Position and cumulative economics at evaluation end (no forced close)."""

    position_quantity: str
    average_entry_price: str | None
    open_trade_id: str | None
    end_valuation_digest: str
    cumulative_realized_gross_pnl: str
    cumulative_fees: str
    cumulative_funding: str
    unrealized_pnl: str
    equity: str


class HistoricalExecutionProtectiveTriggerKind(str, Enum):
    MAX_HOLD = "MAX_HOLD_24H"
    STOP = "STOP_ATR_4H"


class HistoricalExecutionProtectiveObligationStatus(str, Enum):
    DISCHARGED = "DISCHARGED"
    OUTSTANDING = "OUTSTANDING"


@dataclass(frozen=True)
class HistoricalExecutionStopLevel:
    """One stop level of an excursion, in force from ``effective_from_ns`` (tightening milestone ``milestone``)."""

    milestone: int
    effective_from_ns: int
    stop_distance: str
    stop_price: str


@dataclass(frozen=True)
class HistoricalExecutionStopStep:
    """One change of an excursion's stop under policy v3, from the evaluation that made it (its transition of ``time_ns``).

    The fixed initial stop, the ATR stop and the trailing stop stand beside the one-way effective ``stop_price`` of ST-8.
    ``favourable_mark_digest`` names the mark that set the favourable reference, None while it is the opening price. The
    two state levels are the proven lower bounds acting at this evaluation; 0 proves nothing.
    """

    protection_id: str
    step_sequence: int
    time_ns: int
    transition: str
    milestone: int
    kill_switch_level: int
    system_state_level: int
    favourable_price: str
    favourable_mark_digest: str | None
    stop_width: str
    initial_stop_price: str
    atr_stop_price: str
    trailing_stop_price: str
    stop_price: str
    step_digest: str


@dataclass(frozen=True)
class HistoricalExecutionExcursionProtection:
    """The position-management protection one excursion's opening fill armed (PROTECTIVE_POSITION_LIFECYCLE_V1).

    ``basis_price`` is the executed price of the opening fill and the ATR is the DEC-7 reading at the decision instant
    of the opening intent. Every amount is rendered once from exact state (artifact output). ``closed_at_ns`` is None
    while the excursion is still open at the evaluation end.
    """

    protection_id: str
    trade_id: str
    opening_intent_id: str
    opening_fill_digest: str
    direction: str
    opened_at_ns: int
    basis_price: str
    atr_method_id: str
    atr_interval_ns: int
    atr_at_ns: int
    atr_value: str
    atr_run_bar_count: int
    atr_latest_bar_close_ns: int
    atr_window_digest: str
    stop_atr_multiple: str
    stop_tightening_method_id: str
    stop_levels: tuple[HistoricalExecutionStopLevel, ...]
    max_hold_deadline_ns: int
    closed_at_ns: int | None
    closing_fill_digest: str | None
    obligation_id: str | None
    protection_digest: str


@dataclass(frozen=True)
class HistoricalExecutionProtectiveTrigger:
    """One protective trigger: the 24 h deadline, or a PIT-visible fresh mark at or beyond the stop in force."""

    trigger_kind: HistoricalExecutionProtectiveTriggerKind
    trigger_time_ns: int
    mark_record_digest: str | None
    mark_price: str | None
    stop_price: str | None
    stop_milestone: int | None


@dataclass(frozen=True)
class HistoricalExecutionProtectiveObligation:
    """One close-only protective obligation: its triggers, its attempts, and how (or whether) it was discharged.

    ``breach_duration_ns`` runs from the first trigger to the fill that left the position FLAT, or to the evaluation end
    while the obligation is still OUTSTANDING; ``outstanding_quantity`` is the signed position then.
    """

    obligation_id: str
    protection_id: str
    status: HistoricalExecutionProtectiveObligationStatus
    triggers: tuple[HistoricalExecutionProtectiveTrigger, ...]
    created_at_ns: int
    attempt_ids: tuple[str, ...]
    discharged_at_ns: int | None
    discharging_fill_digest: str | None
    outstanding_quantity: str
    breach_duration_ns: int
    obligation_digest: str


@dataclass(frozen=True)
class HistoricalExecutionProtectiveAttempt:
    """One close-only attempt of an obligation: the whole open position. Never an order, never a fill by itself."""

    attempt_id: str
    obligation_id: str
    attempt_sequence: int
    attempt_time_ns: int
    position_quantity: str
    requested_quantity: str
    action: HistoricalExecutionIntentAction
    side: HistoricalExecutionSide
    earliest_execution_time_ns: int
    attempt_digest: str


@dataclass(frozen=True)
class HistoricalExecutionProtectiveChild:
    """One close-only flatten child of a governed re-run under schedule v6: the whole remaining position, requested
    inside a declared flatten window. Never an order, never a fill by itself.

    ``flatten_authority_digest`` is the declared identity of the flatten window in force at ``attempt_time_ns`` (the
    schedule's neutral value; the engine never learns which governance declared it).
    """

    child_id: str
    flatten_authority_digest: str
    child_sequence: int
    attempt_time_ns: int
    position_quantity: str
    requested_quantity: str
    action: HistoricalExecutionIntentAction
    side: HistoricalExecutionSide
    earliest_execution_time_ns: int
    child_digest: str


class HistoricalExecutionSplittingGate(str, Enum):
    """EX-10's answer for one reference, fixed at its start: parent quantity against 1% of the ADV frozen there."""

    DOES_NOT_APPLY = "DOES_NOT_APPLY"
    APPLIES = "APPLIES"
    UNPROVEN = "UNPROVEN"


class HistoricalExecutionScheduleEventKind(str, Enum):
    OPENED = "OPENED"  # the first obligation of an excursion: its anchor and shared reference
    JOINED = "JOINED"  # a further kind; the first full closure after a reduction starts the second reference
    COVERED = "COVERED"  # a reduction trigger while a v1 obligation or full closure already requires everything
    DISCHARGED = "DISCHARGED"  # the verified zero position


@dataclass(frozen=True)
class HistoricalExecutionScheduleEvent:
    """One event of one excursion's position schedule under schedule v11, in the order the engine applied it.

    An event states the closed quantity ``C`` (every close-only fill proven to follow the anchor), its shared v2 consumption
    ``F`` and the remainder right after it. Only an event that starts a reference carries one: the parent quantity (two where
    the proof has no order against a fill of its own nanosecond: the position before and after that fill, neither of them
    proven), the ADV frozen there (None: unproven) with the digest of its reading, and the splitting gate's answer.
    """

    protection_id: str
    event_sequence: int
    event_kind: HistoricalExecutionScheduleEventKind
    schedule_id: str
    time_ns: int
    transition: str
    obligation_kind: HistoricalProtectiveObligationKind | None
    obligation_id: str
    trigger_proof_digest: str
    deadline_ns: int | None
    covering_obligation_ids: tuple[str, ...]
    reference_quantities: tuple[str, ...]
    reference_adv: str | None
    reference_adv_reading_digest: str
    splitting_gate: HistoricalExecutionSplittingGate | None
    closed_quantity: str
    consumed_quantity: str
    remaining_quantity: str
    event_digest: str


@dataclass(frozen=True)
class HistoricalExecutionScheduleChild:
    """One close-only child of a position schedule (schedule v11). Never an order, never a fill by itself.

    It names the one obligation it serves, whose class it keeps until its outcome; what the schedule demanded at its
    instant, as an exact rational, beside the quantity it requests; the DEC-1 authority covering that instant ("" when none
    does); and the book it was decided on with that book's mid (None where no usable book was visible, which only a child
    of the integrity class can meet).
    """

    child_id: str
    protection_id: str
    schedule_id: str
    obligation_id: str
    obligation_kind: HistoricalProtectiveObligationKind
    child_sequence: int
    attempt_time_ns: int
    transition: str
    position_quantity: str
    demanded_quantity: str
    requested_quantity: str
    action: HistoricalExecutionIntentAction
    side: HistoricalExecutionSide
    earliest_execution_time_ns: int
    protective_authority_digest: str
    decision_book_record_digest: str | None
    decision_mid_price: str | None
    child_digest: str


@dataclass(frozen=True)
class HistoricalExecutionPositionManagementInputs:
    """The position-management authorities one economics build consumes, each re-proven against its anchor."""

    policy: HistoricalPositionManagementPolicy
    expected_policy_digest: str
    approval: HistoricalPositionManagementApproval | None
    ohlc_archive: HistoricalOhlcBarArchive
    expected_ohlc_archive_digest: str


@dataclass(frozen=True)
class HistoricalExecutionEconomicsResult:
    """Immutable, digest-bound raw historical execution economics authority. Proves no edge or venue truth."""

    schema_version: str
    status: EdgeEvidenceStatus
    gate_verdict: EdgeGateVerdict
    advances: bool
    result_id: str
    correlation_id: str
    run_binding: EdgeAuthorityBinding
    run_digest: str
    dataset_digest: str
    source_manifest_digest: str
    data_requirement_registry_digest: str
    executable_binding_digest: str
    strategy_spec_digest: str
    profile_semantics_digest: str
    parameter_assignment_digest: str
    parameter_approval: StrategyExecutableParameterApproval | None
    instrument: str
    market_type: str
    evaluation_start_ns: int
    evaluation_end_ns: int
    policy_binding: EdgeAuthorityBinding
    economics_policy_digest: str
    economics_approval: HistoricalExecutionEconomicsApproval | None
    conformance: HistoricalExecutionConformance | None
    synthetic_test_facts_used: bool
    synthetic_test_approval_used: bool
    funding_series_id: str
    mark_series_id: str
    order_book_series_id: str
    intents: tuple[HistoricalExecutionIntent, ...]
    fills: tuple[HistoricalExecutionFill, ...]
    position_transitions: tuple[HistoricalExecutionPositionTransition, ...]
    fee_cashflows: tuple[HistoricalExecutionFeeCashflow, ...]
    funding_cashflows: tuple[HistoricalExecutionFundingCashflow, ...]
    valuations: tuple[HistoricalExecutionValuation, ...]
    trades: tuple[HistoricalExecutionTrade, ...]
    terminal_state: HistoricalExecutionTerminalState | None
    intent_ledger_digest: str
    fill_ledger_digest: str
    position_transition_ledger_digest: str
    fee_ledger_digest: str
    funding_ledger_digest: str
    valuation_ledger_digest: str
    trade_ledger_digest: str
    simulated_economics_computed: bool
    integrity_reason_codes: tuple[str, ...]
    verdict_reason_codes: tuple[str, ...]
    result_digest: str
    paper_only: bool = True
    edge_proven: bool = False
    profitability_proven: bool = False
    candidate_admitted_to_paper: bool = False
    preregistration_sealed: bool = False
    kill_criteria_sealed: bool = False
    performance_data_consumed: bool = False
    oos_evidence_consumed: bool = False
    regime_evidence_available: bool = False
    current_venue_facts_consumed: bool = False
    operational_readiness: bool = False
    live_ready: bool = False
    shadow_ready: bool = False
    deribit_ready: bool = False
    private_api_ready: bool = False
    live_api_called: bool = False
    connector_invoked: bool = False
    real_orders_enabled: bool = False
    real_money_enabled: bool = False
    real_capital_reserved: bool = False
    scheduler_enabled: bool = False
    auto_loop_enabled: bool = False
    pbo_passed: bool = False
    stress_passed: bool = False
    performance_metrics_computed: bool = False
    external_archive_truth_proven: bool = False
    venue_fill_truth_proven: bool = False
    venue_facts_proven: bool = False
    semantic_equivalence_machine_proven: bool = False
    venue_orders_created: bool = False
    # Schema v2 only (PROTECTIVE_POSITION_LIFECYCLE_V1): a v1 payload carries none of these fields.
    position_management_policy_binding: EdgeAuthorityBinding | None = None
    position_management_approval: HistoricalPositionManagementApproval | None = None
    ohlc_archive_binding: EdgeAuthorityBinding | None = None
    position_management_policy_digest: str = ""
    ohlc_archive_digest: str = ""
    synthetic_position_management_approval_used: bool = False
    stop_tightening_applied: bool = False
    excursion_protections: tuple[HistoricalExecutionExcursionProtection, ...] = ()
    protective_obligations: tuple[HistoricalExecutionProtectiveObligation, ...] = ()
    protective_attempts: tuple[HistoricalExecutionProtectiveAttempt, ...] = ()
    protection_ledger_digest: str = ""
    obligation_ledger_digest: str = ""
    attempt_ledger_digest: str = ""
    # Schema v3 only (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1, policy v3): an earlier payload carries neither field.
    stop_steps: tuple[HistoricalExecutionStopStep, ...] = ()
    stop_step_ledger_digest: str = ""


_RESULT_V3_FIELDS = ("stop_steps", "stop_step_ledger_digest")
_RESULT_V2_FIELDS = (
    "position_management_policy_binding",
    "position_management_approval",
    "ohlc_archive_binding",
    "position_management_policy_digest",
    "ohlc_archive_digest",
    "synthetic_position_management_approval_used",
    "stop_tightening_applied",
    "excursion_protections",
    "protective_obligations",
    "protective_attempts",
    "protection_ledger_digest",
    "obligation_ledger_digest",
    "attempt_ledger_digest",
)


class HistoricalExecutionStressScenarioKind(str, Enum):
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    LOW_LIQUIDITY = "LOW_LIQUIDITY"
    FLASH_CRASH = "FLASH_CRASH"


@dataclass(frozen=True)
class HistoricalExecutionStressScenario:
    """One declared synthetic Stage-3 transformation (``STRESS_PIT_TRANSFORM_V1``); never an authenticated event.

    Decimals are canonical scale-18 texts. A field the kind does not use holds its neutral value: the return multiplier
    is exactly ``1.5`` for HIGH_VOLATILITY and ``1`` otherwise, the depth multiplier is ``1`` for HIGH_VOLATILITY, and
    the gap, recovery and maintenance fraction are zero outside FLASH_CRASH. Governed minimums belong to the consumer's
    policy; this engine only defines and applies the transformation.
    """

    scenario_kind: HistoricalExecutionStressScenarioKind
    return_multiplier: str
    slippage_multiplier: str
    depth_multiplier: str
    gap_fraction: str
    recovery_ns: int
    maintenance_margin_fraction: str


@dataclass(frozen=True)
class HistoricalExecutionStressOutcome:
    """The deterministic, digest-bound outcome of one synthetic stress re-simulation. Modeled only; no pass or fail.

    ``daily_endpoint_equities`` are the rendered equities of the stressed run's INITIAL, every UTC day boundary and
    EVALUATION_END valuation, in order. ``simulated`` is False exactly when the stressed run could not be computed
    (``reason_codes`` says why); nothing is fabricated then.
    """

    schema_version: str
    stress_method_id: str
    scenario: HistoricalExecutionStressScenario
    scenario_digest: str
    baseline_result_id: str
    baseline_result_digest: str
    evaluation_start_ns: int
    evaluation_end_ns: int
    simulated: bool
    anchor_mark_price: str | None
    shock_time_ns: int | None
    shock_direction: str
    maintenance_breached: bool
    first_breach_time_ns: int | None
    closed_trade_count: int
    rejected_fill_count: int
    daily_endpoint_equities: tuple[str, ...]
    daily_endpoint_digest: str
    reason_codes: tuple[str, ...]
    outcome_digest: str
    paper_only: bool = True
    authenticated_market_event: bool = False
    venue_liquidation_modeled: bool = False
    venue_facts_proven: bool = False
    stress_passed: bool = False
    live_ready: bool = False


# --- helpers ------------------------------------------------------------------------------------------------------------


class _EconomicFailure(Exception):
    """Internal: a data-driven FAIL discovered while simulating; never escapes the module."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _reason(code: str) -> str:
    return f"{_REASON_PREFIX}:{code}"


def _fail(code: str) -> HistoricalExecutionEconomicsError:
    return HistoricalExecutionEconomicsError(_reason(code))


def _sorted_unique(reasons: Sequence[str]) -> tuple[str, ...]:
    return tuple(sorted(set(reasons)))


def _require_text(value: object, field_name: str) -> str:
    if (
        type(value) is not str
        or value == ""
        or len(value) > 256
        or value != value.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise _fail(f"{field_name}_invalid")
    violation = edge_scope_violation(value)
    if violation is not None:
        raise _fail(f"{violation}:{field_name}")
    return value


def _serialize(value: object) -> object:
    if type(value) is EdgeAuthorityBinding:
        return edge_authority_binding_to_payload(value)
    if is_dataclass(value) and not isinstance(value, type):
        return _to_payload(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [_serialize(item) for item in value]
    return value


def _is_neutral(value: object) -> bool:
    return (
        value is None
        or (type(value) is tuple and value == ())
        or (type(value) is str and value == "")
        or (type(value) is bool and value is False)
    )


def _to_payload(artifact: object) -> dict[str, object]:
    """The wire payload of one artifact. A versioned artifact of its legacy schema carries exactly its legacy fields.

    An artifact of a legacy schema version that holds a non-neutral extension field is never serialized (``ValueError``),
    so a forged extension can never hide behind the legacy payload.
    """

    payload = {item.name: _serialize(getattr(artifact, item.name)) for item in fields(artifact)}  # type: ignore[arg-type]
    version = getattr(artifact, "schema_version", None)
    for versions, names in _VERSIONED_PAYLOADS.get(type(artifact), ()):
        if version not in versions:
            continue
        for name in names:
            if not _is_neutral(getattr(artifact, name)):
                raise ValueError(f"{_REASON_PREFIX}:legacy_schema_carries_an_extension_field:{name}")
            del payload[name]
    return payload


def _sealed(record: object, digest_field: str) -> object:
    return replace(record, **{digest_field: edge_payload_digest(_to_payload(record), digest_field)})  # type: ignore[type-var]


def _ledger_digest(records: Sequence[object]) -> str:
    return edge_sha256_text(edge_canonical_json([_to_payload(record) for record in records]))


def _derived_id(kind: str, *parts: object) -> str:
    return edge_sha256_text(edge_canonical_json([kind, *parts]))


def _amount(value: Fraction, field_name: str) -> str:
    """Render one exact value as artifact output. The result is never read back into accounting state."""

    rendered = historical_execution_render_amount(value)
    if rendered is None:
        raise _EconomicFailure(f"economic_value_out_of_representation:{field_name}")
    return rendered


def _optional_amount(value: Fraction | None, field_name: str) -> str | None:
    return None if value is None else _amount(value, field_name)


def _price_on_grid(value: Fraction, field_name: str) -> tuple[Fraction, str]:
    """Quantize an executed price onto the scale-18 grid: the exact grid value and its canonical text together."""

    quantized = historical_execution_quantize_price(value)
    if quantized is None:
        raise _EconomicFailure(f"economic_value_out_of_representation:{field_name}")
    return quantized


def _quantity_on_grid(value: Fraction, field_name: str) -> tuple[Fraction, str]:
    """Quantize an executable quantity onto the scale-18 grid (truncated toward zero), value and text together."""

    quantized = historical_execution_quantize_quantity(value)
    if quantized is None:
        raise _EconomicFailure(f"economic_value_out_of_representation:{field_name}")
    return quantized


def _wire_int(value: int, field_name: str) -> int:
    if not historical_execution_wire_int_is_valid(value, minimum=0):
        raise _EconomicFailure(f"economic_value_out_of_representation:{field_name}")
    return value


def _sign(value: Fraction) -> int:
    if value > 0:
        return 1
    if value < 0:
        return -1
    return 0


def _grid_instant_count(anchor: int, interval: int, low: int, high: int) -> int:
    """Number of governed grid instants ``anchor + m*interval`` inside the inclusive integer range ``[low, high]``."""

    if high < low:
        return 0
    last = (high - anchor) // interval
    first = -((anchor - low) // interval)
    return last - first + 1 if last >= first else 0


# --- authorities --------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _RunContext:
    dataset: HistoricalPitDataset
    spec: StrategySpec
    data_requirement_registry_digest: str


def _run_authority(
    binding: EdgeAuthorityBinding, *, correlation_id: str
) -> tuple[list[str], HistoricalDecisionRun | None]:
    run = historical_decision_run_from_payload(edge_authority_binding_snapshot(binding))
    verification = verify_historical_decision_run(run)
    if not verification.intact:
        return [_reason(f"run_integrity_failure:{code}") for code in verification.reason_codes], None
    if verification.recomputed_digest != binding.expected_digest:
        return [_reason("run_digest_mismatch")], None
    if run.correlation_id != correlation_id:
        return [_reason("run_correlation_mismatch")], None
    if run.status is not EdgeEvidenceStatus.READY:
        return [_reason("run_rejected")], None
    return [], run


def _policy_authority(binding: EdgeAuthorityBinding) -> tuple[list[str], HistoricalExecutionEconomicsPolicy | None]:
    policy = historical_execution_economics_policy_from_payload(edge_authority_binding_snapshot(binding))
    verification = verify_historical_execution_economics_policy(policy)
    if not verification.intact:
        return [_reason(f"policy_integrity_failure:{code}") for code in verification.reason_codes], None
    if verification.recomputed_digest != binding.expected_digest:
        return [_reason("policy_digest_mismatch")], None
    if policy.status is not EdgeEvidenceStatus.READY:
        return [_reason("policy_rejected")], None
    return [], policy


def _run_context(run: HistoricalDecisionRun) -> tuple[list[str], _RunContext | None]:
    """Re-derive the authenticated dataset and StrategySpec from the verified run's own bindings."""

    try:
        dataset = historical_pit_dataset_from_payload(edge_authority_binding_snapshot(run.dataset_binding))
        executable = strategy_executable_binding_from_payload(edge_authority_binding_snapshot(run.executable_binding))
        admission = edge_strategy_spec_admission_from_payload(
            edge_authority_binding_snapshot(executable.admission_binding)
        )
        result = validate_strategy_spec(edge_authority_binding_snapshot(admission.strategy_spec_binding))
    except Exception:  # noqa: BLE001 - an underivable context is an integrity failure, never a receipt
        return [_reason("run_context_unavailable")], None
    if result.accepted is not True or type(result.spec) is not StrategySpec:
        return [_reason("run_strategy_spec_unavailable")], None
    if strategy_spec_digest(result.spec) != run.strategy_spec_digest:
        return [_reason("run_strategy_spec_digest_mismatch")], None
    return [], _RunContext(dataset, result.spec, dataset.data_requirement_registry_digest)


def _propagate(prefix: str, verdict: EdgeGateVerdict, buckets: tuple[list[str], list[str], list[str]]) -> None:
    fail, needs_external, needs_governance = buckets
    code = _reason(f"{prefix}_not_advanced:{verdict.value}")
    if verdict is EdgeGateVerdict.NEEDS_EXTERNAL_FACTS:
        needs_external.append(code)
    elif verdict is EdgeGateVerdict.NEEDS_GOVERNANCE_APPROVAL:
        needs_governance.append(code)
    else:
        fail.append(code)


def _max_leverage(spec: StrategySpec) -> tuple[Fraction | None, str | None]:
    """The exact leverage cap, or the reason it is unusable at this exact-numeric boundary.

    Only a positive native ``int`` is an exact representation of the digest-bound cap. ``float`` (even an integral
    one), ``bool`` and every other type are refused: this layer never coerces through ``repr``, ``float`` or a
    decimal context, and never invents a fractional-leverage encoding.
    """

    value = spec.risk_caps.get("max_leverage") if isinstance(spec.risk_caps, Mapping) else None
    if value is None:
        return None, "strategy_max_leverage_unavailable"
    if type(value) is int and 0 < value <= HISTORICAL_EXECUTION_MAX_WIRE_INT:
        return Fraction(value), None
    return None, "strategy_max_leverage_representation_unsupported"


def _unit_size(run: HistoricalDecisionRun) -> Fraction | None:
    values = [item.value for item in run.parameter_assignment if item.parameter_id == "unit_size"]
    if len(values) != 1 or not historical_execution_decimal_is_canonical(values[0]):
        return None
    unit = Fraction(values[0])
    return unit if unit > 0 else None


def _visibility(record: HistoricalPitRecord) -> int | None:
    if record.finalized_at_ns is None:
        return None
    return max(record.available_at_ns, record.finalized_at_ns)


def _select_series(
    dataset: HistoricalPitDataset, *, key: str, instrument: str, policy: HistoricalExecutionEconomicsPolicy
) -> tuple[list[str], str]:
    candidates = [
        item
        for item in dataset.series_semantics
        if item.data_requirement_key == key and instrument in item.instrument_coverage
    ]
    if not candidates:
        return [_reason(f"economic_series_missing:{key}")], ""
    if len(candidates) > 1:
        return [_reason(f"economic_series_ambiguous:{key}")], ""
    series = candidates[0]
    codes: list[str] = []
    if series.final_required is not True:
        codes.append(_reason(f"economic_series_not_final:{key}"))
    if series.revision_policy != policy.required_revision_policy:
        codes.append(_reason("economic_series_revision_semantics_unsupported"))
    return codes, series.series_id


def _economic_series(
    dataset: HistoricalPitDataset, run: HistoricalDecisionRun, policy: HistoricalExecutionEconomicsPolicy
) -> tuple[list[str], str, str]:
    codes: list[str] = []
    funding = [item for item in dataset.series_semantics if item.series_id == run.funding_series_id]
    if len(funding) != 1:
        codes.append(_reason(f"economic_series_missing:{policy.funding_data_key}"))
    elif funding[0].revision_policy != policy.required_revision_policy:
        codes.append(_reason("economic_series_revision_semantics_unsupported"))
    mark_codes, mark_series = _select_series(
        dataset, key=policy.mark_data_key, instrument=run.instrument, policy=policy
    )
    book_codes, book_series = _select_series(
        dataset, key=policy.order_book_data_key, instrument=run.instrument, policy=policy
    )
    codes.extend(mark_codes + book_codes)
    required = {
        run.funding_series_id: (policy.funding_value_name,),
        mark_series: (policy.mark_value_name,),
        book_series: (
            policy.best_bid_price_name,
            policy.best_ask_price_name,
            policy.best_bid_quantity_name,
            policy.best_ask_quantity_name,
        ),
    }
    for record in dataset.records:
        names = required.get(record.series_id) if record.instrument == run.instrument else None
        if names is None:
            continue
        present = {value.name for value in record.values}
        if not set(names) <= present:
            codes.append(_reason(f"economic_value_missing:{record.record_digest}"))
    return codes, mark_series, book_series


# --- exact accounting state -----------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Position:
    """EXACT internal accounting state: signed quantity and signed cost basis.

    The average entry price is derived (``cost_basis / quantity``) and never stored rounded. Nothing in this module
    reconstructs a ``_Position`` from a rendered artifact field.
    """

    quantity: Fraction
    cost_basis: Fraction

    @property
    def average(self) -> Fraction | None:
        return None if self.quantity == 0 else self.cost_basis / self.quantity

    def unrealized(self, mark: Fraction | None) -> Fraction:
        if self.quantity == 0 or mark is None:
            return Fraction(0)
        return self.quantity * mark - self.cost_basis


_FLAT = _Position(Fraction(0), Fraction(0))


@dataclass(frozen=True)
class _Transition:
    """Exact candidate position change of one priced fill; the risk decision and the applied change share it."""

    kind: HistoricalExecutionTransitionKind
    prior: _Position
    signed: Fraction
    price: Fraction
    post: _Position
    closed_quantity: Fraction
    realized_gross: Fraction
    cash_flow: Fraction


def _preview_transition(prior: _Position, signed: Fraction, price: Fraction) -> _Transition:
    """Pure exact transition arithmetic. No state mutation: a rejected fill leaves the position untouched.

    ``cash_flow`` is the signed cash effect of the fill (``-signed * price``); a closed excursion reconciles its
    realized gross PnL against the sum of its cashflows.
    """

    cash_flow = -signed * price
    if prior.quantity == 0:
        post = _Position(signed, signed * price)
        return _Transition(
            HistoricalExecutionTransitionKind.OPEN, prior, signed, price, post, Fraction(0), Fraction(0), cash_flow
        )
    if _sign(signed) == _sign(prior.quantity):
        post = _Position(prior.quantity + signed, prior.cost_basis + signed * price)
        return _Transition(
            HistoricalExecutionTransitionKind.INCREASE, prior, signed, price, post, Fraction(0), Fraction(0), cash_flow
        )
    closed = abs(signed)
    if closed > abs(prior.quantity):
        raise _EconomicFailure("position_cross_zero_unsupported")
    average = prior.cost_basis / prior.quantity
    realized = closed * (price - average) * _sign(prior.quantity)
    post_quantity = prior.quantity + signed
    if post_quantity == 0:
        return _Transition(
            HistoricalExecutionTransitionKind.CLOSE, prior, signed, price, _FLAT, closed, realized, cash_flow
        )
    post = _Position(post_quantity, average * post_quantity)
    return _Transition(
        HistoricalExecutionTransitionKind.REDUCE, prior, signed, price, post, closed, realized, cash_flow
    )


# --- simulation ---------------------------------------------------------------------------------------------------------


@dataclass
class _Ledgers:
    intents: list[HistoricalExecutionIntent] = field(default_factory=list)
    fills: list[HistoricalExecutionFill] = field(default_factory=list)
    transitions: list[HistoricalExecutionPositionTransition] = field(default_factory=list)
    fees: list[HistoricalExecutionFeeCashflow] = field(default_factory=list)
    funding: list[HistoricalExecutionFundingCashflow] = field(default_factory=list)
    valuations: list[HistoricalExecutionValuation] = field(default_factory=list)
    trades: list[HistoricalExecutionTrade] = field(default_factory=list)
    terminal: HistoricalExecutionTerminalState | None = None
    protections: list[HistoricalExecutionExcursionProtection] = field(default_factory=list)
    obligations: list[HistoricalExecutionProtectiveObligation] = field(default_factory=list)
    attempts: list[HistoricalExecutionProtectiveAttempt] = field(default_factory=list)
    pending_attempt: HistoricalExecutionProtectiveAttempt | None = None
    children: list[HistoricalExecutionProtectiveChild | HistoricalExecutionScheduleChild] = field(default_factory=list)
    pending_child: HistoricalExecutionProtectiveChild | HistoricalExecutionScheduleChild | None = None
    stop_steps: list[HistoricalExecutionStopStep] = field(default_factory=list)
    schedule_events: list[HistoricalExecutionScheduleEvent] = field(default_factory=list)


@dataclass(frozen=True)
class _PositionManagement:
    """The verified position-management authorities one simulation applies.

    ``initial_stop`` is the §1.27/§8.3 INTRADAY initial stop fraction of a policy v2 or v3 (None for a v1 policy) and
    ``numbers`` the unified protective method of a policy v3 (None for an earlier one).
    """

    policy: HistoricalPositionManagementPolicy
    archive: HistoricalOhlcBarArchive
    tightening: bool
    initial_stop: Fraction | None = None
    numbers: HistoricalProtectiveNumbers | None = None

    def stop_distance(self, atr_distance: Fraction, basis: Fraction) -> Fraction:
        """The effective stop distance: the ATR distance (v1), or the lesser of it and the initial distance (v2)."""

        if self.initial_stop is None:
            return atr_distance
        return min(atr_distance, self.initial_stop * basis)


@dataclass
class _Obligation:
    obligation_id: str
    created_at: int
    triggers: list[HistoricalExecutionProtectiveTrigger]
    attempt_ids: list[str] = field(default_factory=list)
    resume_at: int | None = None
    next_sequence: int = 0


@dataclass
class _StopPath:
    """The stop state of one excursion under policy v3 (ST-4, ST-8), exact."""

    favourable: Fraction
    favourable_mark: str | None
    effective: Fraction
    next_mark: int  # the first mark, in visibility order, that no evaluation has read yet
    steps: int = 0
    recorded: tuple[tuple[int, Fraction, Fraction], Fraction] | None = None  # the last recorded step


@dataclass
class _Protection:
    sequence: int
    protection_id: str
    trade_id: str
    opening_intent_id: str
    opening_fill_digest: str
    sign: int
    opened_at: int
    basis: Fraction
    reading: HistoricalOhlcAtrReading
    levels: tuple[tuple[int, int, Fraction, Fraction], ...]  # (milestone, in force from, distance, stop price)
    deadline: int
    obligation: _Obligation | None = None
    stop_path: _StopPath | None = None  # policy v3 only


@dataclass(frozen=True)
class _Attempt:
    """A sealed protective attempt together with the EXACT quantity it requests."""

    record: HistoricalExecutionProtectiveAttempt
    requested: Fraction


@dataclass(frozen=True)
class _Child:
    """A sealed flatten child (schedule v6) together with the EXACT quantity it requests."""

    record: HistoricalExecutionProtectiveChild
    requested: Fraction


@dataclass(frozen=True)
class _ScheduleChild:
    """A sealed schedule child (schedule v11) together with its EXACT request and the mid it was decided on."""

    record: HistoricalExecutionScheduleChild
    requested: Fraction
    decision_mid: Fraction | None


@dataclass
class _Trade:
    trade_id: str
    direction: str
    start_time_ns: int
    entry_fills: list[str] = field(default_factory=list)
    exit_fills: list[str] = field(default_factory=list)
    fees: list[str] = field(default_factory=list)
    funding: list[str] = field(default_factory=list)
    realized_gross: Fraction = Fraction(0)
    total_fees: Fraction = Fraction(0)
    total_funding: Fraction = Fraction(0)
    cash_flow: Fraction = Fraction(0)
    # S1_KELLY_DEFINED_READING_CONSTRUCTION_V1, in memory only: the exact FCD-01 R-5 risk of the opening fill (schedules
    # v7 and v8) and the latest visibility of a final rate the trade's settlements carry.
    opening_risk: Fraction | None = None
    funding_known_ns: int = 0


@dataclass(frozen=True)
class _Intent:
    """A sealed intent record together with the EXACT requested quantity it was derived from."""

    record: HistoricalExecutionIntent
    requested: Fraction


@dataclass(frozen=True)
class _Book:
    visibility: int
    record: HistoricalPitRecord
    bid: Fraction
    ask: Fraction
    bid_quantity: Fraction
    ask_quantity: Fraction


@dataclass(frozen=True)
class _Mark:
    visibility: int
    record: HistoricalPitRecord
    price: Fraction


class _MarkCursor:
    """Latest visible mark (by event time, then sequence) for non-decreasing query times."""

    def __init__(self, marks: list[_Mark], max_staleness_ns: int) -> None:
        self._marks = marks
        self._index = 0
        self._best: _Mark | None = None
        self._max_staleness_ns = max_staleness_ns

    def at(self, time_ns: int, purpose: str) -> _Mark:
        while self._index < len(self._marks) and self._marks[self._index].visibility <= time_ns:
            candidate = self._marks[self._index]
            key = (candidate.record.event_time_ns, candidate.record.sequence_id)
            if self._best is None or key > (self._best.record.event_time_ns, self._best.record.sequence_id):
                self._best = candidate
            self._index += 1
        if self._best is None:
            raise _EconomicFailure(f"mark_missing:{purpose}")
        if time_ns - self._best.record.event_time_ns > self._max_staleness_ns:
            raise _EconomicFailure(f"mark_stale:{purpose}")
        if self._best.price <= 0:
            raise _EconomicFailure(f"mark_price_invalid:{purpose}")
        return self._best


def _value(record: HistoricalPitRecord, name: str) -> Fraction:
    return Fraction(next(item.value for item in record.values if item.name == name))


# Every order the one fill model executes: a decision intent, a v1 protective attempt, a schedule v6 flatten child or a
# schedule child (v11 on).
_Order = (
    HistoricalExecutionIntent
    | HistoricalExecutionProtectiveAttempt
    | HistoricalExecutionProtectiveChild
    | HistoricalExecutionScheduleChild
)
# A child the fill model rejects for one of these book reasons found no admissible book: the next child is derived at the
# first admissible instant at least 30 seconds later (PRDV4 §1.19 Position Closure Protocol item 4).
_FLATTEN_BOOK_REJECTIONS = frozenset(
    {"book_invalid", "book_crossed", "spread_exceeds_max", "insufficient_depth", "fill_price_non_positive"}
)
_FLATTEN_RETRY_NS = 30_000_000_000
_FLATTEN_AUTHORITY_REFUSAL = "governed_paper_flatten_authority_missing_at_fill"
_HIGHEST_RISK_STATE = 4  # KS-4 and SS-4


class _Simulation:
    """One deterministic pass over the canonical event order. Raises ``_EconomicFailure`` on a data-driven FAIL."""

    def __init__(
        self,
        *,
        run: HistoricalDecisionRun,
        run_digest: str,
        dataset: HistoricalPitDataset,
        policy: HistoricalExecutionEconomicsPolicy,
        unit_size: Fraction,
        max_leverage: Fraction,
        mark_series: str,
        book_series: str,
        position_management: _PositionManagement | None = None,
    ) -> None:
        self.run = run
        self.run_digest = run_digest
        self.policy = policy
        self.pm = position_management
        self.unit_size = unit_size
        self.max_leverage = max_leverage
        self.latency = policy.latency_ns
        self.max_delay = policy.max_execution_delay_ns
        self.depth_cap = Fraction(policy.visible_depth_cap_fraction)
        self.max_spread = Fraction(policy.max_spread_bps)
        self.floor = Fraction(policy.slippage_floor_bps)
        self.impact = Fraction(policy.impact_coefficient_bps_per_participation_pct)
        self.fee_bps = Fraction(policy.taker_fee_bps)
        self.initial_equity = Fraction(policy.initial_equity)
        instrument = run.instrument
        self.funding = sorted(
            (r for r in dataset.records if r.series_id == run.funding_series_id and r.instrument == instrument),
            key=lambda record: record.sequence_id,
        )
        marks = [
            _Mark(visible, record, _value(record, policy.mark_value_name))
            for record in dataset.records
            if record.series_id == mark_series and record.instrument == instrument
            for visible in (_visibility(record),)
            if visible is not None
        ]
        marks.sort(key=lambda mark: (mark.visibility, mark.record.event_time_ns, mark.record.sequence_id))
        self.marks = self._transformed_marks(_MarkCursor(marks, policy.max_mark_staleness_ns))
        # The stop observations: the authenticated marks by visibility, each with the latest one visible with it (the
        # valuation rule). A position-managed result is never stressed, so these are never transformed.
        self.stop_marks = marks
        self.mark_visibilities = [mark.visibility for mark in marks]
        self.mark_best: list[_Mark] = []
        for mark in marks:
            best = self.mark_best[-1] if self.mark_best else None
            key = (mark.record.event_time_ns, mark.record.sequence_id)
            self.mark_best.append(
                mark if best is None or key > (best.record.event_time_ns, best.record.sequence_id) else best
            )
        books = [
            _Book(
                visible,
                record,
                _value(record, policy.best_bid_price_name),
                _value(record, policy.best_ask_price_name),
                _value(record, policy.best_bid_quantity_name),
                _value(record, policy.best_ask_quantity_name),
            )
            for record in dataset.records
            if record.series_id == book_series and record.instrument == instrument
            for visible in (_visibility(record),)
            if visible is not None
        ]
        books.sort(
            key=lambda book: (
                book.visibility,
                book.record.event_time_ns,
                book.record.sequence_id,
                book.record.record_digest,
            )
        )
        self.books = self._transformed_books(books)
        self.book_visibilities = [book.visibility for book in self.books]
        self.position = _FLAT
        self.realized = Fraction(0)
        self.fees = Fraction(0)
        self.funding_total = Fraction(0)
        self.trade: _Trade | None = None
        self.segments: list[tuple[int, Fraction]] = []
        self.settled: set[tuple[str, str, int]] = set()
        self.ledgers = _Ledgers()
        # Position management state (PROTECTIVE_POSITION_LIFECYCLE_V1); inert without a policy.
        self.end_ns = run.evaluation_end_ns
        self.events: list[tuple[int, int, int]] = []
        self.protection: _Protection | None = None
        self.protection_sequence = 0
        self.entry_readings: dict[str, HistoricalOhlcAtrReading] = {}
        self.decision_in_flight = False
        self.decision_busy_until: int | None = None
        self.attempt_in_flight = False
        self.event_owner: dict[int, int] = {}
        self.event_sequence = 0
        self.next_mark_check: tuple[int, int] | None = None
        self.protective_fills: dict[int, tuple[_Attempt, _Book]] = {}
        self.fill_index = len(run.decisions)  # protective fill events follow the decision indexes
        # The unified protective method (policy v3): its numbers, the nanoseconds that owe a transition after their fills,
        # and the nanosecond whose PROTECTIVE-phase transition has run. An earlier policy never reads them.
        self.numbers = None if position_management is None else position_management.numbers
        self.after_fills: set[int] = set()
        self.before_fills_ns = -1
        self.schedule_fills: dict[int, tuple[_ScheduleChild, _Book]] = {}  # schedule v11 only
        # Flatten children (S1_PROTECTIVE_OBLIGATION_LEDGER_V2_ENGINE_CONSTRUCTION_V1): a governed re-run under schedule
        # v6 only declares flatten windows; without them every method below that reads them is inert.
        self.flatten_windows: tuple[tuple[int, int, str], ...] = ()  # (start, end, declared authority digest)
        self.flatten_starts: list[int] = []
        self.flatten_fills: dict[int, tuple[_Child, _Book]] = {}
        self.child_sequence = 0
        self.child_resume_at: int | None = None  # the earliest instant a refused or book-rejected child may recur
        # Information-time admission and the governed decision portfolio (S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1): a
        # governed re-run under schedule v4 only. The snapshots are recorded only when such a re-run asks for them, and
        # neither is ever part of a ledger.
        self.information_time = False
        self.decision_snapshots: list[HistoricalExecutionDecisionPortfolioSnapshot] | None = None
        self.day_start: tuple[int, Fraction] | None = None  # (instant, exact equity) of the latest day-start valuation
        self.settlements: list[tuple[int, int, Fraction]] = []  # (liability, rate visibility, exact cashflow)
        # The exact values behind each recorded snapshot, the priority of the event being applied and that of every
        # trade close (S1_KILL_SWITCH_PROVEN_ESCALATION_CLOSURE_V1): read by a governed derivation only, never a ledger.
        self.decision_exact_values: list[HistoricalExecutionDecisionExactValues] = []
        self.event_priority = -1
        self.trade_close_priorities: list[int] = []
        # The exact Kelly inputs of every closed trade (S1_KELLY_DEFINED_READING_CONSTRUCTION_V1): read by a governed
        # derivation and by the schedule v8 fill-time fit only, never a ledger. ``admitted_fill_risk`` is the R-5 risk the
        # admission of the exposure-increasing fill being executed measured (schedules v7 and v8), reset before every
        # such admission and consumed by the transition that opens the trade.
        self.trade_exact_values: list[HistoricalExecutionTradeExactValues] = []
        self.admitted_fill_risk: Fraction | None = None
        # The instant of the exposure-increasing fill under admission (S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1).
        self.admitting_fill_ns: int | None = None

    def _transformed_marks(self, marks: _MarkCursor) -> _MarkCursor:
        """Construction hook: the mark observations as the simulation reads them (identity; a stress run overrides)."""

        return marks

    def _transformed_books(self, books: list[_Book]) -> list[_Book]:
        """Construction hook: the book observations as the simulation reads them (identity; a stress run overrides)."""

        return books

    # -- exact identities --

    def _equity(
        self, unrealized: Fraction, *, realized: Fraction | None = None, fees: Fraction | None = None
    ) -> Fraction:
        """The one exact equity identity; a candidate state passes its own realized/fees totals."""

        realized = self.realized if realized is None else realized
        fees = self.fees if fees is None else fees
        return self.initial_equity + realized - fees + self.funding_total + unrealized

    # -- events --

    def _valuation(self, kind: HistoricalExecutionValuationKind, time_ns: int, trigger: str | None) -> None:
        mark = self.marks.at(time_ns, kind.value.lower()) if self.position.quantity != 0 else None
        unrealized = self.position.unrealized(None if mark is None else mark.price)
        equity = self._equity(unrealized)
        record = HistoricalExecutionValuation(
            valuation_sequence=len(self.ledgers.valuations),
            valuation_kind=kind,
            time_ns=time_ns,
            trigger_digest=trigger,
            position_quantity=_amount(self.position.quantity, "position_quantity"),
            average_entry_price=_optional_amount(self.position.average, "average_entry_price"),
            mark_record_digest=None if mark is None else mark.record.record_digest,
            mark_price=None if mark is None else _amount(mark.price, "mark_price"),
            unrealized_pnl=_amount(unrealized, "unrealized_pnl"),
            cumulative_realized_gross_pnl=_amount(self.realized, "cumulative_realized_gross_pnl"),
            cumulative_fees=_amount(self.fees, "cumulative_fees"),
            cumulative_funding=_amount(self.funding_total, "cumulative_funding"),
            equity=_amount(equity, "equity"),
            valuation_digest="",
        )
        self.ledgers.valuations.append(_sealed(record, "valuation_digest"))  # type: ignore[arg-type]
        if kind in (HistoricalExecutionValuationKind.INITIAL, HistoricalExecutionValuationKind.UTC_DAY_BOUNDARY):
            self.day_start = (time_ns, equity)

    def _settle(self, record: HistoricalPitRecord, liability_ns: int) -> None:
        key = (record.series_id, record.instrument, record.sequence_id)
        if key in self.settled:
            raise _EconomicFailure("funding_settlement_duplicate")
        self.settled.add(key)
        if self.position.quantity == 0:
            return
        if record.finalized_at_ns is None:
            raise _EconomicFailure("funding_coverage_incomplete")
        mark = self.marks.at(liability_ns, "funding_settlement")
        rate = _value(record, self.policy.funding_value_name)
        notional = abs(self.position.quantity) * mark.price
        amount = -self.position.quantity * mark.price * rate
        cashflow = HistoricalExecutionFundingCashflow(
            cashflow_id=_derived_id("funding", self.run_digest, record.record_digest),
            funding_record_digest=record.record_digest,
            funding_series_id=record.series_id,
            funding_sequence_id=record.sequence_id,
            funding_event_time_ns=record.event_time_ns,
            liability_time_ns=liability_ns,
            funding_rate=_amount(rate, "funding_rate"),
            position_quantity=_amount(self.position.quantity, "position_quantity"),
            mark_record_digest=mark.record.record_digest,
            mark_price=_amount(mark.price, "mark_price"),
            funding_notional=_amount(notional, "funding_notional"),
            cashflow_amount=_amount(amount, "funding_cashflow_amount"),
            cashflow_digest="",
        )
        sealed: HistoricalExecutionFundingCashflow = _sealed(cashflow, "cashflow_digest")  # type: ignore[assignment]
        self.ledgers.funding.append(sealed)
        self.funding_total += amount
        if self.information_time:  # booked at the liability, its amount known only from its final rate's visibility
            self.settlements.append((liability_ns, _visibility(record), amount))  # type: ignore[arg-type]
        _amount(self.funding_total, "cumulative_funding")
        if self.trade is not None:
            self.trade.funding.append(sealed.cashflow_digest)
            self.trade.total_funding += amount
            # its final rate is checked present above, so the settlement's amount is known from this visibility on
            self.trade.funding_known_ns = max(self.trade.funding_known_ns, _visibility(record))  # type: ignore[type-var]
        self._valuation(HistoricalExecutionValuationKind.FUNDING_SETTLEMENT, liability_ns, sealed.cashflow_digest)

    def _intent(self, decision: HistoricalDecisionRecord) -> _Intent | None:
        direction = {"LONG": 1, "SHORT": -1, "FLAT": 0}.get(decision.resulting_direction)
        if direction is None:
            raise _EconomicFailure("decision_direction_unsupported")
        target = self.unit_size * direction
        actual = self.position.quantity
        delta = target - actual
        if delta == 0:
            return None
        clamped = actual != 0 and target != 0 and _sign(target) != _sign(actual)
        if clamped:
            delta = -actual
        post = actual + delta
        if delta > 0:
            side = HistoricalExecutionSide.BUY
            action = (
                HistoricalExecutionIntentAction.CLOSE_SHORT
                if actual < 0 and post == 0
                else HistoricalExecutionIntentAction.BUY
            )
        else:
            side = HistoricalExecutionSide.SELL
            action = (
                HistoricalExecutionIntentAction.CLOSE_LONG
                if actual > 0 and post == 0
                else HistoricalExecutionIntentAction.SELL
            )
        target_text = _amount(target, "target_quantity")
        actual_text = _amount(actual, "actual_quantity")
        delta_text = _amount(delta, "delta_quantity")
        earliest = _wire_int(decision.decision_time_ns + self.latency, "earliest_execution_time_ns")
        intent = HistoricalExecutionIntent(
            intent_id=_derived_id(
                "intent",
                self.run_digest,
                decision.decision_digest,
                decision.decision_sequence,
                target_text,
                actual_text,
                delta_text,
            ),
            decision_sequence=decision.decision_sequence,
            decision_digest=decision.decision_digest,
            decision_time_ns=decision.decision_time_ns,
            resulting_direction=decision.resulting_direction,
            target_quantity=target_text,
            actual_quantity=actual_text,
            delta_quantity=delta_text,
            requested_quantity=_amount(abs(delta), "requested_quantity"),
            action=action,
            side=side,
            close_only_clamped=clamped,
            earliest_execution_time_ns=earliest,
            intent_digest="",
        )
        sealed: HistoricalExecutionIntent = _sealed(intent, "intent_digest")  # type: ignore[assignment]
        self.ledgers.intents.append(sealed)
        return _Intent(sealed, abs(delta))

    def _select_book(self, intent: HistoricalExecutionIntent, boundary_ns: int) -> tuple[_Book | None, str]:
        index = bisect.bisect_left(self.book_visibilities, intent.earliest_execution_time_ns)
        while index < len(self.books):
            book = self.books[index]
            index += 1
            if book.record.event_time_ns <= intent.decision_time_ns:
                continue
            if book.visibility - intent.decision_time_ns > self.max_delay:
                return None, "execution_delay_expired"
            if book.visibility >= boundary_ns:
                return None, "execution_window_closed"
            return book, ""
        return None, "no_eligible_book_observation"

    def _fill_record(self, order: _Order, **values: object) -> HistoricalExecutionFill:
        """One fill outcome of a decision intent, of a protective attempt or a schedule child (whose obligation id is its
        decision), or of a flatten child (whose declared flatten authority is its decision)."""

        if type(order) is HistoricalExecutionProtectiveAttempt:
            intent_id, intent_digest, decision_digest = order.attempt_id, order.attempt_digest, order.obligation_id
        elif type(order) is HistoricalExecutionScheduleChild:
            intent_id, intent_digest, decision_digest = order.child_id, order.child_digest, order.obligation_id
        elif type(order) is HistoricalExecutionProtectiveChild:
            intent_id, intent_digest, decision_digest = (
                order.child_id,
                order.child_digest,
                order.flatten_authority_digest,
            )
        else:
            intent_id, intent_digest, decision_digest = order.intent_id, order.intent_digest, order.decision_digest  # type: ignore[union-attr]
        base: dict[str, object] = {
            "fill_id": _derived_id("fill", intent_id),
            "intent_id": intent_id,
            "intent_digest": intent_digest,
            "decision_digest": decision_digest,
            "side": order.side,
            "requested_quantity": order.requested_quantity,
            "filled_quantity": _amount(Fraction(0), "filled_quantity"),
            "cancelled_quantity": order.requested_quantity,
            "fill_ratio": _amount(Fraction(0), "fill_ratio"),
            "book_record_digest": None,
            "book_event_time_ns": None,
            "execution_time_ns": None,
            "best_bid_price": None,
            "best_ask_price": None,
            "mid_price": None,
            "spread_bps": None,
            "half_spread_bps": None,
            "side_visible_quantity": None,
            "max_executable_quantity": None,
            "participation_pct": None,
            "impact_bps": None,
            "effective_slippage_bps": None,
            "fill_price": None,
            "fill_notional": None,
            "fill_digest": "",
        }
        base.update(values)
        sealed: HistoricalExecutionFill = _sealed(HistoricalExecutionFill(**base), "fill_digest")  # type: ignore[arg-type,assignment]
        self.ledgers.fills.append(sealed)
        return sealed

    def _unmodelled(self, order: _Order, outcome: HistoricalExecutionFillOutcome, reason: str) -> None:
        """The record of an order the fill model never saw: refused at its own instant, or without a book to its end."""

        self._fill_record(
            order, outcome=outcome, reason=reason, cancelled_quantity=self._cancelled_without_the_model(order)
        )

    def _cancelled_without_the_model(self, order: _Order) -> str:
        """What the record of such an order states as cancelled. The model cancelled nothing of it, and under a policy v3
        the record of a protective order says so (EX-6, EX-14); every accepted contract states the whole request."""

        protective = type(order) in (HistoricalExecutionProtectiveAttempt, HistoricalExecutionScheduleChild)
        if self.numbers is not None and protective:
            return _amount(Fraction(0), "cancelled_quantity")
        return order.requested_quantity

    def _unfilled(self, order: _Order, reason: str) -> None:
        self._unmodelled(order, HistoricalExecutionFillOutcome.UNFILLED, reason)

    def _effective_slippage(self, effective: Fraction, book: _Book) -> Fraction:
        """The effective slippage of one fill; the historical model uses the governed value unchanged."""

        return effective

    def _observed_book(self, book: _Book) -> _Book:
        """The book observation one fill executes against; the historical model uses the authenticated record."""

        return book

    def _order_submitted(self, order: _Order, requested: Fraction) -> None:
        """Hook of the own-history re-run: ``order`` passed its last admission before the pending path (nothing is recorded
        historically)."""

    def _order_window_closes(self, closes_ns: int) -> None:
        """Hook of the own-history re-run: the intent submitted last found no book, and its window closes at ``closes_ns``."""

    def _admission_before_the_model(self, order: _Order, time_ns: int) -> str | None:
        """Admission hook of an order at its execution, asked before the fill model reads the book: a refusal reason, or None
        (only schedule v11 asks a protective order anything here)."""

        return None

    def _intent_admission(self, intent: _Intent) -> str | None:
        """Admission hook at the decision instant: a refusal reason, or None (the historical model admits every one)."""

        return None

    def _fill_admission(self, intent: _Intent, execution_time_ns: int, price: Fraction, filled: Fraction) -> str | None:
        """Admission hook at the fill instant: a refusal reason, or None (the historical model admits every fill)."""

        return None

    def _exposure_fill_admission(self, notional: Fraction, equity: Fraction) -> str | None:
        """Admission hook of an exposure-increasing fill past the risk rule, on its exact post-fill notional at the fill
        mark and its positive candidate equity: a refusal reason, or None (the historical model admits every one)."""

        return None

    def _sizing_fill_admission(  # noqa: PLR0913 - the exact facts of one exposure-increasing fill
        self,
        side: HistoricalExecutionSide,
        book_record_digest: str,
        time_ns: int,
        requested: Fraction,
        notional: Fraction,
        equity: Fraction,
    ) -> str | None:
        """Admission hook of an exposure-increasing fill past every earlier fill rule: its order side, the book record it
        executes against, its instant, the order's requested quantity, its exact post-fill notional at the fill mark and
        its positive candidate equity. A refusal reason, or None (the historical model admits every one)."""

        return None

    def _risk_fill_admission(  # noqa: PLR0913 - the exact facts of one exposure-increasing fill
        self,
        order: object,
        post_quantity: Fraction,
        price: Fraction,
        mark_price: Fraction,
        equity: Fraction,
        time_ns: int,
    ) -> str | None:
        """Admission hook of an exposure-increasing fill past every sizing rule: the order, its exact post-fill position,
        its executed price, the fill mark, its positive publication-visible candidate equity and its instant. A refusal
        reason, or None (the historical model admits every one)."""

        return None

    def _kelly_fill_admission(self, order: object, equity: Fraction) -> str | None:
        """Admission hook of an exposure-increasing fill past every risk rule: the order and its positive
        publication-visible candidate equity. A refusal reason, or None (the historical model admits every one)."""

        return None

    def _incubation_fill_admission(  # noqa: PLR0913 - the order and the fill's own exact facts
        self, order: object, post_quantity: Fraction, mark_price: Fraction, equity: Fraction, time_ns: int
    ) -> str | None:
        """Admission hook of an exposure-increasing fill past the risk rules: the order, its exact post-fill quantity, the
        fill mark, its positive publication-visible candidate equity and its instant. A refusal reason, or None (the
        historical model admits every one)."""

        return None

    def _unpublished_funding(self, time_ns: int) -> Fraction:
        """The booked cashflow of every settlement whose final rate is not visible at ``time_ns``.

        Every settlement booked so far is liable at or before ``time_ns``. Outside information time none is recorded, so
        this is exactly zero and an admission reads the booked equity, as accepted.
        """

        return sum((amount for _, visible, amount in self.settlements if visible > time_ns), Fraction(0))

    def _decision_snapshot(self, decision: HistoricalDecisionRecord, time_ns: int, intent: _Intent | None) -> None:
        """Record the portfolio as known at this decision instant, before its admission (only when asked to)."""

        if self.decision_snapshots is None:
            return
        # Every settlement so far is liable at or before this instant; one whose final rate is not visible yet is unknown.
        unpublished = [(liability, amount) for liability, visible, amount in self.settlements if visible > time_ns]
        quantity = self.position.quantity
        mark = self._fresh_mark(time_ns)
        exact = Fraction(0)
        nav: str | None = None
        nav_reason = "no_fresh_visible_mark"
        if quantity == 0 or mark is not None:
            unrealized = self.position.unrealized(None if mark is None else mark.price)
            exact = self._equity(unrealized) - self._unpublished_funding(time_ns)
            nav = historical_execution_render_amount(exact)
            nav_reason = "" if nav is not None else "nav_unrepresentable"
        # The candidate the decision's intent targets, and its entry projected at the fresh mark with its own taker fee.
        signed = Fraction(0)
        if intent is not None:
            signed = intent.requested if intent.record.side is HistoricalExecutionSide.BUY else -intent.requested
        candidate = quantity + signed
        candidate_nav: str | None = None
        candidate_reason = ""
        if abs(candidate) > abs(quantity):
            if mark is None:
                candidate_reason = "no_fresh_visible_mark"
            elif nav is None:
                candidate_reason = "nav_unavailable"
            else:
                candidate_nav = historical_execution_render_amount(
                    exact - abs(signed) * mark.price * self.fee_bps / _BPS
                )
                candidate_reason = "" if candidate_nav is not None else "candidate_nav_unrepresentable"
        day = time_ns // _UTC_DAY_NS * _UTC_DAY_NS
        day_nav: str | None = None
        day_exact = Fraction(0)
        if self.day_start is None or self.day_start[0] > day:
            reason = "partial_first_utc_day"
        elif self.day_start[0] < day:
            reason = "day_start_valued_after_the_decision"
        else:
            day_exact = self.day_start[1] - sum(
                (amount for liability, amount in unpublished if liability <= day), Fraction(0)
            )
            day_nav = historical_execution_render_amount(day_exact)
            reason = "" if day_nav is not None else "day_start_nav_unrepresentable"
        record = HistoricalExecutionDecisionPortfolioSnapshot(
            decision_sequence=decision.decision_sequence,
            decision_time_ns=time_ns,
            decision_digest=decision.decision_digest,
            position_quantity=_amount(quantity, "position_quantity"),
            order_in_flight=self.decision_in_flight or self.attempt_in_flight,
            mark_record_digest=None if mark is None else mark.record.record_digest,
            mark_price=None if mark is None else historical_execution_render_amount(mark.price),
            nav=nav,
            nav_reason=nav_reason,
            day_start_ns=day,
            day_start_nav=day_nav,
            day_start_reason=reason,
            unpublished_settlement_count=len(unpublished),
            candidate_position_quantity=_amount(candidate, "candidate_position_quantity"),
            candidate_nav=candidate_nav,
            candidate_nav_reason=candidate_reason,
            snapshot_digest="",
        )
        self.decision_snapshots.append(_sealed(record, "snapshot_digest"))  # type: ignore[arg-type]
        self.decision_exact_values.append(
            HistoricalExecutionDecisionExactValues(
                decision_sequence=decision.decision_sequence,
                nav=None if nav is None else exact,
                day_start_nav=None if day_nav is None else day_exact,
            )
        )

    # -- position management (PROTECTIVE_POSITION_LIFECYCLE_V1); every method below is inert without a policy --

    def _protective_admission(self, time_ns: int) -> str | None:
        """Admission hook of a protective attempt: a refusal reason, or None (the historical model admits every one)."""

        return None

    def _protective_fill_admission(self, time_ns: int) -> str | None:
        """Admission hook of a protective fill: a refusal reason, or None (the historical model admits every one)."""

        return None

    def _next_protective_window_start(self, time_ns: int) -> int | None:
        """The next instant a refused protective attempt may be retried, or None (no refusal exists historically)."""

        return None

    def _fresh_mark(self, time_ns: int) -> _Mark | None:
        """The latest mark visible at ``time_ns`` under the valuation rule, or None when none is fresh and positive."""

        index = bisect.bisect_right(self.mark_visibilities, time_ns)
        if not index:
            return None
        mark = self.mark_best[index - 1]
        if time_ns - mark.record.event_time_ns > self.policy.max_mark_staleness_ns or mark.price <= 0:
            return None
        return mark

    def _push_protective(self, time_ns: int, owner: int) -> None:
        """Schedule one protective evaluation; nothing protective happens at or after the evaluation end."""

        if time_ns >= self.end_ns:
            return
        index = self.event_sequence
        self.event_sequence += 1
        self.event_owner[index] = owner
        heapq.heappush(self.events, (time_ns, _PRIORITY_PROTECTIVE, index))

    def _push_next_mark_check(self, time_ns: int, protection: _Protection) -> None:
        index = bisect.bisect_right(self.mark_visibilities, time_ns)
        if index < len(self.mark_visibilities):
            check = (protection.sequence, self.mark_visibilities[index])
            if self.next_mark_check != check:
                self.next_mark_check = check
                self._push_protective(check[1], protection.sequence)

    def _busy(self, time_ns: int) -> bool:
        """Whether an order is unresolved at ``time_ns``: a decision fill or attempt in flight, or a waiting intent."""

        return (
            self.decision_in_flight
            or self.attempt_in_flight
            or (self.decision_busy_until is not None and time_ns < self.decision_busy_until)
        )

    def _position_management_admission(self, intent: _Intent) -> str | None:
        """The policy at a decision instant: nothing while a protective close is in flight, no increase while an
        obligation is outstanding, and an entry from FLAT only with an available ATR_4h at the decision instant."""

        pm = self.pm
        if pm is None:
            return None
        if self.attempt_in_flight:
            return "position_management_protective_close_in_flight"
        actual = self.position.quantity
        signed = intent.requested if intent.record.side is HistoricalExecutionSide.BUY else -intent.requested
        if abs(actual + signed) <= abs(actual):
            return None
        protection = self.protection
        if protection is not None and protection.obligation is not None:
            return "position_management_protective_obligation_outstanding"
        if actual != 0:
            return None
        reading = historical_ohlc_wilder_atr(
            pm.archive,
            interval_ns=pm.policy.atr_interval_ns,
            at_ns=intent.record.decision_time_ns,
            max_bar_age_ns=pm.policy.atr_max_bar_age_ns,
        )
        if not reading.available:
            return f"position_management_atr_unavailable:{reading.reason}"
        self.entry_readings[intent.record.intent_id] = reading
        return None

    def _position_management_fill_admission(self, intent: _Intent, price: Fraction, filled: Fraction) -> str | None:
        """The policy at a decision fill: no increase while an obligation is outstanding, and a positive LONG stop."""

        if self.pm is None:
            return None
        actual = self.position.quantity
        signed = filled if intent.record.side is HistoricalExecutionSide.BUY else -filled
        if abs(actual + signed) <= abs(actual):
            return None
        protection = self.protection
        if protection is not None and protection.obligation is not None:
            return "position_management_protective_obligation_outstanding_at_fill"
        if actual == 0:
            reading = self.entry_readings.get(intent.record.intent_id)
            if reading is None or reading.value is None:
                raise _EconomicFailure("position_management_open_without_atr")
            if signed > 0 and price - self.pm.stop_distance(STOP_ATR_MULTIPLE * reading.value, price) <= 0:
                return "position_management_stop_price_not_positive"
        return None

    def _arm_protection(self, fill: HistoricalExecutionFill, transition: _Transition, time_ns: int) -> None:
        """Arm the protection of the excursion this OPEN fill starts, then evaluate it at the fill instant."""

        pm = self.pm
        reading = self.entry_readings.get(fill.intent_id)
        if pm is None or reading is None or reading.value is None or self.trade is None:
            raise _EconomicFailure("position_management_open_without_atr")
        sign = _sign(transition.signed)
        distance = STOP_ATR_MULTIPLE * reading.value
        milestones = (0, 1, 2) if pm.tightening else (0,)
        # The DEC-9 reading tightens the §1.9 ATR distance alone; a policy v2's initial distance never moves, and the
        # nearer stop binds at every milestone (CL2-10). A v1 policy keeps exactly the ATR distance.
        effective = tuple(
            pm.stop_distance(distance * TIGHTENING_FACTOR**milestone, transition.price) for milestone in milestones
        )
        levels = tuple(
            (
                milestone,
                _wire_int(time_ns + milestone * TIGHTENING_PERIOD_NS, "stop_effective_from_ns"),
                effective[milestone],
                transition.price - sign * effective[milestone],
            )
            for milestone in milestones
        )
        self.protection_sequence += 1
        protection = _Protection(
            sequence=self.protection_sequence,
            protection_id=_derived_id("protection", self.run_digest, fill.fill_digest),
            trade_id=self.trade.trade_id,
            opening_intent_id=fill.intent_id,
            opening_fill_digest=fill.fill_digest,
            sign=sign,
            opened_at=time_ns,
            basis=transition.price,
            reading=reading,
            levels=levels,
            deadline=_wire_int(time_ns + MAX_HOLD_NS, "max_hold_deadline_ns"),
        )
        if self.numbers is not None:
            opening = historical_protective_opening_stop(
                self.numbers, sign=sign, basis=transition.price, atr=reading.value
            )
            # A mark observed at or before the opening never moves the reference; every later one is visible later too.
            first = bisect.bisect_right(self.mark_visibilities, time_ns)
            protection.stop_path = _StopPath(transition.price, None, opening, first)
        self.protection = protection
        self._push_protective(protection.deadline, protection.sequence)
        for _, effective, _, _ in levels[1:]:
            self._push_protective(effective, protection.sequence)
        self._protective_step(time_ns)
        if self.protection is protection and protection.obligation is None:
            self._push_next_mark_check(time_ns, protection)

    def _stop_level(self, protection: _Protection, time_ns: int) -> tuple[int, int, Fraction, Fraction]:
        return [level for level in protection.levels if level[1] <= time_ns][-1]

    def _protective_event(self, time_ns: int, index: int) -> None:
        owner = self.event_owner.pop(index)
        protection = self.protection
        if protection is None or owner not in (_CURRENT_PROTECTION, protection.sequence):
            return
        if self.numbers is None:
            self._protective_step(time_ns)
        elif self.before_fills_ns != time_ns:  # policy v3: one transition in the PROTECTIVE phase of a nanosecond
            self.before_fills_ns = time_ns
            self._protective_transition(time_ns, _BEFORE_FILLS_TRANSITION)
        if self.protection is protection and protection.obligation is None:
            self._push_next_mark_check(time_ns, protection)

    def _protective_step(self, time_ns: int) -> None:
        """Every protective rule at one instant: the 24 h deadline, the stop in force, then at most one attempt.

        Under policy v3 the rules of an instant that follow one of its fills run once, after every fill of it.
        """

        if self.numbers is not None:
            if time_ns < self.end_ns and time_ns not in self.after_fills:
                self.after_fills.add(time_ns)
                heapq.heappush(self.events, (time_ns, _PRIORITY_FILL, _AFTER_FILLS))
            return
        protection = self.protection
        if protection is None:
            return

        def stop_in_force() -> tuple[int, Fraction]:
            milestone, _, _, level = self._stop_level(protection, time_ns)
            return milestone, level

        self._v1_rules(protection, time_ns, stop_in_force)
        if self.flatten_windows:  # schedule v6 only: a flatten child comes after every v1 rule of the instant
            self._flatten_step(time_ns)

    # -- the unified protective method (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1); policy v3 only --

    def _protective_transition(self, time_ns: int, transition: str) -> None:
        """One protective transition (CO-4): the fills that precede it are applied, the v1 rules come first, then the
        position schedule of a governed re-run, whose last act is at most one attempt."""

        protection = self.protection
        if protection is None:
            return
        self._v1_rules(protection, time_ns, lambda: self._evaluate_stop(protection, time_ns, transition))
        self._schedule_transition(protection, time_ns, transition)

    def _schedule_transition(self, protection: _Protection, time_ns: int, transition: str) -> None:
        """Hook of the governed re-run: the position schedule at one transition (none exists historically)."""

    def _execute_schedule_child(self, child: _ScheduleChild, book: _Book) -> None:
        """Hook of the governed re-run: the execution of one schedule child (none exists historically)."""

        raise _EconomicFailure("protective_state_inconsistent")

    def _proven_states(self, time_ns: int, transition: str) -> tuple[int, int]:
        """Hook of the governed re-run: the proven lower bounds of the kill switch and the system state acting at one
        transition (nothing is proven historically)."""

        return 0, 0

    def _evaluate_stop(self, protection: _Protection, time_ns: int, transition: str) -> tuple[int, Fraction]:
        """The milestone and the stop in force after this evaluation (ST-2 to ST-10): the marks that became visible move
        the favourable reference, the components follow, and the effective stop never loosens."""

        path, numbers, atr = protection.stop_path, self.numbers, protection.reading.value
        if path is None or numbers is None or atr is None:
            raise _EconomicFailure("protective_state_inconsistent")
        while path.next_mark < len(self.stop_marks) and self.stop_marks[path.next_mark].visibility <= time_ns:
            mark = self.stop_marks[path.next_mark]
            path.next_mark += 1
            observed = mark.record.event_time_ns
            if (
                observed > protection.opened_at
                and time_ns - observed <= self.policy.max_mark_staleness_ns
                and mark.price > 0
                and protection.sign * (mark.price - path.favourable) > 0
            ):
                path.favourable, path.favourable_mark = mark.price, mark.record.record_digest
        kill_switch, system_state = self._proven_states(time_ns, transition)
        stop = historical_protective_stop_levels(
            numbers,
            sign=protection.sign,
            basis=protection.basis,
            atr=atr,
            elapsed_ns=time_ns - protection.opened_at,
            favourable=path.favourable,
            previous=path.effective,
            kill_switch_level=kill_switch,
            system_state_level=system_state,
        )
        path.effective = stop.effective_stop
        # A step is recorded when the milestone, the reference or the stop moved, or when the width in force is narrower
        # than the last recorded one. A width that relaxes moves nothing (ST-8), so it waits for the next step that does.
        moved, last = (stop.milestone, path.favourable, stop.effective_stop), path.recorded
        if last is None or moved != last[0] or stop.width < last[1]:
            path.recorded = (moved, stop.width)
            record = HistoricalExecutionStopStep(
                protection_id=protection.protection_id,
                step_sequence=path.steps,
                time_ns=time_ns,
                transition=transition,
                milestone=stop.milestone,
                kill_switch_level=kill_switch,
                system_state_level=system_state,
                favourable_price=_amount(path.favourable, "favourable_price"),
                favourable_mark_digest=path.favourable_mark,
                stop_width=_amount(stop.width, "stop_width"),
                initial_stop_price=_amount(stop.initial_stop, "initial_stop_price"),
                atr_stop_price=_amount(stop.atr_stop, "atr_stop_price"),
                trailing_stop_price=_amount(stop.trailing_stop, "trailing_stop_price"),
                stop_price=_amount(stop.effective_stop, "stop_price"),
                step_digest="",
            )
            path.steps += 1
            self.ledgers.stop_steps.append(_sealed(record, "step_digest"))  # type: ignore[arg-type]
        return stop.milestone, stop.effective_stop

    def _v1_rules(
        self, protection: _Protection, time_ns: int, stop_in_force: Callable[[], tuple[int, Fraction]]
    ) -> None:
        """The STOP and MAX_HOLD triggers of one instant, then at most one attempt of their one obligation."""

        existing = protection.obligation
        triggers: list[HistoricalExecutionProtectiveTrigger] = []
        if time_ns >= protection.deadline and (
            existing is None
            or all(
                item.trigger_kind is not HistoricalExecutionProtectiveTriggerKind.MAX_HOLD for item in existing.triggers
            )
        ):
            triggers.append(
                HistoricalExecutionProtectiveTrigger(
                    HistoricalExecutionProtectiveTriggerKind.MAX_HOLD, protection.deadline, None, None, None, None
                )
            )
        if existing is None:
            milestone, level = stop_in_force()
            mark = self._fresh_mark(time_ns)
            if mark is not None and (mark.price <= level if protection.sign > 0 else mark.price >= level):
                triggers.append(
                    HistoricalExecutionProtectiveTrigger(
                        HistoricalExecutionProtectiveTriggerKind.STOP,
                        time_ns,
                        mark.record.record_digest,
                        _amount(mark.price, "mark_price"),
                        _amount(level, "stop_price"),
                        milestone,
                    )
                )
        for trigger in triggers:
            if protection.obligation is None:
                protection.obligation = _Obligation(
                    _derived_id("protective_obligation", self.run_digest, protection.protection_id),
                    trigger.trigger_time_ns,
                    [],
                    resume_at=trigger.trigger_time_ns,
                )
            protection.obligation.triggers.append(trigger)
        obligation = protection.obligation
        # A busy order re-evaluates the protection when it resolves: its fill, or the wake event at its window end.
        if (
            obligation is not None
            and obligation.resume_at is not None
            and obligation.resume_at <= time_ns
            and not self._busy(time_ns)
        ):
            self._issue_attempt(protection, obligation, time_ns)

    # -- flatten children (schedule v6); inert without a declared flatten window --

    def _in_flatten_window(self, time_ns: int) -> bool:
        index = bisect.bisect_right(self.flatten_starts, time_ns) - 1
        return index >= 0 and time_ns < self.flatten_windows[index][1]

    def _flatten_step(self, time_ns: int) -> None:
        """At most one close-only flatten child: inside a flatten window, with a position, nothing in flight and no v1
        obligation outstanding (a v1 STOP or MAX_HOLD obligation keeps precedence), after any refusal's resume instant."""

        protection = self.protection
        if (
            self.position.quantity == 0
            or not self._in_flatten_window(time_ns)
            or self._busy(time_ns)
            or (protection is not None and protection.obligation is not None)
            or (self.child_resume_at is not None and time_ns < self.child_resume_at)
        ):
            return
        self._issue_child(time_ns)

    def _issue_child(self, time_ns: int) -> None:
        quantity = self.position.quantity
        long_position = quantity > 0
        index = bisect.bisect_right(self.flatten_starts, time_ns) - 1
        authority = self.flatten_windows[index][2]
        sequence = self.child_sequence
        self.child_sequence += 1
        record = HistoricalExecutionProtectiveChild(
            child_id=_derived_id("protective_child", self.run_digest, authority, sequence),
            flatten_authority_digest=authority,
            child_sequence=sequence,
            attempt_time_ns=time_ns,
            position_quantity=_amount(quantity, "position_quantity"),
            requested_quantity=_amount(abs(quantity), "requested_quantity"),
            action=HistoricalExecutionIntentAction.CLOSE_LONG
            if long_position
            else HistoricalExecutionIntentAction.CLOSE_SHORT,
            side=HistoricalExecutionSide.SELL if long_position else HistoricalExecutionSide.BUY,
            earliest_execution_time_ns=_wire_int(time_ns + self.latency, "earliest_execution_time_ns"),
            child_digest="",
        )
        sealed: HistoricalExecutionProtectiveChild = _sealed(record, "child_digest")  # type: ignore[assignment]
        self.ledgers.children.append(sealed)
        self.child_resume_at = None
        refused = self._protective_admission(time_ns)  # DEC-1: a close-only child needs a protective window
        if refused is not None:
            self._fill_record(sealed, outcome=HistoricalExecutionFillOutcome.REJECTED, reason=refused)
            self._resume_child_after_refusal(time_ns)
            return
        book, reason = self._select_protective_book(sealed)
        self.attempt_in_flight = True  # until its fill resolves, or, without a book before the end, to the end
        if book is None:
            self._unfilled(sealed, reason)
            self.ledgers.pending_child = sealed
            return
        index = self.fill_index
        self.fill_index += 1
        self.flatten_fills[index] = (_Child(sealed, abs(quantity)), book)
        heapq.heappush(self.events, (book.visibility, _PRIORITY_FILL, index))

    def _resume_child_after_refusal(self, time_ns: int) -> None:
        """A governed refusal recurs at the next instant a protective window and a flatten window are both in force,
        and never in this re-run without one."""

        start = self._next_child_instant(time_ns)
        if start is not None and start < self.end_ns:
            self.child_resume_at = start
            self._push_protective(start, _CURRENT_PROTECTION)
        else:
            self.child_resume_at = self.end_ns

    def _next_child_instant(self, time_ns: int) -> int | None:
        """The next instant a refused child may recur, or None (no refusal exists historically)."""

        return None

    def _flatten_fill_admission(self, time_ns: int) -> str | None:
        """Admission hook of a flatten child's fill: a refusal reason, or None (no flatten window exists historically)."""

        return None

    def _execute_child(self, child: _Child, book: _Book) -> None:
        reason = self._fill_core(
            child.record,
            child.requested,
            book,
            admission=lambda price, filled, visibility: (
                self._protective_fill_admission(visibility) or self._flatten_fill_admission(visibility)
            ),
            close_only=True,
        )
        self.attempt_in_flight = False
        if self.position.quantity == 0:  # the child closed the position (its protection is finalized)
            return
        # A refusal or a book rejection gates only the NEXT CHILD: a governed refusal recurs at the next window pair, a
        # book rejection at least 30 seconds later (§1.19 item 4). Neither instant is ever a v1 instant (_busy never reads
        # child_resume_at).
        if reason.startswith(_GOVERNED_REASON_PREFIX):
            self._resume_child_after_refusal(book.visibility)
        elif reason in _FLATTEN_BOOK_REJECTIONS:
            retry = _wire_int(book.visibility + _FLATTEN_RETRY_NS, "flatten_retry_time_ns")
            self.child_resume_at = retry
            self._push_protective(retry, _CURRENT_PROTECTION)
        # Whatever the outcome, the child's resolution frees the one in-flight slot, so every v1 rule of this instant runs
        # now, before any later child: a STOP or MAX_HOLD obligation that came due while the child was in flight is
        # attempted here under v1's own window and book rules; a remainder after a partial fill follows the same order.
        self._protective_step(book.visibility)

    def _issue_attempt(self, protection: _Protection, obligation: _Obligation, time_ns: int) -> None:
        quantity = self.position.quantity
        if quantity == 0 or _sign(quantity) != protection.sign:
            raise _EconomicFailure("protective_state_inconsistent")
        long_position = quantity > 0
        sequence = obligation.next_sequence
        obligation.next_sequence += 1
        record = HistoricalExecutionProtectiveAttempt(
            attempt_id=_derived_id("protective_attempt", self.run_digest, obligation.obligation_id, sequence),
            obligation_id=obligation.obligation_id,
            attempt_sequence=sequence,
            attempt_time_ns=time_ns,
            position_quantity=_amount(quantity, "position_quantity"),
            requested_quantity=_amount(abs(quantity), "requested_quantity"),
            action=HistoricalExecutionIntentAction.CLOSE_LONG
            if long_position
            else HistoricalExecutionIntentAction.CLOSE_SHORT,
            side=HistoricalExecutionSide.SELL if long_position else HistoricalExecutionSide.BUY,
            earliest_execution_time_ns=_wire_int(time_ns + self.latency, "earliest_execution_time_ns"),
            attempt_digest="",
        )
        sealed: HistoricalExecutionProtectiveAttempt = _sealed(record, "attempt_digest")  # type: ignore[assignment]
        self.ledgers.attempts.append(sealed)
        obligation.attempt_ids.append(sealed.attempt_id)
        obligation.resume_at = None
        refused = self._protective_admission(time_ns)
        if refused is not None:
            self._unmodelled(sealed, HistoricalExecutionFillOutcome.REJECTED, refused)
            self._resume_after_refusal(protection, obligation, time_ns)
            return
        self._order_submitted(sealed, abs(quantity))
        book, reason = self._select_protective_book(sealed)
        self.attempt_in_flight = True  # until its fill resolves, or, without a book before the end, to the end
        if book is None:
            self._unfilled(sealed, reason)
            self.ledgers.pending_attempt = sealed
            return
        index = self.fill_index
        self.fill_index += 1
        self.protective_fills[index] = (_Attempt(sealed, abs(quantity)), book)
        heapq.heappush(self.events, (book.visibility, _PRIORITY_FILL, index))

    def _resume_after_refusal(self, protection: _Protection, obligation: _Obligation, time_ns: int) -> None:
        start = self._next_protective_window_start(time_ns)
        if start is not None and start < self.end_ns:
            obligation.resume_at = start
            self._push_protective(start, protection.sequence)

    def _select_protective_book(
        self,
        attempt: HistoricalExecutionProtectiveAttempt
        | HistoricalExecutionProtectiveChild
        | HistoricalExecutionScheduleChild,
    ) -> tuple[_Book | None, str]:
        """The first eligible book of a standing close-only attempt or child: no decision-staleness expiry applies to
        it."""

        index = bisect.bisect_left(self.book_visibilities, attempt.earliest_execution_time_ns)
        while index < len(self.books):
            book = self.books[index]
            index += 1
            if book.record.event_time_ns <= attempt.attempt_time_ns:
                continue
            if book.visibility >= self.end_ns:
                return None, "execution_window_closed"
            return book, ""
        return None, "no_eligible_book_observation"

    def _execute_protective(self, attempt: _Attempt, book: _Book) -> None:
        reason = self._fill_core(
            attempt.record,
            attempt.requested,
            book,
            admission=lambda price, filled, visibility: self._protective_fill_admission(visibility),
            close_only=True,
        )
        self.attempt_in_flight = False
        protection = self.protection
        if protection is None:  # the attempt left the position FLAT and discharged its obligation
            return
        obligation = protection.obligation
        if obligation is None:
            raise _EconomicFailure("protective_state_inconsistent")
        if reason.startswith(_GOVERNED_REASON_PREFIX):
            self._resume_after_refusal(protection, obligation, book.visibility)
            return
        obligation.resume_at = book.visibility
        self._protective_step(book.visibility)

    def _close_protection(self, fill: HistoricalExecutionFill, time_ns: int) -> None:
        protection = self.protection
        if protection is None:
            raise _EconomicFailure("protective_state_inconsistent")
        if protection.obligation is not None:
            self._finalize_obligation(
                protection, protection.obligation, discharged_at=time_ns, fill_digest=fill.fill_digest
            )
        self._finalize_protection(protection, closed_at=time_ns, fill_digest=fill.fill_digest)
        self.protection = None

    def _finalize_obligation(
        self, protection: _Protection, obligation: _Obligation, *, discharged_at: int | None, fill_digest: str | None
    ) -> None:
        ended = self.end_ns if discharged_at is None else discharged_at
        record = HistoricalExecutionProtectiveObligation(
            obligation_id=obligation.obligation_id,
            protection_id=protection.protection_id,
            status=HistoricalExecutionProtectiveObligationStatus.OUTSTANDING
            if discharged_at is None
            else HistoricalExecutionProtectiveObligationStatus.DISCHARGED,
            triggers=tuple(obligation.triggers),
            created_at_ns=obligation.created_at,
            attempt_ids=tuple(obligation.attempt_ids),
            discharged_at_ns=discharged_at,
            discharging_fill_digest=fill_digest,
            outstanding_quantity=_amount(
                self.position.quantity if discharged_at is None else Fraction(0), "outstanding_quantity"
            ),
            breach_duration_ns=_wire_int(ended - obligation.created_at, "breach_duration_ns"),
            obligation_digest="",
        )
        self.ledgers.obligations.append(_sealed(record, "obligation_digest"))  # type: ignore[arg-type]

    def _finalize_protection(self, protection: _Protection, *, closed_at: int | None, fill_digest: str | None) -> None:
        reading, pm = protection.reading, self.pm
        if pm is None or reading.value is None:
            raise _EconomicFailure("protective_state_inconsistent")
        record = HistoricalExecutionExcursionProtection(
            protection_id=protection.protection_id,
            trade_id=protection.trade_id,
            opening_intent_id=protection.opening_intent_id,
            opening_fill_digest=protection.opening_fill_digest,
            direction="LONG" if protection.sign > 0 else "SHORT",
            opened_at_ns=protection.opened_at,
            basis_price=_amount(protection.basis, "basis_price"),
            atr_method_id=reading.method_id,
            atr_interval_ns=reading.interval_ns,
            atr_at_ns=reading.at_ns,
            atr_value=_amount(reading.value, "atr_value"),
            atr_run_bar_count=reading.run_bar_count,
            atr_latest_bar_close_ns=reading.latest_bar_close_ns,  # type: ignore[arg-type]
            atr_window_digest=reading.window_digest,  # type: ignore[arg-type]
            stop_atr_multiple=_amount(STOP_ATR_MULTIPLE, "stop_atr_multiple"),
            stop_tightening_method_id=pm.policy.stop_tightening_method_id,
            stop_levels=tuple(
                HistoricalExecutionStopLevel(
                    milestone, effective, _amount(distance, "stop_distance"), _amount(price, "stop_price")
                )
                for milestone, effective, distance, price in protection.levels
            ),
            max_hold_deadline_ns=protection.deadline,
            closed_at_ns=closed_at,
            closing_fill_digest=fill_digest,
            obligation_id=None if protection.obligation is None else protection.obligation.obligation_id,
            protection_digest="",
        )
        self.ledgers.protections.append(_sealed(record, "protection_digest"))  # type: ignore[arg-type]

    def _execute(self, intent: _Intent, book: _Book) -> None:
        self._fill_core(
            intent.record,
            intent.requested,
            book,
            admission=lambda price, filled, visibility: (
                self._position_management_fill_admission(intent, price, filled)
                or self._fill_admission(intent, visibility, price, filled)
            ),
            close_only=False,
        )

    def _fill_core(
        self,
        order: _Order,
        requested: Fraction,
        book: _Book,
        *,
        admission: Callable[[Fraction, Fraction, int], str | None],
        close_only: bool,
    ) -> str:
        """The one fill model of every order; the rejection reason, or "" when the order executed."""

        book = self._observed_book(book)
        record = order
        observed = {
            "book_record_digest": book.record.record_digest,
            "book_event_time_ns": book.record.event_time_ns,
            "execution_time_ns": book.visibility,
        }

        def reject(reason: str, **extra: object) -> str:
            self._fill_record(
                record, outcome=HistoricalExecutionFillOutcome.REJECTED, reason=reason, **observed, **extra
            )
            return reason

        refused = self._admission_before_the_model(record, book.visibility)
        if refused is not None:
            return reject(refused, cancelled_quantity=self._cancelled_without_the_model(record))
        if book.bid <= 0 or book.ask <= 0 or book.bid_quantity < 0 or book.ask_quantity < 0:
            return reject("book_invalid")
        prices = {
            "best_bid_price": _amount(book.bid, "best_bid_price"),
            "best_ask_price": _amount(book.ask, "best_ask_price"),
        }
        if book.ask <= book.bid:
            return reject("book_crossed", **prices)
        mid = (book.bid + book.ask) / 2
        spread_bps = (book.ask - book.bid) / mid * _BPS
        half_spread_bps = spread_bps / 2
        quoted = {
            **prices,
            "mid_price": _amount(mid, "mid_price"),
            "spread_bps": _amount(spread_bps, "spread_bps"),
            "half_spread_bps": _amount(half_spread_bps, "half_spread_bps"),
        }
        if spread_bps > self.max_spread:
            return reject("spread_exceeds_max", **quoted)
        depth = book.ask_quantity if record.side is HistoricalExecutionSide.BUY else book.bid_quantity
        quoted["side_visible_quantity"] = _amount(depth, "side_visible_quantity")
        if depth <= 0:
            return reject("insufficient_depth", **quoted)
        maximum, maximum_text = _quantity_on_grid(self.depth_cap * depth, "max_executable_quantity")
        quoted["max_executable_quantity"] = maximum_text
        filled, filled_text = _quantity_on_grid(min(requested, maximum), "filled_quantity")
        if filled <= 0:
            return reject("insufficient_depth", **quoted)
        participation = filled / depth * _HUNDRED
        impact = self.impact * participation
        effective = self._effective_slippage(max(self.floor, half_spread_bps + impact), book)
        quoted.update(
            participation_pct=_amount(participation, "participation_pct"),
            impact_bps=_amount(impact, "impact_bps"),
            effective_slippage_bps=_amount(effective, "effective_slippage_bps"),
        )
        signed = filled if record.side is HistoricalExecutionSide.BUY else -filled
        raw_price = mid * (1 + effective / _BPS) if signed > 0 else mid * (1 - effective / _BPS)
        if raw_price <= 0:
            return reject("fill_price_non_positive", **quoted)
        price, price_text = _price_on_grid(raw_price, "fill_price")
        if price <= 0:
            return reject("fill_price_non_positive", **quoted)
        refused = admission(price, filled, book.visibility)
        if refused is not None:
            return reject(refused, cancelled_quantity=self._cancelled_without_the_model(record), **quoted)
        transition = _preview_transition(self.position, signed, price)
        if close_only and transition.kind not in (
            HistoricalExecutionTransitionKind.REDUCE,
            HistoricalExecutionTransitionKind.CLOSE,
        ):
            raise _EconomicFailure("protective_fill_not_close_only")
        fee_amount = price * filled * self.fee_bps / _BPS
        if abs(transition.post.quantity) > abs(self.position.quantity):
            mark = self.marks.at(book.visibility, "fill")
            # information time excludes every settlement whose final rate is not visible at the fill (otherwise none)
            candidate_equity = self._equity(
                transition.post.unrealized(mark.price),
                realized=self.realized + transition.realized_gross,
                fees=self.fees + fee_amount,
            ) - self._unpublished_funding(book.visibility)
            notional = abs(transition.post.quantity) * mark.price
            if candidate_equity <= 0 or notional > self.max_leverage * candidate_equity:
                return reject("risk_limit_exceeded", **quoted)
            self.admitted_fill_risk = None  # only this fill's own admission measures it
            self.admitting_fill_ns = book.visibility
            refused = (
                self._exposure_fill_admission(notional, candidate_equity)
                or self._sizing_fill_admission(
                    record.side, book.record.record_digest, book.visibility, requested, notional, candidate_equity
                )
                or self._risk_fill_admission(
                    record, transition.post.quantity, price, mark.price, candidate_equity, book.visibility
                )
                or self._incubation_fill_admission(
                    record, transition.post.quantity, mark.price, candidate_equity, book.visibility
                )
                or self._kelly_fill_admission(record, candidate_equity)
            )
            if refused is not None:
                return reject(refused, **quoted)
        outcome = (
            HistoricalExecutionFillOutcome.FILLED
            if filled == requested
            else HistoricalExecutionFillOutcome.PARTIALLY_FILLED
        )
        fill = self._fill_record(
            record,
            outcome=outcome,
            reason="filled" if filled == requested else "visible_depth_cap_partial_remainder_cancelled",
            filled_quantity=filled_text,
            cancelled_quantity=_amount(requested - filled, "cancelled_quantity"),
            fill_ratio=_amount(filled / requested, "fill_ratio"),
            fill_price=price_text,
            fill_notional=_amount(price * filled, "fill_notional"),
            **observed,
            **quoted,
        )
        fee: HistoricalExecutionFeeCashflow = _sealed(  # type: ignore[assignment]
            HistoricalExecutionFeeCashflow(
                fee_id=_derived_id("fee", fill.fill_digest),
                fill_digest=fill.fill_digest,
                time_ns=book.visibility,
                taker_fee_bps=self.policy.taker_fee_bps,
                fill_notional=fill.fill_notional,  # type: ignore[arg-type]
                fee_amount=_amount(fee_amount, "fee_amount"),
                fee_digest="",
            ),
            "fee_digest",
        )
        self.ledgers.fees.append(fee)
        self._apply(fill, fee, transition, fee_amount, book.visibility)
        return ""

    def _apply(
        self,
        fill: HistoricalExecutionFill,
        fee: HistoricalExecutionFeeCashflow,
        transition: _Transition,
        fee_amount: Fraction,
        time_ns: int,
    ) -> None:
        record: HistoricalExecutionPositionTransition = _sealed(  # type: ignore[assignment]
            HistoricalExecutionPositionTransition(
                transition_id=_derived_id("transition", fill.fill_digest),
                fill_digest=fill.fill_digest,
                transition_kind=transition.kind,
                time_ns=time_ns,
                prior_quantity=_amount(transition.prior.quantity, "prior_quantity"),
                prior_average_entry_price=_optional_amount(transition.prior.average, "average_entry_price"),
                delta_quantity=_amount(transition.signed, "delta_quantity"),
                post_quantity=_amount(transition.post.quantity, "post_quantity"),
                post_average_entry_price=_optional_amount(transition.post.average, "average_entry_price"),
                closed_quantity=_amount(transition.closed_quantity, "closed_quantity"),
                realized_gross_pnl=_amount(transition.realized_gross, "realized_gross_pnl"),
                transition_digest="",
            ),
            "transition_digest",
        )
        self.ledgers.transitions.append(record)
        self.position = transition.post
        self.realized += transition.realized_gross
        self.fees += fee_amount
        _amount(self.realized, "cumulative_realized_gross_pnl")
        _amount(self.fees, "cumulative_fees")
        if transition.kind is HistoricalExecutionTransitionKind.OPEN:
            self.trade = _Trade(
                _derived_id("trade", self.run_digest, fill.fill_digest),
                "LONG" if transition.signed > 0 else "SHORT",
                time_ns,
                opening_risk=self.admitted_fill_risk,
            )
        self.admitted_fill_risk = None
        trade = self.trade
        if trade is None:
            raise _EconomicFailure("trade_state_inconsistent")
        if transition.kind in (HistoricalExecutionTransitionKind.OPEN, HistoricalExecutionTransitionKind.INCREASE):
            trade.entry_fills.append(fill.fill_digest)
        else:
            trade.exit_fills.append(fill.fill_digest)
        trade.fees.append(fee.fee_digest)
        trade.realized_gross += transition.realized_gross
        trade.total_fees += fee_amount
        trade.cash_flow += transition.cash_flow
        self.segments.append((time_ns, transition.post.quantity))
        self._valuation(HistoricalExecutionValuationKind.FILL, time_ns, fill.fill_digest)
        if transition.kind is HistoricalExecutionTransitionKind.CLOSE:
            self._close_trade(time_ns)
        if self.pm is not None:
            if transition.kind is HistoricalExecutionTransitionKind.OPEN:
                self._arm_protection(fill, transition, time_ns)
            elif transition.kind is HistoricalExecutionTransitionKind.CLOSE:
                self._close_protection(fill, time_ns)

    def _trade_record(
        self,
        trade: _Trade,
        status: HistoricalExecutionTradeStatus,
        end_time_ns: int | None,
        unrealized: str | None,
        terminal_valuation: str | None,
    ) -> HistoricalExecutionTrade:
        return _sealed(  # type: ignore[return-value]
            HistoricalExecutionTrade(
                trade_id=trade.trade_id,
                status=status,
                direction=trade.direction,
                start_time_ns=trade.start_time_ns,
                end_time_ns=end_time_ns,
                entry_fill_digests=tuple(trade.entry_fills),
                exit_fill_digests=tuple(trade.exit_fills),
                fee_digests=tuple(trade.fees),
                funding_cashflow_digests=tuple(trade.funding),
                realized_gross_pnl=_amount(trade.realized_gross, "trade_realized_gross_pnl"),
                total_fees=_amount(trade.total_fees, "trade_total_fees"),
                total_funding=_amount(trade.total_funding, "trade_total_funding"),
                realized_net_pnl=_amount(
                    trade.realized_gross - trade.total_fees + trade.total_funding, "trade_realized_net_pnl"
                ),
                unrealized_pnl=unrealized,
                terminal_valuation_digest=terminal_valuation,
                trade_digest="",
            ),
            "trade_digest",
        )

    def _close_trade(self, time_ns: int) -> None:
        trade = self.trade
        if trade is None:
            raise _EconomicFailure("trade_state_inconsistent")
        if trade.realized_gross != trade.cash_flow:
            raise _EconomicFailure("trade_cashflow_reconciliation_failed")
        self.ledgers.trades.append(
            self._trade_record(trade, HistoricalExecutionTradeStatus.CLOSED, time_ns, None, None)
        )
        self.trade_close_priorities.append(self.event_priority)
        self.trade_exact_values.append(
            HistoricalExecutionTradeExactValues(
                trade_id=trade.trade_id,
                realized_net_pnl=trade.realized_gross - trade.total_fees + trade.total_funding,
                opening_risk=trade.opening_risk,
                knowledge_ns=max(time_ns, trade.funding_known_ns),
            )
        )
        self.trade = None

    def _liability(self, record: HistoricalPitRecord, interval: int) -> int:
        """Governed settlement instant of one funding window: event time + approved interval, inside the wire domain."""

        return _wire_int(record.event_time_ns + interval, "funding_liability_time_ns")

    def _check_funding_cycle_finality(self, interval: int) -> None:
        """A FINAL funding rate is authoritative only once its own cycle closes at the liability instant.

        The authenticated funding requirement declares ``event_time`` as the window open and finality as
        ``funding_cycle_closed``. A record claiming finality before that instant is a predicted rate wearing final
        semantics: the frozen P1 trace could act on it before the cycle closed and this layer would then book exactly
        that rate as settled economics. Fail closed for the whole result.
        """

        for record in self.funding:
            liability = self._liability(record, interval)
            if record.finalized_at_ns is not None and record.finalized_at_ns < liability:
                raise _EconomicFailure("funding_finalized_before_cycle_close")

    def _check_funding_grid(self, interval: int) -> None:
        """The approved interval must separate consecutive settlements of the authenticated series."""

        for earlier, later in zip(self.funding, self.funding[1:], strict=False):
            if later.event_time_ns - earlier.event_time_ns != interval:
                raise _EconomicFailure("funding_interval_inconsistent")

    def _check_funding_coverage(self, interval: int, start_ns: int, end_ns: int) -> None:
        """Every governed grid liability inside every liable interval must be an actual settlement.

        Coverage is decided against the GOVERNED GRID anchored on the retained settlements, never against the
        retained rows alone, so an omitted LEADING settlement (a position already funding-liable before the first
        retained record's liability) fails exactly like an omitted interior or trailing one. Counting is arithmetic,
        so a tiny interval over a long evaluation window cannot turn the check into an unbounded scan.
        """

        liabilities = [self._liability(record, interval) for record in self.funding]
        segments = [(start_ns, Fraction(0)), *self.segments]
        for index, (segment_start, quantity) in enumerate(segments):
            if quantity == 0:
                continue
            segment_end = segments[index + 1][0] if index + 1 < len(segments) else end_ns
            low, high = segment_start + 1, min(segment_end, end_ns - 1)
            if high < low:
                continue
            if not liabilities:
                raise _EconomicFailure("funding_coverage_incomplete")
            expected = _grid_instant_count(liabilities[0], interval, low, high)
            settled = bisect.bisect_right(liabilities, high) - bisect.bisect_left(liabilities, low)
            if expected != settled:
                raise _EconomicFailure("funding_coverage_incomplete")

    def run_all(self) -> _Ledgers:
        run = self.run
        start_ns, end_ns = run.evaluation_start_ns, run.evaluation_end_ns
        interval = self.policy.funding_interval_ns
        self._check_funding_grid(interval)
        self._check_funding_cycle_finality(interval)
        events = self.events
        for index, record in enumerate(self.funding):
            liability = self._liability(record, interval)
            if start_ns <= liability < end_ns:
                events.append((liability, _PRIORITY_FUNDING, index))
        decisions = run.decisions
        for index, decision in enumerate(decisions):
            events.append((decision.decision_time_ns, _PRIORITY_DECISION, index))
        boundary = (start_ns // _UTC_DAY_NS + 1) * _UTC_DAY_NS
        while boundary < end_ns:
            events.append((boundary, _PRIORITY_DAY_BOUNDARY, 0))
            boundary += _UTC_DAY_NS
        events.append((end_ns, _PRIORITY_END, 0))
        heapq.heapify(events)
        pending: dict[int, tuple[_Intent, _Book]] = {}
        self._valuation(HistoricalExecutionValuationKind.INITIAL, start_ns, None)
        while events:
            time_ns, priority, index = heapq.heappop(events)
            self.event_priority = priority
            if priority == _PRIORITY_FUNDING:
                self._settle(self.funding[index], time_ns)
            elif priority == _PRIORITY_PROTECTIVE:
                self._protective_event(time_ns, index)
            elif priority == _PRIORITY_DECISION:
                intent = self._intent(decisions[index])  # derived only: no state changes before its admission
                self._decision_snapshot(decisions[index], time_ns, intent)
                if intent is None:
                    continue
                refused = self._position_management_admission(intent)
                if refused is None:
                    refused = self._intent_admission(intent)
                if refused is not None:
                    self._fill_record(intent.record, outcome=HistoricalExecutionFillOutcome.REJECTED, reason=refused)
                    continue
                self._order_submitted(intent.record, intent.requested)
                boundary_ns = decisions[index + 1].decision_time_ns if index + 1 < len(decisions) else end_ns
                book, reason = self._select_book(intent.record, boundary_ns)
                if book is None:
                    self._unfilled(intent.record, reason)
                    if self.pm is not None:  # the intent waits until its window ends: it defers protective attempts
                        resolution = min(intent.record.decision_time_ns + self.max_delay, boundary_ns)
                        self._order_window_closes(resolution)
                        self.decision_busy_until = resolution
                        self._push_protective(resolution, _CURRENT_PROTECTION)
                    continue
                pending[index] = (intent, book)
                self.decision_in_flight = True
                heapq.heappush(events, (book.visibility, _PRIORITY_FILL, index))
            elif priority == _PRIORITY_FILL:
                if index == _AFTER_FILLS:  # policy v3 only
                    self.after_fills.discard(time_ns)
                    self._protective_transition(time_ns, _AFTER_FILLS_TRANSITION)
                elif index in pending:
                    intent, book = pending.pop(index)
                    self.decision_in_flight = False
                    self._execute(intent, book)
                    self._protective_step(time_ns)
                elif index in self.flatten_fills:
                    child, book = self.flatten_fills.pop(index)
                    self._execute_child(child, book)
                elif index in self.schedule_fills:  # schedule v11 only
                    schedule_child, book = self.schedule_fills.pop(index)
                    self._execute_schedule_child(schedule_child, book)
                else:
                    attempt, book = self.protective_fills.pop(index)
                    self._execute_protective(attempt, book)
            elif priority == _PRIORITY_DAY_BOUNDARY:
                self._valuation(HistoricalExecutionValuationKind.UTC_DAY_BOUNDARY, time_ns, None)
            else:
                self._valuation(HistoricalExecutionValuationKind.EVALUATION_END, time_ns, None)
        if self.protection is not None:  # an excursion still open at the evaluation end, its obligation outstanding
            if self.protection.obligation is not None:
                self._finalize_obligation(
                    self.protection, self.protection.obligation, discharged_at=None, fill_digest=None
                )
            self._finalize_protection(self.protection, closed_at=None, fill_digest=None)
        self._check_funding_coverage(interval, start_ns, end_ns)
        end = self.ledgers.valuations[-1]
        open_trade_id = None
        if self.trade is not None:
            open_trade_id = self.trade.trade_id
            self.ledgers.trades.append(
                self._trade_record(
                    self.trade,
                    HistoricalExecutionTradeStatus.OPEN,
                    None,
                    end.unrealized_pnl,
                    end.valuation_digest,
                )
            )
        self.ledgers.terminal = HistoricalExecutionTerminalState(
            position_quantity=end.position_quantity,
            average_entry_price=end.average_entry_price,
            open_trade_id=open_trade_id,
            end_valuation_digest=end.valuation_digest,
            cumulative_realized_gross_pnl=end.cumulative_realized_gross_pnl,
            cumulative_fees=end.cumulative_fees,
            cumulative_funding=end.cumulative_funding,
            unrealized_pnl=end.unrealized_pnl,
            equity=end.equity,
        )
        return self.ledgers


# --- Stage-3 synthetic stress (STRESS_PIT_TRANSFORM_V1) -------------------------------------------------------------


def _integer_sqrt(value: int) -> int:
    """``floor(sqrt(value))`` of a non-negative integer by exact integer Newton iteration (no float)."""

    if value < 2:
        return value
    root = 1 << ((value.bit_length() + 1) // 2)
    while True:
        candidate = (root + value // root) // 2
        if candidate >= root:
            return root
        root = candidate


def _scaled_sqrt(value: Fraction) -> Fraction:
    """``sqrt(value)`` rendered once at scale 18 by exact integer square root, ROUND_HALF_EVEN with an exact tie."""

    radicand = value.numerator * _STRESS_SCALE_FACTOR * _STRESS_SCALE_FACTOR
    root = _integer_sqrt(radicand // value.denominator)
    left = 4 * radicand
    right = value.denominator * (2 * root + 1) ** 2
    if left > right or (left == right and root % 2 == 1):
        root += 1
    return Fraction(root, _STRESS_SCALE_FACTOR)


def _scaled_depth(value: Fraction, multiplier: Fraction) -> Fraction:
    quantized = historical_execution_quantize_quantity(value * multiplier)
    if quantized is None:
        raise _EconomicFailure("economic_value_out_of_representation:stress_depth")
    return quantized[0]


def historical_execution_close_only_exit_quote(  # noqa: PLR0911, PLR0913 - one fill model, every rejection named
    policy: HistoricalExecutionEconomicsPolicy,
    *,
    position_quantity: Fraction,
    best_bid_price: Fraction,
    best_ask_price: Fraction,
    best_bid_quantity: Fraction,
    best_ask_quantity: Fraction,
    depth_multiplier: Fraction,
) -> tuple[str, Fraction | None]:
    """The whole position as ONE close-only order under this engine's fill model (``_fill_core``) against one book.

    The book's visible quantities are first multiplied by ``depth_multiplier`` and truncated toward zero on the quantity
    grid, exactly as the LOW_LIQUIDITY stress transform does; the effective slippage is not multiplied. The order closes a
    LONG against the bids and a SHORT against the asks. The fill model's own gates apply unchanged (positive book, ask
    above bid, the governed maximum spread, positive visible depth, the fill-ratio cap ``min(|q|, cap x depth)``
    truncated, slippage ``max(floor, half_spread + coefficient x participation)``, the price grid and the taker fee).

    Returns ``("", exit cost)`` when the order fills the whole position, the exit cost being its slippage from the mid
    plus its taker fee as a fill record of that order would carry them (exact). Otherwise ``(reason, None)``: the fill
    model's rejection reason, or ``stressed_book_cannot_fill_the_whole_position`` for a partial fill. A flat position has
    nothing to exit (``("", 0)``). Pure, exact, no state.
    """

    if position_quantity == 0:
        return "", Fraction(0)
    if best_bid_price <= 0 or best_ask_price <= 0 or best_bid_quantity < 0 or best_ask_quantity < 0:
        return "book_invalid", None
    if best_ask_price <= best_bid_price:
        return "book_crossed", None
    mid = (best_bid_price + best_ask_price) / 2
    spread_bps = (best_ask_price - best_bid_price) / mid * _BPS
    if spread_bps > Fraction(policy.max_spread_bps):
        return "spread_exceeds_max", None
    selling = position_quantity > 0  # a LONG closes by selling against the bids, a SHORT by buying the asks
    visible = historical_execution_quantize_quantity(
        (best_bid_quantity if selling else best_ask_quantity) * depth_multiplier
    )
    if visible is None:
        return "economic_value_out_of_representation:stress_depth", None
    depth = visible[0]
    if depth <= 0:
        return "insufficient_depth", None
    requested = abs(position_quantity)
    maximum = historical_execution_quantize_quantity(Fraction(policy.visible_depth_cap_fraction) * depth)
    if maximum is None:
        return "economic_value_out_of_representation:max_executable_quantity", None
    filled_grid = historical_execution_quantize_quantity(min(requested, maximum[0]))
    if filled_grid is None:
        return "economic_value_out_of_representation:filled_quantity", None
    filled = filled_grid[0]
    if filled <= 0:
        return "insufficient_depth", None
    if filled != requested:
        return "stressed_book_cannot_fill_the_whole_position", None
    participation = filled / depth * _HUNDRED
    effective = max(
        Fraction(policy.slippage_floor_bps),
        spread_bps / 2 + Fraction(policy.impact_coefficient_bps_per_participation_pct) * participation,
    )
    raw_price = mid * (1 - effective / _BPS) if selling else mid * (1 + effective / _BPS)
    if raw_price <= 0:
        return "fill_price_non_positive", None
    quantized = historical_execution_quantize_price(raw_price)
    if quantized is None:
        return "economic_value_out_of_representation:fill_price", None
    price = quantized[0]
    if price <= 0:
        return "fill_price_non_positive", None
    fee = price * filled * Fraction(policy.taker_fee_bps) / _BPS
    slippage = filled * (mid - price) if selling else filled * (price - mid)
    return "", slippage + fee


def _mean(values: Sequence[Fraction]) -> Fraction:
    return sum(values, Fraction(0)) / len(values)


def historical_execution_kelly_fit(  # noqa: C901, PLR0912, PLR0915 - one linear reading of KD-1..KD-12
    known: Sequence[tuple[Fraction, Fraction | None]],
    *,
    unknown_count: int,
    rho: Fraction | None,
) -> HistoricalExecutionKellyFit:
    """RECORD A's Kelly reading of one candidate, exact (KD-1..KD-12, with the KD-9 of S1_KELLY_DA1_DECISION_V1).

    ``known`` are the KNOWN closed trades of the lineage in engine close order, oldest first, each ``(realized net PnL,
    FCD-01 opening-fill risk)`` with the risk None where unproven; ``unknown_count`` counts the closed trades not yet known;
    ``rho`` is the candidate's own FCD-01 stop-risk fraction (R-4 at a decision, R-5 at an exposure-increasing fill), None
    when unproven. ``R_j = net_j / risk_j`` needs a proven positive risk (KD-0, KD-10a). The components:

    * the solvency domain on every known outcome (PRDV4 §1.21, A1.3, KD-10b): ``1 + rho * R_j <= 0`` is FAIL
      (``KELLY_LOG_DOMAIN_RUIN``) from the first known trade, whatever else is undefined;
    * while a closed trade is not yet known, the windows are undefined (``KELLY_TRADE_COUNT_UNPROVEN``);
    * KD-1/KD-2/KD-3: the KD-1 window is the latest ``min(n, 100)`` known trades; a trade is a win, a loss or a zero by
      the sign of its net PnL (A1.3); without a win and a loss it is ``KELLY_RATIO_UNDEFINED``, and every window R_j must
      be proven (``KELLY_OUTCOME_UNPROVEN``);
    * KD-4/KD-5/KD-6: ``p`` is the normalized EWMA ``sum_wins w_j / sum_all w_j`` with ``w_j = (19/20)^j``, j = 0 the
      newest (zeros count in the denominator, never in b); ``b = mean_wins(R) / mean_losses(|R|)``, unweighted;
      ``f* = (p*b - q)/b``, and ``f* <= 0`` is FAIL (``KELLY_NON_POSITIVE``);
    * KD-7/KD-8/KD-9: below 100 trades ``f = f*/4`` and ``f_cap = min(f, 0.04)``; at 100 the bootstrap is undecided
      (``KELLY_BOOTSTRAP_UNDECIDED``); the fit ``rho * max(1, Lbar) <= f_cap`` with ``Lbar = mean_losses(|R_j|)`` of the
      KD-1 window holds at equality and fails above it (``KELLY_FIT_EXCEEDED``);
    * KD-10a/c: on the G window, the latest ``min(n, 60)`` known trades, with every R_j proven and every term positive
      and at least two of them, ``prod(1 + rho * R_j) > 1`` is required, decided by one exact integer comparison
      (``KELLY_LOG_UTILITY_NON_POSITIVE`` otherwise); KD-10d's ``rho*mu - rho^2*s2/2`` is a diagnostic only.

    A missing ``rho`` is ``KELLY_RISK_FRACTION_UNPROVEN``. FAIL when any defined component fails, BLOCKED when any is
    undefined, PASS otherwise. No coverage: an incubation record would be read by its caller. Pure, exact, no state.
    """

    if type(unknown_count) is not int or unknown_count < 0:
        raise _fail("kelly_unknown_count_invalid")
    if rho is not None and type(rho) is not Fraction:
        raise _fail("kelly_rho_malformed")
    trades = tuple(known)
    for item in trades:
        if (
            type(item) is not tuple
            or len(item) != 2  # noqa: PLR2004 - (net, risk)
            or type(item[0]) is not Fraction
            or (item[1] is not None and type(item[1]) is not Fraction)
        ):
            raise _fail("kelly_known_trade_malformed")
    outcomes = tuple(net / risk if risk is not None and risk > 0 else None for net, risk in trades)
    failures: set[str] = set()
    blocks: set[str] = set()
    if rho is None:
        blocks.add("KELLY_RISK_FRACTION_UNPROVEN")
    else:
        if any(value is not None and 1 + rho * value <= 0 for value in outcomes):
            failures.add("KELLY_LOG_DOMAIN_RUIN")
        if any(value is None for value in outcomes):
            blocks.add("KELLY_OUTCOME_UNPROVEN")
    count = len(trades)
    window_count = min(count, HISTORICAL_EXECUTION_KELLY_WINDOW)
    g_count = min(count, HISTORICAL_EXECUTION_KELLY_G_WINDOW)
    window = trades[count - window_count :]
    window_outcomes = outcomes[count - window_count :]
    wins = sum(1 for net, _ in window if net > 0)
    losses = sum(1 for net, _ in window if net < 0)
    zeros = window_count - wins - losses
    p = mean_win = mean_loss = b = f_star = f = f_cap = fit_value = diagnostic = None
    terms: tuple[Fraction, ...] = ()
    product: bool | None = None
    if unknown_count:
        blocks.add("KELLY_TRADE_COUNT_UNPROVEN")
    else:
        if wins == 0 or losses == 0:
            blocks.add("KELLY_RATIO_UNDEFINED")
        elif any(value is None for value in window_outcomes):
            blocks.add("KELLY_OUTCOME_UNPROVEN")
        else:
            decay = HISTORICAL_EXECUTION_KELLY_DECAY
            # w_j scaled by den^(n_w - 1) to exact integers; j = 0 is the newest trade (the last of the window)
            weights = [decay.numerator**j * decay.denominator ** (window_count - 1 - j) for j in range(window_count)]
            newest_first = list(reversed(window))
            p = Fraction(sum(w for w, (net, _) in zip(weights, newest_first, strict=True) if net > 0), sum(weights))
            mean_win = _mean([value for (net, _), value in zip(window, window_outcomes, strict=True) if net > 0])  # type: ignore[misc]
            mean_loss = _mean([-value for (net, _), value in zip(window, window_outcomes, strict=True) if net < 0])  # type: ignore[operator]
            b = mean_win / mean_loss
            f_star = (p * b - (1 - p)) / b
            if f_star <= 0:
                failures.add("KELLY_NON_POSITIVE")
            elif window_count >= HISTORICAL_EXECUTION_KELLY_WINDOW:
                blocks.add("KELLY_BOOTSTRAP_UNDECIDED")
            else:
                f = f_star * HISTORICAL_EXECUTION_KELLY_FRACTION
                f_cap = min(f, HISTORICAL_EXECUTION_KELLY_CAP)
                if rho is not None:
                    fit_value = rho * max(Fraction(1), mean_loss)
                    if fit_value > f_cap:
                        failures.add("KELLY_FIT_EXCEEDED")
        g_outcomes = outcomes[count - g_count :]
        if rho is not None and g_count and all(value is not None for value in g_outcomes):
            terms = tuple(1 + rho * value for value in g_outcomes)  # type: ignore[operator]
            if g_count >= 2 and all(term > 0 for term in terms):  # noqa: PLR2004 - KD-10c needs two trades
                numerator = denominator = 1
                for term in terms:  # the exact product as one integer comparison; never formed or rendered
                    numerator *= term.numerator
                    denominator *= term.denominator
                product = numerator > denominator
                if not product:
                    failures.add("KELLY_LOG_UTILITY_NON_POSITIVE")
                mu = _mean(g_outcomes)  # type: ignore[arg-type]
                spread = sum(((value - mu) ** 2 for value in g_outcomes), Fraction(0)) / (g_count - 1)  # type: ignore[operator]
                diagnostic = rho * mu - rho * rho * spread / 2
    ordered_failures = tuple(item for item in HISTORICAL_EXECUTION_KELLY_FAILURES if item in failures)
    ordered_blocks = tuple(item for item in HISTORICAL_EXECUTION_KELLY_BLOCKS if item in blocks)
    if ordered_failures:
        status, reason = HistoricalExecutionKellyStatus.FAIL, ordered_failures[0]
    elif ordered_blocks:
        status, reason = HistoricalExecutionKellyStatus.BLOCKED, ordered_blocks[0]
    else:
        status, reason = HistoricalExecutionKellyStatus.PASS, "KELLY_FIT_PROVEN"
    return HistoricalExecutionKellyFit(
        status=status,
        reason=reason,
        failures=ordered_failures,
        blocks=ordered_blocks,
        known_count=count,
        unknown_count=unknown_count,
        window_count=window_count,
        g_count=g_count,
        wins=wins,
        losses=losses,
        zeros=zeros,
        outcomes=outcomes,
        p=p,
        mean_win=mean_win,
        mean_loss=mean_loss,
        b=b,
        f_star=f_star,
        f=f,
        f_cap=f_cap,
        fit_value=fit_value,
        terms=terms,
        product_exceeds_one=product,
        diagnostic=diagnostic,
    )


class _ShockedMarks:
    """The mark observations of a FLASH_CRASH run: the authenticated cursor, gapped inside the shock window."""

    def __init__(self, inner: _MarkCursor, start: int, end: int, factor: Fraction) -> None:
        self._inner, self._start, self._end, self._factor = inner, start, end, factor

    def at(self, time_ns: int, purpose: str) -> _Mark:
        mark = self._inner.at(time_ns, purpose)
        if self._start <= time_ns < self._end:
            return _Mark(mark.visibility, mark.record, mark.price * self._factor)
        return mark


class _StressSimulation(_Simulation):
    """The historical simulation over one declared synthetic transformation of its authenticated observations."""

    def __init__(
        self,
        *,
        scenario: HistoricalExecutionStressScenario,
        anchor: Fraction | None,
        shock_time_ns: int | None,
        shock_factor: Fraction,
        **arguments: object,
    ) -> None:
        # The scenario is declared before the base construction, whose hooks below read it.
        kind = scenario.scenario_kind
        self.kind = kind
        self.anchor = anchor if anchor is not None and anchor > 0 else None
        self.slippage_multiplier = Fraction(scenario.slippage_multiplier)
        self.depth_multiplier = Fraction(scenario.depth_multiplier)
        self.maintenance_fraction = Fraction(scenario.maintenance_margin_fraction)
        self.shock_start = shock_time_ns
        self.shock_end = None if shock_time_ns is None else shock_time_ns + scenario.recovery_ns
        self.first_breach_ns: int | None = None
        self.shock_factor = shock_factor
        super().__init__(**arguments)  # type: ignore[arg-type]
        if kind is HistoricalExecutionStressScenarioKind.HIGH_VOLATILITY and self.anchor is None:
            raise _EconomicFailure("stress_anchor_mark_unavailable")

    def _transformed_marks(self, marks: _MarkCursor) -> _MarkCursor:
        if self.kind is HistoricalExecutionStressScenarioKind.HIGH_VOLATILITY:
            anchor = self.anchor
            if anchor is None:  # refused right after the base construction
                return marks
            return _MarkCursor(
                [
                    _Mark(mark.visibility, mark.record, mark.price * _scaled_sqrt(mark.price / anchor))
                    if mark.price > 0
                    else mark
                    for mark in marks._marks
                ],
                self.policy.max_mark_staleness_ns,
            )
        if self.kind is HistoricalExecutionStressScenarioKind.FLASH_CRASH and self.shock_start is not None:
            return _ShockedMarks(marks, self.shock_start, self.shock_end, self.shock_factor)  # type: ignore[return-value,arg-type]
        return marks

    def _transformed_books(self, books: list[_Book]) -> list[_Book]:
        if self.kind is HistoricalExecutionStressScenarioKind.HIGH_VOLATILITY:
            anchor = self.anchor
            if anchor is None:  # refused right after the base construction
                return books
            transformed = []
            for book in books:
                if book.bid <= 0 or book.ask <= 0:
                    transformed.append(book)
                    continue
                factor = _scaled_sqrt((book.bid + book.ask) / 2 / anchor)
                transformed.append(
                    _Book(
                        book.visibility,
                        book.record,
                        book.bid * factor,
                        book.ask * factor,
                        book.bid_quantity,
                        book.ask_quantity,
                    )
                )
            return transformed
        if self.kind is HistoricalExecutionStressScenarioKind.LOW_LIQUIDITY:
            return [
                _Book(
                    book.visibility,
                    book.record,
                    book.bid,
                    book.ask,
                    _scaled_depth(book.bid_quantity, self.depth_multiplier),
                    _scaled_depth(book.ask_quantity, self.depth_multiplier),
                )
                if book.bid_quantity >= 0 and book.ask_quantity >= 0
                else book
                for book in books
            ]
        return books

    def _in_shock(self, time_ns: int) -> bool:
        return self.shock_start is not None and self.shock_start <= time_ns < self.shock_end  # type: ignore[operator]

    def _effective_slippage(self, effective: Fraction, book: _Book) -> Fraction:
        if self.kind is HistoricalExecutionStressScenarioKind.FLASH_CRASH and not self._in_shock(book.visibility):
            return effective
        return effective * self.slippage_multiplier

    def _observed_book(self, book: _Book) -> _Book:
        if not self._in_shock(book.visibility) or book.bid_quantity < 0 or book.ask_quantity < 0:
            return book
        return _Book(
            book.visibility,
            book.record,
            book.bid * self.shock_factor,
            book.ask * self.shock_factor,
            _scaled_depth(book.bid_quantity, self.depth_multiplier),
            _scaled_depth(book.ask_quantity, self.depth_multiplier),
        )

    def _valuation(self, kind: HistoricalExecutionValuationKind, time_ns: int, trigger: str | None) -> None:
        super()._valuation(kind, time_ns, trigger)
        if self.position.quantity == 0 or not self._in_shock(time_ns):
            return
        mark = self.marks.at(time_ns, "stress_maintenance")
        equity = self._equity(self.position.unrealized(mark.price))
        if (
            equity < self.maintenance_fraction * abs(self.position.quantity) * mark.price
            and self.first_breach_ns is None
        ):
            self.first_breach_ns = time_ns


def canonical_historical_execution_stress_scenario(value: object) -> HistoricalExecutionStressScenario:
    """Validate one declared stress scenario exactly (kind, canonical decimals, neutral unused fields); raise otherwise."""

    if type(value) is not HistoricalExecutionStressScenario:
        raise _fail("stress_scenario_malformed")
    kind = value.scenario_kind
    if type(kind) is not HistoricalExecutionStressScenarioKind:
        raise _fail("stress_scenario_malformed:scenario_kind")
    names = (
        "return_multiplier",
        "slippage_multiplier",
        "depth_multiplier",
        "gap_fraction",
        "maintenance_margin_fraction",
    )
    for name in names:
        if not historical_execution_decimal_is_canonical(getattr(value, name)):
            raise _fail(f"stress_scenario_malformed:{name}")
    if not historical_execution_wire_int_is_valid(value.recovery_ns, minimum=0):
        raise _fail("stress_scenario_malformed:recovery_ns")
    returns, slippage, depth, gap, maintenance = (Fraction(getattr(value, name)) for name in names)
    high_volatility = kind is HistoricalExecutionStressScenarioKind.HIGH_VOLATILITY
    flash = kind is HistoricalExecutionStressScenarioKind.FLASH_CRASH
    checks = (
        ("return_multiplier", returns == (_HIGH_VOLATILITY_RETURN_MULTIPLIER if high_volatility else 1)),
        ("slippage_multiplier", slippage >= 1),
        ("depth_multiplier", 0 < depth <= 1 and (depth == 1 or not high_volatility)),
        ("gap_fraction", 0 < gap < 1 if flash else gap == 0),
        ("recovery_ns", value.recovery_ns > 0 if flash else value.recovery_ns == 0),
        ("maintenance_margin_fraction", 0 < maintenance < 1 if flash else maintenance == 0),
    )
    for name, holds in checks:
        if not holds:
            raise _fail(f"stress_scenario_invalid:{name}")
    return value


def historical_execution_stress_scenario_digest(scenario: HistoricalExecutionStressScenario) -> str:
    """The canonical digest of one validated stress scenario."""

    return edge_sha256_text(edge_canonical_json(_to_payload(canonical_historical_execution_stress_scenario(scenario))))


def _stress_anchor(
    dataset: HistoricalPitDataset,
    run: HistoricalDecisionRun,
    mark_series: str,
    policy: HistoricalExecutionEconomicsPolicy,
) -> Fraction | None:
    """The latest mark visible at the evaluation start (by event time, then sequence) within the staleness bound."""

    start = run.evaluation_start_ns
    best: HistoricalPitRecord | None = None
    for record in dataset.records:
        visible = (
            _visibility(record) if record.series_id == mark_series and record.instrument == run.instrument else None
        )
        if visible is None or visible > start:
            continue
        if best is None or (record.event_time_ns, record.sequence_id) > (best.event_time_ns, best.sequence_id):
            best = record
    if best is None or start - best.event_time_ns > policy.max_mark_staleness_ns:
        return None
    price = _value(best, policy.mark_value_name)
    return price if price > 0 else None


def _shock(result: HistoricalExecutionEconomicsResult) -> tuple[int | None, int]:
    """``(tau, position sign)``: the earliest UTC day boundary of maximal gross leverage, or ``(None, 0)`` when flat."""

    best: tuple[Fraction, int] | None = None
    sign = 0
    for valuation in result.valuations:
        if valuation.valuation_kind is not HistoricalExecutionValuationKind.UTC_DAY_BOUNDARY:
            continue
        quantity = Fraction(valuation.position_quantity)
        if quantity == 0:
            continue
        equity = Fraction(valuation.equity)
        if valuation.mark_price is None or equity <= 0:
            raise _EconomicFailure("stress_baseline_exposure_unvaluable")
        leverage = abs(quantity) * Fraction(valuation.mark_price) / equity
        if best is None or leverage > best[0]:
            best, sign = (leverage, valuation.time_ns), _sign(quantity)
    return (None, 0) if best is None else (best[1], sign)


def _stress_outcome(
    result: HistoricalExecutionEconomicsResult,
    scenario: HistoricalExecutionStressScenario,
    *,
    simulated: bool,
    anchor: Fraction | None,
    shock_time_ns: int | None,
    shock_sign: int,
    ledgers: _Ledgers,
    first_breach_ns: int | None,
    reasons: Sequence[str],
) -> HistoricalExecutionStressOutcome:
    kinds = (
        HistoricalExecutionValuationKind.INITIAL,
        HistoricalExecutionValuationKind.UTC_DAY_BOUNDARY,
        HistoricalExecutionValuationKind.EVALUATION_END,
    )
    endpoints = tuple(item.equity for item in ledgers.valuations if item.valuation_kind in kinds) if simulated else ()
    direction = {1: "PRICE_DOWN_AGAINST_LONG", -1: "PRICE_UP_AGAINST_SHORT"}.get(shock_sign, "NONE")
    seed = HistoricalExecutionStressOutcome(
        schema_version=_STRESS_SCHEMA_VERSION,
        stress_method_id=_STRESS_METHOD_ID,
        scenario=scenario,
        scenario_digest=historical_execution_stress_scenario_digest(scenario),
        baseline_result_id=result.result_id,
        baseline_result_digest=result.result_digest,
        evaluation_start_ns=result.evaluation_start_ns,
        evaluation_end_ns=result.evaluation_end_ns,
        simulated=simulated,
        anchor_mark_price=None if anchor is None else historical_execution_render_amount(anchor),
        shock_time_ns=shock_time_ns,
        shock_direction=direction,
        maintenance_breached=first_breach_ns is not None,
        first_breach_time_ns=first_breach_ns,
        closed_trade_count=sum(1 for item in ledgers.trades if item.status is HistoricalExecutionTradeStatus.CLOSED),
        rejected_fill_count=sum(1 for item in ledgers.fills if item.outcome is HistoricalExecutionFillOutcome.REJECTED),
        daily_endpoint_equities=endpoints,
        daily_endpoint_digest=edge_sha256_text(edge_canonical_json(list(endpoints))),
        reason_codes=_sorted_unique(reasons),
        outcome_digest="",
    )
    return replace(seed, outcome_digest=edge_payload_digest(_to_payload(seed), _STRESS_DIGEST_FIELD))


def simulate_historical_execution_stress(
    result: HistoricalExecutionEconomicsResult,
    *,
    expected_result_digest: str,
    scenario: HistoricalExecutionStressScenario,
) -> HistoricalExecutionStressOutcome:
    """Re-run this engine over one declared synthetic transformation of an authenticated READY + PASS result.

    The result is re-proven through ``verify_historical_execution_economics`` against the caller's anchor; its run,
    policy, approval, dataset and frozen decision trace are re-derived from its own bindings, never supplied. A
    malformed scenario or a non-authentic, non-computed result raises ``HistoricalExecutionEconomicsError``. A stressed
    run that cannot be computed (no anchor mark, an unrepresentable or stale value) is ``simulated=False`` with its
    reason; nothing is fabricated. Deterministic and pure.
    """

    scenario = canonical_historical_execution_stress_scenario(scenario)
    if type(result) is not HistoricalExecutionEconomicsResult:
        raise _fail("stress_baseline_malformed")
    verification = verify_historical_execution_economics(result)
    if not verification.intact or verification.recomputed_digest != expected_result_digest:
        raise _fail("stress_baseline_not_authentic")
    if result.schema_version != _SCHEMA_VERSION:
        raise _fail("stress_position_management_unsupported")
    if (
        result.status is not EdgeEvidenceStatus.READY
        or result.gate_verdict is not EdgeGateVerdict.PASS
        or result.simulated_economics_computed is not True
    ):
        raise _fail("stress_baseline_not_computed")
    codes, run = _run_authority(result.run_binding, correlation_id=result.correlation_id)
    policy_codes, policy = _policy_authority(result.policy_binding)
    context = None if run is None else _run_context(run)[1]
    unit_size = None if run is None else _unit_size(run)
    max_leverage = None if context is None else _max_leverage(context.spec)[0]
    if (
        codes
        or policy_codes
        or run is None
        or policy is None
        or context is None
        or unit_size is None
        or max_leverage is None
    ):
        raise _fail("stress_baseline_authority_unavailable")
    kind = scenario.scenario_kind
    anchor: Fraction | None = None
    shock_time_ns: int | None = None
    shock_sign = 0
    try:
        if kind is HistoricalExecutionStressScenarioKind.HIGH_VOLATILITY:
            anchor = _stress_anchor(context.dataset, run, result.mark_series_id, policy)
            if anchor is None:
                raise _EconomicFailure("stress_anchor_mark_unavailable")
        if kind is HistoricalExecutionStressScenarioKind.FLASH_CRASH:
            shock_time_ns, shock_sign = _shock(result)
        gap = Fraction(scenario.gap_fraction)
        simulation = _StressSimulation(
            scenario=scenario,
            anchor=anchor,
            shock_time_ns=shock_time_ns,
            shock_factor=1 - gap if shock_sign > 0 else 1 + gap,
            run=run,
            run_digest=result.run_digest,
            dataset=context.dataset,
            policy=policy,
            unit_size=unit_size,
            max_leverage=max_leverage,
            mark_series=result.mark_series_id,
            book_series=result.order_book_series_id,
        )
        ledgers = simulation.run_all()
    except _EconomicFailure as failure:
        return _stress_outcome(
            result,
            scenario,
            simulated=False,
            anchor=anchor,
            shock_time_ns=shock_time_ns,
            shock_sign=shock_sign,
            ledgers=_Ledgers(),
            first_breach_ns=None,
            reasons=(_reason(failure.code),),
        )
    return _stress_outcome(
        result,
        scenario,
        simulated=True,
        anchor=anchor,
        shock_time_ns=shock_time_ns,
        shock_sign=shock_sign,
        ledgers=ledgers,
        first_breach_ns=simulation.first_breach_ns,
        reasons=(),
    )


def historical_execution_stress_outcome_to_dict(outcome: HistoricalExecutionStressOutcome) -> dict[str, object]:
    """Canonical JSON-ready mapping of a stress outcome, including its self-digest."""

    return _to_payload(outcome)


def historical_execution_stress_outcome_digest(outcome: HistoricalExecutionStressOutcome) -> str:
    """Recompute the canonical stress outcome digest, excluding only ``outcome_digest``."""

    return edge_payload_digest(_to_payload(outcome), _STRESS_DIGEST_FIELD)


# --- governed paper admission (GOVERNED_PAPER_ADMISSION_HOOKS_V1) -----------------------------------------------------

HISTORICAL_EXECUTION_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v2"
_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_ADMISSION_SCHEDULE_SCHEMA_VERSION
# Schedule v3 and outcome v3: the governed re-run of a position-managed (v2) baseline (PROTECTIVE_POSITION_LIFECYCLE_V1).
HISTORICAL_EXECUTION_PROTECTIVE_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v3"
_PROTECTIVE_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_PROTECTIVE_ADMISSION_SCHEDULE_SCHEMA_VERSION
HISTORICAL_EXECUTION_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION = "historical-execution-governed-paper-outcome.v2"
_GOVERNED_SCHEMA_VERSION = HISTORICAL_EXECUTION_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
HISTORICAL_EXECUTION_PROTECTIVE_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION = "historical-execution-governed-paper-outcome.v3"
_PROTECTIVE_GOVERNED_SCHEMA_VERSION = HISTORICAL_EXECUTION_PROTECTIVE_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
# Schedule v4: the v3 schedule re-run on information time (S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1, module docstring).
HISTORICAL_EXECUTION_INFORMATION_TIME_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v4"
_INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_INFORMATION_TIME_ADMISSION_SCHEDULE_SCHEMA_VERSION
# Schedule v5: the v4 schedule with the declared fill-time sizing bounds (S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1).
HISTORICAL_EXECUTION_SIZING_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v5"
_SIZING_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_SIZING_ADMISSION_SCHEDULE_SCHEMA_VERSION
# Schedule v6 and outcome v4: the v5 schedule with the declared exposure halt and flatten windows
# (S1_PROTECTIVE_OBLIGATION_LEDGER_V2_ENGINE_CONSTRUCTION_V1, module docstring).
HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v6"
_PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_ADMISSION_SCHEDULE_SCHEMA_VERSION
HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION = (
    "historical-execution-governed-paper-outcome.v4"
)
_PROTECTIVE_LEDGER_GOVERNED_SCHEMA_VERSION = (
    HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
)
# Schedule v7: the v6 schedule with the declared fill-time CVaR bounds and the FCD-01 stop-risk bound
# (S1_NATIVE_RISK_MEASUREMENT_CONSTRUCTION_V1, module docstring); its re-run's outcome is v4, like schedule v6's.
HISTORICAL_EXECUTION_RISK_MEASUREMENT_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v7"
_RISK_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_RISK_MEASUREMENT_ADMISSION_SCHEDULE_SCHEMA_VERSION
# Schedule v8: the v7 schedule with RECORD A's Kelly fit at every exposure-increasing fill
# (S1_KELLY_DEFINED_READING_CONSTRUCTION_V1, module docstring); it declares no new field and its re-run's outcome is v4.
HISTORICAL_EXECUTION_KELLY_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v8"
_KELLY_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_KELLY_ADMISSION_SCHEDULE_SCHEMA_VERSION
# Schedule v9: the v8 schedule with the declared incubation decisions, fill windows and U5 coverage
# (S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1, module docstring); its re-run's outcome is v4.
HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v9"
_INCUBATION_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION
# Schedule v11 and outcome v6: the v9 schedule with the protective plan, for a baseline under policy v3 and no other
# (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1, module docstring).
HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v11"
_PLAN_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION
HISTORICAL_EXECUTION_PROTECTIVE_PLAN_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION = (
    "historical-execution-governed-paper-outcome.v6"
)
_PLAN_GOVERNED_SCHEMA_VERSION = HISTORICAL_EXECUTION_PROTECTIVE_PLAN_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
# Schedule v12: the v11 schedule whose re-run also records the own-history facts of its derivation
# (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1, module docstring); it declares no new field and its re-run's outcome is v6.
HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION = "historical-execution-admission-schedule.v12"
_OWN_HISTORY_SCHEDULE_SCHEMA_VERSION = HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION
# The schedules carrying the protective plan: schedule v11 and, on top of it, v12.
HISTORICAL_EXECUTION_PROTECTIVE_PLAN_SCHEDULE_SCHEMA_VERSIONS = (
    _PLAN_SCHEDULE_SCHEMA_VERSION,
    _OWN_HISTORY_SCHEDULE_SCHEMA_VERSION,
)
_PLAN_SCHEDULES = HISTORICAL_EXECUTION_PROTECTIVE_PLAN_SCHEDULE_SCHEMA_VERSIONS
# The schedules carrying the declared incubation fields: schedule v9 and, on top of it, v11 and v12.
HISTORICAL_EXECUTION_INCUBATION_SCHEDULE_SCHEMA_VERSIONS = (_INCUBATION_SCHEDULE_SCHEMA_VERSION, *_PLAN_SCHEDULES)
_INCUBATION_SCHEDULES = HISTORICAL_EXECUTION_INCUBATION_SCHEDULE_SCHEMA_VERSIONS
# The schedules evaluating RECORD A's Kelly fit at a fill: schedule v8 and, on top of it, v9, v11 and v12.
HISTORICAL_EXECUTION_KELLY_FIT_SCHEDULE_SCHEMA_VERSIONS = (_KELLY_SCHEDULE_SCHEMA_VERSION, *_INCUBATION_SCHEDULES)
_KELLY_FIT_SCHEDULES = HISTORICAL_EXECUTION_KELLY_FIT_SCHEDULE_SCHEMA_VERSIONS
_INFORMATION_TIME_SCHEDULES = (
    _INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION,
    _SIZING_SCHEDULE_SCHEMA_VERSION,
    _PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION,
    _RISK_SCHEDULE_SCHEMA_VERSION,
    _KELLY_SCHEDULE_SCHEMA_VERSION,
    *_INCUBATION_SCHEDULES,
)
# The schedules carrying the declared fill-time sizing bounds: schedule v5 and, on top of it, schedules v6 to v9, v11 and
# v12.
HISTORICAL_EXECUTION_SIZING_BOUND_SCHEDULE_SCHEMA_VERSIONS = (
    _SIZING_SCHEDULE_SCHEMA_VERSION,
    _PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION,
    _RISK_SCHEDULE_SCHEMA_VERSION,
    _KELLY_SCHEDULE_SCHEMA_VERSION,
    *_INCUBATION_SCHEDULES,
)
_SIZING_BOUND_SCHEDULES = HISTORICAL_EXECUTION_SIZING_BOUND_SCHEDULE_SCHEMA_VERSIONS
# The schedules carrying the declared protective-ledger bounds (exposure halt, flatten windows): schedule v6 to v9, v11 and
# v12.
HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSIONS = (
    _PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION,
    _RISK_SCHEDULE_SCHEMA_VERSION,
    _KELLY_SCHEDULE_SCHEMA_VERSION,
    *_INCUBATION_SCHEDULES,
)
_PROTECTIVE_LEDGER_SCHEDULES = HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSIONS
# The schedules carrying the declared CVaR bounds and the FCD-01 R-5 stop-risk bound: schedule v7 and, on top of it, v8,
# v9, v11 and v12.
HISTORICAL_EXECUTION_RISK_BOUND_SCHEDULE_SCHEMA_VERSIONS = (
    _RISK_SCHEDULE_SCHEMA_VERSION,
    _KELLY_SCHEDULE_SCHEMA_VERSION,
    *_INCUBATION_SCHEDULES,
)
_RISK_BOUND_SCHEDULES = HISTORICAL_EXECUTION_RISK_BOUND_SCHEDULE_SCHEMA_VERSIONS
# Decision packet r1 item 1.6 (W_INC): an incubation-basis fill's post-fill exposure above 8% of the publication-visible
# candidate equity is refused (schedule v9; equality admitted).
HISTORICAL_EXECUTION_INCUBATION_EXPOSURE_CAP = Fraction(8, 100)
_INCUBATION_RATIO_UNDEFINED = "KELLY_RATIO_UNDEFINED"
# PRDV4 §1.21 NT-R04 and §8.2: no single position strictly above 25% of NAV; schedule v4 enforces it at every fill.
HISTORICAL_EXECUTION_POSITION_CONCENTRATION_CAP = Fraction(25, 100)
# PRDV4 §1.21 NT-R03 and §8.2 (FCD-01 R-5): the total open risk at the stop strictly above 4% of equity refuses the fill.
HISTORICAL_EXECUTION_OPEN_RISK_CAP = Fraction(4, 100)
# PRDV4 §1.21 NT-R05 and §1.18 (FCD-02 C-10): a post-fill CVaR99* at or above 5% of NAV refuses the fill.
HISTORICAL_EXECUTION_CVAR_BUDGET = Fraction(5, 100)
# RECORD A's Kelly reading (s1_kelly_class_completion_amendment_v1 section 5.1, KD-1..KD-12) with the KD-9 fit of the human
# decision S1_KELLY_DA1_DECISION_V1 (s1_kelly_da1_doctrine_adoption_v1 section 2.1): approved methodology constants, never
# values chosen here. KD-1: the latest min(n, 100) known closed trades; KD-7: 100 is also the undecided bootstrap's
# boundary; KD-10: the G window is the latest min(n, 60); KD-4 (HC-16b): w_j = (19/20)^j, j = 0 the newest; KD-7: f =
# f* / 4 below 100 trades; KD-8: f_cap = min(f, 0.04) (PRDV4 §1.28, one edge).
HISTORICAL_EXECUTION_KELLY_WINDOW = 100
HISTORICAL_EXECUTION_KELLY_G_WINDOW = 60
HISTORICAL_EXECUTION_KELLY_DECAY = Fraction(19, 20)
HISTORICAL_EXECUTION_KELLY_FRACTION = Fraction(1, 4)
HISTORICAL_EXECUTION_KELLY_CAP = Fraction(4, 100)
# The reading's fixed codes (the doctrine's own where it names one): the FAIL components in KD-12's order, then why a
# reading is undefined (BLOCKED).
HISTORICAL_EXECUTION_KELLY_FAILURES = (
    "KELLY_NON_POSITIVE",  # KD-6
    "KELLY_FIT_EXCEEDED",  # KD-9, the D-A1 Alternative 1 fit
    "KELLY_LOG_DOMAIN_RUIN",  # PRDV4 §1.21, A1.3, KD-10b: a known outcome with 1 + rho_t * R_j <= 0
    "KELLY_LOG_UTILITY_NON_POSITIVE",  # KD-10c
)
HISTORICAL_EXECUTION_KELLY_BLOCKS = (
    "KELLY_TRADE_COUNT_UNPROVEN",  # A1.3: a closed trade not yet known
    "KELLY_RISK_FRACTION_UNPROVEN",  # KD-0 C-2: no proven FCD-01 rho_t of the candidate
    "KELLY_RATIO_UNDEFINED",  # KD-3: no win or no loss in the KD-1 window
    "KELLY_OUTCOME_UNPROVEN",  # KD-10a: a known trade without a proven R_j
    "KELLY_BOOTSTRAP_UNDECIDED",  # KD-7: n_w = 100 needs the undecided estimation-error bootstrap
)
# Schedule v8: the refusal of an exposure-increasing fill whose Kelly reading is not PASS, by its first code.
_KELLY_FILL_REFUSALS = {
    "KELLY_NON_POSITIVE": "governed_paper_kelly_non_positive_at_fill",
    "KELLY_FIT_EXCEEDED": "governed_paper_kelly_fit_exceeded_at_fill",
    "KELLY_LOG_DOMAIN_RUIN": "governed_paper_kelly_log_domain_ruin_at_fill",
    "KELLY_LOG_UTILITY_NON_POSITIVE": "governed_paper_kelly_log_utility_non_positive_at_fill",
}
_KELLY_FILL_UNPROVEN = "governed_paper_kelly_unproven_at_fill"
# A v7 CVaR bound is an exact rational of at most this many decimal digits per part (below CPython's int-to-text limit).
_RISK_RATIONAL_DIGITS = 4_000
_RISK_RATIONAL_BOUND = 10**_RISK_RATIONAL_DIGITS
_GOVERNED_DIGEST_FIELD = "outcome_digest"
_PORTFOLIO_DIGEST_FIELD = "portfolio_digest"
_GOVERNED_REASON_PREFIX = "governed_paper_"
# The intent of the last decision is PENDING only when the evaluation end, not the market, left it unfilled.
_PENDING_REASONS = frozenset({"execution_window_closed", "no_eligible_book_observation"})


@dataclass(frozen=True)
class HistoricalExecutionAdmissionWindow:
    """One declared admission window ``[window_start_ns, window_end_ns)``; decimals are canonical scale-18 texts.

    The ceilings bound the post-fill position of an intent decided inside the window (long: ``max_long_quantity``,
    short: ``max_short_quantity``). ``reservation_price`` bounds ``filled × price`` by ``requested × reservation_price``
    for every fill of an intent this window decided, wherever that fill executes.
    """

    window_start_ns: int
    window_end_ns: int
    max_long_quantity: str
    max_short_quantity: str
    reservation_price: str


@dataclass(frozen=True)
class HistoricalExecutionProtectiveWindow:
    """One declared protective window ``[window_start_ns, window_end_ns)`` (DEC-1) and the authority that grants it.

    Inside it a close-only protective attempt and its fill are authorized. It never authorizes an entry, an increase or
    a decision intent of any kind.
    """

    window_start_ns: int
    window_end_ns: int
    authority_digest: str


@dataclass(frozen=True)
class HistoricalExecutionExposureEnvelope:
    """One declared exposure envelope ``[window_start_ns, window_end_ns)`` (schema v5 only).

    ``max_exposure_fraction`` is a canonical exact rational text (``str(Fraction)``, e.g. ``"2/5"``) in ``[0, 1]``. An
    exposure-increasing fill executing inside the window is refused when its exact post-fill notional at the fill mark
    strictly exceeds that fraction of its publication-visible candidate equity; one executing outside every window is
    refused as unproven.
    """

    window_start_ns: int
    window_end_ns: int
    max_exposure_fraction: str


@dataclass(frozen=True)
class HistoricalExecutionDepthCap:
    """One declared depth cap of one book record and one order side (schema v5 only).

    ``max_order_quantity`` is a canonical exact rational text (``str(Fraction)``) of the base quantity an order must stay
    STRICTLY below when its exposure-increasing fill executes against ``book_record_digest`` on ``side``; a fill against
    a book and side without a declared cap is refused as unproven.
    """

    book_record_digest: str
    side: HistoricalExecutionSide
    max_order_quantity: str


@dataclass(frozen=True)
class HistoricalExecutionFlattenWindow:
    """One declared flatten window ``[window_start_ns, window_end_ns)`` (schema v6 only) and the authority that grants it.

    Inside it the engine derives close-only flatten children of the whole remaining position (each also needs a DEC-1
    protective window, at its instant and at its fill). It never authorizes an entry, an increase or a decision intent.
    """

    window_start_ns: int
    window_end_ns: int
    authority_digest: str


@dataclass(frozen=True)
class HistoricalExecutionCvarBound:
    """One declared fill-time CVaR bound ``[window_start_ns, window_end_ns)`` (schema v7 only).

    ``long_unit_cvar`` and ``short_unit_cvar`` are canonical exact signed rational texts (``str(Fraction)``) of the
    CVaR99* of a unit LONG and a unit SHORT holding (``|q| x mark / equity = 1``) readable inside the window; a CVaR99* is
    a signed loss estimate, so a negative value (a tail expected gain) is valid. An exposure-increasing fill executing
    inside the window is refused when its post-fill CVaR99*, the unit value of its side times
    ``|q| x fill mark / candidate equity``, is at or above 5%; one executing outside every window, or with a candidate
    equity that is not positive (no CVaR fraction exists), is refused as unproven.
    """

    window_start_ns: int
    window_end_ns: int
    long_unit_cvar: str
    short_unit_cvar: str


@dataclass(frozen=True)
class HistoricalExecutionIncubationWindow:
    """One declared incubation fill window ``[window_start_ns, window_end_ns)`` (schema v9 only): a FILL segment of the
    one incubation authority, inside which an incubation-basis intent may fill (every ordinary rule still applies)."""

    window_start_ns: int
    window_end_ns: int


class HistoricalExecutionProofOrder(str, Enum):
    """Where a proof of one nanosecond stands against the fills of that nanosecond, which decides the transition it acts in."""

    BEFORE_FILLS = "BEFORE_FILLS"  # made in a phase before the PROTECTIVE one: acts in it
    AFTER_FILLS = "AFTER_FILLS"  # made in the DECISION or FILL phase: acts after the nanosecond's fills
    UNPROVEN = "UNPROVEN"  # carries a timestamp and no phase: acts after the fills, and no order is assumed


@dataclass(frozen=True)
class HistoricalExecutionTriggerProof:
    """One proven trigger of one obligation kind (schema v11 only).

    ``held_until_ns`` is the first instant at which the level is no longer proven (None: never). A position that opens
    while it is still held meets the trigger at its opening; an instant equal to ``time_ns`` is held for no later one.
    """

    trigger_kind: HistoricalProtectiveObligationKind
    time_ns: int
    order: HistoricalExecutionProofOrder
    held_until_ns: int | None
    proof_digest: str


@dataclass(frozen=True)
class HistoricalExecutionRiskStateStep:
    """The proven lower bounds of the kill switch and the system state from one transition on (schema v11 only).

    ``..._acting`` is the highest bound proven in a phase that transition covers, ``..._after`` what is still proven once it
    has run. 0 proves nothing and never a healthy state.
    """

    time_ns: int
    order: HistoricalExecutionProofOrder
    kill_switch_acting: int
    system_state_acting: int
    kill_switch_after: int
    system_state_after: int


@dataclass(frozen=True)
class HistoricalExecutionReferenceAdv:
    """The ADV a reference starting at or after ``from_ns`` freezes, until the next entry (schema v11 only).

    ``adv`` is a canonical exact rational text in the engine's quantity unit, or None while HD-04 A2 proves none.
    """

    from_ns: int
    adv: str | None
    reading_digest: str


@dataclass(frozen=True)
class HistoricalExecutionLiquidityWindow:
    """One window with a proven liquidity state other than CRISIS (schema v11 only); outside every one, r is 1/100."""

    window_start_ns: int
    window_end_ns: int
    proof_digest: str


@dataclass(frozen=True)
class HistoricalExecutionRequestBound:
    """The strict request bound of EX-9 for one instant, book record and side (schema v11 only), as exact rational texts.

    A request strictly below ``passes_below`` passes; one at or above ``fails_from`` fails; every other one is unproven. None
    says that no quantity is proven to pass, or to fail. A child is derived only where its instant and book have an entry.
    """

    time_ns: int
    book_record_digest: str
    side: HistoricalExecutionSide
    passes_below: str | None
    fails_from: str | None


@dataclass(frozen=True)
class HistoricalExecutionProtectivePlan:
    """What the governance proves about risk states, volume and depth, as neutral declared facts (schema v11 only).

    The engine derives every obligation, child and refusal from them and from its own state; it reads no source behind them.
    Each tuple is strictly increasing in its own key.
    """

    triggers: tuple[HistoricalExecutionTriggerProof, ...] = ()
    state_steps: tuple[HistoricalExecutionRiskStateStep, ...] = ()
    reference_advs: tuple[HistoricalExecutionReferenceAdv, ...] = ()
    liquidity_windows: tuple[HistoricalExecutionLiquidityWindow, ...] = ()
    request_bounds: tuple[HistoricalExecutionRequestBound, ...] = ()


@dataclass(frozen=True)
class HistoricalExecutionAdmissionSchedule:
    """One neutral declared admission schedule: ordered, disjoint windows and an optional invalidation instant.

    ``entry_refused_decision_sequences`` (strictly increasing) names the decisions whose entry is refused: an intent of
    such a decision that would increase the magnitude of the position is refused at its decision instant, while an
    exit or a reduction of an open position stays subject only to the other rules. ``protective_windows`` (schema v3
    and v4 only) are the ordered, disjoint DEC-1 protective windows of a position-managed baseline. Schema v4 carries
    exactly the v3 fields; its re-run admits on information time (see the module docstring). Schema v5 is schema v4
    with ``exposure_envelopes`` (ordered, disjoint) and ``depth_caps`` (one per book record and side, ordered by digest
    then side), the declared fill-time sizing bounds; schema v6 carries them too. Schema v6 is schema v5 with
    ``exposure_halt_from_ns`` (the instant from which no exposure may increase) and ``flatten_windows`` (ordered, disjoint,
    each at or after the halt), the declared protective-ledger bounds; schema v7 carries them too. Schema v7 is schema v6
    with ``cvar_bounds`` (ordered, disjoint), the declared fill-time CVaR bounds; schemas v8 and v9 carry them too. Schema
    v9 is schema v8 with ``incubation_decision_sequences`` (strictly increasing, none refused), ``incubation_fill_windows``
    (ordered, disjoint, non-adjacent) and ``incubation_kelly_covered``; schema v11 carries them too. Schema v11 is schema
    v9 with ``protective_plan``, the declared facts of the unified protective lifecycle; schema v12 carries it too and no
    other schema does. Schema v12 is schema v11: only the facts its re-run hands to a derivation differ.
    """

    schema_version: str
    schedule_id: str
    windows: tuple[HistoricalExecutionAdmissionWindow, ...]
    invalidated_from_ns: int | None
    entry_refused_decision_sequences: tuple[int, ...] = ()
    protective_windows: tuple[HistoricalExecutionProtectiveWindow, ...] = ()
    exposure_envelopes: tuple[HistoricalExecutionExposureEnvelope, ...] = ()
    depth_caps: tuple[HistoricalExecutionDepthCap, ...] = ()
    exposure_halt_from_ns: int | None = None
    flatten_windows: tuple[HistoricalExecutionFlattenWindow, ...] = ()
    cvar_bounds: tuple[HistoricalExecutionCvarBound, ...] = ()
    incubation_decision_sequences: tuple[int, ...] = ()
    incubation_fill_windows: tuple[HistoricalExecutionIncubationWindow, ...] = ()
    incubation_kelly_covered: bool = False
    protective_plan: HistoricalExecutionProtectivePlan | None = None


HISTORICAL_EXECUTION_GOVERNED_PAPER_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    ("paper_only", True),
    ("execution_authorized", False),
    ("venue_fill_truth_proven", False),
    ("venue_orders_created", False),
    ("real_orders_enabled", False),
    ("real_money_enabled", False),
    ("live_ready", False),
    ("shadow_ready", False),
    ("operational_readiness", False),
    ("edge_proven", False),
    ("profitability_proven", False),
)


@dataclass(frozen=True)
class HistoricalExecutionGovernedPaperOutcome:
    """This engine's re-run of one authenticated READY + PASS result under one declared admission schedule.

    ``simulated`` is False exactly when the governed run could not be computed (``reason_codes`` says why); its ledgers
    are then empty. ``governance_rejected_fill_digests`` are the fills the schedule refused, and
    ``pending_decision_sequence`` names the last decision when only the evaluation end left its intent unfilled. A
    deterministic simulation: never a venue fill, an execution permission or readiness.
    """

    schema_version: str
    schedule: HistoricalExecutionAdmissionSchedule
    schedule_digest: str
    baseline_result_id: str
    baseline_result_digest: str
    run_digest: str
    dataset_digest: str
    economics_policy_digest: str
    instrument: str
    evaluation_start_ns: int
    evaluation_end_ns: int
    simulated: bool
    intents: tuple[HistoricalExecutionIntent, ...]
    fills: tuple[HistoricalExecutionFill, ...]
    position_transitions: tuple[HistoricalExecutionPositionTransition, ...]
    fee_cashflows: tuple[HistoricalExecutionFeeCashflow, ...]
    funding_cashflows: tuple[HistoricalExecutionFundingCashflow, ...]
    valuations: tuple[HistoricalExecutionValuation, ...]
    trades: tuple[HistoricalExecutionTrade, ...]
    terminal_state: HistoricalExecutionTerminalState | None
    intent_ledger_digest: str
    fill_ledger_digest: str
    position_transition_ledger_digest: str
    fee_ledger_digest: str
    funding_ledger_digest: str
    valuation_ledger_digest: str
    trade_ledger_digest: str
    governance_rejected_fill_digests: tuple[str, ...]
    pending_decision_sequence: int | None
    pending_intent_digest: str | None
    reason_codes: tuple[str, ...]
    outcome_digest: str
    paper_only: bool = True
    execution_authorized: bool = False
    venue_fill_truth_proven: bool = False
    venue_orders_created: bool = False
    real_orders_enabled: bool = False
    real_money_enabled: bool = False
    live_ready: bool = False
    shadow_ready: bool = False
    operational_readiness: bool = False
    edge_proven: bool = False
    profitability_proven: bool = False
    # Schema v3 only (a position-managed baseline): a v2 payload carries none of these fields.
    excursion_protections: tuple[HistoricalExecutionExcursionProtection, ...] = ()
    protective_obligations: tuple[HistoricalExecutionProtectiveObligation, ...] = ()
    protective_attempts: tuple[HistoricalExecutionProtectiveAttempt, ...] = ()
    protection_ledger_digest: str = ""
    obligation_ledger_digest: str = ""
    attempt_ledger_digest: str = ""
    pending_protective_attempt_time_ns: int | None = None
    pending_protective_attempt_digest: str | None = None
    # Schema v4 (a schedule v6 to v9 re-run: flatten children) and v6 (a schedule v11 re-run: schedule children); a v2 or
    # v3 payload carries none of these fields.
    protective_children: (
        tuple[HistoricalExecutionProtectiveChild, ...] | tuple[HistoricalExecutionScheduleChild, ...]
    ) = ()
    child_ledger_digest: str = ""
    pending_protective_child_time_ns: int | None = None
    pending_protective_child_digest: str | None = None
    # Schema v6 only (a schedule v11 re-run over a policy v3 baseline): an earlier payload carries none of these fields.
    stop_steps: tuple[HistoricalExecutionStopStep, ...] = ()
    stop_step_ledger_digest: str = ""
    protective_schedule_events: tuple[HistoricalExecutionScheduleEvent, ...] = ()
    protective_schedule_ledger_digest: str = ""


HISTORICAL_EXECUTION_GOVERNED_PAPER_DECISION_PORTFOLIO_SCHEMA_VERSION = (
    "historical-execution-governed-paper-decision-portfolio.v1"
)


@dataclass(frozen=True)
class HistoricalExecutionDecisionPortfolioSnapshot:
    """The governed portfolio as known at one decision instant, before that decision is admitted.

    Every amount is rendered once from exact engine state. ``mark_*`` is the latest fresh visible mark of the instant
    (None when none is fresh and positive). ``nav`` and ``day_start_nav`` exclude the settlements whose final rate is not
    yet visible at the decision instant (``unpublished_settlement_count``; their amounts are unknown then and recorded
    nowhere here). ``nav`` is None with its ``nav_reason`` when an open position has no fresh visible mark or the exact
    NAV is outside the representation domain. ``day_start_nav`` is the NAV at ``day_start_ns``, the UTC midnight that
    starts the decision's day, and is None with its ``day_start_reason`` when the engine has not valued that instant
    before the decision or the amount is outside the representation domain. ``candidate_position_quantity`` is the
    position the decision's intent targets if admitted and filled in full; when it increases the magnitude of the
    position, ``candidate_nav`` is the NAV minus the candidate's own taker fee at the mark, or None with its
    ``candidate_nav_reason``. Without such a candidate both are absent (None, "").
    """

    decision_sequence: int
    decision_time_ns: int
    decision_digest: str
    position_quantity: str
    order_in_flight: bool
    mark_record_digest: str | None
    mark_price: str | None
    nav: str | None
    nav_reason: str
    day_start_ns: int
    day_start_nav: str | None
    day_start_reason: str
    unpublished_settlement_count: int
    candidate_position_quantity: str
    candidate_nav: str | None
    candidate_nav_reason: str
    snapshot_digest: str


@dataclass(frozen=True)
class HistoricalExecutionGovernedPaperDecisionPortfolio:
    """One snapshot per decision of the frozen trace, in order, from ONE governed re-run under one schedule v4.

    ``outcome_digest`` is that re-run's governed outcome, byte-identical to ``simulate_historical_execution_governed_paper``
    under the same schedule. ``simulated`` is False exactly when that re-run could not be computed, and then there is no
    snapshot. A deterministic paper record, never an account balance, a venue fact or an approved risk value.
    """

    schema_version: str
    schedule: HistoricalExecutionAdmissionSchedule
    schedule_digest: str
    baseline_result_id: str
    baseline_result_digest: str
    run_digest: str
    instrument: str
    evaluation_start_ns: int
    evaluation_end_ns: int
    outcome_digest: str
    simulated: bool
    snapshots: tuple[HistoricalExecutionDecisionPortfolioSnapshot, ...]
    snapshot_ledger_digest: str
    reason_codes: tuple[str, ...]
    portfolio_digest: str
    paper_only: bool = True
    execution_authorized: bool = False
    venue_fill_truth_proven: bool = False
    venue_orders_created: bool = False
    real_orders_enabled: bool = False
    real_money_enabled: bool = False
    live_ready: bool = False
    shadow_ready: bool = False
    operational_readiness: bool = False
    edge_proven: bool = False
    profitability_proven: bool = False


@dataclass(frozen=True)
class HistoricalExecutionDecisionExactValues:
    """The exact amounts behind one decision snapshot's rendered ``nav`` and ``day_start_nav``, in memory only.

    Each is the exact engine value the snapshot renders once, and None exactly when the snapshot's is None. A rendered
    amount rounds half-even at scale 18, so a consumer comparing a strict threshold reads these, never the text. Never
    serialized, digested or an artifact.
    """

    decision_sequence: int
    nav: Fraction | None
    day_start_nav: Fraction | None


@dataclass(frozen=True)
class HistoricalExecutionTradeExactValues:
    """The exact Kelly inputs of one CLOSED excursion of a governed re-run, in memory only (S1_KELLY_DEFINED_READING_
    CONSTRUCTION_V1): never serialized, digested or an artifact.

    ``realized_net_pnl`` is the exact realized gross minus fees plus funding the trade record renders once.
    ``opening_risk`` is the exact FCD-01 R-5 open risk at the stop of the opening fill (schedules v7 and v8: on the
    post-fill position, the stop that fill armed, the fill mark and the policy's taker fee plus slippage floor), None
    where the re-run did not measure it. ``knowledge_ns`` is the instant the trade is known (A1.3): the later of its
    closing fill and the visibility of the final rate of every settlement it carries.
    """

    trade_id: str
    realized_net_pnl: Fraction
    opening_risk: Fraction | None
    knowledge_ns: int


class HistoricalExecutionOrderKind(str, Enum):
    """What the engine submitted: a decision's intent, a v1 protective attempt or a child of the position schedule."""

    DECISION_INTENT = "DECISION_INTENT"
    PROTECTIVE_ATTEMPT = "PROTECTIVE_ATTEMPT"
    SCHEDULE_CHILD = "SCHEDULE_CHILD"


@dataclass(frozen=True)
class HistoricalExecutionOrderObservation:
    """One logical simulated submission of a schedule v12 re-run and its end (module docstring), in memory only: never a
    venue order, never serialized, digested or an artifact.

    ``submission_sequence`` counts the submissions in the order the engine made them, and the two ``event`` numbers count
    submissions and ends together in its processing order. ``source_digest`` is the decision, or the obligation, that asked
    for the order. The admission it passed is the window ``[authority_start_ns, authority_end_ns)`` that covers its
    submission; a protective window also has an ``authority_digest`` ("" for an intent, whose window is its own record).
    ``requested_quantity`` is the exact quantity sent, after the close-only clamp and the grid. The end fields are None while
    the order is unresolved at the evaluation end; ``filled_quantity`` is exact and 0 for every end without a fill.
    ``without_a_book`` says that it ended because its window closed without an eligible book.
    """

    submission_sequence: int
    order_kind: HistoricalExecutionOrderKind
    order_id: str
    order_digest: str
    source_digest: str
    authority_digest: str
    authority_start_ns: int
    authority_end_ns: int
    submitted_ns: int
    submitted_phase: str
    submitted_event: int
    requested_quantity: Fraction
    end_ns: int | None = None
    end_phase: str | None = None
    end_event: int | None = None
    outcome: HistoricalExecutionFillOutcome | None = None
    reason: str = ""
    filled_quantity: Fraction | None = None
    without_a_book: bool = False


class HistoricalExecutionEquityPointKind(str, Enum):
    """Why a point of the equity path exists: a valuation of the engine, or a mark publication while a position is open."""

    INITIAL = "INITIAL"
    FUNDING_SETTLEMENT = "FUNDING_SETTLEMENT"
    MARK = "MARK"
    MARK_STALE = "MARK_STALE"
    FILL = "FILL"
    UTC_DAY_BOUNDARY = "UTC_DAY_BOUNDARY"
    EVALUATION_END = "EVALUATION_END"


@dataclass(frozen=True)
class HistoricalExecutionEquityPoint:
    """One point of the exact own equity path of a schedule v12 re-run (module docstring), in memory only: never serialized,
    digested or an artifact.

    The equity holds from this point to the next one. ``equity`` is initial equity + ``realized_gross`` - ``fees`` +
    ``funding`` + ``unrealized``, exactly; it and ``unrealized`` are None while a position is open without a fresh positive
    mark, which starts at a point of its own. ``known_from_ns`` is the first instant at which every input booked by this
    point is visible: its own instant, or the latest final rate among the settlements liable so far.
    """

    kind: HistoricalExecutionEquityPointKind
    time_ns: int
    phase: str
    position_quantity: Fraction
    equity: Fraction | None
    realized_gross: Fraction
    fees: Fraction
    funding: Fraction
    unrealized: Fraction | None
    mark_record_digest: str | None
    mark_event_ns: int | None
    known_from_ns: int


class HistoricalExecutionKellyStatus(str, Enum):
    PASS = "PASS"  # noqa: S105 - reading status label, not a credential.
    FAIL = "FAIL"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class HistoricalExecutionKellyFit:
    """RECORD A's Kelly reading of one candidate (KD-1..KD-12 with the KD-9 of S1_KELLY_DA1_DECISION_V1), exact and in
    memory only (``historical_execution_kelly_fit``): never serialized or digested.

    ``status`` is FAIL when a defined component fails (``failures``, in KD-12's order), else BLOCKED when the reading is
    undefined (``blocks``), else PASS; ``reason`` is the first code. ``outcomes`` are the R_j of the known trades, oldest
    first (None: no proven positive risk). The window values are None where undefined; ``terms`` are the G window's
    ``1 + rho * R_j``, oldest first, when every one is proven; ``product_exceeds_one`` is KD-10c's exact comparison (the
    product itself is never formed as one number, so it is never rendered); ``diagnostic`` is KD-10d's second-order form,
    a report only.
    """

    status: HistoricalExecutionKellyStatus
    reason: str
    failures: tuple[str, ...]
    blocks: tuple[str, ...]
    known_count: int
    unknown_count: int
    window_count: int
    g_count: int
    wins: int
    losses: int
    zeros: int
    outcomes: tuple[Fraction | None, ...]
    p: Fraction | None
    mean_win: Fraction | None
    mean_loss: Fraction | None
    b: Fraction | None
    f_star: Fraction | None
    f: Fraction | None
    f_cap: Fraction | None
    fit_value: Fraction | None
    terms: tuple[Fraction, ...]
    product_exceeds_one: bool | None
    diagnostic: Fraction | None


@dataclass(frozen=True)
class HistoricalExecutionGovernedPaperDerivation:
    """ONE governed re-run under one information-time schedule v4, in memory only: never serialized or digested.

    ``portfolio`` and ``outcome`` are byte-identical to ``simulate_historical_execution_governed_paper_decision_portfolio``
    and ``simulate_historical_execution_governed_paper`` under the same inputs. ``exact_values`` holds one entry per
    snapshot, in snapshot order. ``trade_close_phases`` holds one entry per CLOSED trade of the outcome, in the outcome's
    order (the order the engine closed them): the equal-instant phase (``HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES``) of
    the event that closed it. ``trade_exact_values`` holds one entry per CLOSED trade in the same order: its exact Kelly
    inputs (``HistoricalExecutionTradeExactValues``). ``order_observations``, in submission order, and ``equity_path``, in
    coordinate order, are the own-history facts of a schedule v12 (module docstring) and empty under every other schedule.
    All are empty when the re-run could not be computed.
    """

    portfolio: HistoricalExecutionGovernedPaperDecisionPortfolio
    outcome: HistoricalExecutionGovernedPaperOutcome
    exact_values: tuple[HistoricalExecutionDecisionExactValues, ...]
    trade_close_phases: tuple[str, ...]
    trade_exact_values: tuple[HistoricalExecutionTradeExactValues, ...] = ()
    order_observations: tuple[HistoricalExecutionOrderObservation, ...] = ()
    equity_path: tuple[HistoricalExecutionEquityPoint, ...] = ()


_GOVERNED_V3_FIELDS = (
    "excursion_protections",
    "protective_obligations",
    "protective_attempts",
    "protection_ledger_digest",
    "obligation_ledger_digest",
    "attempt_ledger_digest",
    "pending_protective_attempt_time_ns",
    "pending_protective_attempt_digest",
)
_GOVERNED_V4_FIELDS = (
    "protective_children",
    "child_ledger_digest",
    "pending_protective_child_time_ns",
    "pending_protective_child_digest",
)
_GOVERNED_V6_FIELDS = (
    "stop_steps",
    "stop_step_ledger_digest",
    "protective_schedule_events",
    "protective_schedule_ledger_digest",
)
_SCHEDULE_V5_FIELDS = ("exposure_envelopes", "depth_caps")
_SCHEDULE_V6_FIELDS = ("exposure_halt_from_ns", "flatten_windows")
_SCHEDULE_V7_FIELDS = ("cvar_bounds",)
_SCHEDULE_V9_FIELDS = ("incubation_decision_sequences", "incubation_fill_windows", "incubation_kelly_covered")
_SCHEDULE_V11_FIELDS = ("protective_plan",)
# Per versioned artifact: the legacy schema versions and the extension fields their legacy payloads never carry.
_VERSIONED_PAYLOADS: dict[type, tuple[tuple[tuple[str, ...], tuple[str, ...]], ...]] = {
    HistoricalExecutionEconomicsResult: (
        ((_SCHEMA_VERSION,), _RESULT_V2_FIELDS),
        ((_SCHEMA_VERSION, _POSITION_MANAGED_SCHEMA_VERSION), _RESULT_V3_FIELDS),
    ),
    HistoricalExecutionAdmissionSchedule: (
        ((_SCHEDULE_SCHEMA_VERSION,), ("protective_windows",)),
        (
            (_SCHEDULE_SCHEMA_VERSION, _PROTECTIVE_SCHEDULE_SCHEMA_VERSION, _INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION),
            _SCHEDULE_V5_FIELDS,
        ),
        (
            (
                _SCHEDULE_SCHEMA_VERSION,
                _PROTECTIVE_SCHEDULE_SCHEMA_VERSION,
                _INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION,
                _SIZING_SCHEDULE_SCHEMA_VERSION,
            ),
            _SCHEDULE_V6_FIELDS,
        ),
        (
            (
                _SCHEDULE_SCHEMA_VERSION,
                _PROTECTIVE_SCHEDULE_SCHEMA_VERSION,
                _INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION,
                _SIZING_SCHEDULE_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION,
            ),
            _SCHEDULE_V7_FIELDS,
        ),
        (
            (
                _SCHEDULE_SCHEMA_VERSION,
                _PROTECTIVE_SCHEDULE_SCHEMA_VERSION,
                _INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION,
                _SIZING_SCHEDULE_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION,
                _RISK_SCHEDULE_SCHEMA_VERSION,
                _KELLY_SCHEDULE_SCHEMA_VERSION,
            ),
            _SCHEDULE_V9_FIELDS,
        ),
        (
            (
                _SCHEDULE_SCHEMA_VERSION,
                _PROTECTIVE_SCHEDULE_SCHEMA_VERSION,
                _INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION,
                _SIZING_SCHEDULE_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION,
                _RISK_SCHEDULE_SCHEMA_VERSION,
                _KELLY_SCHEDULE_SCHEMA_VERSION,
                _INCUBATION_SCHEDULE_SCHEMA_VERSION,
            ),
            _SCHEDULE_V11_FIELDS,
        ),
    ),
    HistoricalExecutionGovernedPaperOutcome: (
        ((_GOVERNED_SCHEMA_VERSION,), _GOVERNED_V3_FIELDS),
        ((_GOVERNED_SCHEMA_VERSION, _PROTECTIVE_GOVERNED_SCHEMA_VERSION), _GOVERNED_V4_FIELDS),
        (
            (
                _GOVERNED_SCHEMA_VERSION,
                _PROTECTIVE_GOVERNED_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_GOVERNED_SCHEMA_VERSION,
            ),
            _GOVERNED_V6_FIELDS,
        ),
    ),
}


@dataclass(frozen=True)
class _Window:
    start: int
    end: int
    max_long: Fraction
    max_short: Fraction
    reservation_price: Fraction


class _GovernedPaperSimulation(_Simulation):
    """The historical simulation with one declared admission schedule applied at its two admission hooks."""

    def __init__(
        self,
        *,
        schedule: HistoricalExecutionAdmissionSchedule,
        record_decision_portfolio: bool = False,
        **arguments: object,
    ) -> None:
        self.windows = tuple(
            _Window(
                item.window_start_ns,
                item.window_end_ns,
                Fraction(item.max_long_quantity),
                Fraction(item.max_short_quantity),
                Fraction(item.reservation_price),
            )
            for item in schedule.windows
        )
        self.window_starts = [item.start for item in self.windows]
        self.invalidated_from = schedule.invalidated_from_ns
        self.entry_refusals = frozenset(schedule.entry_refused_decision_sequences)
        self.protective_windows = tuple(
            (item.window_start_ns, item.window_end_ns) for item in schedule.protective_windows
        )
        self.protective_starts = [start for start, _ in self.protective_windows]
        self.sizing = schedule.schema_version in _SIZING_BOUND_SCHEDULES
        self.exposure_halt_from = schedule.exposure_halt_from_ns
        self.envelopes = tuple(
            (item.window_start_ns, item.window_end_ns, Fraction(item.max_exposure_fraction))
            for item in schedule.exposure_envelopes
        )
        self.envelope_starts = [start for start, _, _ in self.envelopes]
        self.depth_caps = {
            (item.book_record_digest, item.side): Fraction(item.max_order_quantity) for item in schedule.depth_caps
        }
        # Schedule v7: the declared CVaR bounds (FCD-02 C-10) and the FCD-01 stop-risk bound (R-5) of every entry fill;
        # schedule v8 carries them too and adds RECORD A's Kelly fit (S1_KELLY_DEFINED_READING_CONSTRUCTION_V1).
        self.risk_bounds = schedule.schema_version in _RISK_BOUND_SCHEDULES
        self.kelly_fit = schedule.schema_version in _KELLY_FIT_SCHEDULES
        # Schedule v9: the incubation-basis decisions, the fill segments of the one incubation authority and U5 coverage.
        self.incubation_decisions = frozenset(schedule.incubation_decision_sequences)
        self.incubation_windows = tuple(
            (item.window_start_ns, item.window_end_ns) for item in schedule.incubation_fill_windows
        )
        self.incubation_kelly_covered = schedule.incubation_kelly_covered
        self.cvar_bounds = tuple(
            (item.window_start_ns, item.window_end_ns, Fraction(item.long_unit_cvar), Fraction(item.short_unit_cvar))
            for item in schedule.cvar_bounds
        )
        self.cvar_starts = [item[0] for item in self.cvar_bounds]
        super().__init__(**arguments)  # type: ignore[arg-type]
        self.information_time = schedule.schema_version in _INFORMATION_TIME_SCHEDULES
        if record_decision_portfolio:
            self.decision_snapshots = []
        # Schedule v6: each flatten window opens with one protective evaluation (inert while the position is FLAT).
        self.flatten_windows = tuple(
            (item.window_start_ns, item.window_end_ns, item.authority_digest) for item in schedule.flatten_windows
        )
        self.flatten_starts = [start for start, _, _ in self.flatten_windows]
        for start in self.flatten_starts:
            self._push_protective(start, _CURRENT_PROTECTION)

    def own_history_facts(
        self,
    ) -> tuple[tuple[HistoricalExecutionOrderObservation, ...], tuple[HistoricalExecutionEquityPoint, ...]]:
        """The submissions and the exact equity path of a schedule v12 re-run (none under any other schedule)."""

        return (), ()

    def _in_protective_window(self, time_ns: int) -> bool:
        index = bisect.bisect_right(self.protective_starts, time_ns) - 1
        return index >= 0 and time_ns < self.protective_windows[index][1]

    def _protective_admission(self, time_ns: int) -> str | None:
        """DEC-1: a protective close-only attempt needs a protective window, never a cycle, a ceiling or no invalidation."""

        return None if self._in_protective_window(time_ns) else "governed_paper_protective_authority_missing"

    def _protective_fill_admission(self, time_ns: int) -> str | None:
        return None if self._in_protective_window(time_ns) else "governed_paper_protective_authority_missing_at_fill"

    def _next_protective_window_start(self, time_ns: int) -> int | None:
        index = bisect.bisect_right(self.protective_starts, time_ns)
        return self.protective_starts[index] if index < len(self.protective_starts) else None

    def _next_child_instant(self, time_ns: int) -> int | None:
        """Schedule v6: the earliest window start after ``time_ns`` where a protective (DEC-1) window and a flatten window
        are both in force, or None."""

        starts = {start for start in (*self.protective_starts, *self.flatten_starts) if start > time_ns}
        for start in sorted(starts):
            if self._in_protective_window(start) and self._in_flatten_window(start):
                return start
        return None

    def _flatten_fill_admission(self, time_ns: int) -> str | None:
        """Schedule v6: a flatten child's fill needs a flatten window as well as the protective window."""

        return None if self._in_flatten_window(time_ns) else _FLATTEN_AUTHORITY_REFUSAL

    def _halted(self, time_ns: int) -> bool:
        return self.exposure_halt_from is not None and self.exposure_halt_from <= time_ns

    def _window_index(self, time_ns: int) -> int | None:
        index = bisect.bisect_right(self.window_starts, time_ns) - 1
        if index < 0 or time_ns >= self.windows[index].end:
            return None
        return index

    def _invalidated(self, time_ns: int) -> bool:
        return self.invalidated_from is not None and self.invalidated_from <= time_ns

    def _intent_admission(self, intent: _Intent) -> str | None:
        decided = intent.record.decision_time_ns
        index = self._window_index(decided)
        if index is None:
            return "governed_paper_no_cycle_authority"
        if self._invalidated(decided):
            return "governed_paper_lifecycle_invalidated"
        window = self.windows[index]
        buying = intent.record.side is HistoricalExecutionSide.BUY
        if (window.max_long if buying else window.max_short) <= 0:
            return "governed_paper_direction_not_authorized"
        actual = self.position.quantity
        post = actual + intent.requested if buying else actual - intent.requested
        if actual != 0 and abs(post) > abs(actual):
            return "governed_paper_same_side_add_unsupported"
        if abs(post) > abs(actual) and self._halted(decided):  # schedule v6: no new exposure after a proven halt
            return "governed_paper_exposure_halted"
        if abs(post) > abs(actual) and intent.record.decision_sequence in self.entry_refusals:
            return "governed_paper_entry_safety_refused"
        if post > window.max_long or -post > window.max_short:
            return "governed_paper_unit_ceiling_exceeded"
        return None

    def _fill_admission(self, intent: _Intent, execution_time_ns: int, price: Fraction, filled: Fraction) -> str | None:
        index = self._window_index(execution_time_ns)
        if index is None:
            return "governed_paper_no_cycle_authority_at_fill"
        if self._invalidated(execution_time_ns):
            return "governed_paper_lifecycle_invalidated_before_fill"
        deciding = self._window_index(intent.record.decision_time_ns)
        if deciding is None or any(
            self.windows[item].end != self.windows[item + 1].start for item in range(deciding, index)
        ):
            return "governed_paper_cycle_authority_discontinuous"
        if filled * price > intent.requested * self.windows[deciding].reservation_price:
            return "governed_paper_price_ceiling_exceeded"
        return None

    def _exposure_fill_admission(self, notional: Fraction, equity: Fraction) -> str | None:
        """Schedule v4: the NT-R04 concentration bound on the exact post-fill position (strictly above 25% refuses)."""

        if self.information_time and notional > HISTORICAL_EXECUTION_POSITION_CONCENTRATION_CAP * equity:
            return "governed_paper_position_concentration_exceeded_at_fill"
        return None

    def _sizing_fill_admission(  # noqa: PLR0913 - the exact facts of one exposure-increasing fill
        self,
        side: HistoricalExecutionSide,
        book_record_digest: str,
        time_ns: int,
        requested: Fraction,
        notional: Fraction,
        equity: Fraction,
    ) -> str | None:
        """Schedule v5: the declared exposure envelope and depth cap of an exposure-increasing fill (none otherwise).

        The envelope of the window containing the fill instant bounds the exact post-fill notional at the fill mark by
        its fraction of the publication-visible candidate equity (strictly above refuses); the depth cap of the fill's
        own book record and side bounds the order's requested quantity (at or above refuses). A fill outside every
        envelope, or against a book and side without a cap, is refused as unproven. Never reaches a reduction, a close
        or a protective close-only fill. Schedule v6 first refuses every exposure-increasing fill executing at or after its
        declared exposure halt.
        """

        if self._halted(time_ns):
            return "governed_paper_exposure_halted_at_fill"
        if not self.sizing:
            return None
        index = bisect.bisect_right(self.envelope_starts, time_ns) - 1
        if index < 0 or time_ns >= self.envelopes[index][1]:
            return "governed_paper_exposure_envelope_unproven_at_fill"
        if notional > self.envelopes[index][2] * equity:
            return "governed_paper_exposure_envelope_exceeded_at_fill"
        cap = self.depth_caps.get((book_record_digest, side))
        if cap is None:
            return "governed_paper_depth_cap_unproven_at_fill"
        if requested >= cap:
            return "governed_paper_depth_cap_exceeded_at_fill"
        return None

    def _risk_fill_admission(  # noqa: PLR0913 - the exact facts of one exposure-increasing fill
        self,
        order: object,
        post_quantity: Fraction,
        price: Fraction,
        mark_price: Fraction,
        equity: Fraction,
        time_ns: int,
    ) -> str | None:
        """Schedule v7: the FCD-01 open risk at the stop (R-5) and the FCD-02 CVaR99* (C-10) of an exposure-increasing
        fill, each on its exact post-fill position, the fill mark and the publication-visible candidate equity.

        R-5: the stop is the one this fill arms (an opening fill: basis = its executed price, distance = min(1.5 x ATR_4h
        of the opening decision, 1.5% of the basis), a policy v2's milestone-0 stop) or the armed stop of the open
        excursion; risk = ``|q| x sgn(q) x (m - x) + |q| x x x c`` with ``x`` the stop while the mark is on the safe side of
        it, else the mark, and ``c`` the policy's taker fee plus slippage floor in bps / 10,000; strictly above 4% refuses
        (``governed_paper_open_risk_exceeded_at_fill``), and a fill without a proven R-1 stop is refused as unproven. C-10:
        the declared bound containing the fill instant gives the signed unit CVaR99* of the post-fill side; at or above 5%
        refuses (``governed_paper_cvar_budget_exhausted_at_fill``), and a fill outside every bound, or with a candidate
        equity that is not positive (C-20: a negative unit never proves a fraction of it), is refused as unproven. A
        refusal is whole, never a resize, and never reaches a reduction, a close or a protective close-only fill.
        """

        if not self.risk_bounds:
            return None
        stop = self._entry_stop(order, post_quantity, price)
        if stop is None:
            return "governed_paper_open_risk_unproven_at_fill"
        sign = 1 if post_quantity > 0 else -1
        cost = (self.fee_bps + self.floor) / _BPS
        exit_price = stop if sign * (mark_price - stop) > 0 else mark_price
        risk = abs(post_quantity) * sign * (mark_price - exit_price) + abs(post_quantity) * exit_price * cost
        if risk > HISTORICAL_EXECUTION_OPEN_RISK_CAP * equity:
            return "governed_paper_open_risk_exceeded_at_fill"
        index = bisect.bisect_right(self.cvar_starts, time_ns) - 1
        if index < 0 or time_ns >= self.cvar_bounds[index][1] or equity <= 0:
            return "governed_paper_cvar_unproven_at_fill"
        unit = self.cvar_bounds[index][2] if sign > 0 else self.cvar_bounds[index][3]
        if unit * abs(post_quantity) * mark_price >= HISTORICAL_EXECUTION_CVAR_BUDGET * equity:
            return "governed_paper_cvar_budget_exhausted_at_fill"
        # the exact R-5 risk this admission measured: the Kelly fit and the opening trade read it
        self.admitted_fill_risk = risk
        return None

    def _kelly_fill_admission(self, order: object, equity: Fraction) -> str | None:
        """Schedule v8: RECORD A's Kelly reading of an exposure-increasing fill at its own R-5 stop-risk fraction (the
        risk its R-5 admission measured over its candidate equity; module docstring), on the closed trades known at the
        decision instant of its intent. A refusal reason, or None.

        Only a decision intent increases exposure (a protective attempt or a flatten child is close-only), and its
        position stays FLAT from its decision to this fill, so the trades closed by now are exactly those closed by then.
        """

        if not self.kelly_fit:
            return None
        risk = self.admitted_fill_risk
        decided = getattr(order, "decision_time_ns", None)
        if risk is None or type(decided) is not int:  # pragma: no cover - v8 measures R-5 of every decision intent
            return _KELLY_FILL_UNPROVEN
        rho = risk / equity
        known = [
            (item.realized_net_pnl, item.opening_risk)
            for item in self.trade_exact_values
            if item.knowledge_ns <= decided
        ]
        fit = historical_execution_kelly_fit(known, unknown_count=len(self.trade_exact_values) - len(known), rho=rho)
        if fit.status is HistoricalExecutionKellyStatus.PASS:
            return None
        if self._incubation_kelly_excepted(order, fit, known):
            return None
        return _KELLY_FILL_REFUSALS.get(fit.reason, _KELLY_FILL_UNPROVEN)

    def _incubation_window(self, time_ns: int | None) -> bool:
        return time_ns is not None and any(start <= time_ns < end for start, end in self.incubation_windows)

    def _incubation_kelly_excepted(
        self, order: object, fit: HistoricalExecutionKellyFit, known: list[tuple[Fraction, Fraction | None]]
    ) -> bool:
        """Schedule v9, KD-13: the one coverage of an incubation-basis fill's Kelly reading. It holds only when U5 is
        covered, the fill lies in a fill window, the reading is BLOCKED by ``KELLY_RATIO_UNDEFINED`` alone (every defined
        component, the solvency domain and the G-window product included, passed) and no closed win and closed loss are
        both known at the intent's decision instant (class completion ends the coverage for good)."""

        if (
            not self.incubation_kelly_covered
            or getattr(order, "decision_sequence", None) not in self.incubation_decisions
        ):
            return False
        if not self._incubation_window(self.admitting_fill_ns):
            return False
        if fit.failures or fit.blocks != (_INCUBATION_RATIO_UNDEFINED,):
            return False
        return not (any(net > 0 for net, _ in known) and any(net < 0 for net, _ in known))

    def _incubation_fill_admission(  # noqa: PLR0913 - the order and the fill's own exact facts
        self, order: object, post_quantity: Fraction, mark_price: Fraction, equity: Fraction, time_ns: int
    ) -> str | None:
        """Schedule v9: an incubation-basis intent fills only inside a fill window of the one incubation authority and
        within ``W_INC`` of its candidate equity (module docstring). A refusal reason, or None."""

        if getattr(order, "decision_sequence", None) not in self.incubation_decisions:
            return None
        if not self._incubation_window(time_ns):
            return "governed_paper_incubation_fill_not_permitted"
        if abs(post_quantity) * mark_price > HISTORICAL_EXECUTION_INCUBATION_EXPOSURE_CAP * equity:
            return "governed_paper_incubation_envelope_exceeded_at_fill"
        return None

    def _entry_stop(self, order: object, post_quantity: Fraction, price: Fraction) -> Fraction | None:
        """The R-1 stop of an exposure-increasing fill's post-fill position: the one an opening fill arms, or the armed
        milestone-0 stop of the open excursion; None without a policy v2 or an ATR reading (no R-1 stop is proven)."""

        pm = self.pm
        if pm is None or pm.initial_stop is None:
            return None
        sign = 1 if post_quantity > 0 else -1
        if self.position.quantity == 0:
            reading = self.entry_readings.get(getattr(order, "intent_id", ""))
            if reading is None or reading.value is None:
                return None
            return price - sign * pm.stop_distance(STOP_ATR_MULTIPLE * reading.value, price)
        protection = self.protection
        if protection is None or protection.sign != sign:
            return None
        return protection.levels[0][3]


class _ProtectivePlanSimulation(_GovernedPaperSimulation):
    """The governed re-run under schedule v11: policy v3's position schedule from obligation to fill
    (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1, module docstring).

    Everything here overrides a hook of the one simulation. The declared plan supplies proven triggers, risk-state bounds,
    reference ADVs, liquidity windows and request bounds; the position, the fills and every obligation are its own.
    """

    def __init__(self, *, schedule: HistoricalExecutionAdmissionSchedule, **arguments: object) -> None:
        super().__init__(schedule=schedule, **arguments)
        plan = schedule.protective_plan
        if plan is None or self.numbers is None:  # canonicalization and the version pairing refuse both
            raise _EconomicFailure("protective_state_inconsistent")
        self.plan_triggers = plan.triggers
        self.trigger_times = [item.time_ns for item in plan.triggers]
        self.state_steps = plan.state_steps
        self.state_coordinates = [
            (item.time_ns, item.order is not HistoricalExecutionProofOrder.BEFORE_FILLS) for item in plan.state_steps
        ]
        self.reference_advs = plan.reference_advs
        self.reference_starts = [item.from_ns for item in plan.reference_advs]
        self.liquidity_windows = plan.liquidity_windows
        self.liquidity_starts = [item.window_start_ns for item in plan.liquidity_windows]
        self.request_bounds = {(item.time_ns, item.book_record_digest, item.side): item for item in plan.request_bounds}
        self.protective_authorities = [item.authority_digest for item in schedule.protective_windows]
        # The decision book of an instant: the latest visible one by event time, then sequence (the valuation rule).
        self.book_best: list[_Book] = []
        for book in self.books:
            best = self.book_best[-1] if self.book_best else None
            key = (book.record.event_time_ns, book.record.sequence_id)
            self.book_best.append(
                book if best is None or key > (best.record.event_time_ns, best.record.sequence_id) else best
            )
        self.position_schedule: HistoricalProtectiveScheduleState | None = None
        self.schedule_id = ""
        self.schedule_event_count = 0
        self.schedule_obligations: dict[HistoricalProtectiveObligationKind, str] = {}
        self.schedule_child_count = 0
        self.executing_child: _ScheduleChild | None = None
        self.child_after = -1  # a refusal at execution: the next nonurgent child follows only from a later instant
        self.refused_remainder: Fraction | None = None  # the remainder whose splitting-gate refusal is on record
        self.impact_pause_until: int | None = 0  # None: evidence of a fill's impact is missing, so no end is known
        self.next_book_check = -1
        self.filled_ns = -1  # the latest nanosecond with a fill, and the magnitude of the position before its first one
        self.quantity_before_fills = Fraction(0)
        # A proof acts at its own coordinate, so each one opens a transition there (inert while the position is FLAT).
        for item in plan.triggers:
            self._wake(item.time_ns, item.order)
        for item in plan.state_steps:
            if item.kill_switch_acting or item.system_state_acting:
                self._wake(item.time_ns, item.order)

    def _wake(self, time_ns: int, order: HistoricalExecutionProofOrder) -> None:
        if order is HistoricalExecutionProofOrder.BEFORE_FILLS:
            self._push_protective(time_ns, _CURRENT_PROTECTION)
        else:
            self._protective_step(time_ns)

    # -- declared facts --

    def _proven_states(self, time_ns: int, transition: str) -> tuple[int, int]:
        at = (time_ns, transition == _AFTER_FILLS_TRANSITION)
        index = bisect.bisect_right(self.state_coordinates, at) - 1
        if index < 0:
            return 0, 0
        step = self.state_steps[index]
        if self.state_coordinates[index] == at:
            return step.kill_switch_acting, step.system_state_acting
        return step.kill_switch_after, step.system_state_after

    def _reference_adv(self, time_ns: int) -> HistoricalExecutionReferenceAdv | None:
        index = bisect.bisect_right(self.reference_starts, time_ns) - 1
        return self.reference_advs[index] if index >= 0 else None

    def _participation_rate(self, time_ns: int) -> Fraction:
        """PI-6: the full rate only inside a proven liquidity window."""

        index = bisect.bisect_right(self.liquidity_starts, time_ns) - 1
        proven = index >= 0 and time_ns < self.liquidity_windows[index].window_end_ns
        numbers = self.numbers
        return numbers.participation_rate if proven else numbers.participation_rate_crisis_or_unknown  # type: ignore[union-attr]

    def _protective_authority(self, time_ns: int) -> str:
        """The digest of the DEC-1 window covering ``time_ns``, or "" when none does."""

        index = bisect.bisect_right(self.protective_starts, time_ns) - 1
        covered = index >= 0 and time_ns < self.protective_windows[index][1]
        return self.protective_authorities[index] if covered else ""

    def _triggers_at(
        self, protection: _Protection, time_ns: int, transition: str
    ) -> list[HistoricalExecutionTriggerProof]:
        """The triggers one transition processes, in CO-4's order: the proofs that act in it and, at the opening of the
        excursion, every earlier one whose level is still held."""

        before = HistoricalExecutionProofOrder.BEFORE_FILLS
        low = bisect.bisect_left(self.trigger_times, time_ns)
        high = bisect.bisect_right(self.trigger_times, time_ns)
        if transition == _BEFORE_FILLS_TRANSITION:
            found = [item for item in self.plan_triggers[low:high] if item.order is before]
        else:
            found = [item for item in self.plan_triggers[low:high] if item.order is not before]
            if protection.opened_at == time_ns:
                found.extend(
                    item
                    for item in self.plan_triggers[:high]
                    if (item.time_ns < time_ns or item.order is before)
                    and (item.held_until_ns is None or time_ns < item.held_until_ns)
                )
        kinds = list(HistoricalProtectiveObligationKind)
        return sorted(found, key=lambda item: (kinds.index(item.trigger_kind), item.proof_digest))

    # -- the position schedule --

    def _schedule_transition(self, protection: _Protection, time_ns: int, transition: str) -> None:
        for trigger in self._triggers_at(protection, time_ns, transition):
            self._apply_trigger(protection, trigger, time_ns, transition)
        schedule = self.position_schedule
        if schedule is None or protection.obligation is not None:
            return  # an outstanding v1 obligation keeps the one in-flight place until it closes the position (FC-8)
        if any(kind in schedule.opened for kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS):
            self._derive_flatten(protection, schedule, time_ns, transition)
            return
        self._derive_nonurgent(protection, schedule, time_ns, transition)
        self._push_next_book_check(protection, schedule, time_ns)

    def _apply_trigger(
        self, protection: _Protection, trigger: HistoricalExecutionTriggerProof, time_ns: int, transition: str
    ) -> None:
        """One trigger: a repeat of an open kind adds nothing (RD-5), a reduction under a requirement of full closure is
        covered (FC-2), and every other one opens the schedule or joins it."""

        kind, schedule = trigger.trigger_kind, self.position_schedule
        if schedule is not None and kind in schedule.opened:
            return
        if kind in HISTORICAL_PROTECTIVE_REDUCTION_KINDS:
            covering = [] if protection.obligation is None else [protection.obligation.obligation_id]
            covering.extend(
                self.schedule_obligations[item]
                for item in (*HISTORICAL_PROTECTIVE_INTEGRITY_KINDS, *HISTORICAL_PROTECTIVE_CLOSURE_KINDS)
                if schedule is not None and item in schedule.opened
            )
            if covering:
                self._schedule_event(
                    protection,
                    HistoricalExecutionScheduleEventKind.COVERED,
                    time_ns,
                    transition,
                    trigger=trigger,
                    covering=tuple(covering),
                )
                return
        obligation_id = _derived_id(
            "protective_schedule_obligation",
            self.run_digest,
            protection.protection_id,
            kind.value,
            trigger.proof_digest,
            time_ns,
        )
        adv = self._reference_adv(time_ns)
        frozen = None if adv is None or adv.adv is None else Fraction(adv.adv)
        quantity = abs(self.position.quantity)
        parents = [quantity]
        if (
            trigger.order is HistoricalExecutionProofOrder.UNPROVEN
            and trigger.time_ns == time_ns == self.filled_ns
            and self.quantity_before_fills not in (0, quantity)
        ):
            parents.insert(0, self.quantity_before_fills)
        opening = schedule is None
        if schedule is None:
            schedule = HistoricalProtectiveScheduleState(
                self.numbers,  # type: ignore[arg-type]
                anchor_ns=time_ns,
                quantity=quantity,
                reference=tuple(parents),
            )
            self.position_schedule = schedule
            self.schedule_id = _derived_id(
                "protective_schedule", self.run_digest, protection.protection_id, obligation_id
            )
        starts = schedule.starts_a_reference(kind)
        schedule.add(kind, time_ns=time_ns, adv=frozen, parents=tuple(parents))
        self.schedule_obligations[kind] = obligation_id
        self._schedule_event(
            protection,
            HistoricalExecutionScheduleEventKind.OPENED if opening else HistoricalExecutionScheduleEventKind.JOINED,
            time_ns,
            transition,
            trigger=trigger,
            obligation_id=obligation_id,
            deadline_ns=schedule.deadline(kind),
            adv=adv if starts else None,
            starts_a_reference=starts,
        )

    def _schedule_event(  # noqa: PLR0913 - the content of one event
        self,
        protection: _Protection,
        kind: HistoricalExecutionScheduleEventKind,
        time_ns: int,
        transition: str,
        *,
        trigger: HistoricalExecutionTriggerProof | None = None,
        obligation_id: str = "",
        covering: tuple[str, ...] = (),
        deadline_ns: int | None = None,
        adv: HistoricalExecutionReferenceAdv | None = None,
        starts_a_reference: bool = False,
    ) -> None:
        schedule = self.position_schedule
        reference = schedule.references[-1] if schedule is not None and starts_a_reference else None
        gate = None
        if reference is not None:
            gate = {
                False: HistoricalExecutionSplittingGate.DOES_NOT_APPLY,
                True: HistoricalExecutionSplittingGate.APPLIES,
                None: HistoricalExecutionSplittingGate.UNPROVEN,
            }[reference.exceeds(self.numbers.splitting_parent_ratio)]  # type: ignore[union-attr]
        closed = Fraction(0) if schedule is None else schedule.closed
        consumed = Fraction(0) if schedule is None else schedule.consumed
        record = HistoricalExecutionScheduleEvent(
            protection_id=protection.protection_id,
            event_sequence=self.schedule_event_count,
            event_kind=kind,
            schedule_id=self.schedule_id,
            time_ns=time_ns,
            transition=transition,
            obligation_kind=None if trigger is None else trigger.trigger_kind,
            obligation_id=obligation_id,
            trigger_proof_digest="" if trigger is None else trigger.proof_digest,
            deadline_ns=None if deadline_ns is None else _wire_int(deadline_ns, "protective_deadline_ns"),
            covering_obligation_ids=covering,
            reference_quantities=()
            if reference is None
            else tuple(_amount(item, "reference_quantity") for item in reference.parents),
            reference_adv=None if adv is None else adv.adv,
            reference_adv_reading_digest="" if adv is None else adv.reading_digest,
            splitting_gate=gate,
            closed_quantity=_amount(closed, "closed_quantity"),
            consumed_quantity=_amount(consumed, "consumed_quantity"),
            remaining_quantity=_amount(abs(self.position.quantity), "remaining_quantity"),
            event_digest="",
        )
        self.schedule_event_count += 1
        self.ledgers.schedule_events.append(_sealed(record, "event_digest"))  # type: ignore[arg-type]

    # -- children --

    def _gate_refusal(self, schedule: HistoricalProtectiveScheduleState) -> str | None:
        """EX-10 for an execution admission: an unproven gate of any started reference, then one that applies."""

        gates = schedule.splitting_gates()
        if None in gates:
            return "governed_paper_protective_refused:CAP_UNPROVEN:splitting_gate"
        return "governed_paper_protective_refused:ENGINE_UNREPRESENTABLE:splitting_gate" if True in gates else None

    def _derive_flatten(
        self, protection: _Protection, schedule: HistoricalProtectiveScheduleState, time_ns: int, transition: str
    ) -> None:
        """One attempt of the proven integrity class: the whole remainder, on an independently authenticated book only.

        No size limit, participation cap or impact pause cuts or delays it (IR-5, EX-9). The splitting gate decides its
        admission: a blocked attempt is recorded once per remainder, because the gate's answer never changes.
        """

        if (
            not self._in_flatten_window(time_ns)
            or self._busy(time_ns)
            or (self.child_resume_at is not None and time_ns < self.child_resume_at)
        ):
            return
        gate = self._gate_refusal(schedule)
        if gate is not None and self.refused_remainder == schedule.remaining:
            return
        book = self._decision_book(time_ns)
        usable = book is not None and 0 < book.bid < book.ask
        self._issue_schedule_child(
            protection,
            schedule,
            time_ns,
            transition,
            requested=schedule.remaining,
            book=book if usable else None,
            refusal=gate,
        )

    def _derive_nonurgent(
        self, protection: _Protection, schedule: HistoricalProtectiveScheduleState, time_ns: int, transition: str
    ) -> None:
        """At most one nonurgent child: the least of the demand, the remainder, every participation allowance and the
        strict request bound, truncated to the grid (EX-6, EX-7).

        None is derived before a proof of the same nanosecond that has no order against it. Which of the two comes first is
        unproven, and the child would take the one in-flight place from the class the proof opens (CO-4, CO-5).
        """

        if (
            self._busy(time_ns)
            or time_ns <= self.child_after
            or (self.child_resume_at is not None and time_ns < self.child_resume_at)
            or self.impact_pause_until is None
            or time_ns < self.impact_pause_until
            or any(gate is not False for gate in schedule.splitting_gates())
            or (transition == _BEFORE_FILLS_TRANSITION and self._unordered_kinds(schedule, time_ns))
            or not self._supports_nonurgent(time_ns, transition)
        ):
            return
        demand = schedule.demand(time_ns)
        book = self._decision_book(time_ns)
        if demand <= 0 or book is None:
            return
        side = HistoricalExecutionSide.SELL if self.position.quantity > 0 else HistoricalExecutionSide.BUY
        bound = self.request_bounds.get((time_ns, book.record.record_digest, side))
        allowances = schedule.allowances(time_ns, rate=self._participation_rate(time_ns))
        if bound is None or bound.passes_below is None or allowances is None or not 0 < book.bid < book.ask:
            return
        requested = historical_protective_request(
            (demand, schedule.remaining, *allowances), strictly_below=Fraction(bound.passes_below)
        )
        if requested > 0:
            self._issue_schedule_child(protection, schedule, time_ns, transition, requested=requested, book=book)

    def _supports_nonurgent(self, time_ns: int, transition: str) -> bool:
        """CO-6, the coordinates where a nonurgent child can be derived: a book becomes visible, a trigger acts in this
        very transition, or a refused or book-rejected child may recur.

        An evaluation that another rule asks for at some other instant derives none. So no mark ever moves a child, and a
        reading of the DECISION phase never shows in the PROTECTIVE phase of its nanosecond (CO-3).
        """

        if time_ns == self.child_resume_at:
            return True
        index = bisect.bisect_left(self.book_visibilities, time_ns)
        if index < len(self.book_visibilities) and self.book_visibilities[index] == time_ns:
            return True
        before = transition == _BEFORE_FILLS_TRANSITION
        low, high = bisect.bisect_left(self.trigger_times, time_ns), bisect.bisect_right(self.trigger_times, time_ns)
        return any(
            (item.order is HistoricalExecutionProofOrder.BEFORE_FILLS) is before
            for item in self.plan_triggers[low:high]
        )

    def _unordered_kinds(
        self, schedule: HistoricalProtectiveScheduleState, time_ns: int
    ) -> list[HistoricalProtectiveObligationKind]:
        """The kinds that a proof of this nanosecond opens without an order against its other events."""

        low, high = bisect.bisect_left(self.trigger_times, time_ns), bisect.bisect_right(self.trigger_times, time_ns)
        return [
            item.trigger_kind
            for item in self.plan_triggers[low:high]
            if item.order is HistoricalExecutionProofOrder.UNPROVEN and item.trigger_kind not in schedule.opened
        ]

    def _decision_book(self, time_ns: int) -> _Book | None:
        index = bisect.bisect_right(self.book_visibilities, time_ns)
        return self.book_best[index - 1] if index else None

    def _push_next_book_check(
        self, protection: _Protection, schedule: HistoricalProtectiveScheduleState, time_ns: int
    ) -> None:
        """The next visible book opens a transition while a nonurgent child may still be demanded and admitted."""

        closing = any(kind in schedule.opened for kind in HISTORICAL_PROTECTIVE_CLOSURE_KINDS)
        half = schedule.anchor_quantity * self.numbers.reduction_fraction  # type: ignore[union-attr]
        if (not closing and schedule.closed >= half) or any(gate is not False for gate in schedule.splitting_gates()):
            return
        index = bisect.bisect_right(self.book_visibilities, time_ns)
        if index < len(self.book_visibilities) and self.next_book_check != self.book_visibilities[index]:
            self.next_book_check = self.book_visibilities[index]
            self._push_protective(self.next_book_check, protection.sequence)

    def _issue_schedule_child(  # noqa: PLR0913 - the facts one child binds
        self,
        protection: _Protection,
        schedule: HistoricalProtectiveScheduleState,
        time_ns: int,
        transition: str,
        *,
        requested: Fraction,
        book: _Book | None,
        refusal: str | None = None,
    ) -> None:
        kind = schedule.serving()
        demanded = historical_execution_risk_rational_text(schedule.demand(time_ns))
        if kind is None or demanded is None:
            raise _EconomicFailure("economic_value_out_of_representation:demanded_quantity")
        quantity = self.position.quantity
        long_position = quantity > 0
        mid = None if book is None else (book.bid + book.ask) / 2
        sequence = self.schedule_child_count
        self.schedule_child_count += 1
        record = HistoricalExecutionScheduleChild(
            child_id=_derived_id("protective_schedule_child", self.run_digest, self.schedule_id, sequence),
            protection_id=protection.protection_id,
            schedule_id=self.schedule_id,
            obligation_id=self.schedule_obligations[kind],
            obligation_kind=kind,
            child_sequence=sequence,
            attempt_time_ns=time_ns,
            transition=transition,
            position_quantity=_amount(quantity, "position_quantity"),
            demanded_quantity=demanded,
            requested_quantity=_amount(requested, "requested_quantity"),
            action=HistoricalExecutionIntentAction.CLOSE_LONG
            if long_position
            else HistoricalExecutionIntentAction.CLOSE_SHORT,
            side=HistoricalExecutionSide.SELL if long_position else HistoricalExecutionSide.BUY,
            earliest_execution_time_ns=_wire_int(time_ns + self.latency, "earliest_execution_time_ns"),
            protective_authority_digest=self._protective_authority(time_ns),
            decision_book_record_digest=None if book is None else book.record.record_digest,
            decision_mid_price=_optional_amount(mid, "decision_mid_price"),
            child_digest="",
        )
        sealed: HistoricalExecutionScheduleChild = _sealed(record, "child_digest")  # type: ignore[assignment]
        self.ledgers.children.append(sealed)
        self.child_resume_at = None
        refused = self._protective_admission(time_ns)  # DEC-1 first: without authority nothing else is asked
        if refused is not None:
            self._unmodelled(sealed, HistoricalExecutionFillOutcome.REJECTED, refused)
            self._resume_schedule_child(kind, time_ns)
            return
        if refusal is not None:
            self.refused_remainder = schedule.remaining
            self._unmodelled(sealed, HistoricalExecutionFillOutcome.REJECTED, refusal)
            return
        self._order_submitted(sealed, requested)
        execution, reason = self._select_protective_book(sealed)
        self.attempt_in_flight = True  # until its fill resolves, or, without a book before the end, to the end
        if execution is None:
            self._unfilled(sealed, reason)
            self.ledgers.pending_child = sealed
            return
        index = self.fill_index
        self.fill_index += 1
        self.schedule_fills[index] = (_ScheduleChild(sealed, requested, mid), execution)
        heapq.heappush(self.events, (execution.visibility, _PRIORITY_FILL, index))

    def _resume_schedule_child(self, kind: HistoricalProtectiveObligationKind, time_ns: int) -> None:
        """An authority refusal: the next attempt needs a later window of the authority its class needs, or never comes."""

        integrity = kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS
        start = self._next_child_instant(time_ns) if integrity else self._next_protective_window_start(time_ns)
        if start is not None and start < self.end_ns:
            self.child_resume_at = start
            self._push_protective(start, _CURRENT_PROTECTION)
        else:
            self.child_resume_at = self.end_ns

    def _admission_before_the_model(self, order: _Order, time_ns: int) -> str | None:
        """Everything a protective order is asked at its own coordinate without a quote (EX-6, EX-10, EX-18), first refusal
        named; it then never reaches the fill model. A v1 attempt needs its window alone.

        A reference that started while a child was in flight brings its gate; one whose start has no proven order against
        this instant admits no nonurgent child (CO-5).
        """

        if type(order) not in (HistoricalExecutionProtectiveAttempt, HistoricalExecutionScheduleChild):
            return None
        refused = self._protective_fill_admission(time_ns)
        if refused is not None or type(order) is not HistoricalExecutionScheduleChild:
            return refused
        nonurgent = order.obligation_kind in HISTORICAL_PROTECTIVE_NONURGENT_KINDS
        if not nonurgent:
            refused = self._flatten_fill_admission(time_ns)
            if refused is not None:
                return refused
        schedule = self.position_schedule
        if schedule is None:
            raise _EconomicFailure("protective_state_inconsistent")
        gate = self._gate_refusal(schedule)
        if gate is not None:
            return f"{gate}_at_fill"
        if nonurgent and any(schedule.starts_a_reference(kind) for kind in self._unordered_kinds(schedule, time_ns)):
            return "governed_paper_protective_refused:CAP_UNPROVEN:reference_order_at_fill"
        return None

    def _request_bound_admission(self, child: _ScheduleChild, book: _Book) -> str | None:
        """EX-9 and EX-12 for a nonurgent child: the strict request bound of this book at this instant, with the request as
        it was sent. It is read off the book, so it follows the fill model's own tests of that book."""

        time_ns = book.visibility
        if child.record.obligation_kind not in HISTORICAL_PROTECTIVE_NONURGENT_KINDS:
            return None
        bound = self.request_bounds.get((time_ns, book.record.record_digest, child.record.side))
        if bound is not None and bound.passes_below is not None and child.requested < Fraction(bound.passes_below):
            return None
        if bound is not None and bound.fails_from is not None and child.requested >= Fraction(bound.fails_from):
            return "governed_paper_protective_refused:DEPTH_CAP_EXCEEDED:request_bound_at_fill"
        return "governed_paper_protective_refused:CAP_UNPROVEN:request_bound_at_fill"

    def _execute_schedule_child(self, child: _ScheduleChild, book: _Book) -> None:
        self.executing_child = child
        reason = self._fill_core(
            child.record,
            child.requested,
            book,
            admission=lambda price, filled, visibility: self._request_bound_admission(child, book),
            close_only=True,
        )
        self.executing_child = None
        self.attempt_in_flight = False
        kind, time_ns, numbers = child.record.obligation_kind, book.visibility, self.numbers
        if numbers is None:
            raise _EconomicFailure("protective_state_inconsistent")
        if not reason and kind in HISTORICAL_PROTECTIVE_NONURGENT_KINDS:
            self._measure_impact(child, Fraction(self.ledgers.fills[-1].fill_price), time_ns)  # type: ignore[arg-type]
        if self.position.quantity == 0:  # the child closed the position: its schedule is discharged
            return
        if reason in ("governed_paper_protective_authority_missing_at_fill", _FLATTEN_AUTHORITY_REFUSAL):
            self._resume_schedule_child(kind, time_ns)
        elif reason.startswith(_GOVERNED_REASON_PREFIX):
            self.child_after = time_ns
            if kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS:
                self.refused_remainder = self.position_schedule.remaining  # type: ignore[union-attr]
        elif reason in _FLATTEN_BOOK_REJECTIONS:
            retry = _wire_int(time_ns + numbers.unusable_book_retry_ns, "protective_retry_time_ns")
            self.child_resume_at = retry
            self._push_protective(retry, _CURRENT_PROTECTION)
        # The resolved child frees the one in-flight place: the transition after this instant's fills applies every rule.
        self._protective_step(time_ns)

    def _measure_impact(self, child: _ScheduleChild, price: Fraction, time_ns: int) -> None:
        """PI-7 for one nonurgent child fill: an impact strictly above the ratio pauses further ones for the period, those
        of a later excursion included."""

        numbers = self.numbers
        if child.decision_mid is None or numbers is None:
            self.impact_pause_until = None
        elif self.impact_pause_until is not None and (
            historical_protective_impact(price, child.decision_mid) > numbers.impact_pause_ratio
        ):
            self.impact_pause_until = max(self.impact_pause_until, time_ns + numbers.impact_pause_ns)

    # -- the position behind the schedule --

    def _apply(
        self,
        fill: HistoricalExecutionFill,
        fee: HistoricalExecutionFeeCashflow,
        transition: _Transition,
        fee_amount: Fraction,
        time_ns: int,
    ) -> None:
        if self.filled_ns != time_ns:
            self.filled_ns, self.quantity_before_fills = time_ns, abs(transition.prior.quantity)
        schedule = self.position_schedule
        # Every verified close-only fill counts once in C, and a v2 child's in F as well. No other fill can follow the
        # opening of a schedule: the governed admission refuses every same-side add of an open position (OB-4).
        if schedule is not None:
            if abs(transition.post.quantity) >= abs(transition.prior.quantity):
                raise _EconomicFailure("protective_state_inconsistent")
            schedule.record_fill(transition.closed_quantity, child=self.executing_child is not None)
            if schedule.remaining != abs(transition.post.quantity):
                raise _EconomicFailure("protective_state_inconsistent")
        super()._apply(fill, fee, transition, fee_amount, time_ns)

    def _close_protection(self, fill: HistoricalExecutionFill, time_ns: int) -> None:
        protection = self.protection
        super()._close_protection(fill, time_ns)
        if self.position_schedule is not None and protection is not None:
            self._schedule_event(protection, HistoricalExecutionScheduleEventKind.DISCHARGED, time_ns, _FILL_TRANSITION)
        # A later opening fill starts a new excursion with a schedule and a budget of its own.
        self.position_schedule, self.schedule_id, self.schedule_obligations = None, "", {}
        self.schedule_event_count, self.child_after, self.child_resume_at = 0, -1, None
        self.refused_remainder, self.next_book_check = None, -1


class _OwnHistorySimulation(_ProtectivePlanSimulation):
    """The governed re-run under schedule v12: schedule v11's own, observed (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1).

    Every method here calls the one it overrides and records what it did. None changes a state the engine reads.
    """

    def __init__(self, **arguments: object) -> None:
        self.orders: list[HistoricalExecutionOrderObservation] = []
        self.order_places: dict[str, int] = {}
        self.order_events = 0
        self.waiting: tuple[int, int] | None = None  # the intent without a book: its place, and the close of its window
        self.equity_path: list[HistoricalExecutionEquityPoint] = []
        # Behind the last point of the path: the exact position, and the latest publication of a settlement booked by it.
        self.path_position = _FLAT
        self.path_known_ns = 0
        super().__init__(**arguments)  # type: ignore[arg-type]

    def own_history_facts(
        self,
    ) -> tuple[tuple[HistoricalExecutionOrderObservation, ...], tuple[HistoricalExecutionEquityPoint, ...]]:
        return tuple(self.orders), tuple(self.equity_path)

    def _phase(self) -> str:
        # the initial valuation precedes every event: it opens the first phase of the start
        return HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES[max(self.event_priority, _PRIORITY_FUNDING)]

    # -- order observations --

    def _order_event(self) -> int:
        self.order_events += 1
        return self.order_events - 1

    def _order_submitted(self, order: _Order, requested: Fraction) -> None:
        window: tuple[int, int] | None = None
        if type(order) is HistoricalExecutionIntent:
            kind, submitted, authority = HistoricalExecutionOrderKind.DECISION_INTENT, order.decision_time_ns, ""
            identity = (order.intent_id, order.intent_digest, order.decision_digest)
            index = self._window_index(submitted)
            if index is not None:
                window = (self.windows[index].start, self.windows[index].end)
        elif type(order) in (HistoricalExecutionProtectiveAttempt, HistoricalExecutionScheduleChild):
            submitted = order.attempt_time_ns  # type: ignore[union-attr]
            authority = self._protective_authority(submitted)
            if type(order) is HistoricalExecutionScheduleChild:
                kind = HistoricalExecutionOrderKind.SCHEDULE_CHILD
                identity = (order.child_id, order.child_digest, order.obligation_id)
            else:
                kind = HistoricalExecutionOrderKind.PROTECTIVE_ATTEMPT
                identity = (order.attempt_id, order.attempt_digest, order.obligation_id)  # type: ignore[union-attr]
            if self._in_protective_window(submitted):
                window = self.protective_windows[bisect.bisect_right(self.protective_starts, submitted) - 1]
        else:
            raise _EconomicFailure("order_kind_unsupported")
        # every order that got here passed a window and asks for something, once
        if window is None or requested <= 0 or identity[0] in self.order_places:
            raise _EconomicFailure("order_submission_inconsistent")
        self.order_places[identity[0]] = len(self.orders)
        self.orders.append(
            HistoricalExecutionOrderObservation(
                submission_sequence=len(self.orders),
                order_kind=kind,
                order_id=identity[0],
                order_digest=identity[1],
                source_digest=identity[2],
                authority_digest=authority,
                authority_start_ns=window[0],
                authority_end_ns=window[1],
                submitted_ns=submitted,
                submitted_phase=self._phase(),
                submitted_event=self._order_event(),
                requested_quantity=requested,
            )
        )

    def _order_window_closes(self, closes_ns: int) -> None:
        if closes_ns < self.end_ns:  # the evaluation end closes no window: the intent stays unresolved
            self.waiting = (len(self.orders) - 1, closes_ns)

    def _order_ends(  # noqa: PLR0913 - the facts of one end
        self,
        place: int,
        end_ns: int,
        phase: str,
        outcome: HistoricalExecutionFillOutcome,
        reason: str,
        filled: Fraction,
        *,
        without_a_book: bool = False,
    ) -> None:
        order = self.orders[place]
        if order.end_ns is not None:
            raise _EconomicFailure("order_ended_twice")
        self.orders[place] = replace(
            order,
            end_ns=end_ns,
            end_phase=phase,
            end_event=self._order_event(),
            outcome=outcome,
            reason=reason,
            filled_quantity=filled,
            without_a_book=without_a_book,
        )

    def _protective_event(self, time_ns: int, index: int) -> None:
        if self.waiting is not None and self.waiting[1] <= time_ns:
            # the engine wakes where the window closes, before any rule or decision of that instant
            (place, closed), self.waiting = self.waiting, None
            self._order_ends(
                place,
                closed,
                HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES[_PRIORITY_PROTECTIVE],
                HistoricalExecutionFillOutcome.UNFILLED,
                "window_closed_without_an_eligible_book",
                Fraction(0),
                without_a_book=True,
            )
        super()._protective_event(time_ns, index)

    def _fill_core(
        self,
        order: _Order,
        requested: Fraction,
        book: _Book,
        *,
        admission: Callable[[Fraction, Fraction, int], str | None],
        close_only: bool,
    ) -> str:
        position, recorded = self.position.quantity, len(self.ledgers.fills)
        reason = super()._fill_core(order, requested, book, admission=admission, close_only=close_only)
        fill = self.ledgers.fills[recorded]
        place = self.order_places.get(fill.intent_id)
        if place is None:  # an order executes only after its submission
            raise _EconomicFailure("order_submission_inconsistent")
        filled = abs(self.position.quantity - position)
        self._order_ends(place, book.visibility, self._phase(), fill.outcome, fill.reason, filled)
        return reason

    # -- the equity path --

    def _valuation(self, kind: HistoricalExecutionValuationKind, time_ns: int, trigger: str | None) -> None:
        self._follow_marks(time_ns)
        super()._valuation(kind, time_ns, trigger)
        if kind is HistoricalExecutionValuationKind.FUNDING_SETTLEMENT:
            self.path_known_ns = max(self.path_known_ns, self.settlements[-1][1])
        self.path_position = self.position
        booked = (self.realized, self.fees, self.funding_total)
        self._equity_point(HistoricalExecutionEquityPointKind(kind.value), time_ns, self._phase(), booked)

    def _follow_marks(self, time_ns: int) -> None:
        """The path of an open position between the last valuation and this one: every publication that changes its mark, and
        the instant a mark goes stale. What is visible at a nanosecond opens it, so a publication at ``time_ns`` has a point of
        its own before a later phase, and none beside a settlement, whose valuation reads it already."""

        if not self.equity_path or self.path_position.quantity == 0:
            return
        last = self.equity_path[-1]
        booked, phase = (last.realized_gross, last.fees, last.funding), HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES[0]
        through = time_ns - 1 if self.event_priority == _PRIORITY_FUNDING else time_ns
        reached = last.time_ns
        index = bisect.bisect_right(self.mark_visibilities, reached)
        mark = self.mark_best[index - 1]  # an open position was valued at a mark
        while True:
            published = self.mark_visibilities[index] if index < len(self.mark_visibilities) else None
            stale = mark.record.event_time_ns + self.policy.max_mark_staleness_ns + 1
            if reached < stale <= through and (published is None or stale < published):
                self._equity_point(HistoricalExecutionEquityPointKind.MARK_STALE, stale, phase, booked)
                reached = stale
            if published is None or published > through:
                return
            index = bisect.bisect_right(self.mark_visibilities, published)
            if self.mark_best[index - 1] is not mark:
                mark, reached = self.mark_best[index - 1], published
                self._equity_point(HistoricalExecutionEquityPointKind.MARK, published, phase, booked)

    def _equity_point(
        self,
        kind: HistoricalExecutionEquityPointKind,
        time_ns: int,
        phase: str,
        booked: tuple[Fraction, Fraction, Fraction],
    ) -> None:
        """One point: the booked amounts and the position behind the path, valued by the engine's own fresh-mark rule."""

        (realized, fees, funding), position = booked, self.path_position
        mark = None if position.quantity == 0 else self._fresh_mark(time_ns)
        valued = position.quantity == 0 or mark is not None
        unrealized = position.unrealized(None if mark is None else mark.price) if valued else None
        self.equity_path.append(
            HistoricalExecutionEquityPoint(
                kind=kind,
                time_ns=time_ns,
                phase=phase,
                position_quantity=position.quantity,
                equity=None if unrealized is None else self.initial_equity + realized - fees + funding + unrealized,
                realized_gross=realized,
                fees=fees,
                funding=funding,
                unrealized=unrealized,
                mark_record_digest=None if mark is None else mark.record.record_digest,
                mark_event_ns=None if mark is None else mark.record.event_time_ns,
                known_from_ns=max(time_ns, self.path_known_ns),
            )
        )


def _canonical_rational(text: object, field_name: str, *, at_most_one: bool) -> None:
    """A canonical exact rational text: ``str(Fraction(text)) == text``, non-negative (and at most 1 when asked)."""

    if type(text) is not str or not text or len(text) > 256 or text.strip() != text:
        raise _fail(f"admission_schedule_malformed:{field_name}")
    try:
        value = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise _fail(f"admission_schedule_malformed:{field_name}") from exc
    if str(value) != text or value < 0 or (at_most_one and value > 1):
        raise _fail(f"admission_schedule_malformed:{field_name}")


def _canonical_sizing_bounds(value: HistoricalExecutionAdmissionSchedule) -> None:
    """Schema v5's exposure envelopes (ordered, disjoint) and depth caps (unique, ordered); none on another schema."""

    envelopes, caps = value.exposure_envelopes, value.depth_caps
    if type(envelopes) is not tuple or type(caps) is not tuple:
        raise _fail("admission_schedule_malformed:sizing_bounds")
    if value.schema_version not in _SIZING_BOUND_SCHEDULES and (envelopes or caps):
        raise _fail("admission_schedule_malformed:sizing_bounds_need_schema_v5")
    previous_end: int | None = None
    for envelope in envelopes:
        if type(envelope) is not HistoricalExecutionExposureEnvelope:
            raise _fail("admission_schedule_malformed:exposure_envelope")
        for name in ("window_start_ns", "window_end_ns"):
            if not historical_execution_wire_int_is_valid(getattr(envelope, name), minimum=0):
                raise _fail(f"admission_schedule_malformed:exposure_envelope_{name}")
        if envelope.window_end_ns <= envelope.window_start_ns:
            raise _fail("admission_schedule_invalid:exposure_envelope_empty")
        if previous_end is not None and envelope.window_start_ns < previous_end:
            raise _fail("admission_schedule_invalid:exposure_envelopes_not_ordered_disjoint")
        _canonical_rational(envelope.max_exposure_fraction, "max_exposure_fraction", at_most_one=True)
        previous_end = envelope.window_end_ns
    previous_key: tuple[str, str] | None = None
    for cap in caps:
        if type(cap) is not HistoricalExecutionDepthCap or type(cap.side) is not HistoricalExecutionSide:
            raise _fail("admission_schedule_malformed:depth_cap")
        digest = cap.book_record_digest
        if type(digest) is not str or len(digest) != 64 or not all(char in "0123456789abcdef" for char in digest):
            raise _fail("admission_schedule_malformed:depth_cap_book_record_digest")
        _canonical_rational(cap.max_order_quantity, "max_order_quantity", at_most_one=False)
        key = (digest, cap.side.value)
        if previous_key is not None and key <= previous_key:
            raise _fail("admission_schedule_invalid:depth_caps_not_ordered_unique")
        previous_key = key


def _canonical_protective_ledger_bounds(value: HistoricalExecutionAdmissionSchedule) -> None:
    """Schema v6's exposure halt and flatten windows (ordered, disjoint, each at or after the halt); none on another
    schema."""

    halt, windows = value.exposure_halt_from_ns, value.flatten_windows
    if type(windows) is not tuple:
        raise _fail("admission_schedule_malformed:flatten_windows")
    if value.schema_version not in _PROTECTIVE_LEDGER_SCHEDULES and (halt is not None or windows):
        raise _fail("admission_schedule_malformed:protective_ledger_bounds_need_schema_v6")
    if halt is not None and not historical_execution_wire_int_is_valid(halt, minimum=0):
        raise _fail("admission_schedule_malformed:exposure_halt_from_ns")
    previous_end: int | None = None
    for window in windows:
        if type(window) is not HistoricalExecutionFlattenWindow:
            raise _fail("admission_schedule_malformed:flatten_window")
        for name in ("window_start_ns", "window_end_ns"):
            if not historical_execution_wire_int_is_valid(getattr(window, name), minimum=0):
                raise _fail(f"admission_schedule_malformed:flatten_{name}")
        digest = window.authority_digest
        if type(digest) is not str or len(digest) != 64 or not all(char in "0123456789abcdef" for char in digest):
            raise _fail("admission_schedule_malformed:flatten_authority_digest")
        if window.window_end_ns <= window.window_start_ns:
            raise _fail("admission_schedule_invalid:flatten_window_empty")
        if previous_end is not None and window.window_start_ns < previous_end:
            raise _fail("admission_schedule_invalid:flatten_windows_not_ordered_disjoint")
        if halt is None or window.window_start_ns < halt:  # a flatten child acts only where no exposure can increase
            raise _fail("admission_schedule_invalid:flatten_window_before_the_exposure_halt")
        previous_end = window.window_end_ns


def historical_execution_risk_rational_text(value: Fraction) -> str | None:
    """The canonical exact text (``str(Fraction)``) of a v7 unit CVaR99*, or None when either part exceeds the bound's
    digit limit (such a value is never declared: its fill stays unproven).

    A CVaR99* is a signed loss estimate (RECORD B C-3, C-5, C-8): a negative value, a tail expected gain, is exact and
    valid, never unrepresentable. The limit counts the decimal digits of the absolute numerator and of the denominator,
    never the sign.
    """

    if type(value) is not Fraction:
        return None
    # a part of at most the limit's decimal digits is below 10^limit; the comparison needs no int-to-text conversion
    if abs(value.numerator) >= _RISK_RATIONAL_BOUND or value.denominator >= _RISK_RATIONAL_BOUND:
        return None
    return str(value)


def _risk_rational_part(part: str) -> bool:
    """One unsigned part of a v7 rational text: 1 to the digit limit of ASCII decimal digits (checked before parsing)."""

    return 0 < len(part) <= _RISK_RATIONAL_DIGITS and part.isascii() and part.isdigit()


def _canonical_risk_rational(text: object, field_name: str) -> None:
    """A canonical exact signed rational text (``str(Fraction(text)) == text``) of at most the v7 digit limit per part.

    The shape is checked before any parse: an optional ``-``, then ASCII digits, then an optional ``/`` and ASCII
    digits, each part at most the digit limit (the sign is not a digit). Canonical equality then refuses ``-0``, leading
    zeros, ``/1`` and a reducible fraction; a zero denominator is malformed.
    """

    if type(text) is not str:
        raise _fail(f"admission_schedule_malformed:{field_name}")
    numerator, slash, denominator = (text[1:] if text.startswith("-") else text).partition("/")
    if not _risk_rational_part(numerator) or (slash and not _risk_rational_part(denominator)):
        raise _fail(f"admission_schedule_malformed:{field_name}")
    try:
        value = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise _fail(f"admission_schedule_malformed:{field_name}") from exc
    if str(value) != text:
        raise _fail(f"admission_schedule_malformed:{field_name}")


def _canonical_risk_bounds(value: HistoricalExecutionAdmissionSchedule) -> None:
    """Schema v7's CVaR bounds (ordered, disjoint windows of canonical exact signed rationals), which schema v8 carries
    too; none on another schema. Schema v7 or v8 may declare none: every exposure-increasing fill is then refused as
    unproven."""

    bounds = value.cvar_bounds
    if type(bounds) is not tuple:
        raise _fail("admission_schedule_malformed:cvar_bounds")
    if value.schema_version not in _RISK_BOUND_SCHEDULES and bounds:
        raise _fail("admission_schedule_malformed:cvar_bounds_need_schema_v7")
    previous_end: int | None = None
    for bound in bounds:
        if type(bound) is not HistoricalExecutionCvarBound:
            raise _fail("admission_schedule_malformed:cvar_bound")
        for name in ("window_start_ns", "window_end_ns"):
            if not historical_execution_wire_int_is_valid(getattr(bound, name), minimum=0):
                raise _fail(f"admission_schedule_malformed:cvar_bound_{name}")
        if bound.window_end_ns <= bound.window_start_ns:
            raise _fail("admission_schedule_invalid:cvar_bound_empty")
        if previous_end is not None and bound.window_start_ns < previous_end:
            raise _fail("admission_schedule_invalid:cvar_bounds_not_ordered_disjoint")
        _canonical_risk_rational(bound.long_unit_cvar, "long_unit_cvar")
        _canonical_risk_rational(bound.short_unit_cvar, "short_unit_cvar")
        previous_end = bound.window_end_ns


def _canonical_digest_text(value: object, field_name: str) -> None:
    if type(value) is not str or len(value) != 64 or not all(char in "0123456789abcdef" for char in value):
        raise _fail(f"admission_schedule_malformed:{field_name}")


def _canonical_instants(record: object, names: Sequence[str], prefix: str) -> None:
    for name in names:
        if not historical_execution_wire_int_is_valid(getattr(record, name), minimum=0):
            raise _fail(f"admission_schedule_malformed:{prefix}_{name}")


def _canonical_protective_plan(value: HistoricalExecutionAdmissionSchedule) -> None:
    """The protective plan of schemas v11 and v12: every record of its exact type, every tuple strictly increasing in its own
    key, every quantity a canonical exact rational; required by those two and refused on every other schema."""

    plan = value.protective_plan
    if value.schema_version not in _PLAN_SCHEDULES:
        if plan is not None:
            raise _fail("admission_schedule_malformed:protective_plan_needs_schema_v11")
        return
    if type(plan) is not HistoricalExecutionProtectivePlan or any(
        type(getattr(plan, item.name)) is not tuple for item in fields(HistoricalExecutionProtectivePlan)
    ):
        raise _fail("admission_schedule_malformed:protective_plan")
    before = HistoricalExecutionProofOrder.BEFORE_FILLS
    kinds = list(HistoricalProtectiveObligationKind)
    keys: list[tuple[object, ...]] = []

    def ordered(name: str) -> None:
        if any(later <= earlier for earlier, later in zip(keys, keys[1:], strict=False)):  # type: ignore[operator]
            raise _fail(f"admission_schedule_invalid:{name}_not_strictly_increasing")
        keys.clear()

    for trigger in plan.triggers:
        if (
            type(trigger) is not HistoricalExecutionTriggerProof
            or type(trigger.trigger_kind) is not HistoricalProtectiveObligationKind
            or type(trigger.order) is not HistoricalExecutionProofOrder
        ):
            raise _fail("admission_schedule_malformed:protective_trigger")
        _canonical_instants(trigger, ("time_ns",), "protective_trigger")
        _canonical_digest_text(trigger.proof_digest, "protective_trigger_proof_digest")
        if trigger.held_until_ns is not None:
            _canonical_instants(trigger, ("held_until_ns",), "protective_trigger")
            if trigger.held_until_ns < trigger.time_ns:
                raise _fail("admission_schedule_invalid:protective_trigger_held_until_before_its_proof")
        keys.append(
            (trigger.time_ns, trigger.order is not before, kinds.index(trigger.trigger_kind), trigger.proof_digest)
        )
    ordered("protective_triggers")
    for step in plan.state_steps:
        if type(step) is not HistoricalExecutionRiskStateStep or type(step.order) is not HistoricalExecutionProofOrder:
            raise _fail("admission_schedule_malformed:risk_state_step")
        _canonical_instants(
            step,
            ("time_ns", "kill_switch_acting", "system_state_acting", "kill_switch_after", "system_state_after"),
            "risk_state_step",
        )
        for acting, after in (
            (step.kill_switch_acting, step.kill_switch_after),
            (step.system_state_acting, step.system_state_after),
        ):
            if not after <= acting <= _HIGHEST_RISK_STATE:
                raise _fail("admission_schedule_invalid:risk_state_step_levels")
        keys.append((step.time_ns, step.order is not before))
    ordered("risk_state_steps")
    for adv in plan.reference_advs:
        if type(adv) is not HistoricalExecutionReferenceAdv:
            raise _fail("admission_schedule_malformed:reference_adv")
        _canonical_instants(adv, ("from_ns",), "reference_adv")
        _canonical_digest_text(adv.reading_digest, "reference_adv_reading_digest")
        if adv.adv is not None:
            _canonical_risk_rational(adv.adv, "reference_adv")
            if Fraction(adv.adv) <= 0:  # HD-04 A2: a qualified ADV is strictly positive
                raise _fail("admission_schedule_invalid:reference_adv_not_positive")
        keys.append((adv.from_ns,))
    ordered("reference_advs")
    previous_end: int | None = None
    for window in plan.liquidity_windows:
        if type(window) is not HistoricalExecutionLiquidityWindow:
            raise _fail("admission_schedule_malformed:liquidity_window")
        _canonical_instants(window, ("window_start_ns", "window_end_ns"), "liquidity")
        _canonical_digest_text(window.proof_digest, "liquidity_proof_digest")
        if window.window_end_ns <= window.window_start_ns:
            raise _fail("admission_schedule_invalid:liquidity_window_empty")
        if previous_end is not None and window.window_start_ns < previous_end:
            raise _fail("admission_schedule_invalid:liquidity_windows_not_ordered_disjoint")
        previous_end = window.window_end_ns
    for bound in plan.request_bounds:
        if type(bound) is not HistoricalExecutionRequestBound or type(bound.side) is not HistoricalExecutionSide:
            raise _fail("admission_schedule_malformed:request_bound")
        _canonical_instants(bound, ("time_ns",), "request_bound")
        _canonical_digest_text(bound.book_record_digest, "request_bound_book_record_digest")
        limits = []
        for name in ("passes_below", "fails_from"):
            text = getattr(bound, name)
            if text is not None:
                _canonical_risk_rational(text, name)
                limits.append(Fraction(text))
                if limits[-1] < 0:
                    raise _fail("admission_schedule_invalid:request_bound_negative")
        if len(limits) == len(("passes_below", "fails_from")) and limits[0] > limits[1]:
            raise _fail("admission_schedule_invalid:request_bound_contradictory")
        keys.append((bound.time_ns, bound.book_record_digest, bound.side.value))
    ordered("request_bounds")


def canonical_historical_execution_admission_schedule(value: object) -> HistoricalExecutionAdmissionSchedule:
    """Validate one declared admission schedule exactly: types, canonical decimals and ordered disjoint windows."""

    if type(value) is not HistoricalExecutionAdmissionSchedule:
        raise _fail("admission_schedule_malformed")
    if type(value.schema_version) is not str or value.schema_version not in (
        _SCHEDULE_SCHEMA_VERSION,
        _PROTECTIVE_SCHEDULE_SCHEMA_VERSION,
        _INFORMATION_TIME_SCHEDULE_SCHEMA_VERSION,
        _SIZING_SCHEDULE_SCHEMA_VERSION,
        _PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSION,
        _RISK_SCHEDULE_SCHEMA_VERSION,
        _KELLY_SCHEDULE_SCHEMA_VERSION,
        *_INCUBATION_SCHEDULES,
    ):
        raise _fail("admission_schedule_malformed:schema_version")
    _canonical_protective_windows(value)
    _canonical_sizing_bounds(value)
    _canonical_protective_ledger_bounds(value)
    _canonical_risk_bounds(value)
    _canonical_incubation_bounds(value)
    _canonical_protective_plan(value)
    _require_text(value.schedule_id, "schedule_id")
    if type(value.windows) is not tuple:
        raise _fail("admission_schedule_malformed:windows")
    previous_end: int | None = None
    for window in value.windows:
        if type(window) is not HistoricalExecutionAdmissionWindow:
            raise _fail("admission_schedule_malformed:window")
        for name in ("window_start_ns", "window_end_ns"):
            if not historical_execution_wire_int_is_valid(getattr(window, name), minimum=0):
                raise _fail(f"admission_schedule_malformed:{name}")
        for name in ("max_long_quantity", "max_short_quantity", "reservation_price"):
            if not historical_execution_decimal_is_canonical(getattr(window, name)):
                raise _fail(f"admission_schedule_malformed:{name}")
        if window.window_end_ns <= window.window_start_ns:
            raise _fail("admission_schedule_invalid:window_empty")
        if previous_end is not None and window.window_start_ns < previous_end:
            raise _fail("admission_schedule_invalid:windows_not_ordered_disjoint")
        if Fraction(window.max_long_quantity) < 0 or Fraction(window.max_short_quantity) < 0:
            raise _fail("admission_schedule_invalid:quantity_ceiling_negative")
        if Fraction(window.reservation_price) <= 0:
            raise _fail("admission_schedule_invalid:reservation_price_not_positive")
        previous_end = window.window_end_ns
    invalidated = value.invalidated_from_ns
    if invalidated is not None and not historical_execution_wire_int_is_valid(invalidated, minimum=0):
        raise _fail("admission_schedule_malformed:invalidated_from_ns")
    refused = value.entry_refused_decision_sequences
    if type(refused) is not tuple or any(
        not historical_execution_wire_int_is_valid(item, minimum=0) for item in refused
    ):
        raise _fail("admission_schedule_malformed:entry_refused_decision_sequences")
    if any(later <= earlier for earlier, later in zip(refused, refused[1:], strict=False)):
        raise _fail("admission_schedule_invalid:entry_refusals_not_strictly_increasing")
    return value


def _canonical_incubation_bounds(value: HistoricalExecutionAdmissionSchedule) -> None:
    """Schema v9's incubation fields, which schemas v11 and v12 carry too: strictly increasing decision sequences none of
    which is refused, ordered disjoint non-adjacent nonempty fill windows, and a boolean U5 coverage; empty and False on every
    other schema."""

    decisions, windows, covered = (
        value.incubation_decision_sequences,
        value.incubation_fill_windows,
        value.incubation_kelly_covered,
    )
    if type(decisions) is not tuple or type(windows) is not tuple or type(covered) is not bool:
        raise _fail("admission_schedule_malformed:incubation_fields")
    if value.schema_version not in _INCUBATION_SCHEDULES and (decisions or windows or covered):
        raise _fail("admission_schedule_malformed:incubation_fields_need_schema_v9")
    if any(not historical_execution_wire_int_is_valid(item, minimum=0) for item in decisions):
        raise _fail("admission_schedule_malformed:incubation_decision_sequences")
    if any(later <= earlier for earlier, later in zip(decisions, decisions[1:], strict=False)):
        raise _fail("admission_schedule_invalid:incubation_decisions_not_strictly_increasing")
    if set(decisions) & set(value.entry_refused_decision_sequences):
        raise _fail("admission_schedule_invalid:incubation_decision_refused")
    previous_end: int | None = None
    for window in windows:
        if type(window) is not HistoricalExecutionIncubationWindow:
            raise _fail("admission_schedule_malformed:incubation_fill_window")
        for name in ("window_start_ns", "window_end_ns"):
            if not historical_execution_wire_int_is_valid(getattr(window, name), minimum=0):
                raise _fail(f"admission_schedule_malformed:incubation_{name}")
        if window.window_end_ns <= window.window_start_ns:
            raise _fail("admission_schedule_invalid:incubation_fill_window_empty")
        if previous_end is not None and window.window_start_ns <= previous_end:
            raise _fail("admission_schedule_invalid:incubation_fill_windows_not_ordered_disjoint")
        previous_end = window.window_end_ns


def _canonical_protective_windows(value: HistoricalExecutionAdmissionSchedule) -> None:
    windows = value.protective_windows
    if type(windows) is not tuple:
        raise _fail("admission_schedule_malformed:protective_windows")
    if value.schema_version == _SCHEDULE_SCHEMA_VERSION and windows:
        raise _fail("admission_schedule_malformed:protective_windows_need_schema_v3")
    previous_end: int | None = None
    for window in windows:
        if type(window) is not HistoricalExecutionProtectiveWindow:
            raise _fail("admission_schedule_malformed:protective_window")
        for name in ("window_start_ns", "window_end_ns"):
            if not historical_execution_wire_int_is_valid(getattr(window, name), minimum=0):
                raise _fail(f"admission_schedule_malformed:protective_{name}")
        if (
            type(window.authority_digest) is not str
            or len(window.authority_digest) != 64
            or not all(char in "0123456789abcdef" for char in window.authority_digest)
        ):
            raise _fail("admission_schedule_malformed:protective_authority_digest")
        if window.window_end_ns <= window.window_start_ns:
            raise _fail("admission_schedule_invalid:protective_window_empty")
        if previous_end is not None and window.window_start_ns < previous_end:
            raise _fail("admission_schedule_invalid:protective_windows_not_ordered_disjoint")
        previous_end = window.window_end_ns


def historical_execution_admission_schedule_to_dict(
    schedule: HistoricalExecutionAdmissionSchedule,
) -> dict[str, object]:
    """Canonical JSON-ready mapping of a schedule (a v2 schedule carries exactly its v2 fields)."""

    return _to_payload(canonical_historical_execution_admission_schedule(schedule))


def historical_execution_admission_schedule_digest(schedule: HistoricalExecutionAdmissionSchedule) -> str:
    """The canonical digest of one validated admission schedule."""

    return edge_sha256_text(edge_canonical_json(historical_execution_admission_schedule_to_dict(schedule)))


@dataclass(frozen=True)
class _GovernedBaseline:
    """The authorities a governed re-run consumes, re-derived from the authenticated result's own bindings."""

    run: HistoricalDecisionRun
    policy: HistoricalExecutionEconomicsPolicy
    dataset: HistoricalPitDataset
    unit_size: Fraction
    max_leverage: Fraction
    position_management: _PositionManagement | None


def _governed_baseline(result: object, expected_result_digest: object) -> _GovernedBaseline:
    if type(result) is not HistoricalExecutionEconomicsResult:
        raise _fail("governed_paper_baseline_malformed")
    verification = verify_historical_execution_economics(result)
    if (
        not verification.intact
        or type(expected_result_digest) is not str
        or verification.recomputed_digest != expected_result_digest
    ):
        raise _fail("governed_paper_baseline_not_authentic")
    if (
        result.status is not EdgeEvidenceStatus.READY
        or result.gate_verdict is not EdgeGateVerdict.PASS
        or result.simulated_economics_computed is not True
    ):
        raise _fail("governed_paper_baseline_not_computed")
    codes, run = _run_authority(result.run_binding, correlation_id=result.correlation_id)
    policy_codes, policy = _policy_authority(result.policy_binding)
    context = None if run is None else _run_context(run)[1]
    unit_size = None if run is None else _unit_size(run)
    max_leverage = None if context is None else _max_leverage(context.spec)[0]
    position_management: _PositionManagement | None = None
    if result.position_management_policy_binding is not None:
        pm_codes, position_management = _position_management_authority(
            result.position_management_policy_binding, result.ohlc_archive_binding
        )
        codes = [*codes, *pm_codes]
    if (
        codes
        or policy_codes
        or run is None
        or policy is None
        or context is None
        or unit_size is None
        or max_leverage is None
        or (result.position_management_policy_binding is not None and position_management is None)
    ):
        raise _fail("governed_paper_baseline_authority_unavailable")
    return _GovernedBaseline(run, policy, context.dataset, unit_size, max_leverage, position_management)


def _pending_intent(run: HistoricalDecisionRun, ledgers: _Ledgers) -> HistoricalExecutionIntent | None:
    """The intent of the LAST decision when only the evaluation end left it unfilled; otherwise None."""

    if not run.decisions or not ledgers.intents:
        return None
    intent = ledgers.intents[-1]
    if intent.decision_sequence != run.decisions[-1].decision_sequence:
        return None
    outcomes = [item for item in ledgers.fills if item.intent_id == intent.intent_id]
    if (
        not outcomes
        or outcomes[-1].outcome is not HistoricalExecutionFillOutcome.UNFILLED
        or outcomes[-1].reason not in _PENDING_REASONS
    ):
        return None
    return intent


def _governed_outcome(
    result: HistoricalExecutionEconomicsResult,
    schedule: HistoricalExecutionAdmissionSchedule,
    *,
    simulated: bool,
    ledgers: _Ledgers,
    pending: HistoricalExecutionIntent | None,
    reasons: Sequence[str],
    protective: bool,
    ledger: bool = False,
    plan: bool = False,
) -> HistoricalExecutionGovernedPaperOutcome:
    refused = tuple(
        item.fill_digest
        for item in ledgers.fills
        if item.outcome is HistoricalExecutionFillOutcome.REJECTED and item.reason.startswith(_GOVERNED_REASON_PREFIX)
    )
    attempt = ledgers.pending_attempt
    extension: dict[str, object] = {}
    if protective:
        extension = {
            "excursion_protections": tuple(ledgers.protections),
            "protective_obligations": tuple(ledgers.obligations),
            "protective_attempts": tuple(ledgers.attempts),
            "protection_ledger_digest": _ledger_digest(ledgers.protections),
            "obligation_ledger_digest": _ledger_digest(ledgers.obligations),
            "attempt_ledger_digest": _ledger_digest(ledgers.attempts),
            "pending_protective_attempt_time_ns": None if attempt is None else attempt.attempt_time_ns,
            "pending_protective_attempt_digest": None if attempt is None else attempt.attempt_digest,
        }
    if ledger:  # schedule v6 on (only over a position-managed baseline): the close-only children
        child = ledgers.pending_child
        extension.update(
            protective_children=tuple(ledgers.children),
            child_ledger_digest=_ledger_digest(ledgers.children),
            pending_protective_child_time_ns=None if child is None else child.attempt_time_ns,
            pending_protective_child_digest=None if child is None else child.child_digest,
        )
    if plan:  # schedule v11 (only over a policy v3 baseline): the stop path and the position schedules
        extension.update(
            stop_steps=tuple(ledgers.stop_steps),
            stop_step_ledger_digest=_ledger_digest(ledgers.stop_steps),
            protective_schedule_events=tuple(ledgers.schedule_events),
            protective_schedule_ledger_digest=_ledger_digest(ledgers.schedule_events),
        )
    seed = HistoricalExecutionGovernedPaperOutcome(
        schema_version=_PLAN_GOVERNED_SCHEMA_VERSION
        if plan
        else _PROTECTIVE_LEDGER_GOVERNED_SCHEMA_VERSION
        if ledger
        else _PROTECTIVE_GOVERNED_SCHEMA_VERSION
        if protective
        else _GOVERNED_SCHEMA_VERSION,
        schedule=schedule,
        schedule_digest=historical_execution_admission_schedule_digest(schedule),
        baseline_result_id=result.result_id,
        baseline_result_digest=result.result_digest,
        run_digest=result.run_digest,
        dataset_digest=result.dataset_digest,
        economics_policy_digest=result.economics_policy_digest,
        instrument=result.instrument,
        evaluation_start_ns=result.evaluation_start_ns,
        evaluation_end_ns=result.evaluation_end_ns,
        simulated=simulated,
        intents=tuple(ledgers.intents),
        fills=tuple(ledgers.fills),
        position_transitions=tuple(ledgers.transitions),
        fee_cashflows=tuple(ledgers.fees),
        funding_cashflows=tuple(ledgers.funding),
        valuations=tuple(ledgers.valuations),
        trades=tuple(ledgers.trades),
        terminal_state=ledgers.terminal,
        intent_ledger_digest=_ledger_digest(ledgers.intents),
        fill_ledger_digest=_ledger_digest(ledgers.fills),
        position_transition_ledger_digest=_ledger_digest(ledgers.transitions),
        fee_ledger_digest=_ledger_digest(ledgers.fees),
        funding_ledger_digest=_ledger_digest(ledgers.funding),
        valuation_ledger_digest=_ledger_digest(ledgers.valuations),
        trade_ledger_digest=_ledger_digest(ledgers.trades),
        governance_rejected_fill_digests=refused,
        pending_decision_sequence=None if pending is None else pending.decision_sequence,
        pending_intent_digest=None if pending is None else pending.intent_digest,
        reason_codes=_sorted_unique(reasons),
        outcome_digest="",
        **extension,  # type: ignore[arg-type]
    )
    return replace(seed, outcome_digest=edge_payload_digest(_to_payload(seed), _GOVERNED_DIGEST_FIELD))


def simulate_historical_execution_governed_paper(
    result: HistoricalExecutionEconomicsResult,
    *,
    expected_result_digest: str,
    schedule: HistoricalExecutionAdmissionSchedule,
) -> HistoricalExecutionGovernedPaperOutcome:
    """Re-run this engine under one declared admission schedule over an authenticated READY + PASS result.

    The result is re-proven against the caller's anchor and its run, policy, dataset and frozen decision trace are
    re-derived from its own bindings, never supplied. A malformed schedule, a window outside the evaluation window or a
    non-authentic, non-computed result raises ``HistoricalExecutionEconomicsError``. A governed run that cannot be
    computed (an unrepresentable or stale value on its own path) is ``simulated=False`` with its reason. Pure.
    """

    return _governed_run(result, expected_result_digest, schedule, record_decision_portfolio=False)[0]


def _governed_run(
    result: HistoricalExecutionEconomicsResult,
    expected_result_digest: str,
    schedule: HistoricalExecutionAdmissionSchedule,
    *,
    record_decision_portfolio: bool,
) -> tuple[
    HistoricalExecutionGovernedPaperOutcome,
    tuple[HistoricalExecutionDecisionPortfolioSnapshot, ...],
    tuple[HistoricalExecutionDecisionExactValues, ...],
    tuple[str, ...],
    tuple[HistoricalExecutionTradeExactValues, ...],
    tuple[HistoricalExecutionOrderObservation, ...],
    tuple[HistoricalExecutionEquityPoint, ...],
]:
    """The one governed re-run: its outcome and, when asked to record them, its decision snapshots and the exact values
    behind them; with the equal-instant phase of every trade close, the exact Kelly inputs of every closed trade and the
    own-history facts of a schedule v12 (all empty when the re-run cannot be computed)."""

    schedule = canonical_historical_execution_admission_schedule(schedule)
    if record_decision_portfolio and schedule.schema_version not in _INFORMATION_TIME_SCHEDULES:
        raise _fail("decision_portfolio_needs_the_information_time_schedule")
    baseline = _governed_baseline(result, expected_result_digest)
    management = baseline.position_management
    protective = management is not None
    # Policy v3 and a schedule with a plan need each other: neither its stop nor its obligations are representable without
    # the plan, and no earlier policy may acquire them.
    plan = schedule.schema_version in _PLAN_SCHEDULES
    own_history = schedule.schema_version == _OWN_HISTORY_SCHEDULE_SCHEMA_VERSION
    if (
        (management is not None and management.numbers is not None) is not plan
        or (not protective and schedule.schema_version != _SCHEDULE_SCHEMA_VERSION)
        or (protective and schedule.schema_version == _SCHEDULE_SCHEMA_VERSION)
    ):
        raise _fail("admission_schedule_version_mismatch")
    if any(
        item.window_start_ns < result.evaluation_start_ns or item.window_end_ns > result.evaluation_end_ns
        for item in schedule.windows
    ):
        raise _fail("admission_schedule_outside_evaluation_window")
    ledger = schedule.schema_version in _PROTECTIVE_LEDGER_SCHEDULES  # outcome v4 and v6: the close-only children
    try:
        simulation = (
            _OwnHistorySimulation if own_history else _ProtectivePlanSimulation if plan else _GovernedPaperSimulation
        )(
            schedule=schedule,
            record_decision_portfolio=record_decision_portfolio,
            run=baseline.run,
            run_digest=result.run_digest,
            dataset=baseline.dataset,
            policy=baseline.policy,
            unit_size=baseline.unit_size,
            max_leverage=baseline.max_leverage,
            mark_series=result.mark_series_id,
            book_series=result.order_book_series_id,
            position_management=baseline.position_management,
        )
        ledgers = simulation.run_all()
    except _EconomicFailure as failure:
        failed = _governed_outcome(
            result,
            schedule,
            simulated=False,
            ledgers=_Ledgers(),
            pending=None,
            reasons=(_reason(failure.code),),
            protective=protective,
            ledger=ledger,
            plan=plan,
        )
        return failed, (), (), (), (), (), ()
    outcome = _governed_outcome(
        result,
        schedule,
        simulated=True,
        ledgers=ledgers,
        pending=_pending_intent(baseline.run, ledgers),
        reasons=(),
        protective=protective,
        ledger=ledger,
        plan=plan,
    )
    # a close outside every event (none occurs) has no phase: its absence misaligns the closes, which then prove nothing
    return (
        outcome,
        tuple(simulation.decision_snapshots or ()),
        tuple(simulation.decision_exact_values),
        tuple(
            HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES[item] for item in simulation.trade_close_priorities if item >= 0
        ),
        tuple(simulation.trade_exact_values),
        *simulation.own_history_facts(),
    )


def simulate_historical_execution_governed_paper_decision_portfolio(
    result: HistoricalExecutionEconomicsResult,
    *,
    expected_result_digest: str,
    schedule: HistoricalExecutionAdmissionSchedule,
) -> HistoricalExecutionGovernedPaperDecisionPortfolio:
    """The governed re-run under ``schedule`` with its decision portfolio (see the module docstring).

    ``schedule`` must be the information-time schedule v4 (``decision_portfolio_needs_the_information_time_schedule``
    otherwise): a snapshot is information-time only where the admissions it conditions on are too. The authorities,
    refusals and failure modes are exactly those of ``simulate_historical_execution_governed_paper``, whose outcome under
    the same inputs is the one ``outcome_digest`` binds. Pure.
    """

    outcome, snapshots, *_ = _governed_run(result, expected_result_digest, schedule, record_decision_portfolio=True)
    return _decision_portfolio(outcome, snapshots)


def simulate_historical_execution_governed_paper_derivation(
    result: HistoricalExecutionEconomicsResult,
    *,
    expected_result_digest: str,
    schedule: HistoricalExecutionAdmissionSchedule,
) -> HistoricalExecutionGovernedPaperDerivation:
    """The decision portfolio and the governed outcome of ONE re-run, with the exact values behind every snapshot's
    rendered NAVs and the equal-instant phase of every trade close (``HistoricalExecutionGovernedPaperDerivation``).

    The authorities, refusals and failure modes are exactly those of
    ``simulate_historical_execution_governed_paper_decision_portfolio``, and both artifacts are byte-identical to their
    own functions under the same inputs. A consumer comparing a strict threshold or ordering one nanosecond's events reads
    the exact values and phases, never the rendered text or the timestamp alone. Pure.
    """

    outcome, snapshots, exact, phases, trades, orders, path = _governed_run(
        result, expected_result_digest, schedule, record_decision_portfolio=True
    )
    return HistoricalExecutionGovernedPaperDerivation(
        _decision_portfolio(outcome, snapshots), outcome, exact, phases, trades, orders, path
    )


def _decision_portfolio(
    outcome: HistoricalExecutionGovernedPaperOutcome,
    snapshots: tuple[HistoricalExecutionDecisionPortfolioSnapshot, ...],
) -> HistoricalExecutionGovernedPaperDecisionPortfolio:
    seed = HistoricalExecutionGovernedPaperDecisionPortfolio(
        schema_version=HISTORICAL_EXECUTION_GOVERNED_PAPER_DECISION_PORTFOLIO_SCHEMA_VERSION,
        schedule=outcome.schedule,
        schedule_digest=outcome.schedule_digest,
        baseline_result_id=outcome.baseline_result_id,
        baseline_result_digest=outcome.baseline_result_digest,
        run_digest=outcome.run_digest,
        instrument=outcome.instrument,
        evaluation_start_ns=outcome.evaluation_start_ns,
        evaluation_end_ns=outcome.evaluation_end_ns,
        outcome_digest=outcome.outcome_digest,
        simulated=outcome.simulated,
        snapshots=snapshots,
        snapshot_ledger_digest=_ledger_digest(snapshots),
        reason_codes=outcome.reason_codes,
        portfolio_digest="",
    )
    return replace(seed, portfolio_digest=edge_payload_digest(_to_payload(seed), _PORTFOLIO_DIGEST_FIELD))


def historical_execution_governed_paper_decision_portfolio_to_dict(
    portfolio: HistoricalExecutionGovernedPaperDecisionPortfolio,
) -> dict[str, object]:
    """Canonical JSON-ready mapping of a decision portfolio, including its self-digest."""

    return _to_payload(portfolio)


def historical_execution_governed_paper_decision_portfolio_digest(
    portfolio: HistoricalExecutionGovernedPaperDecisionPortfolio,
) -> str:
    """Recompute the canonical decision-portfolio digest, excluding only ``portfolio_digest``.

    A consumer re-proves a supplied portfolio by recomputing this digest and re-running
    ``simulate_historical_execution_governed_paper_decision_portfolio`` over the same result and ``schedule``.
    """

    return edge_payload_digest(_to_payload(portfolio), _PORTFOLIO_DIGEST_FIELD)


def historical_execution_governed_paper_outcome_to_dict(
    outcome: HistoricalExecutionGovernedPaperOutcome,
) -> dict[str, object]:
    """Canonical JSON-ready mapping of a governed outcome, including its self-digest."""

    return _to_payload(outcome)


def historical_execution_governed_paper_outcome_digest(outcome: HistoricalExecutionGovernedPaperOutcome) -> str:
    """Recompute the canonical governed outcome digest, excluding only ``outcome_digest``."""

    return edge_payload_digest(_to_payload(outcome), _GOVERNED_DIGEST_FIELD)


# Identifiers derived from the run digest: a longer replay is another run, so they differ by construction.
_RUN_DERIVED_FIELDS: dict[type, tuple[str, ...]] = {
    HistoricalExecutionIntent: ("intent_id", "intent_digest"),
    HistoricalExecutionFill: ("fill_id", "intent_id", "intent_digest", "fill_digest"),
    HistoricalExecutionPositionTransition: ("transition_id", "fill_digest", "transition_digest"),
    HistoricalExecutionFeeCashflow: ("fee_id", "fill_digest", "fee_digest"),
    HistoricalExecutionFundingCashflow: ("cashflow_id", "cashflow_digest"),
    HistoricalExecutionValuation: ("trigger_digest", "valuation_digest"),
    HistoricalExecutionTrade: ("trade_id", "terminal_valuation_digest", "trade_digest"),
    HistoricalExecutionExcursionProtection: (
        "protection_id",
        "trade_id",
        "opening_intent_id",
        "opening_fill_digest",
        "closing_fill_digest",
        "obligation_id",
        "protection_digest",
    ),
    HistoricalExecutionProtectiveObligation: (
        "obligation_id",
        "protection_id",
        "discharging_fill_digest",
        "obligation_digest",
    ),
    HistoricalExecutionProtectiveAttempt: ("attempt_id", "obligation_id", "attempt_digest"),
    HistoricalExecutionProtectiveChild: ("child_id", "child_digest"),
    HistoricalExecutionScheduleChild: ("child_id", "protection_id", "schedule_id", "obligation_id", "child_digest"),
    HistoricalExecutionStopStep: ("protection_id", "step_digest"),
    HistoricalExecutionScheduleEvent: ("protection_id", "schedule_id", "obligation_id", "event_digest"),
}
_TRADE_DIGEST_LISTS = ("entry_fill_digests", "exit_fill_digests", "fee_digests", "funding_cashflow_digests")


def _content(record: object, *, protective_fill: bool = False) -> dict[str, object]:
    """One economic record without its run-derived identifiers; a trade keeps only the counts of its digest lists.

    A protective fill also drops its ``decision_digest`` (the run-derived id of its obligation), an obligation keeps only
    the count of its attempt ids, and a covered trigger only the count of the obligations that covered it.
    """

    payload = _to_payload(record)
    for name in _RUN_DERIVED_FIELDS[type(record)]:
        del payload[name]
    if protective_fill:
        del payload["decision_digest"]
    if type(record) is HistoricalExecutionTrade:
        for name in _TRADE_DIGEST_LISTS:
            payload[name] = len(getattr(record, name))
    if type(record) is HistoricalExecutionProtectiveObligation:
        payload["attempt_ids"] = len(record.attempt_ids)
    if type(record) is HistoricalExecutionScheduleEvent:
        payload["covering_obligation_ids"] = len(record.covering_obligation_ids)
    return payload


def historical_execution_governed_paper_prefix_digest(
    outcome: HistoricalExecutionGovernedPaperOutcome,
    *,
    before_ns: int,
    excluded_decision_sequences: tuple[int, ...] = (),
    excluded_protective_attempt_times: tuple[int, ...] = (),
    excluded_protective_child_times: tuple[int, ...] = (),
) -> str:
    """The content identity of every governed economic event strictly before ``before_ns``.

    Intents decided, fill outcomes recorded (at their execution, else their decision instant), transitions, fees,
    funding settlements and valuations strictly before the instant, and the trades closed before it, each without its
    run-derived identifiers. Every fill outcome of an excluded decision is left out: that is the intent the shorter
    replay's end left pending. Open trades and the terminal state are never part of a prefix.

    Outcome v3 (a position-managed baseline) adds the protective attempts made before the instant. It also adds every
    protective fill outcome recorded before it (at its execution, else its attempt instant), except those of an excluded
    attempt, which the shorter replay's end left pending. It further adds the protections closed and the obligations
    discharged before the instant. An open protection and an outstanding obligation are never part of a prefix.

    Outcome v4 (a schedule v6 re-run) further adds the flatten children made before the instant and every child fill
    outcome recorded before it (at its execution, else its attempt instant), except those of an excluded child, which the
    shorter replay's end left pending. A child fill keeps its ``decision_digest``: the declared flatten authority, never a
    run-derived identifier.

    Outcome v6 (a schedule v11 re-run) holds schedule children in the same place, under the same exclusion; a fill of one
    drops its ``decision_digest``, the run-derived id of its obligation. It further adds every step of the stop path and
    every event of the position schedules before the instant, open ones included: each is complete when it is made.
    """

    if type(outcome) is not HistoricalExecutionGovernedPaperOutcome or outcome.simulated is not True:
        raise _fail("prefix_outcome_invalid")
    if not historical_execution_wire_int_is_valid(before_ns, minimum=0):
        raise _fail("prefix_instant_invalid")
    if type(excluded_decision_sequences) is not tuple or any(
        type(item) is not int for item in excluded_decision_sequences
    ):
        raise _fail("prefix_excluded_decisions_malformed")
    if type(excluded_protective_attempt_times) is not tuple or any(
        type(item) is not int for item in excluded_protective_attempt_times
    ):
        raise _fail("prefix_excluded_attempts_malformed")
    if type(excluded_protective_child_times) is not tuple or any(
        type(item) is not int for item in excluded_protective_child_times
    ):
        raise _fail("prefix_excluded_children_malformed")
    excluded = set(excluded_decision_sequences)
    excluded_attempts = set(excluded_protective_attempt_times)
    excluded_children = set(excluded_protective_child_times)
    decided = {item.intent_id: item for item in outcome.intents}
    attempted = {item.attempt_id: item for item in outcome.protective_attempts}
    children = {item.child_id: item for item in outcome.protective_children}
    fills = []
    for item in outcome.fills:
        child = children.get(item.intent_id)
        if child is not None:
            instant = child.attempt_time_ns if item.execution_time_ns is None else item.execution_time_ns
            if child.attempt_time_ns not in excluded_children and instant < before_ns:
                fills.append(_content(item, protective_fill=type(child) is HistoricalExecutionScheduleChild))
            continue
        attempt = attempted.get(item.intent_id)
        if attempt is not None:
            instant = attempt.attempt_time_ns if item.execution_time_ns is None else item.execution_time_ns
            if attempt.attempt_time_ns not in excluded_attempts and instant < before_ns:
                fills.append(_content(item, protective_fill=True))
            continue
        intent = decided[item.intent_id]
        instant = intent.decision_time_ns if item.execution_time_ns is None else item.execution_time_ns
        if intent.decision_sequence not in excluded and instant < before_ns:
            fills.append(_content(item))
    prefix = {
        "intents": [_content(item) for item in outcome.intents if item.decision_time_ns < before_ns],
        "fills": fills,
        "position_transitions": [_content(item) for item in outcome.position_transitions if item.time_ns < before_ns],
        "fee_cashflows": [_content(item) for item in outcome.fee_cashflows if item.time_ns < before_ns],
        "funding_cashflows": [
            _content(item) for item in outcome.funding_cashflows if item.liability_time_ns < before_ns
        ],
        "valuations": [_content(item) for item in outcome.valuations if item.time_ns < before_ns],
        "closed_trades": [
            _content(item)
            for item in outcome.trades
            if item.status is HistoricalExecutionTradeStatus.CLOSED
            and item.end_time_ns is not None
            and item.end_time_ns < before_ns
        ],
    }
    if outcome.schema_version in (_PROTECTIVE_LEDGER_GOVERNED_SCHEMA_VERSION, _PLAN_GOVERNED_SCHEMA_VERSION):
        prefix["protective_children"] = [
            _content(item) for item in outcome.protective_children if item.attempt_time_ns < before_ns
        ]
    if outcome.schema_version == _PLAN_GOVERNED_SCHEMA_VERSION:
        prefix["stop_steps"] = [_content(item) for item in outcome.stop_steps if item.time_ns < before_ns]
        prefix["protective_schedule_events"] = [
            _content(item) for item in outcome.protective_schedule_events if item.time_ns < before_ns
        ]
    if outcome.schema_version in (
        _PROTECTIVE_GOVERNED_SCHEMA_VERSION,
        _PROTECTIVE_LEDGER_GOVERNED_SCHEMA_VERSION,
        _PLAN_GOVERNED_SCHEMA_VERSION,
    ):
        prefix["protective_attempts"] = [
            _content(item) for item in outcome.protective_attempts if item.attempt_time_ns < before_ns
        ]
        prefix["closed_protections"] = [
            _content(item)
            for item in outcome.excursion_protections
            if item.closed_at_ns is not None and item.closed_at_ns < before_ns
        ]
        prefix["discharged_obligations"] = [
            _content(item)
            for item in outcome.protective_obligations
            if item.discharged_at_ns is not None and item.discharged_at_ns < before_ns
        ]
    return edge_sha256_text(edge_canonical_json(prefix))


class _LatestVisible:
    """The latest record (by event time, then sequence; the earliest dataset position on a tie) visible at an instant.

    Built once over one series: records ordered by PIT visibility, with the running best of that key, so every query is
    a bisection. It selects exactly what a scan of the dataset in record order selects.
    """

    def __init__(self, dataset: HistoricalPitDataset, *, series: str, instrument: str) -> None:
        ranked: list[tuple[int, int, HistoricalPitRecord]] = []
        for position, record in enumerate(dataset.records):
            visible = _visibility(record) if record.series_id == series and record.instrument == instrument else None
            if visible is not None:
                ranked.append((visible, position, record))
        ranked.sort(key=lambda item: (item[0], item[1]))
        self._visibility = [item[0] for item in ranked]
        self._best: list[HistoricalPitRecord] = []
        best: tuple[int, int, int] | None = None
        record_of_best: HistoricalPitRecord | None = None
        for _, position, record in ranked:
            key = (record.event_time_ns, record.sequence_id, -position)
            if best is None or key > best:
                best, record_of_best = key, record
            self._best.append(record_of_best)  # type: ignore[arg-type]

    def at(self, at_ns: int) -> HistoricalPitRecord | None:
        index = bisect.bisect_right(self._visibility, at_ns)
        return self._best[index - 1] if index else None


class HistoricalExecutionVisibleObservations:
    """This engine's own point-in-time observation rules over one authentic dataset, policy and instrument.

    Built by ``historical_execution_visible_observations`` (which verifies its inputs once); every query is pure and
    reads only records visible at or before the queried instant.
    """

    def __init__(
        self,
        *,
        dataset: HistoricalPitDataset,
        policy: HistoricalExecutionEconomicsPolicy,
        instrument: str,
    ) -> None:
        self._policy = policy
        mark_codes, mark_series = _select_series(
            dataset, key=policy.mark_data_key, instrument=instrument, policy=policy
        )
        book_codes, book_series = _select_series(
            dataset, key=policy.order_book_data_key, instrument=instrument, policy=policy
        )
        self.mark_series_available = not mark_codes
        self.book_series_available = not book_codes
        self._marks = None if mark_codes else _LatestVisible(dataset, series=mark_series, instrument=instrument)
        self._books = None if book_codes else _LatestVisible(dataset, series=book_series, instrument=instrument)

    def latest_mark(self, at_ns: int) -> tuple[str, str] | None:
        """``(mark record digest, mark price)`` under the engine's valuation rule at ``at_ns``, or None.

        The latest visible mark (by event time, then sequence); None when there is none, it is older than
        ``max_mark_staleness_ns`` or its price is not positive.
        """

        if not historical_execution_wire_int_is_valid(at_ns, minimum=0):
            raise _fail("visible_mark_instant_invalid")
        best = None if self._marks is None else self._marks.at(at_ns)
        policy = self._policy
        if best is None or at_ns - best.event_time_ns > policy.max_mark_staleness_ns:
            return None
        values = [item.value for item in best.values if item.name == policy.mark_value_name]
        if len(values) != 1 or not historical_execution_decimal_is_canonical(values[0]):
            raise _fail("visible_mark_value_malformed")
        if Fraction(values[0]) <= 0:
            return None
        return best.record_digest, values[0]

    def latest_book_update(self, at_ns: int) -> tuple[str, int] | None:
        """``(book record digest, its native event time)`` of the latest order-book update visible at ``at_ns``."""

        if not historical_execution_wire_int_is_valid(at_ns, minimum=0):
            raise _fail("visible_book_instant_invalid")
        best = None if self._books is None else self._books.at(at_ns)
        return None if best is None else (best.record_digest, best.event_time_ns)


def historical_execution_visible_observations(
    dataset: HistoricalPitDataset,
    *,
    policy: HistoricalExecutionEconomicsPolicy,
    instrument: str,
) -> HistoricalExecutionVisibleObservations:
    """Verify one dataset and policy once and index this engine's visible mark and order-book observations.

    Malformed or non-authentic inputs raise ``HistoricalExecutionEconomicsError``; a missing or unusable mark or book
    series is reported by ``mark_series_available`` / ``book_series_available`` and every query of it returns None.
    """

    if type(dataset) is not HistoricalPitDataset or not verify_historical_pit_dataset(dataset).intact:
        raise _fail("visible_mark_input_malformed")
    if (
        type(policy) is not HistoricalExecutionEconomicsPolicy
        or not verify_historical_execution_economics_policy(policy).intact
    ):
        raise _fail("visible_mark_input_malformed")
    if type(instrument) is not str:
        raise _fail("visible_mark_instant_invalid")
    return HistoricalExecutionVisibleObservations(dataset=dataset, policy=policy, instrument=instrument)


def historical_execution_latest_visible_mark(
    dataset: HistoricalPitDataset,
    *,
    policy: HistoricalExecutionEconomicsPolicy,
    instrument: str,
    at_ns: int,
) -> tuple[str, str] | None:
    """``(mark record digest, mark price)`` under this engine's own valuation rule at ``at_ns``, or None.

    The latest mark of the dataset's one governed mark series visible at or before ``at_ns`` (by event time, then
    sequence); None when there is none, it is older than ``max_mark_staleness_ns`` or its price is not positive.
    Malformed or non-authentic inputs raise ``HistoricalExecutionEconomicsError``.
    """

    observations = historical_execution_visible_observations(dataset, policy=policy, instrument=instrument)
    if not historical_execution_wire_int_is_valid(at_ns, minimum=0):
        raise _fail("visible_mark_instant_invalid")
    if not observations.mark_series_available:
        raise _fail("visible_mark_series_unavailable")
    return observations.latest_mark(at_ns)


# --- result -------------------------------------------------------------------------------------------------------------


def _position_management_authority(
    policy_binding: EdgeAuthorityBinding | None, archive_binding: EdgeAuthorityBinding | None
) -> tuple[list[str], _PositionManagement | None]:
    """Re-derive the position-management policy and its OHLC archive from their bindings (re-proven, anchored)."""

    if policy_binding is None or archive_binding is None:
        return [_reason("position_management_context_unavailable")], None
    try:
        policy = historical_position_management_policy_from_payload(edge_authority_binding_snapshot(policy_binding))
        archive = historical_ohlc_bar_archive_from_payload(edge_authority_binding_snapshot(archive_binding))
    except Exception:  # noqa: BLE001 - an underivable context is an integrity failure, never a receipt
        return [_reason("position_management_context_unavailable")], None
    codes: list[str] = []
    verification = verify_historical_position_management_policy(policy)
    if not verification.intact:
        codes.extend(
            _reason(f"position_management_policy_integrity_failure:{code}") for code in verification.reason_codes
        )
    elif verification.recomputed_digest != policy_binding.expected_digest:
        codes.append(_reason("position_management_policy_digest_mismatch"))
    archive_verification = verify_historical_ohlc_bar_archive(archive)
    if not archive_verification.intact:
        codes.extend(_reason(f"ohlc_archive_integrity_failure:{code}") for code in archive_verification.reason_codes)
    elif archive_verification.recomputed_digest != archive_binding.expected_digest:
        codes.append(_reason("ohlc_archive_digest_mismatch"))
    if codes:
        return codes, None
    return [], _PositionManagement(
        policy,
        archive,
        historical_position_management_tightening_applied(policy),
        historical_position_management_initial_stop_fraction(policy),
        historical_protective_numbers(policy),
    )


def _position_management_reasons(
    pm: _PositionManagement,
    approval: HistoricalPositionManagementApproval | None,
    *,
    run: HistoricalDecisionRun,
) -> tuple[list[str], list[str]]:
    """The policy's economic incompatibilities (FAIL) and governance gaps (NEEDS_GOVERNANCE_APPROVAL) for one run."""

    fail: list[str] = []
    needs_governance: list[str] = []
    source = pm.archive.source
    if pm.policy.instrument != run.instrument:
        fail.append(_reason("position_management_policy_instrument_mismatch"))
    if source.instrument != run.instrument:
        fail.append(_reason("ohlc_archive_instrument_mismatch"))
    if pm.policy.atr_interval_ns not in source.bar_intervals_ns or (
        source.price_semantics is not pm.policy.atr_bar_price_semantics
    ):
        fail.append(_reason("ohlc_archive_not_of_the_position_management_policy"))
    if approval is None:
        needs_governance.append(_reason("position_management_approval_missing"))
        return fail, needs_governance
    needs_governance.extend(
        _reason(f"position_management_approval_{name}_mismatch")
        for name in historical_position_management_approval_mismatches(
            approval,
            policy=pm.policy,
            strategy_spec_digest=run.strategy_spec_digest,
            instrument=run.instrument,
            ohlc_source_digest=pm.archive.source_digest,
        )
    )
    if approval.approval_kind is HistoricalExecutionApprovalKind.HUMAN_GOVERNANCE:
        needs_governance.extend(
            _reason(f"position_management_method_requires_human_approval:{method}")
            for method in historical_position_management_methods_requiring_human_approval(pm.policy)
        )
    return fail, needs_governance


def _assemble_result(
    *,
    run_binding: object,
    policy_binding: object,
    economics_approval: object,
    result_id: object,
    correlation_id: object,
    position_management_binding: object = None,
    position_management_approval: object = None,
    ohlc_archive_binding: object = None,
) -> HistoricalExecutionEconomicsResult:
    """The one result assembly path, shared by the builder and verifier re-derivation."""

    pm_ref = require_edge_authority_binding(
        position_management_binding,
        shape=historical_position_management_policy_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("position_management_policy"),
        optional=True,
    )
    archive_ref = require_edge_authority_binding(
        ohlc_archive_binding,
        shape=historical_ohlc_bar_archive_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("ohlc_archive"),
        optional=True,
    )
    if (pm_ref is None) is not (archive_ref is None) or (pm_ref is None and position_management_approval is not None):
        raise _fail("position_management_inputs_incomplete")
    try:
        pm_approval = canonical_historical_position_management_approval(position_management_approval)
    except HistoricalPositionManagementPolicyError as exc:
        raise _fail("position_management_approval_malformed") from exc
    run_ref = require_edge_authority_binding(
        run_binding,
        shape=historical_decision_run_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("run"),
        optional=False,
    )
    policy_ref = require_edge_authority_binding(
        policy_binding,
        shape=historical_execution_economics_policy_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("policy"),
        optional=False,
    )
    result_id = _require_text(result_id, "result_id")
    correlation_id = _require_text(correlation_id, "correlation_id")
    try:
        approval = canonical_historical_execution_economics_approval(economics_approval)
    except HistoricalExecutionEconomicsPolicyError as exc:
        raise _fail("economics_approval_malformed") from exc

    codes, run = _run_authority(run_ref, correlation_id=correlation_id)  # type: ignore[arg-type]
    policy_codes, policy = _policy_authority(policy_ref)  # type: ignore[arg-type]
    codes.extend(policy_codes)
    context: _RunContext | None = None
    if run is not None:
        context_codes, context = _run_context(run)
        codes.extend(context_codes)
    pm: _PositionManagement | None = None
    if pm_ref is not None:
        pm_codes, pm = _position_management_authority(pm_ref, archive_ref)
        codes.extend(pm_codes)
    integrity = _sorted_unique(codes)

    ledgers = _Ledgers()
    mark_series = book_series = ""
    if integrity or run is None or policy is None or context is None or (pm_ref is not None and pm is None):
        status, verdict, verdict_reasons = EdgeEvidenceStatus.REJECTED, EdgeGateVerdict.NOT_EVALUATED, ()
    else:
        fail: list[str] = []
        needs_external: list[str] = []
        needs_governance: list[str] = []
        buckets = (fail, needs_external, needs_governance)
        if run.advances is not True:
            _propagate("run", run.gate_verdict, buckets)
        if policy.advances is not True:
            _propagate("policy", policy.gate_verdict, buckets)
        spec = context.spec
        if spec.market_type.value != policy.market_type:
            fail.append(_reason("market_type_unsupported_for_economics_v1"))
        if policy.instrument != run.instrument:
            fail.append(_reason("economics_policy_instrument_mismatch"))
        if policy.satisfies_fee_model_requirement != spec.fee_model_requirement:
            fail.append(_reason("spec_fee_model_requirement_unsatisfied"))
        if policy.satisfies_slippage_model_requirement != spec.slippage_model_requirement:
            fail.append(_reason("spec_slippage_model_requirement_unsatisfied"))
        if policy.satisfies_latency_sensitivity != spec.latency_sensitivity:
            fail.append(_reason("spec_latency_sensitivity_unsatisfied"))
        max_leverage, leverage_code = _max_leverage(spec)
        if leverage_code is not None:
            fail.append(_reason(leverage_code))
        unit_size = _unit_size(run)
        if unit_size is None:
            fail.append(_reason("unit_size_parameter_unavailable"))
        series_codes, mark_series, book_series = _economic_series(context.dataset, run, policy)
        fail.extend(series_codes)
        if approval is None:
            needs_governance.append(_reason("economics_approval_missing"))
        else:
            needs_governance.extend(
                _reason(f"economics_approval_{name}_mismatch")
                for name in historical_execution_economics_approval_mismatches(
                    approval,
                    policy=policy,
                    strategy_spec_digest=run.strategy_spec_digest,
                    instrument=run.instrument,
                    market_type=spec.market_type.value,
                    data_requirement_registry_digest=context.data_requirement_registry_digest,
                )
            )
        if pm is not None:
            pm_fail, pm_governance = _position_management_reasons(pm, pm_approval, run=run)
            fail.extend(pm_fail)
            needs_governance.extend(pm_governance)
        verdict = resolve_edge_gate_verdict(fail, needs_external, needs_governance)
        if verdict is EdgeGateVerdict.PASS:
            try:
                ledgers = _Simulation(
                    run=run,
                    run_digest=run_ref.expected_digest,  # type: ignore[union-attr]
                    dataset=context.dataset,
                    policy=policy,
                    unit_size=unit_size,  # type: ignore[arg-type]
                    max_leverage=max_leverage,  # type: ignore[arg-type]
                    mark_series=mark_series,
                    book_series=book_series,
                    position_management=pm,
                ).run_all()
            except _EconomicFailure as failure:
                fail.append(_reason(failure.code))
                ledgers = _Ledgers()
            verdict = resolve_edge_gate_verdict(fail, needs_external, needs_governance)
        status = EdgeEvidenceStatus.READY
        verdict_reasons = _sorted_unique(fail + needs_external + needs_governance)

    computed = status is EdgeEvidenceStatus.READY and verdict is EdgeGateVerdict.PASS
    schema_version = _SCHEMA_VERSION if pm_ref is None else _POSITION_MANAGED_SCHEMA_VERSION
    extension: dict[str, object] = {}
    if pm_ref is not None:
        extension = {
            "position_management_policy_binding": pm_ref,
            "position_management_approval": pm_approval,
            "ohlc_archive_binding": archive_ref,
            "position_management_policy_digest": pm_ref.expected_digest,
            "ohlc_archive_digest": archive_ref.expected_digest,  # type: ignore[union-attr]
            "synthetic_position_management_approval_used": pm_approval is not None
            and pm_approval.approval_kind is HistoricalExecutionApprovalKind.TEST_ONLY_SYNTHETIC,
            "stop_tightening_applied": pm is not None and pm.tightening,
            "excursion_protections": tuple(ledgers.protections),
            "protective_obligations": tuple(ledgers.obligations),
            "protective_attempts": tuple(ledgers.attempts),
            "protection_ledger_digest": _ledger_digest(ledgers.protections),
            "obligation_ledger_digest": _ledger_digest(ledgers.obligations),
            "attempt_ledger_digest": _ledger_digest(ledgers.attempts),
        }
        # The bound policy's own schema selects the result's, also for a result that could not be evaluated.
        bound = historical_position_management_policy_from_payload(edge_authority_binding_snapshot(pm_ref))
        if historical_position_management_protective_method(bound) is not None:
            schema_version = _STOP_PATH_SCHEMA_VERSION
            extension["stop_steps"] = tuple(ledgers.stop_steps)
            extension["stop_step_ledger_digest"] = _ledger_digest(ledgers.stop_steps)
    seed = HistoricalExecutionEconomicsResult(
        schema_version=schema_version,
        status=status,
        gate_verdict=verdict,
        advances=computed,
        result_id=result_id,
        correlation_id=correlation_id,
        run_binding=run_ref,  # type: ignore[arg-type]
        run_digest=run_ref.expected_digest,  # type: ignore[union-attr]
        dataset_digest="" if run is None else run.dataset_digest,
        source_manifest_digest="" if run is None else run.source_manifest_digest,
        data_requirement_registry_digest="" if context is None else context.data_requirement_registry_digest,
        executable_binding_digest="" if run is None else run.executable_binding_digest,
        strategy_spec_digest="" if run is None else run.strategy_spec_digest,
        profile_semantics_digest="" if run is None else run.profile_semantics_digest,
        parameter_assignment_digest="" if run is None else run.parameter_assignment_digest,
        parameter_approval=None if run is None else run.parameter_approval,
        instrument="" if run is None else run.instrument,
        market_type="" if context is None else context.spec.market_type.value,
        evaluation_start_ns=0 if run is None else run.evaluation_start_ns,
        evaluation_end_ns=0 if run is None else run.evaluation_end_ns,
        policy_binding=policy_ref,  # type: ignore[arg-type]
        economics_policy_digest=policy_ref.expected_digest,  # type: ignore[union-attr]
        economics_approval=approval,
        conformance=None if policy is None else policy.conformance,
        synthetic_test_facts_used=policy is not None and policy.synthetic_test_facts_used,
        synthetic_test_approval_used=approval is not None
        and approval.approval_kind is HistoricalExecutionApprovalKind.TEST_ONLY_SYNTHETIC,
        funding_series_id="" if run is None else run.funding_series_id,
        mark_series_id=mark_series,
        order_book_series_id=book_series,
        intents=tuple(ledgers.intents),
        fills=tuple(ledgers.fills),
        position_transitions=tuple(ledgers.transitions),
        fee_cashflows=tuple(ledgers.fees),
        funding_cashflows=tuple(ledgers.funding),
        valuations=tuple(ledgers.valuations),
        trades=tuple(ledgers.trades),
        terminal_state=ledgers.terminal,
        intent_ledger_digest=_ledger_digest(ledgers.intents),
        fill_ledger_digest=_ledger_digest(ledgers.fills),
        position_transition_ledger_digest=_ledger_digest(ledgers.transitions),
        fee_ledger_digest=_ledger_digest(ledgers.fees),
        funding_ledger_digest=_ledger_digest(ledgers.funding),
        valuation_ledger_digest=_ledger_digest(ledgers.valuations),
        trade_ledger_digest=_ledger_digest(ledgers.trades),
        simulated_economics_computed=computed,
        integrity_reason_codes=integrity,
        verdict_reason_codes=verdict_reasons,
        result_digest="",
        **extension,  # type: ignore[arg-type]
    )
    return replace(seed, result_digest=edge_payload_digest(_to_payload(seed), _SELF_DIGEST_FIELD))


def _position_management_bindings(
    inputs: object,
) -> tuple[EdgeAuthorityBinding | None, HistoricalPositionManagementApproval | None, EdgeAuthorityBinding | None]:
    if inputs is None:
        return None, None, None
    if (
        type(inputs) is not HistoricalExecutionPositionManagementInputs
        or type(inputs.policy) is not HistoricalPositionManagementPolicy
        or type(inputs.ohlc_archive) is not HistoricalOhlcBarArchive
    ):
        raise _fail("position_management_inputs_malformed")
    try:
        policy_payload = historical_position_management_policy_to_dict(inputs.policy)
        archive_payload = historical_ohlc_bar_archive_to_dict(inputs.ohlc_archive)
    except Exception as exc:  # noqa: BLE001 - a hollow upstream object is a construction error, never a receipt
        raise _fail("position_management_not_serializable") from exc
    policy_ref = build_edge_authority_binding(
        snapshot_payload=policy_payload,
        expected_digest=inputs.expected_policy_digest,
        shape=historical_position_management_policy_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("position_management_policy"),
    )
    archive_ref = build_edge_authority_binding(
        snapshot_payload=archive_payload,
        expected_digest=inputs.expected_ohlc_archive_digest,
        shape=historical_ohlc_bar_archive_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("ohlc_archive"),
    )
    return policy_ref, inputs.approval, archive_ref


def build_historical_execution_economics(
    run: HistoricalDecisionRun,
    *,
    expected_run_digest: str,
    economics_policy: HistoricalExecutionEconomicsPolicy,
    expected_economics_policy_digest: str,
    economics_approval: HistoricalExecutionEconomicsApproval | None,
    result_id: str,
    correlation_id: str,
    position_management: HistoricalExecutionPositionManagementInputs | None = None,
) -> HistoricalExecutionEconomicsResult:
    """Build deterministic historical execution economics for an authenticated decision run.

    ``position_management`` (PROTECTIVE_POSITION_LIFECYCLE_V1) binds a position-management policy, its approval and its
    authenticated OHLC archive: the result is then schema v2 and the protective lifecycle applies (see the module
    docstring). Without it the result is exactly the accepted v1 result. Malformed caller input, a malformed approval or
    a non-serializable upstream object raises ``HistoricalExecutionEconomicsError``. A run or policy that fails
    re-proof yields ``REJECTED``/``NOT_EVALUATED``. Only ``READY`` + ``PASS`` carries economic ledgers.
    """

    if type(run) is not HistoricalDecisionRun:
        raise _fail("run_malformed")
    if type(economics_policy) is not HistoricalExecutionEconomicsPolicy:
        raise _fail("policy_malformed")
    pm_ref, pm_approval, archive_ref = _position_management_bindings(position_management)
    try:
        run_payload = historical_decision_run_to_dict(run)
    except Exception as exc:  # noqa: BLE001 - a hollow run object is a construction error, never a receipt
        raise _fail("run_not_serializable") from exc
    try:
        policy_payload = historical_execution_economics_policy_to_dict(economics_policy)
    except Exception as exc:  # noqa: BLE001 - a hollow policy object is a construction error, never a receipt
        raise _fail("policy_not_serializable") from exc
    run_ref = build_edge_authority_binding(
        snapshot_payload=run_payload,
        expected_digest=expected_run_digest,
        shape=historical_decision_run_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("run"),
    )
    policy_ref = build_edge_authority_binding(
        snapshot_payload=policy_payload,
        expected_digest=expected_economics_policy_digest,
        shape=historical_execution_economics_policy_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("policy"),
    )
    return _assemble_result(
        run_binding=run_ref,
        policy_binding=policy_ref,
        economics_approval=economics_approval,
        result_id=result_id,
        correlation_id=correlation_id,
        position_management_binding=pm_ref,
        position_management_approval=pm_approval,
        ohlc_archive_binding=archive_ref,
    )


def historical_execution_economics_to_dict(result: HistoricalExecutionEconomicsResult) -> dict[str, object]:
    """Canonical JSON-ready mapping of a result, including its self-digest."""

    return _to_payload(result)


def historical_execution_economics_digest(result: HistoricalExecutionEconomicsResult) -> str:
    """Recompute the canonical result digest, excluding only ``result_digest``."""

    return edge_payload_digest(_to_payload(result), _SELF_DIGEST_FIELD)


# --- strict parsing -----------------------------------------------------------------------------------------------------


def _as_str(value: object) -> str:
    if type(value) is not str:
        raise _fail("payload_field_malformed")
    return value


def _as_optional_str(value: object) -> str | None:
    return None if value is None else _as_str(value)


def _as_bool(value: object) -> bool:
    if type(value) is not bool:
        raise _fail("payload_field_malformed")
    return value


def _as_int(value: object) -> int:
    if not historical_execution_wire_int_is_valid(value, minimum=0):
        raise _fail("payload_field_malformed")
    return value  # type: ignore[return-value]


def _as_optional_int(value: object) -> int | None:
    return None if value is None else _as_int(value)


def _as_decimal(value: object) -> str:
    if not historical_execution_decimal_is_canonical(value):
        raise _fail("payload_field_malformed")
    return value  # type: ignore[return-value]


def _as_optional_decimal(value: object) -> str | None:
    return None if value is None else _as_decimal(value)


def _as_str_tuple(value: object) -> tuple[str, ...]:
    if type(value) is not list:
        raise _fail("payload_field_malformed")
    return tuple(_as_str(item) for item in value)


def _as_enum(enum_cls: type[Enum]) -> Callable[[object], Enum]:
    def convert(value: object) -> Enum:
        try:
            return enum_cls(_as_str(value))
        except ValueError as exc:
            raise _fail("payload_field_malformed") from exc

    return convert


def _parse_exact(
    cls: type,
    payload: object,
    converters: Mapping[str, Callable[[object], object]],
    names: list[str] | None = None,
) -> object:
    """``cls`` from exactly ``names`` (default: every field; an omitted field keeps its declared default)."""

    names = [item.name for item in fields(cls)] if names is None else names
    if type(payload) is not dict or set(payload) != set(names):
        raise _fail("payload_fields_malformed")
    return cls(**{name: converters.get(name, _as_str)(payload[name]) for name in names})


def _as_optional(cls: type, converters: Mapping[str, Callable[[object], object]]) -> Callable[[object], object]:
    def convert(value: object) -> object:
        return None if value is None else _parse_exact(cls, value, converters)

    return convert


def _as_records(cls: type, converters: Mapping[str, Callable[[object], object]]) -> Callable[[object], object]:
    def convert(value: object) -> tuple[object, ...]:
        if type(value) is not list:
            raise _fail("payload_field_malformed")
        return tuple(_parse_exact(cls, entry, converters) for entry in value)

    return convert


def _parse_run_binding(value: object) -> EdgeAuthorityBinding | None:
    return parse_edge_authority_binding(
        value,
        shape=historical_decision_run_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("run"),
        optional=False,
    )


def _parse_policy_binding(value: object) -> EdgeAuthorityBinding | None:
    return parse_edge_authority_binding(
        value,
        shape=historical_execution_economics_policy_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("policy"),
        optional=False,
    )


_INTENT_CONVERTERS: dict[str, Callable[[object], object]] = {
    "decision_sequence": _as_int,
    "decision_time_ns": _as_int,
    "target_quantity": _as_decimal,
    "actual_quantity": _as_decimal,
    "delta_quantity": _as_decimal,
    "requested_quantity": _as_decimal,
    "action": _as_enum(HistoricalExecutionIntentAction),
    "side": _as_enum(HistoricalExecutionSide),
    "close_only_clamped": _as_bool,
    "earliest_execution_time_ns": _as_int,
}
_FILL_CONVERTERS: dict[str, Callable[[object], object]] = {
    "outcome": _as_enum(HistoricalExecutionFillOutcome),
    "side": _as_enum(HistoricalExecutionSide),
    "requested_quantity": _as_decimal,
    "filled_quantity": _as_decimal,
    "cancelled_quantity": _as_decimal,
    "fill_ratio": _as_decimal,
    "book_record_digest": _as_optional_str,
    "book_event_time_ns": _as_optional_int,
    "execution_time_ns": _as_optional_int,
    **dict.fromkeys(
        (
            "best_bid_price",
            "best_ask_price",
            "mid_price",
            "spread_bps",
            "half_spread_bps",
            "side_visible_quantity",
            "max_executable_quantity",
            "participation_pct",
            "impact_bps",
            "effective_slippage_bps",
            "fill_price",
            "fill_notional",
        ),
        _as_optional_decimal,
    ),
}
_TRANSITION_CONVERTERS: dict[str, Callable[[object], object]] = {
    "transition_kind": _as_enum(HistoricalExecutionTransitionKind),
    "time_ns": _as_int,
    "prior_quantity": _as_decimal,
    "prior_average_entry_price": _as_optional_decimal,
    "delta_quantity": _as_decimal,
    "post_quantity": _as_decimal,
    "post_average_entry_price": _as_optional_decimal,
    "closed_quantity": _as_decimal,
    "realized_gross_pnl": _as_decimal,
}
_FEE_CONVERTERS: dict[str, Callable[[object], object]] = {
    "time_ns": _as_int,
    "taker_fee_bps": _as_decimal,
    "fill_notional": _as_decimal,
    "fee_amount": _as_decimal,
}
_FUNDING_CONVERTERS: dict[str, Callable[[object], object]] = {
    "funding_sequence_id": _as_int,
    "funding_event_time_ns": _as_int,
    "liability_time_ns": _as_int,
    "funding_rate": _as_decimal,
    "position_quantity": _as_decimal,
    "mark_price": _as_decimal,
    "funding_notional": _as_decimal,
    "cashflow_amount": _as_decimal,
}
_VALUATION_CONVERTERS: dict[str, Callable[[object], object]] = {
    "valuation_sequence": _as_int,
    "valuation_kind": _as_enum(HistoricalExecutionValuationKind),
    "time_ns": _as_int,
    "trigger_digest": _as_optional_str,
    "position_quantity": _as_decimal,
    "average_entry_price": _as_optional_decimal,
    "mark_record_digest": _as_optional_str,
    "mark_price": _as_optional_decimal,
    "unrealized_pnl": _as_decimal,
    "cumulative_realized_gross_pnl": _as_decimal,
    "cumulative_fees": _as_decimal,
    "cumulative_funding": _as_decimal,
    "equity": _as_decimal,
}
_TRADE_CONVERTERS: dict[str, Callable[[object], object]] = {
    "status": _as_enum(HistoricalExecutionTradeStatus),
    "start_time_ns": _as_int,
    "end_time_ns": _as_optional_int,
    "entry_fill_digests": _as_str_tuple,
    "exit_fill_digests": _as_str_tuple,
    "fee_digests": _as_str_tuple,
    "funding_cashflow_digests": _as_str_tuple,
    "realized_gross_pnl": _as_decimal,
    "total_fees": _as_decimal,
    "total_funding": _as_decimal,
    "realized_net_pnl": _as_decimal,
    "unrealized_pnl": _as_optional_decimal,
    "terminal_valuation_digest": _as_optional_str,
}
_TERMINAL_CONVERTERS: dict[str, Callable[[object], object]] = {
    "position_quantity": _as_decimal,
    "average_entry_price": _as_optional_decimal,
    "open_trade_id": _as_optional_str,
    "cumulative_realized_gross_pnl": _as_decimal,
    "cumulative_fees": _as_decimal,
    "cumulative_funding": _as_decimal,
    "unrealized_pnl": _as_decimal,
    "equity": _as_decimal,
}
_CONFORMANCE_CONVERTERS: dict[str, Callable[[object], object]] = {
    **{item.name: _as_bool for item in fields(HistoricalExecutionConformance) if item.type in ("bool", bool)},
    "prdv4_min_slippage_floor_bps": _as_decimal,
    "prdv4_max_visible_depth_cap_fraction": _as_decimal,
}
_RESULT_CONVERTERS: dict[str, Callable[[object], object]] = {
    "status": _as_enum(EdgeEvidenceStatus),
    "gate_verdict": _as_enum(EdgeGateVerdict),
    "advances": _as_bool,
    "run_binding": _parse_run_binding,
    "parameter_approval": _as_optional(StrategyExecutableParameterApproval, {}),
    "evaluation_start_ns": _as_int,
    "evaluation_end_ns": _as_int,
    "policy_binding": _parse_policy_binding,
    "economics_approval": _as_optional(
        HistoricalExecutionEconomicsApproval, {"approval_kind": _as_enum(HistoricalExecutionApprovalKind)}
    ),
    "conformance": _as_optional(HistoricalExecutionConformance, _CONFORMANCE_CONVERTERS),
    "synthetic_test_facts_used": _as_bool,
    "synthetic_test_approval_used": _as_bool,
    "intents": _as_records(HistoricalExecutionIntent, _INTENT_CONVERTERS),
    "fills": _as_records(HistoricalExecutionFill, _FILL_CONVERTERS),
    "position_transitions": _as_records(HistoricalExecutionPositionTransition, _TRANSITION_CONVERTERS),
    "fee_cashflows": _as_records(HistoricalExecutionFeeCashflow, _FEE_CONVERTERS),
    "funding_cashflows": _as_records(HistoricalExecutionFundingCashflow, _FUNDING_CONVERTERS),
    "valuations": _as_records(HistoricalExecutionValuation, _VALUATION_CONVERTERS),
    "trades": _as_records(HistoricalExecutionTrade, _TRADE_CONVERTERS),
    "terminal_state": _as_optional(HistoricalExecutionTerminalState, _TERMINAL_CONVERTERS),
    "simulated_economics_computed": _as_bool,
    "integrity_reason_codes": _as_str_tuple,
    "verdict_reason_codes": _as_str_tuple,
    **dict.fromkeys(_FLAG_NAMES, _as_bool),
}


def _parse_position_management_binding(value: object) -> EdgeAuthorityBinding | None:
    return parse_edge_authority_binding(
        value,
        shape=historical_position_management_policy_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("position_management_policy"),
        optional=True,
    )


def _parse_ohlc_archive_binding(value: object) -> EdgeAuthorityBinding | None:
    return parse_edge_authority_binding(
        value,
        shape=historical_ohlc_bar_archive_payload_is_well_formed,
        error=HistoricalExecutionEconomicsError,
        code=_reason("ohlc_archive"),
        optional=True,
    )


def _as_position_management_approval(value: object) -> HistoricalPositionManagementApproval | None:
    if value is None:
        return None
    try:
        return historical_position_management_approval_from_payload(value)
    except HistoricalPositionManagementPolicyError as exc:
        raise _fail("payload_field_malformed") from exc


_STOP_LEVEL_CONVERTERS: dict[str, Callable[[object], object]] = {
    "milestone": _as_int,
    "effective_from_ns": _as_int,
    "stop_distance": _as_decimal,
    "stop_price": _as_decimal,
}
_STOP_STEP_CONVERTERS: dict[str, Callable[[object], object]] = {
    "step_sequence": _as_int,
    "time_ns": _as_int,
    "milestone": _as_int,
    "kill_switch_level": _as_int,
    "system_state_level": _as_int,
    "favourable_price": _as_decimal,
    "favourable_mark_digest": _as_optional_str,
    "stop_width": _as_decimal,
    "initial_stop_price": _as_decimal,
    "atr_stop_price": _as_decimal,
    "trailing_stop_price": _as_decimal,
    "stop_price": _as_decimal,
}
_PROTECTION_CONVERTERS: dict[str, Callable[[object], object]] = {
    "opened_at_ns": _as_int,
    "basis_price": _as_decimal,
    "atr_interval_ns": _as_int,
    "atr_at_ns": _as_int,
    "atr_value": _as_decimal,
    "atr_run_bar_count": _as_int,
    "atr_latest_bar_close_ns": _as_int,
    "stop_atr_multiple": _as_decimal,
    "stop_levels": _as_records(HistoricalExecutionStopLevel, _STOP_LEVEL_CONVERTERS),
    "max_hold_deadline_ns": _as_int,
    "closed_at_ns": _as_optional_int,
    "closing_fill_digest": _as_optional_str,
    "obligation_id": _as_optional_str,
}
_TRIGGER_CONVERTERS: dict[str, Callable[[object], object]] = {
    "trigger_kind": _as_enum(HistoricalExecutionProtectiveTriggerKind),
    "trigger_time_ns": _as_int,
    "mark_record_digest": _as_optional_str,
    "mark_price": _as_optional_decimal,
    "stop_price": _as_optional_decimal,
    "stop_milestone": _as_optional_int,
}
_OBLIGATION_CONVERTERS: dict[str, Callable[[object], object]] = {
    "status": _as_enum(HistoricalExecutionProtectiveObligationStatus),
    "triggers": _as_records(HistoricalExecutionProtectiveTrigger, _TRIGGER_CONVERTERS),
    "created_at_ns": _as_int,
    "attempt_ids": _as_str_tuple,
    "discharged_at_ns": _as_optional_int,
    "discharging_fill_digest": _as_optional_str,
    "outstanding_quantity": _as_decimal,
    "breach_duration_ns": _as_int,
}
_ATTEMPT_CONVERTERS: dict[str, Callable[[object], object]] = {
    "attempt_sequence": _as_int,
    "attempt_time_ns": _as_int,
    "position_quantity": _as_decimal,
    "requested_quantity": _as_decimal,
    "action": _as_enum(HistoricalExecutionIntentAction),
    "side": _as_enum(HistoricalExecutionSide),
    "earliest_execution_time_ns": _as_int,
}
_RESULT_CONVERTERS.update(
    {
        "position_management_policy_binding": _parse_position_management_binding,
        "position_management_approval": _as_position_management_approval,
        "ohlc_archive_binding": _parse_ohlc_archive_binding,
        "synthetic_position_management_approval_used": _as_bool,
        "stop_tightening_applied": _as_bool,
        "excursion_protections": _as_records(HistoricalExecutionExcursionProtection, _PROTECTION_CONVERTERS),
        "protective_obligations": _as_records(HistoricalExecutionProtectiveObligation, _OBLIGATION_CONVERTERS),
        "protective_attempts": _as_records(HistoricalExecutionProtectiveAttempt, _ATTEMPT_CONVERTERS),
        "stop_steps": _as_records(HistoricalExecutionStopStep, _STOP_STEP_CONVERTERS),
    }
)


def historical_execution_economics_from_payload(payload: object) -> HistoricalExecutionEconomicsResult:
    """Strictly reconstruct a result from its serialized payload (exact fields, types and domains; no proof).

    A v1 payload carries exactly the v1 fields and a v2 payload those and the v2 fields (the later fields take their
    neutral defaults); a v3 payload carries every field. Any other field set or schema version is refused.
    """

    if type(payload) is not dict:
        raise _fail("payload_fields_malformed")
    names = [item.name for item in fields(HistoricalExecutionEconomicsResult)]
    version = payload.get("schema_version")
    if version == _SCHEMA_VERSION:
        names = [name for name in names if name not in (*_RESULT_V2_FIELDS, *_RESULT_V3_FIELDS)]
    elif version == _POSITION_MANAGED_SCHEMA_VERSION:
        names = [name for name in names if name not in _RESULT_V3_FIELDS]
    elif version != _STOP_PATH_SCHEMA_VERSION:
        raise _fail("payload_fields_malformed")
    return _parse_exact(HistoricalExecutionEconomicsResult, payload, _RESULT_CONVERTERS, names)  # type: ignore[return-value]


def historical_execution_economics_payload_is_well_formed(payload: object) -> bool:
    """Binding shape predicate for a result snapshot."""

    try:
        historical_execution_economics_from_payload(payload)
    except Exception:  # noqa: BLE001 - well-formedness is exactly "the strict parser accepts it"
        return False
    return True


def _reassemble_result(result: object) -> HistoricalExecutionEconomicsResult:
    return _assemble_result(
        run_binding=result.run_binding,  # type: ignore[attr-defined]
        policy_binding=result.policy_binding,  # type: ignore[attr-defined]
        economics_approval=result.economics_approval,  # type: ignore[attr-defined]
        result_id=result.result_id,  # type: ignore[attr-defined]
        correlation_id=result.correlation_id,  # type: ignore[attr-defined]
        position_management_binding=result.position_management_policy_binding,  # type: ignore[attr-defined]
        position_management_approval=result.position_management_approval,  # type: ignore[attr-defined]
        ohlc_archive_binding=result.ohlc_archive_binding,  # type: ignore[attr-defined]
    )


def verify_historical_execution_economics(result: object) -> EdgeEvidenceVerification:
    """Re-prove the run, policy and approval and re-derive every ledger from the frozen trace. Total: never raises."""

    return verify_edge_artifact_total(
        result,
        cls=HistoricalExecutionEconomicsResult,
        to_payload=_to_payload,
        parse_payload=historical_execution_economics_from_payload,
        reassemble=_reassemble_result,
        self_digest_field=_SELF_DIGEST_FIELD,
        reason=_reason,
    )


__all__ = [
    "HISTORICAL_EXECUTION_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES",
    "HISTORICAL_EXECUTION_GOVERNED_PAPER_DECISION_PORTFOLIO_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_GOVERNED_PAPER_NON_CLAIM_FLAGS",
    "HISTORICAL_EXECUTION_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_INFORMATION_TIME_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_NON_CLAIM_FLAGS",
    "HISTORICAL_EXECUTION_POSITION_CONCENTRATION_CAP",
    "HISTORICAL_EXECUTION_PROTECTIVE_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_PROTECTIVE_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_SIZING_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_SIZING_BOUND_SCHEDULE_SCHEMA_VERSIONS",
    "HISTORICAL_EXECUTION_CVAR_BUDGET",
    "HISTORICAL_EXECUTION_OPEN_RISK_CAP",
    "HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_SCHEDULE_SCHEMA_VERSIONS",
    "HISTORICAL_EXECUTION_RISK_MEASUREMENT_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_KELLY_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_INCUBATION_EXPOSURE_CAP",
    "HISTORICAL_EXECUTION_INCUBATION_SCHEDULE_SCHEMA_VERSIONS",
    "HISTORICAL_EXECUTION_KELLY_FIT_SCHEDULE_SCHEMA_VERSIONS",
    "HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION",
    "HISTORICAL_EXECUTION_PROTECTIVE_PLAN_SCHEDULE_SCHEMA_VERSIONS",
    "HistoricalExecutionEquityPoint",
    "HistoricalExecutionEquityPointKind",
    "HistoricalExecutionOrderKind",
    "HistoricalExecutionOrderObservation",
    "HISTORICAL_EXECUTION_PROTECTIVE_PLAN_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION",
    "HistoricalExecutionIncubationWindow",
    "HISTORICAL_EXECUTION_KELLY_BLOCKS",
    "HISTORICAL_EXECUTION_KELLY_CAP",
    "HISTORICAL_EXECUTION_KELLY_DECAY",
    "HISTORICAL_EXECUTION_KELLY_FAILURES",
    "HISTORICAL_EXECUTION_KELLY_FRACTION",
    "HISTORICAL_EXECUTION_KELLY_G_WINDOW",
    "HISTORICAL_EXECUTION_KELLY_WINDOW",
    "HISTORICAL_EXECUTION_RISK_BOUND_SCHEDULE_SCHEMA_VERSIONS",
    "HistoricalExecutionCvarBound",
    "HistoricalExecutionKellyFit",
    "HistoricalExecutionKellyStatus",
    "HistoricalExecutionTradeExactValues",
    "historical_execution_close_only_exit_quote",
    "historical_execution_kelly_fit",
    "historical_execution_risk_rational_text",
    "HistoricalExecutionDepthCap",
    "HistoricalExecutionExcursionProtection",
    "HistoricalExecutionExposureEnvelope",
    "HistoricalExecutionFlattenWindow",
    "HistoricalExecutionPositionManagementInputs",
    "HistoricalExecutionProtectiveAttempt",
    "HistoricalExecutionProtectiveChild",
    "HistoricalExecutionProtectiveObligation",
    "HistoricalExecutionProtectiveObligationStatus",
    "HistoricalExecutionLiquidityWindow",
    "HistoricalExecutionProofOrder",
    "HistoricalExecutionProtectivePlan",
    "HistoricalExecutionReferenceAdv",
    "HistoricalExecutionRequestBound",
    "HistoricalExecutionRiskStateStep",
    "HistoricalExecutionScheduleChild",
    "HistoricalExecutionScheduleEvent",
    "HistoricalExecutionScheduleEventKind",
    "HistoricalExecutionSplittingGate",
    "HistoricalExecutionTriggerProof",
    "HistoricalExecutionProtectiveTrigger",
    "HistoricalExecutionProtectiveTriggerKind",
    "HistoricalExecutionProtectiveWindow",
    "HistoricalExecutionStopLevel",
    "HistoricalExecutionStopStep",
    "historical_execution_admission_schedule_to_dict",
    "HistoricalExecutionAdmissionSchedule",
    "HistoricalExecutionAdmissionWindow",
    "HistoricalExecutionDecisionExactValues",
    "HistoricalExecutionDecisionPortfolioSnapshot",
    "HistoricalExecutionEconomicsError",
    "HistoricalExecutionEconomicsResult",
    "HistoricalExecutionFeeCashflow",
    "HistoricalExecutionFill",
    "HistoricalExecutionFillOutcome",
    "HistoricalExecutionFundingCashflow",
    "HistoricalExecutionGovernedPaperDecisionPortfolio",
    "HistoricalExecutionGovernedPaperDerivation",
    "HistoricalExecutionGovernedPaperOutcome",
    "HistoricalExecutionIntent",
    "HistoricalExecutionIntentAction",
    "HistoricalExecutionPositionTransition",
    "HistoricalExecutionSide",
    "HistoricalExecutionStressOutcome",
    "HistoricalExecutionStressScenario",
    "HistoricalExecutionStressScenarioKind",
    "HistoricalExecutionTerminalState",
    "HistoricalExecutionTrade",
    "HistoricalExecutionTradeStatus",
    "HistoricalExecutionTransitionKind",
    "HistoricalExecutionValuation",
    "HistoricalExecutionValuationKind",
    "build_historical_execution_economics",
    "canonical_historical_execution_admission_schedule",
    "canonical_historical_execution_stress_scenario",
    "historical_execution_admission_schedule_digest",
    "historical_execution_economics_digest",
    "historical_execution_economics_from_payload",
    "historical_execution_economics_payload_is_well_formed",
    "historical_execution_economics_to_dict",
    "historical_execution_governed_paper_decision_portfolio_digest",
    "historical_execution_governed_paper_decision_portfolio_to_dict",
    "historical_execution_governed_paper_outcome_digest",
    "historical_execution_governed_paper_outcome_to_dict",
    "historical_execution_governed_paper_prefix_digest",
    "historical_execution_latest_visible_mark",
    "historical_execution_stress_outcome_digest",
    "historical_execution_stress_outcome_to_dict",
    "historical_execution_stress_scenario_digest",
    "simulate_historical_execution_governed_paper",
    "simulate_historical_execution_governed_paper_decision_portfolio",
    "simulate_historical_execution_governed_paper_derivation",
    "simulate_historical_execution_stress",
    "verify_historical_execution_economics",
]
