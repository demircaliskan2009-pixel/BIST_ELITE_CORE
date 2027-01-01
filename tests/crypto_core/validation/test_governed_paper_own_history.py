"""One lineage's own history, measured from its own authenticated replay (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1, C-1 to C-6).

Every world, source and approval here is SYNTHETIC and TEST_ONLY. The oracle of this file recomputes each quantity from the
outcome's ledgers and the dataset's records with its own arithmetic; it never reads the derivation's equity path. The cases
follow the acceptance tables of ``docs/crypto_core/s1_own_history_measurement_doctrine_adoption_v1.md`` (D1 to D6) and
``docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md`` (P-1 to P-6, FA-1 to FA-19).
"""

from __future__ import annotations

import ast
import functools
import itertools
import random
from dataclasses import fields, replace
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from types import ModuleType

import pytest

from crypto_core.validation import governed_paper_edge_activation as activation
from crypto_core.validation import governed_paper_edge_state as edge_state
from crypto_core.validation import governed_paper_own_history as own
from crypto_core.validation import governed_paper_own_history_source as source
from crypto_core.validation.governed_paper_edge_state import GovernedPaperEdgeState
from crypto_core.validation.governed_paper_own_history import (
    GovernedPaperOwnHistoryCategory,
    GovernedPaperOwnHistoryCheckName,
    GovernedPaperOwnHistoryCheckStatus,
    GovernedPaperOwnHistoryError,
    GovernedPaperOwnHistoryEvidence,
    GovernedPaperOwnHistoryReading,
    GovernedPaperOwnHistoryTrigger,
    derive_governed_paper_own_history,
    governed_paper_own_history_evidence_digest,
    governed_paper_own_history_prefix_digest,
    verify_governed_paper_own_history,
)
from crypto_core.validation.governed_paper_own_history_source import (
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistorySeries,
    build_governed_paper_own_history_revocation,
)
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES,
    HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionSide,
)

try:  # the helper pytest puts on the path of this directory
    import own_history_worlds as worlds
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import own_history_worlds as worlds

F = Fraction
G, DAY, HOUR, WINDOW, SECOND = worlds.G, worlds.DAY, worlds.HOUR, worlds.WINDOW, worlds.SECOND
CHECK, STATUS = GovernedPaperOwnHistoryCheckName, GovernedPaperOwnHistoryCheckStatus
PASS, FAIL, OPEN, BLOCKED = STATUS.PASS, STATUS.FAIL, STATUS.INSUFFICIENT, STATUS.BLOCKED
DEFINED, INSUFFICIENT = GovernedPaperOwnHistoryCategory.DEFINED, GovernedPaperOwnHistoryCategory.INSUFFICIENT
MISSING, UNDEFINED = GovernedPaperOwnHistoryCategory.MISSING, GovernedPaperOwnHistoryCategory.UNDEFINED
FUNDING_SERIES, MARKS = GovernedPaperOwnHistorySeries.FUNDING, GovernedPaperOwnHistorySeries.MARK
BOOKS = GovernedPaperOwnHistorySeries.ORDER_BOOK
STATE, TRIGGER = GovernedPaperEdgeState, GovernedPaperOwnHistoryTrigger
PHASE = {name: index for index, name in enumerate(HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES)}

STEADY = worlds.trading(34, worlds.every_other(0, 50, 2, "0.5", 1))
LONG = worlds.trading(93, worlds.every_other(0, 138, 2, "0.5", 1))
# four large gains that leave the 30-day window, then ten small losses
FADING = worlds.trading(
    38, [*worlds.every_other(0, 4, 30), *worlds.every_other(12, 10, "-3.6")], rates=worlds.STEADY, atr=F(12)
)
SPIKED = worlds.trading(
    48,
    [*worlds.every_other(0, 45, 2, "0.5"), (93, 1), (120, 1)],
    extra_marks=((G + 95 * WINDOW - HOUR, F(180)), (G + 122 * WINDOW - HOUR, F(190))),
)
SHORT = worlds.trading(8, worlds.every_other(0, 11, 2, "0.5", "-0.4"))
# flat from window 8 to 12, where a capture can miss two hours of the funding series without touching the NAV
GAPPED = worlds.trading(
    36,
    [*worlds.every_other(0, 4, 2, "0.5"), *worlds.every_other(12, 38, 2, "0.5")],
    extra_marks=((G + 88 * WINDOW - HOUR, F(180)),),
)
GAP = (FUNDING_SERIES, worlds.decision_ns(9) - HOUR, worlds.decision_ns(9) + HOUR + 7)
# one position held past its 24 hours: the engine's own attempt closes it at the first book after the decision of window 3
HELD = worlds.World(days=3, rates=(worlds.CARRY,) * 5 + (worlds.FLAT,))
BOOK = 21 * SECOND  # from a decision to the visibility of the book of its window


derived, arguments_of = worlds.derived, worlds.arguments_of


@functools.cache
def history(world: worlds.World) -> GovernedPaperOwnHistoryEvidence:
    return derived(world)


def midnight(evidence: GovernedPaperOwnHistoryEvidence, day: int) -> GovernedPaperOwnHistoryReading:
    return next(
        item for item in evidence.rebalances if item.trigger is TRIGGER.UTC_MIDNIGHT and item.time_ns == G + day * DAY
    )


def last_before(evidence: GovernedPaperOwnHistoryEvidence, at: int) -> GovernedPaperOwnHistoryReading:
    return [item for item in evidence.readings if item.time_ns < at][-1]


def transitions(evidence: GovernedPaperOwnHistoryEvidence) -> list[tuple]:
    return [(item.time_ns - G, item.phase, item.state, item.episode) for item in evidence.transitions]


# --- the oracle ---------------------------------------------------------------------------------------------------------------


class Oracle:
    """The same quantities from the ledgers, with separate arithmetic: exact NAVs, and 60-digit decimals for the roots."""

    def __init__(self, world: worlds.World) -> None:
        self.world, self.outcome = world, worlds.outcome_of(world)
        records = worlds.dataset_and_run(world).dataset.records
        self.marks = sorted(
            (item.available_at_ns, item.event_time_ns, F(item.values[0].value))
            for item in records
            if item.series_id == "mark"
        )
        self.rates = [
            (item.available_at_ns, F(item.values[0].value)) for item in records if item.series_id == "funding-final"
        ]
        self.cash = []  # (instant, position change, cash change) of every booked amount
        for fill in self.outcome.fills:
            if fill.outcome in (HistoricalExecutionFillOutcome.FILLED, HistoricalExecutionFillOutcome.PARTIALLY_FILLED):
                sign = 1 if fill.side is HistoricalExecutionSide.BUY else -1
                quantity, price = F(fill.filled_quantity), F(fill.fill_price)
                fee = quantity * price * F(5, 10_000)
                self.cash.append((fill.execution_time_ns, sign * quantity, -sign * quantity * price - fee))
        for item in self.outcome.funding_cashflows:
            amount = -F(item.position_quantity) * F(item.mark_price) * F(item.funding_rate)
            self.cash.append((item.liability_time_ns, F(0), amount))

    def nav(self, at: int) -> Fraction:
        position = sum((item[1] for item in self.cash if item[0] <= at), F(0))
        cash = sum((item[2] for item in self.cash if item[0] <= at), F(self.world.initial_equity))
        if position == 0:
            return cash
        return cash + position * max(item for item in self.marks if item[0] <= at)[2]

    def sharpe(self, size: int, completed: int) -> Decimal:
        navs = [self.nav(G + day * DAY) for day in range(completed - size, completed + 1)]
        returns = [later / earlier - 1 for earlier, later in itertools.pairwise(navs)]
        return statistics(returns, 365)

    def trades(self, days: int, at: int) -> tuple[int, int]:
        """Wins and closed excursions of the window, from the cash of each stretch between two flat positions."""

        wins = total = 0
        position, net = F(0), F(0)
        for time_ns, change, cash in sorted(self.cash, key=lambda item: item[0]):
            position, net = position + change, net + cash
            if position == 0 and change:
                if at - days * DAY < time_ns <= at:
                    total += 1
                    wins += net > 0
                net = F(0)
        return wins, total

    def variation(self, at: int, phase: str = "DECISION") -> Decimal:
        """An evaluation of the reading's own instant is one of its DECISION phase, so an earlier phase does not see it."""

        last = at if PHASE[phase] >= PHASE["DECISION"] else at - 1
        values = [rate for visible, rate in self.rates if at - 30 * DAY < visible <= last]
        mean = sum(values, F(0)) / len(values)
        spread = sum(((item - mean) ** 2 for item in values), F(0)) / (len(values) - 1)
        return root(spread / mean**2)

    def health(self, at: int, completed: int, phase: str = "DECISION") -> Decimal:
        wins, total = self.trades(30, at)
        hit = F(1, 2) if total < 10 else min(max((F(wins, total) - F(35, 100)) / F(30, 100), F(0)), F(1))
        times = {G, at, *(item[0] for item in self.cash), *(item[0] for item in self.marks)}
        peak = max(self.nav(item) for item in times if item <= at)
        fall = max(1 - (1 - self.nav(at) / peak) / F(5, 100), F(0))
        steady = max(1 - self.variation(at, phase) / 2, Decimal(0))
        sharpe = min(max(self.sharpe(30, completed) / 2, Decimal(0)), Decimal(1))
        exact = F(25, 100) * hit + F(25, 100) * fall
        return sharpe * 3 / 10 + steady / 5 + Decimal(exact.numerator) / Decimal(exact.denominator)


def root(value: Fraction) -> Decimal:
    return (Decimal(value.numerator) / Decimal(value.denominator)).sqrt()


def statistics(returns: list[Fraction], periods: int) -> Decimal:
    mean = sum(returns, F(0)) / len(returns)
    spread = sum(((item - mean) ** 2 for item in returns), F(0)) / (len(returns) - 1)
    value = root(periods * mean**2 / spread)
    return value if mean >= 0 else -value


def inside(quantity: object, value: Decimal | Fraction) -> None:
    """The certified bounds hold ``value`` and are at most two units of the eighteenth decimal apart."""

    assert quantity.category is DEFINED, quantity  # type: ignore[attr-defined]
    exact = F(value)
    low, high = F(quantity.lower), F(quantity.upper)  # type: ignore[attr-defined]
    assert low <= exact + F(1, 10**40)
    assert exact - F(1, 10**40) <= high
    assert high - low <= F(2, 10**18)


@pytest.mark.parametrize("world", [STEADY, FADING, SPIKED], ids=["steady", "fading", "spiked"])
def test_every_defined_quantity_is_the_ledgers_own_arithmetic(world: worlds.World) -> None:
    evidence, oracle = history(world), Oracle(world)
    for index, day in enumerate(evidence.days):
        nav = oracle.nav(G + index * DAY) if index else F(world.initial_equity)
        assert F(day.opening_nav_lower) <= nav <= F(day.opening_nav_upper)  # type: ignore[arg-type]
    with localcontext() as context:
        context.prec = 60
        found = 0
        for reading in (*evidence.rebalances, *evidence.readings):
            at = reading.time_ns
            ended = at if PHASE[reading.phase] >= PHASE["UTC_DAY_BOUNDARY"] else at - 1
            completed = (ended - G) // DAY
            wins, total = oracle.trades(30, at)
            hits = reading.quantity("hit_rate_30d")
            if hits.category is DEFINED:
                inside(hits, F(wins, total))
            assert hits.observations == total
            if reading.quantity("signal_coefficient_of_variation_30d").category is DEFINED:
                inside(reading.quantity("signal_coefficient_of_variation_30d"), oracle.variation(at, reading.phase))
            if completed >= 30 and reading.quantity("sharpe_30d").category is DEFINED:
                inside(reading.quantity("sharpe_30d"), oracle.sharpe(30, completed))
            if reading.quantity("edge_health").category is DEFINED:
                inside(reading.quantity("edge_health"), oracle.health(at, completed, reading.phase))
                found += 1
            # neither rests on a number of observations of its own
            assert reading.quantity("drawdown").observations == reading.quantity("edge_health").observations == 0
        assert found > 10


def test_the_long_window_and_its_alerts_are_exact() -> None:
    evidence, oracle = history(LONG), Oracle(LONG)
    with localcontext() as context:
        context.prec = 60
        reading = midnight(evidence, 91)  # flat, so no settlement is waiting for its publication
        inside(reading.quantity("sharpe_90d"), oracle.sharpe(90, 90))
        inside(reading.quantity("hit_rate_90d"), F(*oracle.trades(90, reading.time_ns)))
        assert reading.quantity("hit_rate_90d").observations == oracle.trades(90, reading.time_ns)[1]
        assert oracle.trades(91, reading.time_ns)[1] > oracle.trades(90, reading.time_ns)[1]
    for name in (CHECK.NO_DECAY_ALERT, CHECK.BOOST_CONDITION, CHECK.NO_HIT_RATE_ALERT):
        assert reading.check(name).status is PASS
    before = midnight(evidence, 90)  # the 90th day ends in a later phase of this very instant
    assert before.quantity("sharpe_90d").category is INSUFFICIENT
    assert before.check(CHECK.NO_DECAY_ALERT) == own.GovernedPaperOwnHistoryCheck(
        CHECK.NO_DECAY_ALERT, OPEN, ("U2",), "fewer_than_90_completed_utc_days"
    )
    assert before.check(CHECK.NO_HIT_RATE_ALERT).status is PASS  # its window is time alone: 90 days since genesis
    assert midnight(evidence, 89).check(CHECK.NO_HIT_RATE_ALERT).status is BLOCKED


def test_each_covered_class_completes_where_its_last_member_is_known() -> None:
    """Every second window holds a position, the ones before day 30 and day 90 included; each trip is two filled orders."""

    assert [(item.covered_class, item.time_ns, item.phase) for item in history(LONG).completions] == [
        ("U1", G + 30 * DAY + 10 * SECOND, "FUNDING"),
        ("U2", G + 90 * DAY + 10 * SECOND, "FUNDING"),
        ("U3", worlds.decision_ns(9) + BOOK, "FILL"),
        ("U4", worlds.decision_ns(19) + BOOK, "FILL"),
    ]


def test_a_completion_waits_for_the_approval_of_its_source_and_never_lies_at_the_horizon() -> None:
    segments = worlds.live_segments(G - DAY, STEADY.end_ns)

    def completed(approved: int) -> list[tuple[str, int, str]]:
        evidence = derived(STEADY, worlds.context_of(STEADY, segments, approval_time_ns=approved))
        return [(item.covered_class, item.time_ns, item.phase) for item in evidence.completions]

    last = STEADY.end_ns - 1
    assert completed(last) == [(name, last, "FUNDING") for name in ("U1", "U3", "U4")]
    assert completed(STEADY.end_ns) == []  # what is known only there belongs to the longer replay


# --- returns and Sharpe (D1, D6) --------------------------------------------------------------------------------------------------


def test_too_few_completed_days_are_insufficient_and_the_completion_is_one_exact_coordinate() -> None:
    evidence = history(STEADY)
    for day in range(1, 30):
        sharpe = midnight(evidence, day).quantity("sharpe_30d")
        assert (sharpe.category, sharpe.observations) == (INSUFFICIENT, day - 1)
    completed = {item.covered_class: (item.time_ns - G, item.phase) for item in evidence.completions}
    # the position of the last trip is open at that midnight, so its settlement is published 10 s later
    assert completed["U1"] == (30 * DAY + 10 * SECOND, "FUNDING")
    assert "U2" not in completed
    first = next(item for item in evidence.readings if item.time_ns >= G + 30 * DAY)
    assert first.time_ns == G + 30 * DAY + 10 * SECOND
    assert first.quantity("sharpe_30d").category is DEFINED
    assert evidence.completed_from("U1") == first.time_ns
    flat = history(FADING)  # without a position nothing is published late: the day boundary itself completes the class
    completed = {item.covered_class: (item.time_ns - G, item.phase) for item in flat.completions}
    assert completed["U1"] == (30 * DAY, "UTC_DAY_BOUNDARY")
    assert flat.completed_from("U1") == G + 30 * DAY + 1


