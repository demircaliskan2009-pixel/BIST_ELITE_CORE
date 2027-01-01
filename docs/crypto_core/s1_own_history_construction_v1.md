# S1 own-history construction v1

> **Status: CONSTRUCTION CANDIDATE** (2026-12-31), repaired once after its first protected independent audit. It awaits
> the re-audit of that repair, exact-head CI and a human merge decision.

`S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1` builds the items C-1 to C-7 that the [measurement
doctrine](s1_own_history_measurement_doctrine_adoption_v1.md) (D1 to D7) and the [residual
doctrine](s1_own_history_residual_doctrine_adoption_v1.md) (P-1 to P-6) leave to a construction: what the own paper
history of one lineage proves about its edge, and the entry checks, allocation and seal that read it. It runs on the one
paper engine, over authenticated historical records.

In production it defines no reading and admits no entry. It qualifies no source, approves no release, record or weight,
and places no order. The doctrines govern; names such as RD-11 and FA-13 are theirs. This record says where each rule is
built, how it is checked, and what stays refused.

## 1. Modules

All modules are in `src/crypto_core/validation/`. The letters are used in the coverage tables.

| Module | What it does | Read by |
|---|---|---|
| ENG `historical_execution_economics.py` | The one engine. Schedule v12 runs exactly as v11 and also records, in memory only, every submitted order and the exact equity at every change | OWN |
| SRC `governed_paper_own_history_source.py` (new) | What a replay cannot prove by itself: the qualified source, its coverage statements and revocations, and the releases of a quarantine. It proves form, lineage and knowledge of each | OWN, SEAL |
| EST `governed_paper_edge_state.py` (new) | The PRDV4 §1.6 state machine over ordered observations. It measures nothing | OWN |
| OWN `governed_paper_own_history.py` (new) | The one derivation and its public verifier: NAV path, returns, signal, hit rate, drawdown, score, states, fill rates, completions, and the decided checks of every decision and rebalance | INC, SIZ, GATE, SEAL |
| ACT `governed_paper_edge_activation.py` (new) | Composes the activation A_e from four decided legs | SIZ, GATE |
| REG `governed_paper_regime_state.py` | The accepted regime evidence. New is a reader of its activation legs at any instant | SIZ, GATE |
| INC `governed_paper_incubation_authority.py` | The accepted incubation authority. New is U1 to U4, measured on OWN | SIZ, GATE, SEAL |
| ALL `governed_paper_allocation_envelope.py` | The accepted allocation. New is a timeline over decided comparisons, whose segments carry the weight and, apart from it, the exposure limit | SIZ, SEAL |
| SIZ `governed_paper_sizing_chain.py` | The accepted sizing evidence. New is rule v3, which reads that timeline and derives the fill-time envelopes from it | GATE, SEAL |
| GATE `governed_paper_entry_safety.py` | Rule set v15: the checks of v14, with the ones of section 5 read on the own history | SEAL |
| SEAL `governed_admitted_variant_paper_execution.py` | Day seal v16 and lineage evidence v16 | Lineage verification |

The protective ledger (`governed_paper_protective_lifecycle_ledger.py`) accepts a run under schedule v12 as it accepts
one under v11. Nothing else in it changed.

## 2. Versions

| Contract | Latest accepted | New |
|---|---|---|
| Admission schedule | v11 | v12 |
| Governed outcome | v6 | unchanged |
| Own-history evidence | none | v2 |
| Own-history qualification, revocation and capture; edge-health release | none | v1 |
| Incubation evidence | v1 | v3 |
| Allocation timeline, sizing evidence, sizing chain | v1 | v3 |
| Entry rule set | v14 | v15 |
| Day seal and lineage evidence | v15 | v16 |

- The skipped numbers were used with other meanings by the closed, unmerged pull requests #453, #456 and #461.
- No new identifier occurs on accepted main, so no accepted record can be read under one.
- A lineage uses the new versions from day 0 or never, on top of the accepted protective lifecycle lineage.
- Every earlier schedule, outcome, evidence, rule set and seal keeps its bytes. The accepted tests that pin their digests
  pass unchanged.

## 3. Coordinates and knowledge

A reading is taken at one coordinate: an instant in nanoseconds and one of the engine's six phases, in the engine's
order. Every fact has a coordinate and an instant from which it is known.

| Fact | Its coordinate | Known from |
|---|---|---|
| Funding settlement | Its liability instant, `FUNDING` | The publication of its final rate |
| Mark | Its visibility, `FUNDING` | The same instant |
| End of a mark's validity | The first nanosecond past the staleness bound, `FUNDING` | The same instant |
| Strategy evaluation | Its instant, `DECISION` | The same instant |
| Submission | `DECISION` for an intent, `PROTECTIVE` for scheduled protective work, `FILL` for an attempt that a fill leaves behind | The same instant |
| Fill, and the close it completes | The visibility of its book, `FILL` | A fill at once; a closed trade once every settlement it carries is published and none can be missing |
| Order that met no book | The end of its window, `PROTECTIVE` | When the books of that window are proven complete |
| Completed UTC day | The midnight after it, `UTC_DAY_BOUNDARY` | When its closing NAV is known |
| Source approval or revocation | Its own instant | The same instant |
| Coverage statement | The interval it covers | The instant it states |

- A decision reads the earlier phases of its own instant and its own evaluation. It reads nothing that it submits or
  fills, and no attempt that a fill of that instant leaves behind.
- Windows and deadlines depend on nanoseconds alone. They are open at the old end and closed at the new one.
- Later knowledge acts forward only. A reading that was unproven at its instant stays unproven, whatever is learned
  later.
- Booking and knowledge are two facts. A settlement is booked at its liability instant, and its amount is visible from
  the publication of its final rate. The evidence keeps both instants for each settlement, each opening NAV and each
  closed trade. The digest of a day holds what its equity points show at their own instants, so no funding: the
  settlements carry that, and with them the points give every equity exactly.
- A replay proves what its dataset holds, not that the dataset holds everything. Wherever completeness matters, the
  coverage of an admitted source has to state it.

## 4. What is measured

| Quantity | Definition | Without a value when |
|---|---|---|
| Own NAV (C-1) | Initial equity + realized − fees + funding + unrealized, exact, at every booking, mark, mark expiry and midnight. It is verified once every settlement in it is published and an admitted source covers its settlements and its mark | An open position has no valid mark, or a settlement is unpublished or may be missing |
| Daily return, Sharpe_30d and Sharpe_90d (C-2) | `NAV_end / NAV_start − 1`; mean over sample deviation (n − 1), times sqrt(365), over the latest 30 or 90 completed days | A day is unproven, days are too few, the variance is zero, or a NAV is not positive |
| Signal stability (C-3) | `1 − CV / 2`, clamped, over the exact signed mean of the latest N final rates at every evaluation of the last 30 days | One evaluation had fewer than N rates, there are fewer than two evaluations, or the mean is not positive |
| Hit rate (P-6) | Closed excursions with a positive exact net, over all closed ones; 0.5 below ten known ones | The outcome of one member is unknown |
| Drawdown (P-5) | `1 − NAV / peak`, with the peak since genesis, never reset | Any stretch of an open position since genesis is unvalued or uncovered |
| Edge health score (C-4) | 0.30 Sharpe + 0.25 hit rate + 0.25 drawdown + 0.20 stability | One component has no value |
| Fill rate of the last 10 or 20 orders (C-5) | Equal-weighted mean of filled over requested quantity. The one of 20 also has its class | One of them is unresolved, or there are too few |

