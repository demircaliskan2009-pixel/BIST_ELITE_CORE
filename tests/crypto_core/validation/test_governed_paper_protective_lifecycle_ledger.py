"""The independent ledger of one governed evaluation's protective lifecycle (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1).

SYNTHETIC TEST VALUES ONLY. Each evaluation goes the whole way: authenticated synthetic sources, the plan derived from them,
the one engine's re-run, and the ledger that rebuilds that re-run from the same sources. WC-nn and T/R/E-nn name the cases
and requirements of ``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md``. No liquidity state has an authorized
producer, so the participation rate here is 1/100 where the worked cases take 1/50: every participation allowance is half of
theirs, and the quantities of a few cases are scaled with it.
"""

from __future__ import annotations

import ast
import functools
import random
from collections.abc import Callable, Iterable, Iterator
from dataclasses import fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction
from pathlib import Path

import pytest

from crypto_core.validation import governed_paper_protective_lifecycle_ledger as ledger_module
from crypto_core.validation import historical_execution_economics as engine
from crypto_core.validation.governed_paper_protective_ledger import (
    GovernedPaperProtectiveLedgerContext,
    governed_paper_protective_ledger_schedule_bounds,
)
from crypto_core.validation.governed_paper_protective_lifecycle_ledger import (
    GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE,
    GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_DIGEST,
    GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_NON_CLAIM_FLAGS,
    GovernedPaperLifecycleCapStatus,
    GovernedPaperLifecycleEvent,
    GovernedPaperLifecycleEventKind,
    GovernedPaperProtectiveLifecycleEvidence,
    GovernedPaperProtectiveLifecycleLedgerError,
    GovernedPaperUnfulfilledObligation,
    derive_governed_paper_protective_lifecycle_ledger,
    governed_paper_protective_lifecycle_event_chain_intact,
    governed_paper_protective_lifecycle_evidence_digest,
    governed_paper_protective_lifecycle_evidence_to_dict,
    governed_paper_protective_lifecycle_halted_at,
    governed_paper_protective_lifecycle_open_at,
    governed_paper_protective_lifecycle_prefix_digest,
)
from crypto_core.validation.historical_execution_economics import (
    HistoricalExecutionGovernedPaperOutcome,
    HistoricalExecutionLiquidityWindow,
)
from crypto_core.validation.historical_position_management_policy import (
    HISTORICAL_PROTECTIVE_MISS_REASON_ORDER,
    POSITION_MANAGEMENT_V3_RULE_SET,
    HistoricalProtectiveMissReason,
)

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import test_governed_paper_market_volume as gmvt
    import test_governed_paper_protective_plan as pgt
    import test_historical_execution_protective_lifecycle as lifet
    import test_historical_execution_protective_plan as pt
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_governed_paper_market_volume as gmvt
    from tests.crypto_core.validation import test_governed_paper_protective_plan as pgt
    from tests.crypto_core.validation import test_historical_execution_protective_lifecycle as lifet
    from tests.crypto_core.validation import test_historical_execution_protective_plan as pt

F = Fraction
SECOND, MINUTE, HOUR, DAY = pt.SECOND, pt.MINUTE, pt.HOUR, pt.DAY
T0, D1, UNIT = pt.T0, pt.D1, pt.UNIT
Book, Small = pt.Book, pt.Small
KS4, SS4, KS3, SS3, KS2, SS2 = pt.KS4, pt.SS4, pt.KS3, pt.SS3, pt.KS2, pt.SS2
EVENT = GovernedPaperLifecycleEventKind
CAP = GovernedPaperLifecycleCapStatus
WHY = HistoricalProtectiveMissReason
GATE = pt.GATE
ANY, authority_of = pgt.ANY, pgt.authority_of
APPLIES, UNPROVEN, CLEAR = GATE.APPLIES, GATE.UNPROVEN, GATE.DOES_NOT_APPLY
# the sense of ENGINE_UNREPRESENTABLE: a required split without a construction, or what is left when nothing else is proven
SPLIT, RESIDUAL = "splitting_gate_applies", "no_fill_at_the_deadline_instant"
FAIL = GovernedPaperProtectiveLifecycleLedgerError


@pytest.fixture(autouse=True, scope="module")
def _synthetic_sources() -> Iterator[None]:
    """The TEST-ONLY approval tables, and one proof per archive and economics object (``pt.remembered``)."""

    with pgt.synthetic_tables(), pgt.remembered_proofs():
        yield


# --- one evaluation, end to end -------------------------------------------------------------------------------------------------


class Evaluation:
    """The sources of one world, the plan they prove, the engine's re-run under it, and the ledger of that re-run."""

    def __init__(  # noqa: PLR0913 - the governed facts of one evaluation
        self,
        small: Small,
        *transitions: tuple[int, str, int, int],
        proofs: tuple = (),
        states: tuple = (),
        authority: object = ANY,
        ctr: object = ANY,
        volume: object = ANY,
    ) -> None:
        self.small, self.transitions, self.states = small, transitions, states
        self.sources = pgt.sources_of(small, authority=authority, proofs=proofs, ctr=ctr, volume=volume)
        self.plan = pgt.derive(self.sources, *transitions, states=states)
        halt, flatten = governed_paper_protective_ledger_schedule_bounds(
            GovernedPaperProtectiveLedgerContext(self.sources.integrity_proofs),
            book_source_digest=self.sources.book_source_digest,
            horizon_ns=self.sources.horizon_ns,
        )
        self.schedule = {
            "protective_windows": self.sources.protective_windows,
            "exposure_halt_from_ns": halt,
            "flatten_windows": flatten,
        }
        self.outcome = pt.governed(small, self.plan, **self.schedule)

    def ledger(
        self, read: HistoricalExecutionGovernedPaperOutcome | None = None, **changes: object
    ) -> GovernedPaperProtectiveLifecycleEvidence:
        read = self.outcome if read is None else read
        ladder = pgt.ladder_of(self.sources, *self.transitions, governed_outcome_digest=read.outcome_digest)
        arguments = {"outcome": read, "ladder": ladder, "system_states": self.states, **changes}
        return derive_governed_paper_protective_lifecycle_ledger(self.sources, **arguments)  # type: ignore[arg-type]


def verified(small: Small, *transitions: tuple[int, str, int, int], **governance: object):  # noqa: ANN201
    evaluation = Evaluation(small, *transitions, **governance)  # type: ignore[arg-type]
    evidence = evaluation.ledger()
    assert evidence.plan_is_derived is True
    assert all(governed_paper_protective_lifecycle_event_chain_intact(item) for item in evidence.excursions)
    return evidence


def events(
    evidence: GovernedPaperProtectiveLifecycleEvidence, *kinds: GovernedPaperLifecycleEventKind
) -> list[GovernedPaperLifecycleEvent]:
    return [item for one in evidence.excursions for item in one.events if not kinds or item.kind in kinds]


def path(evidence: GovernedPaperProtectiveLifecycleEvidence, *kinds: object) -> list[tuple]:
    """``(event, at, C, F, remaining)`` of every event, or of those ``kinds``."""

    return [
        (item.kind, item.time_ns - T0, F(item.closed_quantity), F(item.consumed_quantity), F(item.remaining_quantity))
        for item in events(evidence, *kinds)  # type: ignore[arg-type]
    ]


def misses(evidence: GovernedPaperProtectiveLifecycleEvidence) -> list[GovernedPaperUnfulfilledObligation]:
    return [item.content for item in events(evidence, EVENT.DEADLINE_MISSED)]  # type: ignore[misc]


def told(miss: GovernedPaperUnfulfilledObligation) -> tuple:
    """``(kind, owed, causes in their order, the sense of ENGINE_UNREPRESENTABLE)``; the first cause names the miss."""

    assert miss.reason is miss.causes[0]
    assert (WHY.ENGINE_UNREPRESENTABLE in miss.causes) is bool(miss.unrepresentable_because)
    return miss.kind, F(miss.owed_quantity), miss.causes, miss.unrepresentable_because


def caps(miss: GovernedPaperUnfulfilledObligation) -> list[tuple]:
    """``(cap, status, allowed)`` in the order of the references, each P-A before its P-B, then the strict request bound."""

    return [(item.cap, item.status, None if item.allowed is None else F(item.allowed)) for item in miss.caps]


def gates(miss: GovernedPaperUnfulfilledObligation) -> list[object]:
    return [item.splitting_gate for item in miss.references]


def grid(value: Fraction) -> Fraction:
    """The accepted quantity grid: truncated toward zero at 18 decimals."""

    return F(int(value * 10**18), 10**18)


# --- the clock of a schedule that crosses midnight ---------------------------------------------------------------------------------

MIDNIGHT = lifet.ANCHOR + DAY - T0
NEW_DAY = MIDNIGHT + 2 * MINUTE  # the finished day's volume is known one minute after it ends, so an ADV reads it here
D2 = MIDNIGHT + 10 * SECOND  # the third decision
JUST = F("0.00000000000000005")  # added to a depth: 2% of it is one grid unit


def clock(join: int) -> Callable[[object], int]:
    """Minute -> offset, for a schedule whose minute ``join`` is the first one of the next UTC day that has its own ADV."""

    return lambda minute: NEW_DAY + round((F(minute) - join) * MINUTE)  # type: ignore[arg-type]


@functools.cache
def two_days(adv: int | None, adv_full: int | None, tape: tuple[tuple[int, object], ...] = (), last: int = 0):  # noqa: ANN201
    """The volume source whose frozen ADV is ``adv`` for an anchor of the evaluation's first UTC day and ``adv_full`` for one
    of its second (None: a day of that window is missing). ``tape`` holds ``(offset, quantity)`` trades of the second day, and
    minute statements cover it from ``NEW_DAY`` to the offset ``last``."""

    least = min(item for item in (adv, adv_full) if item is not None)
    first = 30 * adv - 29 * least if adv is not None else None
    final = 30 * adv_full - 29 * least if adv_full is not None else None
    days = [*(() if first is None else (first,)), *[least] * 29, *(() if final is None else (final,))]
    trades, statements = gmvt.month(days, lifet.ANCHOR - (30 if first is not None else 29) * DAY)
    known = len(trades)
    for index, (at, quantity) in enumerate(tape):
        trades.append(gmvt.Trade(f"tape-{index}", T0 + at, gmvt.amount(quantity), T0 + at))  # type: ignore[arg-type]
    for at in range(NEW_DAY, last, MINUTE):
        statements.append(gmvt.statement(T0 + at, T0 + at + MINUTE, trades[known:]))
    return gmvt.context(trades, statements, through=lifet.ANCHOR + 40 * DAY, source=pgt.volume_source())


def night(join: int, small: dict[str, object], *books: Book) -> tuple[Small, dict[str, object]]:
    """A world that runs into its second UTC day, and a CTR source of 5 around the schedule."""

    at = clock(join)
    world = Small(**{"quantity": F(40), "deep": True, "hours": 17, "books": books, **small})  # type: ignore[arg-type]
    return world, {"ctr": pgt.ctr_context(5, start=at(0) - 2 * MINUTE, end=at(75))}


# --- A. the chain from the obligation to the fill ------------------------------------------------------------------------------------


@pytest.mark.parametrize("side", pt.SIDES)
@pytest.mark.parametrize("cause", ["STOP", "MAX_HOLD"])
def test_a_v1_exit_asks_for_everything_outside_both_request_limits(side: str, cause: str) -> None:
    # WC-02, WC-47, WC-56, WC-57, WC-72, T-03, T-06, T-16, T-17, T-26, E-01, E-02, E-08, E-09, E-10, E-11, E-12, E-15,
    # E-16, E-22
    """No CTR is qualified, and the request is far above 2% of the depth."""

    due, marks, quiet = 24 * HOUR, (), (0, 0)
    if cause == "STOP":  # up to 101: the stop trails 1.2 behind it, and the factor of a proven KS-1 makes that 0.9
        due, quiet = HOUR, (0, DAY)
        marks = ((10 * MINUTE, pt.favourable(side, "1")), (due - SECOND, pt.favourable(side, "0.1")))  # at the stop
    books = (
        Book(due + 20 * SECOND, half_spread=F(-1)),  # crossed
        Book(due + MINUTE, F(1000), half_spread=F(1, 4) + F(1, 10**6)),  # just wider than the 50 bps the policy admits
        Book(due + 2 * MINUTE, F(0)),
        Book(due + 3 * MINUTE, F(200), half_spread=F(1, 4)),  # exactly 50 bps; the fill model takes 4
        Book(due + 4 * MINUTE, F(600)),  # and 12 here
    )
    hours = 2 if cause == "STOP" else 26
    small = Small(side=side, books=books, marks=marks, hours=hours, quiet=quiet, deep=True)
    transitions = ((20 * MINUTE, "FUNDING", 0, 1),) if cause == "STOP" else ()
    evidence = verified(small, *transitions, ctr=None, volume=None)
    (excursion,) = evidence.excursions
    assert (excursion.direction, excursion.closed_ns) == (side, T0 + due + 4 * MINUTE)
    triggered = next(item for item in events(evidence, EVENT.V1_TRIGGERED))
    assert (triggered.content.trigger, triggered.content.trigger_time_ns) == (cause, T0 + due)  # type: ignore[union-attr]
    if cause == "STOP":
        steps = [item.content for item in events(evidence, EVENT.STOP_STEP)]
        assert [(F(item.width), F(item.stop_price)) for item in steps] == [  # type: ignore[union-attr]
            (F("1.2"), pt.favourable(side, "-1.2")),
            (F("1.2"), pt.favourable(side, "-0.2")),
            (F("0.9"), pt.favourable(side, "0.1")),
        ]
        assert triggered.content.stop_price == triggered.content.mark_price  # type: ignore[union-attr]
    sent = [item.content for item in events(evidence, EVENT.V1_SENT)]
    assert [F(item.requested_quantity) for item in sent] == [10, 10, 10, 10, 6]  # type: ignore[union-attr]
    closing = "SELL" if side == "LONG" else "BUY"
    for item in sent:
        assert (item.exit_class, item.side, item.request_test, item.caps, item.references) == (
            cause,
            closing,
            None,
            (),
            (),
        )  # type: ignore[union-attr]
        assert item.trigger_proof_digest == ""  # type: ignore[union-attr]
        assert item.protective_authority_digest == evidence.protective_authority_digest is not None  # type: ignore[union-attr]
    results = [item.content for item in events(evidence, EVENT.BOOK_UNAVAILABLE, EVENT.V1_FILLED)]
    assert [(item.reason, None if item.fill is None else F(item.fill.filled_quantity)) for item in results] == [  # type: ignore[union-attr]
        ("book_crossed", None),
        ("spread_exceeds_max", None),
        ("insufficient_depth", None),
        ("visible_depth_cap_partial_remainder_cancelled", 4),
        ("filled", 6),
    ]
    assert F(results[3].fill.cancelled_quantity) == 6  # type: ignore[union-attr]
    assert [item.kind for item in events(evidence)][-3:] == [EVENT.V1_FILLED, EVENT.DISCHARGED, EVENT.EXCURSION_CLOSED]


def test_a_stop_waits_for_its_protective_window_and_its_obligation_stays() -> None:
    # WC-72, R-17, E-22, E-23
    small = Small(books=(Book(3 * MINUTE), Book(6 * MINUTE)), marks=((MINUTE, F(98)),), hours=1, deep=True)
    seen, opens = MINUTE + SECOND, 5 * MINUTE
    refused = [(EVENT.V1_TRIGGERED, seen, 0, 0, 10), (EVENT.AUTHORITY_UNPROVEN, seen, 0, 0, 10)]
    closed = [
        (EVENT.V1_SENT, opens, 0, 0, 10),
        (EVENT.V1_FILLED, 6 * MINUTE, 0, 0, 0),
        (EVENT.DISCHARGED, 6 * MINUTE, 0, 0, 0),
        (EVENT.EXCURSION_CLOSED, 6 * MINUTE, 0, 0, 0),
    ]
    for authority, expected in (
        (authority_of(end=MINUTE), refused),  # it expired before the trigger was seen
        (authority_of(MINUTE), refused),  # or was revoked
        (authority_of(start=opens), [*refused, *closed]),
    ):
        evidence = verified(small, authority=authority)
        assert path(evidence)[2:] == expected
        attempt = events(evidence, EVENT.AUTHORITY_UNPROVEN)[0].content
        assert (attempt.exit_class, F(attempt.requested_quantity)) == ("STOP", 10)  # type: ignore[union-attr]
        assert attempt.refused == "governed_paper_protective_authority_missing"  # type: ignore[union-attr]


def test_the_ledger_finds_the_execution_book_by_the_exact_latency_and_observation_bounds() -> None:
    # E-05, E-06, EX-11
    sent, latency = 5 * MINUTE, pt.economics_policy().latency_ns
    early = Book(sent + latency - 1, age=1)  # observed in time, visible one nanosecond too soon
    known = Book(sent + latency + 1, age=latency + 1)  # observed at the very instant of the child
    later = Book(sent + latency + 2, age=latency + 1)  # observed one nanosecond after it
    exact = Book(sent + latency, age=1)
    for books, expected in (((early, known, later), later.at), ((early, exact), exact.at)):
        small = Small(books=(Book(sent), *books), hours=1, deep=True)
        evidence = verified(small, (sent, "FUNDING", 0, 2))
        assert path(evidence, EVENT.CHILD_SENT, EVENT.CHILD_FILLED)[:2] == [
            (EVENT.CHILD_SENT, sent, 0, 0, 10),
            (EVENT.CHILD_FILLED, expected, 5, 5, 5),
        ]


@pytest.mark.parametrize("side", pt.SIDES)
def test_a_reduction_then_a_full_closure_run_from_their_proofs_to_verified_zero(side: str) -> None:
    # R-06, R-09, R-10, R-18, R-20, R-31, E-13, E-14, E-32, E-38
    """Every step rests on verified fills alone."""

    # KS-2 at minute 1 asks for half of 10 at once; KS-3 at minute 4 asks for the other 5 along a line of 30 minutes
    late = 34 * MINUTE - 5 * SECOND
    books = tuple(Book(at) for at in (2 * MINUTE, 3 * MINUTE, 14 * MINUTE, 24 * MINUTE, late, 35 * MINUTE, 36 * MINUTE))
    small = Small(side=side, books=books, deep=True)
    evidence = verified(
        small, (MINUTE, "FUNDING", 0, 2), (4 * MINUTE, "FILL", 2, 3), volume=pgt.volume_context(48_000_000)
    )
    first = grid(5 * F(10, 30))
    second = grid(5 * F(20, 30) - first)
    third = grid(5 * F(1795, 1800) - first - second)
    rest = 5 - first - second - third
    kept = (EVENT.STOP_STEP, EVENT.EXCURSION_OPENED)
    assert [row for row in path(evidence) if row[0] not in kept] == [
        (EVENT.OPENED, MINUTE, 0, 0, 10),
        (EVENT.CHILD_SENT, 2 * MINUTE, 0, 0, 10),
        (EVENT.CHILD_FILLED, 3 * MINUTE, 5, 5, 5),
        (EVENT.REDUCTION_SATISFIED, 3 * MINUTE, 5, 5, 5),
        (EVENT.MERGED, 4 * MINUTE, 5, 5, 5),
        (EVENT.CHILD_SENT, 14 * MINUTE, 5, 5, 5),
        (EVENT.CHILD_FILLED, 24 * MINUTE, 5 + first, 5 + first, 5 - first),
        (EVENT.CHILD_SENT, 24 * MINUTE, 5 + first, 5 + first, 5 - first),
        (EVENT.CHILD_FILLED, late, 5 + first + second, 5 + first + second, 5 - first - second),
        (EVENT.CHILD_SENT, late, 5 + first + second, 5 + first + second, 5 - first - second),
        (EVENT.CHILD_FILLED, 35 * MINUTE, 10 - rest, 10 - rest, rest),
        (EVENT.CHILD_SENT, 35 * MINUTE, 10 - rest, 10 - rest, rest),
        (EVENT.DEADLINE_MISSED, 35 * MINUTE, 10 - rest, 10 - rest, rest),
        (EVENT.CHILD_FILLED, 36 * MINUTE, 10, 10, 0),
        (EVENT.DISCHARGED, 36 * MINUTE, 10, 10, 0),
        (EVENT.EXCURSION_CLOSED, 36 * MINUTE, 10, 10, 0),
    ]
    opened, merged = (item.content for item in events(evidence, EVENT.OPENED, EVENT.MERGED))
    assert opened.schedule_id == merged.schedule_id and opened.anchor_digest == merged.anchor_digest  # type: ignore[union-attr]
    assert (F(merged.anchor_quantity), merged.anchor_ns) == (10, T0 + MINUTE)  # type: ignore[union-attr]
    assert merged.reference.parent_quantities == (pt.d(5),)  # type: ignore[union-attr]
    assert (merged.closure_deadline_before_ns, merged.closure_deadline_after_ns) == (None, T0 + 34 * MINUTE)  # type: ignore[union-attr]
    (miss,) = misses(
        evidence
    )  # the deadline is tested at the first instant after it, on the facts of its own nanosecond
    assert (miss.deadline_ns, miss.evaluated_at_ns) == (T0 + 34 * MINUTE, T0 + 35 * MINUTE)
    assert told(miss) == (KS3, 5 - first - second, (WHY.ENGINE_UNREPRESENTABLE,), RESIDUAL)
    assert (F(miss.closed_quantity), F(miss.remaining_exposure)) == (5 + first + second, rest)
    closing = events(evidence, EVENT.EXCURSION_CLOSED)[0].content
    assert F(closing.realized_net_pnl) == F(closing.realized_gross_pnl) - F(closing.fees) + F(closing.funding)  # type: ignore[union-attr]


