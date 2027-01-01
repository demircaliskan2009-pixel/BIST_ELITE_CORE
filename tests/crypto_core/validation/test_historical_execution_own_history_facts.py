"""The own-history facts of a schedule v12 re-run (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1): the engine's own submissions, its
exact equity path, and proof that they are all that schedule v12 adds to schedule v11.

SYNTHETIC TEST VALUES ONLY. The worlds are those of ``own_history_worlds``: seven units near 100, a decision 10 s into every
8-hour window and its book visible 21 s after it.
"""

from __future__ import annotations

import functools
import itertools
from dataclasses import replace
from fractions import Fraction

import pytest

from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionEquityPointKind,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionGovernedPaperDerivation,
    HistoricalExecutionOrderKind,
    HistoricalExecutionProtectiveWindow,
    historical_execution_governed_paper_outcome_to_dict,
    simulate_historical_execution_governed_paper_derivation,
)
from crypto_core.validation.historical_execution_economics_policy import historical_execution_render_amount

try:  # the module object pytest collects (basename import), so its one authority chain is shared
    import own_history_worlds as worlds
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import own_history_worlds as worlds

F = Fraction
G, SECOND, MINUTE, HOUR, DAY, WINDOW = (
    worlds.G,
    worlds.SECOND,
    worlds.MINUTE,
    worlds.HOUR,
    worlds.DAY,
    worlds.WINDOW,
)
CARRY, FLAT = worlds.CARRY, worlds.FLAT
V11 = HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION
Kind, Point, Outcome = HistoricalExecutionOrderKind, HistoricalExecutionEquityPointKind, HistoricalExecutionFillOutcome
BOOK = 21 * SECOND  # from a decision to the visibility of the book of its window
NO_BOOK = "window_closed_without_an_eligible_book"

# Four back-to-back trips; the visible-depth cap leaves the first entry half of its 7 units.
TRADED = worlds.trading(4, worlds.every_other(0, 4, 1), depths=((1, F(175)),))
# The same, but the second trip loses what the first one earned twice over: the Kelly rule refuses every later entry's fill.
LOSING = worlds.trading(4, worlds.every_other(0, 4, 1, -1), depths=((1, F(175)),))
# One position held past its 24 hours: the engine's own MAX_HOLD attempt closes it, not a decision.
HELD = worlds.World(days=3, rates=(CARRY,) * 5 + (FLAT,))
# Marks live 9 hours here: the one of window 2 goes stale in window 3, which has its own only after 4 hours.
STALE = worlds.World(
    days=3,
    rates=(FLAT, CARRY, CARRY, FLAT),
    no_mark=frozenset({3}),
    extra_marks=((G + 3 * WINDOW + 4 * HOUR, F(100)),),
    quantity=F(5),
    atr=F(60),
)


def at(k: int) -> int:
    return worlds.decision_ns(k)


@functools.cache
def derivation(world: worlds.World, **changes: object) -> HistoricalExecutionGovernedPaperDerivation:
    result = worlds.result_of(world)
    found = simulate_historical_execution_governed_paper_derivation(
        result, expected_result_digest=result.result_digest, schedule=worlds.schedule_of(world, **changes)
    )
    assert found.outcome.simulated is True, found.outcome.reason_codes
    return found