**Four categories.** A quantity is defined, proven insufficient, missing or unproven, or complete but without a value.
Only the second can be excepted by an incubation record. Too few days are proven insufficient only while each day so far
is known. A complete window with zero variance is the fourth category and never returns to the second.

**Numbers.** Everything is an exact rational except the two roots, in the Sharpe ratio and in CV. The score is kept as a
rational plus one root minus another. A comparison is decided by integer bounds where they suffice and by squaring
otherwise. The 18-digit bounds in the evidence are for reading; no comparison uses them.

**What can be proven early.** Two verified NAVs, the one of now and an earlier one, prove a fall at least as deep as the
one between them, because whatever is missing between them can only raise the peak. At 5 percent or more that is a breach,
although no exact drawdown exists. One verified NAV proves nothing, nor does a NAV that no source verifies: without an
admitted source there is no bound, no episode and no refusal by drawdown. The bound is never above 1 and proves no pass. A
score or a fill rate fails before its window is full when every possible completion fails. Nothing passes early.

**Execution class (D5).** The exact fill rate of the last 20 orders is OPTIMAL above 0.90, DEGRADED above 0.70 up to 0.90
itself, IMPAIRED from 0.50 up to 0.70 itself, and HALTED below 0.50. Only OPTIMAL and DEGRADED activate the edge. The check
names the class, and so do the fill-rate leg, the allocation candidate and FB-ACTIVATION. A rate without a value has no
class, also where every completion of it is refused. The class is this leg's alone: an OPTIMAL execution condition would
also need the exchange's latency and API health, which stay unproven (X-H1). The fill rate of 10 orders is the entry veto
NT-X02 and has no class.

**States.** `STATE_NOT_ESTABLISHED` is a status of the evidence, not a state. The first proven score, or a proven breach,
establishes the first state. DISABLED leaves only for WARNING, after 48 hours in which every observation proves at least
0.40. The second transition into DISABLED within 30 days enters QUARANTINE, which only a release ends, after at least 14
days, back to DISABLED. While an earlier observation may still turn out to be a disable, no state is proven. Such a
disable acts when it becomes known, not before, and its 48 hours can begin at that same instant.

**Orders.** An order exists once it has passed every check before its submission. From then on it counts: 1 when filled,
its filled share when partly filled, 0 when refused, rejected or conclusively unfilled, unknown otherwise. The
denominator is what the engine asked for, after its close-only clamp. The engine's own order id names the run, so it
changes with each longer replay; `submission_id` is built from the content and stays the same.

## 5. What an entry reads

| Check | Compares | Proven refusal | Can be excepted for |
|---|---|---|---|
| NT-E01 | Score at least 0.30 | Below it, or below it for every possible Sharpe_30d | U1 |
| NT-E02 | EF-8 first, then the own state | EF-8 DISABLED or QUARANTINE; own DISABLED or QUARANTINE | U1, while no state is established |
| NT-E04 | Score above 0.50 | Not above it, and only while the genesis sleeve is the whole portfolio | U1 |
| NT-X02 | Fill rate of 10 orders at least 0.50 | Below it, or below it for every completion | U3 |
| FB-ACTIVATION | Market-state columns, fill rate of 20 orders above 0.70, exchange health | One proven refusal of any leg | U4, for the fill-rate leg alone |
| ENVELOPE-FIT | Usage against the exposure limit at the decision | Above the weight, above half of it under a proven DECAY_ALERT, or any usage of a proven non-member | An incubation member within 0.08 of NAV |
| SCALE-1, score term | Score at least 0.70 | Below it | U1 |
| SCALE-1, DE-WEIGHT term | No DECAY_ALERT | A proven alert | U1 and U2 |

- A refusal that is proven is never excepted. SYSTEM-STATE counts a proven NT-X02 failure as the condition it is, and an
  exception as unknown.
- An exception needs an ACTIVE record that selects every class the check is open for. Each of U1 to U4 loses it at the
  first instant whose decision finds that history complete, and never regains it. The record graduates at the latest of
  these ends, U5 included where it is selected.
- HIT_RATE_ALERT is recorded and refuses nothing (RD-14). BOOST is recorded and changes nothing: the weight of one member
  is the same for every value of it.

**Allocation.** It is decided at every UTC midnight and at every own state transition. One proven member has the exact
weight 2/5. One candidate whose fill-rate leg and Sharpe_30d are both open, and nothing else, is an incubation member: it
has no weight, only the exposure bound 2/25. A proven refusal makes a non-member with the envelope 0. Everything else is
unknown and has no envelope at all. A decision and a fill both read the segment that contains their own instant.

**Exposure limit under a DECAY_ALERT (PRDV4 §1.7, companion §4.3).** The weight stays 2/5 and the residual 3/5; the limit
of what an order may add is a second value beside them.

| DECAY_ALERT at the instant | Weight | Limit |
|---|---|---|
| Proven absent | 2/5 | 2/5 |
| Proven | 2/5 | 1/5 |
| Neither: Sharpe_90d or Sharpe_30d missing, unproven or without a value | 2/5 | 1/5, the only value both answers allow |

- The factor 1/2 comes after the projection. The floor of 0.05 takes nothing of it back, and the released share goes to no
  other edge.
- The limit follows the alert from the instant that decides it, not from the next midnight on. A member therefore starts
  with 1/5 and reaches 2/5 once its 90th day proves that there is no alert.
- SCALE-1 refuses the entry of a decision under a proven alert as well. That is a refusal and no second factor.
- An order admitted before an alert does not fill after it. An alert is proven when a day ends, and that midnight finds the
  waiting order unresolved: the fill rate is open, no membership is proven, and the fill has no limit to use.
- Usage above 1/5 while the alert is open is blocked, not refused. An incubation member keeps 2/25 and a non-member 0.
- A member whose first 90 days are not over enters on an exception of the incubation record, so that record's own bound of
  2/25 applies to its fill as well. It is the tighter one until day 90.
- The engine asks for the limit where a fill adds exposure. A position that a lower limit finds open stays as it is until
  its own exit, and every reduction passes: no accepted rule sells for a DE-WEIGHT.

## 6. One causal fixed point

The own history follows from a run whose admissions it decides. The seal settles both together: it starts with every
entry refused, no incubation bound, no envelope and the plan of the integrity proofs alone, and replaces all four by what
the run under them implies, until they reproduce themselves.

Every reading, completion, rebalance and envelope rests on what the run did before its own coordinate. So once a state is
right up to a coordinate, the next one is right there too, and it stays right. If a state returns without having
reproduced itself, that order was broken: the day is refused, and no order is chosen to settle it.

The same argument gives the prefix rule. A longer replay repeats every earlier fact, so each seal can require that the
prefix before its day equals the one the previous seal closed with.