def test_zero_variance_is_complete_undefined_and_never_insufficient_again() -> None:
    quiet = history(worlds.World(days=32))
    reading = midnight(quiet, 31)
    assert reading.quantity("sharpe_30d").category is UNDEFINED
    assert reading.quantity("sharpe_30d").reason == "zero_variance"
    for name in (CHECK.EDGE_HEALTH_AT_LEAST_0_30, CHECK.EDGE_HEALTH_ABOVE_0_50, CHECK.EDGE_STATE_ENABLED):
        assert reading.check(name).status is BLOCKED
        assert midnight(quiet, 30).check(name).status is OPEN  # the day before it was still missing history
    assert [item.covered_class for item in quiet.completions] == ["U1"]  # a completed class, whatever its value
    assert reading.state is STATE.STATE_NOT_ESTABLISHED


@pytest.mark.parametrize(
    ("above", "category"),
    [(F(0), UNDEFINED), (F(1), UNDEFINED), (F(-1, 10**18), INSUFFICIENT)],
    ids=["zero", "negative", "one_price_unit_from_zero"],
)
def test_a_day_that_ends_without_a_positive_nav_has_no_return(
    above: Fraction, category: GovernedPaperOwnHistoryCategory
) -> None:
    """The mark of a 5-unit short takes the whole equity an hour before a midnight, or 5 more, or all but 5e-18 of it."""

    base = worlds.World(days=3, rates=(worlds.FLAT, worlds.CARRY, worlds.d(0), worlds.FLAT), quantity=F(5), atr=F(60))
    cash = sum((item[2] for item in Oracle(base).cash if item[0] <= G + DAY), F(base.initial_equity))
    evidence = history(replace(base, extra_marks=((G + DAY - HOUR, cash / 5 + above),)))
    assert F(evidence.days[1].opening_nav_lower) == F(evidence.days[1].opening_nav_upper) == -5 * above  # type: ignore[arg-type]
    sharpe = evidence.readings[-1].quantity("sharpe_30d")
    reason = "own_nav_not_positive" if category is UNDEFINED else "fewer_than_30_completed_utc_days"
    assert (sharpe.category, sharpe.observations, sharpe.reason) == (category, 2, reason)
    (breach,) = evidence.transitions
    assert (breach.time_ns, breach.state) == (G + DAY - HOUR + SECOND, STATE.DISABLED)
    fall = next(item for item in evidence.rebalances if item.effective_from_ns == breach.time_ns).quantity("drawdown")
    assert (F(fall.lower) >= 1) is (category is UNDEFINED)  # type: ignore[arg-type]


def test_a_day_that_waits_for_a_settlement_is_unproven_not_insufficient() -> None:
    delayed = worlds.trading(4, ((1, 1),), settle_delay_ns=HOUR)  # a position over the first midnight
    evidence = history(delayed)
    assert evidence.days[1].known_from_ns == G + DAY + HOUR  # booked at its liability, known with its final rate
    assert evidence.days[2].known_from_ns == G + 2 * DAY
    assert midnight(evidence, 1).quantity("sharpe_30d").category is INSUFFICIENT  # the day ends in a later phase
    assert (
        midnight(evidence, 1).quantity("drawdown").category is MISSING
    )  # but the settlement of this instant is unknown
    day = own._DAY_NS  # noqa: SLF001
    states = {item.effective_from_ns - G: item.proven for item in evidence.state_spans}
    assert (states[day], states[day + HOUR]) == (False, True)


# --- signal population (P-1, FA-1) ---------------------------------------------------------------------------------------------------


def test_every_scheduled_evaluation_is_a_member_whatever_became_of_it() -> None:
    evidence = history(STEADY)
    run = worlds.dataset_and_run(STEADY).run
    assert [item.decision_sequence for item in evidence.evaluations] == [
        item.decision_sequence for item in run.decisions
    ]
    assert {item.action for item in evidence.evaluations} >= {"SHORT", "EXIT", "NO_ACTION"}
    reading = evidence.readings[-1]
    window = [item for item in run.decisions if reading.time_ns - 30 * DAY < item.decision_time_ns <= reading.time_ns]
    assert reading.quantity("signal_coefficient_of_variation_30d").observations == len(window) == 90
    refused = derived(STEADY, entry_refused_decision_sequences=(0, 2, 4))
    assert refused.evaluations == evidence.evaluations  # a refused entry stays in the population
    assert refused.trades != evidence.trades


def test_rates_published_together_are_one_evaluation_and_a_late_one_comes_at_its_own_coordinate() -> None:
    """The scalar is the mean of the latest 2 visible rates. The rate of window 3 is published in its turn, together with the
    rate of window 4, or an hour after it."""

    rates = tuple(worlds.d(F(units, 10**5)) for units in (3, 4, 5, 7, 11, 13))
    world = worlds.World(days=3, rates=rates, lookback=2)
    third, fourth = worlds.decision_ns(3), worlds.decision_ns(4)

    def scalars(*published: tuple[int, int]) -> dict[int, str | None]:
        return {item.time_ns: item.scalar for item in history(replace(world, published=published)).evaluations}

    in_turn = scalars()
    assert (in_turn[third], in_turn[fourth]) == (str(F(6, 10**5)), str(F(9, 10**5)))
    together = scalars((3, fourth))
    assert together == {at: value for at, value in in_turn.items() if at != third}
    late = scalars((3, fourth + HOUR))
    # the evaluation before it read windows 2 and 4, and keeps that
    assert late == {**together, fourth: str(F(8, 10**5)), fourth + HOUR: str(F(9, 10**5))}


@pytest.mark.parametrize(
    ("units", "variation"),
    [({40: 1}, F(2610, 89)), ({40: 1, 41: 1, 50: -1, 60: -1}, None)],
    ids=["rendered_zero_but_positive", "rendered_positive_but_zero"],
)
def test_the_exact_mean_decides_where_its_rendering_says_the_opposite(
    units: dict[int, int], variation: Fraction | None
) -> None:
    """A mean of 3 rates of 1e-18 has more digits than the decision record keeps. ``variation`` is the exact square."""

    rates = tuple(worlds.d(F(units.get(k, 0), 10**18)) for k in range(99))
    world = worlds.World(days=33, rates=rates, lookback=3)
    evidence, decisions = history(world), worlds.dataset_and_run(world).run.decisions
    exact = sum(F(item.scalar) for item in evidence.evaluations[-90:])  # type: ignore[arg-type]
    rendered = sum(F(item.feature_mean) for item in decisions[-90:])  # type: ignore[arg-type]
    found = evidence.readings[-1].quantity("signal_coefficient_of_variation_30d")
    if variation is None:
        assert exact == 0 < rendered
        assert (found.category, found.reason) == (UNDEFINED, "signal_mean_not_positive")
    else:
        assert rendered == 0 < exact
        inside(found, root(variation))


def test_an_evaluation_without_a_full_window_blocks_while_it_is_inside_the_30_days() -> None:
    world = replace(worlds.World(days=33), lookback=3)
    evidence = history(world)
    assert [item.scalar for item in evidence.evaluations[:3]] == [None, None, str(F(worlds.FLAT))]
    last = world.end_ns
    blocked = [item for item in evidence.readings if item.time_ns < worlds.decision_ns(1) + 30 * DAY]
    assert {item.quantity("signal_coefficient_of_variation_30d").category for item in blocked} == {UNDEFINED}
    assert {item.check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status for item in blocked} == {BLOCKED}  # never excepted
    free = [item for item in evidence.readings if worlds.decision_ns(1) + 30 * DAY <= item.time_ns < last]
    assert free
    # half open: at exactly 30 days the last undefined evaluation has left
    assert {item.quantity("signal_coefficient_of_variation_30d").category for item in free} == {DEFINED}
    assert free[0].time_ns == worlds.decision_ns(1) + 30 * DAY


@pytest.mark.parametrize(
    ("rates", "reason"),
    [((worlds.FADE,), "signal_mean_not_positive"), ((worlds.CARRY, worlds.FADE), "signal_mean_not_positive")],
)
def test_a_mean_that_is_not_positive_is_undefined_and_is_never_made_positive(rates: tuple, reason: str) -> None:
    world = worlds.World(days=3, rates=rates * 5)
    reading = history(world).readings[7 if len(rates) == 2 else -1]
    assert reading.quantity("signal_coefficient_of_variation_30d").category is UNDEFINED
    assert reading.quantity("signal_coefficient_of_variation_30d").reason == reason


def test_one_evaluation_is_not_enough_and_a_constant_signal_is_perfectly_stable() -> None:
    evidence = history(worlds.World(days=3))
    first, second = evidence.readings[:2]
    assert first.quantity("signal_coefficient_of_variation_30d").reason == "fewer_than_2_strategy_evaluations"
    assert first.check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is BLOCKED
    assert second.quantity("signal_coefficient_of_variation_30d").lower == worlds.d(0)
    assert second.check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is OPEN


# --- drawdown (P-5) --------------------------------------------------------------------------------------------------------------


def spiked_to(limit: Fraction) -> worlds.World:
    """A 5-unit short whose mark, an hour into its second window, puts the own NAV exactly ``limit`` below its peak."""

    base = worlds.trading(4, ((1, 1),), quantity=F(5), atr=F(60))
    at = G + 2 * WINDOW + 7 * HOUR
    oracle = Oracle(base)
    nav = oracle.nav(at)
    peak = max(oracle.nav(item) for item in {G, *(item[0] for item in oracle.cash)} if item <= at)
    return replace(base, extra_marks=((at, 100 + (nav - (1 - limit) * peak) / 5),))


@pytest.mark.parametrize("below", [F(0), F(1, 10**18)], ids=["exactly", "one_unit_below"])
def test_exactly_5_percent_disables_and_one_price_unit_less_does_not(below: Fraction) -> None:
    exact = spiked_to(F(1, 20))
    ((at, price),) = exact.extra_marks
    evidence = history(replace(exact, extra_marks=((at, price - below),)))
    if below:
        assert not evidence.transitions
        return
    assert transitions(evidence) == [(at + SECOND - G, "FUNDING", STATE.DISABLED, 1)]
    reading = next(item for item in evidence.rebalances if item.trigger is TRIGGER.EDGE_STATE_TRANSITION)
    assert reading.quantity("drawdown").lower == worlds.d(F(1, 20)) == reading.quantity("drawdown").upper
    # a proven refusal, although the Sharpe ratio is a covered missing reading all along
    assert reading.quantity("sharpe_30d").category is INSUFFICIENT
    assert reading.check(CHECK.EDGE_STATE_ENABLED) == own.GovernedPaperOwnHistoryCheck(
        CHECK.EDGE_STATE_ENABLED, FAIL, (), "edge_state_disabled"
    )


def test_without_a_source_no_nav_is_verified_and_no_fall_of_it_disables_anything() -> None:
    """RD-9 needs two verified NAVs. The engine books the same breach either way; without a source nobody can say that it
    booked every settlement and every mark, so there is no bound, no state, no episode and no refusal."""

    for fall in (F(1, 20), F(1, 2)):
        evidence = derived(spiked_to(fall), GovernedPaperOwnHistoryContext())
        assert evidence.qualification_admission == "no_own_history_source_supplied"
        assert not evidence.transitions and not evidence.completions
        assert {item.state for item in evidence.state_spans} == {STATE.STATE_NOT_ESTABLISHED}
        without_a_source((*evidence.readings, *evidence.rebalances))
        for reading in evidence.readings:
            assert (reading.quantity("drawdown").lower, reading.quantity("drawdown").upper) == (None, None)


PEAK_AT, FALL_AT = G + 2 * WINDOW + 3 * HOUR, G + 2 * WINDOW + 7 * HOUR
FELL = FALL_AT + SECOND  # the mark of the fall becomes visible and is the NAV of that instant


@functools.cache
def peaked(limit: Fraction = F(1, 20), beside: Fraction = F(0)) -> worlds.World:
    """A 5-unit short that first gains 100 at a mark of 80 and four hours later stands exactly ``limit`` below that peak, or
    ``beside`` of a price away from it."""

    base = replace(worlds.trading(4, ((1, 1),), quantity=F(5), atr=F(60)), extra_marks=((PEAK_AT, F(80)),))
    peak = Oracle(base).nav(PEAK_AT + SECOND)
    return replace(base, extra_marks=((PEAK_AT, F(80)), (FALL_AT, 80 + limit * peak / 5 + beside)))


def fall_of(evidence: GovernedPaperOwnHistoryEvidence) -> tuple | None:
    """What the reading of the disabling transition shows of the drawdown, or None without one."""

    found = [item for item in evidence.rebalances if item.state is STATE.DISABLED]
    if not found:
        return None
    shown = found[0].quantity("drawdown")
    return found[0].time_ns - G, shown.category, shown.lower, shown.upper


BREACHED = [(FELL - G, "FUNDING", STATE.DISABLED, 1)]
FIVE = worlds.d(F(1, 20))


@pytest.mark.parametrize(
    ("gaps", "shown"),
    [
        ((), (DEFINED, FIVE, FIVE)),
        # an incomplete stretch between two verified NAVs takes the exact drawdown away and nothing from the bound
        (((MARKS, PEAK_AT + 2 * SECOND, FALL_AT - 1),), (MISSING, FIVE, None)),
        # a stretch without a position moves no NAV, whatever its marks and rates were
        (((MARKS, G + 5, G + WINDOW), (FUNDING_SERIES, G + 5, G + WINDOW)), (DEFINED, FIVE, FIVE)),
        (((MARKS, PEAK_AT, PEAK_AT + 2 * SECOND),), None),  # only the NAV of now
        (((MARKS, FALL_AT, FELL + 1),), None),  # only the peak
        (((MARKS, PEAK_AT, PEAK_AT + 2 * SECOND), (MARKS, FALL_AT, FELL + 1)), None),  # neither
        (((FUNDING_SERIES, PEAK_AT + 2 * SECOND, PEAK_AT + 2 * SECOND + 1),), None),  # a settlement may be missing now
    ],
    ids=["whole", "gap_between", "gap_while_flat", "peak_open", "fall_open", "both_open", "funding_open"],
)
def test_a_breach_needs_the_nav_of_now_and_an_earlier_one_each_verified(gaps: tuple, shown: tuple | None) -> None:
    world = peaked()
    evidence = derived(world, covered(world, *gaps))
    assert transitions(evidence) == ([] if shown is None else BREACHED)
    assert fall_of(evidence) == (None if shown is None else (FELL - G, *shown))
    last = evidence.readings[-1]
    if shown is not None:
        assert last.check(CHECK.EDGE_STATE_ENABLED).status is FAIL
        return
    # nothing is refused, nothing is passed, and no episode has been counted
    assert last.check(CHECK.EDGE_STATE_ENABLED).status is BLOCKED
    assert (last.state, last.state_proven) == (STATE.STATE_NOT_ESTABLISHED, False)
    assert {item.quantity("drawdown").category for item in evidence.readings if item.time_ns > FELL} == {MISSING}


