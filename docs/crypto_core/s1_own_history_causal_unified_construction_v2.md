# S1 own-history causal unified construction V2

## Status and effect

Contract `S1_OWN_HISTORY_CAUSAL_UNIFIED_CONSTRUCTION_V2` constructs C-1 to C-7 of the
[own-history adoption record] (D1–D7) and the [residual adoption record] (P-1 to P-6, RD-1 to RD-15, FA-1 to FA-19) in
the governed paper path of `LIMITED_S1_PAPER_V1`. It is a `ROOT_CAUSE_ESCAPE` from accepted main, not a repair or
continuation of the closed candidate PR #453, whose branch, findings and alerts are negative evidence only. It is a
candidate: the protected independent audit, exact-head CI and the human's merge authorization are pending. It adds no
policy artifact, approval-table entry, registry row or admission path, and every S1 entry stays refused.

Authority order: PRDV4, then the accepted adoption records (D1–D7, P-1 to P-6, the [Companion], incubation r1/r2, RECORD
A and B, D-A1), then this record, which applies them and relaxes none.

## Architecture (root-cause replacements)

| PR #453 weakness (blocker identity) | Replacement here |
|---|---|
| Completeness poisoned globally; recovery never restarted after a gap (`OWN-HISTORY-FA4-COVERAGE-RESTART`) | Three separated notions: reading-specific completeness (each reading checks only its own window); irreversible history (the drawdown peak is from G, so an interval with no valuation blocks every later exact drawdown for good); recoverable coverage (admitted knowledge-time coverage intervals, re-checked per window, so a gap stops blocking once it leaves the window and a later interval restarts the 48-hour proof) |
| Variable-arity tuple result paths (`CI-CODEQL-665`, alert 665) | `_GovernedRunResult` is the fixed return contract of the engine's governed re-run, read by named fields in all three callers; every own-history result is a frozen typed record with explicit statuses |
| Recording state shadowed between superclass and subclass (`CODEQL-666`, alert 666) | One recorder, created once in `_Simulation.__init__` from an `own_history` argument; `_GovernedPaperSimulation` only passes the request to the base and never assigns it |
| BOOST condition unconsumed and its threshold unused (`OWN-HISTORY-C2-BOOST`, alert 664) | BOOST is decided exactly on every leg (TRUE, FALSE, UNKNOWN) and carried into the exact allocation consumer, where a proven single member's weight is identical under every BOOST value |
| Several authorities over the same history | One causal timeline: the one engine re-run under schedule v10 records the facts; one derivation reads them; the entry gate, the incubation authority, the sizing chain, the seal and the public verifier all consume that one derivation |

## Construction