A prefix holds what was visible before its cut and nothing else. Of a settlement booked before the cut and published at or
after it, it holds the liability instant alone; the opening NAV and the closed trade that contain it keep their other facts
and lose their amounts. Two lineages that differ only in such a rate have one prefix. The moment the rate is visible, the
next prefix binds it, and a change of any amount that was visible is another prefix.

The engine's outcome is another record: it books each settlement at its liability with the rate that later became final,
as accepted main does. A replay without that rate is refused, so a day whose last settlement is still unpublished at its
end cannot be sealed then. Nothing here changes that rule.

Tests: L `the_fixed_point_settles_the_envelopes_with_the_refusals_or_settles_nothing`,
H `every_shorter_replay_is_the_exact_prefix_of_a_longer_one`,
H `two_histories_that_differ_only_in_a_later_publication_have_one_past`,
H `a_prefix_binds_each_known_amount_beside_an_earlier_unknown_one`,
L `a_shorter_replay_is_the_exact_prefix_of_the_whole_life`,
L `a_rate_published_hours_after_its_settlement_crosses_no_seal_early`.

## 7. Independent verification

The public verifier of OWN re-runs the engine from the authenticated result and its anchor under the schedule of the
outcome in question, rebuilds every field, and accepts nothing that differs, resealed or not. It also holds what the
engine observed against the ledgers of that replay: every amount of every valuation, the sum of the booked amounts at
every point, both quantities and the end of every order, and the net of every closed trade. A flow that no ledger
explains is refused (H `an_observed_fact_the_ledgers_do_not_carry_is_refused`). The lineage evidence proves every day
again from its inputs.

The tests hold a second implementation against the evidence: the NAVs, both ratios, the score, the orders and the whole
state history, recomputed from the ledgers and the records alone. It shares no code with OWN or EST and also runs over
random lineages.

It takes as given:

- the one engine, whose execution, amounts and order the accepted tests cover;
- the schedule of the outcome. The verifier proves that the outcome is that schedule's own replay. That the schedule is
  the right one is proven by the seal (section 6) and, for its protective part, by the protective ledger;
- the genesis authority behind the lineage's identities, which the seal verifies;
- whatever an approval table admits: that a source missed nothing, who approved it, who authorized a release, and when a
  revalidation was known (E-1, E-2, R-2 and R-3).

## 8. Gate, seal and lineage

- **The history is derived, never supplied.** A day supplies the source known at its end and the EF-8 receipts of the
  earlier days. No count, score, flag, state or peak is an input.
- **The source only grows.** Each seal binds the qualification, the revocations, the releases and the capture with the
  number of its segments. The next day has to hold the same artifacts, and each new one has to have become known within
  that day. A lineage has one source; it may join later, on the day it was approved
  (S `a_source_grows_only_by_what_became_known_from_the_day_on`,
  S `a_source_may_join_later_but_only_on_the_day_it_was_approved`).
- **The receipts are one chain** from the genesis receipt to the closing head. EF-8 stays its own authority: its refusal
  comes first, moves no own state, and no own state or release lifts it
  (S `the_receipts_are_one_chain_from_the_lineages_own_genesis_receipt`).
- **A release has grounds or it is refused.** It names the quarantine it ends, comes at least 14 days after it, and rests
  on a passing revalidation of the same subject. Every out-of-sample window of that revalidation starts after the disable.
  It was known no earlier than its evidence ended and before the release was authorized, and it was consumed neither by the
  genesis admission, nor by an EF-8 activation, nor by an earlier release.
- **An order survives the seal.** One that is pending at midnight stays unknown in that seal and gets its end on the day
  it ends. An order refused at its fill stays in the population as 0.
- **Attempts are not orders.** The 21 attempts, 91 days and 0.08 of NAV of the incubation record are unchanged, and
  protective orders count for the fill rates alone.

## 9. What stays refused or open

| Gate | In this construction | Shown by |
|---|---|---|
| R-1, weights of two or more members | BLOCKED. No rounding stands in for an irrational weight | D `two_proven_members_stay_blocked_until_their_irrational_weights_are_decided` |
| R-2, release authorization | The production table admits no release | S `production_admits_no_artifact_and_the_test_table_only_synthetic_ones`<br>S `a_fresh_passing_revalidation_of_the_same_subject_grounds_a_release` |
| R-3, when a revalidation was known | A statement of the release, which nothing here proves | S `a_release_without_one_of_its_grounds_is_refused` |
| E-1, source qualification | The production table admits no source, so no quantity is defined, no NAV is verified and nothing is excepted. Only a fill rate that no completion could lift still refuses, because it rests on the engine's own orders | H `the_production_table_admits_no_source`<br>H `without_a_source_no_nav_is_verified_and_no_fall_of_it_disables_anything`<br>H `an_approval_or_a_revocation_acts_at_its_own_nanosecond`<br>L `an_entry_needs_every_table_and_every_covered_class` |
| E-1, exchange health (X-H1) | Unproven in production, so A_e never passes. A simulated fill proves nothing about it | A `exchange_health_is_unproven_in_production_and_stated_only_by_a_test`<br>L `an_entry_needs_every_table_and_every_covered_class` |
| E-2, provenance of the signal | The executed binding is a field of the source qualification, and production admits none | S `a_foreign_reordered_or_malformed_context_is_refused`<br>H `an_observed_fact_the_ledgers_do_not_carry_is_refused` |
| E-3, registry bases and signed decisions | Unchanged. No incubation record is created or approved | I `a_class_is_covered_only_under_an_active_record_that_selects_it`<br>L `in_production_the_first_day_of_an_own_history_lineage_is_blocked` |
| G-1, every other gate | Unchanged. The calibration, margin, crowding, capacity and leverage terms and NT-D01 stay open or refused, and offline replay decides no monitoring cadence | L `an_entry_needs_every_table_and_every_covered_class`<br>L `in_production_the_first_day_of_an_own_history_lineage_is_blocked` |
| The own history of another sleeve | Nothing measures it. It blocks a membership and never proves NT-E04 false | D `another_sleeve_of_the_portfolio_is_unknown_and_blocks_the_own_membership`<br>G `no_valid_edge_is_proven_only_over_the_whole_portfolio` |

## 10. Observations

These follow from the adopted texts. None is changed here.

1. **A realized drawdown of 5 percent is final.** The peak is never reset, a disabled edge opens nothing, and without a
   position its NAV cannot recover.
2. **Thirty idle days are final too.** Their returns are all zero, zero variance leaves no score, and without a score no
   entry can end the idleness. A released edge therefore has less than 30 days from its last trade to recover.
3. **The 20th order has to come before the 30th day.** An incubation member needs its fill-rate leg and Sharpe_30d open
   together (companion §4.1). If day 30 completes first, the membership stays unknown and no entry can add the missing
   orders; only a position that is still open can. If the 20th order comes first, entries pause until day 30.
4. **A gap in the captured funding series costs more with a position than without one.** With an open position no exact
   drawdown exists after it. While flat, the score returns once the last affected evaluation is 30 days old.
5. **At a midnight with an open position the settlement of that instant is still unpublished.** A decision in that gap is
   blocked. It is not excepted, because a history that waits for a known publication is unproven, not insufficient.