def test_the_bound_beside_a_missing_drawdown_is_that_of_the_verified_navs_alone() -> None:
    """An uncovered mark leaves the NAV unverified until the next mark. Where that was the peak, the bound is the fall from
    the highest of all the other NAVs; where it was the fall, it is still that from the peak. The highest own NAV is no
    bound of its own."""

    world, oracle = peaked(), Oracle(peaked())
    end = oracle.nav(world.end_ns)
    instants = {G, *(item[0] for item in oracle.cash), *(item[0] for item in oracle.marks)}
    peak, following = PEAK_AT + SECOND, G + 3 * WINDOW + 2 * SECOND
    for gap, unverified, of_the_peak in (
        ((MARKS, PEAK_AT, PEAK_AT + 2 * SECOND), range(peak, FELL), False),
        ((MARKS, FALL_AT, FELL + 1), range(FELL, following), True),
    ):
        shown = derived(world, covered(world, gap)).readings[-1].quantity("drawdown")
        highest = max(oracle.nav(item) for item in instants if item not in unverified)
        assert (highest == oracle.nav(peak)) is of_the_peak
        proven = 1 - end / highest
        assert (shown.category, shown.upper) == (MISSING, None) and proven > 0
        assert F(shown.lower) <= proven < F(shown.lower) + F(1, 10**18)  # type: ignore[arg-type]
    none = derived(world, covered(world, (FUNDING_SERIES, PEAK_AT, PEAK_AT + 1))).readings[-1].quantity("drawdown")
    assert (none.category, none.lower, none.upper) == (MISSING, None, None)


def test_a_peak_that_is_verified_later_raises_the_bound_from_then_on_and_never_before() -> None:
    """The marks between the peak and the fall stay uncovered, so there is a bound and no exact drawdown. The mark of the
    peak itself is covered at once, never, or a day after the fall: until then every reading is that of never."""

    world, known = peaked(), G + 2 * DAY + HOUR
    live = tuple(item for item in worlds.live_segments(G - DAY, world.end_ns) if item[0] is not MARKS)
    stated = (*live, (MARKS, G - DAY, PEAK_AT, G - DAY), (MARKS, FALL_AT - 1, world.end_ns, FALL_AT - 1))
    of_the_peak = (MARKS, PEAK_AT, PEAK_AT + 2 * SECOND)
    never = derived(world, worlds.context_of(world, stated))
    at_once = derived(world, worlds.context_of(world, (*stated, (*of_the_peak, PEAK_AT))))
    later = derived(world, worlds.context_of(world, (*stated, (*of_the_peak, known))))
    seen = [0, 0]
    for low, high, found in zip(never.readings, at_once.readings, later.readings, strict=True):
        bounds = [item.quantity("drawdown") for item in (low, high, found)]
        assert bounds[2] == bounds[found.time_ns >= known]
        if found.time_ns > FELL:
            assert bounds[0].category is bounds[1].category is MISSING
            assert F(bounds[0].lower) < F(bounds[1].lower)  # type: ignore[arg-type]
            seen[found.time_ns >= known] += 1
    assert min(seen) > 1
    assert (transitions(never), transitions(at_once)) == ([], BREACHED)
    assert transitions(later) == [(known - G, "FUNDING", STATE.DISABLED, 1)]
    assert later.transitions[0].cause == "disable_condition_known_later"


@pytest.mark.parametrize("whole", [True, False], ids=["exact", "bound"])
def test_a_pair_of_navs_breaches_at_exactly_5_percent_and_not_one_price_unit_before_it(whole: bool) -> None:
    unit = F(1, 10**18)

    def of(world: worlds.World) -> GovernedPaperOwnHistoryEvidence:
        gap = () if whole else ((MARKS, PEAK_AT + 2 * SECOND, FALL_AT - 1),)
        return derived(world, covered(world, *gap))

    assert transitions(of(peaked(beside=-unit))) == []
    assert transitions(of(peaked())) == transitions(of(peaked(beside=unit))) == BREACHED
    # a NAV at or below zero is a fall of everything: the bound says so and never more
    for limit in (F(1), F(11, 10)):
        found = fall_of(of(peaked(limit)))
        assert found is not None and found[0] == FELL - G
        assert found[2] == (worlds.d(limit) if whole else worlds.d(1))


def test_a_fall_is_proven_when_its_source_is_and_a_revocation_undoes_no_proof() -> None:
    """The approval one nanosecond before the fall, at it, after it and long after its end; the revocation likewise."""

    world = peaked()
    segments = worlds.live_segments(G - DAY, world.end_ns)
    recovered = G + 2 * DAY + 5 * HOUR
    for approved, at, cause in (
        (FELL - 1, FELL, "drawdown_at_or_above_the_family_limit"),
        (FELL, FELL, "drawdown_at_or_above_the_family_limit"),
        (FELL + 1, FELL + 1, "drawdown_at_or_above_the_family_limit"),
        (recovered, recovered, "disable_condition_known_later"),
    ):
        evidence = derived(world, worlds.context_of(world, segments, approval_time_ns=approved))
        assert transitions(evidence) == [(at - G, "FUNDING", STATE.DISABLED, 1)]
        assert evidence.transitions[0].cause == cause
        without_a_source(tuple(item for item in evidence.readings if item.time_ns < at))
    assert not derived(world, after_a_revocation(world, FELL)).transitions
    kept = derived(world, after_a_revocation(world, FELL + 1))
    assert transitions(kept) == BREACHED
    for reading in kept.readings:
        if reading.time_ns > FELL:  # the source is gone and the proven state is not
            assert {item.category for item in reading.quantities} == {MISSING}
            assert (reading.state, reading.check(CHECK.EDGE_STATE_ENABLED).status) == (STATE.DISABLED, FAIL)


def test_a_nav_that_waits_for_its_final_rate_breaches_when_the_rate_is_published_and_not_before() -> None:
    """RD-8 and FA-2. The settlement of 08:00 of day 1 is booked there; its final rate comes three hours later. A mark in
    between takes the NAV 5 percent and more below its peak. The decision at the publication reads the state it proves."""

    liability = G + 4 * WINDOW
    published, fall = liability + 3 * HOUR, liability + HOUR
    rates = (worlds.FLAT, worlds.FLAT, worlds.CARRY, worlds.CARRY, worlds.CARRY, worlds.FLAT)
    base = worlds.World(days=4, rates=rates, quantity=F(5), atr=F(60), extra_marks=((fall, F(205)),))
    prompt, late = history(base), history(replace(base, published=((3, published),)))
    assert transitions(prompt) == [(fall + SECOND - G, "FUNDING", STATE.DISABLED, 1)]
    assert transitions(late) == [(published - G, "FUNDING", STATE.DISABLED, 1)]
    waiting = [item for item in late.readings if liability <= item.time_ns < published]
    at_the_midnight = midnight(late, 1)
    assert not waiting and at_the_midnight.state is STATE.STATE_NOT_ESTABLISHED
    reading = next(item for item in late.readings if item.time_ns == published)
    assert (reading.state, reading.check(CHECK.EDGE_STATE_ENABLED).status) == (STATE.DISABLED, FAIL)
    # the same rate one nanosecond later: the state changes there, and nothing before it does
    later = history(replace(base, published=((3, published + 1),)))
    assert transitions(later) == [(published + 1 - G, "FUNDING", STATE.DISABLED, 1)]
    cut = published - published % DAY
    assert [item for item in later.readings if item.time_ns < cut] == [
        item for item in late.readings if item.time_ns < cut
    ]


@pytest.mark.parametrize("place", [95, 122], ids=["first_fall", "second_fall"])
def test_a_fall_that_nobody_verifies_opens_no_episode_and_locks_nothing(place: int) -> None:
    """The mark behind one of the two falls of 30 days is not covered. The other one is an episode like before, and neither a
    second one nor a quarantine comes out of the pair."""

    at = G + place * WINDOW - HOUR
    evidence = derived(SPIKED, covered(SPIKED, (MARKS, at, at + 2 * SECOND)))
    whole = transitions(history(SPIKED))
    disabled = [item for item in transitions(evidence) if item[2] is STATE.DISABLED]
    assert [item[3] for item in disabled] == [1]
    assert STATE.QUARANTINE not in {item[2] for item in transitions(evidence)}
    if place == 122:  # noqa: PLR2004 - everything up to the uncovered fall is what it was
        assert transitions(evidence) == whole[:4] and whole[4][2] is STATE.QUARANTINE
        last = evidence.readings[-1]
        assert (last.state_proven, last.check(CHECK.EDGE_STATE_ENABLED).status) == (False, BLOCKED)
    else:  # the later fall is now the first episode
        assert disabled[0][0] == whole[4][0]


def test_a_stale_mark_ends_every_exact_drawdown_for_good_but_not_a_later_proven_breach() -> None:
    held = (worlds.FLAT, worlds.CARRY, worlds.CARRY, *(worlds.FLAT,) * 4, worlds.CARRY, *(worlds.FLAT,) * 10)
    world = worlds.World(  # the mark of window 2 is 9 h old, so stale, until the one 4 h into window 3
        days=6,
        rates=held,
        no_mark=frozenset({3}),
        extra_marks=((G + 3 * WINDOW + 4 * HOUR, F(100)),),
        quantity=F(5),
        atr=F(60),
        initial_equity=7_000,  # so that no drawdown is a finite decimal
    )
    evidence = history(world)
    assert evidence.readings[2].quantity("drawdown").category is DEFINED
    later = [item for item in evidence.readings if item.time_ns > G + 4 * WINDOW]
    assert {item.quantity("drawdown").category for item in later} == {MISSING}
    oracle = Oracle(world)
    for item in later:  # the bound that the valued points prove stays visible
        shown, valued = item.quantity("drawdown"), {G, *(entry[0] for entry in oracle.cash if entry[0] <= item.time_ns)}
        proven = 1 - oracle.nav(item.time_ns) / max(oracle.nav(at) for at in valued)
        assert shown.upper is None and proven > 0
        assert F(shown.lower) <= proven < F(shown.lower) + F(1, 10**18)  # type: ignore[arg-type]
    assert not evidence.transitions
    # a decision inside the stretch has no NAV, so it has no bound either
    blind = G + 3 * WINDOW + 2 * HOUR
    unvalued = next(item for item in history(replace(world, published=((2, blind),))).readings if item.time_ns == blind)
    assert unvalued.quantity("drawdown") == own.GovernedPaperOwnHistoryQuantity(
        "drawdown", MISSING, 0, None, None, own.GOVERNED_PAPER_OWN_HISTORY_NOT_PROVEN
    )
    spike = replace(world, extra_marks=(*world.extra_marks, (G + 9 * WINDOW - HOUR, F(220))))
    assert [item[2] for item in transitions(history(spike))] == [STATE.DISABLED]


def test_the_peak_is_never_reset_and_a_recovered_nav_recovers_the_score() -> None:
    evidence = history(SPIKED)
    states = [item[2] for item in transitions(evidence)]
    assert states == [STATE.ACTIVE, STATE.DISABLED, STATE.WARNING, STATE.ACTIVE, STATE.QUARANTINE]
    disabled, recovered = evidence.transitions[1], evidence.transitions[2]
    # the settlement of 16:00 is unknown for 10 s and restarts the proof, which then needs its whole 48 hours
    assert disabled.time_ns == G + 95 * WINDOW - HOUR + SECOND
    assert recovered.time_ns == G + 95 * WINDOW + 10 * SECOND + 48 * HOUR
    assert (recovered.phase, evidence.transitions[3].phase) == ("FUNDING", "DECISION")
    assert evidence.transitions[3].time_ns == recovered.time_ns  # a later coordinate of the same instant
    assert evidence.readings[-1].quantity("edge_health").category is DEFINED
    assert evidence.readings[-1].check(CHECK.EDGE_HEALTH_AT_LEAST_0_70).status is PASS  # and still quarantined
    assert evidence.readings[-1].check(CHECK.EDGE_STATE_ENABLED).reason == "edge_state_quarantine"


def test_a_score_below_0_30_disables_and_recovers_after_48_hours_at_0_40() -> None:
    evidence = history(FADING)
    assert [item[2] for item in transitions(evidence)] == [STATE.WARNING, STATE.DISABLED, STATE.WARNING]
    assert evidence.transitions[1].cause == "edge_health_below_0_30"
    disabled = next(
        item
        for item in evidence.rebalances
        if item.trigger is TRIGGER.EDGE_STATE_TRANSITION and item.state is STATE.DISABLED
    )
    assert F(disabled.quantity("edge_health").upper) < F(3, 10)  # type: ignore[arg-type]
    assert disabled.check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is FAIL
    proof = evidence.transitions[2].time_ns - 48 * HOUR
    before = [item for item in evidence.trades if item.closed_at_ns + 30 * DAY == proof]
    assert len(before) == 1  # the proof starts when the tenth trade leaves the window and the component turns neutral


def test_a_score_below_0_30_that_is_known_only_later_disables_then_although_it_has_recovered() -> None:
    """A gap in the funding capture is closed an hour after the edge would have begun its recovery. Until then nobody knows
    a score, from then on everybody knows that it was below 0.30."""

    whole = history(FADING)
    fell, proof = whole.transitions[1].time_ns, whole.transitions[2].time_ns - 48 * HOUR
    known, gap = proof + HOUR, (FUNDING_SERIES, G + 20 * DAY, G + 20 * DAY + 1)
    assert G + 30 * DAY < fell < proof
    evidence = derived(FADING, covered(FADING, gap, known=known))
    assert transitions(evidence) == [
        (known - G, "FUNDING", STATE.DISABLED, 1),
        (known - G + 48 * HOUR, "FUNDING", STATE.WARNING, None),
    ]
    assert evidence.transitions[0].cause == "disable_condition_known_later"
    spans = [(item.effective_from_ns - G, item.state, item.proven) for item in evidence.state_spans]
    assert spans[-4][0] < 12 * DAY and spans[-4][1:] == (STATE.STATE_NOT_ESTABLISHED, True)
    assert spans[-3:] == [
        (30 * DAY + 1, STATE.STATE_NOT_ESTABLISHED, False),  # before the first full window the gap can hide nothing
        (known - G, STATE.DISABLED, True),
        (known - G + 48 * HOUR, STATE.WARNING, True),
    ]


# --- hit rate (P-6) ----------------------------------------------------------------------------------------------------------------


def test_fees_turn_a_positive_gross_into_a_counted_non_win() -> None:
    evidence = history(worlds.trading(4, ((0, 1), (2, "0.05"))))
    assert [item.win for item in evidence.trades] == [True, False]
    assert F(evidence.trades[1].realized_net_upper) < 0
    last = evidence.readings[-1].quantity("hit_rate_30d")
    assert (last.observations, last.lower) == (2, worlds.d(F(1, 2)))


def test_a_zero_net_trade_is_a_counted_non_win() -> None:
    rate = F(2, 1000)  # the settlement of window 1 pays the short 5 units of the mark at that rate
    base = worlds.World(
        days=2, rates=(worlds.CARRY, worlds.d(rate), worlds.FLAT), quantity=F(5), depth=F(500_000), atr=F(20)
    )
    settled = G + 2 * WINDOW - SECOND * 2  # the last mark before the settlement values it and nothing else

    def paid(price: Fraction) -> worlds.World:
        return replace(base, extra_marks=((settled, price),))

    missing = -sum((item[2] for item in Oracle(paid(F(100))).cash), F(0))
    price = 100 + missing / (5 * rate)
    assert price != 100
    for shift, win in ((F(0), False), (F(1, 10**18), True)):
        evidence = history(paid(price + shift))
        (trade,) = evidence.trades
        assert trade.win is win
        assert (F(trade.realized_net_lower) == 0) and (F(trade.realized_net_upper) == 0) is not win
        rate_read = evidence.readings[-1].quantity("hit_rate_30d")
        assert (rate_read.observations, rate_read.lower) == (1, worlds.d(int(win)))