| Item | Construction | Module |
|---|---|---|
| Engine | Schedule v10: exactly the v9 fields. Its re-run records, in memory only and without changing any admission, order, fill, ledger or outcome: every engine valuation with its exact equity state and settlement knowledge; the valuation at every mark visibility while positioned and the intervals with no fresh mark (RD-10); every order at the logical simulated-submission boundary with the coordinate and phase of the event that issued it, its run-independent identity, the exact clamped requested quantity, the canonical engine sequence and its terminal state (RD-11, RD-12); every closed excursion with its closing coordinate and knowledge instant | `historical_execution_economics.py` |
| C-1 | Own-edge NAV path, peak from G, `DD = 1 - NAV / peak`, exact on a complete known path, otherwise a lower bound that can prove a breach only (RD-8, RD-9); exclusive attribution only on a one-sleeve, one-instrument portfolio | `governed_paper_own_history.py` |
| C-2 | Sharpe_30d and Sharpe_90d over consecutive completed UTC days (the engine's UTC-day-boundary valuations), exact mean, sample variance, sqrt(365); DECAY_ALERT and BOOST decided by an exact sign over sums of rational multiples of square roots | same |
| C-3 | The exact signed mean of the latest N final funding rates of every H2 evaluation, reconstructed from the dataset's verified records; the trailing 30-day window from G; coverage of funding publications per window (E-1) | same |
| C-4 | EHS with exact threshold decisions; the forward state replay over every change coordinate (inputs, knowledge, windows, coverage boundaries, deadlines), one atomic evaluation per coordinate; episodes, QUARANTINE, the R-2 release artifact (verified, always refused on R-3); the hit-rate population | same |
| C-5 | `FR_10` and `FR_20` over the latest submitted orders by submission coordinate and native sequence; an unresolved member blocks; a no-book intent is a zero only on admitted order-book coverage of its window | same |
| C-6 | Incubation authority v2: U1–U4 coverage ends irreversibly at the own-history completion instants; the record graduates at the latest selected reading's instant; `COLD_START_EXCEPTED` only on proven insufficient history under ACTIVE | `governed_paper_incubation_authority.py` |
| C-7 | Rule set v13 (NT-E01, NT-E02, NT-E04, NT-X02, FB-ACTIVATION's fill leg, SCALE-1's alpha_edge and DE-WEIGHT terms); sizing evidence v2 with the exact allocation timeline v2 (single member 2/5, two or more BLOCKED on R-1); day seal v14 and lineage evidence v14 binding the own-history evidence, its coverage and releases and its X1 prefix | `governed_paper_entry_safety.py`, `governed_paper_allocation_envelope.py`, `governed_paper_sizing_chain.py`, `governed_admitted_variant_paper_execution.py` |

Every legacy artifact is byte-identical: schedules v2–v9, rule sets v1–v12, incubation evidence v1, sizing evidence v1,
allocation timeline v1, seals and lineage evidence v1–v13 (pinned against digests captured on accepted main
`ab98f38e` before any change).

## Engineering readings (for the independent audit; not doctrine)

| Id | Reading |
|---|---|
| ER-1 | Completeness that deterministic replay cannot prove (E-1; RD-12, RD-13) is a qualified-coverage artifact of the lineage, knowledge from its publication, admitted only by the active own-history table. The production table admits none, so the signal and every conclusive non-fill stay BLOCKED in production |
| ER-2 | The valuation path is complete where the engine's own valuation rule holds (a visible mark fresh within `max_mark_staleness_ns`, every settlement's final rate visible): RD-10. M1 qualification of the mark archive stays a residual gate, as for the accepted NT-R02 and kill-switch drawdown readings |
| ER-3 | A reading's coverage ends when its window can no longer hold too few own observations: U1/U2 at the 30th/90th completed UTC day's boundary instant, U3/U4 at the 10th/20th submission's instant. Cutting at the instant is at worst one phase early, so coverage can only end sooner |
| ER-4 | While ACTIVE or WARNING with EHS undefined, the state persists but its reading is unproven (NT-E02 BLOCKED); a known exact breach in the path before the first defined EHS blocks establishment for good |
| ER-5 | A recovery coordinate needs EHS >= 0.40, a defined EHS and no current drawdown breach |
| ER-6 | "Fails under every completion" (Companion §3.4) is applied to NT-E04, NT-X02 below 10 orders, the FB-ACTIVATION fill leg below 20 and alpha_edge; never to PASS |
| ER-7 | The fill-time exposure envelopes stay the v1 derivation from the inputs alone. A MEMBER is unreachable while the activation's latency and API-error legs are unproven (X-H1), so no fill-time envelope could admit anything, and an own-history-fed envelope would make the schedule depend on its own re-run |
| ER-8 | Rebalances are read at each UTC midnight's DECISION phase; a later reading uses the rebalance only while the edge state is proven unchanged; emergency rebalances after a transition are not computed, so the allocation is UNKNOWN there |
| ER-9 | NT-E04's per-asset edge universe is the single genesis edge on the one-instrument portfolio; otherwise BLOCKED |
| ER-10 | QUARANTINE's lockout (RD-6) is carried by NT-E02. INCUBATION_MEMBER is not represented: its activation legs other than U4 are never proven (X-H1) |
| ER-11 | The entry gate derives the own-history evidence from one more re-run of the same engine under the same schedule, rejected unless its outcome digest equals the kill-switch ladder's re-run |
| ER-12 | The R-2 release is checked for its subject, its QUARANTINE entry, the 14-day minimum, its authority known by the release, the revalidation not consumed (the genesis EF-7 decision, RD-7) and admission; R-3 then refuses it, so the EF-5/EF-6/EF-7 chain is never reached |