# --- B. missed deadlines: every true cause, its evidence, and the one that is named ---------------------------------------------------

NO, OPEN = (CAP.DOES_NOT_APPLY, None), (CAP.UNPROVEN, None)
FRESH = 5 * SECOND  # a book this long before a deadline still proves its depth there


def binds(allowed: object) -> tuple:
    return (CAP.BINDS, F(allowed))  # type: ignore[arg-type]


def enough(allowed: object) -> tuple:
    return (CAP.ALLOWS_ENOUGH, F(allowed))  # type: ignore[arg-type]


WIDE = enough(20_000 - UNIT)  # what the strict request bound allows on a book of 1,000,000


def check(evidence: GovernedPaperProtectiveLifecycleEvidence, at: Callable[[object], int], *rows: tuple) -> None:
    """Exactly the missed deadlines ``(kind, minute, owed, causes, sense, gates, caps)``, in the order of their records."""

    found = misses(evidence)
    assert [(item.kind, item.deadline_ns - T0) for item in found] == [(kind, at(minute)) for kind, minute, *_ in rows]
    for miss, (kind, _, owed, causes, sense, started, allowances) in zip(found, rows, strict=True):
        assert told(miss) == (kind, F(owed), causes, sense)
        assert gates(miss) == list(started)
        assert [(item.status, None if item.allowed is None else F(item.allowed)) for item in miss.caps] == allowances


def same_day(minute: object) -> int:
    return round(F(minute) * MINUTE)  # type: ignore[arg-type]


NINE = tuple(Book(minute * MINUTE, F(300)) for minute in range(1, 10))
AT_30 = (Book(30 * MINUTE - FRESH),)
CLOSURE = ((0, "FILL", 0, 3),)  # KS-3 (and KS-2, which it covers) right behind the opening fill
REDUCTION = (pgt.state_reading(0, 2),)  # SS-2 there
BIND, ENG, UNP = WHY.CAP_BINDING, WHY.ENGINE_UNREPRESENTABLE, WHY.CAP_UNPROVEN


def tape(quantity: object) -> object:
    """A complete market volume from the opening on, all of it traded in the first minute."""

    return pgt.volume_context(4800, ((0, quantity),), 31)


@pytest.mark.parametrize(
    ("case", "quantity", "governance", "row"),
    [
        ("WC-63 (i)", 48 + UNIT, {}, (KS3, 30, 48 + UNIT, (BIND, ENG), SPLIT, [APPLIES], [binds(1), NO, WIDE])),
        ("WC-63 (iii)", F(48), {"volume": None}, (KS3, 30, 48, (UNP,), "", [UNPROVEN], [OPEN, OPEN, WIDE])),
        ("WC-63 (iv)", F(100), {"states": REDUCTION}, (SS2, 30, 50, (ENG,), SPLIT, [APPLIES], [NO, NO, WIDE])),
        (
            "WC-64",
            48 + UNIT,
            {"ctr": None},
            (KS3, 30, 48 + UNIT, (UNP, BIND, ENG), SPLIT, [APPLIES], [binds(1), NO, OPEN]),
        ),
        (  # 1/50 of 300 is this case's 6; without a producer of the liquidity state it is 1/100, here of 600
            "WC-38",
            F(241),
            {"volume": tape(600)},
            (KS3, 30, 241, (BIND, ENG), SPLIT, [APPLIES], [binds(1), binds(6), WIDE]),
        ),
        ("WC-67 at 1/20", F(240), {}, (KS3, 30, 240, (BIND, ENG), SPLIT, [APPLIES], [binds(1), NO, WIDE])),
        (
            "WC-67 above it",
            240 + UNIT,
            {},
            (KS3, 30, 240 + UNIT, (UNP, BIND, ENG), SPLIT, [APPLIES], [binds(1), OPEN, WIDE]),
        ),
        (
            "WC-67, 300 traded",
            240 + UNIT,
            {"volume": tape(300)},
            (KS3, 30, 240 + UNIT, (BIND, ENG), SPLIT, [APPLIES], [binds(1), binds(3), WIDE]),
        ),
        (
            "WC-67, 24,100 traded",
            240 + UNIT,
            {"volume": tape(24_100)},
            (KS3, 30, 240 + UNIT, (BIND, ENG), SPLIT, [APPLIES], [binds(1), enough(241), WIDE]),
        ),
        ("WC-85 (i)", F(240), {"states": REDUCTION}, (SS2, 30, 120, (ENG,), SPLIT, [APPLIES], [NO, NO, WIDE])),
        (
            "WC-85 (ii) unproven",
            240 + UNIT,
            {"states": REDUCTION},
            (SS2, 30, 120 + UNIT / 2, (UNP, ENG), SPLIT, [APPLIES], [NO, OPEN, WIDE]),
        ),
        (
            "WC-85 (ii) far too little",
            240 + UNIT,
            {"states": REDUCTION, "volume": tape(300)},
            (SS2, 30, 120 + UNIT / 2, (BIND, ENG), SPLIT, [APPLIES], [NO, binds(3), WIDE]),
        ),
        (
            "WC-85 (ii) half a unit too little",
            240 + UNIT,
            {"states": REDUCTION, "volume": tape(12_000)},
            (SS2, 30, 120 + UNIT / 2, (BIND, ENG), SPLIT, [APPLIES], [NO, binds(120), WIDE]),
        ),
        (
            "WC-85 (ii) enough",
            240 + UNIT,
            {"states": REDUCTION, "volume": tape(12_001)},
            (SS2, 30, 120 + UNIT / 2, (ENG,), SPLIT, [APPLIES], [NO, enough("120.01"), WIDE]),
        ),
    ],
    ids=lambda item: item if type(item) is str else "",
)
def test_a_missed_deadline_keeps_every_true_cause_with_its_evidence(
    case: str, quantity: Fraction, governance: dict[str, object], row: tuple
) -> None:
    # WC-38, WC-63, WC-64, WC-67, WC-82, WC-85, R-14, R-15, R-19, E-11, E-25, E-32, E-34
    transitions = () if "states" in governance else CLOSURE
    evidence = verified(Small(quantity=quantity, books=AT_30, hours=2, deep=True), *transitions, **governance)
    check(evidence, same_day, row)
    (excursion,) = evidence.excursions
    assert excursion.closed_ns is None and evidence.open_obligation_count == 1  # the obligation stays open
    assert events(evidence, EVENT.CHILD_SENT) == []
    # the frozen pair of the reference and the reading behind its ADV stand beside the result
    (reference,) = misses(evidence)[0].references
    assert reference.started_ns == T0 and reference.parent_quantities == (pt.d(quantity),)
    assert reference.adv == (None if "volume" in governance and governance["volume"] is None else "4800")
    assert len(reference.adv_reading_digest) == 64 and reference.compliant_splitting_proven is False


def test_a_closure_that_only_its_children_fill_misses_on_its_own_cap() -> None:
    # WC-63, R-16, E-25, E-32
    books = tuple(Book(at) for at in (10 * MINUTE, 20 * MINUTE, 30 * MINUTE - FRESH, 30 * MINUTE))
    evidence = verified(Small(quantity=F(48), books=books, hours=2, deep=True), *CLOSURE)
    # 48 a day is 1/30 a minute: what had accrued at minute 29:55 is what has filled by the deadline
    filled = grid(F(1795, 1800))
    left = 1 - filled
    check(evidence, same_day, (KS3, 30, 48 - filled, (BIND,), "", [CLEAR], [binds(left), NO, WIDE]))
    (miss,) = misses(evidence)
    assert F(miss.consumed_quantity) == F(miss.closed_quantity) == filled
    assert [(item.time_ns - T0, item.shared) for item in miss.counted_fills] == [
        (20 * MINUTE, True),
        (30 * MINUTE - FRESH, True),
        (30 * MINUTE, True),  # exactly at the deadline is in time
    ]
    assert sum(F(item.quantity) for item in miss.counted_fills) == filled


def test_a_closure_behind_a_reduction_runs_out_of_allowance() -> None:
    # 13.3; WC-83, R-13, R-35, E-25, E-32
    # KS-2 has closed 5 of 10 when KS-3 joins at minute 20. By minute 50 the caps, at the governed rate, have accrued 5/3 and 1
    small = Small(books=tuple(Book(at) for at in (MINUTE, 2 * MINUTE, 50 * MINUTE - FRESH, HOUR)), hours=2, deep=True)
    evidence = verified(small, (0, "FILL", 0, 2), (20 * MINUTE, "FUNDING", 2, 3))
    check(evidence, same_day, (KS3, 50, 5, (BIND,), "", [CLEAR, CLEAR], [binds(0), NO, binds(0), NO, WIDE]))
    (miss,) = misses(evidence)
    assert (F(miss.closed_quantity), F(miss.consumed_quantity)) == (5, 5)
    assert [dict(item.evidence)["accrued"] for item in miss.caps if item.status is CAP.BINDS] == ["5/3", "1"]
    assert evidence.open_obligation_count == 2  # noqa: PLR2004 - the reduction is satisfied, and neither is discharged


THROUGH_THE_STOP = ((MINUTE - 31 * SECOND, F(98)),)  # visible at second 30


@pytest.mark.parametrize("proven", [True, False], ids=["the gate applies", "ADV unproven"])
@pytest.mark.parametrize(
    ("why", "changes"),
    [
        (None, {}),
        (WHY.V1_PRECEDENCE, {"marks": THROUGH_THE_STOP}),
        (WHY.INTEGRITY_UNPROVEN, {"threatened": True}),
        (WHY.AUTHORITY_UNPROVEN, {"ends": 30 * SECOND}),
    ],
    ids=["nothing else", "a STOP is outstanding", "its only book is threatened", "no DEC-1 window"],
)
def test_an_integrity_obligation_misses_its_own_instant_and_names_what_stood_first(
    proven: bool, why: HistoricalProtectiveMissReason | None, changes: dict[str, object]
) -> None:
    # WC-46, WC-65, WC-66, R-15, R-22, E-32, E-34
    small = Small(quantity=F(100), marks=changes.get("marks", ()), hours=2, deep=True)  # type: ignore[arg-type]
    book_source = pgt.sources_of(small).book_source_digest
    scope = {"scope": (book_source,)} if changes.get("threatened") else {}
    evidence = verified(
        small,
        proofs=(pgt.proof(MINUTE, **scope),),
        authority=authority_of(end=changes.get("ends"), unit=small.quantity),
        volume=ANY if proven else None,
    )
    causes = (*(() if why is None else (why,)), ENG if proven else UNP)
    gate = APPLIES if proven else UNPROVEN
    check(evidence, same_day, (KS4, 1, 100, causes, SPLIT if proven else "", [gate], []))
    (miss,) = misses(evidence)
    assert bool(miss.v1_obligation_id) is (why is WHY.V1_PRECEDENCE)
    assert bool(miss.flatten_authority_digest) is (why is not WHY.INTEGRITY_UNPROVEN)
    assert bool(miss.protective_authority_digest) is (why is not WHY.AUTHORITY_UNPROVEN)
    assert [item.kind for item in miss.open_integrity_obligations] == [KS4]
    assert miss.request_test is None  # neither request limit is ever a cause for this class


def test_an_integrity_attempt_no_fill_could_have_met_misses_in_the_accepted_sense() -> None:
    # WC-44, WC-65, R-22, E-01, E-15, E-32
    evidence = verified(
        Small(deep=True, books=(Book(2 * MINUTE, F(300)), Book(3 * MINUTE))), proofs=(pgt.proof(MINUTE),)
    )
    check(evidence, same_day, (KS4, 1, 10, (ENG,), RESIDUAL, [CLEAR], []))
    (sent, later) = (item.content for item in events(evidence, EVENT.CHILD_SENT))
    assert [F(item.requested_quantity) for item in (sent, later)] == [10, 4]  # type: ignore[union-attr]
    assert (sent.request_test, sent.caps, sent.flatten_authority_digest != "") == (None, (), True)  # type: ignore[union-attr]
    assert path(evidence)[-1] == (EVENT.EXCURSION_CLOSED, 3 * MINUTE, 10, 10, 0)


@pytest.mark.parametrize(
    ("left", "depth", "causes", "allowance"),
    [(30, 3_500, (BIND, ENG), binds(1)), (1, 4_950, (ENG,), enough(1))],
    ids=["WC-71: 30 left", "WC-82 (iii): 1 left"],
)
def test_a_decision_exit_changes_what_is_left_and_never_the_gate(
    left: int, depth: int, causes: tuple, allowance: tuple
) -> None:
    # WC-71, WC-82, E-25, E-32, E-34
    opened, due = D1 - 5 * MINUTE, D1 + 25 * MINUTE
    small = Small(
        quantity=F(100),
        books=(Book(D1 + 21 * SECOND, F(depth)), Book(due - FRESH), Book(due + 3 * MINUTE)),
        marks=((due + MINUTE, F(98)),),
        hours=9,
        rates=(lifet.NEUTRAL,),
        deep=True,
    )
    ctr = pgt.ctr_context(5, start=opened, end=due + HOUR)
    evidence = verified(small, (opened, "FUNDING", 0, 3), ctr=ctr)
    check(evidence, lambda _: due, (KS3, 30, left, causes, SPLIT, [APPLIES], [allowance, NO, WIDE]))
    (exit_event,) = events(evidence, EVENT.DECISION_FILLED)
    assert (F(exit_event.closed_quantity), F(exit_event.consumed_quantity)) == (100 - left, 0)  # it is no child of ours
    # the first instant after the deadline is the mark that triggers a STOP: it came too late to be a cause, and its exit of
    # the rest to verified zero discharges both obligations and changes nothing in the miss
    kinds = [item.kind for item in events(evidence)]
    assert kinds[-7:] == [
        EVENT.V1_TRIGGERED,
        EVENT.V1_SENT,
        EVENT.DEADLINE_MISSED,
        EVENT.V1_FILLED,
        EVENT.DISCHARGED,
        EVENT.DISCHARGED,
        EVENT.EXCURSION_CLOSED,
    ]
    assert misses(evidence)[0].v1_obligation_id == "" and evidence.open_obligation_count == 0


def test_the_owner_of_a_deadline_decides_which_caps_can_bind_it() -> None:
    # WC-90, R-22, E-25, E-32, IR-5
    """An open KS-4 or SS-4 exempts no other obligation: the books here are seen before the integrity attempt is sent, so it
    cannot fill on them, and their depth is still proven at the deadline."""

    for depth, row in (
        (F("0.4"), (SS3, 15, 48, (BIND,), "", [CLEAR], [NO, NO, binds(F("0.008") - UNIT)])),
        (F(4000), (SS3, 15, 48, (ENG,), RESIDUAL, [CLEAR], [NO, NO, enough(80 - UNIT)])),
    ):
        small = Small(quantity=F(48), books=(Book(15 * MINUTE - SECOND, depth, age=5 * SECOND),), hours=2, deep=True)
        joins = pgt.proof(15 * MINUTE - 5 * SECOND, pgt.OLD.SS4_FLATTEN)
        evidence = verified(small, states=(pgt.state_reading(0, 3),), proofs=(joins,))
        joined = F(15) - F(5, 60)
        check(evidence, same_day, (SS4, joined, 48, (ENG,), RESIDUAL, [CLEAR], []), row)
        assert [item.kind for item in misses(evidence)[1].open_integrity_obligations] == [SS4]
    # KS-4 was there first; the cap that KS-3 brings five minutes later still binds KS-3's own deadline
    small = Small(quantity=F(48), books=(Book(35 * MINUTE - SECOND, age=5 * SECOND),), hours=2, deep=True)
    late = authority_of(start=35 * MINUTE - 3 * SECOND, unit=small.quantity)
    evidence = verified(small, (5 * MINUTE, "FUNDING", 0, 3), proofs=(pgt.proof(MINUTE),), authority=late)
    check(
        evidence,
        same_day,
        (KS4, 1, 48, (WHY.AUTHORITY_UNPROVEN,), "", [CLEAR], []),
        (KS3, 35, 48, (BIND,), "", [CLEAR], [binds(F(34, 30)), NO, WIDE]),  # minute 1 is where the schedule opened
    )


@pytest.mark.parametrize(
    ("second", "in_time"),
    [(29 * MINUTE, True), (30 * MINUTE, True), (30 * MINUTE + 1, False), (40 * MINUTE, False)],
    ids=["WC-31: at minute 29", "WC-32: at the deadline", "WC-15: 1 ns later", "WC-33: at minute 40"],
)
def test_a_reduction_deadline_counts_the_fills_up_to_itself_and_nothing_later(second: int, in_time: bool) -> None:
    # WC-15, WC-31, WC-32, WC-33, R-18, R-19, R-20, E-30, E-32
    # KS-2 and SS-2 open together, so half of 10 is due at once and by minute 30. The book of minute 10 has 300 within 5 bps,
    # so the request of 5 passes, and 150 at its best level, of which the fill model takes 3
    small = Small(books=(Book(10 * MINUTE, F(150), inner=F(150)), Book(second), Book(50 * MINUTE)), deep=True)
    evidence = verified(small, (0, "FILL", 0, 2), states=REDUCTION)
    # both reductions are satisfied by verified fills, however late
    assert path(evidence, EVENT.CHILD_FILLED, EVENT.REDUCTION_SATISFIED) == [
        (EVENT.CHILD_FILLED, 10 * MINUTE, 3, 3, 7),
        (EVENT.CHILD_FILLED, second, 5, 5, 5),
        (EVENT.REDUCTION_SATISFIED, second, 5, 5, 5),
        (EVENT.REDUCTION_SATISFIED, second, 5, 5, 5),
    ]
    assert events(evidence, EVENT.DISCHARGED) == [] and evidence.open_obligation_count == 2  # half is still held
    met, missed = events(evidence, EVENT.DEADLINE_MET), misses(evidence)
    assert (len(met), len(missed)) == ((1, 0) if in_time else (0, 1))
    if missed:  # the later fill meets the target, and never this deadline
        (miss,) = missed
        assert (miss.kind, miss.deadline_ns, F(miss.owed_quantity)) == (SS2, T0 + 30 * MINUTE, 2)
        assert [(F(item.quantity), item.time_ns - T0) for item in miss.counted_fills] == [(3, 10 * MINUTE)]


def test_each_deadline_of_one_instant_is_judged_by_its_own_target() -> None:
    # WC-34, R-10, R-19
    # SS-2 at minute 0 and SS-3 at minute 15 are both due at minute 30, and 6 of the 10 units are closed by then: what was
    # due at minute 14, and as much of the child of minute 28 as the best level of minute 29 lets the fill model take
    first = grid(5 * F(13, 30))
    second = grid(5 * F(14, 30) - first)
    most = 50 * (6 - first - second)
    books = (*(Book(at * MINUTE) for at in (13, 14, 28)), Book(29 * MINUTE, most, inner=F(1000)), Book(31 * MINUTE))
    small = Small(books=books, deep=True)
    evidence = verified(small, states=(pgt.state_reading(0, 2), pgt.state_reading(15 * MINUTE, 3)))
    judged = path(evidence, EVENT.DEADLINE_MET, EVENT.DEADLINE_MISSED)
    (met,), (miss,) = events(evidence, EVENT.DEADLINE_MET), misses(evidence)
    assert [row[0] for row in judged] == [EVENT.DEADLINE_MET, EVENT.DEADLINE_MISSED], judged
    assert met.content.reason == "half_of_the_anchor_quantity_closed_in_time"  # type: ignore[union-attr]
    assert (miss.kind, miss.deadline_ns - T0, F(miss.owed_quantity)) == (SS3, 30 * MINUTE, 4)
    assert F(miss.closed_quantity) == 6