# --- schedule v12 is schedule v11, observed --------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "world",
    [TRADED, LOSING, HELD, STALE, replace(TRADED, no_book=frozenset({3}))],
    ids=["traded", "refused_at_the_fill", "held", "stale_mark", "without_a_book"],
)
def test_schedule_v12_changes_no_execution_and_v11_carries_no_fact(world: worlds.World) -> None:
    mine, accepted = derivation(world), derivation(world, schema_version=V11)
    assert (accepted.order_observations, accepted.equity_path) == ((), ())
    assert mine.order_observations and mine.equity_path
    named = ("schedule", "schedule_digest", "outcome_digest")  # the schedule names itself, and nothing else differs
    assert replace(mine.outcome, **{name: getattr(accepted.outcome, name) for name in named}) == accepted.outcome
    assert [getattr(mine.outcome, name) != getattr(accepted.outcome, name) for name in named] == [True] * 3
    assert replace(mine.outcome.schedule, schema_version=V11) == accepted.outcome.schedule
    version = "historical-execution-governed-paper-outcome.v6"
    assert (mine.outcome.schema_version, accepted.outcome.schema_version) == (version, version)
    for name in ("exact_values", "trade_close_phases", "trade_exact_values"):
        assert getattr(mine, name) == getattr(accepted, name)
    assert mine.portfolio.snapshots == accepted.portfolio.snapshots
    # one order at a time, and a book of an order is later than the order: no two orders ever share a nanosecond
    for earlier, following in itertools.pairwise(mine.order_observations):
        assert earlier.submitted_ns < earlier.end_ns <= following.submitted_ns  # type: ignore[operator]
    # in memory only: neither fact is in any payload
    text = str(historical_execution_governed_paper_outcome_to_dict(mine.outcome))
    assert "submission_sequence" not in text and "equity_path" not in text


# --- submissions ------------------------------------------------------------------------------------------------------------------


def test_every_submission_is_observed_once_with_its_exact_quantities_and_end() -> None:
    found = derivation(TRADED)
    orders = found.order_observations
    assert [(item.order_kind, item.submitted_phase, item.end_phase) for item in orders] == [
        (Kind.DECISION_INTENT, "DECISION", "FILL")
    ] * 8
    assert [(item.submitted_ns, item.end_ns) for item in orders] == [(at(k), at(k) + BOOK) for k in range(8)]
    assert [(item.submission_sequence, item.submitted_event, item.end_event) for item in orders] == [
        (k, 2 * k, 2 * k + 1) for k in range(8)
    ]
    partial, half = Outcome.PARTIALLY_FILLED, F(7, 2)
    assert [(item.requested_quantity, item.filled_quantity, item.outcome) for item in orders] == [
        (F(7), half, partial),
        (half, half, Outcome.FILLED),  # its exit is clamped to what is held: that, not the target, is requested
        *[(F(7), F(7), Outcome.FILLED)] * 6,
    ]
    decisions = worlds.dataset_and_run(TRADED).run.decisions
    assert [item.source_digest for item in orders] == [item.decision_digest for item in decisions[:8]]
    fills = {item.intent_id: item for item in found.outcome.fills}
    assert [fills[item.order_id].intent_digest for item in orders] == [item.order_digest for item in orders]
    for item in orders:  # the admission window of its own day, which is its own record
        day = (item.submitted_ns - G) // DAY
        assert (item.authority_start_ns, item.authority_end_ns, item.authority_digest) == (
            G + day * DAY,
            G + (day + 1) * DAY,
            "",
        )