def test_the_partial_fills_of_one_excursion_are_one_trade() -> None:
    """FA-15. The entry fills 5 of 7 units and the first exit 2 of those 5: three fills, one trade and one exact net."""

    world = worlds.trading(3, ((0, 1),), depths=((1, F(250)), (2, F(100))))
    evidence = history(world)
    assert [(item.requested_quantity, item.fill_fraction) for item in evidence.orders] == [
        ("7", "5/7"),
        ("5", "2/5"),
        ("3", "1"),
    ]
    (trade,) = evidence.trades
    net = sum((item[2] for item in Oracle(world).cash), F(0))
    assert F(trade.realized_net_lower) <= net <= F(trade.realized_net_upper)
    counts = [item.quantity("hit_rate_30d").observations for item in evidence.readings]
    assert counts == [0] * 3 + [1] * (len(counts) - 3)  # none until the last of the three fills


def test_a_late_settlement_keeps_a_closed_trade_unknown_until_its_publication() -> None:
    """FA-17 and FA-2. The settlement of window 2 is published only after the decision that follows the close."""

    close, following = worlds.decision_ns(3) + BOOK, worlds.decision_ns(4)
    world = worlds.trading(4, ((1, 1), (6, 1)), published=((2, following + HOUR),))
    evidence = history(world)
    trade = evidence.trades[0]
    assert (trade.closed_at_ns, trade.known_from_ns) == (close, following + HOUR)
    read = {item.time_ns: item.quantity("hit_rate_30d") for item in evidence.readings}
    assert (read[following].category, read[following].observations) == (MISSING, 1)  # a member that blocks
    assert (read[following + HOUR].category, read[following + HOUR].observations) == (DEFINED, 1)
    # whether it is published then or an hour later still, no reading before that instant differs
    later = history(replace(world, published=((2, following + 2 * HOUR),)))
    before = [item for item in evidence.readings if item.time_ns < following + HOUR]
    assert before == [item for item in later.readings if item.time_ns < following + HOUR]
    assert len(before) == 4