def test_a_discharged_schedule_keeps_no_miss_it_never_had() -> None:
    # WC-35, T-27, R-18, E-30
    # the half target is met at minute 20, KS-3 joins at minute 25, and a STOP takes the rest at minute 50, before KS-3's own
    # deadline
    small = Small(
        books=(Book(20 * MINUTE), Book(50 * MINUTE)),
        marks=((49 * MINUTE - SECOND, F("98.8")),),
        quiet=(41 * MINUTE, DAY),
        deep=True,
    )
    evidence = verified(small, (0, "FILL", 0, 2), (25 * MINUTE, "FUNDING", 2, 3), states=REDUCTION)
    assert [row for row in path(evidence) if row[1] >= 20 * MINUTE] == [
        (EVENT.CHILD_FILLED, 20 * MINUTE, 5, 5, 5),
        (EVENT.REDUCTION_SATISFIED, 20 * MINUTE, 5, 5, 5),
        (EVENT.REDUCTION_SATISFIED, 20 * MINUTE, 5, 5, 5),
        (EVENT.MERGED, 25 * MINUTE, 5, 5, 5),
        (EVENT.V1_TRIGGERED, 49 * MINUTE, 5, 5, 5),
        (EVENT.V1_SENT, 49 * MINUTE, 5, 5, 5),
        (EVENT.DEADLINE_MET, 49 * MINUTE, 5, 5, 5),  # D_ss2, at the first instant after it
        (EVENT.V1_FILLED, 50 * MINUTE, 10, 5, 0),  # an exit of the v1 class counts in C and not in F
        (EVENT.DISCHARGED, 50 * MINUTE, 10, 5, 0),  # the v1 obligation
        (EVENT.DISCHARGED, 50 * MINUTE, 10, 5, 0),  # and the schedule, with everything on it
        (EVENT.EXCURSION_CLOSED, 50 * MINUTE, 10, 5, 0),
    ]
    assert misses(evidence) == []


# the cases that need the ADV of a second UTC day


def test_one_unproven_gate_beside_a_proven_one_leaves_every_later_deadline_unproven() -> None:
    # WC-68, R-15, E-34
    at = clock(20)
    small, ctr = night(20, {"quantity": F(100)}, Book(at(30) - FRESH), Book(at(50) - FRESH))
    for volume, found in ((two_days(4800, None), [APPLIES, UNPROVEN]), (two_days(None, 4800), [UNPROVEN, APPLIES])):
        shared = found[0] is APPLIES  # whose ADV is proven
        first, second = ([binds(1), NO], [OPEN, OPEN]) if shared else ([OPEN, OPEN], [binds(F(1, 3)), NO])
        third, fourth = ([binds(F(5, 3)), NO], [OPEN, OPEN]) if shared else ([OPEN, OPEN], [binds(1), NO])
        states = (pgt.state_reading(at(0), 2),)
        evidence = verified(small, (at(20), "FUNDING", 0, 3), states=states, volume=volume, **ctr)
        check(
            evidence,
            at,
            (SS2, 30, 50, (UNP, BIND, ENG), SPLIT, found, [*first, *second, WIDE]),
            (KS3, 50, 100, (UNP, BIND, ENG), SPLIT, found, [*third, *fourth, WIDE]),
        )


def test_the_gate_of_the_first_reference_binds_behind_a_closure_whose_own_does_not_apply() -> None:
    # WC-42, WC-71, R-12, R-19, E-34
    at = clock(20)
    small, ctr = night(20, {"quantity": F(100)}, Book(at(30) - FRESH), Book(at(50) - FRESH))
    states = (pgt.state_reading(at(0), 2),)
    evidence = verified(small, (at(20), "FUNDING", 0, 3), states=states, volume=two_days(4800, 12_000), **ctr)
    found = [APPLIES, CLEAR]  # 100 against 48 and against 120
    check(
        evidence,
        at,
        (SS2, 30, 50, (BIND, ENG), SPLIT, found, [binds(1), NO, binds(F(5, 6)), NO, WIDE]),
        (KS3, 50, 100, (BIND, ENG), SPLIT, found, [binds(F(5, 3)), NO, binds(F(5, 2)), NO, WIDE]),
    )
    assert events(evidence, EVENT.CHILD_SENT) == []


def test_a_met_deadline_has_no_reason_and_a_miss_keeps_the_proven_cap_beside_the_unproven_gate() -> None:
    # WC-69, R-19, E-32
    at = clock(20)
    small, ctr = night(20, {}, Book(at(1)), Book(at(2)), Book(at(30) - FRESH), Book(at(50) - FRESH))
    evidence = verified(
        small,
        (at(0), "FUNDING", 0, 2),
        (at(20), "FUNDING", 2, 3),
        states=(pgt.state_reading(at(0), 2),),
        volume=two_days(4800, None),
        **ctr,
    )
    (met,) = events(evidence, EVENT.DEADLINE_MET)
    assert (met.content.reason, F(met.closed_quantity)) == ("half_of_the_anchor_quantity_closed_in_time", 20)  # type: ignore[union-attr]
    check(evidence, at, (KS3, 50, 20, (UNP, BIND), "", [CLEAR, UNPROVEN], [binds(0), NO, OPEN, OPEN, WIDE]))


def test_a_deadline_is_judged_as_of_itself_when_the_next_instant_is_later() -> None:
    # WC-70, R-19, E-32, E-34, OB-2
    at = clock(31)
    sent, filled = at(F("7.5")), at(30) - FRESH
    small, ctr = night(31, {}, Book(sent), Book(filled), Book(at(61) - FRESH))
    states = (pgt.state_reading(at(0), 2),)
    evidence = verified(small, (at(31), "FUNDING", 0, 3), states=states, volume=two_days(4800, 3400), **ctr)
    check(
        evidence,
        at,
        (SS2, 30, 15, (ENG,), RESIDUAL, [CLEAR], [NO, NO, WIDE]),
        (KS3, 61, 35, (BIND, ENG), SPLIT, [CLEAR, APPLIES], [binds(0), NO, binds(0), NO, WIDE]),
    )
    first, _ = misses(evidence)
    assert first.evaluated_at_ns == T0 + at(31)  # where KS-3 joins: neither its gate nor its cap reaches minute 30
    assert [F(item.quantity) for item in first.counted_fills] == [5]
    assert (F(first.closed_quantity), F(first.remaining_exposure)) == (5, 35)


def shrinking(**changes: object) -> tuple[Small, dict[str, object], Callable[[object], int]]:
    """WC-81 at a rate of 1/100: SS-2 opens on 40, a child fills 1 by minute 3 and nothing more, minute 20 is a new day."""

    at = clock(20)
    books = (Book(at(F("1.5"))), Book(at(3)), Book(at(21)), *(Book(at(due) - FRESH) for due in (30, 35, 50)))
    small, governance = night(20, changes, *books)
    return small, {"states": (pgt.state_reading(at(0), 2),), **governance}, at


@pytest.mark.parametrize("adv_full", [3600, None], ids=["WC-81", "WC-84"])
def test_a_proven_cap_and_the_gate_bind_the_same_miss(adv_full: int | None) -> None:
    # WC-81, WC-84, R-13, R-15, R-19, E-25, E-34
    small, governance, at = shrinking()
    evidence = verified(small, (at(20), "FUNDING", 0, 3), volume=two_days(4800, adv_full), **governance)
    if adv_full is None:  # the shared cap leaves exactly nothing: proven, and not to be read as unproven
        found, sense, causes = [CLEAR, UNPROVEN], "", (UNP, BIND)
        early = late = [OPEN, OPEN]
    else:
        found, sense, causes = [CLEAR, APPLIES], SPLIT, (BIND, ENG)
        early, late = [binds(0), NO], [binds(0), NO]  # 1/4 and 3/4 against the 1 already consumed
    check(
        evidence,
        at,
        (SS2, 30, 19, causes, sense, found, [binds(0), NO, *early, WIDE]),
        (KS3, 50, 39, causes, sense, found, [binds(F(2, 3)), NO, *late, WIDE]),
    )
    accrued = dict(misses(evidence)[0].caps[0].evidence)
    assert accrued == {"rate": "1/100", "consumed": "1", "accrued": "1"}


def test_without_a_kill_switch_closure_the_gate_is_the_only_cause() -> None:
    # WC-82, E-25, E-34
    small, governance, at = shrinking()
    states = (pgt.state_reading(at(0), 2), pgt.state_reading(at(20), 3))
    evidence = verified(small, volume=two_days(4800, 3600), **{**governance, "states": states})
    check(
        evidence,
        at,
        (SS2, 30, 19, (ENG,), SPLIT, [CLEAR, APPLIES], [NO, NO, NO, NO, WIDE]),
        (SS3, 35, 39, (ENG,), SPLIT, [CLEAR, APPLIES], [NO, NO, NO, NO, WIDE]),
    )


@pytest.mark.parametrize(
    ("why", "changes"),
    [
        (WHY.V1_PRECEDENCE, {"marks": ((clock(20)(30) - 2 * SECOND, F(98)),)}),
        (WHY.CAP_UNPROVEN, {"ctr": pgt.ctr_context(5, start=clock(20)(-2), end=clock(20)(22))}),
        (WHY.AUTHORITY_UNPROVEN, {"ends": clock(20)(25)}),
        (WHY.BOOK_UNAVAILABLE, {"crossed": True}),
    ],
    ids=["a STOP is outstanding", "no CTR reading", "no DEC-1 window", "the last child met no usable book"],
)
def test_what_stands_before_the_gate_is_named_and_the_gate_stays_on_the_record(
    why: HistoricalProtectiveMissReason, changes: dict[str, object]
) -> None:
    # WC-86, R-19, E-32, E-34
    small, governance, at = shrinking(marks=changes.get("marks", ()))
    if changes.get("crossed"):  # the child sent at minute 3 meets a book the fill model rejects; no other one follows
        books = [item for item in small.books if item.at != at(21)]
        small = replace(small, books=(*books, Book(at(15), half_spread=F(3, 10))))
    states = (pgt.state_reading(at(0), 2), pgt.state_reading(at(20), 3))
    chosen = {name: changes[name] for name in ("ctr",) if name in changes}
    until = authority_of(end=changes.get("ends"), unit=small.quantity)
    evidence = verified(
        small, authority=until, volume=two_days(4800, 3600), **{**governance, "states": states, **chosen}
    )
    first = next(item for item in misses(evidence) if item.kind is SS2)
    assert (F(first.owed_quantity), first.causes, first.unrepresentable_because) == (19, (why, ENG), SPLIT)
    assert gates(first) == [CLEAR, APPLIES]
    assert bool(first.book_rejected_exit_id) is (why is WHY.BOOK_UNAVAILABLE)


HALF = F("0.5") + JUST  # its strict bound at a CTR of 5 or less is one unit above 0.01: a child of 0.01 passes
THIN = F("0.4")  # its bound is 0.008


def caught(*later: Book, side: str = "LONG", before: Book | None = None, at_the_deadline: Book | None = None):  # noqa: ANN201
    """WC-87: SS-2 opens on 40 at minute 0, a child of 0.01 is sent at minute 28, and the first book it can meet comes 1 ns
    before D_ss2 at minute 30. Minute 29 is the first one of a new day."""

    at = clock(29)
    meets = Book(at(30) - 1, THIN) if at_the_deadline is None else at_the_deadline
    books = (Book(at(28), HALF), *(() if before is None else (before,)), meets, *later)
    small, governance = night(29, {"side": side}, *books)
    return small, {"states": (pgt.state_reading(at(0), 2),), **governance}, at


@pytest.mark.parametrize("side", pt.SIDES)
def test_an_integrity_join_takes_no_cause_away_from_the_miss_of_another_obligation(side: str) -> None:
    # WC-87, 14.5; R-19, R-22, E-07, E-10, E-16, E-21, E-25, E-32, E-34
    small, governance, at = caught(side=side)
    evidence = verified(small, proofs=(pgt.proof(at(29)),), volume=two_days(4800, 3600), **governance)
    allowed = F("0.007999999999999999")
    check(
        evidence,
        at,
        (KS4, 29, 40, (ENG,), SPLIT, [CLEAR, APPLIES], []),
        (SS2, 30, 20, (BIND, ENG), SPLIT, [CLEAR, APPLIES], [NO, NO, NO, NO, binds(allowed)]),
    )
    sent = events(evidence, EVENT.CHILD_SENT)[0].content
    refused = next(item.content for item in events(evidence) if item.time_ns == T0 + at(30) - 1)
    assert (sent.exit_id, sent.exit_class, F(sent.requested_quantity)) == (refused.exit_id, "SS2_REDUCE", F("0.01"))  # type: ignore[union-attr]
    # both tests fail on their own, and both are kept
    assert (refused.request_test.status, F(refused.request_test.bound)) == ("FAIL", F("0.008"))  # type: ignore[union-attr]
    assert [item.splitting_gate for item in refused.references] == [CLEAR, APPLIES]  # type: ignore[union-attr]
    assert (refused.fill, refused.reason) == (None, f"{pt.REFUSED}:ENGINE_UNREPRESENTABLE:splitting_gate_at_fill")  # type: ignore[union-attr]
    # the attempt that KS-4 owes follows, for everything, and meets the same gate
    after = [item.content for item in events(evidence, EVENT.ENGINE_UNREPRESENTABLE)][-1]
    assert (after.exit_class, F(after.requested_quantity), after.request_test) == ("KS4_FLATTEN", 40, None)  # type: ignore[union-attr]
    assert F(evidence.excursions[0].events[-1].closed_quantity) == 0


@pytest.mark.parametrize("side", pt.SIDES)
def test_the_request_limit_alone_binds_where_the_gate_does_not_apply(side: str) -> None:
    # WC-88, WC-94, R-19, R-22, E-10, E-11, E-12
    at = clock(29)
    small, governance, at = caught(Book(at(31), F(800)), Book(at(32), F(800)), Book(at(33), F(800)), side=side)
    evidence = verified(small, proofs=(pgt.proof(at(29)),), volume=two_days(4800, 4000), **governance)
    allowed = F("0.007999999999999999")
    check(
        evidence,
        at,
        (KS4, 29, 40, (ENG,), RESIDUAL, [CLEAR, CLEAR], []),
        (SS2, 30, 20, (BIND,), "", [CLEAR, CLEAR], [NO, NO, NO, NO, binds(allowed)]),
    )
    # KS-4's attempts ask for everything left, although 2% of the depth is 16 and a gate would now ask for a CTR
    attempts = [item.content for item in events(evidence, EVENT.CHILD_SENT)][1:]
    assert [(item.exit_class, F(item.requested_quantity)) for item in attempts] == [  # type: ignore[union-attr]
        ("KS4_FLATTEN", 40),
        ("KS4_FLATTEN", 24),
        ("KS4_FLATTEN", 8),
    ]
    fills = [item.content.fill for item in events(evidence, EVENT.CHILD_FILLED)]  # type: ignore[union-attr]
    assert [(F(item.filled_quantity), F(item.cancelled_quantity)) for item in fills] == [(16, 24), (16, 8), (8, 0)]
    # the half target is reached at minute 32, too late to be in time; verified zero then ends both obligations
    kinds = [(item.kind, item.time_ns - T0) for item in events(evidence)]
    assert (EVENT.REDUCTION_SATISFIED, at(32)) in kinds and (EVENT.DEADLINE_MET, at(31)) not in kinds
    assert kinds[-2:] == [(EVENT.DISCHARGED, at(33)), (EVENT.EXCURSION_CLOSED, at(33))]


def test_a_fill_counts_in_c_and_f_whoever_it_serves_and_a_later_one_changes_no_record() -> None:
    # WC-89, WC-93, R-13, R-22, E-25
    # KS-3 opens on 48; KS-4 joins at minute 10 and its attempt takes 20 at minute 12, then a mere 0.008 before minute 30
    books = (Book(12 * MINUTE, F(1000)), Book(30 * MINUTE - FRESH, F("0.4")), Book(32 * MINUTE))
    small = Small(quantity=F(48), books=books, hours=2, deep=True)
    evidence = verified(small, *CLOSURE, proofs=(pgt.proof(10 * MINUTE),))
    allowed = F("0.007999999999999999")
    check(
        evidence,
        same_day,
        (KS4, 10, 48, (ENG,), RESIDUAL, [CLEAR], []),
        (KS3, 30, F("27.992"), (BIND,), "", [CLEAR], [binds(0), NO, binds(allowed)]),
    )
    assert F(misses(evidence)[1].consumed_quantity) == F("20.008")  # the 1 that had accrued did not limit KS-4
    assert path(evidence)[-1] == (EVENT.EXCURSION_CLOSED, 32 * MINUTE, 48, 48, 0)


def test_a_closure_child_keeps_its_own_limits_when_an_integrity_trigger_joins() -> None:
    # WC-61, WC-89, E-10, E-21
    # by minute 15 P-A allows 1/2; the child fills at minute 28 and the next one, for KS-3, is in flight when KS-4 joins
    books = (Book(15 * MINUTE), Book(28 * MINUTE), Book(30 * MINUTE - 1, F("0.4")))
    small = Small(quantity=F(48), books=books, hours=2, deep=True)
    evidence = verified(small, *CLOSURE, proofs=(pgt.proof(29 * MINUTE),))
    allowed = F("0.007999999999999999")
    check(
        evidence,
        same_day,
        (KS4, 29, F("47.5"), (ENG,), RESIDUAL, [CLEAR], []),
        (KS3, 30, F("47.5"), (BIND,), "", [CLEAR], [binds(F("0.5")), NO, binds(allowed)]),
    )
    refused = events(evidence, EVENT.CAP_BINDING)[0].content
    assert (refused.exit_class, refused.request_test.status, len(refused.references)) == ("KS3_CLOSE", "FAIL", 1)  # type: ignore[union-attr]
    follows = events(evidence, EVENT.CHILD_SENT)[-1].content
    assert (follows.exit_class, F(follows.requested_quantity)) == ("KS4_FLATTEN", F("47.5"))  # type: ignore[union-attr]