6. **A lineage has one source.** After its revocation nothing is proven again, and no second source can take its place.
7. **Two submissions never share a nanosecond.** The engine keeps one order in flight, and a book is later than the order
   it fills. The rows of the doctrine about equal submission instants have no case here.
8. **After day 90, a position held over a midnight halves the limit for a moment.** The day it closes is unknown until its
   settlement is published, so nothing excludes an alert until then, 10 seconds later in the test worlds. Only an
   increase of the position in that gap could meet the lower limit.

## 11. Coverage

Test files, in `tests/crypto_core/validation/`. The rows name the most specific tests, without the prefix `test_`. All
sources, approvals, releases and statements of exchange health in the tests are synthetic, and the tables that admit them
exist only in tests.

| Letter | File |
|---|---|
| H | `test_governed_paper_own_history.py` |
| R | `test_governed_paper_own_history_random_worlds.py` |
| M | `test_governed_paper_edge_state.py` |
| S | `test_governed_paper_own_history_source.py` |
| E | `test_historical_execution_own_history_facts.py` |
| A | `test_governed_paper_edge_activation.py` |
| D | `test_governed_paper_decided_allocation.py` |
| I | `test_governed_paper_own_history_incubation.py` |
| G | `test_governed_paper_own_history_gate.py` |
| L | `test_governed_paper_own_history_lineage.py` |

### 11.1 Items

Every item is rebuilt by the public verifier of OWN and again by SEAL for each day (H
`the_verifier_rebuilds_every_field_and_refuses_resealed_changes`, L
`a_forged_own_history_fact_never_verifies_even_resealed`, L `the_lineage_evidence_is_v16_and_re_proves_every_day`).

| Item | From producer to consumers | Supported case | Adjacent refusal |
|---|---|---|---|
| C-1 | ENG path → OWN → C-2, C-4, INC, SEAL | E `the_path_books_every_change_exactly_and_follows_the_mark_of_an_open_position`<br>H `every_defined_quantity_is_the_ledgers_own_arithmetic` | H `an_observed_fact_the_ledgers_do_not_carry_is_refused`<br>H `a_stale_mark_ends_every_exact_drawdown_for_good_but_not_a_later_proven_breach` |
| C-2 | C-1 → OWN → C-4, INC, GATE, ALL | H `the_long_window_and_its_alerts_are_exact`<br>L `the_decay_that_refuses_day_93_is_the_ledgers_own_arithmetic` | H `zero_variance_is_complete_undefined_and_never_insufficient_again`<br>H `a_day_that_waits_for_a_settlement_is_unproven_not_insufficient` |
| C-3 | The decision run and its records → OWN → C-4 | H `every_scheduled_evaluation_is_a_member_whatever_became_of_it`<br>H `the_exact_mean_decides_where_its_rendering_says_the_opposite` | H `an_evaluation_without_a_full_window_blocks_while_it_is_inside_the_30_days`<br>H `a_mean_that_is_not_positive_is_undefined_and_is_never_made_positive` |
| C-4 | C-1 to C-3 → OWN, EST → GATE, ALL | L `a_disabled_edge_enters_again_only_after_its_recovery_and_a_second_breach_locks_it`<br>R `a_random_lineage_has_the_history_its_ledgers_prove` | L `a_proven_bad_score_is_refused_on_an_active_record_and_a_proven_reduction_before_any_score`<br>H `a_gap_that_is_never_closed_leaves_the_state_unproven_for_good` |
| C-5 | ENG orders → OWN → INC, GATE, ACT | E `every_submission_is_observed_once_with_its_exact_quantities_and_end`<br>L `ten_sealed_days_enter_on_real_exceptions_and_then_on_an_ordinary_fill_rate` | L `one_more_unusable_book_refuses_the_same_entry_under_the_same_active_record`<br>L `an_order_pending_at_a_seal_stays_unknown_there_and_resolves_only_later` |
| C-6 | OWN → INC → GATE, SIZ | I `a_record_over_all_five_classes_graduates_when_the_last_own_history_is_complete`<br>H `each_covered_class_completes_where_its_last_member_is_known` | I `a_completion_after_the_bound_cannot_graduate_an_expired_record`<br>I `a_missing_or_disputed_history_is_ordinary_and_never_excepted` |
| C-7 | OWN, INC, REG → GATE, ACT, ALL, SIZ → ENG envelopes, SEAL | L `a_lineage_lives_from_its_first_exceptions_through_graduation_to_its_own_decay` | L `an_entry_needs_every_table_and_every_covered_class`<br>L `a_fill_reads_the_envelope_of_its_instant_and_a_refused_order_stays_counted`<br>L `an_order_that_meets_the_halved_limit_is_refused_at_its_fill` |

### 11.2 Paths into an entry

Each row is shown on a whole lineage where possible: one entry that the path lets through, and the nearest one that it
refuses.

