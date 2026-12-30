"""Governed paper market volume tests (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1): the HD-04 A1 to A3 readings.

SYNTHETIC TEST VALUES ONLY. Every qualification, licence digest, approver reference, trade and statement here is a
synthetic fixture that exercises structure. No real source is qualified, no provider is asserted, and the TEST-ONLY table is
installed by these tests alone; the PRODUCTION table admits no qualification.
"""

from __future__ import annotations

import ast
import contextlib
import datetime
import inspect
import random
from collections.abc import Iterator, Sequence
from dataclasses import replace
from fractions import Fraction

import pytest

import crypto_core.validation.governed_paper_market_volume as gmv
from crypto_core.validation.governed_paper_market_volume import (
    GOVERNED_PAPER_MARKET_VOLUME_PRODUCTION_APPROVAL_TABLE,
    GOVERNED_PAPER_MARKET_VOLUME_REQUIRED_USE,
    GovernedPaperCompletenessStatement,
    GovernedPaperMarketTrade,
    GovernedPaperMarketVolumeApprovalKind,
    GovernedPaperMarketVolumeApprovalTable,
    GovernedPaperMarketVolumeCapture,
    GovernedPaperMarketVolumeContext,
    GovernedPaperMarketVolumeError,
    GovernedPaperMarketVolumeQualification,
    GovernedPaperMarketVolumeReadings,
    build_governed_paper_market_volume_capture,
    build_governed_paper_market_volume_qualification,
    build_governed_paper_market_volume_revocation,
    governed_paper_market_volume_admission,
    governed_paper_market_volume_canonical_context,
    verify_governed_paper_market_volume_capture,
    verify_governed_paper_market_volume_qualification,
    verify_governed_paper_market_volume_revocation,
)

SECOND = 1_000_000_000
MINUTE = 60 * SECOND
HOUR = 60 * MINUTE
DAY = 24 * HOUR
INS = "SYN-TEST-1"
SEMANTICS = "synthetic-base-units"
SYNTHETIC = GovernedPaperMarketVolumeApprovalKind.TEST_ONLY_SYNTHETIC
HUMAN = GovernedPaperMarketVolumeApprovalKind.HUMAN_GOVERNANCE
TEST_ONLY_TABLE = GovernedPaperMarketVolumeApprovalTable("test_only", SYNTHETIC, ())
EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.UTC)
FIRST = (datetime.datetime(2026, 11, 1, tzinfo=datetime.UTC) - EPOCH).days * DAY  # the window of HP-03
MIDNIGHT = FIRST + 30 * DAY  # 2026-12-01
T0 = MIDNIGHT + 10 * 3_600 * SECOND

Trade = GovernedPaperMarketTrade
Statement = GovernedPaperCompletenessStatement


@contextlib.contextmanager
def volume_table(table: GovernedPaperMarketVolumeApprovalTable) -> Iterator[None]:
    assert gmv._APPROVAL_TABLE is GOVERNED_PAPER_MARKET_VOLUME_PRODUCTION_APPROVAL_TABLE  # noqa: SLF001
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(gmv, "_APPROVAL_TABLE", table)
        yield


@pytest.fixture
def test_only() -> Iterator[None]:
    with volume_table(TEST_ONLY_TABLE):
        yield


def amount(value: Fraction | int | str) -> str:
    whole, rest = divmod(Fraction(value) * 10**18, 10**18)
    return f"{whole}.{int(rest):018d}"


def qualification(**changes: object) -> GovernedPaperMarketVolumeQualification:
    arguments: dict[str, object] = {
        "qualification_id": "synthetic-volume-qualification-1",
        "revision": "r1",
        "provider": "synthetic-provider",
        "dataset_channel": "synthetic-executed-trades",
        "venue": "synthetic-venue",
        "instrument": INS,
        "instrument_specification_digest": "2" * 64,
        "source_version": "v1",
        "native_quantity_unit": "synthetic-contract",
        "engine_quantity_semantics_id": SEMANTICS,
        "native_units_per_engine_unit": "1",
        "every_executed_trade_covered": True,
        "licence_reference": "synthetic-licence-1",
        "licence_digest": "1" * 64,
        "permitted_uses": (GOVERNED_PAPER_MARKET_VOLUME_REQUIRED_USE,),
        "processing_by_this_system_permitted": True,
        "approval_kind": SYNTHETIC,
        "approver_reference": "synthetic-test-fixture",
        "approval_time_ns": 0,
    }
    arguments.update(changes)
    return build_governed_paper_market_volume_qualification(**arguments)  # type: ignore[arg-type]


