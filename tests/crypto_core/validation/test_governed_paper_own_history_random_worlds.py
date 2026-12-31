"""Own histories nobody chose (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1): random lineages, each recomputed from its ledgers alone.

A seed draws one SYNTHETIC, TEST_ONLY lineage: wins first, then losses among them, marks that breach the drawdown limit, final
rates published late, shallow books, and windows without a mark or without a book. ``Recomputed`` then answers what the evidence
answers, from the outcome's fills, cashflows, intents and protective attempts and from the dataset's records, by the text of D1
to D6 and P-1 to P-6: exact NAVs, 60-digit decimals for the roots, the state machine written a second time. It calls none of the
measured modules and never reads the derivation's order observations or equity path.

It takes as given: the engine's ledgers, a source that covers every publication, and an untouched EF-8 lifecycle.
"""

from __future__ import annotations

import bisect
import functools
import itertools
import random
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction

import pytest

from crypto_core.validation.governed_paper_own_history import (
    GovernedPaperOwnHistoryEvidence,
    GovernedPaperOwnHistoryQuantity,
)
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES,
    HistoricalExecutionGovernedPaperOutcome,
)

try:  # the helper pytest puts on the path of this directory
    import own_history_worlds as worlds
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import own_history_worlds as worlds

F = Fraction
At = tuple[int, int]  # an instant and the index of its phase
G, DAY, HOUR, WINDOW = worlds.G, worlds.DAY, worlds.HOUR, worlds.WINDOW
PHASES = HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES
FUNDING, PROTECTIVE, DECISION, FILL, MIDNIGHT, _ = range(len(PHASES))
STALE_NS = 9 * HOUR  # the oldest mark that still values a position in these worlds
DEFINED, INSUFFICIENT = "DEFINED", "PROVEN_INSUFFICIENT_HISTORY"
MISSING, UNDEFINED = "MISSING_OR_UNPROVEN_HISTORY", "COMPLETE_BUT_MATHEMATICALLY_UNDEFINED"


def drawn(seed: int) -> worlds.World:
    """The lineage of ``seed``: shorts of one or two windows, and what may go wrong around them."""

    draw = random.Random(seed)  # noqa: S311 - a reproducible choice of worlds, no secret
    days = draw.choice((36, 42, 48))
    windows, k, trips = days * 3, draw.randint(0, 3), []
    rates = [draw.choice(("0.000049900000000000", "0.000048000000000000")) for _ in range(windows)]
    prices = [F(100)] * (windows + 2)
    while k < windows - 3:
        held = draw.choice((1, 1, 1, 2))
        if draw.random() < 0.93:
            rate = draw.choice(("0.000101000000000000", "0.000110000000000000", "0.000120000000000000"))
            lost = len(trips) >= 6 and draw.random() < 0.45
            move = F(-draw.randint(1, 9) if lost else draw.randint(4, 40), 10)
            for j in range(k, k + held):
                rates[j], prices[j + 2] = rate, 100 - move
            trips.append(k + held)
        k += held + draw.choice((1, 1, 1, 2, 5))
    marks = {  # inside the last held window; 100 to 165 costs a 7-unit short 4.6 percent of the equity
        G + (last + 1) * WINDOW - draw.randint(1, 6) * HOUR: F(draw.choice((165, 175, 180, 190, 250)))
        for last in draw.sample(trips, draw.choice((0, 1, 2, 3)))
    }
    delay = draw.choice((worlds.DECISION_AT, worlds.DECISION_AT, HOUR, 5 * HOUR))
    late = draw.sample(range(5, windows - 9), draw.choice((0, 0, 1, 2)))
    return worlds.World(
        days=days,
        rates=tuple(rates),
        prices=tuple(prices),
        extra_marks=tuple(sorted(marks.items())),
        depths=tuple((j, F(draw.choice((175, 300)))) for j in draw.sample(range(1, windows), draw.choice((0, 3, 9)))),
        no_book=frozenset(draw.sample(range(1, windows), draw.choice((0, 0, 2, 5)))),
        no_mark=frozenset(draw.sample(range(3, windows), draw.choice((0, 0, 0, 1)))),
        settle_delay_ns=delay,
        published=tuple(
            (j, G + (j + 1) * WINDOW + delay + draw.choice((HOUR, 9 * HOUR, 49 * HOUR))) for j in sorted(late)
        ),
        delay_limit_ns=draw.choice((5 * worlds.MINUTE, 7 * HOUR, 9 * HOUR)),
        atr=F(draw.choice((12, 40))),
    )