## Invariant-to-test trace

`OH` is `tests/crypto_core/validation/test_governed_paper_own_history.py`, `LN` is
`tests/crypto_core/validation/test_governed_paper_own_history_lineage.py`.

| Items | Tests |
|---|---|
| D1, M-1, M-2 | OH `test_sharpe_counts_only_completed_known_utc_days_and_blocks_on_an_unknown_one`, `test_a_partial_genesis_day_is_never_a_completed_day`, `test_zero_variance_and_a_non_positive_basis_are_undefined_never_neutral`, `test_sharpe_thresholds_are_decided_exactly_never_on_a_rendering` |
| D2, P-1, RD-13, FA-1 | OH `test_the_signal_population_includes_non_trading_evaluations_and_needs_coverage`, `test_signal_undefinedness_and_sign_rules`, `test_an_inception_truncated_window_needs_complete_coverage_since_genesis` |
| D3, P-3, RD-3, RD-4, RD-5, FA-5, FA-6 | OH `test_ehs_is_established_at_the_first_fully_defined_reading_never_by_default`, `test_ehs_thresholds_are_decided_exactly_at_the_boundary`, `test_a_breach_disables_recovery_needs_48h_and_reaches_warning_first`, `test_two_distinct_episodes_inside_30_days_quarantine_for_good`, `test_an_episode_exactly_30_days_earlier_lies_outside_the_window`, `test_a_breach_establishes_disabled_with_sharpe_still_undefined`, `test_a_known_prefix_breach_blocks_establishment_for_good` |
| R-2, R-3, RD-7, FA-6 | OH `test_a_quarantine_release_is_verified_and_always_refused_on_r3` |
| D4, D5, P-4, RD-12, FA-8 to FA-12 | OH `test_fill_rates_are_equal_weighted_exact_fractions_with_restrictive_boundaries`, `test_the_clamped_requested_quantity_is_the_denominator`, `test_an_unresolved_member_blocks_and_is_never_skipped`, `test_a_no_book_intent_is_a_zero_only_on_proven_book_coverage`, `test_insufficient_fill_history_fails_only_under_every_completion`, `test_the_engine_submission_boundary_follows_p4`, `test_a_governed_fill_time_refusal_stays_in_the_population_as_zero` |
| P-2, RD-2, RD-11, RD-15, FA-2, FA-3 | OH `test_a_same_instant_reading_never_sees_its_own_or_a_later_phase_resolution`, `test_late_funding_blocks_earlier_hit_rates_and_never_rewrites_them`, `test_no_later_publication_rewrites_an_earlier_reading_or_prefix`, `test_the_engine_submission_boundary_follows_p4` |
| FA-4 | OH `test_a_coverage_gap_interrupts_recovery_and_a_later_interval_restarts_it`, `test_a_late_publication_interrupts_recovery_only_until_it_is_known` |
| P-5, RD-8, RD-9, RD-10, FA-13, FA-14 | OH `test_an_exact_5pct_drawdown_disables_and_the_peak_is_never_reset`, `test_an_incomplete_valuation_path_proves_only_a_lower_bound_fail`, `test_a_valuation_awaiting_a_settlement_publication_is_unknown_until_then`, `test_the_valuation_path_values_every_mark_visibility_while_positioned` |
| P-6, RD-1, RD-14, FA-15 to FA-17 | OH `test_hit_rate_counts_closed_excursions_with_zero_net_as_non_wins`, `test_late_funding_blocks_earlier_hit_rates_and_never_rewrites_them`, `test_hit_rate_alert_needs_two_complete_defined_windows_and_is_strict` |
| Shared contract, M-15 | OH `test_the_exact_surd_sign_decides_every_comparison_including_equality`, `test_sharpe_thresholds_are_decided_exactly_never_on_a_rendering`, `test_ehs_thresholds_are_decided_exactly_at_the_boundary`, `test_decay_alert_is_strict_and_needs_both_windows` |
| D6, FA-18, RD-6, FA-7 | LN `test_a_proven_fail_dominates_every_cold_start_exception`; OH `test_the_context_is_canonical_and_the_production_table_admits_nothing` |
| C-6 | OH `test_u1_to_u4_graduate_irreversibly_and_legacy_records_keep_their_rule`, `test_completions_and_rebalance_readings_are_derived_from_the_record` |
| C-7, R-1 | OH `test_boost_is_decided_on_every_leg_and_reaches_the_allocation_consumer`, `test_the_exact_allocation_follows_section_4_1_on_decided_facts`, `test_the_exact_timeline_reads_a_rebalance_only_while_the_state_is_proven_unchanged`; LN `test_world_g_own_history_lineage_seals_v14_binds_the_evidence_and_refuses_every_entry`, `test_the_public_builders_reconstruct_the_sealed_own_history_evidence`, `test_a_seal_never_promotes_a_forged_own_history_fact`, `test_a_coverage_artifact_is_append_only_inside_its_day_and_the_lineage_never_switches`, `test_the_production_table_admits_no_coverage_so_coverage_dependent_readings_stay_blocked` |
| FA-19, D7 | LN `test_the_accepted_v13_lineage_stays_byte_identical`; OH `test_schedule_v10_records_without_changing_one_economic_byte` |
| CI-CODEQL-665 | OH `test_the_governed_run_has_one_typed_return_contract` |
| CODEQL-666 | OH `test_the_recorder_has_one_owner` |
| OWN-HISTORY-C2-BOOST | OH `test_boost_is_decided_on_every_leg_and_reaches_the_allocation_consumer`, `test_decay_alert_is_strict_and_needs_both_windows` |
| OWN-HISTORY-FA4-COVERAGE-RESTART | OH `test_a_coverage_gap_interrupts_recovery_and_a_later_interval_restarts_it`, `test_a_late_publication_interrupts_recovery_only_until_it_is_known`, `test_an_incomplete_valuation_path_proves_only_a_lower_bound_fail` |