def test_ten_known_trades_replace_the_neutral_component() -> None:
    evidence = history(FADING)
    counts = {}
    for item in evidence.rebalances:
        if item.quantity("edge_health").category is DEFINED:
            counts.setdefault(item.quantity("hit_rate_30d").observations, item)
    with localcontext() as context:
        context.prec = 60
        for total in (9, 10):
            reading = counts[total]
            inside(
                reading.quantity("edge_health"),
                Oracle(FADING).health(reading.time_ns, (reading.time_ns - 1 - G) // DAY),
            )
    assert counts[9].check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is PASS
    assert counts[10].quantity("hit_rate_30d").lower == worlds.d(0)


# --- submissions (P-4, D4, D5) ---------------------------------------------------------------------------------------------------------


def rates_of(evidence: GovernedPaperOwnHistoryEvidence) -> list[Fraction | None]:
    return [None if item.fill_fraction is None else F(item.fill_fraction) for item in evidence.orders]


def test_the_fill_rates_are_equal_weighted_exact_and_only_over_submitted_orders() -> None:
    # five refused entries never cross the boundary; the depth of two books fills 2 percent of 175 of 7 units
    world = worlds.trading(8, worlds.every_other(0, 11, 1), depths=((1, F(175)), (7, F(175))))
    evidence = derived(world, entry_refused_decision_sequences=(2, 4))
    submitted = rates_of(evidence)
    assert submitted[:6] == [F(1, 2), F(1), F(1, 2), F(1), F(1), F(1)]
    assert [item.submission_sequence for item in evidence.orders] == list(range(len(evidence.orders)))
    assert len({item.order_id for item in evidence.orders}) == len(evidence.orders)
    assert len({item.submission_id for item in evidence.orders}) == len(evidence.orders)
    for item in evidence.orders:
        assert F(item.filled_quantity) == F(item.fill_fraction) * F(item.requested_quantity)  # type: ignore[arg-type]
    expected = {}
    for index, item in enumerate(evidence.orders):
        expected[item.submitted_at_ns] = index
    for reading in evidence.readings:
        members = [item for item in evidence.orders if item.submitted_at_ns < reading.time_ns]
        for size, name in ((10, "fill_rate_10"), (20, "fill_rate_20")):
            quantity = reading.quantity(name)
            assert quantity.observations == min(len(members), size)
            if len(members) >= size:
                inside(quantity, sum((F(item.fill_fraction) for item in members[-size:]), F(0)) / size)  # type: ignore[arg-type]
            else:
                assert quantity.category is INSUFFICIENT


def test_a_clamped_close_is_measured_against_what_it_requested() -> None:
    """FA-11. The exit of decision 1 meets no book, so decision 2 wants 7 units long from 7 units short. The engine clamps
    that to closing: 3.5 units fill one half of the 7 it asked for, not one quarter of the 14 between the two positions."""

    rates = (worlds.CARRY, worlds.FADE, worlds.FADE, worlds.FLAT)
    world = worlds.World(days=3, rates=rates, no_book=frozenset({2}), depths=((3, F(175)),))
    intent = worlds.outcome_of(world).intents[2]
    assert intent.close_only_clamped is True
    assert F(intent.target_quantity) - F(intent.actual_quantity) == 14
    assert [(item.requested_quantity, item.fill_fraction) for item in history(world).orders] == [
        ("7", "1"),
        ("7", "0"),
        ("7", "1/2"),
        ("7/2", "1"),
    ]


def filling(entries: tuple[Fraction, ...], days: int) -> worlds.World:
    """Back-to-back trips whose entry ``i`` fills ``entries[i]`` of its 7 units and whose exits fill in full. An entry of 0
    meets a book it cannot fill at all: one submitted order of nothing, which leaves no exit behind."""

    trips = worlds.every_other(0, len(entries), 1)
    empty = F(1, 10**17)
    depths = tuple((k + 1, item * 7 * 50 or empty) for (k, _), item in zip(trips, entries, strict=True))
    return worlds.trading(days, trips, depths=depths)


BESIDE = F(1, 10**9)
CLASS = own.GovernedPaperExecutionClass


@pytest.mark.parametrize(
    ("entry", "status", "found"),
    [
        (F(4, 5) + BESIDE, PASS, CLASS.OPTIMAL),
        (F(4, 5), PASS, CLASS.DEGRADED),  # 0.90 separates two allowed classes and refuses nothing
        (F(4, 5) - BESIDE, PASS, CLASS.DEGRADED),
        (F(2, 5) + BESIDE, PASS, CLASS.DEGRADED),
        (F(2, 5), FAIL, CLASS.IMPAIRED),  # exactly 0.70 is in the refused class
        (F(2, 5) - BESIDE, FAIL, CLASS.IMPAIRED),
        (F(1, 1000), FAIL, CLASS.IMPAIRED),
    ],
)
def test_the_activation_fill_leg_needs_strictly_more_than_0_70_over_20_orders(
    entry: Fraction, status: GovernedPaperOwnHistoryCheckStatus, found: own.GovernedPaperExecutionClass
) -> None:
    evidence = history(filling((entry,) * 10, 8))
    last = evidence.readings[-1]
    inside(last.quantity("fill_rate_20"), (entry + 1) / 2)
    assert last.check(CHECK.FILL_RATE_20).status is status
    assert last.check(CHECK.FILL_RATE_20).execution_class is found
    leg = activation.governed_paper_fill_rate_activation_leg(last.check(CHECK.FILL_RATE_20), ())
    assert (leg.status.value, leg.execution_class) == (status.value, found)
    # the entry veto over 10 orders is another comparison with another limit, and it has no class
    assert last.check(CHECK.FILL_RATE_10).status is PASS
    assert last.check(CHECK.FILL_RATE_10).execution_class is None


@pytest.mark.parametrize(
    ("beside", "found"), [(BESIDE, CLASS.IMPAIRED), (F(0), CLASS.IMPAIRED), (-BESIDE, CLASS.HALTED)], ids=str
)
def test_a_fill_rate_of_exactly_one_half_is_impaired_and_below_it_halted(
    beside: Fraction, found: own.GovernedPaperExecutionClass
) -> None:
    """Eight entries of nothing, six that fill 4 orders' worth and six full exits: 10 of 20. Both classes refuse."""

    entries = (*[F(0)] * 8, F(1), F(1), F(1), F(1, 2), F(1, 4), F(1, 4) + beside)
    evidence = history(filling(entries, 10))
    assert len(evidence.orders) == 20
    checks = [item.check(CHECK.FILL_RATE_20) for item in evidence.readings]
    inside(evidence.readings[-1].quantity("fill_rate_20"), F(1, 2) + beside / 20)
    assert (checks[-1].status, checks[-1].execution_class) == (FAIL, found)
    # before the twentieth order there is no rate and no class, also where eight empty orders already refuse every completion
    for reading, check in zip(evidence.readings, checks, strict=True):
        if reading.quantity("fill_rate_20").category is not DEFINED:
            assert check.execution_class is None
    assert {item.status for item in checks} == {OPEN, FAIL}


def test_the_execution_class_has_its_four_exact_limits() -> None:
    unit, rated = F(1, 10**40), own.governed_paper_execution_class
    for limit, at, above in (
        (F(9, 10), CLASS.DEGRADED, CLASS.OPTIMAL),
        (F(7, 10), CLASS.IMPAIRED, CLASS.DEGRADED),
        (F(1, 2), CLASS.IMPAIRED, CLASS.IMPAIRED),
    ):
        assert (rated(limit), rated(limit + unit)) == (at, above)
    assert (rated(F(1, 2) - unit), rated(F(0)), rated(F(1))) == (CLASS.HALTED, CLASS.HALTED, CLASS.OPTIMAL)
    assert own.GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED == (CLASS.OPTIMAL, CLASS.DEGRADED)
    for malformed in (F(-1, 10), F(11, 10), 1, 0.9, "9/10", None, True):
        with pytest.raises(GovernedPaperOwnHistoryError, match="fill_rate_malformed$"):
            rated(malformed)  # type: ignore[arg-type]


@pytest.mark.parametrize(("nothing", "status"), [(5, PASS), (6, FAIL)])
def test_the_entry_veto_fails_strictly_below_one_half_of_10_orders(
    nothing: int, status: GovernedPaperOwnHistoryCheckStatus
) -> None:
    # an entry the book cannot fill at all is one submitted order of zero, and it leaves no exit behind
    empty = F(1, 10**17)
    trips = worlds.every_other(0, nothing + 3, 1)
    depths = tuple((k + 1, empty) for k, _ in trips[:nothing])
    evidence = history(worlds.trading(8, trips, depths=depths))
    after = next(item for item in evidence.readings if item.quantity("fill_rate_10").category is DEFINED)
    orders = [item for item in evidence.orders if item.submitted_at_ns < after.time_ns][-10:]
    assert [item.fill_fraction for item in orders] == ["0"] * nothing + ["1"] * (10 - nothing)
    assert {item.outcome for item in orders[:nothing]} == {"REJECTED"}
    assert after.check(CHECK.FILL_RATE_10).status is status


def test_a_refusal_every_completion_shares_is_proven_before_ten_orders_exist() -> None:
    empty = F(1, 10**17)
    trips = worlds.every_other(0, 9, 1)
    world = worlds.trading(8, trips, depths=tuple((k + 1, empty) for k, _ in trips))
    evidence = history(world)
    seen = [(item.quantity("fill_rate_10").observations, item.check(CHECK.FILL_RATE_10)) for item in evidence.readings]
    assert {status.status for count, status in seen if count <= 5} == {OPEN}  # five zeros still allow one half
    assert {status.reason for count, status in seen if count > 5} == {"refused_under_every_completion"}
    assert {status.status for count, status in seen if count > 5} == {FAIL}
    # and a refusal without a rate has no class: 0 is one completion of it and 0.45 another
    of_twenty = [item.check(CHECK.FILL_RATE_20) for item in evidence.readings]
    assert {item.execution_class for item in of_twenty} == {None} and of_twenty[-1].status is FAIL
    # the orders and their ends are the engine's own facts: without any source nothing is defined, and these zeros still refuse
    last = derived(world, GovernedPaperOwnHistoryContext()).readings[-1]
    assert {item.category for item in last.quantities} == {MISSING}
    refused = {CHECK.FILL_RATE_10, CHECK.FILL_RATE_20}
    assert {item.name for item in last.checks if item.status is FAIL} == refused
    assert {item.status for item in last.checks if item.name not in refused} == {BLOCKED}


def test_an_order_left_open_at_the_end_stays_unknown_and_an_extension_only_resolves_it() -> None:
    # every final rate is published 10 s before the next window ends, so the last decision of a day has no book that day
    late = WINDOW - 10 * SECOND
    longer = worlds.trading(6, worlds.every_other(1, 7, 1), settle_delay_ns=late)
    shorter = replace(longer, days=5)
    outcome = worlds.outcome_of(shorter)
    assert outcome.pending_decision_sequence is not None
    part, whole = history(shorter), history(longer)
    pending = part.orders[-1]
    assert (pending.ended_at_ns, pending.known_from_ns) == (None, None)
    assert (pending.filled_quantity, pending.fill_fraction) == (None, None)
    resolved = whole.orders[len(part.orders) - 1]
    names = ("submission_id", "submission_sequence", "submitted_at_ns", "submitted_phase", "requested_quantity")
    assert [getattr(resolved, name) for name in names] == [getattr(pending, name) for name in names]
    assert resolved.order_id != pending.order_id  # the engine's own id names the run, which has grown
    assert (resolved.fill_fraction, resolved.ended_at_ns) == ("1", shorter.end_ns + 11 * SECOND)
    cut = shorter.end_ns
    assert governed_paper_own_history_prefix_digest(part, before_ns=cut) == governed_paper_own_history_prefix_digest(
        whole, before_ns=cut
    )


# --- coverage and knowledge (P-2, FA-2, FA-4, FA-17) --------------------------------------------------------------------------------------


def covered(world: worlds.World, *without: tuple[GovernedPaperOwnHistorySeries, int, int], known: int | None = None):  # noqa: ANN201
    """A source over all of ``world`` except some gaps, which it can close from ``known`` on."""

    segments = []
    for series in GovernedPaperOwnHistorySeries:
        start = G - DAY
        for item, first, last in without:
            if item is series:
                segments.append((series, start, first, start))
                if known is not None:
                    segments.append((series, first, last, known))
                start = last
        segments.append((series, start, world.end_ns, start))
    return worlds.context_of(world, tuple(segments))


def test_a_gap_that_is_never_closed_leaves_the_state_unproven_for_good() -> None:
    at = G + 2 * DAY + 1
    evidence = derived(STEADY, covered(STEADY, (FUNDING_SERIES, at, at + 1)))  # one nanosecond is enough
    assert midnight(evidence, 2) == midnight(history(STEADY), 2)  # the instant before it is still covered
    assert last_before(evidence, at).state_proven
    assert not evidence.transitions
    last = evidence.readings[-1]
    assert not last.state_proven
    assert last.check(CHECK.EDGE_STATE_ENABLED).status is BLOCKED
    name = "signal_coefficient_of_variation_30d"
    inside_window = [item for item in evidence.readings if at < item.time_ns <= at + 30 * DAY]
    assert {item.quantity(name).category for item in inside_window} == {MISSING}
    # the oldest evaluation of the window rests on an input published up to 8 hours before the window
    after = [item for item in evidence.readings if item.time_ns > at + 30 * DAY + 2 * WINDOW]
    assert {item.quantity(name).category for item in after} == {DEFINED}


def test_a_gap_blocks_until_no_evaluation_of_the_window_rests_on_a_rate_from_before_it() -> None:
    """Three rates make an evaluation, so the oldest one in the window can have missed a rate for longer than 30 days."""

    world = worlds.World(days=36, rates=worlds.STEADY, lookback=3)
    at = G + 3 * DAY + 1
    evidence = derived(world, covered(world, (FUNDING_SERIES, at, at + 1)))
    first = {worlds.decision_ns(k): G + max(k - 2, 0) * WINDOW for k in range(world.windows)}
    assert {item.time_ns: item.first_input_event_ns for item in evidence.evaluations} == {
        instant: event for instant, event in first.items() if instant < world.end_ns
    }
    found = {True: 0, False: 0}
    for reading in evidence.readings:
        if reading.time_ns < G + 31 * DAY:
            continue
        oldest = min(event for instant, event in first.items() if instant > reading.time_ns - 30 * DAY)
        blocked = min(oldest, reading.time_ns - 30 * DAY) <= at
        category = reading.quantity("signal_coefficient_of_variation_30d").category
        assert category is (MISSING if blocked else DEFINED), reading.time_ns
        # a closed excursion needs the whole window and nothing before it
        hits = reading.quantity("hit_rate_30d").category
        assert (hits is MISSING) is (reading.time_ns - 30 * DAY <= at), reading.time_ns
        assert reading.quantity("hit_rate_90d").category is MISSING
        found[blocked] += reading.time_ns > at + 30 * DAY
    assert found[True] == 3 and found[False] >= 3  # three more decisions, a whole day of them


def test_a_stretch_without_an_evaluation_is_complete_only_where_no_publication_can_be_missing() -> None:
    """Every publication is one evaluation. The rates of eleven windows all come on day 5, so days 1 to 5 hold none, and one
    that a gap on day 2 may hide would be one more member of every window that still reaches back to it."""

    world = worlds.World(days=34, rates=worlds.STEADY, published=tuple((k, G + 5 * DAY) for k in range(3, 14)))
    at = G + 2 * DAY
    evidence = derived(world, covered(world, (FUNDING_SERIES, at, at + 1)))
    instants = [item.time_ns for item in evidence.evaluations]
    assert not [item for item in instants if G + DAY + 10 * SECOND < item < G + 5 * DAY]
    first = next(item for item in evidence.evaluations if item.time_ns == G + 5 * DAY)
    assert first.first_input_event_ns == G + 13 * WINDOW > at
    seen = {
        reading.time_ns: reading.quantity("signal_coefficient_of_variation_30d").category
        for reading in evidence.readings
        if reading.time_ns - 30 * DAY > G + DAY + 10 * SECOND  # the evaluations before the stretch have left
    }
    assert {category for instant, category in seen.items() if instant - 30 * DAY <= at} == {MISSING}
    assert {category for instant, category in seen.items() if instant - 30 * DAY > at} == {DEFINED}


def test_a_recovery_starts_when_the_last_evaluation_beside_a_gap_has_left_the_window() -> None:
    """The capture misses two hours of the funding series while the edge is flat. The two evaluations whose input may have
    been another one keep the score unknown for 30 days; a breach disables the edge meanwhile. Its 48 hours start at the
    nanosecond the second of them is 30 days old, not at the breach and not at the first complete score."""

    evidence = derived(GAPPED, covered(GAPPED, GAP))
    starts = worlds.decision_ns(10) + 30 * DAY
    assert transitions(evidence) == [
        (88 * WINDOW - HOUR + SECOND, "FUNDING", STATE.DISABLED, 1),
        (starts + 48 * HOUR - G, "FUNDING", STATE.WARNING, None),
        (starts + 48 * HOUR - G, "DECISION", STATE.ACTIVE, None),
    ]
    span = evidence.state_spans[-1]  # the decision of that very instant reads the second of the two
    assert (span.effective_from_ns, span.state, span.proven) == (starts + 48 * HOUR, STATE.ACTIVE, True)
    assert last_before(evidence, starts).quantity("edge_health").category is MISSING
    later = [item for item in evidence.readings if item.time_ns >= starts]
    assert later[0].time_ns == starts
    assert {item.quantity("edge_health").category for item in later} == {DEFINED}
    whole = transitions(history(GAPPED))
    assert (whole[0], whole[1][0]) == (transitions(evidence)[0], 32 * DAY)  # with nothing uncovered: from day 30 on


def after_a_revocation(world: worlds.World, *instants: int) -> GovernedPaperOwnHistoryContext:
    context = worlds.full_context(world)
    revocations = tuple(
        build_governed_paper_own_history_revocation(
            revocation_id=f"r-{index}",
            qualification_digest=context.qualification.qualification_digest,  # type: ignore[union-attr]
            effective_from_ns=at,
            approval_kind=worlds.TEST_ONLY,
            approver_reference="test-only",
        )
        for index, at in enumerate(instants, 1)
    )
    return replace(context, revocations=revocations)


def measured_over(world: worlds.World, context: GovernedPaperOwnHistoryContext) -> tuple:
    """The one measurement behind ``derived(world, context)``, not a second one, and the releases it replayed."""

    seen: list[tuple] = []
    replay = own._History.replay_states  # noqa: SLF001

    def spy(measured, releases):  # noqa: ANN001, ANN202
        seen.append((measured, tuple(releases)))
        return replay(measured, releases)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(own._History, "replay_states", spy)  # noqa: SLF001
        derived(world, context)
    return seen[0]


@pytest.mark.parametrize(
    ("world", "context_of"),
    [
        (GAPPED, lambda world: covered(world, GAP)),
        (
            replace(STEADY, days=8),
            lambda world: covered(world, (FUNDING_SERIES, G + 5 * DAY + 3, G + 6 * DAY + 5), known=G + 7 * DAY + 11),
        ),
        (
            worlds.trading(6, ((1, 1), (7, 1))),
            lambda world: covered(world, (MARKS, G + 2 * WINDOW + HOUR, G + 2 * WINDOW + 2 * HOUR), known=G + DAY + 7),
        ),
        (
            SHORT,
            lambda world: worlds.context_of(
                world, worlds.live_segments(G - DAY, world.end_ns), approval_time_ns=G + 3 * DAY + 17
            ),
        ),
        (SHORT, lambda world: after_a_revocation(world, G + 5 * DAY + 13)),
        (worlds.trading(6, worlds.every_other(1, 7, 1), settle_delay_ns=WINDOW - 10 * SECOND), worlds.full_context),
        (replace(SPIKED, days=43), worlds.full_context),
    ],
    ids=["funding-gap", "gap-closed-later", "mark-gap", "late-approval", "revocation", "late-settlements", "spiked"],
)
def test_nothing_the_states_read_changes_between_two_of_their_coordinates(world: worlds.World, context_of) -> None:  # noqa: ANN001
    """The state machine sees the edge at its coordinates alone. Whatever it reads there must hold until the next one."""

    measured, releases = measured_over(world, context_of(world))

    def facts_at(at: tuple[int, int]) -> tuple:
        facts = (measured.sharpe(30, at), *measured.others(at), measured.score(at))
        known = [(item.category, item.value, item.reason) if item.known_at(at[0]) else None for item in facts]
        shown = measured._drawdown_quantity(measured.drawdown(at), at)  # noqa: SLF001 - with the bound of a missing one
        return known, shown, measured.decay(at), replace(measured.observation(at), time_ns=0, phase=0)

    places = measured.coordinates(releases)
    assert places[0] == (G, 0)
    for place, following in itertools.pairwise([*places, (measured.horizon_ns, 0)]):
        same_instant = following[0] == place[0]
        between = [(place[0], phase) for phase in range(place[1] + 1, following[1] if same_instant else len(PHASE))]
        if not same_instant:
            instants = {place[0] + 1, (place[0] + following[0]) // 2, following[0] - 1}
            between += [(instant, 0) for instant in sorted(instants) if place[0] < instant < following[0]]
            between += [(following[0], phase) for phase in range(following[1])]  # that instant, before its own phase
        held = facts_at(place)
        assert all(facts_at(at) == held for at in between), (place, following)


def test_a_gap_closed_later_acts_from_its_knowledge_and_rewrites_nothing() -> None:
    gap, known = (FUNDING_SERIES, G + 5 * DAY, G + 6 * DAY), G + 9 * DAY
    world = replace(STEADY, days=12)
    never, closed = derived(world, covered(world, gap)), derived(world, covered(world, gap, known=known))
    whole = history(world)
    for before, after, full in zip(never.readings, closed.readings, whole.readings, strict=True):
        if after.time_ns < known:
            assert after == before  # knowledge that comes later leaves every earlier reading as it was
        else:
            assert (after.checks, after.quantities) == (full.checks, full.quantities)
            assert before.check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is BLOCKED
    assert governed_paper_own_history_prefix_digest(never, before_ns=known) == governed_paper_own_history_prefix_digest(
        closed, before_ns=known
    )


def test_a_mark_gap_matters_only_while_a_position_is_open() -> None:
    world = worlds.trading(6, ((1, 1), (7, 1)))
    flat = derived(world, covered(world, (MARKS, G + 4 * WINDOW, G + 6 * WINDOW)))
    assert [item.checks for item in flat.readings] == [item.checks for item in history(world).readings]
    held = derived(world, covered(world, (MARKS, G + 2 * WINDOW + HOUR, G + 2 * WINDOW + 2 * HOUR)))
    after = [item for item in held.readings if item.time_ns > G + 2 * WINDOW + HOUR]
    assert {item.quantity("drawdown").category for item in after} == {MISSING}


def test_an_order_that_met_no_book_counts_zero_only_where_no_book_can_be_missing() -> None:
    """An entry waits 5 minutes for a book that never comes. That is a fill of nothing, unless a book of those 5 minutes may
    be missing from the dataset: then nobody knows what became of the order, and it blocks every window it is in."""

    world = replace(worlds.trading(4, ((1, 1), (5, 1))), no_book=frozenset({2}))
    submitted, following = worlds.decision_ns(1), worlds.decision_ns(2)
    ended = submitted + 5 * worlds.MINUTE

    def seen(*gap: int, known: int | None = None) -> tuple:
        evidence = derived(world, covered(world, *(((BOOKS, *gap),) if gap else ()), known=known))
        order, reading = evidence.orders[0], next(item for item in evidence.readings if item.time_ns == following)
        assert (order.submitted_at_ns, order.ended_at_ns, order.fill_fraction) == (submitted, ended, "0")
        rate = reading.quantity("fill_rate_10")
        return order.known_from_ns, rate.category, rate.observations, reading.check(CHECK.FILL_RATE_10).status

    assert seen() == (ended, INSUFFICIENT, 1, OPEN)
    unknown = (None, MISSING, 1, BLOCKED)
    assert seen(submitted, submitted + 1) == seen(ended, ended + 1) == unknown  # both ends belong to its window
    assert seen(submitted - 1, submitted) == seen(ended + 1, ended + 2) == seen()
    # the gap is closed at the very instant of the reading, or one nanosecond after it
    assert seen(ended, ended + 1, known=following) == (following, INSUFFICIENT, 1, OPEN)
    assert seen(ended, ended + 1, known=following + 1) == (following + 1, *unknown[1:])


def test_a_fill_at_a_decisions_own_nanosecond_comes_after_that_decision() -> None:
    """FA-3. The close of a 24-hour position is in flight when a book becomes visible exactly with the next decision: that
    decision knows neither the fill nor the closed trade. One nanosecond earlier it knows both."""

    decision = worlds.decision_ns(4)

    def seen(visible: int) -> tuple:
        evidence = history(replace(HELD, extra_books=((visible - SECOND, F(100), HELD.depth),)))
        order, trade = evidence.orders[1], evidence.trades[0]
        assert (order.order_kind, order.ended_at_ns, order.ended_phase) == ("PROTECTIVE_ATTEMPT", visible, "FILL")
        assert (trade.closed_at_ns, trade.closed_phase, trade.known_from_ns) == (visible, "FILL", decision)
        reading = next(item for item in evidence.readings if item.time_ns == decision)
        rate, hits = reading.quantity("fill_rate_10"), reading.quantity("hit_rate_30d")
        return rate.category, reading.check(CHECK.FILL_RATE_10).status, hits.observations

    assert seen(decision) == (MISSING, BLOCKED, 0)
    assert seen(decision - 1) == (INSUFFICIENT, OPEN, 1)


def test_an_attempt_that_a_fill_leaves_behind_is_an_order_after_that_fill_and_after_its_decision() -> None:
    """RD-11. The same close fills one half only, and the engine asks for the other half while it books that fill. A decision
    of that nanosecond knows of the attempt in flight and not of its successor; one that follows by 1 ns knows of both."""

    decision = worlds.decision_ns(4)

    def seen(visible: int) -> tuple:
        evidence = history(replace(HELD, extra_books=((visible - SECOND, F(100), F(175)),)))
        _, attempt, rest = evidence.orders
        assert (attempt.ended_at_ns, attempt.ended_phase, attempt.fill_fraction) == (visible, "FILL", "1/2")
        assert (rest.submitted_at_ns, rest.submitted_phase, rest.requested_quantity) == (visible, "FILL", "7/2")
        assert rest.submission_sequence == attempt.submission_sequence + 1
        reading = next(item for item in evidence.readings if item.time_ns == decision)
        rate = reading.quantity("fill_rate_10")
        return rate.category, rate.observations

    assert seen(decision) == (MISSING, 2)
    assert seen(decision - 1) == (MISSING, 3)


def without_a_source(readings: tuple[GovernedPaperOwnHistoryReading, ...]) -> None:
    """Nothing is proven there, with a position or without one: neither the days nor the NAV nor the orders."""

    for reading in readings:
        assert {item.category for item in reading.quantities} == {MISSING}
        assert {item.status for item in reading.checks} == {BLOCKED}


def test_records_and_values_that_nothing_may_read_change_nothing() -> None:
    """A mark and a rate that never became final, and a second value beside every rate, are in the dataset and no more."""

    def shown(evidence: GovernedPaperOwnHistoryEvidence) -> str:
        """Everything but the digests of the paths: those name the records of the marks, which the draft renumbers."""

        days = tuple(replace(item, equity_path_digest="") for item in evidence.days)
        return governed_paper_own_history_prefix_digest(replace(evidence, days=days), before_ns=SHORT.end_ns)

    plain, more = history(SHORT), history(replace(SHORT, unread=True))
    assert plain.dataset_digest != more.dataset_digest
    assert shown(plain) == shown(more)


def test_what_takes_effect_at_the_horizon_belongs_to_the_longer_replay() -> None:
    """The last nanosecond fills a short 80 below its mark: a breach after every decision of this replay."""

    late = WINDOW - 10 * SECOND  # the last decision comes 10 s before the end
    longer = worlds.trading(6, worlds.every_other(1, 7, 1), settle_delay_ns=late)
    end = replace(longer, days=5).end_ns
    longer = replace(longer, extra_books=((end - 1 - SECOND, F(20), longer.depth),))
    part, whole = history(replace(longer, days=5)), history(longer)
    disabled = (end - 1 - G, "FILL", STATE.DISABLED, 1)
    assert (transitions(part)[-1], transitions(whole)[0]) == (disabled, disabled)
    assert {item.state for item in part.state_spans} == {STATE.STATE_NOT_ESTABLISHED}
    assert part.rebalances[-1].trigger is TRIGGER.UTC_MIDNIGHT
    assert (end, STATE.DISABLED) in {(item.effective_from_ns, item.state) for item in whole.state_spans}


def test_an_approval_or_a_revocation_acts_at_its_own_nanosecond() -> None:
    world = worlds.trading(6, worlds.every_other(0, 5, 1))
    decision = worlds.decision_ns(8)
    segments = worlds.live_segments(G - DAY, world.end_ns)
    for shift, status in ((0, OPEN), (1, BLOCKED)):
        evidence = derived(world, worlds.context_of(world, segments, approval_time_ns=decision + shift))
        reading = next(item for item in evidence.readings if item.time_ns == decision)
        assert reading.check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is status
        assert evidence.readings[9].check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is OPEN
        assert evidence.readings[9].check(CHECK.NO_DECAY_ALERT).status is OPEN
        without_a_source(evidence.readings[:8])
    flat = worlds.trading(6, worlds.every_other(0, 4, 1))  # the other world opens its last position at that decision
    for revoked, (shift, status) in itertools.product((world, flat), ((0, BLOCKED), (1, OPEN))):
        evidence = derived(revoked, after_a_revocation(revoked, decision + shift))
        reading = next(item for item in evidence.readings if item.time_ns == decision)
        assert reading.check(CHECK.EDGE_HEALTH_AT_LEAST_0_30).status is status
        assert evidence.readings[7] == history(revoked).readings[7]  # never retroactive
        without_a_source(evidence.readings[9:])
        # the first one ends the source, whatever follows it
        twice = derived(revoked, after_a_revocation(revoked, decision + shift, decision + DAY))
        assert twice.readings == evidence.readings


# --- X1: an extension keeps every earlier fact ----------------------------------------------------------------------------------------------


SETTLES_LATE = (
    worlds.World(  # held over the midnights of days 1, 2 and 4; rates come hours late, one after its successor
        days=6,
        rates=(worlds.FLAT, *[worlds.CARRY] * 6, worlds.FLAT, worlds.FLAT, *[worlds.CARRY] * 4, worlds.FLAT),
        published=(
            (2, G + DAY + 6 * HOUR),
            (3, G + DAY + 21 * HOUR),
            (5, G + 2 * DAY + 20 * HOUR),
            (6, G + 3 * DAY + 5 * HOUR),  # booked on day 2, published on day 3
            (11, G + 4 * DAY + 3 * HOUR),
        ),
    )
)


@pytest.mark.parametrize(
    "world", [SHORT, SETTLES_LATE, replace(SPIKED, days=43)], ids=["short", "settles_late", "spiked"]
)
def test_every_shorter_replay_is_the_exact_prefix_of_a_longer_one(world: worlds.World) -> None:
    whole = derived(world, worlds.context_of(world, worlds.daily_segments(world)))
    days = range(1, world.days) if world.days < 10 else (30, 31, 32, 34, 41)
    for day in days:
        part_world = replace(
            world, days=day, extra_marks=tuple(item for item in world.extra_marks if item[0] < G + day * DAY)
        )
        part = derived(part_world, worlds.context_of(part_world, worlds.daily_segments(part_world)))
        for cut in {1, day - 1, day} & set(range(1, day + 1)):
            before = G + cut * DAY
            assert governed_paper_own_history_prefix_digest(
                part, before_ns=before
            ) == governed_paper_own_history_prefix_digest(whole, before_ns=before)
        assert part.evidence_digest != whole.evidence_digest


CUT = G + 2 * DAY
HELD_OVER = (worlds.FLAT, worlds.FLAT, *[worlds.CARRY] * 4, worlds.FLAT)
OPENED = (worlds.FLAT, *[worlds.CARRY] * 4, worlds.FLAT)
CLOSED = (worlds.FLAT, worlds.FLAT, worlds.CARRY, worlds.FLAT, worlds.FLAT)


@functools.cache
def rated_later(
    rates: tuple[str, ...], window: int, rate: str, published: int = CUT + HOUR, days: int = 5
) -> worlds.World:
    """``rates`` with another final rate of ``window``, published at ``published``."""

    return worlds.World(
        days=days, rates=(*rates[:window], rate, *rates[window + 1 :]), published=((window, published),)
    )


@pytest.mark.parametrize(
    ("rates", "window"),
    [(HELD_OVER, 4), (OPENED, 2), (CLOSED, 3)],
    ids=["held_over_the_seal", "in_an_opening_nav", "in_a_closed_trade"],
)
def test_two_histories_that_differ_only_in_a_later_publication_have_one_past(
    rates: tuple[str, ...], window: int
) -> None:
    """FA-2 and X1. The final rate of one window is published an hour after the end of day 2; its settlement was booked
    before. Whatever that rate turns out to be, a breach of the drawdown limit included, no fact of the first two days
    knows it: no decision, no day, no settlement, no trade and no state. From its publication on every fact does."""

    values = (rates[window], "0.000090000000000000", "-0.750000000000000000")
    one, *others = (history(rated_later(rates, window, value)) for value in values)
    liability = G + (window + 1) * WINDOW
    (settled,) = (item for item in one.settlements if item.liability_ns == liability)
    assert settled.published_ns == CUT + HOUR and liability < CUT
    prefix = governed_paper_own_history_prefix_digest
    for other in others:
        (changed,) = (item for item in other.settlements if item.liability_ns == liability)
        assert changed.amount != settled.amount
        for name, instant in (("readings", "time_ns"), ("rebalances", "effective_from_ns"), ("transitions", "time_ns")):
            pair = [[item for item in getattr(found, name) if getattr(item, instant) < CUT] for found in (one, other)]
            assert pair[0] == pair[1], name
        for day in range(3):
            assert prefix(one, before_ns=G + day * DAY) == prefix(other, before_ns=G + day * DAY)
        for day in range(3, 6):
            assert prefix(one, before_ns=G + day * DAY) != prefix(other, before_ns=G + day * DAY)
    assert transitions(others[1]) == [(CUT + HOUR - G, "FUNDING", STATE.DISABLED, 1)]
    delayed = history(rated_later(rates, window, rates[window], CUT + 2 * HOUR))  # the same rate, an hour later still
    assert [prefix(one, before_ns=G + day * DAY) == prefix(delayed, before_ns=G + day * DAY) for day in range(4)] == [
        True,
        True,
        True,
        False,
    ]
    # where the rate is part of the opening NAV of day 1 or of the trade closed on day 1, the records say from when
    assert (one.days[1].opening_nav_visible_from_ns == CUT + HOUR) is (rates is OPENED)
    closed = [item.visible_from_ns for item in one.trades if item.closed_at_ns < CUT]
    assert closed == ([CUT + HOUR] if rates is CLOSED else [])


@pytest.mark.parametrize("shift", [-1, 0, 1], ids=["one_before", "at_the_seal", "one_after"])
def test_a_publication_at_the_end_of_a_day_belongs_to_the_next_one(shift: int) -> None:
    one, other = (
        history(rated_later(CLOSED, 3, value, CUT + shift)) for value in (worlds.FLAT, "0.000090000000000000")
    )
    prefix = governed_paper_own_history_prefix_digest
    assert (prefix(one, before_ns=CUT) == prefix(other, before_ns=CUT)) is (shift >= 0)
    assert prefix(one, before_ns=CUT + DAY) != prefix(other, before_ns=CUT + DAY)


def test_a_prefix_binds_each_known_amount_beside_an_earlier_unknown_one() -> None:
    """Three settlements before the cut: the first is published after it, the two behind it are not. A change of a known
    amount is another past, one of the unknown amount is none, and a mask cannot be moved from the one to the other."""

    evidence, prefix = history(rated_later(OPENED, 2, worlds.CARRY)), governed_paper_own_history_prefix_digest
    before = [item for item in evidence.settlements if item.liability_ns < CUT]
    assert [item.published_ns < CUT for item in before] == [False, True, True]
    digest = prefix(evidence, before_ns=CUT)

    def changed(name: str, index: int, **changes: object) -> bool:
        facts = getattr(evidence, name)
        other = (*facts[:index], replace(facts[index], **changes), *facts[index + 1 :])
        return prefix(replace(evidence, **{name: other}), before_ns=CUT) != digest

    assert not changed("settlements", 0, amount="1")
    assert not changed("settlements", 0, published_ns=CUT + DAY)
    assert changed("settlements", 0, published_ns=CUT - 1)  # it claims that the amount was known
    assert changed("settlements", 0, liability_ns=before[0].liability_ns + 1)  # that one was due is known at once
    for index in (1, 2):
        assert changed("settlements", index, amount="1")
        assert changed("settlements", index, published_ns=before[index].published_ns + 1)
        assert changed("settlements", index, published_ns=CUT)  # it claims that the amount was not known
    # the opening NAV of day 1 holds the first settlement, that of day 0 holds none
    assert not changed("days", 1, opening_nav_lower="1", opening_nav_upper="2")
    assert not changed("days", 1, opening_nav_visible_from_ns=CUT + DAY)
    assert changed("days", 1, opening_nav_visible_from_ns=CUT - 1)
    assert changed("days", 0, opening_nav_lower="1")
    assert changed("days", 1, equity_path_digest="0" * 64) and changed("days", 1, equity_point_count=0)
    # a trade that closed before the cut keeps everything but its result
    late = history(rated_later(CLOSED, 3, worlds.CARRY))
    trade, digest_of_late = late.trades[0], prefix(late, before_ns=CUT)
    assert trade.closed_at_ns < CUT <= trade.visible_from_ns
    for changes, same in (
        ({"win": not trade.win, "realized_net_lower": "1", "realized_net_upper": "2"}, True),
        ({"visible_from_ns": CUT}, True),
        ({"visible_from_ns": CUT - 1}, False),
        ({"closed_at_ns": trade.closed_at_ns + 1}, False),
    ):
        other = replace(late, trades=(replace(trade, **changes), *late.trades[1:]))  # type: ignore[arg-type]
        assert (prefix(other, before_ns=CUT) == digest_of_late) is same, changes


def test_the_decay_spans_say_at_every_instant_what_a_reading_there_says() -> None:
    """A position open at a midnight leaves the day unknown until its settlement is published: nothing excludes an alert for
    those 10 seconds, before the 90th day and after it."""

    for world in (SETTLES_LATE, SHORT, LONG):
        evidence = history(world)
        starts = [item.effective_from_ns for item in evidence.decay_spans]
        assert starts[0] == G and starts == sorted(set(starts))
        assert all(left.status is not right.status for left, right in itertools.pairwise(evidence.decay_spans))
        for reading in (*evidence.readings, *evidence.rebalances):
            span = [item for item in evidence.decay_spans if item.effective_from_ns <= reading.effective_from_ns][-1]
            assert span.status is reading.check(CHECK.NO_DECAY_ALERT).status, reading.effective_from_ns
    late = [
        (item.effective_from_ns - G, item.status)
        for item in history(LONG).decay_spans
        if item.effective_from_ns > G + 89 * DAY
    ]
    assert late == [
        (90 * DAY + 1, BLOCKED),
        (90 * DAY + 10 * SECOND, PASS),
        (92 * DAY + 1, BLOCKED),
        (92 * DAY + 10 * SECOND, PASS),
    ]


def test_the_prefix_covers_every_kind_of_fact() -> None:
    before = G + 41 * DAY
    releases = tuple(  # no synthetic world of this file has a release, so these two are only written into the evidence
        own.GovernedPaperOwnHistoryReleaseResult("a" * 64, at, False, "no_quarantine_in_force")
        for at in (before - 1, before + 1)
    )
    evidence = replace(history(SPIKED), releases=releases)
    digest = governed_paper_own_history_prefix_digest(evidence, before_ns=before)
    instants = {
        "days": "day_start_ns",
        "settlements": "liability_ns",
        "decay_spans": "effective_from_ns",
        "evaluations": "time_ns",
        "trades": "closed_at_ns",
        "orders": "submitted_at_ns",
        "transitions": "time_ns",
        "releases": "release_ns",
        "state_spans": "effective_from_ns",
        "completions": "time_ns",
        "rebalances": "effective_from_ns",
        "readings": "time_ns",
    }
    later = 0
    for name, instant in instants.items():
        facts = getattr(evidence, name)
        for kept, dropped in ((facts[1:], facts[0]), (facts[:-1], facts[-1])):
            moved = (
                governed_paper_own_history_prefix_digest(replace(evidence, **{name: kept}), before_ns=before) != digest
            )
            assert moved is (getattr(dropped, instant) < before), name
            later += not moved
        at_the_cut = (*facts, replace(facts[0], **{instant: before}))  # what happens at the cut belongs to the next day
        assert (
            governed_paper_own_history_prefix_digest(replace(evidence, **{name: at_the_cut}), before_ns=before)
            == digest
        ), name
    assert later >= 5  # days, evaluations, releases, rebalances and readings go on after the cut
    place = max(index for index, item in enumerate(evidence.orders) if item.submitted_at_ns < before)

    def ended(at: int, **changes: object) -> str:
        order = replace(evidence.orders[place], ended_at_ns=at, **changes)
        orders = (*evidence.orders[:place], order, *evidence.orders[place + 1 :])
        return governed_paper_own_history_prefix_digest(replace(evidence, orders=orders), before_ns=before)

    # an end at the cut is as unknown to this prefix as a later one, whatever it was
    assert ended(before) == ended(
        before + 5, outcome="REJECTED", fill_fraction="0", filled_quantity="0", reason="other"
    )
    assert ended(before - 1) != ended(before)
    edges = [
        governed_paper_own_history_prefix_digest(evidence, before_ns=edge)
        for edge in (evidence.start_ns, evidence.start_ns + DAY, evidence.horizon_ns)
    ]
    assert len({digest, *edges}) == 4
    for bad in (before + 1, evidence.start_ns - DAY, evidence.horizon_ns + DAY):
        with pytest.raises(GovernedPaperOwnHistoryError, match="prefix_instant_invalid"):
            governed_paper_own_history_prefix_digest(evidence, before_ns=bad)


def path_of(world: worlds.World) -> tuple:
    result = worlds.result_of(world)
    return own.simulate_historical_execution_governed_paper_derivation(
        result, expected_result_digest=result.result_digest, schedule=worlds.outcome_of(world).schedule
    ).equity_path


def test_only_the_last_valuation_of_a_coordinate_counts() -> None:
    """The engine books one valuation at a coordinate. Were there two, the first would be in no NAV and in no peak."""

    measured, _ = measured_over(SHORT, worlds.full_context(SHORT))
    path = path_of(SHORT)
    for place, point in enumerate(path):
        first = replace(point, equity=point.equity + 10**6, known_from_ns=SHORT.end_ns)
        assert measured._own_path([*path[:place], first, *path[place:]]) == measured.path  # noqa: SLF001


def test_a_day_binds_every_equity_point_of_its_own_and_the_settlements_bind_the_rest() -> None:
    """Every fact a point shows at its own instant is in the digest of its day. What a later publication decides is not: the
    funding booked by the point, the equity with it, and the instant both are visible from. The settlements carry it."""

    evidence, path = history(SHORT), path_of(SHORT)
    days = [item.day_start_ns for item in evidence.days]
    assert days == [G + day * DAY for day in range(SHORT.days)]
    assert [item.equity_point_count for item in evidence.days] == [
        sum(day <= point.time_ns < day + DAY for point in path) for day in days
    ]
    assert len({item.equity_path_digest for item in evidence.days}) == SHORT.days
    point = next(item for item in path if item.kind.value == "MARK" and item.position_quantity)
    of_the_funding = {"funding", "equity", "known_from_ns"}
    assert of_the_funding < {field.name for field in fields(point)}
    for field in fields(point):
        value = getattr(point, field.name)
        other = type(value)("FILL") if field.name == "kind" else value + ("x" if type(value) is str else 1)
        same = own._exact_point(replace(point, **{field.name: other})) == own._exact_point(point)  # noqa: SLF001
        assert same is (field.name in of_the_funding), field.name
    # nothing is lost: the points and the settlements give every exact equity and its visibility
    settled = [(item.liability_ns, item.published_ns, F(item.amount)) for item in evidence.settlements]
    assert len(settled) == len(worlds.outcome_of(SHORT).funding_cashflows) > 5  # noqa: PLR2004
    for item in path:
        booked = [amount for liability, _, amount in settled if liability <= item.time_ns]
        equity = F(SHORT.initial_equity) + item.realized_gross - item.fees + item.unrealized + sum(booked, F(0))
        assert (item.funding, item.equity) == (sum(booked, F(0)), equity)
        seen = [published for liability, published, _ in settled if liability <= item.time_ns]
        assert item.known_from_ns == max([item.time_ns, *seen])


# --- authority and tampering ---------------------------------------------------------------------------------------------------------------


def verified(evidence: object, context: GovernedPaperOwnHistoryContext, arguments: dict[str, object]):  # noqa: ANN201
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(source, "_APPROVAL_TABLE", worlds.TEST_TABLE)
        return verify_governed_paper_own_history(evidence, context, **arguments)  # type: ignore[arg-type]


def resealed(evidence: GovernedPaperOwnHistoryEvidence, **changes: object) -> GovernedPaperOwnHistoryEvidence:
    changed = replace(evidence, **changes)
    return replace(changed, evidence_digest=governed_paper_own_history_evidence_digest(changed))


def test_the_verifier_rebuilds_every_field_and_refuses_resealed_changes() -> None:
    context, outcome = worlds.full_context(SHORT), worlds.outcome_of(SHORT)
    evidence, arguments = history(SHORT), arguments_of(SHORT, outcome)
    assert verified(evidence, context, arguments).intact
    reading = evidence.readings[-1]
    better = replace(reading.checks[0], status=PASS, covered_classes=())
    (place,) = (index for index, item in enumerate(reading.checks) if item.execution_class is not None)
    assert reading.checks[place].execution_class is CLASS.OPTIMAL  # the 22 orders of this world fill in full
    classed = replace(reading.checks[place], execution_class=CLASS.DEGRADED)
    forged = (
        {"readings": (*evidence.readings[:-1], replace(reading, checks=(better, *reading.checks[1:])))},
        {
            "readings": (
                *evidence.readings[:-1],
                replace(reading, checks=(*reading.checks[:place], classed, *reading.checks[place + 1 :])),
            )
        },
        {"orders": evidence.orders[:-1]},
        {"orders": (*evidence.orders, evidence.orders[-1])},
        {"orders": tuple(reversed(evidence.orders))},
        {"trades": (replace(evidence.trades[0], win=not evidence.trades[0].win), *evidence.trades[1:])},
        {"trades": (replace(evidence.trades[0], visible_from_ns=G), *evidence.trades[1:])},
        {"days": (replace(evidence.days[0], opening_nav_lower=worlds.d(1)), *evidence.days[1:])},
        {"days": (replace(evidence.days[0], opening_nav_visible_from_ns=None), *evidence.days[1:])},
        {"settlements": (replace(evidence.settlements[0], amount="0"), *evidence.settlements[1:])},
        {"settlements": (replace(evidence.settlements[0], published_ns=G), *evidence.settlements[1:])},
        {"settlements": evidence.settlements[1:]},
        {"decay_spans": (replace(evidence.decay_spans[0], status=PASS), *evidence.decay_spans[1:])},
        {"decay_spans": evidence.decay_spans[:-1]},
        {"evaluations": evidence.evaluations[1:]},
        {"completions": ()},
        {"state_spans": evidence.state_spans[:-1]},
        {"rebalances": evidence.rebalances[1:]},
        {"qualification_admission": "refused"},
        {"edge_proven": True},
        {"entry_authorized": True},
        {"horizon_ns": evidence.horizon_ns + 1},
        {"edge_id": "another"},
    )
    for changes in forged:
        verdict = verified(resealed(evidence, **changes), context, arguments)
        assert (verdict.intact, verdict.recomputed_digest) == (False, evidence.evidence_digest), changes
    assert not verified(replace(evidence, evidence_digest="0" * 64), context, arguments).intact
    assert not verified(object(), context, arguments).intact
    assert not verified(evidence, GovernedPaperOwnHistoryContext(), arguments).intact
    for name in arguments:
        assert not verified(evidence, context, {**arguments, name: None}).intact, name  # total: it never raises


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ("outcome_resealed", "governed_outcome_not_the_authenticated_replay"),
        ("outcome_v11", "own_history_needs_the_schedule_v12"),
        ("no_outcome", "governed_outcome_malformed"),
        ("refused_outcome", "governed_outcome_malformed"),
        ("other_dataset", "dataset_not_of_the_replay"),
        ("wrong_digest", "replay_authority_rejected"),
        ("lineage_binding", "replay_of_another_lineage"),
        ("lineage_parameters", "replay_of_another_lineage"),
        ("lineage_equity", "genesis_equity_not_the_lineages"),
        ("lineage_start", "replay_of_another_lineage"),
        ("lifecycle", "lifecycle_malformed"),
    ],
)
def test_a_foreign_or_changed_input_is_refused(change: str, reason: str) -> None:
    outcome = worlds.outcome_of(SHORT)
    arguments = arguments_of(SHORT, outcome)
    lineage = arguments["lineage"]
    other = replace(SHORT, days=7)
    changes: dict[str, dict[str, object]] = {
        "outcome_resealed": {"outcome": replace(outcome, fills=outcome.fills[:-1])},
        "outcome_v11": {
            "outcome": worlds.outcome_of(
                SHORT, schema_version=HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION
            )
        },
        "no_outcome": {"outcome": None},
        "refused_outcome": {"outcome": replace(outcome, simulated=False)},
        "other_dataset": {"dataset": worlds.dataset_and_run(other).dataset},
        "wrong_digest": {"expected_result_digest": "0" * 64},
        "lineage_binding": {"lineage": replace(lineage, executable_binding_digest="9" * 64)},  # type: ignore[type-var]
        "lineage_parameters": {"lineage": replace(lineage, parameter_assignment_digest="9" * 64)},  # type: ignore[type-var]
        "lineage_equity": {"lineage": replace(lineage, initial_equity=worlds.d(9_999))},  # type: ignore[type-var]
        "lineage_start": {"lineage": replace(lineage, genesis_start_ns=G - DAY)},  # type: ignore[type-var]
        "lifecycle": {"lifecycle": (object(),)},
    }
    with pytest.raises((GovernedPaperOwnHistoryError, source.GovernedPaperOwnHistorySourceError), match=reason):
        derive_governed_paper_own_history(worlds.full_context(SHORT), **{**arguments, **changes[change]})  # type: ignore[arg-type]