| Path | Lets through | Refuses |
|---|---|---|
| Score → NT-E01, NT-E04 | L `a_lineage_lives_from_its_first_exceptions_through_graduation_to_its_own_decay` | L `a_proven_bad_score_is_refused_on_an_active_record_and_a_proven_reduction_before_any_score`<br>H `the_health_thresholds_are_inclusive_except_nt_e04` |
| State → NT-E02 | L `a_disabled_edge_enters_again_only_after_its_recovery_and_a_second_breach_locks_it` (day 33) | L `a_disabled_edge_enters_again_only_after_its_recovery_and_a_second_breach_locks_it` (days 31 and 41)<br>L `a_drawdown_breach_disables_the_edge_before_any_health_score_exists` |
| Release → state → NT-E02 | L `a_released_edge_starts_disabled_and_has_to_prove_its_48_hours_again` (grounds stated by the test) | L `a_disabled_edge_enters_again_only_after_its_recovery_and_a_second_breach_locks_it` (a release on evidence already used) |
| EF-8 → NT-E02 | L `ten_sealed_days_enter_on_real_exceptions_and_then_on_an_ordinary_fill_rate` | L `an_ef8_disable_keeps_an_entry_out_or_ends_its_order_and_moves_no_own_state` |
| 10 orders → NT-X02, SYSTEM-STATE | L `ten_sealed_days_enter_on_real_exceptions_and_then_on_an_ordinary_fill_rate` (exactly 1/2) | L `one_more_unusable_book_refuses_the_same_entry_under_the_same_active_record` (4/10)<br>G `the_system_state_counts_a_proven_fill_rate_failure_and_nothing_an_exception_leaves_open` |
| 20 orders → A_e → FB-ACTIVATION | L `a_lineage_lives_from_its_first_exceptions_through_graduation_to_its_own_decay` | L `one_more_unusable_book_refuses_the_same_entry_under_the_same_active_record` (14/20 at best)<br>H `the_activation_fill_leg_needs_strictly_more_than_0_70_over_20_orders` |
| Class of 20 orders → A_e, allocation, FB-ACTIVATION | G `the_activation_shows_the_class_of_the_fill_rate_and_of_nothing_else`<br>D `the_execution_class_of_a_candidate_fits_its_activation` | A `a_leg_never_carries_a_class_its_status_cannot_have`<br>H `a_fill_rate_of_exactly_one_half_is_impaired_and_below_it_halted` |
| Market state → A_e | L `the_market_state_leg_is_read_from_the_lineages_own_books` | L `an_entry_needs_every_table_and_every_covered_class` (no books) |
| Exchange health → A_e | none in production; a test states it | A `exchange_health_is_unproven_in_production_and_stated_only_by_a_test` |
| Score → SCALE-1 | L `a_lineage_lives_from_its_first_exceptions_through_graduation_to_its_own_decay` | L `a_proven_bad_score_is_refused_on_an_active_record_and_a_proven_reduction_before_any_score` |
| DECAY_ALERT → SCALE-1 | L `a_lineage_lives_from_its_first_exceptions_through_graduation_to_its_own_decay` (day 91) | the same lineage on day 93<br>L `the_decay_that_refuses_day_93_is_the_ledgers_own_arithmetic`<br>H `the_decay_alert_is_strictly_below_half_with_its_sign` |
| DECAY_ALERT → limit → decision, fill | D `an_alert_moves_the_limit_from_its_own_instant_and_nothing_else_of_the_allocation`<br>L `an_order_that_meets_the_halved_limit_is_refused_at_its_fill` (the same order at 19.8 and at 7.9 percent)<br>L `the_same_order_fills_once_90_days_exclude_the_alert` | L `an_order_that_meets_the_halved_limit_is_refused_at_its_fill`<br>L `an_order_on_its_way_when_an_alert_is_proven_never_fills`<br>D `a_members_usage_fits_the_limit_of_its_alert_exactly`<br>L `a_schedule_that_gives_a_member_its_whole_weight_under_an_open_alert_is_not_its_own` |
| BOOST → allocation | D `the_single_proven_member_has_the_exact_rational_two_fifths_and_boost_cannot_move_it` | H `boost_needs_all_three_strict_conditions`<br>H `a_missing_ratio_leaves_boost_open_only_for_its_covered_class` |
| Member → weight 2/5 | L `a_lineage_lives_from_its_first_exceptions_through_graduation_to_its_own_decay` | D `an_unknown_candidate_blocks_every_membership_but_never_a_proven_non_member`<br>D `two_proven_members_stay_blocked_until_their_irrational_weights_are_decided` |
| Incubation member → 2/25 | D `an_incubation_member_fits_up_to_exactly_eight_percent_of_the_nav_and_is_excepted_never_passed` | D `an_incubation_member_has_no_weight_and_needs_both_legs_open_together`<br>L `an_exhausted_record_ends_the_membership_at_the_first_rebalance_after_its_last_attempt`<br>G `an_incubation_envelope_is_excepted_only_while_its_record_is_active` |
| Allocation → fill | L `ten_sealed_days_enter_on_real_exceptions_and_then_on_an_ordinary_fill_rate`<br>D `every_proven_segment_is_one_exposure_window_and_an_unproven_one_is_none` | L `a_fill_reads_the_envelope_of_its_instant_and_a_refused_order_stays_counted` |
| HIT_RATE_ALERT | H `the_hit_rate_alert_is_strict_and_uses_raw_rates_only` | refuses nothing |

### 11.3 Decisions and shared contract

| Clause | Built in | Tests |
|---|---|---|
| D1 | OWN | H `every_defined_quantity_is_the_ledgers_own_arithmetic`<br>H `too_few_completed_days_are_insufficient_and_the_completion_is_one_exact_coordinate` |
| D2 | OWN | H `the_exact_mean_decides_where_its_rendering_says_the_opposite`<br>H `one_evaluation_is_not_enough_and_a_constant_signal_is_perfectly_stable` |
| D3 | OWN, EST | H `a_score_below_0_30_disables_and_recovers_after_48_hours_at_0_40`<br>M `the_first_proven_score_establishes_the_state_of_its_side_of_each_threshold` |
| D4 | ENG, OWN | E `every_submission_is_observed_once_with_its_exact_quantities_and_end`<br>E `a_protective_attempt_is_an_order_from_its_admission_on` |
| D5 | OWN, ACT | H `the_fill_rates_are_equal_weighted_exact_and_only_over_submitted_orders`<br>H `the_activation_fill_leg_needs_strictly_more_than_0_70_over_20_orders`<br>H `the_execution_class_has_its_four_exact_limits`<br>H `a_fill_rate_of_exactly_one_half_is_impaired_and_below_it_halted` |
| D6 | OWN, INC, GATE | G `each_check_is_its_own_decided_comparison`<br>I `a_missing_or_disputed_history_is_ordinary_and_never_excepted` |
| D7 | all | section 9; the production tables are empty |
| P-1 | OWN | table P-1 below |
| P-2 | OWN, SRC, EST | table P-2 below |
| P-3 | EST, SRC, GATE | table P-3 below |
| P-4 | ENG, OWN | table P-4 below |
| P-5 | ENG, OWN | table P-5 below |
| P-6 | OWN | table P-6 below |
| Shared contract | OWN, all consumers | H `a_comparison_of_two_roots_is_exact_at_and_beside_equality`<br>H `the_verifier_rebuilds_every_field_and_refuses_resealed_changes`<br>H `the_new_modules_read_no_clock_file_network_or_float`<br>L `the_same_inputs_give_the_same_evidence` |

### 11.4 Readings of the residual doctrine

| Id | Built in | Tests |
|---|---|---|
| RD-1 | OWN, EST | H `an_evaluation_without_a_full_window_blocks_while_it_is_inside_the_30_days`<br>M `a_second_episode_counts_only_inside_the_half_open_30_days` |
| RD-2 | OWN, EST | H `nothing_the_states_read_changes_between_two_of_their_coordinates`<br>H `a_fill_at_a_decisions_own_nanosecond_comes_after_that_decision` |
| RD-3 | EST | M `an_observation_one_ns_before_the_deadline_does_not_recover_and_the_deadline_itself_does`<br>H `the_peak_is_never_reset_and_a_recovered_nav_recovers_the_score` |
| RD-4 | EST, SRC | H `the_state_machine_and_a_reading_take_each_limit_on_its_exact_side`<br>M `recovery_needs_48_hours_and_acts_at_their_exact_end_between_two_observations`<br>M `a_release_at_exactly_14_days_returns_to_disabled_and_needs_a_new_48_hour_proof`<br>S `a_release_without_one_of_its_grounds_is_refused` |
| RD-5 | EST | M `without_a_proven_score_no_state_is_established_and_a_breach_alone_establishes_disabled`<br>M `every_interruption_restarts_the_48_hours` |
| RD-6 | GATE | L `a_disabled_edge_enters_again_only_after_its_recovery_and_a_second_breach_locks_it`<br>G `each_check_is_its_own_decided_comparison` |
| RD-7 | SRC, EST | S `the_genesis_admission_and_an_advancing_readmission_consume_their_evidence` (both orders of the two uses)<br>M `a_release_spends_its_revalidation_once_and_an_earlier_episode_still_counts` |
| RD-8 | OWN | H `a_day_that_waits_for_a_settlement_is_unproven_not_insufficient`<br>H `a_nav_that_waits_for_its_final_rate_breaches_when_the_rate_is_published_and_not_before` |
| RD-9 | OWN | H `a_breach_needs_the_nav_of_now_and_an_earlier_one_each_verified`<br>H `the_bound_beside_a_missing_drawdown_is_that_of_the_verified_navs_alone`<br>H `a_peak_that_is_verified_later_raises_the_bound_from_then_on_and_never_before`<br>H `a_pair_of_navs_breaches_at_exactly_5_percent_and_not_one_price_unit_before_it`<br>H `without_a_source_no_nav_is_verified_and_no_fall_of_it_disables_anything`<br>H `a_stale_mark_ends_every_exact_drawdown_for_good_but_not_a_later_proven_breach` |
| RD-10 | ENG | E `the_path_books_every_change_exactly_and_follows_the_mark_of_an_open_position`<br>E `a_mark_has_a_point_of_its_own_unless_a_settlement_of_its_nanosecond_reads_it`<br>E `a_mark_goes_stale_once_unless_a_newer_one_is_visible_by_then` |
| RD-11 | ENG, OWN | H `a_fill_at_a_decisions_own_nanosecond_comes_after_that_decision`<br>H `an_attempt_that_a_fill_leaves_behind_is_an_order_after_that_fill_and_after_its_decision` |
| RD-12 | ENG, OWN | E `an_order_without_a_book_ends_where_its_window_closes`<br>E `the_end_of_the_evaluation_closes_no_window`<br>H `an_order_that_met_no_book_counts_zero_only_where_no_book_can_be_missing` |
| RD-13 | OWN | H `an_evaluation_without_a_full_window_blocks_while_it_is_inside_the_30_days`<br>H `a_mean_that_is_not_positive_is_undefined_and_is_never_made_positive` |
| RD-14 | OWN | H `ten_known_trades_replace_the_neutral_component`<br>H `the_long_window_and_its_alerts_are_exact` |
| RD-15 | ENG | E `every_submission_is_observed_once_with_its_exact_quantities_and_end`<br>E `schedule_v12_changes_no_execution_and_v11_carries_no_fact` |

