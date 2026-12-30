# S1 unified protective construction v1

> **Status: CONSTRUCTION CANDIDATE** (2026-12-29), repaired once (2026-12-30) after its first independent audit. It
> awaits a second protected independent audit, exact-head CI and a human merge decision.

`S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1` builds the protective lifecycle that the [S1 unified protective
doctrine](s1_unified_protective_doctrine_adoption_v2.md) adopts with its amendments A1 and A2: from a proven trigger
to demand, request, execution admission, fill, missed deadline and verified zero. It runs on the one paper engine,
over authenticated historical records.

It admits no entry, approves no policy, qualifies no source and places no order. The doctrine governs; names such as
EX-10 and WC-87 are its own. This record says where each rule is built, how it is checked, and what stays refused.

## 1. Modules

All modules are in `src/crypto_core/validation/`. The letters are used in the coverage tables.

| Module | What it does | Read by |
|---|---|---|
| POL `historical_position_management_policy.py` | Policy v3: every number of the doctrine, the obligation kinds and the order of the miss reasons under one digest | ARI, ENG, PLN, LED, GATE |
| ARI `historical_protective_lifecycle.py` (new) | Exact arithmetic of the stop and of one position schedule | ENG only |
| ENG `historical_execution_economics.py` | The one engine. Under schedule v11 it runs triggers, demand, children, execution admission and fills | LED, GATE, SEAL |
| VOL `governed_paper_market_volume.py` (new) | The frozen 30-day ADV and the complete market volume of HD-04, from one qualified source | PLN, LED |
| CTR `governed_paper_ctr_qualification.py` | The accepted CTR reading. New is a reader that proves its source once and then answers many instants | PLN, LED |
| PLN `governed_paper_protective_plan.py` (new) | Proves the sources of one evaluation, its DEC-1 authority among them, and derives the declared facts of a schedule v11 from them and from the run's own risk readings | ENG, LED, GATE, SEAL |
| LED `governed_paper_protective_lifecycle_ledger.py` (new) | The independent verifier. It rebuilds every step and writes the deadline records | GATE, SEAL |
| GATE `governed_paper_entry_safety.py` | Rule set v14: the checks of v12, with PROTECTIVE-LEDGER read from LED | SEAL |
| INC `governed_paper_incubation_authority.py` | The accepted incubation evidence. New is a form of its prefix that no later re-run changes | SEAL |
| SEAL `governed_admitted_variant_paper_execution.py` | Day seal v15 and lineage evidence v15 | Lineage verification |

The IR-2 integrity proofs, the DEC-1 authority with its window and revocations, the kill-switch ladder and the
system-state readings come from their accepted modules, which are unchanged.

## 2. Versions

| Contract | Latest accepted | New |
|---|---|---|
| Position-management policy | v2 | v3 |
| Economics result | v2 | v3 |
| Admission schedule | v9 | v11 |
| Governed outcome | v4 | v6 |
| Protective ledger rule, and its evidence | v2, and v1 | v4, and v3 |
| Entry rule set | v12 | v14 |
| Day seal and lineage evidence | v13 | v15 |
| Market-volume qualification, revocation and capture | none | v1 |

- The skipped numbers were used with other meanings by the closed, unmerged pull requests #456 and #461.
- No new identifier occurs anywhere on accepted main, so no accepted record can be read under one. Earlier states of
  this candidate used the same identifiers with other rule digests, and none of those states was accepted.
- Policy v3 and schedule v11 run only together. The gate reads such a run under rule set v14, and the seal writes v15.
  A lineage uses them from day 0 or never, on top of the accepted incubation lineage. Its v2 ledger is then not
  derived.
- Policies v1 and v2, results v1 and v2, schedules v2 to v9, outcomes v2 to v4, rule sets v1 to v12 and seals v2 to
  v13 keep their bytes. The accepted tests, which pin digests of accepted worlds, pass as they were; only the engine's
  list of allowed imports gained ARI.

## 3. Order within one nanosecond

The engine keeps its accepted phases. The verifier gives each record one of five coordinates:

| Coordinate | Engine phase | What happens there |
|---|---|---|
| `FUNDING` | Funding | Funding settles on the position held before this nanosecond's fills |
| `BEFORE_FILLS` | Protective | The stop is evaluated. Then STOP and MAX_HOLD, the triggers already proven, and at most one child |
| `FILL` | Fill | At most one order resolves |
| `AFTER_FILLS` | After the last fill | Proofs of the decision and fill phases act. References they start take the position after the fill. At most one child, if this nanosecond has none yet |
| `DEADLINES` | None: only the verifier records deadlines | Each deadline that has come due is judged |

| Reading | Produced by | Known from | First acts in |
|---|---|---|---|
| Mark | The archive | Its visibility | `BEFORE_FILLS` of that nanosecond |
| Kill-switch level | The ladder of the same re-run | The phase of its transition | `BEFORE_FILLS` for a funding transition, `AFTER_FILLS` for a decision or fill transition |
| System state | The reading at a decision | That decision | `AFTER_FILLS` |
| Integrity trigger | An IR-2 proof | Its timestamp alone | `AFTER_FILLS`; against a fill of that nanosecond it has no proven order (see below) |
| ADV | VOL | Strictly before the reference starts | The start of the reference |
| Depth and CTR | The book, and CTR | The visibility of the book | The decision, and again the execution |
| Market volume | VOL | The instant asked about | A missed deadline. No child needs it, because every parent that brings in P-B is stopped by the splitting gate first |
| DEC-1 window | The accepted protective authority | The window | The decision, and again the execution |

A nonurgent child is derived only where a book becomes visible, where a trigger acts in that very transition, or where
a refused or book-rejected child may recur. No mark, timer or poll asks for one.

**A proof without an order.** An integrity proof states a nanosecond and no phase. If a fill shares that nanosecond and
the proof starts a reference, the reference has two possible parents: the position before the fill and the position
after it. The record keeps both and picks neither, even where both would give the same answer:

- The splitting test and the market-volume test of that reference stay unanswered. No later ADV settles them. From
  there on neither a nonurgent child nor a KS-4 or SS-4 attempt is admitted, a child in flight at that very nanosecond
  included.
- The whole remaining position stays demanded. No anchor quantity and no closure target is recorded, because either
  would name a parent.
- The fill itself stands. A schedule that was already open counts it in C. A schedule that the proof opens counts only
  the fills proven to follow it.

One nanosecond apart the timestamps prove the order, and the one parent gets its own answer. A proof behind an open
full closure starts no reference and needs no order. STOP and MAX_HOLD go on in every case. In the nanosecond of any
integrity proof, no nonurgent child is derived before the proof acts.

The doctrine leaves four points to the construction (its section 13.6). They are answered as follows:

- **A mark observed at the opening instant** never moves H. The records cannot order it against the opening fill, so
  only marks observed later count.
- **Two accepted orders at one nanosecond** both stand. The engine evaluates v1 protection before that nanosecond's
  fills; the consequences of a fill belong to `AFTER_FILLS`. The verifier places each record at its own coordinate and
  moves none.
- **After limit (a) or (b) refuses a child at execution**, the next one comes from a strictly later supported
  coordinate. The 30-second wait is not used there.
- **`CAP_BINDING` and `IMPACT_PAUSE`** stand after `BOOK_UNAVAILABLE` and before the last two reasons (section 5).

## 4. One attempt, by class

