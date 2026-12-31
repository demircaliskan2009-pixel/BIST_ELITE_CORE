"""The own history end to end: one engine, rule set v15, seal v16, evidence v16, X1 and the public verifiers
(S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1).

SYNTHETIC TEST VALUES ONLY. The stories and the TEST_ONLY tables are those of ``own_history_lineages``: in production no source,
method or basis is admitted and the entry gate refuses every S1 entry. Every own-history quantity, state, completion, envelope,
attempt and refusal asserted here is derived by the production code from the lineage's own replay; none is given to it.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Iterator
from dataclasses import replace
from decimal import Decimal, localcontext
from fractions import Fraction
from types import SimpleNamespace

import pytest

from crypto_core.validation import governed_admitted_variant_paper_execution as seal_module
from crypto_core.validation import governed_paper_entry_safety as gate
from crypto_core.validation import governed_paper_own_history as history_module
from crypto_core.validation.governed_admitted_variant_paper_execution import (
    GovernedPaperDayOwnHistoryInputs,
    GovernedPaperDaySealStatus,
    GovernedPaperExecutionStatus,
    build_governed_paper_day_seal,
    build_governed_paper_execution_evidence,
    governed_paper_day_seal_to_dict,
    verify_governed_paper_day_seal,
    verify_governed_paper_execution_evidence,
)
from crypto_core.validation.governed_paper_allocation_envelope import (
    GovernedPaperAllocationEligibility,
    governed_paper_allocation_timeline_prefix_digest,
)
from crypto_core.validation.governed_paper_entry_safety import (
    GovernedPaperEntrySafetyEvidence,
    GovernedPaperEntrySafetyOwnHistoryContext,
    GovernedPaperEntrySafetyPortfolio,
    GovernedPaperEntrySafetyStatus,
    build_governed_paper_entry_safety_evidence,
)
from crypto_core.validation.governed_paper_incubation_authority import (
    governed_paper_incubation_evidence_to_dict,
    governed_paper_incubation_prefix_digest,
)
from crypto_core.validation.governed_paper_own_history import (
    GovernedPaperOwnHistoryCheckName,
    GovernedPaperOwnHistoryCheckStatus,
    GovernedPaperOwnHistoryEvidence,
    governed_paper_own_history_prefix_digest,
)
from crypto_core.validation.governed_paper_own_history_source import (
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistorySeries,
    build_governed_paper_edge_health_release,
)
from crypto_core.validation.governed_paper_protective_authority import build_governed_paper_protective_authority
from crypto_core.validation.governed_paper_protective_lifecycle_ledger import (
    governed_paper_protective_lifecycle_prefix_digest,
)
from crypto_core.validation.governed_paper_regime_state import (
    GovernedPaperRegimeError,
    governed_paper_regime_activation_legs,
    governed_paper_regime_state_at,
)
from crypto_core.validation.governed_paper_sizing_chain import (
    GovernedPaperSizingContext,
    GovernedPaperSizingError,
    derive_governed_paper_sizing_evidence,
    governed_paper_sizing_decided_timeline,
)
from crypto_core.validation.historical_execution_economics import (
    HistoricalExecutionExposureEnvelope,
    HistoricalExecutionProtectivePlan,
    historical_execution_admission_schedule_digest,
)

try:  # the module objects pytest collects (basename import), so their cached genesis and lineages are shared
    import own_history_lineages as own
    import own_history_worlds as worlds
    import test_edge_kill_quarantine_decision as ef8t
    import test_governed_admitted_variant_paper_execution as gpe
    import test_governed_paper_entry_safety as est
    import test_governed_paper_incubation_authority_lineage as ilt
    import test_governed_paper_kill_switch as kst
    import test_governed_paper_protective_authority as prot
    import test_governed_paper_protective_lifecycle_lineage as life
    import test_governed_paper_risk_lineage as rlt
    from test_governed_paper_kelly_reading import _production_tables_with_exact_memos
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import own_history_lineages as own
    from tests.crypto_core.validation import own_history_worlds as worlds
    from tests.crypto_core.validation import test_edge_kill_quarantine_decision as ef8t
    from tests.crypto_core.validation import test_governed_admitted_variant_paper_execution as gpe
    from tests.crypto_core.validation import test_governed_paper_entry_safety as est
    from tests.crypto_core.validation import test_governed_paper_incubation_authority_lineage as ilt
    from tests.crypto_core.validation import test_governed_paper_kill_switch as kst
    from tests.crypto_core.validation import test_governed_paper_protective_authority as prot
    from tests.crypto_core.validation import test_governed_paper_protective_lifecycle_lineage as life
    from tests.crypto_core.validation import test_governed_paper_risk_lineage as rlt
    from tests.crypto_core.validation.test_governed_paper_kelly_reading import (  # noqa: F401 - the same fixture
        _production_tables_with_exact_memos,
    )

F = Fraction
E, SECOND, MINUTE, HOUR, DAY = own.E, own.SECOND, own.MINUTE, own.HOUR, own.DAY
Tip, Story = own.Tip, own.Story
S, Name, Decided = GovernedPaperEntrySafetyStatus, GovernedPaperOwnHistoryCheckName, GovernedPaperOwnHistoryCheckStatus
PASS, FAIL, OPEN, MISSING = S.PASS, S.FAIL, S.COLD_START_EXCEPTED, S.BLOCKED_ON_MISSING_INPUT
V16_SEAL, V12_SCHEDULE = "governed-paper-day-seal.v16", "historical-execution-admission-schedule.v12"
V16_FIELDS = seal_module._SEAL_V16_FIELDS  # noqa: SLF001
ZERO = "0" * 64
REAL = (*own.OWN_CHECKS, "FB-ACTIVATION", "ENVELOPE-FIT", "SCALE-1")  # the entry rules the own history decides


@pytest.fixture(autouse=True, scope="module")
def _remembered(_production_tables_with_exact_memos: None) -> Iterator[None]:
    with own.remembered_proofs():
        yield


# --- the stories ---------------------------------------------------------------------------------------------------------------


@functools.cache
def overnight(unusable: int = 5, *, spike: int | None = None) -> own.Story:
    """Entries on days 5, 7 and 9. The exit of day 5 waits for a book across midnight and loses. That of day 7, already halved
    by the ladder, first meets ``unusable`` books no order may cross, then wins. ``spike`` is a mark of day 7 against it."""

    entries = [Tip(E(day) + 500) for day in (5, 7, 9)]
    reductions = [Tip(E(day) + 5 * MINUTE + 500) for day in (7, 9)]
    refused = [Tip(E(7) + 2 * HOUR + n * MINUTE, F("30.5"), half_spread=F(1)) for n in range(1, unusable + 1)]
    exits = [Tip(E(6) + MINUTE, F("40.3")), Tip(E(7) + 3 * HOUR, F("30.5"))]
    marks = (
        (E(5) + HOUR, F("39.5")),
        (E(6) - MINUTE, F("40.3")),
        (E(6) + HOUR, F(40)),
        (E(7) + HOUR, F(30)),
        (E(7) + 2 * HOUR, F("30.5") if spike is None else F(spike)),
        (E(7) + 4 * HOUR, F(40)),
    )
    return Story(days=10, carries=(5, 7, 9), marks=marks, tips=(*entries, *reductions, *refused, *exits))


def trips(wins: tuple, losses: tuple, *, idle: tuple = (), spikes: tuple = (), **changes: int) -> own.Story:
    """An entry on each of these days, stopped out two hours later at 37 (a win) or at 40.3 (a loss); an ``idle`` day has an
    entry rate and no book, and on a day of ``spikes`` the mark passes through 1,100 an hour after the entry."""

    tips, marks = [], []
    for day in sorted((*wins, *losses)):
        won = day in wins
        exit_at = F(37) if won else F("40.3")
        first = F(1_100) if day in spikes else F("36.5") if won else F("39.5")
        tips += [Tip(E(day) + 500), Tip(E(day) + 5 * MINUTE + 500), Tip(E(day) + 2 * HOUR + SECOND, exit_at)]
        marks += [(E(day) + HOUR, first), (E(day) + 2 * HOUR, exit_at), (E(day) + 4 * HOUR, F(40))]
    carries = tuple(sorted((*wins, *losses, *idle)))
    return Story(carries=carries, marks=tuple(marks), tips=tuple(tips), **changes)


@functools.cache
def replay(story: own.Story, **options: bool):  # noqa: ANN201
    """The seal's own replay of a story over all its days at once, once per story and tables."""

    with own.tables(**options):
        return own.settled(story)


# --- what a decision and a day prove ----------------------------------------------------------------------------------------------


def statuses(decision: object) -> tuple[S, ...]:
    found = {item.check_id: item.status for item in decision.checks}  # type: ignore[attr-defined]
    return tuple(found[name] for name in REAL)