def test_an_integrity_proof_beside_a_closure_starts_nothing_and_changes_no_cause() -> None:
    # WC-90, R-19, R-22, E-25, E-34
    small, governance, at = shrinking()
    arguments = {"proofs": (pgt.proof(at(25)),), "volume": two_days(4800, 3600), **governance}
    evidence = verified(small, (at(20), "FUNDING", 0, 3), **arguments)
    caps_30, caps_50 = [binds(0), NO, binds(0), NO, WIDE], [binds(F(2, 3)), NO, binds(0), NO, WIDE]
    check(
        evidence,
        at,
        (KS4, 25, 39, (ENG,), SPLIT, [CLEAR, APPLIES], []),
        (SS2, 30, 19, (BIND, ENG), SPLIT, [CLEAR, APPLIES], caps_30),
        (KS3, 50, 39, (BIND, ENG), SPLIT, [CLEAR, APPLIES], caps_50),
    )
    # and a KS-2 in the place of SS-2 has no deadline at all, though its child fails the same two tests
    small, governance, at = caught()
    del governance["states"]
    evidence = verified(
        small, (at(0), "FUNDING", 0, 2), proofs=(pgt.proof(at(29)),), volume=two_days(4800, 3600), **governance
    )
    check(evidence, at, (KS4, 29, 40, (ENG,), SPLIT, [CLEAR, APPLIES], []))
    refused = events(evidence, EVENT.ENGINE_UNREPRESENTABLE)[0].content
    assert (refused.exit_class, refused.request_test.status) == ("KS2_REDUCE", "FAIL")  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("joins", "owed", "causes", "sense", "started"),
    [
        (29, F(20), (BIND, ENG), SPLIT, [CLEAR, APPLIES]),
        (30, F("19.99"), (BIND, ENG), SPLIT, [CLEAR, APPLIES]),
        (31, F("19.99"), (BIND,), "", [CLEAR]),
    ],
    ids=["at the fill's own instant", "at the deadline", "at the next instant"],
)
def test_only_a_gate_that_had_started_by_the_deadline_explains_its_miss(
    joins: int, owed: Fraction, causes: tuple, sense: str, started: list
) -> None:
    # WC-91, R-13, R-19, R-26, E-32, E-33, E-34
    at = clock(29)
    small, governance, at = caught(before=Book(at(29), HALF))
    evidence = verified(small, proofs=(pgt.proof(at(joins)),), volume=two_days(4800, 3600), **governance)
    found = {item.kind: item for item in misses(evidence)}
    assert told(found[SS2]) == (SS2, owed, causes, sense)
    assert gates(found[SS2]) == started
    assert caps(found[SS2])[-1] == ("REQUEST_BOUND", *binds("0.007999999999999999"))
    assert found[SS2].deadline_ns == T0 + at(30)
    first = next(item for item in events(evidence) if item.time_ns == T0 + at(29) and item.coordinate == "FILL")
    if joins == 29:  # an integrity proof states an instant and no order against its fills: nothing is admitted (CO-5)
        assert first.content.fill is None and first.kind is EVENT.CAP_UNPROVEN  # type: ignore[union-attr]
        assert len(first.content.unordered_proof_digests) == 1  # type: ignore[union-attr]
        assert first.content.request_test.status == "PASS"  # type: ignore[union-attr]
    else:
        assert F(first.content.fill.filled_quantity) == F("0.01")  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("depth", "reading", "causes", "allowance", "status"),
    [
        (F(2000), True, (ENG,), enough(40 - UNIT), "PASS"),
        (F(1000), True, (BIND, ENG), binds(20 - UNIT), "PASS"),
        (F(1000) + JUST, True, (ENG,), enough(20), "PASS"),
        (F(1), False, (UNP, ENG), OPEN, "BLOCKED"),
        (None, True, (BIND, ENG), binds(0), "FAIL"),
        (None, False, (BIND, ENG), binds(0), "FAIL"),
    ],
    ids=["2,000", "1,000", "one unit above 1,000", "1 without a CTR", "none", "none, without a CTR"],
)
def test_the_request_limit_is_a_cause_exactly_when_it_allows_less_than_is_owed(
    depth: Fraction | None, reading: bool, causes: tuple, allowance: tuple, status: str
) -> None:
    # WC-92, R-19, E-10, E-11, E-32, E-34
    at = clock(29)
    # a book whose best levels lie 6 bps from its mid proves that there is nothing within 5
    meets = Book(at(30) - 1, half_spread=F(6, 100)) if depth is None else Book(at(30) - 1, depth)
    small, governance, at = caught(at_the_deadline=meets)
    if not reading:
        governance = {**governance, "ctr": pgt.ctr_context(5, start=at(-2), end=at(29))}
    evidence = verified(small, proofs=(pgt.proof(at(29)),), volume=two_days(4800, 3600), **governance)
    check(
        evidence,
        at,
        (KS4, 29, 40, (ENG,), SPLIT, [CLEAR, APPLIES], []),
        (SS2, 30, 20, causes, SPLIT, [CLEAR, APPLIES], [NO, NO, NO, NO, allowance]),
    )
    refused = next(item.content for item in events(evidence) if item.time_ns == T0 + at(30) - 1)
    gated = f"{pt.REFUSED}:ENGINE_UNREPRESENTABLE:splitting_gate_at_fill"
    assert (refused.reason, refused.request_test.status) == (gated, status)  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("adv_full", "volume", "causes", "found", "allowance"),
    [
        (800, 100, (ENG,), APPLIES, NO),
        (700, 100, (BIND, ENG), APPLIES, binds(1)),
        (700, None, (UNP, ENG), APPLIES, OPEN),
        (None, None, (UNP,), UNPROVEN, OPEN),
    ],
    ids=["40 at 1/20", "40 above 1/20", "no volume", "no ADV"],
)
def test_the_volume_cap_of_the_reference_an_integrity_trigger_started_binds_a_reduction(
    adv_full: int | None, volume: int | None, causes: tuple, found: object, allowance: tuple
) -> None:
    # WC-93, R-13, R-14, R-15, R-19, E-25, E-34
    at = clock(29)
    small, governance, at = caught(at_the_deadline=Book(at(30) - 1, F(2000)))
    traded = {} if volume is None else {"tape": ((at(29), volume),), "last": at(30)}
    evidence = verified(small, proofs=(pgt.proof(at(29)),), volume=two_days(4800, adv_full, **traded), **governance)
    applies = found is APPLIES
    check(
        evidence,
        at,
        (KS4, 29, 40, (ENG,) if applies else (UNP,), SPLIT if applies else "", [CLEAR, found], []),
        (SS2, 30, 20, causes, SPLIT if applies else "", [CLEAR, found], [NO, NO, NO, allowance, enough(40 - UNIT)]),
    )


def test_a_reduction_met_by_a_decision_exit_misses_nothing_beside_an_open_integrity_obligation() -> None:
    # WC-94, R-19
    at = clock(29)
    rates = {"rates": (lifet.NEGATIVE, lifet.NEUTRAL)}  # the third decision, ten seconds after midnight, exits
    small, governance = night(29, rates, Book(at(28), F(1000)), Book(at(30) - 1, THIN))
    evidence = verified(
        small,
        proofs=(pgt.proof(at(29)),),
        states=(pgt.state_reading(at(0), 2),),
        volume=two_days(4800, 3600),
        **governance,
    )
    check(evidence, at, (KS4, 29, 20, (ENG,), RESIDUAL, [CLEAR, CLEAR], []))
    (met,) = events(evidence, EVENT.DEADLINE_MET)
    assert (F(met.closed_quantity) - F("0.008"), F(met.consumed_quantity)) == (20, F("0.008"))
    (exit_event,) = events(evidence, EVENT.DECISION_FILLED)
    assert (exit_event.time_ns - T0, F(exit_event.content.filled_quantity)) == (at(28), 20)  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("why", "causes"),
    [
        ("a STOP", (WHY.V1_PRECEDENCE, BIND, ENG)),
        ("no DEC-1", (WHY.AUTHORITY_UNPROVEN, BIND, ENG)),
        ("a threatened book", (UNP, ENG)),
        ("an impact pause", (BIND, WHY.IMPACT_PAUSE, ENG)),
    ],
)
def test_each_further_cause_stands_beside_the_gate_and_the_cap(why: str, causes: tuple) -> None:
    # WC-46, WC-95, R-19, E-11, E-32, E-34, IR-5, PI-7
    at, proof, changes, extra = clock(29), {}, {}, {}
    if why == "a STOP":
        changes["marks"] = ((at(F("29.5")) - SECOND, F(98)),)
    if why == "an impact pause":  # filled 2% below the mid it was decided on, half a minute before KS-4 joins
        extra["before"] = Book(at(F("28.5")), HALF, mid=F(98))
    small, governance, at = caught(**extra)
    small = replace(small, **changes)
    if why == "no DEC-1":
        governance["authority"] = authority_of(end=at(F("29.5")), unit=small.quantity)
    if why == "a threatened book":
        proof["scope"] = (pgt.sources_of(small).book_source_digest,)
    evidence = verified(small, proofs=(pgt.proof(at(29), **proof),), volume=two_days(4800, 3600), **governance)
    found = {item.kind: item for item in misses(evidence)}
    owed = F("19.99") if why == "an impact pause" else F(20)
    assert told(found[SS2]) == (SS2, owed, causes, SPLIT)
    bound = caps(found[SS2])[-1]
    assert bound == ("REQUEST_BOUND", *(OPEN if UNP in causes else binds("0.007999999999999999")))
    threatened = why == "a threatened book"
    assert told(found[KS4])[2] == ((WHY.INTEGRITY_UNPROVEN, ENG) if threatened else (ENG,))
    if why == "an impact pause":
        (paused,) = events(evidence, EVENT.PAUSED)
        assert paused.content.until_ns == found[SS2].impact_pause_until_ns == T0 + at(F("33.5"))  # type: ignore[union-attr]
        assert found[SS2].impact_pause_fill_id == paused.content.reference  # type: ignore[union-attr]
        assert found[KS4].impact_pause_fill_id == ""


# --- C. the admission of a child at its execution, and what the record keeps of it ----------------------------------------------------


def joined(small: Small, *transitions: tuple[int, str, int, int], **governance: object):  # noqa: ANN201
    """The first result of a child and what follows it, for a full closure that joins while the child is in flight."""

    evidence = verified(small, *transitions, **governance)
    sent = events(evidence, EVENT.CHILD_SENT)[0].content
    first = next(
        item
        for item in events(evidence)
        if item.coordinate == "FILL" and getattr(item.content, "exit_id", "") == sent.exit_id  # type: ignore[union-attr]
    )
    return evidence, first


def in_flight(
    *, side: str = "LONG", meets: object = 7, hours: int = 17
) -> tuple[Small, dict[str, object], Callable[[object], int]]:
    """WC-74: SS-2 opens on 40 at minute 0, the child sent at minute 5 may ask for 0.01 at most, and minute 6 is a new day."""

    at = clock(6)
    books = (Book(at(5), HALF), *(() if meets is None else (Book(at(meets), HALF),)))
    small, governance = night(6, {"side": side, "hours": hours}, *books)
    return small, {"states": (pgt.state_reading(at(0), 2),), **governance}, at


@pytest.mark.parametrize("side", pt.SIDES)
@pytest.mark.parametrize("by", ["KS-3", "SS-3", "KS-4", "SS-4"])
def test_the_gate_a_join_brings_refuses_the_child_already_in_flight(side: str, by: str) -> None:
    # WC-74, WC-78, R-07, R-12, E-07, E-16, E-21, E-34
    small, governance, at = in_flight(side=side)
    transitions, proofs = (), ()
    if by == "KS-3":
        transitions = ((at(6), "FUNDING", 0, 3),)
    elif by == "SS-3":
        governance["states"] = (*governance["states"], pgt.state_reading(at(6), 3))  # type: ignore[misc]
    else:
        proofs = (pgt.proof(at(6), pgt.OLD.KS4_FLATTEN if by == "KS-4" else pgt.OLD.SS4_FLATTEN),)
    evidence, first = joined(small, *transitions, proofs=proofs, volume=two_days(4800, 3600), **governance)
    result = first.content
    assert (first.kind, first.time_ns - T0, result.exit_class) == (EVENT.ENGINE_UNREPRESENTABLE, at(7), "SS2_REDUCE")
    assert (result.fill, result.reason) == (None, f"{pt.REFUSED}:ENGINE_UNREPRESENTABLE:splitting_gate_at_fill")
    assert result.request_test.status == "PASS"  # the limits it was sent under still hold: the gate alone refuses it
    assert [(item.started_ns - T0, item.splitting_gate) for item in result.references] == [
        (at(0), CLEAR),
        (at(6), APPLIES),
    ]
    assert [item.market_volume_test for item in result.references] == [CLEAR, CLEAR]
    merged = events(evidence, EVENT.MERGED)[0].content
    assert (merged.in_flight_exit_id, F(merged.in_flight_requested_quantity)) == (result.exit_id, F("0.01"))
    assert F(events(evidence)[-1].closed_quantity) == F(events(evidence)[-1].consumed_quantity) == 0
    # no other nonurgent child follows, and an integrity attempt asks for everything and meets the same gate
    later = [item for item in events(evidence) if item.time_ns > T0 + at(6) and hasattr(item.content, "refused")]
    asked = [(item.content.exit_class, F(item.content.requested_quantity)) for item in later]
    assert asked == ([] if by in ("KS-3", "SS-3") else [(f"{by.replace('-', '')}_FLATTEN", F(40))])
    assert all(item.content.refused == f"{pt.REFUSED}:ENGINE_UNREPRESENTABLE:splitting_gate" for item in later)
    closing = "SELL" if side == "LONG" else "BUY"
    assert {item.content.side for item in (*later, events(evidence, EVENT.CHILD_SENT)[0])} == {closing}


@pytest.mark.parametrize("adv_full", [4000, 4800, None], ids=["at 1/100", "below it", "unproven"])
def test_a_join_whose_gate_is_proven_clear_admits_the_child_and_an_unproven_one_does_not(
    adv_full: int | None,
) -> None:
    # WC-75, WC-76, R-12, R-15, E-21, E-34
    small, governance, at = in_flight()
    volume = two_days(4800, adv_full)
    evidence, first = joined(small, (at(6), "FUNDING", 0, 3), volume=volume, **governance)
    result = first.content
    if adv_full is None:
        assert (first.kind, result.fill) == (EVENT.CAP_UNPROVEN, None)
        assert result.reason == f"{pt.REFUSED}:CAP_UNPROVEN:splitting_gate_at_fill"
        assert [item.splitting_gate for item in result.references] == [CLEAR, UNPROVEN]
        assert [(item.kind, F(item.owed_quantity), item.reason) for item in misses(evidence)] == [
            (SS2, 20, UNP),
            (KS3, 40, UNP),
        ]
    else:
        assert (first.kind, F(result.fill.filled_quantity)) == (EVENT.CHILD_FILLED, F("0.01"))
        assert (F(first.closed_quantity), F(first.consumed_quantity)) == (F("0.01"), F("0.01"))


@pytest.mark.parametrize(
    ("meets", "phase", "filled"),
    [(F("5.5"), "FUNDING", True), (6, "FILL", True), (6, "FUNDING", False), (6, None, False)],
    ids=["before the join", "just before it", "just after it", "in no proven order"],
)
def test_a_fill_and_a_join_at_one_instant_follow_the_order_their_proofs_state(
    meets: object, phase: str | None, filled: bool
) -> None:
    # WC-77, R-13, R-26, E-33, E-34
    small, governance, at = in_flight(meets=meets)
    transitions = () if phase is None else ((at(6), phase, 0, 3),)
    proofs = (pgt.proof(at(6)),) if phase is None else ()  # an integrity proof is a mere timestamp
    evidence, first = joined(small, *transitions, proofs=proofs, volume=two_days(4800, 3600), **governance)
    merged = events(evidence, EVENT.MERGED)[0].content
    parent = merged.reference.parent_quantities
    if phase is None:
        assert first.content.reason == f"{pt.REFUSED}:CAP_UNPROVEN:reference_order_at_fill"
        assert first.content.unordered_proof_digests == (merged.trigger_proof_digest,)
        assert parent == (pt.d(40),)
    elif filled:
        assert F(first.content.fill.filled_quantity) == F("0.01")
        assert parent == (pt.d(F("39.99")),) and F(merged.anchor_quantity) == 40
    else:
        assert first.content.reason == f"{pt.REFUSED}:ENGINE_UNREPRESENTABLE:splitting_gate_at_fill"
        assert parent == (pt.d(40),)
    assert merged.reference.splitting_gate is APPLIES  # 39.99 and 40 are both above 36
    assert all(
        item.content.exit_class != "SS2_REDUCE" for item in events(evidence, EVENT.CHILD_SENT)[1:] if filled is False
    )


def test_a_child_no_book_resolves_stays_pending_and_a_longer_evaluation_decides_it() -> None:
    # WC-28, WC-80, R-27, E-17
    small, governance, at = in_flight(meets=None)
    arguments = {"volume": two_days(4800, 3600), **governance}
    pending = verified(small, (at(6), "FUNDING", 0, 3), **arguments)
    kinds = [item.kind for item in events(pending) if item.time_ns >= T0 + at(5)]
    assert kinds[:3] == [EVENT.CHILD_SENT, EVENT.MERGED, EVENT.COVERED]
    assert not any(hasattr(item.content, "outcome") for item in events(pending))  # neither rejected nor cancelled
    # the longer evaluation has the same ledger up to its next instant, and only then refuses the child
    longer = verified(in_flight()[0], (at(6), "FUNDING", 0, 3), **arguments)
    cut = T0 + at(7)
    prefix = governed_paper_protective_lifecycle_prefix_digest
    assert prefix(pending, before_ns=cut) == prefix(longer, before_ns=cut)
    assert prefix(pending, before_ns=cut + MINUTE) != prefix(longer, before_ns=cut + MINUTE)


def test_a_stop_behind_a_child_binds_no_reference_and_takes_what_the_child_left() -> None:
    # WC-78, T-27, E-21, E-22, FC-8
    small, governance, at = in_flight()
    small = replace(small, marks=((at(6) - SECOND, F(98)),), books=(*small.books, Book(at(8), F(10**4))))
    evidence, first = joined(small, volume=two_days(4800, 3600), **governance)
    assert (first.kind, F(first.content.fill.filled_quantity)) == (EVENT.CHILD_FILLED, F("0.01"))
    assert len(first.content.references) == 1
    (sent,) = (item.content for item in events(evidence, EVENT.V1_SENT))
    assert (F(sent.requested_quantity), sent.references) == (F("39.99"), ())
    assert path(evidence)[-1] == (EVENT.EXCURSION_CLOSED, at(8), 40, F("0.01"), 0)  # v1 fills count in C and not in F


def test_a_second_closure_starts_no_reference_of_its_own() -> None:
    # WC-78, FC-3
    small, governance, at = in_flight()
    proofs = (pgt.proof(at(F("6.5"))),)
    evidence, first = joined(small, (at(6), "FUNDING", 0, 3), proofs=proofs, volume=two_days(4800, 3600), **governance)
    assert [item.started_ns - T0 for item in first.content.references] == [at(0), at(6)]
    joins = [item.content for item in events(evidence, EVENT.MERGED)]
    assert [(item.kind, item.reference is None) for item in joins] == [(KS3, False), (KS4, True)]


@pytest.mark.parametrize(("filled", "gate"), [(3, APPLIES), (4, CLEAR)], ids=["37 left", "36 left"])
def test_the_gate_of_a_join_reads_the_position_at_the_join(filled: int, gate: object) -> None:
    # WC-79, R-14, E-34
    at, depth = clock(6), F(50 * filled) + JUST
    small, governance = night(6, {}, Book(at(1), depth), Book(at(2), depth), Book(at(7)))
    states = (pgt.state_reading(at(0), 2),)
    transitions = ((at(0), "FUNDING", 0, 2), (at(6), "FUNDING", 2, 3))
    evidence = verified(small, *transitions, states=states, volume=two_days(4800, 3600), **governance)
    merged = events(evidence, EVENT.MERGED)[-1].content
    assert merged.reference.parent_quantities == (pt.d(40 - filled),) and merged.reference.splitting_gate is gate
    results = [item for item in events(evidence) if item.coordinate == "FILL" and item.time_ns == T0 + at(7)]
    assert results[0].kind is (EVENT.ENGINE_UNREPRESENTABLE if gate is APPLIES else EVENT.CHILD_FILLED)


@pytest.mark.parametrize(
    ("cancels", "bound", "sent"),
    [(5, F(2), "1.999999999999999999"), ((7, 8), F(4, 3), "1.333333333333333333"), (10, F(1), "0.999999999999999999")],
    ids=["a CTR of 5", "7.5", "10"],
)
def test_a_closure_child_is_the_largest_request_strictly_inside_its_bound(
    cancels: object, bound: Fraction, sent: str
) -> None:
    # WC-58, R-17, E-10, E-11
    # the volume is so large that no participation allowance comes near the 2 units that 2% of this depth is
    small = Small(quantity=F(40), books=(Book(10 * MINUTE, F(100)), Book(12 * MINUTE)), deep=True)
    evidence = verified(small, *CLOSURE, ctr=pgt.ctr_context(cancels), volume=pgt.volume_context(48_000_000))  # type: ignore[arg-type]
    child = events(evidence, EVENT.CHILD_SENT)[0].content
    assert (child.exit_class, F(child.requested_quantity)) == ("KS3_CLOSE", F(sent))  # type: ignore[union-attr]
    test = child.request_test  # type: ignore[union-attr]
    assert (test.status, F(test.bound), F(test.most)) == ("PASS", bound, F(sent))


@pytest.mark.parametrize(
    ("depth", "gap", "status", "reason"),
    [
        (F(90), False, "FAIL", "DEPTH_CAP_EXCEEDED"),
        (F(100), True, "BLOCKED", "CAP_UNPROVEN"),
        (F(100), False, "PASS", ""),
    ],
    ids=["WC-59: a thinner book", "WC-60: a CTR window with a gap", "as at the decision"],
)
def test_the_request_is_tested_again_as_it_was_sent(depth: Fraction, gap: bool, status: str, reason: str) -> None:
    # WC-20, WC-59, WC-60, R-17, E-07, E-10, E-11
    # half of 3.8 is 1.9, below the 2 that a depth of 100 allows at a CTR of 5
    small = Small(quantity=F("3.8"), books=(Book(10 * MINUTE, F(100)), Book(12 * MINUTE, depth)), deep=True)
    ctr = pgt.ctr_context(5, gap=(11 * MINUTE + 30 * SECOND, 12 * MINUTE) if gap else (0, 0))
    evidence, first = joined(small, (MINUTE, "FUNDING", 0, 2), ctr=ctr)
    sent = events(evidence, EVENT.CHILD_SENT)[0].content
    assert (F(sent.requested_quantity), sent.request_test.status, F(sent.request_test.bound)) == (F("1.9"), "PASS", 2)
    test = first.content.request_test
    assert (test.status, F(test.depth)) == (status, depth)
    if not reason:
        assert (first.kind, F(first.content.fill.filled_quantity)) == (EVENT.CHILD_FILLED, F("1.9"))
        return
    assert first.content.fill is None and F(first.closed_quantity) == 0
    assert first.content.reason == f"{pt.REFUSED}:{reason}:request_bound_at_fill"
    assert first.kind.value == ("CAP_BINDING" if status == "FAIL" else "CAP_UNPROVEN")
    if status == "FAIL":  # 1.8 is the bound itself, so 1.8 would fail as well, and the next child asks for less
        assert F(test.bound) == F("1.8") and F(test.most) == F("1.8") - UNIT
        follows = events(evidence, EVENT.CHILD_SENT)[1:]
        assert all(F(item.content.requested_quantity) < F("1.8") for item in follows)