def root(value: Fraction) -> Decimal:
    return (Decimal(value.numerator) / Decimal(value.denominator)).sqrt()


def spread(values: list[Fraction]) -> tuple[Fraction, Fraction]:
    """The arithmetic mean and the sample variance."""

    mean = sum(values, F(0)) / len(values)
    return mean, sum(((item - mean) ** 2 for item in values), F(0)) / (len(values) - 1)


class Recomputed:
    """The history of one world. ``now`` is everywhere the instant whose knowledge a question may use."""

    def __init__(self, world: worlds.World, outcome: HistoricalExecutionGovernedPaperOutcome) -> None:
        self.world, self.outcome = world, outcome
        self.nav = functools.cache(self._nav)
        records = worlds.dataset_and_run(world).dataset.records

        def series(name: str) -> list[tuple[int, int, Fraction]]:
            return sorted(
                (item.available_at_ns, item.event_time_ns, F(item.values[0].value))
                for item in records
                if item.series_id == name
            )

        self.marks, self.rates = series("mark"), series("funding-final")
        published = {event + WINDOW: visible for visible, event, _ in self.rates}
        booked = []  # (coordinate, change of the position, change of the cash, from when it is known)
        for fill in self.outcome.fills:
            if fill.outcome.value in ("FILLED", "PARTIALLY_FILLED"):
                signed = F(fill.filled_quantity) * (1 if fill.side.value == "BUY" else -1)
                cash = -signed * F(fill.fill_price) - abs(signed) * F(fill.fill_price) * F(5, 10_000)
                booked.append(((fill.execution_time_ns, FILL), signed, cash, fill.execution_time_ns))
        for item in self.outcome.funding_cashflows:
            cash = -F(item.position_quantity) * F(item.mark_price) * F(item.funding_rate)
            booked.append(((item.liability_time_ns, FUNDING), F(0), cash, published[item.liability_time_ns]))
        self.booked = sorted(booked, key=lambda item: item[0])
        self.places = [item[0] for item in self.booked]
        start = (F(0), F(world.initial_equity), G)
        self.behind = list(
            itertools.accumulate(
                self.booked,
                lambda last, item: (last[0] + item[1], last[1] + item[2], max(last[2], item[3])),
                initial=start,
            )
        )
        self.midnights = list(range(G, world.end_ns, DAY))
        # every coordinate at which the NAV or its knowledge can change
        self.moments = {visible for visible, _, _ in self.marks} | {event + STALE_NS + 1 for _, event, _ in self.marks}
        places = {(G, FUNDING), *self.places, *((item, MIDNIGHT) for item in self.midnights)}
        places |= {(item, FUNDING) for item in self.moments if G <= item < world.end_ns}
        self.points = [(at, *self.nav(at)) for at in sorted(places)]
        self.evaluations = self._evaluations()
        self.trades = self._trades()
        self.orders = self._orders()

    # -- the ledgers read once --

    def _evaluations(self) -> list[tuple[int, Fraction | None]]:
        """One evaluation per publication instant: the mean of the latest rates visible there, or None with fewer."""

        found, size = [], self.world.lookback
        for instant in sorted({visible for visible, _, _ in self.rates if visible < self.world.end_ns}):
            seen = sorted((event, rate) for visible, event, rate in self.rates if visible <= instant)[-size:]
            mean = sum((rate for _, rate in seen), F(0)) / size
            found.append((instant, mean if len(seen) == size else None))
        return found

    def _trades(self) -> list[tuple[At, bool, int]]:
        """Every stretch between two flat positions: where it closed, whether it earned anything, when that is known."""

        found = []
        position, net, known = F(0), F(0), G
        for at, change, cash, visible in self.booked:
            position, net, known = position + change, net + cash, max(known, visible)
            if position == 0 and change:
                found.append((at, net > 0, max(known, at[0])))
                net, known = F(0), G
        return found

    def _orders(self) -> list[tuple[At, Fraction, Fraction | None, At | None]]:
        """Every submitted order: where, how much it asked for, its filled fraction and where that was settled.

        A rejection that names no book was refused before the submission. An intent that met no book ends where its window
        closes, before the decision that closes it; one the evaluation ends stays open.
        """

        ledger = {item.intent_id: item for item in self.outcome.fills}
        booked = {item.execution_time_ns for item in self.outcome.fills if item.book_record_digest is not None}
        instants = [instant for instant, _ in self.evaluations] + [self.world.end_ns]
        sent = [(item.decision_time_ns, DECISION, item.intent_id, item) for item in self.outcome.intents]
        sent += [  # an attempt at the nanosecond of a fill is what that fill left behind
            (item.attempt_time_ns, FILL if item.attempt_time_ns in booked else PROTECTIVE, item.attempt_id, item)
            for item in self.outcome.protective_attempts
        ]
        found = []
        for instant, phase, name, item in sorted(sent, key=lambda entry: entry[:2]):
            fill, asked = ledger.get(name), F(item.requested_quantity)
            settled: tuple[Fraction | None, At | None] = (None, None)
            if fill is not None and fill.outcome.value == "UNFILLED":
                following = next(other for other in instants if other > instant)
                closes = min(instant + self.world.delay_limit_ns, following)
                if phase == DECISION and closes < self.world.end_ns:
                    settled = (F(0), (closes, PROTECTIVE))
            elif fill is not None:
                if fill.outcome.value == "REJECTED" and fill.book_record_digest is None:
                    continue
                settled = (F(fill.filled_quantity) / asked, (fill.execution_time_ns, FILL))
            found.append(((instant, phase), asked, *settled))
        return found

    # -- one quantity at one coordinate --

    def _nav(self, at: At) -> tuple[Fraction | None, int]:
        """The own NAV and from when it is known; None while an open position has no mark within its bound."""

        position, cash, known = self.behind[bisect.bisect_right(self.places, at)]
        if position == 0:
            return cash, known
        _, event, price = max((item for item in self.marks if item[0] <= at[0]), key=lambda item: item[1])
        return (cash + position * price if at[0] - event <= STALE_NS else None), known

    def completed(self, at: At) -> int:
        """The UTC days behind ``at``: a day ends in the last phase of the midnight after it."""

        return max((at[0] - G - (at[1] < MIDNIGHT)) // DAY, 0)

    def ends(self, first: int, last: int) -> list[tuple[Fraction | None, int]]:
        """The NAVs that open the days ``first`` to ``last``."""

        genesis = (F(self.world.initial_equity), G)
        return [self.nav((G + day * DAY, MIDNIGHT)) if day else genesis for day in range(first, last + 1)]

    def sharpe(self, at: At, now: int) -> tuple[str, Decimal | None]:
        completed = self.completed(at)
        ends = self.ends(max(completed - 30, 0), completed)
        if any(value is None or known > now for value, known in ends):
            return MISSING, None
        if completed < 30:
            return INSUFFICIENT, None
        values = [value for value, _ in ends]
        mean, variance = spread([later / earlier - 1 for earlier, later in itertools.pairwise(values)])  # type: ignore[operator]
        if variance == 0:
            return UNDEFINED, None
        value = root(365 * mean**2 / variance)
        return DEFINED, value if mean >= 0 else -value

    def variation(self, at: At) -> Decimal | None:
        window = [
            item for instant, item in self.evaluations if at[0] - 30 * DAY < instant and (instant, DECISION) <= at
        ]
        if len(window) < 2 or None in window:
            return None
        mean, variance = spread(window)  # type: ignore[arg-type]
        return root(variance / mean**2) if mean > 0 else None

    def hits(self, days: int, at: At, now: int) -> tuple[int, int] | None:
        window = [item for item in self.trades if at[0] - days * DAY < item[0][0] and item[0] <= at]
        if any(known > now for _, _, known in window):
            return None
        return sum(win for _, win, _ in window), len(window)

    def drawdown(self, at: At, now: int) -> Fraction | None:
        """Exact only while every point since the genesis has a value that is known."""

        value, known = self.nav(at)
        path = [item[1:] for item in self.points if item[0] <= at]
        if value is None or known > now or any(nav is None or late > now for nav, late in path):
            return None
        return 1 - value / max(value, *(nav for nav, _ in path))  # type: ignore[type-var]

    def breached(self, at: At, now: int) -> bool:
        """Whether the points known at ``now`` prove a drawdown of 5 percent or more at ``at``."""

        value, known = self.nav(at)
        if value is None or known > now:
            return False
        seen = [nav for place, nav, late in self.points if place <= at and nav is not None and late <= now]
        return 1 - value / max(value, *seen) >= F(1, 20)

    def score(self, at: At, now: int) -> Decimal | None:
        (category, sharpe), variation = self.sharpe(at, now), self.variation(at)
        hits, drawdown = self.hits(30, at, now), self.drawdown(at, now)
        if category != DEFINED or variation is None or hits is None or drawdown is None:
            return None
        rate = F(1, 2) if hits[1] < 10 else min(max((F(*hits) - F(35, 100)) / F(30, 100), F(0)), F(1))
        exact = (rate + max(1 - drawdown / F(5, 100), F(0))) / 4
        clamped = min(max(sharpe / 2, Decimal(0)), Decimal(1))  # type: ignore[operator]
        steady = max(1 - variation / 2, Decimal(0))
        return clamped * 3 / 10 + Decimal(exact.numerator) / Decimal(exact.denominator) + steady / 5

    def fill_rate(self, size: int, at: At) -> tuple[str, int, Fraction | None]:
        """The latest ``size`` submissions a reading at ``at`` knows of; its own decision's order is not among them."""

        before = [item for item in self.orders if item[0] < at or (item[0] == at and at[1] != DECISION)][-size:]
        if any(settled is None or settled > at for _, _, _, settled in before):
            return MISSING, len(before), None
        if len(before) < size:
            return INSUFFICIENT, len(before), None
        return DEFINED, size, sum((fraction for _, _, fraction, _ in before), F(0)) / size  # type: ignore[misc]

    def completions(self) -> list[tuple[str, At]]:
        """Where the latest 30 days, 10 orders and 20 orders are first all there and all known (no world has 90 days)."""

        places = {(known, FUNDING) for _, known in self.ends(0, len(self.midnights) - 1)}
        places |= {settled for _, _, _, settled in self.orders if settled is not None}
        places |= {(item, MIDNIGHT) for item in self.midnights}
        inside = sorted(at for at in places if at[0] < self.world.end_ns)
        found = [("U1", at) for at in inside if self.sharpe(at, at[0])[0] in (DEFINED, UNDEFINED)][:1]
        for name, size in (("U3", 10), ("U4", 20)):
            found += [(name, at) for at in inside if self.fill_rate(size, at)[0] == DEFINED][:1]
        return found

    # -- the state machine a second time --

    def disabled_in_truth(self, at: At) -> int | None:
        """The first instant that proves a disable condition nobody could know at ``at``; None where there is none."""

        late = {known for place, _, known in self.points if place <= at}
        late |= {known for place, _, known in self.trades if place <= at}
        late |= {known for _, known in self.ends(0, self.completed(at))}
        for now in sorted(item for item in late if item > at[0]):
            score = self.score(at, now)
            if self.breached(at, now) or (score is not None and score < Decimal("0.3")):
                return now
        return None

    def coordinates(self) -> list[At]:
        """Everywhere an input of the score, the drawdown or their knowledge can change; a window also moves 30 days on."""

        decided = {instant for instant, _ in self.evaluations}
        filled = {at[0] for at in self.places if at[1] == FILL}
        instants = self.moments | decided | filled | set(self.midnights)
        instants |= {at[0] for at in self.places} | {known for _, _, _, known in self.booked}
        instants |= {item + 30 * DAY for item in instants}
        phases = ((FUNDING, instants), (DECISION, decided), (FILL, filled), (MIDNIGHT, set(self.midnights)))
        return sorted(
            (item, phase) for phase, here in phases for item in here if G <= item < self.world.end_ns and item in here
        )

    def transitions(self) -> list[tuple[int, int, str]]:
        """PRDV4 §1.6 with P-3: every coordinate makes at most one transition, and no input changes between two of them."""

        state, proof = "STATE_NOT_ESTABLISHED", None
        found: list[tuple[int, int, str]] = []
        episodes: list[int] = []
        later: list[int] = []  # when a disable condition of an earlier coordinate becomes known
        for at in self.coordinates():
            if state == "DISABLED" and proof is not None and proof + 48 * HOUR <= at[0]:
                due, proof = (proof + 48 * HOUR, FUNDING), None
                score = self.score(due, due[0])
                if score is not None and score >= Decimal("0.4") and not self.breached(due, due[0]):
                    state = "WARNING"
                    found.append((*due, state))
                    if due == at:
                        continue
            score, breached = self.score(at, at[0]), self.breached(at, at[0])
            learned = any(item <= at[0] for item in later)
            later = [item for item in later if item > at[0]]
            ill = breached or (score is not None and score < Decimal("0.3"))
            if (ill or learned) and state != "DISABLED":
                again = any(at[0] - 30 * DAY < item for item in episodes)
                episodes.append(at[0])
                state, proof = "QUARANTINE" if again else "DISABLED", None
                found.append((*at, state))
            if state == "QUARANTINE":  # nothing but a release ends it, and this lineage has none
                break
            if state == "DISABLED":  # a coordinate that learns of an earlier condition can itself prove 0.40
                healthy = not ill and score is not None and score >= Decimal("0.4")
                proof = (at[0] if proof is None else proof) if healthy else None
            elif score is not None:
                target = "ACTIVE" if score >= Decimal("0.7") else "WARNING"
                if state != target:
                    state = target
                    found.append((*at, state))
            else:
                hidden = self.disabled_in_truth(at)
                later += [] if hidden is None else [hidden]
        return found


def holds(quantity: GovernedPaperOwnHistoryQuantity, value: Decimal | Fraction) -> None:
    """The certified bounds hold ``value`` and are at most two units of the eighteenth decimal apart."""

    low, high, exact = F(quantity.lower), F(quantity.upper), F(value)  # type: ignore[arg-type]
    assert low - F(1, 10**40) <= exact <= high + F(1, 10**40), quantity
    assert high - low <= F(2, 10**18), quantity


def class_of(rate: Fraction) -> str:
    """D5 as its text orders it, from the worst class up."""

    if rate < F(1, 2):
        return "HALTED"
    if rate <= F(7, 10):
        return "IMPAIRED"
    return "DEGRADED" if rate <= F(9, 10) else "OPTIMAL"


def compared(world: worlds.World) -> tuple[GovernedPaperOwnHistoryEvidence, Counter]:
    """The evidence of ``world`` once all of it agreed with ``Recomputed``, and how many values were compared."""

    outcome = worlds.outcome_of(world)
    evidence, own = worlds.history_over(world, worlds.full_context(world), outcome), Recomputed(world, outcome)
    assert [(item.time_ns, item.scalar) for item in evidence.evaluations] == [
        (instant, None if scalar is None else str(scalar)) for instant, scalar in own.evaluations
    ]
    assert [
        ((item.closed_at_ns, PHASES.index(item.closed_phase)), item.win, item.known_from_ns) for item in evidence.trades
    ] == [*own.trades]
    assert [item.visible_from_ns for item in evidence.trades] == [known for _, _, known in own.trades]
    settled = [(at[0], visible, str(cash)) for at, _, cash, visible in own.booked if at[1] == FUNDING]
    assert [(item.liability_ns, item.published_ns, item.amount) for item in evidence.settlements] == settled
    assert [
        ((item.submitted_at_ns, PHASES.index(item.submitted_phase)), item.requested_quantity, item.fill_fraction)
        for item in evidence.orders
    ] == [(at, str(asked), None if part is None else str(part)) for at, asked, part, _ in own.orders]
    completions = [(item.covered_class, (item.time_ns, PHASES.index(item.phase))) for item in evidence.completions]
    assert completions == own.completions()
    seen: Counter = Counter(
        trades=len(own.trades), orders=len(own.orders), completions=len(completions), settlements=len(settled)
    )
    with localcontext() as context:
        context.prec = 60
        for reading in (*evidence.readings, *evidence.rebalances):
            at = (reading.time_ns, PHASES.index(reading.phase))
            hits = own.hits(30, at, at[0])
            category, sharpe = own.sharpe(at, at[0])
            assert reading.quantity("sharpe_30d").category.value == category, (at, category)
            for name, value in (
                ("sharpe_30d", sharpe),
                ("edge_health", own.score(at, at[0])),
                ("drawdown", own.drawdown(at, at[0])),
                ("signal_coefficient_of_variation_30d", own.variation(at)),
                ("hit_rate_30d", F(*hits) if hits and hits[1] else None),
            ):
                quantity = reading.quantity(name)
                assert (quantity.category.value == DEFINED) is (value is not None), (at, name, value)
                if value is not None:
                    holds(quantity, value)
                    seen[name] += 1
            assert (reading.quantity("hit_rate_30d").category.value == MISSING) is (hits is None), at
            for size in (10, 20):
                quantity = reading.quantity(f"fill_rate_{size}")
                category, count, rate = own.fill_rate(size, at)
                assert (quantity.category.value, quantity.observations) == (category, count), (at, size)
                if rate is not None:
                    holds(quantity, rate)
                    seen["fill_rates"] += 1
            # the class is that of the exact rate of 20 orders and stands beside no other check
            classes = [(item.name.value, item.execution_class.value) for item in reading.checks if item.execution_class]
            of_twenty = own.fill_rate(20, at)[2]
            expected = [] if of_twenty is None else [("last_20_orders_fill_rate_above_0_70", class_of(of_twenty))]
            assert classes == expected, at
            seen["classes"] += len(classes)
        states = own.transitions()
    assert [(item.time_ns, PHASES.index(item.phase), item.state.value) for item in evidence.transitions] == states
    # what a decision finds in force: each stretch is new, and it carries the state of the latest transition behind it
    changes = [(at + (phase > DECISION), state) for at, phase, state in states]
    spans = [(item.effective_from_ns, item.state.value, item.proven) for item in evidence.state_spans]
    assert all(before[0] < after[0] and before[1:] != after[1:] for before, after in itertools.pairwise(spans))
    for start, state, _ in spans:
        assert state == [name for at, name in [(G, "STATE_NOT_ESTABLISHED"), *changes] if at <= start][-1]
    return evidence, seen


@pytest.mark.parametrize(
    ("seed", "states", "last_cause"),
    [  # the few seeds of a wide scan that reach between them every state and every way into it
        (4, "DISABLED WARNING ACTIVE WARNING ACTIVE", "edge_health_at_or_above_0_70"),
        (29, "ACTIVE DISABLED WARNING ACTIVE", "edge_health_at_or_above_0_70"),
        (27, "DISABLED WARNING QUARANTINE", "drawdown_at_or_above_the_family_limit"),  # twice within 30 days
        (2349, "ACTIVE WARNING ACTIVE DISABLED", "disable_condition_known_later"),  # a late rate hid the breach
        (3231, "DISABLED", "drawdown_at_or_above_the_family_limit"),  # then an open position loses its mark
    ],
)
def test_a_random_lineage_has_the_history_its_ledgers_prove(seed: int, states: str, last_cause: str) -> None:
    evidence, seen = compared(drawn(seed))
    assert " ".join(item.state.value for item in evidence.transitions) == states
    assert evidence.transitions[-1].cause == last_cause
    assert min(seen["trades"], seen["orders"] // 2, seen["fill_rates"] // 6, seen["sharpe_30d"]) >= 23
    assert (seen["edge_health"] >= 20) is (seed != 3231)  # without an exact drawdown there is no score
    assert seen["completions"] == 3
    assert min(seen["settlements"], seen["classes"]) >= 20