def statement(start: int, end: int, trades: Sequence[Trade], received: int | None = None) -> Statement:
    """The statement that is true of ``trades`` (each identity once)."""

    inside = {item.trade_id: Fraction(item.quantity) for item in trades if start <= item.execution_time_ns < end}
    total = sum(inside.values(), Fraction(0))
    return Statement(start, end, len(inside), amount(total), end if received is None else received)


def month(volumes: Sequence[int], first: int = FIRST) -> tuple[list[Trade], list[Statement]]:
    """One trade at noon of each day with a volume, and each day's statement one minute after its end."""

    trades = [
        Trade(f"t{index}", at := first + index * DAY + DAY // 2, amount(volume), at)
        for index, volume in enumerate(volumes)
        if volume
    ]
    days = [first + index * DAY for index in range(len(volumes))]
    return trades, [statement(day, day + DAY, trades, day + DAY + MINUTE) for day in days]


def context(
    trades: Sequence[Trade],
    statements: Sequence[Statement],
    *,
    through: int = MIDNIGHT + 3 * DAY,
    source: GovernedPaperMarketVolumeQualification | None = None,
    revoked: Sequence[int] = (),
) -> GovernedPaperMarketVolumeContext:
    source = qualification() if source is None else source
    capture = build_governed_paper_market_volume_capture(
        capture_id="synthetic-volume-capture",
        qualification=source,
        complete_through_receipt_ns=through,
        trades=tuple(sorted(trades, key=lambda item: item.receipt_time_ns)),
        statements=tuple(sorted(statements, key=lambda item: item.receipt_time_ns)),
    )
    revocations = tuple(
        build_governed_paper_market_volume_revocation(
            revocation_id=f"synthetic-revocation-{at}",
            qualification_digest=source.qualification_digest,
            effective_from_ns=at,
            approval_kind=SYNTHETIC,
            approver_reference="synthetic-test-fixture",
        )
        for at in revoked
    )
    return GovernedPaperMarketVolumeContext(source, revocations, capture)


def readings(
    given: GovernedPaperMarketVolumeContext | None, semantics: str = SEMANTICS
) -> GovernedPaperMarketVolumeReadings:
    return GovernedPaperMarketVolumeReadings(given, instrument=INS, quantity_semantics_id=semantics)


VOLUMES = [4_800] * 28 + [9_600, 0]  # a proven day without trades counts (HP-04): the mean stays 4,800


def test_the_frozen_adv_is_the_exact_mean_of_the_thirty_days_before_the_anchors_own_day(test_only: None) -> None:
    # HD-04 A2; R-14
    trades, days = month(VOLUMES)
    reading = readings(context(trades, days)).adv(T0)
    assert reading.available and Fraction(reading.adv) == 4_800  # type: ignore[arg-type]
    assert (reading.first_day_start_ns, reading.last_day_end_ns) == (FIRST, MIDNIGHT)  # 2026-11-01 to 2026-11-30
    assert [Fraction(item) for item in reading.day_quantities] == VOLUMES
    # a sum the mean does not divide stays an exact rational
    trades, days = month([1, *VOLUMES[1:]])
    assert readings(context(trades, days)).adv(T0).adv == str(Fraction(sum(VOLUMES) - 4_800 + 1, 30))
    # ten native units per engine unit: the same trades are a tenth in the engine's unit
    tenth = context(*month(VOLUMES), source=qualification(native_units_per_engine_unit="10"))
    assert Fraction(readings(tenth).adv(T0).adv) == 480  # type: ignore[arg-type]


def variants() -> dict[str, tuple[object, str]]:
    """Each way the anchor's reading stays unproven: a context (or its builder) and the reason."""

    trades, days = month(VOLUMES)
    noon = FIRST + 3 * DAY + DAY // 2
    late = Trade("late", noon, amount(1), T0 - 1)
    changed = Trade("t3", noon, amount(4_801), noon + 1)
    moved = Trade("t0", FIRST - 1, amount(4_800), FIRST + DAY // 2 + 1)
    before = [Trade("older", FIRST - DAY // 2, amount(4_800), FIRST - DAY // 2)]
    older = statement(FIRST - DAY, FIRST, before)
    coverage, contradicted = "interval_without_complete_coverage", "completeness_statement_contradicted"
    return {
        "no source at all": (None, "no_market_volume_source_supplied"),
        "a day without a statement is not a zero day, and an older day replaces nothing": (
            context([*trades, *before], [*days[:28], days[28], older]),
            f"day_29_of_30:{coverage}",
        ),
        "a statement received at the anchor itself is not known before it": (
            context(trades, [*days[:29], replace(days[29], receipt_time_ns=T0)]),
            f"day_29_of_30:{coverage}",
        ),
        "an observed lower bound: one trade of the day never arrived": (
            context([item for item in trades if item.trade_id != "t3"], days),
            f"day_3_of_30:{contradicted}",
        ),
        "a late trade contradicts the day that was final without it": (
            context([*trades, late], days),
            f"day_3_of_30:{contradicted}",
        ),
        "one identity with two contents": (context([*trades, changed], days), "day_3_of_30:trade_identity"),
        "one identity in two days, one of them outside the window": (
            context([*trades, moved], days),
            "day_0_of_30:trade_identity",
        ),
        "thirty proven days without a trade": (context(*month([0] * 30)), "adv_not_positive"),
        "approved only at the anchor": (
            context(trades, days, source=qualification(approval_time_ns=T0)),
            "qualification_not_yet_approved",
        ),
        "revoked at the anchor": (context(trades, days, revoked=[T0]), "qualification_revoked"),
        "a capture that ends before the anchor": (context(trades, days, through=T0 - 2), "capture_not_complete"),
        "a source that omits a class of trades": (
            context(trades, days, source=qualification(every_executed_trade_covered=False)),
            "source_does_not_cover_every_executed_trade",
        ),
        "a source without the right to process it": (
            context(trades, days, source=qualification(processing_by_this_system_permitted=False)),
            "source_rights_do_not_permit_this_use",
        ),
        "a source licensed for another use": (
            context(trades, days, source=qualification(permitted_uses=("another_use",))),
            "source_rights_do_not_permit_this_use",
        ),
        "a conversion for another engine quantity": (
            context(trades, days, source=qualification(engine_quantity_semantics_id="synthetic-quote-notional")),
            "no_unit_conversion_for_the_engine_quantity",
        ),
        "a human record on the test-only table": (
            context(trades, days, source=qualification(approval_kind=HUMAN)),
            "only_test_only_synthetic_qualifications",
        ),
    }


@pytest.mark.parametrize("name", list(variants()))
def test_the_adv_stays_unproven_and_is_never_read_as_a_number(test_only: None, name: str) -> None:
    # WC-43, WC-53, R-15
    given, reason = variants()[name]
    reading = readings(given).adv(T0)  # type: ignore[arg-type]
    assert not reading.available and reading.reason.startswith(reason)
    assert reading.adv is None and reading.day_quantities == ()


def test_the_window_needs_thirty_days_after_the_epoch(test_only: None) -> None:
    # R-15
    trades, days = month([1] * 30, first=0)
    source = readings(context(trades, days, through=40 * DAY))
    assert source.adv(30 * DAY + 2 * MINUTE).adv == "1"
    assert source.adv(30 * DAY - 1).reason == "fewer_than_30_days_before_the_anchor"


def test_later_evidence_never_changes_a_frozen_reading(test_only: None) -> None:
    # WC-40, E-34
    trades, days = month(VOLUMES)
    noon = FIRST + 3 * DAY + DAY // 2
    known = readings(context(trades, days)).adv(T0)
    backfill = [Trade("backfill", noon, amount(7), T0), Trade("t3", noon, amount(1), T0 + MINUTE)]
    corrected = Statement(FIRST + 3 * DAY, FIRST + 4 * DAY, 2, amount(4_807), T0 + MINUTE)
    later = readings(context([*trades, *backfill], [*days, corrected]))
    assert later.adv(T0) == known
    assert not later.adv(T0 + 1).available  # an anchor after the backfill sees the contradiction
    # a revocation ends the source for later anchors only
    assert readings(context(trades, days, revoked=[T0 + 1])).adv(T0) == known


def test_an_exact_redelivery_counts_once_and_the_reading_names_its_evidence(test_only: None) -> None:
    # R-29
    trades, days = month(VOLUMES)
    redelivered = [*trades, replace(trades[5], receipt_time_ns=T0 - 5)]
    once, twice = readings(context(trades, days)).adv(T0), readings(context(redelivered, days)).adv(T0)
    assert once == twice
    # the same total from other trades, and the same trades from another qualification, are other evidence
    first = trades[0]
    split = [
        replace(first, quantity=amount(2_400)),
        replace(first, trade_id="other", quantity=amount(2_400)),
        *trades[1:],
    ]
    other = readings(context(split, [statement(FIRST, FIRST + DAY, split, FIRST + DAY + MINUTE), *days[1:]])).adv(T0)
    assert other.adv == once.adv and other.reading_digest != once.reading_digest
    revision = readings(context(trades, days, source=qualification(instrument_specification_digest="3" * 64)))
    assert revision.adv(T0).adv == once.adv and revision.adv(T0).reading_digest != once.reading_digest


def test_the_adv_steps_are_exactly_the_readings_of_every_anchor(test_only: None) -> None:
    # HD-04 A2; WC-40
    trades, days = month([*VOLUMES, 9_600, 4_800])
    noon = MIDNIGHT + DAY // 2
    late = Trade("late", noon, amount(3), MIDNIGHT + DAY + 5 * MINUTE)  # contradicts 2026-12-01 once it is known
    source = readings(context([*trades, late], days, revoked=[MIDNIGHT + 2 * DAY + 9 * MINUTE]))
    start, end = MIDNIGHT - DAY // 4, MIDNIGHT + 2 * DAY + DAY // 4
    steps = source.adv_steps(start, end)
    assert steps[0][0] == start and [item[0] for item in steps] == sorted({item[0] for item in steps})
    probes = {start, end - 1, *range(start, end, DAY // 24)}
    for instant, _ in steps:
        probes.update(item for item in (instant - 1, instant, instant + 1) if start <= item < end)
    for probe in sorted(probes):
        assert source.adv(probe) == [reading for instant, reading in steps if instant <= probe][-1]
    changes = [(instant - MIDNIGHT, reading.available) for instant, reading in steps]
    assert changes == [
        (-DAY // 4, False),  # the window of 2026-11-30 starts one day before the first captured day
        (0, False),  # its own last day is not final yet
        (MINUTE + 1, True),  # strictly after the statement of 2026-11-30
        (DAY, False),
        (DAY + MINUTE + 1, True),
        (DAY + 5 * MINUTE + 1, False),  # the late trade
        (2 * DAY, False),
        (2 * DAY + 9 * MINUTE, False),
    ]
    assert readings(None).adv_steps(0, DAY)[0][1].reason == "no_market_volume_source_supplied"


def every_probe(given: GovernedPaperMarketVolumeContext, start: int, end: int) -> list[int]:
    """Each instant of ``[start, end)`` around which an answer can change, and the nanoseconds beside it: every receipt, every
    midnight, the approval, the revocations and the end of the capture."""

    capture = given.capture
    instants = {start, end - 1, given.qualification.approval_time_ns, capture.complete_through_receipt_ns}
    instants |= {item.receipt_time_ns for item in (*capture.trades, *capture.statements)}
    instants |= {item.effective_from_ns for item in given.revocations}
    instants |= set(range(start // DAY * DAY, end + DAY, DAY))
    return sorted({at + near for at in instants for near in (-1, 0, 1, 2) if start <= at + near < end})


def changes_of(given: GovernedPaperMarketVolumeContext, start: int, end: int) -> list[tuple[int, str]]:
    """``(first anchor after midnight, reason)`` of every step ("" for a proven ADV), after each step was compared with the
    direct reading at every probe."""

    source = readings(given)
    steps = source.adv_steps(start, end)
    assert steps[0][0] == start and [item[0] for item in steps] == sorted({item[0] for item in steps})
    for probe in every_probe(given, start, end):
        assert source.adv(probe) == [reading for instant, reading in steps if instant <= probe][-1], probe - MIDNIGHT
    return [(instant - MIDNIGHT, "" if reading.available else reading.reason) for instant, reading in steps]


def told_again(name: str) -> tuple[list[Trade], list[Statement], list[tuple[int, str]]]:
    """What arrives on the day after the window beside its thirty proven days, and how the ADV of that day changes."""

    noon, seen = FIRST + 3 * DAY + DAY // 2, MIDNIGHT + 2 * HOUR
    trades, days = month(VOLUMES)
    identity = "trade_identity_with_conflicting_contents"
    contradicted = "completeness_statement_contradicted_by_the_received_trades"
    after = 2 * HOUR + 1
    # the last day is stated by two statements here, and the second one reaches one hour into the next day
    edge = MIDNIGHT - DAY // 2
    split = [statement(MIDNIGHT - DAY, edge, trades), statement(edge, MIDNIGHT + HOUR, trades, MIDNIGHT + HOUR)]
    first = [statement(FIRST - HOUR, FIRST + DAY, trades, FIRST + DAY + MINUTE), *days[1:]]
    cases: dict[str, tuple[list[Trade], list[Statement], list[tuple[int, str]]]] = {
        "an identity of the window, executed today with another quantity": (
            [Trade("t3", MIDNIGHT + HOUR, amount(7), seen)],
            days,
            [(after, f"day_3_of_30:{identity}")],
        ),
        "with the same quantity at another time": (
            [Trade("t3", MIDNIGHT + HOUR, amount(4_800), seen)],
            days,
            [(after, f"day_3_of_30:{identity}")],
        ),
        "with another quantity at the same time": (
            [Trade("t3", noon, amount(4_801), seen)],
            days,
            [(after, f"day_3_of_30:{identity}")],
        ),
        "or before the window": (
            [Trade("t3", FIRST - HOUR, amount(4_800), seen)],
            days,
            [(after, f"day_3_of_30:{identity}")],
        ),
        "a trade of today, told again as one of the window": (
            [Trade("new", MIDNIGHT + HOUR, amount(5), MIDNIGHT + HOUR), Trade("new", noon, amount(5), seen)],
            days,
            [(after, f"day_3_of_30:{identity}")],
        ),
        "told twice with one content": ([replace(trades[3], receipt_time_ns=seen)], days, []),
        "two contents of today": (
            [Trade("new", MIDNIGHT + HOUR, amount(value), seen + value) for value in (5, 6)],
            days,
            [],
        ),
        "two contents older than the window": (
            [Trade("old", FIRST - HOUR, amount(value), seen + value) for value in (5, 6)],
            days,
            [],
        ),
        "a late trade of today inside a statement that reaches back": (
            [Trade("new", MIDNIGHT + HOUR // 2, amount(5), seen)],
            [*days[:29], *split],
            [(after, f"day_29_of_30:{contradicted}")],
        ),
        "a late trade of today outside of it": (
            [Trade("new", MIDNIGHT + HOUR, amount(5), seen)],
            [*days[:29], *split],
            [],
        ),
        "a late trade before the window inside a statement that reaches out of it": (
            [Trade("old", FIRST - HOUR // 2, amount(5), seen)],
            first,
            [(after, f"day_0_of_30:{contradicted}")],
        ),
        "a late trade before that statement": ([Trade("old", FIRST - HOUR - 1, amount(5), seen)], first, []),
    }
    added, stated, expected = cases[name]
    return [*trades, *added], stated, expected


TOLD_AGAIN = (
    "an identity of the window, executed today with another quantity",
    "with the same quantity at another time",
    "with another quantity at the same time",
    "or before the window",
    "a trade of today, told again as one of the window",
    "told twice with one content",
    "two contents of today",
    "two contents older than the window",
    "a late trade of today inside a statement that reaches back",
    "a late trade of today outside of it",
    "a late trade before the window inside a statement that reaches out of it",
    "a late trade before that statement",
)


@pytest.mark.parametrize("name", TOLD_AGAIN)
def test_the_adv_steps_follow_every_receipt_that_bears_on_the_window(test_only: None, name: str) -> None:
    # WC-40, R-14, R-15, CO-6, VV-3
    trades, stated, expected = told_again(name)
    proven = MINUTE + 1 if len(stated) == 30 else HOUR + 1  # noqa: PLR2004 - the last statement of the window
    uncovered = [] if proven == MINUTE + 1 else [(MINUTE + 1, "day_29_of_30:interval_without_complete_coverage")]
    found = changes_of(context(trades, stated), MIDNIGHT + MINUTE + 1, MIDNIGHT + DAY)
    assert found == [*uncovered, (proven, ""), *expected]


@pytest.mark.parametrize("near", [-2, -1, 0])
def test_a_conflict_received_around_midnight_counts_from_the_next_nanosecond(test_only: None, near: int) -> None:
    # WC-40, WC-53, R-15, CO-6
    trades, days = month([*VOLUMES, 4_800])

    def conflict(day: int) -> str:
        return f"day_{day}_of_30:trade_identity_with_conflicting_contents"

    missing = "day_29_of_30:interval_without_complete_coverage"  # until the statement of the day arrives
    stated = DAY + MINUTE + 1
    expected = {
        # the first day leaves the window at midnight, and the day of its second content becomes the last one
        ("t0", -2): [(DAY - 1, conflict(0)), (DAY, missing), (stated, conflict(29))],
        ("t0", -1): [(DAY, missing), (stated, conflict(29))],
        ("t0", 0): [(DAY, missing), (stated, conflict(29))],
        # the fourth day stays in the window as its third one
        ("t3", -2): [(DAY - 1, conflict(3)), (DAY, conflict(2))],
        ("t3", -1): [(DAY, conflict(2))],
        ("t3", 0): [(DAY, missing), (DAY + 1, conflict(2))],
    }
    for identity in ("t0", "t3"):
        again = Trade(identity, MIDNIGHT + HOUR, amount(9), MIDNIGHT + DAY + near)
        found = changes_of(context([*trades, again], days), MIDNIGHT + MINUTE + 1, MIDNIGHT + 2 * DAY)
        assert found == [(MINUTE + 1, ""), *expected[identity, near]]


@pytest.mark.parametrize("seed", range(6))
def test_the_adv_steps_are_the_direct_readings_of_captures_nobody_chose(test_only: None, seed: int) -> None:
    # WC-40, R-15, R-28, VV-3
    draw = random.Random(seed)  # noqa: S311 - a reproducible choice of captures, no secret
    trades, days = month([draw.choice((0, 10, 20)) for _ in range(33)])
    added: list[Trade] = []
    for index in range(12):
        told = draw.choice([*trades, *added])
        executed = draw.choice(
            (told.execution_time_ns, FIRST - HOUR, FIRST + draw.randrange(33 * DAY), MIDNIGHT + draw.randrange(2 * DAY))
        )
        name = draw.choice((told.trade_id, told.trade_id, f"new-{index}"))
        quantity = draw.choice((told.quantity, amount(3)))
        received = max(executed, MIDNIGHT + draw.randrange(3 * DAY))
        added.append(Trade(name, executed, quantity, received))
    everything = [*trades, *added]
    stated = [item for item in days if draw.random() < Fraction(29, 30)]
    for _ in range(4):  # statements that cross a midnight, true or not
        start = MIDNIGHT + draw.randrange(-2 * DAY, 2 * DAY)
        end = start + draw.randrange(HOUR, 30 * HOUR)
        known = everything if draw.random() < Fraction(1, 2) else trades
        stated.append(statement(start, end, known, end + draw.randrange(HOUR)))
    revoked = [MIDNIGHT + 3 * DAY - draw.randrange(DAY)] if draw.random() < Fraction(1, 2) else []
    given = context(everything, stated, through=MIDNIGHT + 4 * DAY, revoked=revoked)
    assert len(changes_of(given, MIDNIGHT - DAY, MIDNIGHT + 3 * DAY)) > 1


def test_market_volume_is_half_open_complete_and_known_at_its_instant(test_only: None) -> None:
    # HD-04 A3; R-14, E-25
    start, now = T0, T0 + 15 * MINUTE
    trades = [
        Trade("at-start", start, amount(100), start),
        Trade("inside", start + 7 * MINUTE, amount(200), start + 8 * MINUTE),
        Trade("at-now", now, amount(400), now),
        Trade("before", start - 1, amount(800), start - 1),
    ]
    whole = [statement(start, now, trades)]
    reading = readings(context(trades, whole)).market_volume(start, now)
    assert (reading.available, reading.trade_count, reading.quantity) == (True, 2, "300")
    # two adjoining statements, one of them starting before the interval, prove it as well as one
    halves = [statement(start - MINUTE, start + MINUTE, trades), statement(start + MINUTE, now, trades)]
    assert readings(context(trades, halves)).market_volume(start, now).quantity == "300"
    tenth = context(trades, whole, source=qualification(native_units_per_engine_unit="10"))
    assert readings(tenth).market_volume(start, now).quantity == "30"
    assert readings(context(trades, [])).market_volume(start, start).quantity == "0"  # an empty interval has no trade
    late = Trade("late", start + MINUTE, amount(1), now + 1)
    assert readings(context([*trades, late], whole)).market_volume(start, now) == reading


@pytest.mark.parametrize(
    ("name", "reason"),
    [
        ("no statement: the 300 seen are only a lower bound", "interval_without_complete_coverage"),
        ("a gap of one nanosecond", "interval_without_complete_coverage"),
        ("the statement arrives one nanosecond later", "interval_without_complete_coverage"),
        ("a trade the statement counts never arrived", "completeness_statement_contradicted"),
        ("one identity with two quantities", "trade_identity_with_conflicting_contents"),
        ("revoked at the instant", "qualification_revoked"),
        ("a capture that ends before the instant", "capture_not_complete"),
    ],
)
def test_an_incomplete_interval_gives_no_volume(test_only: None, name: str, reason: str) -> None:
    # R-15
    start, now = T0, T0 + 15 * MINUTE
    first, second = Trade("a", start, amount(100), start), Trade("b", start + MINUTE, amount(200), start + MINUTE)
    trades, whole = [first, second], statement(start, now, [first, second])
    middle = start + 5 * MINUTE
    given = {
        "no statement: the 300 seen are only a lower bound": context(trades, []),
        "a gap of one nanosecond": context(
            trades, [statement(start, middle, trades), statement(middle + 1, now, trades)]
        ),
        "the statement arrives one nanosecond later": context(trades, [replace(whole, receipt_time_ns=now + 1)]),
        "a trade the statement counts never arrived": context([first], [whole]),
        "one identity with two quantities": context(
            [*trades, replace(second, quantity=amount(201), receipt_time_ns=now)], [whole]
        ),
        "revoked at the instant": context(trades, [whole], revoked=[now]),
        "a capture that ends before the instant": context(trades, [], through=now - 1),
    }[name]
    reading = readings(given).market_volume(start, now)
    assert not reading.available and reading.reason.startswith(reason)
    assert reading.quantity is None and reading.trade_count is None


def test_production_admits_no_source_and_no_table_can_be_invented() -> None:
    # T-25, T-28, R-32, E-40
    trades, days = month(VOLUMES)
    table = GOVERNED_PAPER_MARKET_VOLUME_PRODUCTION_APPROVAL_TABLE
    assert table.admitted_qualification_digests == ()
    for kind, reason in (
        (SYNTHETIC, "synthetic_qualification_refused_on_the_production_table"),
        (HUMAN, "qualification_not_authorized_for_production_use"),
    ):
        source = qualification(approval_kind=kind)
        assert governed_paper_market_volume_admission(table, source) == reason
        given = readings(context(trades, days, source=source))
        assert given.adv(T0).reason == reason and given.market_volume(T0, T0 + 1).reason == reason
    for invented in (
        GovernedPaperMarketVolumeApprovalTable("production", SYNTHETIC, ()),
        GovernedPaperMarketVolumeApprovalTable("test_only", SYNTHETIC, ("1" * 64,)),
        GovernedPaperMarketVolumeApprovalTable("test_only", HUMAN, ()),
        "production",
    ):
        with pytest.raises(GovernedPaperMarketVolumeError, match="approval_table_malformed"):
            governed_paper_market_volume_admission(invented, qualification())  # type: ignore[arg-type]


def test_malformed_records_build_nothing() -> None:
    for changes in (
        {"licence_digest": "x"},
        {"instrument_specification_digest": ""},
        {"every_executed_trade_covered": 1},
        {"native_units_per_engine_unit": "0"},
        {"native_units_per_engine_unit": "2/2"},
        {"native_units_per_engine_unit": "-1"},
        {"native_units_per_engine_unit": "1.0"},
        {"native_units_per_engine_unit": "1/0"},
        {"permitted_uses": ("b", "a")},
        {"permitted_uses": ["a"]},
        {"approval_kind": "TEST_ONLY_SYNTHETIC"},
        {"approval_time_ns": -1},
        {"venue": " padded"},
    ):
        with pytest.raises(GovernedPaperMarketVolumeError):
            qualification(**changes)
    good = Trade("a", 10, amount(1), 10)
    for trades, statements in (
        ([replace(good, quantity=amount(0))], []),
        ([replace(good, quantity="1")], []),
        ([replace(good, receipt_time_ns=9)], []),
        ([replace(good, execution_time_ns=True)], []),
        ([replace(good, receipt_time_ns=MIDNIGHT + 4 * DAY)], []),
        ([], [Statement(5, 5, 0, amount(0), 5)]),
        ([], [Statement(5, 9, 0, amount(0), 8)]),
        ([], [Statement(5, 9, 0, amount(1), 9)]),
        ([], [Statement(5, 9, 1, amount(0), 9)]),
        ([], [Statement(5, 9, -1, amount(1), 9)]),
    ):
        with pytest.raises(GovernedPaperMarketVolumeError):
            context(trades, statements)
    with pytest.raises(GovernedPaperMarketVolumeError, match="records_not_in_receipt_order"):
        build_governed_paper_market_volume_capture(
            capture_id="c",
            qualification=qualification(),
            complete_through_receipt_ns=100,
            trades=(replace(good, receipt_time_ns=20), replace(good, trade_id="b", receipt_time_ns=19)),
            statements=(),
        )
    with pytest.raises(TypeError, match="readings_are_final"):
        type("Shortcut", (GovernedPaperMarketVolumeReadings,), {})


def test_every_record_verifies_only_as_built_and_only_with_its_own_source() -> None:
    # T-22, R-29
    trades, days = month(VOLUMES)
    given = context(trades, days, revoked=[T0])
    source, capture, revocation = given.qualification, given.capture, given.revocations[0]
    assert verify_governed_paper_market_volume_qualification(source).intact
    assert verify_governed_paper_market_volume_capture(capture, source).intact
    assert verify_governed_paper_market_volume_revocation(revocation).intact
    other = qualification(revision="r2")
    assert not verify_governed_paper_market_volume_qualification(replace(source, venue="another-venue")).intact
    assert not verify_governed_paper_market_volume_qualification(None).intact
    assert not verify_governed_paper_market_volume_capture(capture, other).intact
    assert not verify_governed_paper_market_volume_capture(replace(capture, trades=trades[1:]), source).intact
    assert not verify_governed_paper_market_volume_revocation(replace(revocation, effective_from_ns=1)).intact
    refused = {
        "context_malformed": "context",
        "qualification_not_authentic": replace(given, qualification=replace(source, venue="another-venue")),
        "revocations_malformed": replace(given, revocations=[revocation]),
        "revocation_not_authentic": replace(given, revocations=(replace(revocation, effective_from_ns=1),)),
        "revocation_foreign": replace(given, revocations=context([], [], source=other, revoked=[1]).revocations),
        "revocations_not_ordered": replace(given, revocations=context([], [], revoked=[2, 1]).revocations),
        "capture_not_authentic": replace(given, capture=context(trades, days, source=other).capture),
    }
    for reason, changed in refused.items():
        with pytest.raises(GovernedPaperMarketVolumeError, match=reason):
            governed_paper_market_volume_canonical_context(changed, instrument=INS)
    with pytest.raises(GovernedPaperMarketVolumeError, match="qualification_of_another_instrument"):
        governed_paper_market_volume_canonical_context(given, instrument="SYN-TEST-2")
    assert type(capture) is GovernedPaperMarketVolumeCapture


def test_the_module_is_pure_and_exact() -> None:
    # T-23, R-30
    tree = ast.parse(inspect.getsource(gmv))
    imported = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    imported |= {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    assert imported <= {
        "__future__",
        "bisect",
        "collections.abc",
        "dataclasses",
        "enum",
        "fractions",
        "crypto_core.validation.edge_artifact_core",
        "crypto_core.validation.historical_execution_economics_policy",
    }
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Constant) and type(node.value) is float]
    called = {node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert not called & {"open", "float", "print", "input", "eval", "exec"}
    assert set(gmv.__all__) <= set(vars(gmv)) and len(set(gmv.__all__)) == len(gmv.__all__)