## Residual gates and non-claims

- Still pending or external, each blocking production use: R-1 for a universe of two or more members; R-2 release
  provenance; R-3; E-1 (X-H1 exchange health, M1 source qualification, D1 venue facts); E-2 (strategy scalar
  provenance); E-3 (registry bases A4–A6, O2); G-1 (HD-07, HC-16a/c/d, KD-7 at `n_w = 100`, FCD-05, FCD-17 and `H^(e)`,
  `MONITORING_CADENCE`, NT-D01, C1–C9, DEC-1, risk-policy production approval, every incubation record and policy
  artifact).
- Admission effect: none. The production own-history table admits no coverage and no release, the incubation, risk,
  regime and CTR tables admit nothing in production, FB-ACTIVATION never passes, and SCALE-1 never passes. World G still
  refuses every entry, first by NT-D01.
- Not claimed: a production measurement, qualified source or scalar provenance, a release, venue health,
  `COLD_START_EXCEPTED` or `INCUBATION_MEMBER` for any edge, readiness, Stage-4 eligibility, profitability or edge.
  Every value, artifact and lineage in the tests is synthetic construction evidence.
- No authority for real paper (`REAL_PAPER_EXECUTION`), orders, fills, positions, PnL, capital, a scheduler or monitor,
  readiness or connector transitions, shadow, live, ready-for-review or merge.

[own-history adoption record]: s1_own_history_measurement_doctrine_adoption_v1.md
[residual adoption record]: s1_own_history_residual_doctrine_adoption_v1.md
[Companion]: s1_approved_doctrine_adoption_v1.md