| | STOP, MAX_HOLD | Proven KS-4, SS-4 | KS-3, SS-3, KS-2, SS-2 |
|---|---|---|---|
| Request | The whole remainder | The whole remainder | The least of demand, remainder, every allowance and the strict bound, cut to the grid |
| At decision | DEC-1 window | DEC-1 window, a book source that no proof threatens, the gate of every started reference | DEC-1 window, the gate of every started reference, a fresh book with a proven strict bound, every allowance proven, no running pause |
| At execution, in this order | DEC-1 window; then the fill model | The same three again; then the fill model | DEC-1 window; the gate of every started reference; the fill model's tests of the book; the strict bound on that book for the request as it was sent; then the fill |
| After a refusal | The accepted retry | At the next window, or once the remainder has changed | At the next window, or from a strictly later supported coordinate |

After a book the fill model cannot use, a child of the position schedule waits the accepted 30 seconds, while STOP and
MAX_HOLD keep their own accepted retry. An attempt keeps the class of the obligation it serves until its outcome. The
first test that refuses gives the outcome, and the evidence keeps the answer of every other test beside it. A refusal
has no fill, no fee and no smaller request.

**What is cancelled.** Only the fill model cancels, and only what it leaves of a request that it judged: the rest after
a partial fill, or the whole request on a book that it rejects. A request that an admission refused never came before
it, and a request without an eligible book is still pending. Both state zero filled and zero cancelled, and the whole
quantity stays demanded. Schedules up to v9, and the decision orders of a v11 run, keep the cancelled quantity they
always stated.

**How the strict bound answers.** A request below a proven bound passes. A request at or above it fails if the depth is
complete; if the depth is only a lower bound, more may exist and the request is blocked. Without a CTR the bound is
unknown but never above 2% of the depth, so a request from there on fails as well and a smaller one is blocked. The
[companion](s1_approved_doctrine_adoption_v1.md) (its section 5) writes FAIL for that last line only and leaves the
rest to BLOCKED. EX-8 and WC-58 make the adjusted bound the limit, so a request that a qualified CTR and a complete
depth place at or above it is recorded as a failure and not as a missing reading. Both answers refuse. As a cause of a
missed deadline a cap needs all its operands (EX-10): without a CTR it is `CAP_UNPROVEN` there, even where 2% of the
depth is already too little.

**One corner of v1 reads differently under schedule v11.** If a STOP or MAX_HOLD meets a book the fill model cannot use
after its DEC-1 window has ended, the outcome names the missing authority, while schedule v9 names the book. Nothing
fills in either case, and one authority never has a later window.

Whether the splitting duty reaches STOP or MAX_HOLD stays undecided. Their accepted request and precedence are
unchanged.

## 5. Missed deadlines

A deadline is judged as of its own nanosecond, after that nanosecond's fills and triggers, and recorded at the first
instant the run processes at or after it. No instant is added for it, so a deadline that lies beyond the evaluation
has no record there. D_ss2 is met once C reaches Q0 / 2; a full-closure deadline is met only by a zero position.

Nothing that a refusal came before is lost. A gate left open by a missing ADV or by two possible parents is
`CAP_UNPROVEN`. A book that the fill model would reject is `BOOK_UNAVAILABLE`, also where an admission had refused the
child first.

A miss is permanent. It names its obligation and states what was still owed, the fills counted, each started reference
with its gate, each cap with its operands and what it allowed, every open KS-4 or SS-4, all causes that were true, and
the first of them in this order as the reason:

1. `POSITION_UNPROVEN`
2. `V1_PRECEDENCE`
3. `CAP_UNPROVEN`, for a nonurgent obligation
4. `INTEGRITY_UNPROVEN`
5. `AUTHORITY_UNPROVEN`
6. `BOOK_UNAVAILABLE`
7. `CAP_BINDING`
8. `IMPACT_PAUSE`
9. `CAP_UNPROVEN`, for the integrity class
10. `ENGINE_UNREPRESENTABLE`

The seven accepted reasons keep their relative order, and no reason is new. Where a cap binds behind a gate that
applies, the record therefore names `CAP_BINDING` and keeps the gate beside it. `ENGINE_UNREPRESENTABLE` has two
senses, and the record says which one holds: a gate applies and no compliant splitting construction exists, or nothing
else is proven and no fill at the deadline could be represented.

## 6. Independent verification

LED walks one evaluation from its authenticated sources and expects each engine record in turn. A record that differs,
is missing or is left over raises, and no ledger exists over that outcome. LED shares no protective arithmetic with
the engine: it never imports ARI, and nothing it finds reaches the engine.

**The authority is proven, not read.** The sources of an evaluation carry its DEC-1 authority with the inputs it is
rebuilt from and the revocations known of it. PLN rebuilds all of them, and the economics result, through the accepted
modules. It takes the authority only for the genesis that this evaluation replays: the same instrument, strategy,
parameters, policies, data requirements, sources and start. That leaves one half-open window at most, which the earliest
revocation ends. The windows of a schedule must be exactly that. Another digest, another boundary, a window split in two
and any window without a proven authority all raise, and no ledger exists. Where no authority is proven, the genesis
digest is only a name that the caller gives, and every exit is refused at its own instant. The evidence names the
authority, its revocations and the window.

**The decisions are the run's own.** The rebuilt economics carry the decision run that they replay. LED rebuilds the
order of each decision from the decision, the unit and the position, and expects exactly that record. The outcome of
another run over the same archive, whole in itself and sealed as if it were of this one, has no ledger.

It takes as given:

- the kill-switch ladder and the system-state readings that its caller hands over. They follow from inputs that only the
  gate has, and the gate reads LED, so LED cannot derive them itself. It checks their digests and that they belong to
  this evaluation, and names them in the evidence. That they are the right ones, and all of them, is proven by the gate
  and the seal, which derive them;
- that no other revocation exists. It cannot see one that nobody supplied; the seal keeps the list of a lineage
  (section 7);
- the accepted readings behind the sources: ATR, depth within 5 bps, CTR, ADV and market volume;
- the accepted scale-18 grid;
- that an entry rule had the reason it states for refusing an order;
- identifiers that nothing else refers to: `fill_id`, `fee_id`, `cashflow_id`, `transition_id`, and the
  `obligation_id` of an obligation that no child has served. The outcome digest binds them; the ledger's own
  identifiers come from content alone.

If the fills and the stated position disagree, `POSITION_UNPROVEN` is recorded for the rest of the excursion. No child
follows and no new anchor is taken, while STOP and MAX_HOLD keep working. A zero position that the fills do not reach
discharges nothing: it contradicts the outcome.

From the first integrity trigger on, every exposure increase is refused. The same halt asks to cancel all orders and
to disable all engines. This simulation cannot represent either, so the evidence records both as not represented.

The ledger's open-obligation count covers the position schedule, as the accepted one does. An outstanding STOP or
MAX_HOLD stays in the engine's own obligation records.

## 7. Gate, seal and lineage

- **The plan is derived, never accepted.** It depends on the ladder and the readings of the same re-run that it
  changes. The seal repeats the run until refusals, incubation bounds and plan reproduce themselves. If a state
  returns without having done so, the day is refused; no order is picked to settle it.
- **The seal enforces that, not the gate.** The gate also evaluates the rounds in between, whose plan is not final
  yet, so it records in `plan_is_derived` whether the plan it read is the derived one and refuses no entry for it.
  Gate evidence with `plan_is_derived` false proves nothing by itself, and no seal accepts it.
- **One proof of the authority serves the whole day.** The seal proves it once per sealed day and gives the same proof
  to the gate, the plan and LED. Under rule set v14 the gate takes no window but the one that this proof leaves.
- **Revocations only grow.** Each seal repeats the earlier ones in their order and may add some, each effective inside
  the day that adds it. A day that drops, changes or reorders one is refused, and no revocation reaches back into a
  sealed day.
- **No entry refusal changes.** FB-STOP-TIGHTENING stays blocked, because four methods of policy v3 await human
  approval. An entry's risk is still measured on its opening stop, the widest one its position will ever have.