def test_a_capture_that_contradicts_the_dataset_is_refused() -> None:
    context = worlds.full_context(SHORT)
    segments = context.capture.segments  # type: ignore[union-attr]
    for changed in (
        replace(segments[0], record_count=segments[0].record_count + 1),
        replace(segments[0], records_digest="0" * 64),
        replace(segments[0], end_ns=segments[0].end_ns - WINDOW),
    ):
        capture = source.build_governed_paper_own_history_capture(
            capture_id="forged",
            qualification_digest=context.qualification.qualification_digest,  # type: ignore[union-attr]
            segments=(changed, *segments[1:]),
        )
        with pytest.raises(GovernedPaperOwnHistoryError, match="capture_contradicts_the_dataset"):
            derived(SHORT, replace(context, capture=capture))
    foreign = worlds.context_of(SHORT, worlds.live_segments(G - DAY, SHORT.end_ns), mark_series_id="another")
    with pytest.raises(GovernedPaperOwnHistoryError, match="qualification_of_another_source_or_binding"):
        derived(SHORT, foreign)


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ("booked_amount", "equity_path_not_of_the_valuation_ledger"),
        ("booked_fee", "equity_path_not_of_the_valuation_ledger"),
        ("booked_position", "equity_path_not_of_the_valuation_ledger"),
        ("booking_left_out", "equity_path_not_of_the_valuation_ledger"),
        ("flow_of_no_ledger", "equity_path_with_an_unaccounted_flow"),
        ("funding_left_out", "equity_path_with_an_unaccounted_flow"),
        ("funding_between_bookings", "equity_path_with_an_unaccounted_flow"),
        ("order_left_out", "order_observations_not_of_the_fill_ledger"),
        ("order_twice", "order_observations_not_of_the_fill_ledger"),
        ("order_requested", "order_observations_not_of_the_fill_ledger"),
        ("order_filled", "order_observations_not_of_the_fill_ledger"),
        ("order_end", "order_observations_not_of_the_fill_ledger"),
        ("order_reason", "order_observations_not_of_the_fill_ledger"),
        ("trade_net", "trade_facts_not_of_the_trade_ledger"),
        ("another_profile", "signal_semantics_of_the_profile_not_selected"),
    ],
)
def test_an_observed_fact_the_ledgers_do_not_carry_is_refused(
    change: str, reason: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The path, the orders and the exact trades are observations of the one replay, so each is held against the books of that
    replay (P-5): every amount of every valuation, initial equity + realized - fees + funding + unrealized everywhere, both
    quantities and the end of every order, and the net of every trade. An amount and the equity that moves with it are one
    consistent lie, and it is refused too."""

    derive = own.simulate_historical_execution_governed_paper_derivation
    more = F(1, 100)

    def altered(*arguments: object, **keywords: object) -> object:
        facts = derive(*arguments, **keywords)  # type: ignore[arg-type]
        path, orders, trades = list(facts.equity_path), facts.order_observations, facts.trade_exact_values
        settled = change.startswith("booked")  # a mark is no entry of the valuation ledger
        kind = "FUNDING_SETTLEMENT" if settled else "UTC_DAY_BOUNDARY" if change == "booking_left_out" else "MARK"
        place = next(
            k for k, item in enumerate(path) if item.kind.value == kind and item.position_quantity and item.funding
        )
        point, first, trade = path[place], orders[0], trades[0]
        higher = point.equity + more  # type: ignore[operator]
        points: dict[str, dict[str, object]] = {
            "booked_amount": {"equity": higher},
            "booked_fee": {"fees": point.fees - more, "equity": higher},
            "booked_position": {"position_quantity": point.position_quantity + more},
            "flow_of_no_ledger": {"equity": higher},
            "funding_left_out": {"funding": F(0)},
            "funding_between_bookings": {"funding": point.funding + more, "equity": higher},
        }
        firsts: dict[str, dict[str, object]] = {
            "order_requested": {"requested_quantity": first.requested_quantity + more},
            "order_filled": {"filled_quantity": first.filled_quantity - more},  # type: ignore[operator]
            "order_end": {"end_ns": first.end_ns + 1},  # type: ignore[operator]
            "order_reason": {"reason": "another"},
        }
        path[place] = replace(point, **points.get(change, {}))
        if change == "booking_left_out":
            del path[place]
        orders = (replace(first, **firsts.get(change, {})), *orders[1:])
        if change == "order_left_out":
            orders = orders[1:]
        elif change == "order_twice":
            orders = (first, *orders)
        elif change == "trade_net":
            trades = (replace(trade, realized_net_pnl=trade.realized_net_pnl + more), *trades[1:])
        return replace(facts, equity_path=tuple(path), order_observations=orders, trade_exact_values=trades)

    monkeypatch.setattr(own, "simulate_historical_execution_governed_paper_derivation", altered)
    if change == "another_profile":
        monkeypatch.setattr(own, "PASSIVE_FUNDING_CARRY_V1", "another_profile.v1")
    with pytest.raises(GovernedPaperOwnHistoryError, match=reason):
        derived(HELD)


def test_the_production_table_admits_no_source() -> None:
    outcome = worlds.outcome_of(SHORT)
    evidence = derive_governed_paper_own_history(worlds.full_context(SHORT), **arguments_of(SHORT, outcome))  # type: ignore[arg-type]
    assert evidence.qualification_admission == "synthetic_qualification_refused_on_the_production_table"
    assert not evidence.synthetic_source_used
    assert not evidence.completions
    assert {item.status for reading in evidence.readings for item in reading.checks} == {BLOCKED}
    claimed = history(SHORT)
    assert (claimed.paper_only, claimed.synthetic_source_used) == (True, True)
    assert (claimed.real_source_qualified, claimed.entry_authorized) == (False, False)
    assert (claimed.edge_proven, claimed.production_use_authorized) == (False, False)


# --- exact comparisons ----------------------------------------------------------------------------------------------------------------------


def score_of(rational: Fraction, plus: Fraction = F(0), minus: Fraction = F(0)) -> object:
    return own._Score(rational, own._Root.of(plus), own._Root.of(minus))  # noqa: SLF001 - the one exact comparison


@pytest.mark.parametrize("module", [own, source, edge_state, activation], ids=lambda item: item.__name__.split(".")[-1])
def test_the_new_modules_read_no_clock_file_network_or_float(module: ModuleType) -> None:
    """Nor the heuristic scores of ``crypto_core.edge_health``, which are no evidence of an edge's health (D2, D3)."""

    nodes = list(ast.walk(ast.parse(Path(module.__file__).read_text(encoding="utf-8"))))  # type: ignore[arg-type]
    read = {node.module for node in nodes if isinstance(node, ast.ImportFrom)}
    read |= {alias.name for node in nodes if isinstance(node, ast.Import) for alias in node.names}
    outside = {name for name in read if not str(name).startswith("crypto_core.validation.")}
    allowed = {"__future__", "bisect", "collections.abc", "dataclasses", "enum", "fractions", "itertools", "math"}
    assert outside <= allowed | {"typing"}
    assert not any(isinstance(node, ast.Constant) and type(node.value) is float for node in nodes)
    called = {node.func.id for node in nodes if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert not called & {"float", "open", "eval", "exec", "print", "input", "hash", "id"}
    of_math = {
        node.attr
        for node in nodes
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "math"
    }
    assert of_math <= {"isqrt"}  # the integer square root; every other one rounds


def test_a_comparison_of_two_roots_is_exact_at_and_beside_equality() -> None:
    half = F(1, 2)
    assert score_of(half).sign_against(half) == 0
    assert score_of(half, F(2), F(2)).sign_against(half) == 0  # irrational roots that cancel
    assert score_of(F(0), F(1, 4)).sign_against(half) == 0
    assert score_of(F(1), F(0), F(1, 4)).sign_against(half) == 0
    tiny = F(1, 10**120)  # far below every integer bound
    assert score_of(half + tiny, F(2), F(2)).sign_against(half) == 1
    assert score_of(half - tiny, F(2), F(2)).sign_against(half) == -1
    assert score_of(half, F(2) + tiny, F(2)).sign_against(half) == 1
    assert score_of(half, F(2), F(2) + tiny).sign_against(half) == -1
    # offset^2 + plus = minus: only the sign of the offset is left to decide
    assert score_of(half + tiny, tiny**2, 2 * tiny**2).sign_against(half) == 1
    assert score_of(half - tiny, tiny**2, 2 * tiny**2).sign_against(half) == -1
    # -1/8 + 3/8 - 1/4 and -1/10 + 3/10 - 2/10: rational roots, with and without an exact binary form
    assert score_of(F(3, 8), F(9, 64), F(1, 16)).sign_against(half) == 0
    assert score_of(F(2, 5), F(9, 100), F(1, 25)).sign_against(half) == 0
    for beside, sign in ((2**160 // 3, -1), (2**160 // 3 + 1, 1)):  # the two integers of the bounds around 1/3
        assert score_of(half - F(1, 3), F(beside, 2**160) ** 2).sign_against(half) == sign
    exact, rounded = own._Root.of(F(1, 4)), own._Root.of(F(2))  # noqa: SLF001
    assert (exact.low, exact.high) == (2**159, 2**159)
    assert rounded.high == rounded.low + 1 and rounded.low**2 < 2 * 4**160 < rounded.high**2
    assert own._NO_ROOT == own._Root.of(F(0))  # noqa: SLF001
    draw = random.Random(20261230)  # noqa: S311 - a fixed deterministic sample
    with localcontext() as context:
        context.prec = 80
        for _ in range(400):
            parts = [F(draw.randint(0, 999), draw.randint(1, 999)) for _ in range(3)]
            limit = F(draw.randint(1, 99), 100)
            value = Decimal(parts[0].numerator) / parts[0].denominator + root(parts[1]) - root(parts[2])
            expected = value - Decimal(limit.numerator) / limit.denominator
            assert score_of(*parts).sign_against(limit) == (expected > 0) - (expected < 0)


def fact(value: object, category: GovernedPaperOwnHistoryCategory = DEFINED, *, known: int | None = 0, count: int = 30):  # noqa: ANN201
    return own._Fact(known, category, count, value, "" if category is DEFINED else "why")  # noqa: SLF001


def ratio(value: object) -> object:
    exact = F(value)  # type: ignore[arg-type]
    return own._Sharpe(1 if exact > 0 else -1 if exact < 0 else 0, own._Root.of(exact * exact))  # noqa: SLF001


@pytest.mark.parametrize(
    ("short", "long", "status"),
    [
        ("1", "2", PASS),
        ("0.999", "2", FAIL),
        ("-1", "-2", PASS),
        ("-1.001", "-2", FAIL),
        ("0", "0", PASS),
        ("-1", "1", FAIL),
    ],
)
def test_the_decay_alert_is_strictly_below_half_with_its_sign(short: str, long: str, status: object) -> None:
    found = own._decay_check(fact(ratio(short)), fact(ratio(long)), 0)  # noqa: SLF001
    assert (found.status, found.reason) == (status, "no_decay_alert" if status is PASS else "decay_alert")


def test_a_blocked_decay_check_names_the_ratio_that_blocks_it() -> None:
    known, undefined, unknown = fact(ratio(1)), fact(None, UNDEFINED), fact(None, known=None)
    for blocking, reason in ((undefined, "why"), (unknown, own.GOVERNED_PAPER_OWN_HISTORY_NOT_PROVEN)):
        for pair in ((known, blocking), (blocking, known)):
            found = own._decay_check(*pair, 0)  # noqa: SLF001
            assert (found.status, found.covered_classes, found.reason) == (BLOCKED, (), reason)


@pytest.mark.parametrize(
    ("short", "health", "status"),
    [
        ("1.5", "0.9", FAIL),
        ("1.501", "0.9", PASS),
        ("1.501", "0.8", FAIL),
        ("1.501", "0.801", PASS),
        ("3.1", "0.9", PASS),
    ],
)
def test_boost_needs_all_three_strict_conditions(short: str, health: str, status: object) -> None:
    long = fact(ratio("2"))
    found = own._boost_check(fact(ratio(short)), long, fact(score_of(F(health))), None, 0)  # noqa: SLF001
    assert found.status is status
    decaying = own._boost_check(fact(ratio(short)), fact(ratio("9")), fact(score_of(F(health))), None, 0)  # noqa: SLF001
    assert decaying.status is FAIL


def test_a_missing_ratio_leaves_boost_open_only_for_its_covered_class() -> None:
    missing = fact(None, INSUFFICIENT)
    undefined, unknown = fact(None, UNDEFINED), fact(None, known=None)
    high = fact(score_of(F(9, 10)))
    check = own._boost_check  # noqa: SLF001
    assert check(fact(ratio(2)), missing, high, None, 0).covered_classes == ("U2",)
    assert check(missing, missing, missing, score_of(F(9, 10)), 0).covered_classes == ("U1", "U2")
    assert check(missing, missing, missing, score_of(F(8, 10)), 0).status is FAIL  # no completion exceeds 0.80
    assert check(fact(ratio(2)), undefined, high, None, 0).status is BLOCKED
    assert check(fact(ratio(2)), unknown, high, None, 0).status is BLOCKED
    assert check(fact(ratio(1)), unknown, high, None, 0).status is FAIL  # one false leg decides it


@pytest.mark.parametrize(
    ("name", "limit", "strict"),
    [
        (CHECK.EDGE_HEALTH_AT_LEAST_0_30, F(3, 10), 0),
        (CHECK.EDGE_HEALTH_ABOVE_0_50, F(1, 2), 1),
        (CHECK.EDGE_HEALTH_AT_LEAST_0_70, F(7, 10), 0),
    ],
)
def test_the_health_thresholds_are_inclusive_except_nt_e04(name: object, limit: Fraction, strict: int) -> None:
    check, unit = own._health_check, F(1, 10**50)  # noqa: SLF001
    assert check(name, fact(score_of(limit)), None, 0, limit, strict).status is (FAIL if strict else PASS)
    assert check(name, fact(score_of(limit + unit)), None, 0, limit, strict).status is PASS
    assert check(name, fact(score_of(limit - unit)), None, 0, limit, strict).status is FAIL
    missing = fact(None, INSUFFICIENT)
    # a ceiling is the score of the best missing Sharpe ratio: what even that refuses is refused
    assert check(name, missing, score_of(limit - unit), 0, limit, strict).status is FAIL
    assert check(name, missing, score_of(limit + unit), 0, limit, strict).covered_classes == ("U1",)
    assert check(name, missing, None, 0, limit, strict).covered_classes == ("U1",)
    assert check(name, fact(None, UNDEFINED), score_of(limit - unit), 0, limit, strict).status is BLOCKED
    assert check(name, fact(score_of(F(1)), known=1), None, 0, limit, strict).status is BLOCKED  # known one ns later


@pytest.mark.parametrize(
    ("limit", "told", "name", "at_the_limit"),
    [
        (F(3, 10), "below_0_30", CHECK.EDGE_HEALTH_AT_LEAST_0_30, PASS),
        (F(2, 5), "at_least_0_40", None, None),
        (F(1, 2), None, CHECK.EDGE_HEALTH_ABOVE_0_50, FAIL),
        (F(7, 10), "at_least_0_70", CHECK.EDGE_HEALTH_AT_LEAST_0_70, PASS),
    ],
)
def test_the_state_machine_and_a_reading_take_each_limit_on_its_exact_side(
    limit: Fraction, told: str | None, name: object, at_the_limit: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RD-4. No ledger hits a limit exactly, so the score is given and everything behind it is measured."""

    measured, _ = measured_over(SHORT, worlds.full_context(SHORT))
    at, unit = (G + DAY, PHASE["DECISION"]), F(1, 10**50)
    answers, statuses = [], []
    for value in (limit - unit, limit, limit + unit):
        given = fact(score_of(value))
        monkeypatch.setattr(measured, "score", lambda _, given=given: given)
        answers.append(told and getattr(measured.observation(at), told))
        statuses.append(name and measured.reading(TRIGGER.DECISION, at).check(name).status)
    below = told == "below_0_30"
    assert not told or answers == [below, not below, not below]
    assert not name or statuses == [FAIL, at_the_limit, PASS]


def test_an_unknown_score_hides_a_disable_exactly_where_its_value_is_below_0_30(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """P-2 and P-3. It stays open until the first instant that proves a disable, or the last one that rules every one out."""

    measured, _ = measured_over(SHORT, worlds.full_context(SHORT))
    now, unit = G + DAY, F(1, 10**50)

    def seen(  # noqa: PLR0913
        score: Fraction,
        *known: int | None,
        breached: int | None = None,
        completed: int = 30,
        sharpe: GovernedPaperOwnHistoryCategory = DEFINED,
        signal: GovernedPaperOwnHistoryCategory = DEFINED,
    ) -> tuple:
        """``known``: how long after the observation its Sharpe ratio, trades, drawdown and signal become known."""

        since = [None if item is None else now + item for item in known]
        others = (fact((5, 10), known=since[1]), fact(F(0), known=since[2]), fact(F(0), signal, known=since[3]))
        given = {
            "breached_from": lambda _: None if breached is None else now + breached,
            "completed_days": lambda _: completed,
            "sharpe": lambda size, _: fact(ratio(1), sharpe if size == 30 else INSUFFICIENT, known=since[0]),
            "others": lambda _: others,
            "drawdown": lambda _: others[1],
            "score": lambda _: fact(score_of(score), known=own._latest(*since)),  # noqa: SLF001
        }
        for name, answer in given.items():
            monkeypatch.setattr(measured, name, answer)
        found = measured.observation((now, 0))
        return found.open, None if found.settles_ns is None else found.settles_ns - now, found.hidden_disable

    closed, low = (False, None, False), F(3, 10) - unit
    assert seen(low, 5, 0, 7, 0) == (True, 7, True)
    assert seen(F(3, 10), 5, 0, 7, 0) == (True, 7, False)  # exactly 0.30 is no disable
    assert seen(low, 0, 0, 0, None) == (True, None, False)  # what is known rules nothing out: nobody will ever tell
    # one known component without a value leaves no score to hide, and so does a month that is not complete
    assert seen(low, 5, None, 0, 0, signal=UNDEFINED) == closed
    assert seen(low, 5, None, 0, 9, sharpe=INSUFFICIENT, signal=UNDEFINED) == (True, 5, False)
    assert seen(low, 9, None, 0, 5, sharpe=INSUFFICIENT, signal=UNDEFINED) == (True, 5, False)
    assert seen(low, None, None, 0, None, completed=29) == closed
    assert seen(low, None, None, 6, None, completed=29) == (True, 6, False)  # the drawdown needs no month
    # a breach and a low score: whichever is proven first
    assert seen(low, 5, 0, 0, 0, breached=3) == (True, 3, True)
    assert seen(low, 5, 0, 0, 0, breached=8) == (True, 5, True)
    assert seen(F(9, 10), 5, 0, 0, 0, breached=8) == (True, 8, True)


@pytest.mark.parametrize(
    ("component", "value", "share"),
    [
        ("sharpe", "2", F(3, 10)),
        ("sharpe", "2.1", F(3, 10)),
        ("sharpe", None, F(3, 10)),  # the highest completion of a missing ratio
        ("sharpe", "1", F(3, 20)),
        ("sharpe", "0", F(0)),
        ("sharpe", "-3", F(0)),
        ("hits", (0, 9), F(1, 8)),  # fewer than ten: neutral
        ("hits", (9, 9), F(1, 8)),
        ("hits", (0, 10), F(0)),
        ("hits", (7, 20), F(0)),
        ("hits", (1, 2 * 5), F(0)),
        ("hits", (8, 20), F(1, 24)),
        ("hits", (13, 20), F(1, 4)),
        ("hits", (14, 20), F(1, 4)),
        ("drawdown", F(1, 40), F(1, 8)),
        ("drawdown", F(1, 20), F(0)),
        ("drawdown", F(1, 2), F(0)),
        ("signal", F(1), F(1, 10)),  # the square of the coefficient of variation
        ("signal", F(4), F(0)),
        ("signal", F(441, 100), F(0)),
        ("signal", F(9), F(0)),
    ],
)
def test_each_component_of_the_score_is_clamped_to_its_weight(component: str, value: object, share: Fraction) -> None:
    weights = {"sharpe": F(3, 10), "hits": F(1, 4), "drawdown": F(1, 4), "signal": F(1, 5)}
    given = {"sharpe": "2", "hits": (10, 10), "drawdown": F(0), "signal": F(0), component: value}
    others = [fact(given[name]) for name in ("hits", "drawdown", "signal")]
    ratio_given = None if given["sharpe"] is None else ratio(given["sharpe"])
    found = own._History._score(others, ratio_given)  # noqa: SLF001
    assert found.sign_against(1 - weights[component] + share) == 0


def test_the_ceiling_of_a_fill_rate_is_its_best_completion(monkeypatch: pytest.MonkeyPatch) -> None:
    measured, _ = measured_over(SHORT, worlds.full_context(SHORT))
    draw = random.Random(20261231)  # noqa: S311 - a fixed deterministic sample
    at, unresolved = (G + DAY, 0), 0
    for _ in range(60):
        size = draw.choice((10, 20))
        parts = [draw.choice((None, F(0), F(1, 3), F(1))) for _ in range(draw.randint(0, size))]
        ends = [None if part is None else (G + 1, 0) for part in parts]
        orders = [
            own._Order((G, 0), end, part, None if end is None else end[0])  # noqa: SLF001
            for part, end in zip(parts, ends, strict=True)
        ]
        monkeypatch.setattr(measured, "_latest_orders", lambda *_, orders=orders: orders)
        rate, highest = measured.fill_rate(size, at)
        best = [F(1) if part is None else part for part in parts] + [F(1)] * (size - len(parts))
        assert highest == sum(best, F(0)) / size
        assert rate.category is (MISSING if None in parts else DEFINED if len(parts) == size else INSUFFICIENT)
        unresolved += None in parts
    assert 10 < unresolved < 60


def test_an_exception_covers_missing_history_of_its_own_classes_and_nothing_else() -> None:
    def excepted(status: object, classes: tuple[str, ...], covered: set[str]) -> bool:
        return own.GovernedPaperOwnHistoryCheck(CHECK.NO_DECAY_ALERT, status, classes, "").excepted_by(covered)  # type: ignore[arg-type]

    assert excepted(OPEN, ("U1",), {"U1"})
    assert excepted(OPEN, ("U1", "U2"), {"U1", "U2", "U3"})
    assert not excepted(OPEN, ("U1", "U2"), {"U1"})
    assert not excepted(OPEN, (), {"U1"})
    assert not any(excepted(status, ("U1",), {"U1"}) for status in (PASS, FAIL, BLOCKED))


def test_a_reading_is_found_by_its_decision_alone() -> None:
    evidence = history(SHORT)
    assert [evidence.reading_of(item.decision_sequence) for item in evidence.readings] == list(evidence.readings)
    for sequence in (-1, len(evidence.readings)):
        with pytest.raises(GovernedPaperOwnHistoryError, match="decision_without_a_reading"):
            evidence.reading_of(sequence)
    completed = {item.covered_class: item.effective_from_ns for item in evidence.completions}
    assert {name: evidence.completed_from(name) for name in ("U1", "U2", "U3", "U4")} == {
        "U1": None,
        "U2": None,
        **completed,
    }
    assert set(completed) == {"U3", "U4"}


@pytest.mark.parametrize(
    ("month", "quarter", "status"),
    [((5, 10), (6, 10), PASS), ((49, 100), (6, 10), FAIL), ((0, 0), (6, 10), BLOCKED), ((5, 10), (0, 0), BLOCKED)],
)
def test_the_hit_rate_alert_is_strict_and_uses_raw_rates_only(month: tuple, quarter: tuple, status: object) -> None:
    check = own._hit_rate_alert_check  # noqa: SLF001
    facts = [fact(item, count=item[1]) for item in (month, quarter)]
    assert check(*facts, 0, complete=True).status is status
    assert check(*facts, 0, complete=False).status is BLOCKED