@pytest.mark.parametrize("cause", ["STOP", "KS4_FLATTEN"])
def test_the_attempt_after_a_refused_child_serves_the_stronger_trigger_outside_both_limits(
    cause: str,
) -> None:
    # WC-61, E-10, E-11, E-21, E-22
    books = (Book(2 * MINUTE, F(1000)), Book(4 * MINUTE, F(1)), Book(5 * MINUTE, F(10_000)))
    stopped = cause == "STOP"
    marks = ((3 * MINUTE - SECOND, F("98.8")),) if stopped else ()
    small = Small(quantity=F(40), books=books, marks=marks, deep=True)
    ctr = pgt.ctr_context(5, end=4 * MINUTE + 30 * SECOND)  # and no CTR for the attempt of the stronger trigger
    evidence, first = joined(small, *CLOSURE, proofs=() if stopped else (pgt.proof(3 * MINUTE),), ctr=ctr)
    assert (first.kind, first.time_ns - T0) == (EVENT.CAP_BINDING, 4 * MINUTE)
    assert (first.content.exit_class, first.content.fill) == ("KS3_CLOSE", None)  # it serves KS-3 to its end
    follows = events(evidence, EVENT.V1_SENT if stopped else EVENT.CHILD_SENT)[-1]
    attempt = follows.content
    assert (follows.time_ns - T0, attempt.exit_class) == (4 * MINUTE, cause)  # type: ignore[union-attr]
    assert (F(attempt.requested_quantity), attempt.request_test, attempt.caps) == (40, None, ())  # type: ignore[union-attr]
    assert path(evidence)[-1] == (EVENT.EXCURSION_CLOSED, 5 * MINUTE, 40, 0 if stopped else 40, 0)