### 11.5 Cases FA-1 to FA-19

| Id | Tests |
|---|---|
| FA-1 | H `every_scheduled_evaluation_is_a_member_whatever_became_of_it` |
| FA-2 | H `a_gap_closed_later_acts_from_its_knowledge_and_rewrites_nothing`<br>H `two_histories_that_differ_only_in_a_later_publication_have_one_past`<br>H `a_publication_at_the_end_of_a_day_belongs_to_the_next_one`<br>L `the_next_day_refuses_a_rewritten_history_and_a_rewritten_or_backfilled_source` |
| FA-3 | H `a_fill_at_a_decisions_own_nanosecond_comes_after_that_decision`<br>H `an_attempt_that_a_fill_leaves_behind_is_an_order_after_that_fill_and_after_its_decision` |
| FA-4 | H `a_recovery_starts_when_the_last_evaluation_beside_a_gap_has_left_the_window`<br>M `every_interruption_restarts_the_48_hours` |
| FA-5 | M `a_second_episode_counts_only_inside_the_half_open_30_days`<br>H `a_fall_that_nobody_verifies_opens_no_episode_and_locks_nothing`<br>R `a_random_lineage_has_the_history_its_ledgers_prove` |
| FA-6 | M `neither_a_score_nor_the_lapse_of_14_days_ends_a_quarantine` |
| FA-7 | G `an_ef8_refusal_stands_before_every_state_of_the_own_history`<br>L `an_ef8_disable_keeps_an_entry_out_or_ends_its_order_and_moves_no_own_state` |
| FA-8 | E `an_intent_refused_before_its_submission_is_no_order` |
| FA-9 | E `an_order_refused_at_its_fill_stays_an_order_that_filled_nothing`<br>H `the_entry_veto_fails_strictly_below_one_half_of_10_orders` |
| FA-10 | L `an_order_pending_at_a_seal_stays_unknown_there_and_resolves_only_later`<br>E `the_end_of_the_evaluation_closes_no_window` |
| FA-11 | H `a_clamped_close_is_measured_against_what_it_requested` |
| FA-12 | H `an_order_left_open_at_the_end_stays_unknown_and_an_extension_only_resolves_it`<br>L `a_shorter_replay_is_the_exact_prefix_of_the_whole_life` |
| FA-13 | H `a_stale_mark_ends_every_exact_drawdown_for_good_but_not_a_later_proven_breach`<br>H `a_mark_gap_matters_only_while_a_position_is_open` |
| FA-14 | H `exactly_5_percent_disables_and_one_price_unit_less_does_not` |
| FA-15 | H `the_partial_fills_of_one_excursion_are_one_trade` |
| FA-16 | H `a_zero_net_trade_is_a_counted_non_win` |
| FA-17 | H `a_late_settlement_keeps_a_closed_trade_unknown_until_its_publication` |
| FA-18 | L `one_more_unusable_book_refuses_the_same_entry_under_the_same_active_record`<br>L `a_proven_bad_score_is_refused_on_an_active_record_and_a_proven_reduction_before_any_score`<br>L `a_drawdown_breach_disables_the_edge_before_any_health_score_exists` |
| FA-19 | G `rule_set_v15_is_v14_read_on_the_own_history_and_v14_keeps_its_bytes`<br>G `without_the_own_history_every_check_is_the_accepted_one`<br>D `the_sizing_rule_v3_is_the_accepted_rule_on_the_decided_timeline`<br>L `the_accepted_sizing_rule_still_refuses_exposure_windows_that_are_not_its_own`<br>L `no_earlier_seal_or_evaluation_carries_an_own_history_fact`<br>E `schedule_v12_changes_no_execution_and_v11_carries_no_fact` |

### 11.6 Acceptance tables of the residual doctrine

P-1/3 is the third row under "Signal population (P-1)" there, and so on.