- **The market-volume source is one append-only source.** Each seal needs it complete through its own day, and the
  lineage evidence refuses a capture that a later day rewrites or backfills.
- **Realized PnL is compared exactly.** A child's quantity can use the whole 18-decimal grid, so its PnL can have more
  decimals than a rendered amount keeps. Seal v15 compares the exact product and requires the engine's amount to be
  the rendering of that product. Earlier seals still block such a day.
- **Nothing sealed changes later.** The ledger prefix and the incubation prefix before each day equal those of the
  previous seal.

## 8. What stays refused or open

| Doctrine item | In this construction |
|---|---|
| OD-1, the operator channel for KS-4 | An integrity trigger exists only as an IR-2 proof |
| OD-2, production DEC-1 authority | None exists, so production has no attempt of any class |
| OD-3, ADV and volume sources, liquidity state | The production table is empty. No producer of a liquidity state is authorized, so every governed run uses the rate 1/100, and the verifier refuses a declared liquidity window |
| OD-4, depth and CTR sources | The accepted production table is empty. Without a qualified reading no nonurgent child exists |
| OD-5, a compliant splitting construction | None exists. A parent above ADV / 100 has no nonurgent child and no admitted KS-4 or SS-4 attempt |
| OD-6, venue order types, cancellation, late fills | Nothing is claimed. An unfilled remainder is cancelled inside the model only |
| OD-7 and OD-8, causal order, verifier and construction | This candidate |
| OD-9, own history | Not part of this candidate |
| OD-10, cancelling orders and disabling engines | Recorded as not represented |
| OD-11, C1 to C9 and production approvals | None is created |
| OD-12, `REAL_PAPER_EXECUTION` and Stage-4 | Blocked |

## 9. Observations

1. **Seal v13 cannot carry an entry that knows a closed trade.** Its incubation prefix contains a digest that depends
   on the run it was read in, so the next day is refused with `incubation_prefix_rewritten`. Seal v13 is left as it
   is. Seal v15 uses the prefix without that digest.
2. **Funding still has to be exact.** A settlement whose amount is not exact at 18 decimals blocks its day under every
   seal, v15 included. That is the accepted funding rule.
3. **An SS-2 reduction served by its own children alone misses D_ss2.** A child decided before the deadline asks for
   what is due then, which is less than Q0 / 2. The deadline is met only when something else closes more, such as
   KS-2, a full closure or a decision exit. This follows from RD-4, EX-6 and OB-2 together.
4. **A revocation states when it takes effect, not when it became known.** One that arrives after its day was sealed can
   be added to no later day of that lineage. That is the accepted rule of the earlier seals.

## 10. Coverage

Every requirement of section 14 of the doctrine and every worked case WC-1 to WC-95 has a row. The first comment of
each test names every id it shows, so searching a test file for an id finds all of its tests; the rows name the most
specific ones, without the prefix `test_`. All records, proofs and approvals in the tests are synthetic, and the
approval tables that admit them exist only in tests.

Test files, in `tests/crypto_core/validation/`:

| Letter | File |
|---|---|
| A | `test_historical_protective_lifecycle.py` |
| V | `test_governed_paper_market_volume.py` |
| P | `test_governed_paper_protective_plan.py` |
| E | `test_historical_execution_protective_plan.py` |
| D | `test_governed_paper_protective_lifecycle_ledger.py` |
| S | `test_governed_paper_protective_lifecycle_lineage.py` |

How a row is shown:

- **path**: engine and verifier both walk it to its effect;
- **refusal**: both show that nothing happens, and why;
- **record**: what the verifier writes about a deadline, or leaves out;
- **arithmetic**: the numbers are proven while the path itself is refused;
- **kept**: accepted behaviour, unchanged;
- **limit**: what is not granted or not claimed.

The doctrine works its cases with r = 1/50. Governed runs use 1/100, so the caps in D are half of the doctrine's, and
a case that turns on an exact boundary uses doubled volumes or other quantities that reach the same boundary. A and E
also check the figures at 1/50, under a liquidity window that only tests declare.

### 10.1 Requirements