def test_a_fill_whose_decision_mid_is_unknown_blocks_nonurgent_children_without_an_end(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # WC-14, E-28, PI-7
    """No supported path reaches this: a nonurgent child is decided on a book, and both readers prove its mid. So the mid is
    taken away from both of them here."""

    simulation, walk = engine._ProtectivePlanSimulation, ledger_module._Walk  # noqa: SLF001
    engine_reads, ledger_reads = simulation._measure_impact, walk._measure_impact  # noqa: SLF001

    def engine_blind(self: object, child: object, *facts: object) -> None:
        engine_reads(self, replace(child, decision_mid=None), *facts)  # type: ignore[arg-type,type-var]

    def ledger_blind(self: object, excursion: object, flight: object, *facts: object) -> None:
        ledger_reads(self, excursion, replace(flight, decision_mid=None), *facts)  # type: ignore[arg-type,type-var]

    monkeypatch.setattr(simulation, "_measure_impact", engine_blind)
    monkeypatch.setattr(walk, "_measure_impact", ledger_blind)
    first = Book(10 * MINUTE, F(150), inner=F(150))  # the fill model takes 3 of the 5 that are due
    later = (12 * MINUTE, 16 * MINUTE, 30 * MINUTE - FRESH, 40 * MINUTE, 200 * MINUTE)
    small = Small(books=(first, *(Book(at) for at in later)), deep=True)
    evidence = verified(small, (0, "FILL", 0, 2), states=REDUCTION)
    assert path(evidence, EVENT.CHILD_SENT, EVENT.CHILD_FILLED) == [
        (EVENT.CHILD_SENT, 0, 0, 0, 10),
        (EVENT.CHILD_FILLED, 10 * MINUTE, 3, 3, 7),
    ]
    (paused,) = events(evidence, EVENT.PAUSED)
    assert (paused.content.reason, paused.content.until_ns) == ("decision_mid_unproven", None)  # type: ignore[union-attr]
    (miss,) = misses(evidence)
    assert told(miss) == (SS2, 2, (WHY.IMPACT_PAUSE,), "")
    assert (miss.impact_pause_fill_id, miss.impact_pause_until_ns) == (paused.content.reference, None)  # type: ignore[union-attr]


def test_a_book_the_model_would_reject_stays_a_cause_behind_the_refusal_that_came_first() -> None:
    # WC-19, WC-86, R-19, E-06, E-07, E-32, E-34, EX-6
    """The gate of a joined SS-3 refuses the child before the model sees its book: a crossed one all the same."""

    small, governance, at = caught(at_the_deadline=Book(clock(29)(30) - 1, half_spread=F(-1, 100)))
    governance["states"] = (*governance["states"], pgt.state_reading(at(29), 3))  # type: ignore[misc]
    evidence = verified(small, volume=two_days(4800, 3600), **governance)
    result = first_exit(evidence)[1].content
    assert result.reason == f"{pt.REFUSED}:ENGINE_UNREPRESENTABLE:splitting_gate_at_fill"
    assert (result.modelled, F(result.cancelled_quantity), result.fill) == (False, 0, None)
    assert (result.book_rejection, result.request_test.status) == ("book_crossed", "BLOCKED")
    found = {item.kind: item for item in misses(evidence)}
    assert told(found[SS2]) == (SS2, 20, (UNP, WHY.BOOK_UNAVAILABLE, ENG), SPLIT)
    assert found[SS2].book_rejected_exit_id == result.exit_id


# --- C1. the authority behind every exit ------------------------------------------------------------------------------------------------

EXITS = ("STOP", "MAX_HOLD", *(item.value for item in (KS4, SS4, KS3, SS3, KS2, SS2)))
EACH_EXIT = [(kind, pt.SIDES[index % 2]) for index, kind in enumerate(EXITS)]
SENT, MET = 10 * MINUTE, 12 * MINUTE
NO_AUTHORITY = "schedule_protective_windows_not_of_the_proven_authority"


def exit_world(kind: str, side: str = "LONG", **governance: object) -> tuple[Evaluation, int, int]:
    """A world whose first exit is one of ``kind``, with the two offsets where it is sent and where it meets its book."""

    sent = DAY if kind == "MAX_HOLD" else SENT
    marks = ((sent - SECOND, pt.favourable(side, "-2")),) if kind == "STOP" else ()
    books = tuple(Book(sent + minute * MINUTE) for minute in (0, 2, 4))
    small = Small(side=side, books=books, marks=marks, hours=26 if kind == "MAX_HOLD" else 1, deep=True)
    transitions = {"KS2_REDUCE": ((SENT, "FUNDING", 0, 2),), "KS3_CLOSE": CLOSURE}.get(kind, ())
    levels = {"SS2_REDUCE": 2, "SS3_CLOSE": 3}
    if kind in levels:
        governance["states"] = (pgt.state_reading(0, levels[kind]),)
    if kind.endswith("FLATTEN"):
        governance["proofs"] = (pgt.proof(sent, pgt.OLD[kind]),)
    return Evaluation(small, *transitions, **governance), sent, sent + 2 * MINUTE  # type: ignore[arg-type]


def first_exit(evidence: GovernedPaperProtectiveLifecycleEvidence) -> tuple:
    """The event of the first exit and that of its result: None where it was refused at once or is still in flight."""

    built = next(item for item in events(evidence) if type(item.content) is ledger_module.GovernedPaperLifecycleExit)
    results = [
        item
        for item in events(evidence)
        if type(item.content) is ledger_module.GovernedPaperLifecycleExitResult
        and item.content.exit_id == built.content.exit_id  # type: ignore[union-attr]
    ]
    return built, (results or [None])[0]


@pytest.mark.parametrize(("kind", "side"), EACH_EXIT)
def test_no_window_but_that_of_the_proven_authority_carries_an_exit(kind: str, side: str) -> None:
    # T-22, R-29, E-23, E-35, VV-3, VV-4, EX-18
    """A schedule may state any digest and any bounds: the engine fills under them, and every digest of it agrees."""

    evaluation, sent, met = exit_world(kind, side)
    evidence = evaluation.ledger()
    built, result = first_exit(evidence)
    assert (built.time_ns - T0, built.content.exit_class, result.time_ns - T0) == (sent, kind, met)
    assert F(result.content.fill.filled_quantity) == F(built.content.requested_quantity) > 0
    (window,) = evaluation.sources.protective_windows
    proven = evaluation.sources.protective_authority_digest
    assert {built.content.protective_authority_digest, result.content.protective_authority_digest} == {proven}
    another = authority_of(authority_id="another-authority").window
    assert another is not None and another == replace(window, authority_digest=another.authority_digest) != window
    cut = T0 + sent + 1
    claims = (
        (replace(window, authority_digest="f" * 64),),  # an authority nobody gave
        (another,),  # a true one, but not that of this evaluation
        (replace(window, window_start_ns=window.window_start_ns + 1),),
        (replace(window, window_end_ns=window.window_end_ns - 1),),
        (replace(window, window_end_ns=window.window_end_ns + 1),),
        (replace(window, window_end_ns=cut), replace(window, window_start_ns=cut)),  # the very same instants, in two
        (),
    )
    unproven = exit_world(kind, side, authority=None)[0]
    honest = [(item.outcome, item.execution_time_ns, item.filled_quantity) for item in evaluation.outcome.fills]
    for claimed in claims:
        schedule = {**evaluation.schedule, "protective_windows": claimed}
        forged = pt.governed(evaluation.small, evaluation.plan, **schedule)
        filled = [(item.outcome, item.execution_time_ns, item.filled_quantity) for item in forged.fills]
        assert (filled == honest) is bool(claimed)  # the engine alone cannot tell them from the proven one
        with pytest.raises(FAIL, match=f":{NO_AUTHORITY}$"):
            evaluation.ledger(forged)
        if claimed:  # and without a proven authority there is no window at all
            with pytest.raises(FAIL, match=f":{NO_AUTHORITY}$"):
                unproven.ledger(forged)
    with pytest.raises(FAIL, match=f":{NO_AUTHORITY}$"):
        unproven.ledger(evaluation.outcome)


@pytest.mark.parametrize(("kind", "side"), EACH_EXIT)
def test_an_exit_needs_its_authority_at_its_own_instant_and_again_at_its_fill(kind: str, side: str) -> None:
    # WC-22, WC-72, R-17, E-07, E-16, E-22, E-23, EX-18
    """Its window is half-open, and a revocation ends it exactly as its expiry does."""

    sent = DAY if kind == "MAX_HOLD" else SENT
    met = sent + 2 * MINUTE
    v1 = kind in ("STOP", "MAX_HOLD")
    for authority, admitted, filled in (
        (authority_of(end=sent), False, False),
        (authority_of(sent), False, False),
        (authority_of(start=sent + 1), False, False),
        (authority_of(end=sent + 1), True, False),
        (authority_of(sent + 1), True, False),
        (authority_of(end=met), True, False),
        (authority_of(met), True, False),
        (authority_of(end=met + 1), True, True),
        (authority_of(met + 1), True, True),
        (authority_of(start=sent), True, True),
    ):
        evidence = exit_world(kind, side, authority=authority)[0].ledger()
        built, result = first_exit(evidence)
        asked = F(built.content.requested_quantity)
        assert (built.time_ns - T0, built.content.exit_class) == (sent, kind) and asked > 0
        assert evidence.protective_authority_digest == authority.authority.authority_digest
        assert evidence.protective_revocation_digests == tuple(item.revocation_digest for item in authority.revocations)
        assert evidence.protective_window == (authority.window.window_start_ns, authority.window.window_end_ns)
        if filled:
            assert (result.time_ns - T0, result.content.modelled) == (met, True)
            assert (F(result.content.fill.filled_quantity), F(result.content.cancelled_quantity)) == (asked, 0)
            continue
        if admitted:
            assert (built.content.refused, result.kind, result.time_ns - T0) == ("", EVENT.AUTHORITY_UNPROVEN, met)
            assert result.content.reason == pt.NO_WINDOW_AT_FILL
            assert (result.content.fill, result.content.modelled, result.content.book_rejection) == (None, False, "")
            assert F(result.content.cancelled_quantity) == 0 and result.content.protective_authority_digest == ""
            assert (result.content.request_test is None) is (v1 or kind.endswith("FLATTEN"))
        else:
            assert (built.kind, result, built.content.protective_authority_digest) == (
                EVENT.AUTHORITY_UNPROVEN,
                None,
                "",
            )
            assert built.content.refused == pt.NO_WINDOW
        # nothing was filled, charged or discharged there, and what is owed stays owed
        refused = result if admitted else built
        assert (F(refused.closed_quantity), F(refused.remaining_quantity)) == (0, 10)
        until = {item.kind for item in events(evidence) if item.time_ns <= refused.time_ns}
        assert not until & {EVENT.DISCHARGED, EVENT.EXCURSION_CLOSED, EVENT.CHILD_FILLED, EVENT.V1_FILLED}


def test_a_revocation_ends_what_follows_it_and_no_fill_before_it() -> None:
    # WC-22, R-27, E-23, E-36, EX-18, CO-7
    small = Small(quantity=F(20), books=NINE, deep=True)
    proofs = (pgt.proof(MINUTE),)
    untouched, revoked = authority_of(unit=small.quantity), authority_of(3 * MINUTE + 1, unit=small.quantity)
    whole, ended = (verified(small, proofs=proofs, authority=item) for item in (untouched, revoked))
    exits = (EVENT.CHILD_SENT, EVENT.CHILD_FILLED, EVENT.AUTHORITY_UNPROVEN)
    assert path(whole, *exits)[:5] == path(ended, *exits)[:5]
    assert path(ended, *exits) == [
        (EVENT.CHILD_SENT, MINUTE, 0, 0, 20),
        (EVENT.CHILD_FILLED, 2 * MINUTE, 6, 6, 14),
        (EVENT.CHILD_SENT, 2 * MINUTE, 6, 6, 14),
        (EVENT.CHILD_FILLED, 3 * MINUTE, 12, 12, 8),
        (EVENT.CHILD_SENT, 3 * MINUTE, 12, 12, 8),
        (EVENT.AUTHORITY_UNPROVEN, 4 * MINUTE, 12, 12, 8),  # sent in time, refused at its fill, and followed by none
    ]
    assert (whole.open_obligation_count, ended.open_obligation_count) == (0, 1)
    prefix, cut = governed_paper_protective_lifecycle_prefix_digest, T0 + 3 * MINUTE + 1
    assert prefix(whole, before_ns=cut) == prefix(ended, before_ns=cut)
    assert prefix(whole, before_ns=cut + MINUTE) != prefix(ended, before_ns=cut + MINUTE)
    assert whole.protective_authority_digest == ended.protective_authority_digest
    assert (whole.protective_revocation_digests, len(ended.protective_revocation_digests)) == ((), 1)
    assert ended.protective_window == (whole.protective_window[0], cut)  # type: ignore[index]
    # neither evaluation's outcome is one of the other
    first, second = (Evaluation(small, proofs=proofs, authority=item) for item in (untouched, revoked))
    for evaluation, outcome in ((first, second.outcome), (second, first.outcome)):
        with pytest.raises(FAIL, match=f":{NO_AUTHORITY}$"):
            evaluation.ledger(outcome)


@pytest.mark.parametrize(("kind", "side"), EACH_EXIT)
def test_without_a_proven_authority_every_exit_is_refused_and_the_entry_stands(kind: str, side: str) -> None:
    # WC-72, R-32, E-23, E-40, EX-18
    """The permission to enter is none to close, and an authority that no human has approved is none at all."""

    unapproved = authority_of(approval=None)
    assert (unapproved.context, unapproved.window) == (None, None)
    for authority, digest in ((None, None), (unapproved, unapproved.authority.authority_digest)):
        evidence = exit_world(kind, side, authority=authority)[0].ledger()
        assert (evidence.protective_authority_digest, evidence.protective_window) == (digest, None)
        exits = [item for item in events(evidence) if hasattr(item.content, "exit_id")]
        assert {(item.kind, item.content.refused) for item in exits} == {(EVENT.AUTHORITY_UNPROVEN, pt.NO_WINDOW)}  # type: ignore[union-attr]
        (excursion,) = evidence.excursions
        assert (excursion.closed_ns, F(excursion.events[-1].remaining_quantity)) == (None, 10)


# --- C2. a parent quantity that no order proves -------------------------------------------------------------------------------------------

DECIDED = D1 + 21 * SECOND  # the second decision closes 40, and its one book fills 20 of them here


def decided(  # noqa: ANN201
    at: int,
    kind: object = pgt.OLD.KS4_FLATTEN,
    *,
    volume: object = None,
    side: str = "LONG",
    depth: int = 1000,
    **more: object,
):
    """An integrity proof ``at`` ns beside the partial fill of a decision exit; every later book could fill the rest."""

    books = (Book(DECIDED, F(depth)), *(Book(DECIDED + minute * MINUTE, F(10_000)) for minute in (1, 2)))
    small = Small(side=side, quantity=F(40), books=books, hours=9, rates=(lifet.NEUTRAL,), deep=True)
    volume = pgt.volume_context() if volume is None else volume
    return verified(small, proofs=(pgt.proof(DECIDED + at, kind),), volume=volume, **more)  # type: ignore[arg-type]


@pytest.mark.parametrize(("kind", "side"), [(pgt.OLD.KS4_FLATTEN, "LONG"), (pgt.OLD.SS4_FLATTEN, "SHORT")])
def test_two_possible_parents_answer_neither_test_and_admit_no_attempt(kind: object, side: str) -> None:
    # WC-53, WC-77, R-14, R-15, R-22, R-26, E-33, E-34, FC-3, CO-5
    """The proof states an instant and no order against the fill there: 40 or 20 started its reference, whatever the ADV
    makes of either. One nanosecond away the order is proven, and the one parent gets its own answer."""

    # 1/100 of the first five holds both parents, meets 40, parts them, meets 20, holds neither; 1/20 of the others again
    for adv in (4800, 4000, 3999, 2000, 1999, 800, 799, 400, 399):
        for at, parents in ((-1, (40,)), (0, (40, 20)), (1, (20,))):
            evidence = decided(at, kind, volume=pgt.volume_context(adv), side=side)
            (decision,) = events(evidence, EVENT.DECISION_FILLED)
            assert (decision.time_ns - T0, F(decision.remaining_quantity)) == (DECIDED, 20)
            assert (F(decision.content.filled_quantity), F(decision.content.cancelled_quantity)) == (20, 20)  # type: ignore[union-attr]
            opened = events(evidence, EVENT.OPENED)[0].content
            started = opened.reference  # type: ignore[union-attr]
            assert started.parent_quantities == tuple(pt.d(item) for item in parents)
            assert F(started.adv) == adv  # the ADV it froze is proven either way
            (miss,) = misses(evidence)
            end = events(evidence)[-1]
            if at:
                gate, volume = (APPLIES if parents[0] > F(adv, share) else CLEAR for share in (100, 20))
                assert (started.splitting_gate, started.market_volume_test) == (gate, volume)
                assert F(opened.anchor_quantity) == F(opened.demand) == parents[0]  # type: ignore[union-attr]
                assert (miss.causes, miss.unrepresentable_because) == ((ENG,), SPLIT if gate is APPLIES else RESIDUAL)
                assert F(end.remaining_quantity) == (20 if gate is APPLIES else 0)
                continue
            assert (started.splitting_gate, started.market_volume_test) == (UNPROVEN, UNPROVEN)
            # which of them the schedule started from is unproven, and the whole remaining position is owed either way
            assert (opened.anchor_quantity, opened.closure_target, F(opened.demand)) == (None, None, 20)  # type: ignore[union-attr]
            attempts = [item for item in events(evidence) if hasattr(item.content, "exit_id")]
            assert {(item.kind, item.content.refused, F(item.content.requested_quantity)) for item in attempts} == {  # type: ignore[union-attr]
                (EVENT.CAP_UNPROVEN, pt.refusal("CAP_UNPROVEN", "splitting_gate"), F(20))
            }
            assert told(miss) == (miss.kind, 20, (UNP,), "") and miss.kind.value == kind.value  # type: ignore[attr-defined]
            assert (F(end.remaining_quantity), F(end.consumed_quantity), evidence.open_obligation_count) == (20, 0, 1)
            assert evidence.excursions[0].position_proven is True


@pytest.mark.parametrize("adv", [4800, 4000])
def test_an_unproven_parent_behind_a_reduction_leaves_the_reduction_its_own_facts(adv: int) -> None:
    # WC-94, R-12, R-13, R-15, R-19, E-25, E-32, E-33, E-34, CO-5
    """SS-2 opens on 40 five minutes before the decision exit; its anchor and its gate are proven, the new reference's not."""

    states, volume = (pgt.state_reading(DECIDED - 5 * MINUTE, 2),), pgt.volume_context(adv)
    due = DECIDED + 25 * MINUTE
    evidence = decided(0, states=states, volume=volume)
    merged = events(evidence, EVENT.MERGED)[0].content
    assert (F(merged.anchor_quantity), merged.closure_target, F(merged.demand)) == (40, None, 20)  # type: ignore[union-attr]
    assert merged.reference.parent_quantities == (pt.d(40), pt.d(20))  # type: ignore[union-attr]
    (miss,) = misses(evidence)
    assert told(miss) == (KS4, 20, (UNP,), "") and gates(miss) == [CLEAR, UNPROVEN]
    # half of 40 is closed by the decision exit alone, and no other exit follows
    met = events(evidence, EVENT.REDUCTION_SATISFIED, EVENT.DEADLINE_MET)
    assert [(item.kind, F(item.closed_quantity), F(item.consumed_quantity)) for item in met] == [
        (EVENT.REDUCTION_SATISFIED, 20, 0),
        (EVENT.DEADLINE_MET, 20, 0),
    ]
    assert not events(evidence, EVENT.CHILD_SENT) and F(events(evidence)[-1].remaining_quantity) == 20
    # where the exit fills only 10, the reduction still owes 10, and the unproven gate is why no child may close them
    evidence = decided(0, states=states, volume=volume, depth=500)
    first, second = misses(evidence)
    assert told(first) == (KS4, 30, (UNP,), "")
    assert (told(second), second.deadline_ns - T0) == ((SS2, 10, (UNP,), ""), due)
    assert gates(second) == [CLEAR, UNPROVEN]
    # one nanosecond later the parent is 20, below a hundredth of either ADV, and the attempt fills
    evidence = decided(1, states=states, volume=volume)
    assert events(evidence, EVENT.MERGED)[0].content.reference.parent_quantities == (pt.d(20),)  # type: ignore[union-attr]
    assert path(evidence)[-1] == (EVENT.EXCURSION_CLOSED, DECIDED + MINUTE, 40, 20, 0)


def test_a_proof_behind_an_open_full_closure_starts_nothing_and_needs_no_order() -> None:
    # WC-78, WC-90, R-12, E-24, E-34
    """SS-3 already requires everything: no parent rests on the missing order, and the attempt is admitted."""

    states = (pgt.state_reading(DECIDED - 5 * MINUTE, 3),)
    evidence = decided(0, states=states)
    merged = events(evidence, EVENT.MERGED)[-1].content
    assert (merged.kind, merged.reference, F(merged.demand)) == (KS4, None, 20)  # type: ignore[union-attr]
    assert path(evidence)[-1] == (EVENT.EXCURSION_CLOSED, DECIDED + MINUTE, 40, 20, 0)


def test_a_v1_exit_goes_on_beside_a_proof_that_has_no_order_against_its_fill() -> None:
    # R-21, R-26, E-21, E-22, E-33, E-34, CO-4, CO-5
    books = (Book(2 * MINUTE, F(300)), Book(3 * MINUTE, F(300)), Book(4 * MINUTE))
    small = Small(books=books, marks=((MINUTE - SECOND, F(98)),), deep=True)
    evidence = verified(small, proofs=(pgt.proof(2 * MINUTE),))
    assert events(evidence, EVENT.OPENED)[0].content.reference.parent_quantities == (pt.d(10), pt.d(4))  # type: ignore[union-attr]
    assert path(evidence, EVENT.V1_SENT, EVENT.V1_FILLED, EVENT.EXCURSION_CLOSED) == [
        (EVENT.V1_SENT, MINUTE, 0, 0, 10),
        (EVENT.V1_FILLED, 2 * MINUTE, 0, 0, 4),
        (EVENT.V1_SENT, 2 * MINUTE, 0, 0, 4),
        (EVENT.V1_FILLED, 3 * MINUTE, 4, 0, 0),
        (EVENT.EXCURSION_CLOSED, 3 * MINUTE, 4, 0, 0),
    ]
    (miss,) = misses(evidence)
    assert told(miss) == (KS4, 4, (WHY.V1_PRECEDENCE, UNP), "")


@pytest.mark.parametrize(("at", "served", "asked"), [(-1, KS4, 10), (0, KS4, 10), (1, KS2, 5)])
def test_no_nonurgent_child_is_built_beside_a_proof_without_an_order(at: int, served: object, asked: int) -> None:
    # R-22, R-26, E-33, E-34, CO-4, CO-5
    """KS-2 is owed since minute 1, and its first usable book comes ``at`` ns before the integrity proof."""

    small = Small(books=(Book(SENT), Book(MET), Book(MET + 2 * MINUTE)), deep=True)
    evidence = verified(small, (MINUTE, "FUNDING", 0, 2), proofs=(pgt.proof(SENT + at),))
    built, result = first_exit(evidence)
    assert (built.time_ns - T0, built.content.exit_class) == (SENT + min(at, 0), served.value)  # type: ignore[attr-defined]
    assert (F(built.content.requested_quantity), result.time_ns - T0) == (asked, MET)
    assert F(result.content.fill.filled_quantity) == asked and F(events(evidence)[-1].remaining_quantity) == 0


# --- C3. an ADV that a later receipt takes away -------------------------------------------------------------------------------------------

JOIN = 5 * MINUTE  # where the reference under test starts


@functools.cache
def twice_told(received: int, quantity: object = 7):  # noqa: ANN201
    """The volume source of ``pgt.volume_context()``, whose trade of the fourth day arrives a second time ``received`` ns
    after the opening: executed on the evaluation's first day and with another quantity, or (None) exactly as before."""

    trades, statements = gmvt.month([4800] * 30, lifet.ANCHOR - 30 * DAY)
    known, seen = trades[3], T0 + received
    again = replace(known, receipt_time_ns=seen)
    if quantity is not None:
        again = gmvt.Trade(known.trade_id, T0 + MINUTE, gmvt.amount(quantity), seen)  # type: ignore[arg-type]
    return gmvt.context([*trades, again], statements, through=lifet.ANCHOR + 40 * DAY, source=pgt.volume_source())


@pytest.mark.parametrize("kind", [KS4, SS4, KS3, SS3, KS2, SS2])
@pytest.mark.parametrize(
    ("received", "quantity", "known"),
    [(-1, 7, True), (0, 7, False), (1, 7, False), (-1, None, False)],
    ids=["just before the start", "at the start", "just after it", "the same trade once more"],
)
def test_a_reference_freezes_the_adv_that_is_proven_where_it_starts(
    kind: object, received: int, quantity: object, known: bool
) -> None:
    # WC-40, WC-43, WC-53, R-14, R-15, R-19, E-25, E-32, E-34, CO-7, VV-3
    """A trade of the window told again with other contents unproves its day from the nanosecond after it arrived."""

    name = kind.value  # type: ignore[attr-defined]
    transitions = {"KS2_REDUCE": ((JOIN, "FUNDING", 0, 2),), "KS3_CLOSE": ((JOIN, "FUNDING", 0, 3),)}.get(name, ())
    levels = {"SS2_REDUCE": 2, "SS3_CLOSE": 3}
    states = (pgt.state_reading(JOIN, levels[name]),) if name in levels else ()
    proofs = (pgt.proof(JOIN, pgt.OLD[name]),) if name.endswith("FLATTEN") else ()
    small = Small(books=tuple(Book(minute * MINUTE) for minute in (5, 7, 12, 13, 25, 26)), hours=1, deep=True)
    volume = twice_told(JOIN + received, quantity)
    evidence = verified(small, *transitions, states=states, proofs=proofs, volume=volume)
    started = events(evidence, EVENT.OPENED)[0].content.reference  # type: ignore[union-attr]
    filled = events(evidence, EVENT.CHILD_FILLED)
    if not known:  # frozen as it was proven there, whatever arrives later
        assert (F(started.adv), started.splitting_gate, started.market_volume_test) == (4800, CLEAR, CLEAR)
        assert filled and not events(evidence, EVENT.CAP_UNPROVEN)
        return
    assert (started.adv, started.splitting_gate, started.market_volume_test) == (None, UNPROVEN, UNPROVEN)
    assert started.adv_reason == "day_3_of_30:trade_identity_with_conflicting_contents"
    assert not filled and not events(evidence, EVENT.CHILD_SENT)
    assert (F(events(evidence)[-1].remaining_quantity), evidence.open_obligation_count) == (10, 1)
    owed = {KS2: [], SS2: [5]}.get(kind, [10])  # type: ignore[call-overload]
    assert [(F(item.owed_quantity), item.causes, gates(item)) for item in misses(evidence)] == [
        (item, (UNP,), [UNPROVEN]) for item in owed
    ]


@pytest.mark.parametrize(
    ("received", "causes", "second", "closed"),
    [(-1, (UNP, BIND), UNPROVEN, F("2.5")), (0, (BIND,), CLEAR, F("2.5") + grid(F(1, 6)))],
    ids=["known at the join", "one nanosecond too late"],
)
def test_a_second_reference_meets_the_conflict_and_the_first_keeps_what_it_froze(
    received: int, causes: tuple, second: object, closed: Fraction
) -> None:
    # WC-75, R-12, R-13, R-14, R-15, R-19, E-21, E-25, E-32, E-34
    # SS-2 opens on 10 at minute 0: its child of minute 15 closes 2.5, and the one of minute 16 asks for the next sixth and
    # is still in flight when KS-3 joins at minute 20
    joins = 20 * MINUTE
    books = (Book(15 * MINUTE), Book(16 * MINUTE), Book(30 * MINUTE - FRESH), Book(50 * MINUTE - FRESH))
    small = Small(books=books, hours=2, deep=True)
    evidence = verified(small, (joins, "FUNDING", 0, 3), states=REDUCTION, volume=twice_told(joins + received))
    later = [OPEN, OPEN] if second is UNPROVEN else [binds(0), NO]  # far more is consumed than either reference accrued
    check(
        evidence,
        same_day,
        (SS2, 30, 5 - closed, causes, "", [CLEAR, second], [binds(0), NO, *later, WIDE]),
        (KS3, 50, 10 - closed, causes, "", [CLEAR, second], [binds(0), NO, *later, WIDE]),
    )
    last = [
        item.content
        for item in events(evidence)
        if item.time_ns == T0 + 30 * MINUTE - FRESH and item.coordinate == "FILL"
    ]
    assert [item.reason for item in last] == [  # type: ignore[union-attr]
        pt.refusal("CAP_UNPROVEN", "splitting_gate_at_fill") if second is UNPROVEN else "filled"
    ]
    opened, merged = (events(evidence, kind)[0].content.reference for kind in (EVENT.OPENED, EVENT.MERGED))  # type: ignore[union-attr]
    assert F(opened.adv) == 4800 and (merged.adv is None) is (second is UNPROVEN)


@pytest.mark.parametrize(
    ("at", "received", "known"),
    [(-1, -2, True), (-1, -1, False), (0, -1, True), (0, 0, False), (0, 1, False), (1, 0, True), (1, 1, False)],
)
def test_an_unproven_order_and_an_unproven_adv_are_two_facts(at: int, received: int, known: bool) -> None:
    # R-14, R-15, R-26, E-33, E-34, CO-5
    """The proof comes ``at`` ns and the conflicting trade ``received`` ns after a fill that takes 40 down to 20."""

    evidence = decided(at, volume=twice_told(DECIDED + received))
    started = events(evidence, EVENT.OPENED)[0].content.reference  # type: ignore[union-attr]
    assert started.adv == (None if known else "4800")
    assert started.parent_quantities == tuple(pt.d(item) for item in {-1: (40,), 0: (40, 20), 1: (20,)}[at])
    unproven = known or at == 0
    assert started.splitting_gate is started.market_volume_test is (UNPROVEN if unproven else CLEAR)
    assert F(events(evidence)[-1].remaining_quantity) == (20 if unproven else 0)
    assert misses(evidence)[0].causes == ((UNP,) if unproven else (ENG,))


# --- C4. one request against the bound its evidence proves ----------------------------------------------------------------------------------

ASKED = F("1.9")
JUDGED = {  # the book and the CTR at the execution, then the answer and the bound they prove
    "the CTR doubled": ({"depth": F(100)}, 10, "FAIL", F(1)),
    "and the bound is the request": ({"depth": F(190)}, 10, "FAIL", ASKED),
    "one unit below it": ({"depth": F(190) - 100 * UNIT}, 10, "FAIL", ASKED - UNIT),
    "one unit above it": ({"depth": F(190) + 100 * UNIT}, 10, "PASS", ASKED + UNIT),
    "a thinner book": ({"depth": F(95)}, 5, "FAIL", ASKED),
    "not quite as thin": ({"depth": F(95) + 50 * UNIT}, 5, "PASS", ASKED + UNIT),
    "no CTR, and 2% is the request": ({"depth": F(95)}, 0, "FAIL", None),
    "no CTR, and 2% is one unit more": ({"depth": F(95) + 50 * UNIT}, 0, "BLOCKED", None),
    "no CTR": ({"depth": F(100)}, 0, "BLOCKED", None),
    "nothing within 5 bps": ({"half_spread": F(6, 100)}, 0, "FAIL", F(0)),
    # its 49 further levels hold one unit each and end inside the 5 bps: what lies behind them is unknown
    "at least 100, the CTR doubled": ({"depth": F(100), "covered": False}, 10, "BLOCKED", 1 + 49 * UNIT / 100),
    "at least 200, the CTR doubled": ({"depth": F(200), "covered": False}, 10, "PASS", 2 + 49 * UNIT / 100),
    "at least 100, no CTR": ({"depth": F(100), "covered": False}, 0, "BLOCKED", None),
    "11 seconds old": ({"depth": F(10**6), "age": 11 * SECOND}, 5, "BLOCKED", None),
}


def turned(cancels: int) -> object:
    """A CTR of 5 until the child is sent, and of ``cancels`` once it meets its book (0: nothing is received by then)."""

    if not cancels:
        return pgt.ctr_context(5, gap=(SENT + 30 * SECOND, MET + MINUTE))
    return pgt.ctr_context(5, then=(SENT + 30 * SECOND, cancels))


def judged(kind: object, met: dict[str, object], cancels: int):  # noqa: ANN201
    """A child of ``kind`` that asks for 1.9 at minute 10, against a depth of 100 and a CTR of 5, and its result."""

    name = kind.value  # type: ignore[attr-defined]
    owed = {"KS2_REDUCE": "3.8", "SS2_REDUCE": "11.4", "KS3_CLOSE": "5.7", "SS3_CLOSE": "2.85"}[name]
    transitions = {"KS2_REDUCE": ((SENT, "FUNDING", 0, 2),), "KS3_CLOSE": CLOSURE}.get(name, ())
    levels = {"SS2_REDUCE": 2, "SS3_CLOSE": 3}
    states = (pgt.state_reading(0, levels[name]),) if name in levels else ()
    small = Small(quantity=F(owed), books=(Book(SENT, F(100)), Book(MET, **met)), hours=1, deep=True)  # type: ignore[arg-type]
    volume = pgt.volume_context(48_000_000)  # no participation allowance comes near the request
    return verified(small, *transitions, states=states, ctr=turned(cancels), volume=volume)


@pytest.mark.parametrize("kind", [KS3, SS3, KS2, SS2])
@pytest.mark.parametrize("case", JUDGED)
def test_a_request_fails_at_a_proven_bound_and_is_blocked_only_where_none_is_proven(kind: object, case: str) -> None:
    # WC-58, WC-59, WC-60, WC-73, R-17, E-07, E-10, E-11, E-21, VV-3
    """1.9 passed below a bound of 2 when it was sent, and it is asked again, as it was sent, where it executes."""

    met, cancels, status, bound = JUDGED[case]
    built, result = first_exit(judged(kind, met, cancels))
    asked, found = built.content, result.content
    assert (built.time_ns - T0, asked.exit_class, F(asked.requested_quantity)) == (SENT, kind.value, ASKED)  # type: ignore[attr-defined]
    assert (asked.request_test.status, F(asked.request_test.bound)) == ("PASS", 2)
    assert (result.time_ns - T0, found.exit_class, found.exit_id) == (MET, asked.exit_class, asked.exit_id)
    test = found.request_test
    assert (test.status, None if test.bound is None else F(test.bound)) == (status, bound)
    assert (test.alpha is None) is (cancels == 0) and (not cancels or test.cancel_count == 2 * cancels)
    if status == "PASS":
        assert (result.kind, found.modelled, F(found.cancelled_quantity)) == (EVENT.CHILD_FILLED, True, 0)
        assert F(found.fill.filled_quantity) == F(result.closed_quantity) == ASKED
        return
    code, event = (
        ("DEPTH_CAP_EXCEEDED", EVENT.CAP_BINDING) if status == "FAIL" else ("CAP_UNPROVEN", EVENT.CAP_UNPROVEN)
    )
    assert (result.kind, found.reason) == (event, pt.refusal(code, "request_bound_at_fill"))
    assert (found.outcome, found.fill, found.modelled, found.book_rejection) == (pt.REJECTED, None, False, "")
    assert F(found.cancelled_quantity) == F(result.closed_quantity) == F(result.consumed_quantity) == 0


@pytest.mark.parametrize("cancels", [10, 0], ids=["a CTR of 10", "no CTR"])
@pytest.mark.parametrize("kind", ["STOP", "MAX_HOLD", "KS4_FLATTEN", "SS4_FLATTEN"])
def test_no_exempt_exit_meets_the_request_bound_and_the_model_still_caps_its_fill(kind: str, cancels: int) -> None:
    # WC-44, WC-56, WC-57, T-26, R-22, E-01, E-10, E-11, E-12, E-15
    """The same evidence that refuses 1.9 of a reduction: these ask for all 10, and 2% of the visible 100 are filled."""

    evaluation, sent, met = exit_world(kind)
    books = tuple(replace(item, depth=F(100)) for item in evaluation.small.books)
    world = replace(evaluation.small, books=books)
    proofs = evaluation.sources.integrity_proofs
    built, result = first_exit(verified(world, proofs=proofs, ctr=turned(cancels) if kind != "MAX_HOLD" else None))
    assert (built.content.request_test, result.content.request_test, F(built.content.requested_quantity)) == (
        None,
        None,
        10,
    )
    assert (built.time_ns - T0, result.time_ns - T0, result.content.modelled) == (sent, met, True)
    assert (F(result.content.fill.filled_quantity), F(result.content.cancelled_quantity)) == (2, 8)


# --- C5. what the model cancels, and what it never saw --------------------------------------------------------------------------------------


def kept_open(case: str) -> Evaluation:
    """Worlds whose exits are refused, rejected, filled in part, filled whole or still in flight."""

    deep, crossed = {"deep": True}, {"half_spread": F(-1, 100)}
    if case == "the gate of a flatten":
        return Evaluation(
            Small(quantity=F(40), books=NINE[:3], **deep), proofs=(pgt.proof(MINUTE),), volume=pgt.volume_context(3600)
        )
    if case == "the bound of a reduction":
        small = Small(quantity=F("3.8"), books=(Book(SENT, F(100)), Book(MET, F(90))), **deep)
        return Evaluation(small, (MINUTE, "FUNDING", 0, 2))
    if case == "the window of a stop":
        small = Small(books=(Book(3 * MINUTE), Book(6 * MINUTE)), marks=((MINUTE, F(98)),), **deep)
        return Evaluation(small, authority=authority_of(end=2 * MINUTE))
    if case == "the window of a flatten":
        return Evaluation(
            Small(books=NINE, **deep), proofs=(pgt.proof(MINUTE),), authority=authority_of(2 * MINUTE + 1)
        )
    if case == "a crossed book, a part and the rest":
        books = (Book(2 * MINUTE, **crossed), Book(3 * MINUTE, F(300)), Book(4 * MINUTE))
        return Evaluation(Small(books=books, **deep), proofs=(pgt.proof(MINUTE),))
    if case == "a stop at a crossed book":
        books = (Book(2 * MINUTE, **crossed), Book(3 * MINUTE, F(300)), Book(4 * MINUTE))
        return Evaluation(Small(books=books, marks=((MINUTE, F(98)),), **deep))
    small = Small(books=(Book(SENT),), **deep)  # a reduction whose book never comes
    return Evaluation(small, (SENT, "FUNDING", 0, 2))


GATED, BOUND, CROSSED = (
    pt.refusal("ENGINE_UNREPRESENTABLE", "splitting_gate"),
    pt.refusal("DEPTH_CAP_EXCEEDED", "request_bound_at_fill"),
    "book_crossed",
)
PART = "visible_depth_cap_partial_remainder_cancelled"
ACCOUNTS = {  # (reason, requested, filled, cancelled) of the first exits
    "the gate of a flatten": [(GATED, 40, 0, 0)],
    "the bound of a reduction": [(BOUND, F("1.9"), 0, 0)],
    "the window of a stop": [(pt.NO_WINDOW_AT_FILL, 10, 0, 0)],
    "the window of a flatten": [(PART, 10, 6, 4), (pt.NO_WINDOW_AT_FILL, 4, 0, 0)],
    "a crossed book, a part and the rest": [(CROSSED, 10, 0, 10), (PART, 10, 6, 4), ("filled", 4, 4, 0)],
    "a stop at a crossed book": [(CROSSED, 10, 0, 10), (PART, 10, 6, 4), ("filled", 4, 4, 0)],
    "a book that never comes": [("no_eligible_book_observation", 5, 0, 0)],
}


@pytest.mark.parametrize("case", ACCOUNTS)
def test_only_the_model_cancels_and_no_other_cancelled_quantity_survives(case: str) -> None:
    # WC-18, WC-20, WC-28, WC-48, T-22, R-29, E-07, E-12, E-14, E-15, E-16, E-17, E-35, EX-6, EX-14
    """A request that was not admitted is still demanded, so nothing of it was cancelled; a pending one says nothing yet."""

    evaluation, wanted = kept_open(case), ACCOUNTS[case]
    outcome, evidence = evaluation.outcome, evaluation.ledger()
    assert pt.accounts(outcome)[: len(wanted)] == wanted
    results = [
        item.content
        for item in events(evidence)
        if type(item.content) is ledger_module.GovernedPaperLifecycleExitResult
    ]
    judged_here = [row for row in wanted if row[0] not in (GATED, "no_eligible_book_observation")]
    assert [(item.reason, F(item.cancelled_quantity)) for item in results][: len(judged_here)] == [
        (reason, left) for reason, _, _, left in judged_here
    ]
    assert all(item.modelled is (item.reason in (PART, "filled", CROSSED)) for item in results)
    for index, record in enumerate(outcome.fills):
        requested, filled = F(record.requested_quantity), F(record.filled_quantity)
        actual = F(record.cancelled_quantity)
        others_ = {F(0), requested, requested - filled, requested / 2, actual + UNIT, max(F(0), actual - UNIT)} - {
            actual
        }
        for other in sorted(others_):
            changed = replace(record, cancelled_quantity=pt.d(other))
            forged = resealed(outcome, {"fills": (*outcome.fills[:index], changed, *outcome.fills[index + 1 :])})
            with pytest.raises(FAIL, match=":outcome_contradicted:fill:cancelled_quantity$"):
                evaluation.ledger(forged)
    if case == "a book that never comes":  # in flight at the end: neither filled, refused nor cancelled
        assert (results, outcome.fills[-1].outcome.value) == ([], "UNFILLED")
        assert outcome.pending_protective_child_time_ns == T0 + SENT


def test_no_integrity_attempt_exists_without_its_proof_and_a_proof_without_an_instant_is_none() -> None:
    # WC-23, WC-55, WC-62, WC-73, E-24
    """What the kill switch cannot enter by itself is absent from every derived plan, and a declared one is not derived."""

    small = Small(quantity=F(40), books=AT_30, hours=2, deep=True)
    honest = Evaluation(small, *CLOSURE)
    assert {item.trigger_kind for item in honest.plan.triggers} == {KS3, KS2}
    reported = pt.trigger(KS4, MINUTE, pt.UNPROVEN)
    plan = replace(honest.plan, triggers=(*honest.plan.triggers, reported))
    forged = pt.governed(small, plan, **honest.schedule)
    assert honest.ledger(forged).plan_is_derived is False
    assert honest.ledger().plan_is_derived is True
    for wrong in (None, -1, T0 + F(1, 2), "1"):
        with pytest.raises(pgt.GovernedPaperProtectivePlanError, match="integrity_context_not_authentic"):
            pgt.sources_of(small, proofs=(replace(pgt.proof(MINUTE), trigger_time_ns=wrong),))


# --- D. a changed record never survives, and a doubted position closes every v2 path ---------------------------------------------------

LEDGERS = {  # each with the fields that seal one record and the whole ledger, in the order in which records name one another
    "intents": ("intent_digest", "intent_ledger_digest"),
    "protective_attempts": ("attempt_digest", "attempt_ledger_digest"),
    "protective_children": ("child_digest", "child_ledger_digest"),
    "fills": ("fill_digest", "fill_ledger_digest"),
    "position_transitions": ("transition_digest", "position_transition_ledger_digest"),
    "fee_cashflows": ("fee_digest", "fee_ledger_digest"),
    "funding_cashflows": ("cashflow_digest", "funding_ledger_digest"),
    "valuations": ("valuation_digest", "valuation_ledger_digest"),
    "trades": ("trade_digest", "trade_ledger_digest"),
    "excursion_protections": ("protection_digest", "protection_ledger_digest"),
    "protective_obligations": ("obligation_digest", "obligation_ledger_digest"),
    "stop_steps": ("step_digest", "stop_step_ledger_digest"),
    "protective_schedule_events": ("event_digest", "protective_schedule_ledger_digest"),
}
payload_of, whole_digest = engine._to_payload, engine._ledger_digest  # noqa: SLF001 - what the engine itself seals


def renamed(value: object, names: dict[str, str]) -> object:
    if type(value) is str:
        return names.get(value, value)
    return tuple(renamed(item, names) for item in value) if type(value) is tuple else value  # type: ignore[union-attr]


def resealed(
    outcome: HistoricalExecutionGovernedPaperOutcome, changed: dict[str, object]
) -> HistoricalExecutionGovernedPaperOutcome:
    """``outcome`` with ``changed`` parts, sealed again as the engine seals it: every digest that names a changed record is
    carried along, so nothing but the facts themselves can give the change away."""

    names: dict[str, str] = {}
    parts: dict[str, object] = {}
    for ledger, (seal, whole) in LEDGERS.items():
        records = []
        for record in changed.get(ledger, getattr(outcome, ledger)):  # type: ignore[attr-defined]
            moved = {
                item.name: renamed(getattr(record, item.name), names) for item in fields(record) if item.name != seal
            }
            new = replace(record, **moved)
            new = replace(new, **{seal: engine.edge_payload_digest(payload_of(new), seal)})
            names.setdefault(getattr(record, seal), getattr(new, seal))
            records.append(new)
        parts[ledger], parts[whole] = tuple(records), whole_digest(records)
    rest = {
        item.name: changed.get(item.name, renamed(getattr(outcome, item.name), names))
        for item in fields(outcome)
        if item.name not in parts
    }
    ending = rest["terminal_state"]
    rest["terminal_state"] = replace(  # type: ignore[type-var]
        ending,
        **{item.name: renamed(getattr(ending, item.name), names) for item in fields(ending)},  # type: ignore[arg-type]
    )
    new = replace(outcome, **rest, **parts)  # type: ignore[arg-type]
    return replace(new, outcome_digest=engine.historical_execution_governed_paper_outcome_digest(new))


def others(value: object, name: str) -> list[object]:
    """Other values of the kind that ``name`` holds."""

    if isinstance(value, Enum):
        return [item for item in type(value) if item is not value][:2]
    if type(value) is int:
        return [value + 1]
    if value is None or value == "":
        if name.endswith("_ns"):
            return [T0 + MINUTE]
        return ["f" * 64 if "digest" in name or name.endswith("_id") or value == "" else pt.d(1)]
    if type(value) is str:
        if (
            len(value) == 64
            or not any(item.isdigit() for item in value)
            or not value.strip("-").replace(".", "").isdigit()
        ):
            return ["f" * 64 if len(value) == 64 else f"{value}_x"]
        if "." not in value:
            return [str(int(value) + 1)]
        return [pt.d(F(value) + UNIT), *([pt.d(-F(value))] if F(value) else [])]
    if type(value) is tuple and value and is_dataclass(value[0]):
        found: list[object] = [value[:-1]]
        for item in fields(value[0]):
            first = replace(value[0], **{item.name: others(getattr(value[0], item.name), item.name)[0]})
            found.append((first, *value[1:]))
        return found
    if type(value) is tuple:
        return [value[:-1], (*value, value[-1])] if value else [("f" * 64,)]
    return [not value]


def forgeries(outcome: HistoricalExecutionGovernedPaperOutcome) -> Iterable[tuple[str, dict[str, object]]]:
    """Every field of one record of each shape of every ledger, and a dropped, doubled or misplaced record."""

    for ledger, (seal, _) in LEDGERS.items():
        records, shapes = getattr(outcome, ledger), set()
        for index, record in enumerate(records):
            shape = tuple(getattr(record, item.name) in (None, "", ()) for item in fields(record))
            shape += tuple(getattr(record, item.name) for item in fields(record) if item.name.endswith("_kind"))
            if shape in shapes:
                continue
            shapes.add(shape)
            for item in fields(record):
                for other in others(getattr(record, item.name), item.name) if item.name != seal else ():
                    changed = replace(record, **{item.name: other})
                    yield f"{ledger}.{item.name}", {ledger: (*records[:index], changed, *records[index + 1 :])}
            yield f"{ledger}: dropped", {ledger: (*records[:index], *records[index + 1 :])}
            yield f"{ledger}: doubled", {ledger: (*records[: index + 1], *records[index:])}
            if index:
                yield (
                    f"{ledger}: misplaced",
                    {ledger: (*records[: index - 1], record, records[index - 1], *records[index + 1 :])},
                )
    for item in fields(outcome.terminal_state):  # type: ignore[arg-type]
        for other in others(getattr(outcome.terminal_state, item.name), item.name):
            yield (
                f"terminal_state.{item.name}",
                {"terminal_state": replace(outcome.terminal_state, **{item.name: other})},  # type: ignore[type-var]
            )
    summaries = (
        "governance_rejected_fill_digests",
        "pending_decision_sequence",
        "pending_intent_digest",
        "reason_codes",
    )
    exits = ("attempt_time_ns", "attempt_digest", "child_time_ns", "child_digest")
    for name in (*summaries, *(f"pending_protective_{item}" for item in exits)):
        for other in others(getattr(outcome, name), name):
            yield f"outcome.{name}", {name: other}


# What this ledger takes as given: the engine's own names (their links are verified, their spelling is not), and why an entry
# rule refused an order.
GIVEN = {
    "fills.fill_id",
    "position_transitions.transition_id",
    "fee_cashflows.fee_id",
    "funding_cashflows.cashflow_id",
    "protective_schedule_events.obligation_id",  # of an obligation no child has served
    "fills.reason",  # of a decision its admission rules refused
}
# Three amounts of one transition that contradict its verified fill raise nothing: they unprove the position.
DOUBTED = {
    "position_transitions.prior_quantity",
    "position_transitions.delta_quantity",
    "position_transitions.post_quantity",
    "position_transitions: doubled",
}


@pytest.mark.parametrize(
    ("small", "transitions", "governance"),
    [
        (
            Small(quantity=F(40), books=NINE[:3], deep=True),
            (),
            {"proofs": (pgt.proof(MINUTE),), "volume": pgt.volume_context(3600)},
        ),
        (
            Small(quantity=F("3.8"), books=(Book(SENT, F(100)), Book(MET, F(90)), Book(MET + MINUTE)), deep=True),
            ((MINUTE, "FUNDING", 0, 2),),
            {},
        ),
        (Small(books=NINE, deep=True), (), {"proofs": (pgt.proof(MINUTE),)}),
        (
            Small(
                side="SHORT",
                books=(Book(HOUR + MINUTE, F(100)), Book(HOUR + 2 * MINUTE)),
                marks=((HOUR, F(102)),),
                deep=True,
            ),
            (),
            {},
        ),
        (
            Small(books=(Book(MINUTE), Book(D1 + 21 * SECOND, F(350))), hours=9, rates=(lifet.POSITIVE,), deep=True),
            (),
            {},
        ),
        (
            Small(books=NINE[:4], hours=9, rates=(lifet.POSITIVE,), deep=True),
            ((MINUTE, "FUNDING", 0, 2), (3 * MINUTE, "FILL", 2, 3)),
            {},
        ),
    ],
    ids=[
        "KS-4 refused by its gate",
        "a child refused at its book",
        "KS-4 to zero",
        "a STOP in two fills",
        "funding and a decision exit",
        "a reduction and a closure left open",
    ],
)
def test_no_single_field_of_the_outcome_can_change_unnoticed(
    small: Small, transitions: tuple, governance: dict[str, object]
) -> None:
    # WC-27, T-22, R-29, E-35, VV-3, VV-4
    evaluation = Evaluation(small, *transitions, **governance)  # type: ignore[arg-type]
    outcome = evaluation.outcome
    assert resealed(outcome, {}) == outcome
    assert evaluation.ledger().excursions[0].position_proven is True
    tried = 0
    for name, changed in forgeries(outcome):
        forged = resealed(outcome, changed)
        if forged == outcome:
            continue
        tried += 1
        try:
            evidence = evaluation.ledger(forged)
        except FAIL as error:
            assert ":outcome_contradicted:" in str(error), error
            continue
        assert name in GIVEN or (name in DOUBTED and not evidence.excursions[0].position_proven), name
    assert tried > 250


def test_the_outcome_itself_must_be_sealed_whole_and_of_these_sources() -> None:
    # T-22, R-29, E-35
    evaluation = Evaluation(Small(books=NINE, deep=True), proofs=(pgt.proof(MINUTE),))
    outcome = evaluation.outcome

    def sealed(**changes: object) -> HistoricalExecutionGovernedPaperOutcome:
        new = replace(outcome, **changes)  # type: ignore[arg-type]
        return replace(new, outcome_digest=engine.historical_execution_governed_paper_outcome_digest(new))

    fill = outcome.fills[-1]
    broken = (
        (replace(outcome, outcome_digest="0" * 64), "outcome_digest_mismatch"),
        (sealed(fills=(*outcome.fills[:-1], replace(fill, fill_digest="0" * 64))), "fills:fill_digest"),
        (sealed(fill_ledger_digest="0" * 64), "outcome:fill_ledger_digest"),
        (sealed(valuation_ledger_digest="0" * 64), "outcome:valuation_ledger_digest"),
        (sealed(schedule_digest="0" * 64), "outcome_not_of_the_sources"),
        (sealed(baseline_result_digest="0" * 64), "outcome_not_of_the_sources"),
        (sealed(baseline_result_id="another"), "outcome_not_of_the_sources"),
        (sealed(run_digest="0" * 64), "outcome_not_of_the_sources"),
        (sealed(dataset_digest="0" * 64), "outcome_not_of_the_sources"),
        (sealed(economics_policy_digest="0" * 64), "outcome_not_of_the_sources"),
        (sealed(instrument="ANOTHER-PERP"), "outcome_not_of_the_sources"),
        (sealed(evaluation_end_ns=outcome.evaluation_end_ns + 1), "outcome_not_of_the_sources"),
        (sealed(venue_fill_truth_proven=True), "outcome_malformed"),
        (sealed(paper_only=False), "outcome_malformed"),
        (sealed(simulated=False), "outcome_malformed"),
        (payload_of(outcome), "outcome_malformed"),
    )
    for wrong, word in broken:
        with pytest.raises(FAIL, match=word):
            evaluation.ledger(outcome, outcome=wrong)


def test_a_position_that_the_run_never_decided_has_no_ledger() -> None:
    # T-22, R-29, E-35, VV-3, VV-4
    """An outcome of another run over the same archive, whole in itself and sealed as if it were of this one, tells of half
    the position. Its STOP would discharge 10 units as 5, so the orders come from the run that the economics replay."""

    small = Small(books=(Book(3 * MINUTE),), marks=((MINUTE, F(98)),), deep=True)
    evaluation = Evaluation(small)
    real = evaluation.outcome
    assert path(evaluation.ledger(), EVENT.V1_FILLED) == [(EVENT.V1_FILLED, 3 * MINUTE, 0, 0, 0)]
    half = pt.baseline(small, F(5))
    other = engine.simulate_historical_execution_governed_paper(
        half, expected_result_digest=half.result_digest, schedule=real.schedule
    )
    assert [F(item.post_quantity) for item in other.position_transitions] == [5, 0]
    sealed = {"run_digest": real.run_digest, "baseline_result_digest": real.baseline_result_digest}
    names = {
        theirs.decision_digest: ours.decision_digest for theirs, ours in zip(other.intents, real.intents, strict=True)
    }
    renamed_orders = {
        ledger: tuple(
            replace(item, decision_digest=names.get(item.decision_digest, item.decision_digest))
            for item in getattr(other, ledger)
        )
        for ledger in ("intents", "fills")
    }
    for changed, word in ((sealed, "decision_digest"), ({**sealed, **renamed_orders}, "target_quantity")):
        with pytest.raises(FAIL, match=f"outcome_contradicted:intent:{word}"):
            evaluation.ledger(resealed(other, changed))


def test_foreign_or_malformed_inputs_build_no_ledger() -> None:
    # R-29, E-35
    evaluation = Evaluation(Small(books=NINE, deep=True), proofs=(pgt.proof(MINUTE),))
    ladder = pgt.ladder_of(evaluation.sources)
    schedule, plan = evaluation.outcome.schedule, evaluation.outcome.schedule.protective_plan
    healthy = replace(plan, liquidity_windows=(HistoricalExecutionLiquidityWindow(T0, T0 + DAY, "c" * 64),))  # type: ignore[type-var]
    no_flatten = {**evaluation.schedule, "flatten_windows": ()}
    no_halt = {**evaluation.schedule, "exposure_halt_from_ns": schedule.exposure_halt_from_ns - 1}  # type: ignore[operator]
    small = evaluation.small
    for changes, word in (
        ({"ladder": ladder}, "ladder_not_of_this_re_run"),  # of another outcome
        ({"ladder": None}, "ladder_not_of_this_re_run"),
        # a state no authorized producer proves, and windows or a halt that are not those the integrity proofs imply
        ({"outcome": pt.governed(small, healthy, **evaluation.schedule)}, "liquidity_state_has_no_authorized_producer"),
        ({"outcome": pt.governed(small, plan, **no_flatten)}, "bounds_not_derived"),
        ({"outcome": pt.governed(small, plan, **no_halt)}, "bounds_not_derived"),
    ):
        outcome = changes.pop("outcome", evaluation.outcome)
        with pytest.raises(FAIL, match=word):
            evaluation.ledger(outcome, **changes)  # type: ignore[arg-type]
    with pytest.raises(FAIL, match="sources_malformed"):
        derive_governed_paper_protective_lifecycle_ledger(
            None,  # type: ignore[arg-type]
            outcome=evaluation.outcome,
            ladder=ladder,
            system_states=(),
        )
    # the accepted schedules have their own ledger: this one reads no outcome of theirs
    older = replace(evaluation.outcome, schema_version="historical-execution-governed-paper-outcome.v4")
    with pytest.raises(FAIL, match="outcome_needs_the_schedule_v11_re_run"):
        evaluation.ledger(outcome=older)


def test_the_evidence_names_the_risk_states_that_its_caller_gave() -> None:
    # T-22, R-29, E-35, VV-3
    """The ladder and the readings are proven where they are derived. Here one that is left out shows: the declared plan is
    no longer the derived one, or, where the schedule leaves it out as well, the evidence does not name it."""

    small, reduces = Small(books=(Book(10 * MINUTE),), hours=1, deep=True), (MINUTE, "FUNDING", 0, 2)
    both = (pgt.state_reading(0, 2), pgt.state_reading(5 * MINUTE, 3))
    evaluation, silent = (Evaluation(small, reduces, states=states) for states in (both, both[:1]))
    named = [item.reading_digest for item in both]
    evidence = evaluation.ledger()
    given = pgt.ladder_of(evaluation.sources, reduces, governed_outcome_digest=evaluation.outcome.outcome_digest)
    assert (evidence.plan_is_derived, evidence.kill_switch_ladder_digest) == (True, given.ladder_digest)
    assert list(evidence.system_state_reading_digests) == named
    for read, derived in ((evaluation, False), (silent, True)):
        fewer = read.ledger(system_states=both[:1])
        assert (fewer.plan_is_derived, list(fewer.system_state_reading_digests)) == (derived, named[:1])
    forged = replace(both[0], decision_time_ns=both[0].decision_time_ns + 1)
    for wrong, word in (((forged, both[1]), "reading_not_authentic"), (both[::-1], "readings_not_of_the_evaluation")):
        with pytest.raises(pgt.GovernedPaperProtectivePlanError, match=word):
            evaluation.ledger(system_states=wrong)


def doubting(outcome: HistoricalExecutionGovernedPaperOutcome, how: str) -> HistoricalExecutionGovernedPaperOutcome:
    """The outcome, sealed again, whose books do not carry its first exit: they count it twice and derive no child from
    then on, or they leave one unit more than it did and say so to the end."""

    opening, first, *later = outcome.position_transitions
    if how == "counted twice":
        served = tuple(item for item in outcome.protective_children if item.attempt_time_ns < first.time_ns)
        named = {item.child_digest for item in served}
        silent = {item.child_digest for item in outcome.protective_children if item.child_digest not in named}
        refused = {item.fill_digest for item in outcome.fills if item.intent_digest in silent}
        summary = "governance_rejected_fill_digests"
        return resealed(
            outcome,
            {
                "position_transitions": (opening, first, first, *later),
                "protective_children": served,
                "fills": tuple(item for item in outcome.fills if item.fill_digest not in refused),
                summary: tuple(item for item in getattr(outcome, summary) if item not in refused),
            },
        )
    assert not later
    ending = outcome.terminal_state
    stated = F(first.post_quantity) + 1
    unrealized = F(ending.unrealized_pnl) * stated / F(first.post_quantity)
    equity = F(ending.equity) + unrealized - F(ending.unrealized_pnl)
    new = replace(ending, position_quantity=pt.d(stated), unrealized_pnl=pt.d(unrealized), equity=pt.d(equity))
    moves = (opening, replace(first, post_quantity=pt.d(stated)))
    return resealed(outcome, {"position_transitions": moves, "terminal_state": new})


def test_a_position_the_fills_do_not_verify_ends_every_child_and_no_v1_exit() -> None:
    # WC-25, R-25, E-03, E-22
    """KS-2 opens on 40, a decision exit closes 10, KS-3 joins on 30, and a STOP closes 10 more."""

    joins = D1 + 5 * MINUTE
    small = Small(
        quantity=F(40),
        books=(Book(D1 + 21 * SECOND, F(500)), Book(joins + 5 * MINUTE), Book(joins + 10 * MINUTE, F(500))),
        marks=((joins + 9 * MINUTE, F(98)),),
        hours=9,
        rates=(lifet.NEUTRAL,),
        deep=True,
    )
    transitions = ((D1 - HOUR, "FUNDING", 0, 2), (joins, "FUNDING", 2, 3))
    silent = Evaluation(small, *transitions, ctr=None)  # without a CTR no child is derived in any case
    honest, evidence = silent.ledger(), silent.ledger(doubting(silent.outcome, "counted twice"))
    assert [item.excursions[0].position_proven for item in (honest, evidence)] == [True, False]
    (doubt,) = events(evidence, EVENT.POSITION_UNPROVEN)
    (exit_,) = events(evidence, EVENT.DECISION_FILLED)
    assert (doubt.time_ns, doubt.content.reference) == (T0 + D1 + 21 * SECOND, exit_.content.fill_id)
    # neither the anchor nor C, F or the exit of the STOP changes: a second count is no second fill, and no new anchor
    kept = (EVENT.OPENED, EVENT.MERGED, EVENT.V1_FILLED)
    assert path(evidence, *kept) == path(honest, *kept)
    assert path(evidence, *kept)[-1][2:] == (20, 0, 20)
    joined_ = events(evidence, EVENT.MERGED)[0].content
    assert F(joined_.anchor_quantity) == 40
    # the parent of the closure is no longer verified, so no test on it is proven
    assert [item.content.reference.splitting_gate for item in events(honest, EVENT.OPENED, EVENT.MERGED)] == [CLEAR] * 2
    assert [item.content.reference.splitting_gate for item in events(evidence, EVENT.OPENED, EVENT.MERGED)] == [
        CLEAR,
        UNPROVEN,
    ]
    # with a CTR the engine derives a child from its own position: nothing verifies it, so no evidence exists
    served = Evaluation(small, *transitions, ctr=pgt.ctr_context(5, start=D1 - HOUR, end=joins + HOUR))
    assert events(served.ledger(), EVENT.CHILD_SENT)
    with pytest.raises(FAIL, match="outcome_contradicted"):
        served.ledger(doubting(served.outcome, "counted twice"))


def test_a_position_that_is_one_unit_off_to_the_end_is_unproven_as_well() -> None:
    # WC-25, R-06, R-25
    small = Small(quantity=F(40), books=(Book(D1 + 21 * SECOND, F(500)),), hours=9, rates=(lifet.NEUTRAL,), deep=True)
    evaluation = Evaluation(small)
    evidence = evaluation.ledger(doubting(evaluation.outcome, "one unit off"))
    (excursion,) = evidence.excursions
    # the larger of the two statements stays exposed: the fills leave 30
    assert (excursion.position_proven, F(excursion.events[-1].remaining_quantity)) == (False, 31)
    (doubt,) = events(evidence, EVENT.POSITION_UNPROVEN)
    assert "30.000000000000000000" in doubt.content.reason and "31.000000000000000000" in doubt.content.reason


@pytest.mark.parametrize("by", [KS3, KS4])
def test_a_doubted_position_is_the_first_reason_of_every_later_miss(by: object) -> None:
    # WC-66, WC-86, R-25, E-32
    """The third decision, ten seconds after minute 18, exits; one unit is filled behind the join and counted twice."""

    at = clock(20)
    small, governance = night(
        20,
        {"rates": (lifet.NEGATIVE, lifet.NEUTRAL)},
        Book(at(21), F(50)),
        Book(at(30) - FRESH, half_spread=F(6, 100)),
        Book(at(35) - FRESH, half_spread=F(6, 100)),
    )
    states = (pgt.state_reading(at(0), 2), *(() if by is KS4 else (pgt.state_reading(at(20), 3),)))
    proofs = (pgt.proof(at(20)),) if by is KS4 else ()
    evaluation = Evaluation(small, states=states, proofs=proofs, volume=two_days(4800, 3600), **governance)
    honest = {item.kind: item for item in misses(evaluation.ledger())}
    evidence = evaluation.ledger(doubting(evaluation.outcome, "counted twice"))
    assert evidence.excursions[0].position_proven is False
    found = {item.kind: item for item in misses(evidence)}
    assert set(found) == set(honest) and len(found) == 2
    for kind, miss in found.items():
        if miss.deadline_ns > T0 + at(21):  # every other cause and the gate results are as they were
            assert miss.causes == (WHY.POSITION_UNPROVEN, *honest[kind].causes)
            assert miss.references == honest[kind].references and gates(miss) == [CLEAR, APPLIES]
        else:
            assert miss == honest[kind]


def test_a_zero_the_fills_do_not_reach_discharges_nothing() -> None:
    # R-25, E-03, OB-3
    evaluation = Evaluation(Small(books=NINE, deep=True), proofs=(pgt.proof(MINUTE),))
    moves = evaluation.outcome.position_transitions
    # the first attempt fills 6 of 10; an outcome that calls the position flat there contradicts it
    flat = replace(moves[1], post_quantity=pt.d(0), post_average_entry_price=None)
    with pytest.raises(FAIL, match="outcome_contradicted:position:zero_not_verified"):
        evaluation.ledger(resealed(evaluation.outcome, {"position_transitions": (moves[0], flat)}))


@pytest.mark.parametrize("at", [-1, 0, 1])
def test_no_exposure_increases_from_an_integrity_halt_on(at: int) -> None:
    # R-33, E-04, E-39, OB-4, EX-17, OD-10
    """Nothing is cancelled and no engine is stopped: an entry in flight at the halt meets its book and is refused there."""

    small = Small(books=(Book(MINUTE), Book(2 * MINUTE), Book(D1 + 21 * SECOND)), hours=9, deep=True)
    evaluation = Evaluation(small, proofs=(pgt.proof(at),))
    evidence = evaluation.ledger()
    decided = {item.intent_id for item in evaluation.outcome.intents}
    assert [item.reason for item in evaluation.outcome.fills if item.intent_id in decided] == [
        "filled" if at > 0 else "governed_paper_exposure_halted_at_fill",
        "governed_paper_exposure_halted",  # the second decision asks for the position again
    ]
    assert evidence.integrity_halt_from_ns == T0 + at and len(evidence.integrity_halt_duties) == 3  # noqa: PLR2004
    assert [item.closed_ns for item in evidence.excursions] == ([T0 + MINUTE] if at > 0 else [])
    if at > 0:
        return
    # an outcome that keeps the refused fill, under the very schedule that refuses it
    bound = {name: getattr(evaluation.outcome, name) for name in ("schedule", "schedule_digest")}
    with pytest.raises(FAIL, match="outcome_contradicted:decision:exposure_increased"):
        evaluation.ledger(resealed(Evaluation(small).outcome, bound))


# --- E. prefixes, readers and the rule ---------------------------------------------------------------------------------------------------


def test_a_shorter_evaluation_is_the_prefix_of_a_longer_one() -> None:
    # R-27, E-17, E-36, CO-7, OB-2
    short = Small(books=NINE, hours=1, deep=True)
    longer = replace(short, hours=3, books=(*NINE, Book(HOUR + 40 * MINUTE)))
    transitions = ((MINUTE, "FUNDING", 0, 2), (40 * MINUTE, "FILL", 2, 3))
    first, second = (verified(small, *transitions) for small in (short, longer))
    prefix = governed_paper_protective_lifecycle_prefix_digest
    end = T0 + 50 * MINUTE  # both evaluations reach it
    for cut in (T0, T0 + 1, T0 + MINUTE, T0 + 3 * MINUTE, end):
        assert prefix(first, before_ns=cut) == prefix(second, before_ns=cut)
    assert prefix(first, before_ns=T0 + MINUTE) != prefix(first, before_ns=T0 + MINUTE + 1)
    # no instant is made for a deadline: the shorter evaluation ends before one tests it, the longer one records it
    assert misses(first) == [] and [item.kind for item in misses(second)] == [KS3]
    assert first.open_obligation_count == second.open_obligation_count == 2
    for wrong in (True, -1, None):
        with pytest.raises(FAIL, match="before_ns_malformed"):
            prefix(first, before_ns=wrong)  # type: ignore[arg-type]
    with pytest.raises(FAIL, match="evidence_malformed"):
        prefix(None, before_ns=end)  # type: ignore[arg-type]


def test_an_entry_reads_what_was_open_and_whether_exposure_was_halted() -> None:
    # R-23, E-39, OB-4, EX-17, OD-10
    evidence = verified(Small(books=NINE, deep=True), (30 * SECOND, "FUNDING", 0, 2), proofs=(pgt.proof(MINUTE),))
    (excursion,) = evidence.excursions
    reduction, integrity = (item.content.obligation_id for item in events(evidence, EVENT.OPENED, EVENT.MERGED))
    opened_at, halted_at = governed_paper_protective_lifecycle_open_at, governed_paper_protective_lifecycle_halted_at
    assert opened_at(evidence, T0 + 30 * SECOND - 1) == ()
    assert opened_at(evidence, T0 + 30 * SECOND) == (reduction,)
    assert opened_at(evidence, T0 + MINUTE) == (reduction, integrity)
    assert opened_at(evidence, excursion.closed_ns - 1) == (reduction, integrity)  # type: ignore[operator]
    assert opened_at(evidence, excursion.closed_ns) == ()  # type: ignore[arg-type]
    assert [halted_at(evidence, T0 + at) for at in (MINUTE - 1, MINUTE, DAY)] == [False, True, True]
    # a halt asks for three things more, and the two that nothing here can do are on record as not represented
    assert [(item.duty, item.represented) for item in evidence.integrity_halt_duties] == [
        ("REFUSE_EXPOSURE", True),
        ("CANCEL_ALL_ORDERS", False),
        ("DISABLE_ALL_ENGINES", False),
    ]
    quiet = verified(Small(deep=True))
    assert (halted_at(quiet, T0 + DAY), quiet.integrity_halt_duties) == (False, ())


def test_the_evidence_binds_every_event_and_claims_nothing() -> None:
    # T-25, R-32, E-39, E-40
    evidence = verified(Small(books=NINE, deep=True), proofs=(pgt.proof(MINUTE),))
    assert governed_paper_protective_lifecycle_evidence_digest(evidence) == evidence.evidence_digest
    assert governed_paper_protective_lifecycle_evidence_to_dict(evidence)["evidence_digest"] == evidence.evidence_digest
    assert [getattr(evidence, name) for name, _ in GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_NON_CLAIM_FLAGS] == [
        value for _, value in GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_NON_CLAIM_FLAGS
    ]
    (excursion,) = evidence.excursions
    for index, item in enumerate(excursion.events):
        for changed in (
            replace(item, time_ns=item.time_ns + 1),
            replace(item, previous_event_digest="0" * 64),
            replace(item, sequence=item.sequence + 1),
        ):
            events_ = (*excursion.events[:index], changed, *excursion.events[index + 1 :])
            assert not governed_paper_protective_lifecycle_event_chain_intact(replace(excursion, events=events_))
    assert not governed_paper_protective_lifecycle_event_chain_intact(replace(excursion, events=excursion.events[:-1]))


def test_the_rule_states_every_test_reason_and_coordinate_the_ledger_applies() -> None:
    # VV-1
    rule = GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE
    assert engine.edge_sha256_text(engine.edge_canonical_json(rule)) == (
        GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_DIGEST
    )
    text = engine.edge_canonical_json(rule)
    for section in ("coordinates", "stop", "reduction", "full_closure", "participation", "request", "splitting_gate"):
        assert engine.edge_canonical_json(POSITION_MANAGEMENT_V3_RULE_SET[section]) in text
    assert engine.edge_canonical_json(list(HISTORICAL_PROTECTIVE_MISS_REASON_ORDER)) in text
    named = {
        item.removesuffix("_nonurgent").removesuffix("_integrity") for item in HISTORICAL_PROTECTIVE_MISS_REASON_ORDER
    }
    assert named == {item.value for item in HistoricalProtectiveMissReason}


# --- F. independence -------------------------------------------------------------------------------------------------------------------


def test_the_ledger_shares_no_protective_arithmetic_with_the_engine() -> None:
    # T-21, R-28, VV-4
    tree = ast.parse(Path(ledger_module.__file__).read_text(encoding="utf-8"))
    imported = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert "crypto_core.validation.historical_protective_lifecycle" not in imported
    names = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == "crypto_core.validation.historical_execution_economics"
        for alias in node.names
    }
    # of the engine only its record types, its ids and the digests of its own artifacts; none of its computations
    assert {item for item in names if item.islower()} == {
        "historical_execution_admission_schedule_digest",
        "historical_execution_governed_paper_outcome_digest",
    }
    assert not any(item.startswith("_") for item in names)