@pytest.mark.parametrize(
    ("limit", "latency", "closes", "phase"),
    [
        (5 * MINUTE, SECOND // 10, 5 * MINUTE, "PROTECTIVE"),
        (9 * HOUR, SECOND // 10, WINDOW, "PROTECTIVE"),  # the next decision comes before the ninth hour
        (1, 1, 1, "PROTECTIVE"),  # the shortest policy there is
    ],
    ids=["at_its_delay_bound", "at_the_next_decision", "after_one_ns"],
)
def test_an_order_without_a_book_ends_where_its_window_closes(
    limit: int, latency: int, closes: int, phase: str
) -> None:
    """No book until the next decision, which submits the same entry again: a second order, after the end of the first."""

    world = worlds.World(
        days=2, rates=(FLAT, CARRY, CARRY, FLAT), no_book=frozenset({2}), delay_limit_ns=limit, latency_ns=latency
    )
    first, second, *_ = derivation(world).order_observations
    assert (first.submitted_ns, first.end_ns, first.end_phase) == (at(1), at(1) + closes, phase)
    assert (first.outcome, first.filled_quantity, first.reason) == (Outcome.UNFILLED, F(0), NO_BOOK)
    assert first.without_a_book is True
    assert (second.submitted_ns, second.requested_quantity) == (at(2), F(7))
    assert (first.submitted_event, first.end_event, second.submitted_event) == (0, 1, 2)
    assert first.order_id != second.order_id


@pytest.mark.parametrize("early", [0, 1], ids=["at_the_end", "one_ns_before_it"])
def test_the_end_of_the_evaluation_closes_no_window(early: int) -> None:
    delay = WINDOW - 5 * MINUTE - early  # the last decision's 5 minutes run out exactly at the end, or 1 ns before it
    world = worlds.World(days=2, rates=(FLAT,) * 4 + (CARRY,), no_book=frozenset({5}), settle_delay_ns=delay)
    (order,) = derivation(world).order_observations
    assert order.submitted_ns == world.end_ns - 5 * MINUTE - early
    if early:
        assert (order.end_ns, order.outcome) == (world.end_ns - 1, Outcome.UNFILLED)
    else:
        assert (order.end_ns, order.end_event, order.outcome, order.filled_quantity) == (None,) * 4


def test_an_intent_refused_before_its_submission_is_no_order() -> None:
    found = derivation(TRADED, entry_refused_decision_sequences=(2,))
    assert [item.submitted_ns for item in found.order_observations] == [at(k) for k in (0, 1, 4, 5, 6, 7)]
    refused = [item for item in found.outcome.fills if item.outcome is Outcome.REJECTED]
    assert len(refused) == 1  # its ledger keeps the refusal


def test_an_order_refused_at_its_fill_stays_an_order_that_filled_nothing() -> None:
    *filled, fifth, sixth = derivation(LOSING).order_observations
    assert [item.outcome for item in filled[1:]] == [Outcome.FILLED] * 3
    for item, k in ((fifth, 4), (sixth, 6)):  # nothing was opened, so no exit is asked for between them
        assert (item.submitted_ns, item.end_ns, item.end_phase) == (at(k), at(k) + BOOK, "FILL")
        assert (item.outcome, item.reason) == (Outcome.REJECTED, "governed_paper_kelly_non_positive_at_fill")
        assert (item.requested_quantity, item.filled_quantity, item.without_a_book) == (F(7), F(0), False)


def test_a_protective_attempt_is_an_order_from_its_admission_on() -> None:
    """The 24 hours of a fill at ``at(0) + 21 s`` end with the book of ``at(3)``: the attempt waits for the next one, and the
    decision between them finds the close in flight. Its authority decides at its submission and again at its fill."""

    submitted, filled = at(3) + BOOK, at(4) + BOOK
    entry, attempt, *late = derivation(HELD).order_observations
    assert (entry.order_kind, attempt.order_kind, late) == (Kind.DECISION_INTENT, Kind.PROTECTIVE_ATTEMPT, [])
    assert (attempt.submitted_ns, attempt.submitted_phase, attempt.end_ns, attempt.end_phase) == (
        submitted,
        "PROTECTIVE",
        filled,
        "FILL",
    )
    assert (attempt.requested_quantity, attempt.filled_quantity, attempt.outcome) == (F(7), F(7), Outcome.FILLED)
    assert (attempt.authority_digest, attempt.authority_end_ns) == ("a" * 64, HELD.end_ns + DAY)

    def authorized_until(end_ns: int) -> tuple:
        window = HistoricalExecutionProtectiveWindow(G, end_ns, "a" * 64)
        return derivation(HELD, protective_windows=(window,)).order_observations

    # one nanosecond apart: refused at its admission it never was an order, refused at its fill it stays one that failed
    assert [item.order_kind for item in authorized_until(submitted)] == [Kind.DECISION_INTENT] * 2
    _, refused, *_ = authorized_until(submitted + 1)
    assert (refused.order_kind, refused.outcome, refused.filled_quantity) == (
        Kind.PROTECTIVE_ATTEMPT,
        Outcome.REJECTED,
        F(0),
    )
    assert refused.reason == "governed_paper_protective_authority_missing_at_fill"

    # an order names the window it was submitted in, whether another one precedes or follows that one
    end = HELD.end_ns + DAY
    for border, named in ((submitted, (submitted, end, "c" * 64)), (filled, (G, filled, "b" * 64))):
        windows = (
            HistoricalExecutionProtectiveWindow(G, border, "b" * 64),
            HistoricalExecutionProtectiveWindow(border, end, "c" * 64),
        )
        _, attempt, *_ = derivation(HELD, protective_windows=windows).order_observations
        assert (attempt.authority_start_ns, attempt.authority_end_ns, attempt.authority_digest) == named


# --- the exact equity path --------------------------------------------------------------------------------------------------------


def test_the_path_books_every_change_exactly_and_follows_the_mark_of_an_open_position() -> None:
    """Short 7 units from window 1 to window 2 while the mark falls from 100 to 97: every point, and every amount by hand."""

    world = worlds.trading(1, ((0, 1),), extra_marks=((G + WINDOW + HOUR, F(97)), (G + HOUR, F(150))))
    found = derivation(world)
    entry, leave = at(0) + BOOK, at(1) + BOOK
    assert [(item.kind, item.time_ns - G, item.phase, item.position_quantity) for item in found.equity_path] == [
        (Point.INITIAL, 0, "FUNDING", 0),
        (Point.FILL, entry - G, "FILL", -7),  # the marks before it moved nothing
        (Point.MARK, WINDOW + HOUR + SECOND, "FUNDING", -7),
        (Point.FUNDING_SETTLEMENT, 2 * WINDOW, "FUNDING", -7),
        (Point.MARK, 2 * WINDOW + 2 * SECOND, "FUNDING", -7),
        (Point.FILL, leave - G, "FILL", 0),
        (Point.EVALUATION_END, 3 * WINDOW, "EVALUATION_END", 0),
    ]
    initial, opened, fell, settled, back, closed, last = found.equity_path
    entry_price = F(found.outcome.fills[0].fill_price)
    assert [item.unrealized for item in (opened, fell, settled, back)] == [
        7 * (entry_price - mark) for mark in (100, 97, 97, 99)
    ]
    # a final rate is booked at its liability and known only with its publication
    assert settled.known_from_ns == G + 2 * WINDOW + world.settle_delay_ns == back.known_from_ns
    assert [item.known_from_ns == item.time_ns for item in (initial, opened, fell, closed, last)] == [True] * 5
    assert (fell.funding, settled.funding) == (0, 7 * 97 * F(FLAT))  # short: receives the rate of window 1 at its mark
    for item in found.equity_path:
        assert item.equity == 10_000 + item.realized_gross - item.fees + item.funding + item.unrealized
        assert (item.mark_record_digest is None) is (item.mark_event_ns is None) is (item.position_quantity == 0)
    ledger = [(item.valuation_kind.value, item.time_ns, item.equity) for item in found.outcome.valuations]
    path = [item for item in found.equity_path if item.kind is not Point.MARK]
    assert [(item.kind.value, item.time_ns, historical_execution_render_amount(item.equity)) for item in path] == ledger


def test_a_mark_has_a_point_of_its_own_unless_a_settlement_of_its_nanosecond_reads_it() -> None:
    """Marks visible 1 ns before a settlement, with it, and with the fill that closes the position."""

    settlement, leave = G + 2 * WINDOW, at(1) + BOOK
    marks = ((settlement - 1, F(98)), (settlement, F(96)), (leave, F(101)))
    world = worlds.trading(1, ((0, 1),), extra_marks=tuple((visible - SECOND, price) for visible, price in marks))
    path = derivation(world).equity_path
    assert [(item.kind, item.time_ns, item.phase) for item in path[2:-1]] == [
        (Point.MARK, settlement - 1, "FUNDING"),
        (Point.FUNDING_SETTLEMENT, settlement, "FUNDING"),
        (Point.MARK, settlement + 2 * SECOND, "FUNDING"),
        (Point.MARK, leave, "FUNDING"),  # what a nanosecond makes visible opens it: before its fill
        (Point.FILL, leave, "FILL"),
    ]
    entry_price = F(derivation(world).outcome.fills[0].fill_price)
    assert [item.unrealized for item in path[2:-1]] == [*(7 * (entry_price - mark) for mark in (98, 96, 99, 101)), 0]
    assert path[3].funding == 7 * 96 * F(FLAT)  # booked at the mark it was valued at


def test_an_open_position_keeps_its_last_mark_until_the_end() -> None:
    world = worlds.World(days=1, rates=(CARRY,), no_mark=frozenset({3}))  # nothing is published after window 2
    *_, mark, last = derivation(world).equity_path
    assert (mark.kind, last.kind, last.time_ns) == (Point.MARK, Point.EVALUATION_END, world.end_ns)
    assert last.position_quantity == -7
    assert (last.mark_record_digest, last.unrealized) == (mark.mark_record_digest, mark.unrealized)


LOST = G + 2 * WINDOW + SECOND + 9 * HOUR + 1  # the first nanosecond at which the mark of window 2 is no longer fresh


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({}, [(Point.MARK_STALE, LOST), (Point.MARK, G + 3 * WINDOW + 4 * HOUR + SECOND)]),
        ({"extra_marks": ((LOST - SECOND, F(100)),)}, [(Point.MARK, LOST)]),
        ({"extra_marks": ((LOST - SECOND + 1, F(100)),)}, [(Point.MARK_STALE, LOST), (Point.MARK, LOST + 1)]),
        (
            {"late_marks": ((G + 2 * WINDOW, LOST + HOUR, F(90)),)},  # older than the lost one, published after it
            [(Point.MARK_STALE, LOST), (Point.MARK, G + 3 * WINDOW + 4 * HOUR + SECOND)],
        ),
        (
            {"late_marks": ((G + 2 * WINDOW, LOST - HOUR, F(90)),)},  # older than the current one, published after it
            [(Point.MARK_STALE, LOST), (Point.MARK, G + 3 * WINDOW + 4 * HOUR + SECOND)],
        ),
    ],
    ids=["later", "at_that_nanosecond", "one_ns_later", "an_older_one_after_it", "an_older_one_before_it"],
)
def test_a_mark_goes_stale_once_unless_a_newer_one_is_visible_by_then(
    changes: dict[str, object], expected: list[tuple[Point, int]]
) -> None:
    path = derivation(replace(STALE, **changes)).equity_path  # type: ignore[arg-type]
    begun = next(k for k, item in enumerate(path) if item.time_ns > G + 3 * WINDOW)
    assert [(item.kind, item.time_ns) for item in path[begun : begun + len(expected)]] == expected
    assert [item.equity is None for item in path[begun : begun + len(expected)]] == [
        kind is Point.MARK_STALE for kind, _ in expected
    ]