def reasons(decision: object) -> dict[str, str]:
    return {item.check_id: item.reason.split(":")[-1] for item in decision.checks if item.check_id in REAL}  # type: ignore[attr-defined]


def decisions(found: object) -> dict[int, object]:
    """Every entry decision of a replay by its day."""

    return {(item.decision_time_ns - E(0)) // DAY: item for item in found.entry_safety.decisions}  # type: ignore[attr-defined]


def decays(found: object) -> list[tuple[int, int, str]]:
    """From when on a replay proves the DECAY_ALERT, its absence, or neither, as ``envelopes`` gives its windows."""

    spans = found.entry_safety.own_history_evidence.decay_spans  # type: ignore[attr-defined]
    return [
        ((item.effective_from_ns - E(0)) // DAY, (item.effective_from_ns - E(0)) % DAY, item.status.value)
        for item in spans
    ]


def envelopes(schedule: object) -> list[tuple[int, int, str]]:
    return [
        ((item.window_start_ns - E(0)) // DAY, (item.window_start_ns - E(0)) % DAY, item.max_exposure_fraction)
        for item in schedule.exposure_envelopes  # type: ignore[attr-defined]
    ]


def orders(history: GovernedPaperOwnHistoryEvidence) -> list[tuple]:
    return [(item.order_kind, item.submitted_at_ns, item.ended_at_ns, item.fill_fraction) for item in history.orders]


def own_gate(item: object, schedule: object | None = None, **changes: object) -> GovernedPaperEntrySafetyEvidence:
    """The day's rule set v15 evaluation, rebuilt through the public builder from the day's own inputs; ``changes`` replace
    its arguments."""

    inputs = item.seal_inputs  # type: ignore[attr-defined]
    given = inputs.protection
    receipts = (gpe.ef8t.genesis(), *given.own_history.earlier_receipts, *inputs.successor_receipts)
    with own.tables():
        authority, run, _ = est.run_and_evidence(item)
        arguments: dict[str, object] = {
            "authority": authority,
            "run": run,
            "dataset": inputs.dataset,
            "invalidated_from_ns": item.seal.invalidated_from_ns,  # type: ignore[attr-defined]
            "protection": replace(est.seal_protection(item), protective_authority=life.authority_proof(item)),
            "portfolio": GovernedPaperEntrySafetyPortfolio(
                life.replayed(item)[0],
                item.seal.schedule if schedule is None else schedule,  # type: ignore[attr-defined,arg-type]
            ),
            "market_data": True,
            "kill_switch": True,
            "regime": given.regime,
            "system_safety": True,
            "sizing": given.sizing,
            "protective_ledger": given.protective_ledger,
            "risk": given.risk,
            "kelly": True,
            "incubation": given.incubation,
            "protective_lifecycle": given.protective_lifecycle,
            "own_history": GovernedPaperEntrySafetyOwnHistoryContext(given.own_history.source, receipts),
        }
        arguments.update(changes)
        return build_governed_paper_entry_safety_evidence(**arguments)  # type: ignore[arg-type]


_HISTORIES: dict[int, tuple[object, GovernedPaperOwnHistoryEvidence]] = {}


def history_of(item: object) -> GovernedPaperOwnHistoryEvidence:
    """The rebuilt own history of a sealed day, once per day; the seal binds it and both its prefixes, and those of the
    allocation derived from it."""

    kept = _HISTORIES.get(id(item))
    if kept is None or kept[0] is not item:
        seal, found = item.seal, own_gate(item)  # type: ignore[attr-defined]
        assert found.evidence_digest == seal.entry_safety_evidence_digest
        history, sizing = found.own_history_evidence, found.sizing_evidence
        assert history is not None and sizing is not None
        assert history.evidence_digest == seal.own_history_evidence_digest
        assert sizing.exposure_envelopes == seal.schedule.exposure_envelopes
        for before, prefix, allocation in (
            (E(seal.day_index), seal.own_history_prefix_digest_open, seal.allocation_prefix_digest_open),
            (E(seal.day_index + 1), seal.own_history_prefix_digest_close, seal.allocation_prefix_digest_close),
        ):
            assert governed_paper_own_history_prefix_digest(history, before_ns=before) == prefix
            timeline = sizing.allocation_timeline
            assert governed_paper_allocation_timeline_prefix_digest(timeline, before_ns=before) == allocation  # type: ignore[arg-type]
        kept = _HISTORIES[id(item)] = (item, history)
    return kept[1]


def verified(item: object):  # noqa: ANN201
    """The public seal verifier under the TEST_ONLY tables."""

    with own.tables():
        return verify_governed_paper_day_seal(item.seal, item.seal_inputs)  # type: ignore[attr-defined]


# --- ten sealed days -----------------------------------------------------------------------------------------------------------------


def test_ten_sealed_days_enter_on_real_exceptions_and_then_on_an_ordinary_fill_rate() -> None:
    """A lineage makes the history it is admitted on: three entries, eleven orders, one ordinary comparison at exactly 1/2."""

    days = own.sealed_days(overnight(), 10)
    assert {"own_history_prefix_digest", "allocation_prefix_digest"} < set(life.PREFIXES)
    for day, item in enumerate(days):
        seal = item.seal
        assert (seal.schema_version, seal.status, seal.schedule.schema_version) == (V16_SEAL, gpe.SEALED, V12_SCHEDULE)
        for name in life.PREFIXES if day else ():  # X1: no later day rewrites what an earlier one sealed
            assert getattr(seal, f"{name}_open") == getattr(days[day - 1].seal, f"{name}_close"), (day, name)
    entries = {
        day: item.seal.entry_safety_decisions for day, item in enumerate(days) if item.seal.entry_safety_decisions
    }
    assert list(entries) == [5, 7, 9]
    first, second, third = (item for (item,) in entries.values())
    assert [item.entry_permitted for item in (first, second, third)] == [True] * 3
    assert statuses(first) == statuses(second) == (OPEN,) * 7  # nothing but missing own history is left open
    assert statuses(third) == (OPEN, OPEN, OPEN, PASS, OPEN, OPEN, OPEN)  # NT-X02 is an ordinary reading now
    assert est.check_of(third, "NT-X02").observed == "0.500000000000000000..0.500000000000000000"
    assert reasons(first) == {
        "NT-E01": "fewer_than_30_completed_utc_days",
        "NT-E02": "edge_state_not_established",
        "NT-E04": "fewer_than_30_completed_utc_days",
        "NT-X02": "fewer_than_10_completed_orders",
        "FB-ACTIVATION": "fewer_than_20_completed_orders",
        "ENVELOPE-FIT": "incubation_member_usage_within_0_08_of_nav",
        "SCALE-1": "a9_prime_cold_start_excepted",
    }
    # the attempts of the incubation record and the submitted orders are two populations
    schedule = days[9].seal.schedule
    assert (schedule.incubation_decision_sequences, days[9].seal.incubation_attempt_count) == ((2, 3, 4), 3)
    history = history_of(days[9])
    stop = E(7) + 2 * HOUR
    assert orders(history) == [
        ("DECISION_INTENT", E(5) + 10, E(5) + 502, "1"),
        ("PROTECTIVE_ATTEMPT", E(6) - MINUTE + 2, E(6) + MINUTE + 2, "1"),
        ("DECISION_INTENT", E(7) + 10, E(7) + 502, "1"),
        ("SCHEDULE_CHILD", E(7) + 502, E(7) + 5 * MINUTE + 502, "1"),
        *(("PROTECTIVE_ATTEMPT", stop + n * MINUTE + 2, stop + (n + 1) * MINUTE + 2, "0") for n in range(5)),
        ("PROTECTIVE_ATTEMPT", stop + 5 * MINUTE + 2, E(7) + 3 * HOUR + 2, "1"),
        ("DECISION_INTENT", E(9) + 10, E(9) + 502, "1"),
    ]
    assert [(item.covered_class, item.time_ns, item.phase) for item in history.completions] == [
        ("U3", E(7) + 3 * HOUR + 2, "FILL")  # the tenth order's end; nothing before it was complete
    ]
    assert (history.synthetic_source_used, history.real_source_qualified, history.entry_authorized) == (
        True,
        False,
        False,
    )


def test_an_order_pending_at_a_seal_stays_unknown_there_and_resolves_only_later() -> None:
    """Its identity survives the seal; its end is a fact of the next day and leaves the sealed prefix as it was."""

    days = own.sealed_days(overnight(), 10)
    sealed, later = history_of(days[5]), history_of(days[6])
    pending, ended = sealed.orders[1], later.orders[1]
    assert (pending.submission_id, pending.submission_sequence) == (ended.submission_id, 1)
    assert (pending.ended_at_ns, pending.fill_fraction, pending.known_from_ns) == (None, None, None)
    assert (ended.ended_at_ns, ended.fill_fraction) == (E(6) + MINUTE + 2, "1")
    assert (
        governed_paper_own_history_prefix_digest(later, before_ns=E(6)) == days[5].seal.own_history_prefix_digest_close
    )
    # the midnight between them reads an unknown order: no fill-rate reading, no exception and no envelope for day 6
    midnights = {item.time_ns: item for item in later.rebalances}
    unresolved = midnights[E(6)].check(Name.FILL_RATE_20)
    assert (unresolved.status, unresolved.reason) == (Decided.BLOCKED, "an_unresolved_or_unproven_order_in_the_window")
    assert midnights[E(5)].check(Name.FILL_RATE_20).status is Decided.INSUFFICIENT
    assert envelopes(days[6].seal.schedule) == [(5, 0, "2/25")]
    assert envelopes(days[9].seal.schedule) == [(day, 0, "2/25") for day in (5, 7, 8, 9)]


def test_one_more_unusable_book_refuses_the_same_entry_under_the_same_active_record() -> None:
    """Six rejections instead of five: 4/10 is below 1/2, 14/20 is the best the last 20 could reach, and neither is excepted."""

    enters, refused = replay(overnight()), replay(overnight(6))
    assert statuses(decisions(enters)[9]) == (OPEN, OPEN, OPEN, PASS, OPEN, OPEN, OPEN)
    decision = decisions(refused)[9]
    assert (decision.entry_permitted, decision.first_failure_check_id) == (False, "NT-X02")  # type: ignore[attr-defined]
    assert statuses(decision) == (OPEN, OPEN, OPEN, FAIL, FAIL, FAIL, FAIL)
    assert est.check_of(decision, "NT-X02").observed == "0.400000000000000000..0.400000000000000000"
    found = reasons(decision)
    assert (found["FB-ACTIVATION"], found["ENVELOPE-FIT"]) == (
        "refused_under_every_completion",
        "non_member_with_a_positive_usage",
    )
    reading = refused.entry_safety.incubation_evidence.readings[-1]
    assert (reading.state.value, reading.attempts_before) == ("ACTIVE", 2)
    assert envelopes(refused.schedule)[-2:] == [(8, 0, "0"), (9, 0, "0")]  # proven ineligible, not unknown
    assert refused.schedule.incubation_decision_sequences == (2, 3)  # a refused entry is no attempt and no order
    assert [item.order_kind for item in refused.entry_safety.own_history_evidence.orders].count("DECISION_INTENT") == 2


def test_a_drawdown_breach_disables_the_edge_before_any_health_score_exists() -> None:
    """A mark of 1,100 against half a unit costs over 5% of the peak: DISABLED from its own instant on, record or not."""

    found = replay(overnight(0, spike=1_100))
    history, decision = found.entry_safety.own_history_evidence, decisions(found)[9]
    at = E(7) + 2 * HOUR + 2
    assert [(item.time_ns, item.phase, item.state.value, item.cause) for item in history.transitions] == [
        (at, "FUNDING", "DISABLED", "drawdown_at_or_above_the_family_limit")
    ]
    assert est.check_of(decision, "NT-E02").status is FAIL and est.check_of(decision, "NT-E01").status is not PASS
    assert decision.entry_permitted is False  # type: ignore[attr-defined]
    assert envelopes(found.schedule)[-3:] == [(7, at - E(7), "0"), (8, 0, "0"), (9, 0, "0")]
    assert found.entry_safety.incubation_evidence.readings[-1].state.value == "ACTIVE"


# --- what a seal binds ----------------------------------------------------------------------------------------------------------------


def test_a_forged_own_history_fact_never_verifies_even_resealed() -> None:
    """A seal agrees with itself and still proves nothing its inputs do not; its envelopes are no free statement either."""

    item = own.sealed_days(overnight(), 10)[9]
    seal, schedule = item.seal, item.seal.schedule
    changes: list[dict[str, object]] = [
        {name: ZERO} for name in V16_FIELDS if name.endswith(("_digest", "_open", "_close"))
    ]
    changes += [
        {"own_history_revocation_digests": (ZERO,)},
        {"own_history_release_digests": (ZERO,)},
        {"own_history_capture_segment_count": seal.own_history_capture_segment_count + 1},
    ]
    assert len(changes) == len(V16_FIELDS)
    first, *rest = schedule.exposure_envelopes
    for stated in (
        (),
        (first, *rest[:-1]),  # without the one of this day
        (replace(first, max_exposure_fraction="2/5"), *rest),  # the weight of a member for an incubation member
        (replace(first, max_exposure_fraction="1/5"), *rest),  # the halved limit of one
        (replace(first, max_exposure_fraction="1/25"), *rest),  # and W_INC halved, which no alert does
        (
            first,
            HistoricalExecutionExposureEnvelope(E(6), E(7), "2/25"),
            *rest,
        ),  # one for the midnight that proved none
    ):
        forged = replace(schedule, exposure_envelopes=stated)
        changes.append({"schedule": forged, "schedule_digest": historical_execution_admission_schedule_digest(forged)})
    found = verified(item)
    assert (found.intact, found.reason_codes) == (True, ())
    with life.one_rebuild():
        for change in changes:
            assert verified(replace(item, seal=gpe.reseal_seal(seal, **change))).intact is False, change
        assert verified(item).intact is True


def test_the_next_day_refuses_a_rewritten_history_and_a_rewritten_or_backfilled_source() -> None:
    """X1 from the previous seal alone: day 6 is rebuilt from the genesis and has to start from what day 5 closed with."""

    story, days = overnight(), own.sealed_days(overnight(), 10)
    given = own.own_source(story, 6)
    stated = tuple((item.series, item.start_ns, item.end_ns, item.known_from_ns) for item in given.capture.segments)
    late = (GovernedPaperOwnHistorySeries.MARK, E(-4), E(-3), E(6) - 1)  # stated just before the day, sealed by none
    records = own.records_of(story)
    backfilled = replace(given, capture=worlds.capture_of(records, given.qualification, (*stated, late)))
    another = own.own_source(replace(story, tips=story.tips[1:]), 6)  # one book of day 5 was never captured
    rewritten = "own_history_source_rewritten"
    for change, source, reason in (
        ({"own_history_prefix_digest_close": ZERO}, given, "own_history_prefix_rewritten"),
        ({"allocation_prefix_digest_close": ZERO}, given, "allocation_prefix_rewritten"),
        ({"own_history_qualification_digest": ZERO}, given, rewritten),
        ({"own_history_capture_digest": ZERO}, given, rewritten),
        ({"own_history_revocation_digests": (ZERO,)}, given, rewritten),
        ({"own_history_release_digests": (ZERO,)}, given, rewritten),
        ({}, another, rewritten),
        ({}, backfilled, "own_history_source_backfilled_before_the_day"),
        ({}, replace(given, capture=replace(given.capture, capture_digest=ZERO)), "own_history_inputs_not_authentic"),
    ):
        inputs = GovernedPaperDayOwnHistoryInputs(source)
        with own.tables(), gpe.refused(reason):
            own.sealed_day((*days[:5], *life.after(days[5], **change)), story, own_history=inputs)


def test_a_rate_published_hours_after_its_settlement_crosses_no_seal_early() -> None:
    """The position of day 5 is open at the midnight of day 7. That settlement is booked there, in what day 7 opens with, and
    its final rate is published six hours into the day. Days 5 to 8 are sealed one on the other: each prefix is the one the
    day before closed with, and none holds the amount before it was visible."""

    story = Story(
        days=9,
        carries=(5,),
        tips=(Tip(E(5) + 500), Tip(E(8) + HOUR)),
        delayed=((7, 6 * HOUR),),
    )
    days = own.sealed_days(overnight(), 10)[:5]  # the archives of the first five days are the same
    with own.tables():
        for _ in range(5, 9):
            days = (*days, own.sealed_day(days, story))
    assert [item.seal.status for item in days] == [gpe.SEALED] * 9
    for before, after in zip(days[4:-1], days[5:], strict=True):
        for name in ("own_history", "allocation"):
            closed = getattr(before.seal, f"{name}_prefix_digest_close")
            assert getattr(after.seal, f"{name}_prefix_digest_open") == closed
    before_it = history_of(days[6])
    assert before_it.settlements == ()  # it takes effect with the day that E(7) opens
    for item in days[7:]:
        history = history_of(item)
        (settled,) = history.settlements
        assert (settled.liability_ns, settled.published_ns) == (E(7), E(7) + 6 * HOUR)
        opening = history.days[7]
        assert (opening.opening_nav_visible_from_ns, opening.known_from_ns) == (E(7) + 6 * HOUR,) * 2
        assert (reading_at(history, E(7)), reading_at(history, E(7) + 6 * HOUR)) == (
            "MISSING_OR_UNPROVEN_HISTORY",
            "DEFINED",
        )
    found = verified(days[8])
    assert (found.intact, found.reason_codes) == (True, ())
    # a rate that is not published by the end of the day after its settlement leaves that day without a seal
    held = replace(story, delayed=((7, DAY + HOUR),))
    with own.tables():
        blocked = own.sealed_day(days[:7], held)
    assert blocked.seal.status is GovernedPaperDaySealStatus.BLOCKED
    assert (blocked.seal.own_history_prefix_digest_close, blocked.seal.own_history_evidence_digest) == ("", "")


def reading_at(history: GovernedPaperOwnHistoryEvidence, at: int) -> str:
    """The category of the drawdown at the evaluation of that instant."""

    found = [item for item in (*history.rebalances, *history.readings) if item.time_ns == at]
    return found[-1].quantity("drawdown").category.value


def test_a_lineage_reads_its_own_history_from_day_0_or_never() -> None:
    day1 = own.sealed_days(overnight(), 10)[1]
    given = GovernedPaperDayOwnHistoryInputs(own.own_source(overnight(), 1))
    malformed = "protection_inputs_malformed:own_history"
    for item, inputs, reason in (
        (day1, None, "own_history_lineage_switched"),
        (life.flat_days(2)[1], given, "own_history_lineage_switched"),
        (ilt.incubation_days(1)[0], given, "own_history_needs_the_protective_lifecycle_lineage"),
        (day1, given.source, malformed),
        (day1, replace(given, earlier_receipts=[]), malformed),
    ):
        with own.tables(), gpe.refused(reason):
            build_governed_paper_day_seal(kst.switched(item, own_history=inputs))


def test_in_production_the_first_day_of_an_own_history_lineage_is_blocked() -> None:
    """The protective position methods await their human approval and no own-history source is admitted: nothing runs, and
    the seal that says so carries no own-history fact."""

    world = life.lifecycle_world()[0]
    inputs = prot.authority_inputs(
        world, authority_id="gpe-protective-lifecycle", position_management_policy=life.v3_policy()
    )
    with rlt.tables(), ilt.incubation_table():  # the synthetic genesis itself; none of ``own.tables``
        seal_inputs = life.lifecycle_inputs(
            (),
            authority=build_governed_paper_protective_authority(inputs),
            authority_inputs=inputs,
            sizing=GovernedPaperSizingContext(ctr_source=None),
            protective_lifecycle=life.lifecycle_of(None),
            own_history=GovernedPaperDayOwnHistoryInputs(GovernedPaperOwnHistoryContext()),
        )[2]
        seal = build_governed_paper_day_seal(seal_inputs)
        assert verify_governed_paper_day_seal(seal, seal_inputs).intact is True
    assert (seal.schema_version, seal.schedule.schema_version) == (V16_SEAL, V12_SCHEDULE)
    assert (seal.status, seal.reason_codes) == (
        GovernedPaperExecutionStatus.BLOCKED,
        (gpe.code("protective_authority_not_authorized"),),
    )
    assert (seal.schedule.exposure_envelopes, seal.episodes, seal.entry_safety_decisions) == ((), (), ())
    assert {name: getattr(seal, name) for name in V16_FIELDS if getattr(seal, name)} == {}


def test_the_lineage_evidence_is_v16_and_re_proves_every_day() -> None:
    days, world = own.sealed_days(overnight(), 10), life.lifecycle_world()[0]
    with own.tables():
        inputs = gpe.evidence_inputs(days, world=world)
        evidence = build_governed_paper_execution_evidence(inputs)
        found = verify_governed_paper_execution_evidence(evidence, inputs)
    assert (evidence.schema_version, evidence.status) == (
        "governed-paper-execution-evidence.v16",
        GovernedPaperExecutionStatus.READY,
    )
    assert (found.intact, found.reason_codes) == (True, ())
    forged = (*days[:9], *life.after(days[9], own_history_evidence_digest=ZERO))
    with own.tables(), gpe.refused("seal_not_authentic:9"):
        build_governed_paper_execution_evidence(gpe.evidence_inputs(forged, world=world))
    # the same facts where no own-history source is admitted: the very first day proves something else (its inputs are an
    # equal but separate object, because the accepted harness remembers one verdict per pair of objects)
    fresh = replace(days[0], seal_inputs=replace(days[0].seal_inputs))
    with own.tables(admitted=False), gpe.refused("seal_not_authentic:0"):
        build_governed_paper_execution_evidence(gpe.evidence_inputs((fresh, *days[1:]), world=world))


def test_no_earlier_seal_or_evaluation_carries_an_own_history_fact() -> None:
    flat = life.flat_days(2)[1]
    assert set(V16_FIELDS).isdisjoint(governed_paper_day_seal_to_dict(flat.seal))
    assert set(V16_FIELDS) <= set(governed_paper_day_seal_to_dict(own.sealed_days(overnight(), 10)[1].seal))
    for name in V16_FIELDS:
        value = 1 if name.endswith("_count") else (ZERO,) if name.endswith("_digests") else ZERO
        with pytest.raises(ValueError, match=f"legacy_schema_carries_an_extension_field:{name}$"):
            gpe.reseal_seal(flat.seal, **{name: value})
    legacy, mine = life.evaluated(flat), own_gate(own.sealed_days(overnight(), 10)[1])
    assert "own_history_evidence" not in gate.governed_paper_entry_safety_evidence_to_dict(legacy)
    assert "own_history_evidence" in gate.governed_paper_entry_safety_evidence_to_dict(mine)
    for evaluation, carried in ((legacy, False), (mine, True)):  # and neither does the incubation evidence inside it
        inner = gate.governed_paper_entry_safety_evidence_to_dict(evaluation)["incubation_evidence"]
        assert inner == governed_paper_incubation_evidence_to_dict(evaluation.incubation_evidence)
        assert ("own_history_evidence_digest" in inner["authority"]) is carried  # type: ignore[index]
    with pytest.raises(ValueError, match="legacy_rule_set_carries_an_own_history_evidence$"):
        gate.governed_paper_entry_safety_evidence_to_dict(
            replace(legacy, own_history_evidence=mine.own_history_evidence)
        )


# --- what each table and each covered class decides -------------------------------------------------------------------------------------


ONE_ENTRY = Story(days=6, carries=(5,), tips=(Tip(E(5) + 500),))


def without(name: str) -> tuple[str, ...]:
    return tuple(item for item in own.CLASSES if item != name)


@pytest.mark.parametrize(
    ("options", "covered", "first", "expected"),
    [
        ({}, own.CLASSES, "", (OPEN,) * 7),
        ({"admitted": False}, own.CLASSES, "NT-E01", (MISSING,) * 7),
        ({"health": False}, own.CLASSES, "FB-ACTIVATION", (*(OPEN,) * 4, *(MISSING,) * 3)),
        ({"entries": False}, own.CLASSES, "NT-D01", (*(OPEN,) * 6, FAIL)),
        ({"market": True}, own.CLASSES, "FB-ACTIVATION", (*(OPEN,) * 4, *(MISSING,) * 3)),
        ({}, without("U1"), "NT-E01", (MISSING, MISSING, MISSING, OPEN, OPEN, MISSING, MISSING)),
        ({}, without("U2"), "SCALE-1", (*(OPEN,) * 6, MISSING)),
        ({}, without("U3"), "NT-X02", (OPEN, OPEN, OPEN, MISSING, OPEN, OPEN, OPEN)),
        ({}, without("U4"), "FB-ACTIVATION", (*(OPEN,) * 4, *(MISSING,) * 3)),
        ({}, without("U5"), "SCALE-1", (*(OPEN,) * 6, MISSING)),
        ({}, (), "NT-E01", (MISSING,) * 7),
    ],
    ids=[
        "all",
        "production_source_table",
        "production_exchange_health",
        "production_entry_rules",
        "real_market_state_without_books",
        "no_u1",
        "no_u2",
        "no_u3",
        "no_u4",
        "no_u5",
        "no_record",
    ],
)
def test_an_entry_needs_every_table_and_every_covered_class(
    options: dict[str, bool], covered: tuple[str, ...], first: str, expected: tuple[S, ...]
) -> None:
    """The one entry of day 5, with exactly one thing taken away. A refused entry is in no population."""

    with own.tables(**options):
        found = own.settled(ONE_ENTRY, incubation=own.incubation_record(covered) if covered else ilt.EMPTY)
    (decision,) = found.entry_safety.decisions
    assert (statuses(decision), decision.first_failure_check_id) == (expected, first)
    assert decision.entry_permitted is (first == "")
    submitted = found.entry_safety.own_history_evidence.orders
    assert (len(submitted), found.schedule.incubation_decision_sequences) == ((1, (2,)) if first == "" else (0, ()))


def test_the_market_state_leg_is_read_from_the_lineages_own_books() -> None:
    """A day of deep books before the entry proves the four columns nothing states here."""

    found = replay(replace(ONE_ENTRY, sampled=(4,)), market=True).entry_safety
    (decision,) = found.decisions
    assert (statuses(decision), decision.entry_permitted) == ((OPEN,) * 7, True)

    def columns(at: int) -> list[str]:
        entry = governed_paper_regime_state_at(found.regime_evidence, at)
        return [entry.volatility, entry.liquidity, entry.spread]

    # the leg of an instant is the evaluation in force there, on both sides of every change
    known = [item.knowledge_time_ns for item in found.regime_evidence.evaluations]
    changes = [at for at in known if at > E(0) and columns(at - 1) != columns(at)]
    instants = tuple(item for at in changes for item in (at - 1, at))
    legs = governed_paper_regime_activation_legs(found.regime_evidence, instants)
    assert [leg.observed.split("/")[:3] for _, leg in legs] == [columns(at) for at in instants] != []


# --- an EF-8 disable --------------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("offset", [10, 300], ids=["before_the_submission", "before_the_fill"])
def test_an_ef8_disable_keeps_an_entry_out_or_ends_its_order_and_moves_no_own_state(offset: int) -> None:
    """At the decision's own nanosecond nothing is submitted; 290 ns later the submitted order is refused and counts as 0."""

    story, days = overnight(), own.sealed_days(overnight(), 10)[:5]
    at = E(5) + offset
    kill = ef8t.disable(ef8t.genesis(), effective_at_ns=at, decision_id=f"ef8-disable-own-history-{offset}")
    with own.tables():
        item = own.sealed_day(days, story, (kill,))
    (decision,) = item.seal.entry_safety_decisions
    history = history_of(item)
    attempts = item.seal.schedule.incubation_decision_sequences
    if offset == 10:
        assert (decision.entry_permitted, decision.first_failure_check_id) == (False, "NT-E02")
        assert est.check_of(decision, "NT-E02").observed == "EF8_DISABLED_OR_QUARANTINE"
        assert (history.orders, attempts) == ((), ())
    else:
        assert (decision.entry_permitted, attempts) == (True, (2,))
        assert orders(history) == [("DECISION_INTENT", E(5) + 10, E(5) + 502, "0")]
    assert (item.seal.close_position_quantity, history.lifecycle_refused_from_ns) == (gpe.d(0), at)
    assert history.transitions == ()  # EF-8 is no event of the own state machine
    source = own.own_source(story, 6)
    with own.tables():
        later = own.sealed_day(
            (*days, item), story, (kill,), own_history=GovernedPaperDayOwnHistoryInputs(source, (kill,))
        )
        assert (later.seal.schema_version, later.seal.status) == (V16_SEAL, gpe.SEALED)
        with gpe.refused("own_history_receipts_do_not_reach_the_closing_head"):
            own.sealed_day((*days, item), story, (kill,), own_history=GovernedPaperDayOwnHistoryInputs(source))


# --- the whole life of a lineage ------------------------------------------------------------------------------------------------------------


WHOLE = trips(
    (7, 9, 11, 15, 17, 19, 31, 37, 43, 49, 55, 61, 73, 79),
    (5, 13, 21, 67, 85, 91, 93),
    idle=(25,),
    days=94,
    protected_until=96,
)


def test_a_lineage_lives_from_its_first_exceptions_through_graduation_to_its_own_decay() -> None:
    """94 days of one replay: admitted on exceptions, refused while its membership is unknown, a member at 0.40, graduated
    once its 90th day is known, admitted on nothing but its own proven history, then refused by it."""

    found = replay(WHOLE)
    entries, history = decisions(found), found.entry_safety.own_history_evidence
    assert [day for day, item in entries.items() if not item.entry_permitted] == [25, 93]  # type: ignore[attr-defined]
    assert [(item.covered_class, item.time_ns, item.phase) for item in history.completions] == [
        ("U1", E(30), "UTC_DAY_BOUNDARY"),
        ("U2", E(90), "UTC_DAY_BOUNDARY"),
        ("U3", E(13) + 502, "FILL"),  # 2, 3, 2, 2 and this entry: the tenth order; a losing trade halves the next one
        ("U4", E(21) + 2 * HOUR + SECOND + 2, "FILL"),  # 2, 3, 2, 2 and 2 more: the twentieth
    ]
    assert envelopes(found.schedule) == [
        *((day, 0, "2/25") for day in range(5, 22)),  # an incubation member while both of its readings are open
        (30, 1, "1/5"),  # one leg alone open left the membership unknown for eight midnights; now it is proven
        *((day, 0, "1/5") for day in range(31, 91)),  # the weight is 2/5, and nothing excludes a DECAY_ALERT yet
        *((90, 1, "2/5"), (91, 0, "2/5"), (92, 0, "2/5")),  # the 90th day excludes it
        *((92, 1, "1/5"), (93, 0, "1/5")),  # and the 92nd proves it, between two rebalances
    ]
    assert decays(found) == [(0, 0, "INSUFFICIENT"), (90, 1, "PASS"), (92, 1, "FAIL")]
    timeline = found.entry_safety.sizing_evidence.allocation_timeline
    members = [item for item in timeline.segments if item.limit in ("1/5", "2/5")]
    assert {item.weight for item in members} == {"2/5"} and {item.start_ns for item in members} >= {
        E(90) + 1,
        E(92) + 1,
    }
    results = [item.result for item in timeline.rebalances if item.result.member_count]
    assert {(item.weights[0].weight, item.residual) for item in results} == {("2/5", "3/5")}  # whatever the alert says
    sized = {(item.decision_time_ns - E(0)) // DAY: item for item in found.entry_safety.sizing_evidence.readings}
    assert [(day, sized[day].weight, sized[day].exposure_limit) for day in (21, 25, 31, 91, 93)] == [
        (21, None, "2/25"),
        (25, None, None),
        (31, "2/5", "1/5"),
        (91, "2/5", "2/5"),
        (93, "2/5", "1/5"),
    ]
    assert statuses(entries[13]) == (OPEN,) * 7
    assert statuses(entries[21]) == (OPEN, OPEN, OPEN, PASS, OPEN, OPEN, OPEN)
    assert statuses(entries[25]) == (OPEN, OPEN, OPEN, PASS, PASS, MISSING, MISSING)
    assert reasons(entries[25])["ENVELOPE-FIT"] == "eligibility_unknown_and_usage_within_0_40_of_nav"
    assert (
        statuses(entries[31]) == statuses(entries[85]) == (*(PASS,) * 6, OPEN)
    )  # only the 90-day Sharpe is still open
    assert statuses(entries[91]) == (PASS,) * 7
    assert statuses(entries[93]) == (*(PASS,) * 6, FAIL)
    assert reasons(entries[93])["SCALE-1"] == "decay_alert_de_weight_reduces_the_allocation"
    record = {(item.decision_time_ns - E(0)) // DAY: item for item in found.entry_safety.incubation_evidence.readings}
    assert [(record[day].state.value, record[day].attempts_before) for day in (31, 85, 91, 93)] == [
        ("ACTIVE", 9),
        ("ACTIVE", 18),
        ("GRADUATED", 19),  # the entry of day 91 spent no attempt: nothing was excepted for it
        ("GRADUATED", 19),
    ]
    assert len(found.schedule.incubation_decision_sequences) == 19  # and 45 submitted orders are another population
    assert (len(history.orders), {item.fill_fraction for item in history.orders}) == (45, {"1"})


def _ratio(returns: list[Fraction]) -> Decimal:
    """The annualized Sharpe ratio of whole-day returns, by its definition."""

    mean = sum(returns, F(0)) / len(returns)
    spread = sum(((item - mean) ** 2 for item in returns), F(0)) / (len(returns) - 1)
    value = mean * mean * 365 / spread
    with localcontext() as precise:
        precise.prec = 60
        root = (Decimal(value.numerator) / Decimal(value.denominator)).sqrt()
    return root if mean > 0 else -root


def test_the_decay_that_refuses_day_93_is_the_ledgers_own_arithmetic() -> None:
    """Recomputed from the sealed valuation ledger alone: 30 days earn below half of what 90 days did, and on day 91 not yet."""

    found = replay(WHOLE)
    equity = {
        (item.time_ns - E(0)) // DAY: F(item.equity)
        for item in found.outcome.valuations
        if item.valuation_kind.value == "UTC_DAY_BOUNDARY"
    }
    equity[0] = F(own.genesis_authority().economics_policy.initial_equity)
    returns = [equity[day + 1] / equity[day] - 1 for day in range(93)]
    history = found.entry_safety.own_history_evidence
    for day, decays in ((91, False), (93, True)):
        (reading,) = [item for item in history.readings if item.time_ns == E(day) + 10]
        month, quarter = _ratio(returns[day - 30 : day]), _ratio(returns[day - 90 : day])
        for name, value in (("sharpe_30d", month), ("sharpe_90d", quarter)):
            stated = reading.quantity(name)
            assert abs(Decimal(stated.lower) - value) < Decimal(10) ** -9, (day, name)  # rendered valuations
        assert (month < quarter / 2) is decays
        assert reading.check(Name.NO_DECAY_ALERT).status is (Decided.FAIL if decays else Decided.PASS)


def test_a_shorter_replay_is_the_exact_prefix_of_the_whole_life() -> None:
    """X1 in one step instead of day by day: every ledger up to day 34, the first member entry included, stays as it was."""

    short, whole = replay(replace(WHOLE, days=34)), replay(WHOLE)
    cut = E(34)
    for left, right, digest, options in (
        ("own_history_evidence", None, governed_paper_own_history_prefix_digest, {}),
        ("sizing_evidence", "allocation_timeline", governed_paper_allocation_timeline_prefix_digest, {}),
        ("incubation_evidence", None, governed_paper_incubation_prefix_digest, {"run_independent": True}),
        ("protective_lifecycle_evidence", None, governed_paper_protective_lifecycle_prefix_digest, {}),
    ):
        pair = [getattr(item.entry_safety, left) for item in (short, whole)]
        pair = pair if right is None else [getattr(item, right) for item in pair]
        assert digest(pair[0], before_ns=cut, **options) == digest(pair[1], before_ns=cut, **options), left
    count = len(short.schedule.exposure_envelopes)
    assert whole.schedule.exposure_envelopes[:count] == short.schedule.exposure_envelopes
    early, late = decisions(short), decisions(whole)
    assert [statuses(item) for item in early.values()] == [statuses(late[day]) for day in early]
    orders_of = [item.entry_safety.own_history_evidence.orders for item in (short, whole)]
    pairs = list(zip(*orders_of))
    assert len(pairs) == 23 and all(left.submission_id == right.submission_id for left, right in pairs)
    assert not any(left.order_id == right.order_id for left, right in pairs)  # the engine's ids name the longer run


# --- the limit of a member under an open or a proven alert -----------------------------------------------------------------------------------


YOUNG = trips((7, 9, 11, 15, 17, 19), (5, 13, 21), idle=(25, 31), days=33)
GROWN = (
    trips(  # the win of day 61 leaves the 30 days with day 91, and what stays of them is a DECAY_ALERT from day 92 on
        (7, 9, 11, 15, 17, 19, 31, 37, 43, 49, 55, 61, 73, 79),
        (5, 13, 21, 67, 85, 89),
        idle=(25, 91),
        days=93,
        protected_until=96,
    )
)


def meeting(base: own.Story, mark: int, at: int, *, price: int = 1_990) -> own.Story:
    """The entry order of the last decision of ``base`` meets its only book at ``at``, where a unit costs ``price`` and is
    valued at ``mark``. The day of its decision reserves 2,000 a unit: just inside a fifth of the NAV, which is a little over
    10,000."""

    marks = tuple(sorted((*base.marks, (at - 400, F(mark)))))
    return replace(base, marks=marks, tips=(*base.tips, Tip(at, F(price))), reserved=(max(base.carries), F(2_000)))


def last_entry(found: object) -> tuple:
    """What became of the last order a decision submitted."""

    orders = found.entry_safety.own_history_evidence.orders  # type: ignore[attr-defined]
    order = [item for item in orders if item.order_kind == "DECISION_INTENT"][-1]
    return order.order_kind, order.fill_fraction, order.reason


EXCEEDED = ("DECISION_INTENT", "0", "governed_paper_exposure_envelope_exceeded_at_fill")
NOT_INCUBATED = ("DECISION_INTENT", "0", "governed_paper_incubation_envelope_exceeded_at_fill")
FILLED = ("DECISION_INTENT", "1", "filled")


def test_an_order_that_meets_the_halved_limit_is_refused_at_its_fill() -> None:
    """The decision of day 31 is admitted just inside 1/5 of the NAV under a weight of 2/5. When its order meets a book, the
    mark takes the unit to 20.5 percent: inside the weight and above the limit, because no 90 days exclude a DECAY_ALERT yet.
    At 19.8 percent the limit lets it pass. The entry rests on an exception for those 90 days, so the bound of the incubation
    record, 2/25, still refuses it there, and at 7.9 percent it fills."""

    refused, passed, filled = (
        replay(meeting(YOUNG, mark, E(31) + 500, price=price))
        for mark, price in ((2_050, 1_990), (1_980, 1_990), (790, 795))
    )
    for found, last in ((refused, EXCEEDED), (passed, NOT_INCUBATED), (filled, FILLED)):
        entry = decisions(found)[31]
        assert (entry.entry_permitted, statuses(entry)[5]) == (True, PASS)
        assert [item for item in envelopes(found.schedule) if item[0] == 31] == [(31, 0, "1/5")]
        assert last_entry(found) == last
    orders = [found.entry_safety.own_history_evidence.orders for found in (refused, passed)]
    assert orders[0][-1].submission_id == orders[1][-1].submission_id  # a refused one stays a submitted order


def test_the_same_order_fills_once_90_days_exclude_the_alert() -> None:
    """The order that 1/5 refuses on day 31 meets the same book, at the same mark, on day 91: the limit is the weight."""

    found = replay(meeting(GROWN, 2_050, E(91) + 500))
    entry = decisions(found)[91]
    assert (entry.entry_permitted, reasons(entry)["SCALE-1"]) == (True, "a9_prime_every_term_proven")
    assert decays(found)[1] == (90, 1, "PASS")
    assert [item for item in envelopes(found.schedule) if item[0] == 91] == [(91, 0, "2/5")]
    assert last_entry(found) == FILLED


def test_an_order_on_its_way_when_an_alert_is_proven_never_fills() -> None:
    """An order waits five microseconds for a book here. The rate of day 91 is published two before the midnight that proves
    the alert, the entry it brings is admitted without one, and its book comes one after it. That midnight finds the order
    unresolved, so it proves no member and no limit, neither the whole weight nor half of it."""

    late, book = E(92) - 2_000, E(92) + 1_000
    # day 92 has no rate of its own: naming it only samples the cancel-to-trade records around that midnight
    story = replace(meeting(GROWN, 2_050, book), carries=(*GROWN.carries, 92), delayed=((91, late - E(91)),))
    story = replace(story, marks=tuple(sorted((*story.marks, (late - SECOND, F(40))))))
    found = replay(story)
    assert decisions(found)[91].entry_permitted is True
    assert decays(found)[-1] == (92, 1, "FAIL")
    assert last_entry(found) == ("DECISION_INTENT", "0", "governed_paper_exposure_envelope_unproven_at_fill")


def test_a_schedule_that_gives_a_member_its_whole_weight_under_an_open_alert_is_not_its_own() -> None:
    """The envelopes are derived. Were they the weights, the order above the limit would pass them and meet only the bound of
    the incubation record, and the evaluation of that very schedule would still imply the halved limit: the two can never
    meet, so no seal can carry it."""

    story = meeting(YOUNG, 2_050, E(31) + 500)
    derive, genuine = seal_module._derived_envelopes, replay(story)  # noqa: SLF001

    def weights(found: GovernedPaperEntrySafetyEvidence) -> tuple:
        return tuple(
            replace(item, max_exposure_fraction="2/5") if item.max_exposure_fraction == "1/5" else item
            for item in derive(found)
        )

    with pytest.MonkeyPatch.context() as patch, own.tables():
        patch.setattr(seal_module, "_derived_envelopes", weights)
        forged = own.settled(story)
    assert last_entry(forged) == NOT_INCUBATED and last_entry(genuine) == EXCEEDED
    assert [item[2] for item in envelopes(forged.schedule) if item[0] == 31] == ["2/5"]
    assert derive(forged.entry_safety) == genuine.schedule.exposure_envelopes != forged.schedule.exposure_envelopes


def test_the_same_inputs_give_the_same_evidence() -> None:
    with own.tables():
        again = own.settled(overnight())
    first = replay(overnight())
    assert (again.entry_safety.evidence_digest, again.schedule, again.outcome) == (
        first.entry_safety.evidence_digest,
        first.schedule,
        first.outcome,
    )


# --- an edge that fails -----------------------------------------------------------------------------------------------------------------------


def test_a_proven_bad_score_is_refused_on_an_active_record_and_a_proven_reduction_before_any_score() -> None:
    """One trade costs 4 percent of the equity. Its drawdown component alone keeps every possible score below 0.70, so the
    record cannot except SCALE-1; the first complete score is below 0.30 and ends the edge's membership."""

    deep = F(440)
    late = (13, 21, 29, 31, 33)
    story = Story(
        days=34,
        carries=(5, *late),
        marks=((E(5) + 2 * HOUR, deep), (E(5) + 4 * HOUR, F(40))),
        tips=(Tip(E(5) + 500), Tip(E(5) + 2 * HOUR + SECOND, deep), *(Tip(E(day) + 500) for day in late)),
    )
    found = replay(story)
    entries, history = decisions(found), found.entry_safety.own_history_evidence
    assert [day for day, item in entries.items() if item.entry_permitted] == [5]  # type: ignore[attr-defined]
    for day in (13, 21, 29):
        assert statuses(entries[day]) == (*(OPEN,) * 6, FAIL)
        assert reasons(entries[day])["SCALE-1"] == "edge_health_score_below_0_70_reduces_the_allocation"
    assert [(item.time_ns, item.phase, item.state.value, item.cause) for item in history.transitions] == [
        (E(30), "UTC_DAY_BOUNDARY", "DISABLED", "edge_health_below_0_30")
    ]
    for day in (31, 33):
        assert statuses(entries[day]) == (FAIL, FAIL, FAIL, OPEN, OPEN, FAIL, FAIL)
        assert est.check_of(entries[day], "NT-E02").observed == "DISABLED"
    assert found.entry_safety.incubation_evidence.readings[-1].state.value == "ACTIVE"
    assert envelopes(found.schedule)[-5:] == [(30, 0, "2/25"), (30, 1, "0"), *((day, 0, "0") for day in (31, 32, 33))]
    # what refuses decides nothing else: the one submitted trade is the whole population
    assert len(history.orders) == 2 and found.schedule.incubation_decision_sequences == (2,)


TWICE = trips((7, 9, 11, 15, 17, 19, 33, 51), (5, 13, 21), idle=(25, 31, 41, 45), spikes=(21, 33), days=52)
QUARANTINED = E(33) + HOUR + 2  # the second mark of 1,100, twelve days after the first


@functools.cache
def released(stated: bool):  # noqa: ANN201
    """``TWICE`` with a release 14 days after the quarantine. It names the admission the lineage was born from. ``stated`` is
    a labelled synthetic control: the grounds of a release (R-2, R-3) are stated as proven instead of re-proven."""

    line, at = own.lineage(), QUARANTINED + 14 * DAY
    admission = ef8t.admission()
    release = build_governed_paper_edge_health_release(
        release_id="synthetic-release-1",
        genesis_digest=line.genesis_digest,
        edge_id=line.edge_id,
        lifecycle_subject_digest=line.lifecycle_subject_digest,
        quarantine_entry_ns=QUARANTINED,
        revalidation_decision_digest=admission.paper_admission_decision_digest,
        revalidation_known_ns=at - 1,
        release_ns=at,
        approval_kind=worlds.TEST_ONLY,
        approver_reference="test-only",
        approval_time_ns=at,
    )
    source = replace(own.own_source(TWICE, 51), releases=(release,), revalidations=(admission,))
    with own.tables(), pytest.MonkeyPatch.context() as patch:
        if stated:
            patch.setattr(
                history_module, "governed_paper_edge_health_release_grounds", lambda *_, **__: (("synthetic",), "")
            )
        return own.settled(TWICE, own_history=GovernedPaperDayOwnHistoryInputs(source))


def states(found: object) -> list[tuple]:
    history = found.entry_safety.own_history_evidence  # type: ignore[attr-defined]
    return [(item.time_ns, item.phase, item.state.value) for item in history.transitions]


FIRST_DISABLE = [
    (E(21) + HOUR + 2, "FUNDING", "DISABLED"),
    (E(32), "FUNDING", "WARNING"),  # 48 hours after the first complete score, itself nine days after the breach
    (E(32), "UTC_DAY_BOUNDARY", "ACTIVE"),
    (QUARANTINED, "FUNDING", "QUARANTINE"),
]


def test_a_disabled_edge_enters_again_only_after_its_recovery_and_a_second_breach_locks_it() -> None:
    """On day 31 the score is defined, 0.81, and refused: the 48 hours are not over. On day 33 the same score is admitted."""

    found = released(False)
    entries, history = decisions(found), found.entry_safety.own_history_evidence
    assert states(found) == FIRST_DISABLE
    assert [day for day, item in entries.items() if not item.entry_permitted] == [25, 31, 41, 45, 51]  # type: ignore[attr-defined]
    assert statuses(entries[31]) == (PASS, FAIL, PASS, PASS, PASS, FAIL, FAIL)
    assert statuses(entries[33]) == (*(PASS,) * 6, OPEN)
    for day, state in ((25, "DISABLED"), (31, "DISABLED"), (41, "QUARANTINE"), (51, "QUARANTINE")):
        assert est.check_of(entries[day], "NT-E02").observed == state
    # the evidence the lineage was admitted on is no fresh evidence, whatever a release says
    (result,) = history.releases
    assert (result.granted, result.reason) == (False, "revalidation_already_consumed")


def test_a_released_edge_starts_disabled_and_has_to_prove_its_48_hours_again() -> None:
    """The one difference to the refusal above are the stated grounds: no production path supplies them."""

    found, at = released(True), QUARANTINED + 14 * DAY
    entries, history = decisions(found), found.entry_safety.own_history_evidence
    assert [(item.granted, item.reason) for item in history.releases] == [(True, "")]
    assert states(found) == [
        *FIRST_DISABLE,
        (at, "FUNDING", "DISABLED"),
        (at + 2 * DAY, "FUNDING", "WARNING"),
        (E(49) + 2 * HOUR + SECOND + 2, "FUNDING", "ACTIVE"),  # the trade of day 19 leaves the window: the next reading
    ]
    assert statuses(entries[45]) == statuses(decisions(released(False))[45])
    assert (statuses(entries[51]), entries[51].entry_permitted) == ((*(PASS,) * 6, OPEN), True)  # type: ignore[attr-defined]
    # a member again, with the limit of one whose first 90 days are not over
    assert [item[2] for item in envelopes(found.schedule) if item[0] == 49] == ["0", "1/5", "1/5"]


# --- the one schedule that reproduces itself ----------------------------------------------------------------------------------------------------


def test_a_fill_reads_the_envelope_of_its_instant_and_a_refused_order_stays_counted() -> None:
    """Under a schedule without the envelope, or with a smaller one, the same submitted entry is refused at its fill. The
    replay still implies the envelope it was refused without: such a schedule is not its own, so no seal can carry it."""

    item = own.sealed_days(overnight(), 10)[5]
    schedule = item.seal.schedule
    (envelope,) = schedule.exposure_envelopes
    small = replace(envelope, max_exposure_fraction="1/1000")  # one unit near 40 uses 0.4 percent of 10,000
    for stated, code in (
        ((), "governed_paper_exposure_envelope_unproven_at_fill"),
        ((small,), "governed_paper_exposure_envelope_exceeded_at_fill"),
    ):
        found = own_gate(item, replace(schedule, exposure_envelopes=stated))
        (order,) = found.own_history_evidence.orders
        assert (order.fill_fraction, order.outcome, order.reason) == ("0", "REJECTED", code)
        assert found.sizing_evidence.exposure_envelopes == (envelope,)
        assert found.decisions[0].entry_permitted is True


def test_the_fixed_point_settles_the_envelopes_with_the_refusals_or_settles_nothing() -> None:
    """Stated transitions only. An envelope that admits a fill whose loss then refuses the next entry converges; a pair of
    states that answer each other raises."""

    plan, bounds = HistoricalExecutionProtectivePlan(), ((), (), False)

    def settle(following: dict[tuple, tuple]) -> tuple[tuple, int]:
        asked: list[tuple] = []

        def under(refused: tuple, incubation: object, planned: object, envelopes: tuple) -> object:
            asked.append((refused, envelopes))
            refusals, implied = following[(refused, envelopes)]
            return SimpleNamespace(
                refused_decision_sequences=refusals, incubation_evidence=object(), implied_envelopes=implied
            )

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(seal_module, "governed_paper_incubation_schedule_bounds", lambda _: bounds)
            state = seal_module._lifecycle_fixed_point(  # noqa: SLF001
                (1, 2), under, lambda _: plan, lambda found: found.implied_envelopes
            )
        assert len(asked) == len(set(asked))  # no state is ever asked twice
        return state, len(asked)

    causal = {
        ((1, 2), ()): ((2,), ("a",)),
        ((2,), ("a",)): ((), ("a", "b")),
        ((), ("a", "b")): ((2,), ("a", "0")),
        ((2,), ("a", "0")): ((2,), ("a", "0")),
    }
    assert settle(causal) == (((2,), bounds, plan, ("a", "0")), 4)
    circular = {((1, 2), ()): ((1, 2), ("a",)), ((1, 2), ("a",)): ((1, 2), ())}  # only the envelopes move
    with gpe.refused("protective_lifecycle_fixed_point_not_converged"):
        settle(circular)


# --- the public builders ----------------------------------------------------------------------------------------------------------------------


def test_the_gate_takes_only_the_own_history_of_its_own_evaluation() -> None:
    item = own.sealed_days(overnight(), 10)[9]
    schedule, source = item.seal.schedule, item.seal_inputs.protection.own_history.source
    receipts = (gpe.ef8t.genesis(),)
    kill = ef8t.disable(receipts[0], effective_at_ns=E(9) + 10, decision_id="ef8-disable-own-history-10")
    contradicting = own.own_source(replace(overnight(), tips=overnight().tips[1:]), 9)
    from_tomorrow = ilt.static_context(ilt.h200_key(), E(10) + 1, E(10) + 1, covered=own.CLASSES)
    context = GovernedPaperEntrySafetyOwnHistoryContext
    for changes, code in (
        ({"own_history": object()}, "own_history_context_malformed"),
        ({"own_history": context(source, ())}, "own_history_context_malformed"),
        ({"own_history": context(source, list(receipts))}, "own_history_context_malformed"),
        ({"protective_lifecycle": None}, "own_history_without_the_protective_lifecycle_rule_set"),
        ({"own_history": None}, "own_history_schedule_and_rule_set_mismatch"),
        ({"schedule": replace(schedule, schema_version=life.V11)}, "own_history_schedule_and_rule_set_mismatch"),
        ({"own_history": context(contradicting, receipts)}, "own_history_not_derivable"),
        ({"incubation": from_tomorrow}, "incubation_evidence_not_derivable"),
        ({"own_history": context(source, (*receipts, kill))}, "own_history_lifecycle_not_of_the_evaluation"),
    ):
        with pytest.raises(gate.GovernedPaperEntrySafetyError, match=f"^{est.code(code)}$"):
            own_gate(item, **changes)


def sizing_arguments(item: object, evaluate: Callable[[object], object] = own_gate) -> dict[str, object]:
    """What the gate hands the sizing chain for a sealed day."""

    seen: list[dict[str, object]] = []

    def recorded(**given: object) -> object:
        seen.append(given)
        return derive_governed_paper_sizing_evidence(**given)  # type: ignore[arg-type]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(gate, "derive_governed_paper_sizing_evidence", recorded)
        evaluate(item)
    (given,) = seen
    return given


def test_the_sizing_chain_v3_takes_only_the_facts_of_its_own_evaluation() -> None:
    days = own.sealed_days(overnight(), 10)
    given = sizing_arguments(days[9])
    facts, schedule = given["own_history"], given["schedule"]
    with own.tables():
        found = derive_governed_paper_sizing_evidence(**given)  # type: ignore[arg-type]
    assert (found.schema_version, found.rule_id, found.evidence_digest) == (
        "governed-paper-sizing-evidence.v3",
        "governed-paper-sizing-chain.v3",
        days[9].seal.sizing_evidence_digest,
    )

    def declaring(**changes: object) -> dict[str, object]:
        """Another schedule, with an own history that claims to be its own."""

        other = replace(schedule, **changes)
        digest = historical_execution_admission_schedule_digest(other)
        return {
            "schedule": other,
            "own_history": replace(facts, own_history=replace(facts.own_history, schedule_digest=digest)),
        }

    foreign = "sizing_own_history_not_of_the_evaluation"
    malformed = "sizing_own_history_malformed"
    unsettled = replace(facts.incubation, attempt_instants=(E(5) + 10,))
    unbound = replace(facts.incubation, own_history_evidence_digest=ZERO)
    for changes, code in (
        ({"own_history": None}, "sizing_own_history_and_schedule_mismatch"),
        ({"own_history": object()}, malformed),
        ({"own_history": replace(facts, regime=None)}, malformed),
        ({"own_history": replace(facts, own_history=history_of(days[8]))}, foreign),
        ({"own_history": replace(facts, incubation=unbound)}, foreign),
        ({"own_history": replace(facts, incubation=unsettled)}, foreign),
        ({"own_history": replace(facts, regime=replace(facts.regime, dataset_digest=ZERO))}, foreign),
        ({"schedule": replace(schedule, exposure_envelopes=())}, foreign),
        (declaring(incubation_decision_sequences=(2, 3, 99)), "schedule_attempt_without_its_decision"),
        (declaring(depth_caps=()), "schedule_sizing_bounds_not_derived"),
    ):
        with own.tables(), pytest.raises(GovernedPaperSizingError, match=f"^governed_paper_sizing_chain:{code}$"):
            derive_governed_paper_sizing_evidence(**{**given, **changes})  # type: ignore[arg-type]


def test_the_accepted_sizing_rule_still_refuses_exposure_windows_that_are_not_its_own() -> None:
    """Only the replay of an own-history lineage may still be on its way to its windows."""

    flat = life.flat_days(2)[1]
    given = sizing_arguments(flat, life.lifecycle_gate)
    assert given["own_history"] is None
    stated = replace(given["schedule"], exposure_envelopes=())  # its fixture derives one window over the whole horizon
    refusal = "^governed_paper_sizing_chain:schedule_sizing_bounds_not_derived$"
    with life.lifecycle_tables():
        found = derive_governed_paper_sizing_evidence(**given)  # type: ignore[arg-type]
        with pytest.raises(GovernedPaperSizingError, match=refusal):
            derive_governed_paper_sizing_evidence(**{**given, "schedule": stated})  # type: ignore[arg-type]
    assert found.evidence_digest == flat.seal.sizing_evidence_digest


def test_an_exhausted_record_ends_the_membership_at_the_first_rebalance_after_its_last_attempt() -> None:
    """This lineage attempts on days 5, 7 and 9, 10 ns after midnight. The bound of two is SYNTHETIC: at one decision every
    second day no lineage here reaches the approved 21 before its 30th day."""

    given = sizing_arguments(own.sealed_days(overnight(), 10)[9])
    facts = given["own_history"]
    midnights = facts.own_history.rebalances

    def memberships(bound: int, rebalances: tuple) -> list[int]:
        stated = replace(
            facts,
            own_history=replace(facts.own_history, rebalances=rebalances),
            incubation=replace(facts.incubation, attempt_bound=bound),
        )
        with own.tables():
            found = governed_paper_sizing_decided_timeline(
                authority=given["authority"],  # type: ignore[arg-type]
                run=given["run"],  # type: ignore[arg-type]
                schedule=given["schedule"],  # type: ignore[arg-type]
                facts=stated,
            )
        member = GovernedPaperAllocationEligibility.INCUBATION_MEMBER
        return [item.start_ns for item in found.segments if item.eligibility is member]

    assert facts.incubation.attempt_bound == 21
    # at the midnight of day 6 an order still waits for its book
    assert memberships(21, midnights) == [E(5), E(7), E(8), E(9)]
    assert memberships(2, midnights) == [E(5), E(7)]
    # a rebalance at the very instant of the second attempt still comes before it
    at_the_attempt = tuple(
        replace(item, effective_from_ns=E(7) + 10) if item.effective_from_ns == E(8) else item for item in midnights
    )
    assert memberships(2, at_the_attempt) == [E(5), E(7), E(7) + 10]


def test_the_regime_legs_are_those_of_the_decision_and_refuse_a_foreign_instant() -> None:
    """The allocation reads at a midnight exactly what the gate reads there: the price regime of FB-REGIME and the four
    market-state columns, which prove nothing without a day of books."""

    given = sizing_arguments(own.sealed_days(overnight(), 10)[9])
    regime = given["own_history"].regime  # type: ignore[attr-defined]
    instants = tuple(E(day) + 10 for day in (5, 7, 9))
    legs = governed_paper_regime_activation_legs(regime, instants)
    readings = {item.decision_time_ns: item for item in regime.readings}
    for instant, (price_regime, market_state) in zip(instants, legs, strict=True):
        assert (price_regime, market_state) == (
            readings[instant].check("FB-REGIME"),
            readings[instant].check("FB-ACTIVATION"),
        )
        assert market_state.reason.endswith("liquidity_unproven")
    for evidence, asked, code in (
        (object(), instants, "evidence_malformed"),
        (regime, list(instants), "activation_instants_malformed"),
        (regime, (E(0) - 1,), "activation_instants_malformed"),
        (regime, (*instants, regime.horizon_ns), "activation_instants_malformed"),
        (regime, (*instants, True), "activation_instants_malformed"),
    ):
        with pytest.raises(GovernedPaperRegimeError, match=f"^governed_paper_regime_state:{code}$"):
            governed_paper_regime_activation_legs(evidence, asked)  # type: ignore[arg-type]