def test_the_ledger_reads_no_clock_file_network_or_float() -> None:
    # T-23, R-30
    tree = ast.parse(Path(ledger_module.__file__).read_text(encoding="utf-8"))
    roots = {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    roots |= {
        alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names
    }
    assert roots == {"__future__", "bisect", "collections", "crypto_core", "dataclasses", "enum", "fractions", "heapq"}
    assert not any(isinstance(node, ast.Constant) and type(node.value) is float for node in ast.walk(tree))
    called = {node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert not called & {"float", "open", "eval", "exec", "print", "input"}


# --- G. worlds nobody chose --------------------------------------------------------------------------------------------------------------


def drawn(seed: int) -> tuple[Small, tuple, dict[str, object]]:
    """A small world, its ladder and its sources from one seed: books of any depth, some missing or one-sided, marks around
    the stop, triggers of every kind and order, and sources with gaps."""

    draw = random.Random(seed)  # noqa: S311 - a reproducible choice of worlds, no secret
    side, hours = draw.choice(pt.SIDES), draw.choice((1, 2, 9))
    end = hours * HOUR if hours < 9 else D1 + HOUR  # noqa: PLR2004
    instants = sorted(draw.sample(range(1, 60), draw.randint(2, 9)))
    if hours == 9:  # noqa: PLR2004 - near the second decision
        instants = [item + D1 // MINUTE - 10 for item in instants]
    sizes = (F(0), F(1), F(20), F(50), F(100), F(300), F(500), F(1000), F(10**4), F(10**6))
    books = [
        Book(
            item * MINUTE,
            draw.choice(sizes),
            F(100) + F(draw.randint(-30, 30), 10),
            draw.choice((F(1, 100), F(6, 100))),
        )
        for item in instants
        if item * MINUTE < end
    ]
    if hours == 9:  # noqa: PLR2004
        books = [item for item in books if abs(item.at - D1 - 21 * SECOND) > 30 * SECOND]
        books = sorted((*books, Book(D1 + 21 * SECOND, draw.choice(sizes[4:]))), key=lambda item: item.at)
    marks = []
    for item in instants:
        if draw.random() < F(1, 2) and item * MINUTE + 20 * SECOND < end:
            marks.append((item * MINUTE + 20 * SECOND, F(100) + F(draw.randint(-25, 25), 10)))
    small = Small(
        side=side,
        quantity=F(draw.choice((1, 4, 10, 40, 60))),
        books=tuple(books),
        marks=tuple(marks),
        hours=hours,
        rates=(draw.choice((lifet.NEUTRAL, lifet.POSITIVE, lifet.NEGATIVE)),) if hours == 9 else (),  # noqa: PLR2004
        deep=True,
    )
    ladder, level, base = [], 0, instants[0]
    for item in sorted(draw.sample(range(0, 40), draw.randint(0, 3))):
        reached = draw.randint(1, 3)
        if reached != level and level != 3:  # noqa: PLR2004 - KS-3 is absorbing
            phase = draw.choice(("FUNDING", "DECISION", "FILL"))
            ladder.append(((base + item) * MINUTE, phase, level, reached))
            level = reached
    states = tuple(
        pgt.state_reading((base + item) * MINUTE, draw.randint(0, 3))
        for item in sorted(draw.sample(range(0, 40), draw.randint(0, 2)))
    )
    kinds = (pgt.OLD.KS4_FLATTEN, pgt.OLD.SS4_FLATTEN)
    proofs = (pgt.proof((base + draw.randint(0, 30)) * MINUTE, draw.choice(kinds)),) if draw.random() < F(1, 3) else ()
    ctr = pgt.ctr_context(draw.choice((5, 10)), end=end) if draw.random() < F(4, 5) else None
    volume = pgt.volume_context(draw.choice((400, 900, 4800, 10**6))) if draw.random() < F(4, 5) else None
    return small, tuple(ladder), {"states": states, "proofs": proofs, "ctr": ctr, "volume": volume}


@pytest.mark.parametrize("part", range(4))
def test_engine_and_ledger_agree_in_worlds_nobody_chose(part: int) -> None:
    # T-21, R-28, E-03, E-20, VV-3, VV-4
    """The ledger raises on every fact it cannot rebuild, so an evidence is a statement about each fact of the outcome."""

    kinds: set[object] = set()
    for seed in range(part * 6, part * 6 + 6):
        small, ladder, governance = drawn(seed)
        evidence = verified(small, *ladder, **governance)
        for excursion in evidence.excursions:
            assert excursion.position_proven and governed_paper_protective_lifecycle_event_chain_intact(excursion)
            remaining, consumed = F(small.quantity), F(0)
            for item in excursion.events:  # C and F never fall, the position never grows, and F never passes C
                assert F(item.remaining_quantity) <= remaining and F(item.consumed_quantity) >= consumed
                assert F(item.consumed_quantity) <= F(item.closed_quantity)
                remaining, consumed = F(item.remaining_quantity), F(item.consumed_quantity)
            assert (remaining == 0) is (excursion.closed_ns is not None)
            asked = {}
            for item in excursion.events:
                if type(item.content) is ledger_module.GovernedPaperLifecycleExit:
                    asked[item.content.exit_id] = F(item.content.requested_quantity)
                if type(item.content) is ledger_module.GovernedPaperLifecycleExitResult:  # the model alone cancels
                    result = item.content
                    filled = F(0) if result.fill is None else F(result.fill.filled_quantity)
                    left = asked[result.exit_id] - filled if result.modelled else 0
                    assert F(result.cancelled_quantity) == left and (result.modelled or not filled)
            kinds |= {item.kind for item in excursion.events}
    assert len(kinds) > 8  # noqa: PLR2004 - each part really meets the lifecycle