| Row | Case | Tests |
|---|---|---|
| P-1/1 | Positive mean, complete window | H `every_defined_quantity_is_the_ledgers_own_arithmetic` |
| P-1/2 | Zero or negative mean | H `a_mean_that_is_not_positive_is_undefined_and_is_never_made_positive`<br>H `the_exact_mean_decides_where_its_rendering_says_the_opposite` |
| P-1/3, P-1/6 | Constant values; one value | H `one_evaluation_is_not_enough_and_a_constant_signal_is_perfectly_stable` |
| P-1/4, P-1/8 | Two records at one instant; a delayed one | H `rates_published_together_are_one_evaluation_and_a_late_one_comes_at_its_own_coordinate` |
| P-1/5 | Fewer than N rates | H `an_evaluation_without_a_full_window_blocks_while_it_is_inside_the_30_days` |
| P-1/7 | A sample of entries only | H `every_scheduled_evaluation_is_a_member_whatever_became_of_it` |
| P-1/9, P-1/11 | A record that may be missing; completeness unproven | H `a_gap_that_is_never_closed_leaves_the_state_unproven_for_good`<br>I `a_missing_or_disputed_history_is_ordinary_and_never_excepted` |
| P-1/10 | Before day 30, complete since genesis | H `one_evaluation_is_not_enough_and_a_constant_signal_is_perfectly_stable`<br>H `too_few_completed_days_are_insufficient_and_the_completion_is_one_exact_coordinate` |
| P-1/12 | Rendered and exact mean disagree | H `the_exact_mean_decides_where_its_rendering_says_the_opposite` |
| P-2/1 | Several publications at one coordinate | H `rates_published_together_are_one_evaluation_and_a_late_one_comes_at_its_own_coordinate` |
| P-2/2 | A window that ends at a decision's instant | H `an_evaluation_without_a_full_window_blocks_while_it_is_inside_the_30_days`<br>H `nothing_the_states_read_changes_between_two_of_their_coordinates` |
| P-2/3 | Scheduled protective work | E `a_protective_attempt_is_an_order_from_its_admission_on` |
| P-2/4 | A fill at t | H `a_fill_at_a_decisions_own_nanosecond_comes_after_that_decision` |
| P-2/5 | What a fill leaves behind | H `an_attempt_that_a_fill_leaves_behind_is_an_order_after_that_fill_and_after_its_decision` |
| P-2/6 | Distinct observations at one coordinate | E `every_submission_is_observed_once_with_its_exact_quantities_and_end` (each event has its own place in the engine's order) |
| P-2/7 | An order nobody proves | S `the_genesis_admission_and_an_advancing_readmission_consume_their_evidence` (a release at the very instant EF-8 uses the same evidence is refused; everything else the engine orders) |
| P-2/8 | An unobserved interval | H `an_unknown_score_hides_a_disable_exactly_where_its_value_is_below_0_30`<br>H `a_gap_that_is_never_closed_leaves_the_state_unproven_for_good`<br>H `an_order_that_met_no_book_counts_zero_only_where_no_book_can_be_missing` |
| P-2/9 | A later replay of an earlier interval | S `coverage_is_known_from_the_latest_statement_it_needs`<br>H `a_gap_closed_later_acts_from_its_knowledge_and_rewrites_nothing` |
| P-2/10 | A discovery after a seal | M `a_disable_learned_later_acts_at_its_knowledge_and_never_earlier`<br>H `a_score_below_0_30_that_is_known_only_later_disables_then_although_it_has_recovered`<br>R `a_random_lineage_has_the_history_its_ledgers_prove` (seed 2349)<br>L `the_next_day_refuses_a_rewritten_history_and_a_rewritten_or_backfilled_source` |
| P-3/1 | No score yet | M `without_a_proven_score_no_state_is_established_and_a_breach_alone_establishes_disabled`<br>H `zero_variance_is_complete_undefined_and_never_insufficient_again` |
| P-3/2 | First score after an unknown prefix | M `an_unknown_prefix_keeps_the_state_unestablished_until_it_is_decided` |
| P-3/3 | A breach without a Sharpe ratio | H `exactly_5_percent_disables_and_one_price_unit_less_does_not`<br>L `a_drawdown_breach_disables_the_edge_before_any_health_score_exists` |
| P-3/4 | Exactly 0.70, exactly 0.30, below 0.30 | H `the_state_machine_and_a_reading_take_each_limit_on_its_exact_side`<br>M `the_first_proven_score_establishes_the_state_of_its_side_of_each_threshold` |
| P-3/5, P-3/8 | No direct step to ACTIVE; one evaluation per coordinate | M `an_observation_one_ns_before_the_deadline_does_not_recover_and_the_deadline_itself_does` |
| P-3/6 | Exactly 48 hours | M `recovery_needs_48_hours_and_acts_at_their_exact_end_between_two_observations` |
| P-3/7, P-3/9 | An interruption; one episode stays one | M `every_interruption_restarts_the_48_hours` |
| P-3/10 | A second episode at 30 days, or 1 ns less | M `a_second_episode_counts_only_inside_the_half_open_30_days` |
| P-3/11 | A release too early | M `a_release_without_its_grounds_is_refused_and_leaves_the_quarantine` |
| P-3/12 | A release at 14 days | M `a_release_at_exactly_14_days_returns_to_disabled_and_needs_a_new_48_hour_proof`<br>L `a_released_edge_starts_disabled_and_has_to_prove_its_48_hours_again` |
| P-3/13 | A revalidation that is foreign, consumed, stale or late | S `a_revalidation_that_is_forged_fails_or_is_another_subjects_grounds_nothing`<br>S `the_genesis_admission_and_an_advancing_readmission_consume_their_evidence`<br>S `a_release_without_one_of_its_grounds_is_refused` |
| P-3/14 | EF-8 uses it after a release did | S `the_genesis_admission_and_an_advancing_readmission_consume_their_evidence` (EF-8 is unchanged and reads no own state) |
| P-3/15 | An authority known after the release | S `a_release_without_one_of_its_grounds_is_refused` |
| P-3/16 | Neither authority stands for the other | G `an_ef8_refusal_stands_before_every_state_of_the_own_history`<br>L `an_ef8_disable_keeps_an_entry_out_or_ends_its_order_and_moves_no_own_state` |
| P-4/1 | Refused before submission | E `an_intent_refused_before_its_submission_is_no_order` |
| P-4/2 | Rejected by the market | H `the_entry_veto_fails_strictly_below_one_half_of_10_orders` |
| P-4/3 | Refused at its fill | E `an_order_refused_at_its_fill_stays_an_order_that_filled_nothing` |
| P-4/4 | A partial fill | E `every_submission_is_observed_once_with_its_exact_quantities_and_end` |
| P-4/5 | No target change | E `an_order_refused_at_its_fill_stays_an_order_that_filled_nothing` (nothing was opened, so no exit is asked for) |
| P-4/6 | A close-only clamp | H `a_clamped_close_is_measured_against_what_it_requested` |
| P-4/7, P-4/13 | Pending at the end; a seal between | L `an_order_pending_at_a_seal_stays_unknown_there_and_resolves_only_later`<br>H `an_order_left_open_at_the_end_stays_unknown_and_an_extension_only_resolves_it` |
| P-4/8 | A protective retry | L `ten_sealed_days_enter_on_real_exceptions_and_then_on_an_ordinary_fill_rate` (six attempts of one stop) |
| P-4/9, P-4/10 | A remainder after a fill; one in flight at a decision | H `an_attempt_that_a_fill_leaves_behind_is_an_order_after_that_fill_and_after_its_decision` |
| P-4/11 | A replay of one attempt | L `a_shorter_replay_is_the_exact_prefix_of_the_whole_life`<br>H `the_verifier_rebuilds_every_field_and_refuses_resealed_changes` (an order twice) |
| P-4/12 | Two submissions at one nanosecond | E `schedule_v12_changes_no_execution_and_v11_carries_no_fact` (never occurs; section 10) |
| P-4/14 | Latest 10 and latest 20 | H `the_fill_rates_are_equal_weighted_exact_and_only_over_submitted_orders` |
| P-4/15 | An attempt refused at its fill | L `an_ef8_disable_keeps_an_entry_out_or_ends_its_order_and_moves_no_own_state`<br>I `attempts_and_orders_are_separate_populations` |
| P-5/1 | One edge | S `a_lineage_comes_from_a_verified_genesis_authority_alone`<br>H `a_foreign_or_changed_input_is_refused` |
| P-5/2 | A flow that no ledger explains | H `an_observed_fact_the_ledgers_do_not_carry_is_refused` |
| P-5/3 | A late funding publication | H `a_day_that_waits_for_a_settlement_is_unproven_not_insufficient`<br>H `a_nav_that_waits_for_its_final_rate_breaches_when_the_rate_is_published_and_not_before` |
| P-5/4, P-5/5 | A missing or stale mark; an incomplete peak | H `a_stale_mark_ends_every_exact_drawdown_for_good_but_not_a_later_proven_breach`<br>H `a_mark_gap_matters_only_while_a_position_is_open` |
| P-5/6 | The peak starts at the genesis NAV | E `the_path_books_every_change_exactly_and_follows_the_mark_of_an_open_position`<br>H `exactly_5_percent_disables_and_one_price_unit_less_does_not` |
| P-5/7 | No reset of the peak | H `the_peak_is_never_reset_and_a_recovered_nav_recovers_the_score` |
| P-5/8, P-5/9 | Exactly 0.05, and below | H `exactly_5_percent_disables_and_one_price_unit_less_does_not` |
| P-5/10, P-5/11 | A lower bound at the limit, and below it | H `a_pair_of_navs_breaches_at_exactly_5_percent_and_not_one_price_unit_before_it`<br>H `a_breach_needs_the_nav_of_now_and_an_earlier_one_each_verified` |
| P-6/1, P-6/2 | Partial fills; an open excursion | H `the_partial_fills_of_one_excursion_are_one_trade` |
| P-6/3 | Zero net | H `a_zero_net_trade_is_a_counted_non_win` |
| P-6/4 | Fees turn a gain into a loss | H `fees_turn_a_positive_gross_into_a_counted_non_win` |
| P-6/5, P-6/6 | An unpublished rate; knowledge after the window moved | H `a_late_settlement_keeps_a_closed_trade_unknown_until_its_publication` |
| P-6/7 | A close at the instant of a decision | H `a_fill_at_a_decisions_own_nanosecond_comes_after_that_decision` |
| P-6/8, P-6/9 | Fewer than ten trades, and ten | H `ten_known_trades_replace_the_neutral_component`<br>H `a_score_below_0_30_disables_and_recovers_after_48_hours_at_0_40` |
| P-6/10, P-6/11 | No trade at all; exactly 0.10 apart | H `the_hit_rate_alert_is_strict_and_uses_raw_rates_only` |
| Numbers/1 | A value at its threshold | H `a_comparison_of_two_roots_is_exact_at_and_beside_equality`<br>H `the_health_thresholds_are_inclusive_except_nt_e04` |
| Numbers/2 | A value within a rounding of it | H `a_comparison_of_two_roots_is_exact_at_and_beside_equality`<br>H `the_exact_mean_decides_where_its_rendering_says_the_opposite`<br>G `each_check_is_its_own_decided_comparison` |
| Numbers/3 | An irrational reading in a decimal consumer | D `two_proven_members_stay_blocked_until_their_irrational_weights_are_decided` |
| Numbers/4 | A blocked stability input under an ACTIVE record | H `an_evaluation_without_a_full_window_blocks_while_it_is_inside_the_30_days`<br>I `a_missing_or_disputed_history_is_ordinary_and_never_excepted` |
| Numbers/5 | Graduated, later undefined | I `each_reading_leaves_the_exception_alone_and_for_good`<br>H `zero_variance_is_complete_undefined_and_never_insufficient_again` |
| Numbers/6 | Attempts and orders | I `attempts_and_orders_are_separate_populations` |

### 11.7 Acceptance tables of the measurement doctrine

Numbered in the same way. A row that an earlier table already covers names that row.

| Row | Case | Tests |
|---|---|---|
| Returns/1 | 30 or 90 completed days | H `the_long_window_and_its_alerts_are_exact` |
| Returns/2 | A partial genesis day | none can exist: a genesis is a UTC midnight |
| Returns/3 | A missing day | I `a_missing_or_disputed_history_is_ordinary_and_never_excepted` |
| Returns/4 | A day that waits for a settlement | H `a_day_that_waits_for_a_settlement_is_unproven_not_insufficient` |
| Returns/5 | Zero and negative returns | H `every_defined_quantity_is_the_ledgers_own_arithmetic`<br>H `a_day_that_ends_without_a_positive_nav_has_no_return` |
| Returns/6 | Constant returns | H `zero_variance_is_complete_undefined_and_never_insufficient_again` |
| Returns/7 | An unexplained flow | row P-5/2 |
| Returns/8 | Another edge, lineage or run | H `a_foreign_or_changed_input_is_refused`<br>I `evidence_of_another_lineage_horizon_or_seal_is_refused` |
| Returns/9 | Complete, later undefined | row Numbers/5 |
| Returns/10 | Later valuation knowledge | H `every_shorter_replay_is_the_exact_prefix_of_a_longer_one`<br>H `the_prefix_covers_every_kind_of_fact` |
| Stability/1 to 3 | Positive mean, other means, constant signal | rows P-1/1, P-1/2 and P-1/3 |
| Stability/4 | Missing records; unknown signal semantics | row P-1/9<br>H `an_observed_fact_the_ledgers_do_not_carry_is_refused` (another profile) |
| Stability/5 | Heuristic scores as evidence | H `the_new_modules_read_no_clock_file_network_or_float` (never imported) |
| Stability/6, 7 | Fewer than ten trades; drawdown at the limit | rows P-6/8 and P-5/8 |
| States/1, 2 | Unknown start; a gap in the 48 hours | rows P-3/1 and P-3/7 |
| States/3 | Sparse observations | M `sparse_or_never_decided_observations_prove_no_continuity` |
| States/4, 5 | Changes at one instant; a second episode | rows P-3/8 and P-3/10 |
| States/6 | 14 days without a release | M `neither_a_score_nor_the_lapse_of_14_days_ends_a_quarantine` |
| States/7 | A revalidation of its own making | row P-3/13 |
| Quality/1, 3, 4 | Refused before submission; filled; protective | rows P-4/1, P-4/4 and P-4/8 |
| Quality/2 | Conclusively unfilled | H `an_order_that_met_no_book_counts_zero_only_where_no_book_can_be_missing`<br>E `an_order_without_a_book_ends_where_its_window_closes` |
| Quality/5, 6 | An order in flight; a duplicate | rows P-4/7 and P-4/11 |
| Quality/7 | Distinct orders at one nanosecond | row P-4/12 |
| Quality/8 | Another lineage or exchange | S `a_foreign_reordered_or_malformed_context_is_refused`<br>I `evidence_of_another_lineage_horizon_or_seal_is_refused` |
| Quality/9, 10 | Latest 10 and 20, equal weights | row P-4/14 |
| Quality/11 | Exactly 0.50, 0.70 and 0.90 | H `the_entry_veto_fails_strictly_below_one_half_of_10_orders`<br>H `the_activation_fill_leg_needs_strictly_more_than_0_70_over_20_orders`<br>H `a_fill_rate_of_exactly_one_half_is_impaired_and_below_it_halted` |
| Quality/12 | Fewer than N orders | H `a_refusal_every_completion_shares_is_proven_before_ten_orders_exist`<br>I `each_reading_leaves_the_exception_alone_and_for_good`<br>L `an_entry_needs_every_table_and_every_covered_class` |
| Quality/13 | Simulated fills as venue health | A `exchange_health_is_unproven_in_production_and_stated_only_by_a_test` |