| Id | Produced in | Checked by | Shown as | Tests | Note |
|---|---|---|---|---|---|
| T-01 | POL, ARI, ENG | LED, SEAL | path, kept | E `the_engine_reproduces_the_worked_stop_vector_and_triggers_at_equality`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day`<br>A `a_wide_atr_leaves_the_initial_stop_in_force_until_decay_reaches_it` | same distances as policy v2 |
| T-02 | ARI, ENG | LED, SEAL | path | E `the_engine_reproduces_the_worked_stop_vector_and_triggers_at_equality`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day`<br>A `milestones_change_at_the_exact_nanosecond_and_stop_at_two` | |
| T-03 | ENG | LED, SEAL | kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day` | MAX_HOLD of schedule v9 |
| T-04 | ARI, ENG | LED | path | E `the_engine_reproduces_the_worked_stop_vector_and_triggers_at_equality`<br>A `the_worked_stop_vector_holds_exactly_and_the_short_side_mirrors_it` | |
| T-05 | ARI, ENG | LED | path | E `the_engine_reproduces_the_worked_stop_vector_and_triggers_at_equality`<br>A `the_stop_never_loosens_whatever_the_previous_one_was` | |
| T-06 | PLN, ARI, ENG | LED, SEAL | path | E `the_engine_reproduces_the_worked_stop_vector_and_triggers_at_equality`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day`<br>A `factors_act_on_the_normal_width_alone_and_the_tightest_wins` | |
| T-07 | PLN, ARI, ENG | LED | path | E `a_level_one_state_tightens_the_stop_and_opens_no_reduction`<br>A `factors_act_on_the_normal_width_alone_and_the_tightest_wins` | |
| T-08 | ARI, ENG | LED | path | E `both_factors_before_the_first_milestone_take_the_tightest_and_never_their_product`<br>A `factors_act_on_the_normal_width_alone_and_the_tightest_wins` | |
| T-09 | PLN, ENG | LED | path | E `an_unproven_state_adds_no_factor_and_a_repeated_one_changes_nothing` | |
| T-10 | ARI, ENG | LED | path | E `the_engine_reproduces_the_worked_stop_vector_and_triggers_at_equality`<br>A `the_stop_never_loosens_whatever_the_previous_one_was` | |
| T-11 | PLN, ENG | LED | refusal | E `an_unproven_state_adds_no_factor_and_a_repeated_one_changes_nothing`<br>P `a_system_state_reading_proves_its_state_at_its_own_instant_and_no_later_one` | no factor, and the lower participation rate |
| T-12 | PLN, ENG | LED | path | P `an_integrity_proof_opens_its_own_kind_and_holds_the_highest_state` | |
| T-13 | ENG | LED | refusal | E `a_mark_counts_from_its_visibility_and_only_when_observed_within_the_excursion` | a mark observed at the opening instant counts as not eligible (13.6) |
| T-14 | ENG | LED | path | E `a_mark_counts_from_its_visibility_and_only_when_observed_within_the_excursion` | |
| T-15 | PLN, ENG | LED | path | E `a_state_proven_in_the_decision_phase_moves_no_stop_before_the_fills_of_its_nanosecond`<br>P `a_state_step_covers_every_phase_of_its_coordinate` | |
| T-16 | ENG | LED | path, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>E `one_grid_unit_on_the_favourable_side_of_the_stop_does_not_trigger` | |
| T-17 | ENG | LED | path, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>E `the_price_may_gap_through_the_stop_and_the_fill_takes_a_later_book` | |
| T-18 | ENG | LED, SEAL | path | E `a_partial_reduction_leaves_the_stop_and_its_inputs_as_they_were`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day` | |
| T-19 | ENG | LED | path, kept | E `an_entry_after_the_discharge_starts_a_fresh_excursion` | |
| T-20 | ENG, LED | SEAL | path | E `a_schedule_crosses_the_utc_day_and_a_shorter_evaluation_is_its_prefix`<br>S `no_replay_rewrites_what_a_day_sealed_of_the_lifecycle` | |
| T-21 | ENG | LED | path | D `engine_and_ledger_agree_in_worlds_nobody_chose`<br>D `the_ledger_shares_no_protective_arithmetic_with_the_engine` | also over random worlds |
| T-22 | LED, VOL, PLN | SEAL | refusal | D `no_single_field_of_the_outcome_can_change_unnoticed`<br>S `a_forged_lifecycle_fact_never_verifies_even_resealed`<br>E `the_economics_result_v3_seals_its_stop_path_and_survives_no_change` | |
| T-23 | all new modules | LED, SEAL | path | D `the_ledger_reads_no_clock_file_network_or_float`<br>E `the_new_engine_paths_read_no_clock_file_or_float`<br>A `the_module_is_pure_and_reads_only_the_policy` | |
| T-24 | POL, ENG, GATE, SEAL | accepted tests | kept | S `rule_set_v14_is_v12_read_on_the_lifecycle_ledger_and_v12_keeps_its_bytes`<br>S `no_other_seal_or_evaluation_carries_a_lifecycle_fact_and_this_one_carries_no_v2_ledger`<br>E `schedule_v11_carries_its_plan_alone_and_v9_keeps_its_payload` | the accepted tests pin the accepted digests |
| T-25 | GATE, SEAL | - | limit | D `the_evidence_binds_every_event_and_claims_nothing`<br>S `in_production_a_policy_v3_authorizes_nothing_and_its_first_day_is_blocked`<br>P `production_qualifies_no_source_and_admits_no_proof` | production tables stay empty; every entry stays refused |
| T-26 | ENG | LED, SEAL | path | D `no_exempt_exit_meets_the_request_bound_and_the_model_still_caps_its_fill` | a STOP on a thin book without a qualified CTR |
| T-27 | ENG | LED | path, kept | D `a_stop_behind_a_child_binds_no_reference_and_takes_what_the_child_left`<br>E `a_stop_takes_the_whole_position_after_the_child_in_flight_and_binds_no_reference` | |
| T-28 | VOL, CTR, PLN, GATE | - | limit | S `the_real_entry_rules_refuse_this_entry_check_by_check_as_the_accepted_rule_set_does`<br>P `production_qualifies_no_source_and_admits_no_proof`<br>V `production_admits_no_source_and_no_table_can_be_invented` | no table can be invented, no state recovers |
| R-01 | ARI, ENG | LED, SEAL | path | E `a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day`<br>A `reductions_take_the_larger_target_and_never_their_sum` | |
| R-02 | ARI, ENG | LED | path | E `the_linear_reduction_sends_what_is_due_at_each_supported_instant`<br>A `the_worked_target_vector_holds_exactly` | |
| R-03 | PLN, ENG | LED | refusal | E `a_level_one_state_tightens_the_stop_and_opens_no_reduction`<br>P `a_ladder_transition_proves_every_level_it_newly_reaches_at_its_own_coordinate` | |
| R-04 | ENG | LED | path | E `a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing` | |
| R-05 | ENG | LED | path | E `a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing` | |
| R-06 | ENG | LED | path | D `a_position_that_is_one_unit_off_to_the_end_is_unproven_as_well`<br>E `the_linear_reduction_sends_what_is_due_at_each_supported_instant`<br>A `only_child_fills_consume_the_budget_and_nothing_resets_it` | |
| R-07 | ENG | LED | path | D `the_gate_a_join_brings_refuses_the_child_already_in_flight`<br>E `a_reference_that_starts_while_a_child_is_in_flight_brings_its_gate` | |
| R-08 | ARI, ENG | LED | path | E `a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing`<br>A `reductions_take_the_larger_target_and_never_their_sum` | |
| R-09 | ARI, ENG | LED | path | D `a_reduction_then_a_full_closure_run_from_their_proofs_to_verified_zero`<br>E `joined_targets_reach_the_children_as_exact_rationals`<br>A `the_worked_target_vector_holds_exactly` | |
| R-10 | ARI, ENG | LED, SEAL | path | D `each_deadline_of_one_instant_is_judged_by_its_own_target`<br>E `joined_targets_reach_the_children_as_exact_rationals`<br>A `the_worked_target_vector_holds_exactly` | |
| R-11 | ARI, ENG | LED, SEAL | path | E `a_reduction_under_full_closure_is_covered_and_changes_no_record`<br>S `a_closure_seals_every_child_of_its_line_with_its_exact_pnl`<br>A `full_closure_first_is_the_linear_path_on_the_anchor` | |
| R-12 | ARI, ENG | LED | path, refusal | D `the_gate_of_the_first_reference_binds_behind_a_closure_whose_own_does_not_apply`<br>E `an_integrity_join_after_a_reduction_is_decided_by_both_references`<br>A `every_reference_keeps_its_own_gate` | |
| R-13 | ARI, ENG | LED | path | D `a_closure_behind_a_reduction_runs_out_of_allowance`<br>E `a_fill_and_the_start_of_a_reference_at_one_instant_follow_their_proven_order`<br>A `the_boundary_of_a_closure_that_runs_out_of_allowance` | |
| R-14 | VOL, PLN, ENG | LED | refusal, arithmetic | D `a_missed_deadline_keeps_every_true_cause_with_its_evidence`<br>E `the_gate_reads_the_parent_of_its_reference_and_never_what_is_left`<br>A `the_gate_and_the_market_volume_test_are_strict_on_the_parent_quantity` | the volume cap applies only behind the splitting gate |
| R-15 | VOL, PLN, ENG | LED, SEAL | refusal | D `a_reference_freezes_the_adv_that_is_proven_where_it_starts`<br>D `one_unproven_gate_beside_a_proven_one_leaves_every_later_deadline_unproven`<br>V `the_adv_stays_unproven_and_is_never_read_as_a_number` | two possible parents count as unproven too (section 3) |
| R-16 | ARI, ENG | LED | path | D `a_closure_that_only_its_children_fill_misses_on_its_own_cap`<br>E `the_time_weighted_cap_binds_every_reference_and_halves_without_a_proven_state`<br>A `the_worked_allowances_after_a_reduction_hold_exactly` | 1/50 only under a liquidity window that tests declare |
| R-17 | CTR, PLN, ENG | LED | path, refusal | D `a_request_fails_at_a_proven_bound_and_is_blocked_only_where_none_is_proven`<br>D `an_exit_needs_its_authority_at_its_own_instant_and_again_at_its_fill`<br>E `a_strict_request_bound_cuts_every_nonurgent_kind_below_its_bound` | |
| R-18 | ENG | LED, SEAL | path | D `a_discharged_schedule_keeps_no_miss_it_never_had`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day`<br>A `reductions_take_the_larger_target_and_never_their_sum` | |
| R-19 | LED | SEAL | record | D `a_reduction_deadline_counts_the_fills_up_to_itself_and_nothing_later`<br>D `a_met_deadline_has_no_reason_and_a_miss_keeps_the_proven_cap_beside_the_unproven_gate`<br>D `an_integrity_join_takes_no_cause_away_from_the_miss_of_another_obligation` | |
| R-20 | LED | SEAL | record | D `a_reduction_deadline_counts_the_fills_up_to_itself_and_nothing_later` | |
| R-21 | ENG | LED | path, kept | E `a_stop_takes_the_whole_position_after_the_child_in_flight_and_binds_no_reference`<br>E `a_reduction_proven_behind_a_v1_exit_is_covered_and_opens_nothing`<br>E `a_v1_stop_of_the_same_instant_covers_the_reduction` | |
| R-22 | PLN, ENG | LED, SEAL | path, refusal | D `an_integrity_obligation_misses_its_own_instant_and_names_what_stood_first`<br>E `an_integrity_attempt_asks_for_the_whole_remainder_outside_every_size_limit`<br>E `the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above` | proof only through IR-2 (OD-1) |
| R-23 | ENG | LED | path | D `an_entry_reads_what_was_open_and_whether_exposure_was_halted`<br>E `a_held_direction_never_adds_back_what_a_reduction_closed` | |
| R-24 | ENG | LED | path | E `a_partial_reduction_leaves_the_stop_and_its_inputs_as_they_were` | |
| R-25 | LED | SEAL | refusal | D `a_position_the_fills_do_not_verify_ends_every_child_and_no_v1_exit`<br>D `a_zero_the_fills_do_not_reach_discharges_nothing` | |
| R-26 | PLN, ENG | LED | path | D `no_nonurgent_child_is_built_beside_a_proof_without_an_order`<br>E `an_absorbing_level_meets_a_later_opening_and_an_expired_one_does_not`<br>P `a_transition_in_a_phase_the_engine_has_no_coordinate_for_is_refused` | |
| R-27 | ENG, LED, INC | SEAL | path | D `a_shorter_evaluation_is_the_prefix_of_a_longer_one`<br>E `a_schedule_crosses_the_utc_day_and_a_shorter_evaluation_is_its_prefix`<br>S `no_replay_rewrites_what_a_day_sealed_of_the_lifecycle` | |
| R-28 | ENG | LED | path | D `engine_and_ledger_agree_in_worlds_nobody_chose`<br>D `the_ledger_shares_no_protective_arithmetic_with_the_engine` | also over random worlds |
| R-29 | VOL, PLN, LED | SEAL | refusal | D `no_single_field_of_the_outcome_can_change_unnoticed`<br>S `a_forged_lifecycle_fact_never_verifies_even_resealed`<br>V `every_record_verifies_only_as_built_and_only_with_its_own_source` | |
| R-30 | all modules | accepted tests | path, kept | D `the_ledger_reads_no_clock_file_network_or_float`<br>E `schedule_v11_carries_its_plan_alone_and_v9_keeps_its_payload`<br>S `rule_set_v14_is_v12_read_on_the_lifecycle_ledger_and_v12_keeps_its_bytes` | |
| R-31 | ENG | LED, SEAL | path | D `a_reduction_then_a_full_closure_run_from_their_proofs_to_verified_zero` | KS-2, then KS-3, to verified zero |
| R-32 | VOL, PLN, GATE, SEAL | - | limit | D `without_a_proven_authority_every_exit_is_refused_and_the_entry_stands`<br>S `in_production_a_policy_v3_authorizes_nothing_and_its_first_day_is_blocked`<br>P `an_authority_no_human_approved_is_authentic_and_authorizes_nothing` | |
| R-33 | ENG | LED | refusal | D `no_exposure_increases_from_an_integrity_halt_on`<br>E `a_held_direction_never_adds_back_what_a_reduction_closed` | |
| R-34 | ARI, ENG | LED | path | E `an_odd_position_ends_half_a_unit_short_of_its_reduction_target`<br>A `a_request_is_truncated_and_stays_strictly_below_its_strict_bound` | |
| R-35 | ARI, ENG | LED | path | D `a_closure_behind_a_reduction_runs_out_of_allowance`<br>E `a_closure_by_ss3_alone_has_no_time_weighted_cap_and_a_missing_reading_blocks` | |
| E-01 | ENG | LED | path | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>E `a_strict_request_bound_cuts_every_nonurgent_kind_below_its_bound`<br>E `an_integrity_attempt_asks_for_the_whole_remainder_outside_every_size_limit` | KS-4 and SS-4 through IR-2 proofs under a test-only table |
| E-02 | ENG | LED | path, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>E `a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing` | |
| E-03 | LED | SEAL | refusal | D `a_position_the_fills_do_not_verify_ends_every_child_and_no_v1_exit`<br>D `a_zero_the_fills_do_not_reach_discharges_nothing` | |
| E-04 | ENG | LED | refusal | D `no_exposure_increases_from_an_integrity_halt_on`<br>E `a_decision_order_keeps_its_accepted_record_under_the_unified_schedule` | |
| E-05 | ENG | LED | path | D `the_ledger_finds_the_execution_book_by_the_exact_latency_and_observation_bounds`<br>E `a_child_takes_the_first_book_observed_after_it_and_no_sooner_than_its_latency` | |
| E-06 | ENG | LED | path, kept | D `the_ledger_finds_the_execution_book_by_the_exact_latency_and_observation_bounds`<br>E `a_child_takes_the_first_book_observed_after_it_and_no_sooner_than_its_latency` | |
| E-07 | PLN, ENG | LED | path, refusal | D `the_request_is_tested_again_as_it_was_sent`<br>E `the_sent_request_is_tested_again_as_sent_and_never_resized`<br>P `a_bound_exists_exactly_where_a_nonurgent_child_can_be_derived_or_executed` | |
| E-08 | ENG, PLN | LED | refusal, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>E `an_integrity_attempt_needs_a_flatten_window_and_the_protective_window`<br>P `a_source_an_integrity_proof_threatens_proves_nothing_from_its_nanosecond_on` | |
| E-09 | ENG | LED | refusal, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits` | |
| E-10 | CTR, PLN, ENG | LED | path, refusal | D `a_request_fails_at_a_proven_bound_and_is_blocked_only_where_none_is_proven`<br>E `a_strict_request_bound_cuts_every_nonurgent_kind_below_its_bound`<br>P `the_bound_is_two_percent_of_the_ctr_adjusted_depth_within_5_bps` | |
| E-11 | CTR, PLN, ENG | LED | path, refusal | D `a_closure_child_is_the_largest_request_strictly_inside_its_bound`<br>E `without_a_proven_bound_no_nonurgent_child_exists`<br>P `the_bound_is_two_percent_of_the_ctr_adjusted_depth_within_5_bps` | |
| E-12 | ENG | LED | path, kept | D `the_request_limit_alone_binds_where_the_gate_does_not_apply`<br>E `the_model_cancels_exactly_what_it_leaves_of_a_request_it_judged` | |
| E-13 | ENG | LED, SEAL | path, kept | D `a_reduction_then_a_full_closure_run_from_their_proofs_to_verified_zero`<br>S `the_exact_pnl_is_refused_unless_the_engines_rendering_is_its_own` | sealed on the exact product (section 7) |
| E-14 | ENG | LED, SEAL | path | D `a_reduction_then_a_full_closure_run_from_their_proofs_to_verified_zero`<br>E `a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing`<br>S `a_closure_seals_every_child_of_its_line_with_its_exact_pnl` | |
| E-15 | ENG | LED | path, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>E `an_integrity_attempt_asks_for_the_whole_remainder_outside_every_size_limit` | |
| E-16 | ENG | LED | refusal, kept | D `only_the_model_cancels_and_no_other_cancelled_quantity_survives`<br>E `an_integrity_attempt_that_was_not_admitted_has_nothing_cancelled`<br>E `a_nonurgent_child_that_was_not_admitted_has_nothing_cancelled` | a request that was not admitted has nothing cancelled either (section 4) |
| E-17 | ENG | LED, SEAL | path, kept | D `a_shorter_evaluation_is_the_prefix_of_a_longer_one`<br>E `a_child_without_an_eligible_book_stays_pending_through_a_join`<br>S `a_proven_integrity_trigger_halts_entries_and_its_child_waits_across_the_day` | |
| E-18 | ENG | LED | path, kept | E `one_wait_of_thirty_seconds_follows_an_unusable_book_and_nothing_else`<br>P `the_retry_after_an_unusable_book_has_a_bound_where_a_fresh_book_is_visible` | |
| E-19 | ENG | LED | path | E `one_wait_of_thirty_seconds_follows_an_unusable_book_and_nothing_else`<br>E `a_child_refused_at_execution_is_followed_only_from_a_later_instant` | |
| E-20 | ENG | LED, SEAL | path, kept | D `engine_and_ledger_agree_in_worlds_nobody_chose`<br>E `a_stop_takes_the_whole_position_after_the_child_in_flight_and_binds_no_reference`<br>S `a_proven_integrity_trigger_halts_entries_and_its_child_waits_across_the_day` | |
| E-21 | ENG | LED, SEAL | path | D `a_closure_child_keeps_its_own_limits_when_an_integrity_trigger_joins`<br>E `the_attempt_after_a_refused_reduction_child_serves_the_integrity_trigger_whole`<br>S `a_proven_integrity_trigger_halts_entries_and_its_child_waits_across_the_day` | |
| E-22 | ENG | LED, SEAL | path, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>E `a_reduction_proven_behind_a_v1_exit_is_covered_and_opens_nothing`<br>S `a_revoked_volume_source_leaves_only_the_v1_exit` | |
| E-23 | PLN, ENG | LED, GATE, SEAL | refusal, kept | D `no_window_but_that_of_the_proven_authority_carries_an_exit`<br>D `an_exit_needs_its_authority_at_its_own_instant_and_again_at_its_fill`<br>S `a_revocation_ends_the_exits_of_a_lineage_and_no_later_day_forgets_it` | only the window of the proven authority counts (section 6) |
| E-24 | PLN | ENG, LED, SEAL | refusal, kept | D `a_proof_behind_an_open_full_closure_starts_nothing_and_needs_no_order`<br>E `an_integrity_attempt_needs_a_flatten_window_and_the_protective_window`<br>P `a_missing_ladder_leaves_the_integrity_proofs_alone` | |
| E-25 | VOL, ARI, ENG | LED | path, arithmetic | D `a_proven_cap_and_the_gate_bind_the_same_miss`<br>A `the_boundary_of_a_closure_that_runs_out_of_allowance`<br>V `market_volume_is_half_open_complete_and_known_at_its_instant` | |
| E-26 | ARI, ENG | LED | path | E `an_impact_above_one_percent_pauses_nonurgent_children_for_exactly_300_seconds`<br>A `the_impact_is_exact_on_both_sides_of_the_mid` | |
| E-27 | ENG | LED | path | E `an_impact_above_one_percent_pauses_nonurgent_children_for_exactly_300_seconds` | |
| E-28 | ENG | LED | refusal | D `a_fill_whose_decision_mid_is_unknown_blocks_nonurgent_children_without_an_end` | |
| E-29 | ARI, ENG | LED | path | E `an_odd_position_ends_half_a_unit_short_of_its_reduction_target`<br>A `a_request_is_truncated_and_stays_strictly_below_its_strict_bound` | |
| E-30 | ENG | LED, SEAL | path | D `a_discharged_schedule_keeps_no_miss_it_never_had`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day` | |
| E-31 | ENG | LED, SEAL | path | E `a_partial_reduction_leaves_the_stop_and_its_inputs_as_they_were`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day` | |
| E-32 | LED | SEAL | record | D `a_missed_deadline_keeps_every_true_cause_with_its_evidence`<br>D `a_deadline_is_judged_as_of_itself_when_the_next_instant_is_later`<br>S `a_closure_seals_every_child_of_its_line_with_its_exact_pnl` | |
| E-33 | PLN, ENG | LED | path | D `no_nonurgent_child_is_built_beside_a_proof_without_an_order`<br>E `a_nonurgent_child_is_derived_only_at_a_supported_coordinate` | |
| E-34 | VOL, PLN, ENG | LED | refusal | D `two_possible_parents_answer_neither_test_and_admit_no_attempt`<br>E `the_gate_reads_the_parent_of_its_reference_and_never_what_is_left`<br>E `the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above` | no compliant splitting construction exists (OD-5) |
| E-35 | LED | SEAL | refusal | D `no_single_field_of_the_outcome_can_change_unnoticed`<br>D `no_window_but_that_of_the_proven_authority_carries_an_exit`<br>S `a_forged_lifecycle_fact_never_verifies_even_resealed` | |
| E-36 | ENG, LED | SEAL | path | D `a_shorter_evaluation_is_the_prefix_of_a_longer_one`<br>E `a_replay_reproduces_every_byte_and_the_payload_names_its_own_fields`<br>S `the_incubation_prefix_of_this_lineage_outlives_an_entry_that_knows_a_closed_trade` | |
| E-37 | POL, ENG, GATE, SEAL | accepted tests | kept | S `rule_set_v14_is_v12_read_on_the_lifecycle_ledger_and_v12_keeps_its_bytes`<br>S `no_other_seal_or_evaluation_carries_a_lifecycle_fact_and_this_one_carries_no_v2_ledger`<br>E `schedule_v11_carries_its_plan_alone_and_v9_keeps_its_payload` | |
| E-38 | ENG | LED, SEAL | path, refusal | D `a_reduction_then_a_full_closure_run_from_their_proofs_to_verified_zero`<br>S `a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day`<br>S `a_revoked_volume_source_leaves_only_the_v1_exit` | |
| E-39 | LED | GATE, SEAL | limit | D `an_entry_reads_what_was_open_and_whether_exposure_was_halted`<br>D `no_exposure_increases_from_an_integrity_halt_on` | two halt duties recorded as not represented (OD-10) |
| E-40 | VOL, PLN, GATE, SEAL | - | limit | D `without_a_proven_authority_every_exit_is_refused_and_the_entry_stands`<br>S `in_production_a_policy_v3_authorizes_nothing_and_its_first_day_is_blocked`<br>P `an_authority_no_human_approved_is_authentic_and_authorizes_nothing` | |

### 10.2 Worked cases

| Id | Shown as | Tests | Note |
|---|---|---|---|
| WC-01 | path | A `milestones_change_at_the_exact_nanosecond_and_stop_at_two` | |
| WC-02 | path, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits` | |
| WC-03 | path | E `both_factors_before_the_first_milestone_take_the_tightest_and_never_their_product`<br>A `factors_act_on_the_normal_width_alone_and_the_tightest_wins` | |
| WC-04 | path | E `a_state_proven_in_the_decision_phase_moves_no_stop_before_the_fills_of_its_nanosecond` | the reading acts after the fills of its nanosecond |
| WC-05 | path, kept | E `the_price_may_gap_through_the_stop_and_the_fill_takes_a_later_book` | |
| WC-06 | path | E `a_mark_counts_from_its_visibility_and_only_when_observed_within_the_excursion` | |
| WC-07 | path | E `a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing`<br>A `reductions_take_the_larger_target_and_never_their_sum` | |
| WC-08 | path | E `a_reduction_under_full_closure_is_covered_and_changes_no_record`<br>S `a_closure_seals_every_child_of_its_line_with_its_exact_pnl`<br>P `a_ladder_transition_proves_every_level_it_newly_reaches_at_its_own_coordinate` | |
| WC-09 | path | E `a_level_one_state_tightens_the_stop_and_opens_no_reduction` | |
| WC-10 | refusal, arithmetic | A `the_gate_and_the_market_volume_test_are_strict_on_the_parent_quantity` | |
| WC-11 | refusal | E `a_closure_by_ss3_alone_has_no_time_weighted_cap_and_a_missing_reading_blocks`<br>A `an_unproven_adv_answers_neither_test_and_blocks_every_allowance` | |
| WC-12 | path | E `an_impact_above_one_percent_pauses_nonurgent_children_for_exactly_300_seconds`<br>A `the_impact_is_exact_on_both_sides_of_the_mid` | |
| WC-13 | path | E `an_impact_above_one_percent_pauses_nonurgent_children_for_exactly_300_seconds` | |
| WC-14 | refusal | D `a_fill_whose_decision_mid_is_unknown_blocks_nonurgent_children_without_an_end` | |
| WC-15 | path, record | D `a_reduction_deadline_counts_the_fills_up_to_itself_and_nothing_later` | |
| WC-16 | path | E `a_stop_takes_the_whole_position_after_the_child_in_flight_and_binds_no_reference`<br>A `only_child_fills_consume_the_budget_and_nothing_resets_it` | |
| WC-17 | path | E `the_model_cancels_exactly_what_it_leaves_of_a_request_it_judged`<br>A `only_child_fills_consume_the_budget_and_nothing_resets_it` | |
| WC-18 | path | D `only_the_model_cancels_and_no_other_cancelled_quantity_survives`<br>E `one_wait_of_thirty_seconds_follows_an_unusable_book_and_nothing_else` | |
| WC-19 | path, kept | D `a_book_the_model_would_reject_stays_a_cause_behind_the_refusal_that_came_first`<br>E `one_wait_of_thirty_seconds_follows_an_unusable_book_and_nothing_else` | |
| WC-20 | refusal | D `the_request_is_tested_again_as_it_was_sent`<br>E `a_nonurgent_child_that_was_not_admitted_has_nothing_cancelled` | |
| WC-21 | path, refusal | E `a_reference_that_starts_while_a_child_is_in_flight_brings_its_gate` | |
| WC-22 | refusal | D `an_exit_needs_its_authority_at_its_own_instant_and_again_at_its_fill`<br>E `an_attempt_needs_its_protective_window_at_both_instants_and_resumes_at_the_next_one` | |
| WC-23 | refusal | D `no_integrity_attempt_exists_without_its_proof_and_a_proof_without_an_instant_is_none`<br>P `a_foreign_or_forged_ladder_or_reading_plans_nothing` | |
| WC-24 | refusal | A `a_reference_with_two_possible_parents_answers_no_test_on_its_parent` | |
| WC-25 | refusal | D `a_position_the_fills_do_not_verify_ends_every_child_and_no_v1_exit`<br>D `a_position_that_is_one_unit_off_to_the_end_is_unproven_as_well` | |
| WC-26 | path | E `a_held_direction_never_adds_back_what_a_reduction_closed` | |
| WC-27 | refusal | D `no_single_field_of_the_outcome_can_change_unnoticed`<br>S `a_forged_lifecycle_fact_never_verifies_even_resealed` | |
| WC-28 | path | D `a_child_no_book_resolves_stays_pending_and_a_longer_evaluation_decides_it`<br>E `a_child_without_an_eligible_book_stays_pending_through_a_join`<br>S `a_proven_integrity_trigger_halts_entries_and_its_child_waits_across_the_day` | |
| WC-29 | path | E `a_reduction_proven_behind_a_v1_exit_is_covered_and_opens_nothing` | all four pairs |
| WC-30 | path | E `a_v1_stop_of_the_same_instant_covers_the_reduction` | |
| WC-31 | record | D `a_reduction_deadline_counts_the_fills_up_to_itself_and_nothing_later` | |
| WC-32 | record | D `a_reduction_deadline_counts_the_fills_up_to_itself_and_nothing_later` | |
| WC-33 | record | D `a_reduction_deadline_counts_the_fills_up_to_itself_and_nothing_later` | |
| WC-34 | record | D `each_deadline_of_one_instant_is_judged_by_its_own_target` | |
| WC-35 | path, record | D `a_discharged_schedule_keeps_no_miss_it_never_had` | |
| WC-36 | path, refusal | A `the_gate_and_the_market_volume_test_are_strict_on_the_parent_quantity` | |
| WC-37 | path | A `the_gate_and_the_market_volume_test_are_strict_on_the_parent_quantity` | a positive path needs the test-only tables; production still refuses (OD-2, OD-3) |
| WC-38 | refusal, arithmetic | D `a_missed_deadline_keeps_every_true_cause_with_its_evidence` | the 6 is 1/100 of a volume of 600 |
| WC-39 | refusal | E `the_gate_reads_the_parent_of_its_reference_and_never_what_is_left` | |
| WC-40 | refusal | D `a_reference_freezes_the_adv_that_is_proven_where_it_starts`<br>E `the_gate_reads_the_parent_of_its_reference_and_never_what_is_left`<br>V `the_adv_steps_follow_every_receipt_that_bears_on_the_window` | |
| WC-41 | refusal | E `the_gate_reads_the_parent_of_its_reference_and_never_what_is_left`<br>A `every_reference_keeps_its_own_gate` | earlier child fills keep counting |
| WC-42 | refusal | D `the_gate_of_the_first_reference_binds_behind_a_closure_whose_own_does_not_apply`<br>E `the_gate_reads_the_parent_of_its_reference_and_never_what_is_left`<br>A `every_reference_keeps_its_own_gate` | |
| WC-43 | refusal | S `a_revoked_volume_source_leaves_only_the_v1_exit`<br>A `an_unproven_adv_answers_neither_test_and_blocks_every_allowance`<br>V `the_adv_stays_unproven_and_is_never_read_as_a_number` | |
| WC-44 | path | D `an_integrity_attempt_no_fill_could_have_met_misses_in_the_accepted_sense`<br>E `an_integrity_attempt_asks_for_the_whole_remainder_outside_every_size_limit` | |
| WC-45 | refusal | E `without_a_proven_bound_no_nonurgent_child_exists`<br>P `without_a_ctr_only_the_unadjusted_share_proves_a_refusal` | |
| WC-46 | refusal | D `each_further_cause_stands_beside_the_gate_and_the_cap`<br>E `an_integrity_attempt_needs_a_flatten_window_and_the_protective_window`<br>P `a_source_an_integrity_proof_threatens_proves_nothing_from_its_nanosecond_on` | |
| WC-47 | path, kept | D `a_v1_exit_asks_for_everything_outside_both_request_limits` | |
| WC-48 | refusal | D `only_the_model_cancels_and_no_other_cancelled_quantity_survives`<br>E `the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above` | |
| WC-49 | path, refusal | E `an_integrity_attempt_asks_for_the_whole_remainder_outside_every_size_limit`<br>E `the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above` | |
| WC-50 | path, refusal | E `the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above` | |
| WC-51 | refusal | E `the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above` | |
| WC-52 | path, refusal | E `an_integrity_join_after_a_reduction_is_decided_by_both_references` | |
| WC-53 | refusal | D `a_reference_freezes_the_adv_that_is_proven_where_it_starts`<br>E `the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above` | |
| WC-54 | refusal | E `a_refused_integrity_attempt_recurs_only_when_the_remainder_changed` | |
| WC-55 | refusal | D `no_integrity_attempt_exists_without_its_proof_and_a_proof_without_an_instant_is_none` | |
| WC-56 | path | D `no_exempt_exit_meets_the_request_bound_and_the_model_still_caps_its_fill` | |
| WC-57 | path | D `no_exempt_exit_meets_the_request_bound_and_the_model_still_caps_its_fill` | |
| WC-58 | path | D `a_closure_child_is_the_largest_request_strictly_inside_its_bound`<br>E `a_strict_request_bound_cuts_every_nonurgent_kind_below_its_bound`<br>P `the_bound_is_two_percent_of_the_ctr_adjusted_depth_within_5_bps` | |
| WC-59 | refusal | D `a_request_fails_at_a_proven_bound_and_is_blocked_only_where_none_is_proven`<br>D `the_request_is_tested_again_as_it_was_sent`<br>E `the_sent_request_is_tested_again_as_sent_and_never_resized` | |
| WC-60 | refusal | D `a_request_fails_at_a_proven_bound_and_is_blocked_only_where_none_is_proven`<br>E `the_sent_request_is_tested_again_as_sent_and_never_resized` | a proven violation is a failure and never blocked (section 4) |
| WC-61 | path, refusal | D `the_attempt_after_a_refused_child_serves_the_stronger_trigger_outside_both_limits`<br>D `a_closure_child_keeps_its_own_limits_when_an_integrity_trigger_joins` | |
| WC-62 | refusal | D `no_integrity_attempt_exists_without_its_proof_and_a_proof_without_an_instant_is_none` | |
| WC-63 | refusal, record | D `a_missed_deadline_keeps_every_true_cause_with_its_evidence`<br>D `a_closure_that_only_its_children_fill_misses_on_its_own_cap` | the time-weighted cap allows 1 at 1/100 |
| WC-64 | refusal, record | D `a_missed_deadline_keeps_every_true_cause_with_its_evidence` | |
| WC-65 | path, refusal, record | D `an_integrity_obligation_misses_its_own_instant_and_names_what_stood_first`<br>D `an_integrity_attempt_no_fill_could_have_met_misses_in_the_accepted_sense` | |
| WC-66 | refusal, record | D `an_integrity_obligation_misses_its_own_instant_and_names_what_stood_first`<br>D `a_doubted_position_is_the_first_reason_of_every_later_miss` | |
| WC-67 | refusal, arithmetic, record | D `a_missed_deadline_keeps_every_true_cause_with_its_evidence` | caps at 1/100 |
| WC-68 | refusal, record | D `one_unproven_gate_beside_a_proven_one_leaves_every_later_deadline_unproven` | |
| WC-69 | record | D `a_met_deadline_has_no_reason_and_a_miss_keeps_the_proven_cap_beside_the_unproven_gate` | caps at 1/100 |
| WC-70 | record | D `a_deadline_is_judged_as_of_itself_when_the_next_instant_is_later` | caps at 1/100 |
| WC-71 | record | D `a_decision_exit_changes_what_is_left_and_never_the_gate`<br>E `a_decision_exit_counts_in_what_is_closed_and_never_in_what_children_consumed` | caps at 1/100 |
| WC-72 | path, refusal | D `a_v1_exit_asks_for_everything_outside_both_request_limits`<br>D `a_stop_waits_for_its_protective_window_and_its_obligation_stays` | |
| WC-73 | refusal | D `a_request_fails_at_a_proven_bound_and_is_blocked_only_where_none_is_proven`<br>E `an_entry_keeps_its_own_depth_cap`<br>D `no_integrity_attempt_exists_without_its_proof_and_a_proof_without_an_instant_is_none` | |
| WC-74 | refusal | D `the_gate_a_join_brings_refuses_the_child_already_in_flight`<br>E `a_reference_that_starts_while_a_child_is_in_flight_brings_its_gate` | |
| WC-75 | refusal | D `a_join_whose_gate_is_proven_clear_admits_the_child_and_an_unproven_one_does_not`<br>E `the_gate_of_a_join_is_exact_at_equality_and_blocks_while_it_is_unproven` | |
| WC-76 | path | D `a_join_whose_gate_is_proven_clear_admits_the_child_and_an_unproven_one_does_not`<br>E `the_gate_of_a_join_is_exact_at_equality_and_blocks_while_it_is_unproven` | |
| WC-77 | path, refusal | D `two_possible_parents_answer_neither_test_and_admit_no_attempt`<br>D `a_fill_and_a_join_at_one_instant_follow_the_order_their_proofs_state`<br>E `an_unproven_order_against_a_v1_fill_proves_no_parent_quantity` | case (iv) is that of an integrity proof (section 3) |
| WC-78 | path, refusal | D `the_gate_a_join_brings_refuses_the_child_already_in_flight`<br>D `a_stop_behind_a_child_binds_no_reference_and_takes_what_the_child_left`<br>D `a_second_closure_starts_no_reference_of_its_own` | |
| WC-79 | path, refusal | D `the_gate_of_a_join_reads_the_position_at_the_join`<br>E `the_gate_reads_the_parent_of_its_reference_and_never_what_is_left` | |
| WC-80 | path, refusal | D `a_child_no_book_resolves_stays_pending_and_a_longer_evaluation_decides_it`<br>E `a_child_without_an_eligible_book_stays_pending_through_a_join` | |
| WC-81 | refusal, record | D `a_proven_cap_and_the_gate_bind_the_same_miss` | caps at 1/100 |
| WC-82 | refusal, record | D `without_a_kill_switch_closure_the_gate_is_the_only_cause`<br>D `a_missed_deadline_keeps_every_true_cause_with_its_evidence`<br>D `a_decision_exit_changes_what_is_left_and_never_the_gate` | |
| WC-83 | record | D `a_closure_behind_a_reduction_runs_out_of_allowance`<br>E `the_time_weighted_cap_binds_every_reference_and_halves_without_a_proven_state`<br>A `the_worked_allowances_after_a_reduction_hold_exactly` | caps at 1/100: 1 and 5/3 against F = 5 |
| WC-84 | refusal, record | D `a_proven_cap_and_the_gate_bind_the_same_miss` | caps at 1/100 |
| WC-85 | refusal, arithmetic, record | D `a_missed_deadline_keeps_every_true_cause_with_its_evidence` | caps at 1/100, volumes doubled at the boundary |
| WC-86 | refusal, record | D `what_stands_before_the_gate_is_named_and_the_gate_stays_on_the_record` | |
| WC-87 | refusal, record | D `an_integrity_join_takes_no_cause_away_from_the_miss_of_another_obligation`<br>E `the_attempt_after_a_refused_reduction_child_serves_the_integrity_trigger_whole` | |
| WC-88 | path, refusal, record | D `the_request_limit_alone_binds_where_the_gate_does_not_apply`<br>E `the_attempt_after_a_refused_reduction_child_serves_the_integrity_trigger_whole` | |
| WC-89 | refusal, record | D `a_closure_child_keeps_its_own_limits_when_an_integrity_trigger_joins`<br>D `a_fill_counts_in_c_and_f_whoever_it_serves_and_a_later_one_changes_no_record` | caps at 1/100 |
| WC-90 | record | D `the_owner_of_a_deadline_decides_which_caps_can_bind_it`<br>D `an_integrity_proof_beside_a_closure_starts_nothing_and_changes_no_cause` | |
| WC-91 | path, refusal, record | D `only_a_gate_that_had_started_by_the_deadline_explains_its_miss` | an integrity proof carries a timestamp only, so its order against a fill of that nanosecond is never proven; a proven order is shown for KS-3 (WC-77). Case (iv) cannot arise: every proof has an exact instant |
| WC-92 | refusal, record | D `the_request_limit_is_a_cause_exactly_when_it_allows_less_than_is_owed` | |
| WC-93 | path, refusal, record | D `the_volume_cap_of_the_reference_an_integrity_trigger_started_binds_a_reduction`<br>D `a_fill_counts_in_c_and_f_whoever_it_serves_and_a_later_one_changes_no_record` | caps at 1/100 |
| WC-94 | path, record | D `a_reduction_met_by_a_decision_exit_misses_nothing_beside_an_open_integrity_obligation`<br>D `an_unproven_parent_behind_a_reduction_leaves_the_reduction_its_own_facts`<br>D `the_request_limit_alone_binds_where_the_gate_does_not_apply` | |
| WC-95 | record | D `each_further_cause_stands_beside_the_gate_and_the_cap`<br>E `an_impact_pause_never_holds_an_integrity_attempt` | |