def test_a_mark_lost_with_the_nanosecond_of_a_fill_is_lost_before_it() -> None:
    world = replace(
        STALE,
        rates=(FLAT, CARRY, FLAT),
        no_book=frozenset({3}),
        extra_books=((LOST - SECOND, F(100), F(10**6)),),  # the exit waits over an hour for this book
        delay_limit_ns=2 * HOUR,
    )
    path = derivation(world).equity_path
    lost, closed = (item for item in path if item.time_ns == LOST)
    assert (lost.kind, lost.phase, lost.position_quantity, lost.equity) == (Point.MARK_STALE, "FUNDING", -5, None)
    assert (closed.kind, closed.phase, closed.position_quantity, closed.unrealized) == (Point.FILL, "FILL", 0, 0)


def test_an_open_position_without_a_fresh_mark_has_no_equity_until_the_next_one() -> None:
    path = derivation(STALE).equity_path
    (lost,) = [item for item in path if item.equity is None]
    assert (lost.kind, lost.time_ns, lost.phase) == (
        Point.MARK_STALE,
        G + 2 * WINDOW + SECOND + 9 * HOUR + 1,
        "FUNDING",
    )
    assert (lost.position_quantity, lost.unrealized, lost.mark_record_digest) == (-5, None, None)
    fresh = path[path.index(lost) + 1]
    assert (fresh.kind, fresh.time_ns, fresh.position_quantity) == (
        Point.MARK,
        G + 3 * WINDOW + 4 * HOUR + SECOND,
        -5,
    )
    assert fresh.equity is not None and Point.MARK_STALE not in [item.kind for item in derivation(HELD).equity_path]
