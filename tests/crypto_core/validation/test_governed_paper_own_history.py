"""S1_OWN_HISTORY_CAUSAL_UNIFIED_CONSTRUCTION_V2: the own-history measurement authority, its engine record and consumers.

Every value here is SYNTHETIC construction evidence, never production own history. Long horizons (30, 90 and 120 UTC
days) are driven through the derivation's pure core (``_assemble``) on engine-shaped records; the engine's own record is
proven on the lifecycle HOLD world re-run under schedule v10. The integrated lineage (seal v14, rule set v13, X1, the
public verifier) is proven in ``test_governed_paper_own_history_lineage``.

Blocker identities proven here: CI-CODEQL-665 (typed result contracts), CODEQL-666 (one recorder owner),
OWN-HISTORY-C2-BOOST (the BOOST condition and its consumer) and OWN-HISTORY-FA4-COVERAGE-RESTART (reading-specific
completeness and contiguous recovery restart, whole-history drawdown kept).
"""

from __future__ import annotations

import contextlib
import functools
import inspect
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction

import pytest

import crypto_core.validation.governed_paper_own_history as oh
import crypto_core.validation.historical_execution_economics as hee
from crypto_core.validation.governed_paper_allocation_envelope import (
    GovernedPaperAllocationActivation,
    GovernedPaperAllocationCondition,
    GovernedPaperAllocationEligibility,
    GovernedPaperAllocationError,
    GovernedPaperAllocationExactCandidate,
    GovernedPaperAllocationStatus,
    derive_governed_paper_allocation_exact,
    derive_governed_paper_allocation_exact_timeline,
    governed_paper_allocation_exact_reading_at,
)
from crypto_core.validation.governed_paper_incubation_authority import (
    GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA,
    GovernedPaperIncubationContext,
    GovernedPaperIncubationCoverage,
    GovernedPaperIncubationError,
    GovernedPaperIncubationState,
    governed_paper_incubation_reading_coverage,
    governed_paper_incubation_record_digest,
)
from crypto_core.validation.governed_paper_own_history import (
    GOVERNED_PAPER_OWN_HISTORY_COVERAGE_SCHEMA,
    GOVERNED_PAPER_OWN_HISTORY_EMPTY_CONTEXT,
    GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE,
    GOVERNED_PAPER_OWN_HISTORY_RELEASE_SCHEMA,
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistoryCoverage,
    GovernedPaperOwnHistoryDrawdown,
    GovernedPaperOwnHistoryError,
    GovernedPaperOwnHistoryInterval,
    GovernedPaperOwnHistoryReadingKind,
    GovernedPaperOwnHistoryRelease,
    GovernedPaperOwnHistorySource,
    GovernedPaperOwnHistoryState,
    GovernedPaperOwnHistoryStatus,
    GovernedPaperOwnHistoryTable,
    GovernedPaperOwnHistoryTriState,
    canonical_governed_paper_own_history_context,
    governed_paper_own_history_coverage_digest,
    governed_paper_own_history_evidence_digest,
    governed_paper_own_history_prefix_digest,
    governed_paper_own_history_reading_digest,
    governed_paper_own_history_reading_of,
    governed_paper_own_history_rebalances,
    governed_paper_own_history_release_digest,
)
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionClosedTrade,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionIncubationWindow,
    HistoricalExecutionNavGap,
    HistoricalExecutionNavPoint,
    HistoricalExecutionNavState,
    HistoricalExecutionOwnHistoryRecord,
    HistoricalExecutionSubmission,
    HistoricalExecutionSubmissionKind,
    HistoricalExecutionSubmissionTerminal,
    HistoricalExecutionValuationKind,
    simulate_historical_execution_governed_paper,
    simulate_historical_execution_governed_paper_decision_portfolio,
    simulate_historical_execution_governed_paper_derivation,
)

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import test_governed_paper_incubation_authority as iat
    import test_governed_paper_risk_measurement as rmt
    import test_historical_execution_protective_lifecycle as lifet
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_governed_paper_incubation_authority as iat
    from tests.crypto_core.validation import test_governed_paper_risk_measurement as rmt
    from tests.crypto_core.validation import test_historical_execution_protective_lifecycle as lifet

F = Fraction
DAY = 86_400 * 10**9
HOUR = 3_600 * 10**9
G = 20_000 * DAY  # a UTC midnight
GENESIS = "a" * 64
EDGE = "s1-edge"
ST = GovernedPaperOwnHistoryStatus
S = GovernedPaperOwnHistoryState
TRI = GovernedPaperOwnHistoryTriState
V9 = HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION
V10 = HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION
TEST_TABLE = GovernedPaperOwnHistoryTable("test_only", "TEST_ONLY_SYNTHETIC", (), ())
FUNDING, BOOK = GovernedPaperOwnHistorySource.FUNDING_PUBLICATIONS, GovernedPaperOwnHistorySource.ORDER_BOOK
DECISION = 2


@contextlib.contextmanager
def own_history_table(value: GovernedPaperOwnHistoryTable = TEST_TABLE) -> Iterator[None]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(oh, "_TABLE", value)
        yield


# --- SYNTHETIC engine-shaped records -------------------------------------------------------------------------------------


def day_state(index: int, nav: Fraction, known: int = 0) -> HistoricalExecutionNavState:
    kind = HistoricalExecutionValuationKind.INITIAL if index == 0 else HistoricalExecutionValuationKind.UTC_DAY_BOUNDARY
    return HistoricalExecutionNavState(G + index * DAY, -1 if index == 0 else 4, kind, F(0), F(0), nav, nav, known)


def record(  # noqa: PLR0913 - one synthetic record
    navs: list[Fraction],
    *,
    known: dict[int, int] | None = None,
    points: tuple[HistoricalExecutionNavPoint, ...] | None = None,
    gaps: tuple[tuple[int, int], ...] = (),
    trades: tuple[HistoricalExecutionClosedTrade, ...] = (),
    submissions: tuple[HistoricalExecutionSubmission, ...] = (),
) -> HistoricalExecutionOwnHistoryRecord:
    """A flat-position record: one UTC-day-boundary valuation per midnight (the initial anchor at G); ``known`` delays
    a boundary's knowledge (an unpublished settlement), ``points`` replaces the valuation path."""

    known = known or {}
    states = [day_state(index, nav, known.get(index, 0)) for index, nav in enumerate(navs)]
    end = G + len(navs) * DAY
    states.append(
        HistoricalExecutionNavState(
            end, 5, HistoricalExecutionValuationKind.EVALUATION_END, F(0), F(0), navs[-1], navs[-1], 0
        )
    )
    if points is None:
        points = tuple(
            HistoricalExecutionNavPoint(
                item.time_ns, item.phase, item.nav, *oh._knowledge(item.time_ns, item.phase, item.funding_known_ns)
            )
            for item in states
        )
    return HistoricalExecutionOwnHistoryRecord(
        G,
        end,
        navs[0],
        60 * 10**9,
        submissions,
        tuple(states),
        points,
        tuple(HistoricalExecutionNavGap(a, b) for a, b in gaps),
        trades,
    )


RETURNS = (F(3, 1000), F(1, 1000), F(2, 1000), F(4, 1000), F(0))


def growing(days: int, start: Fraction = F(10_000)) -> list[Fraction]:
    navs = [start]
    for index in range(1, days):
        navs.append(navs[-1] * (1 + RETURNS[index % len(RETURNS)]))
    return navs


def evaluations(days: int, scalar: Fraction = F(1, 10_000)) -> tuple[oh._Evaluation, ...]:
    actions = ("NO_ACTION", "SHORT", "HOLD", "EXIT")
    return tuple(
        oh._Evaluation(index, G + index * 8 * HOUR + 1, actions[index % len(actions)], scalar)
        for index in range(days * 3)
    )


def coverage(
    source: GovernedPaperOwnHistorySource,
    segments: tuple[tuple[int, int], ...],
    published: int = G,
    channel: str = "TEST_ONLY_SYNTHETIC",
) -> GovernedPaperOwnHistoryCoverage:
    seed = GovernedPaperOwnHistoryCoverage(
        GOVERNED_PAPER_OWN_HISTORY_COVERAGE_SCHEMA,
        GENESIS,
        source,
        "synthetic-source",
        channel,
        published,
        tuple(GovernedPaperOwnHistoryInterval(a, b) for a, b in segments),
        "",
    )
    return replace(seed, coverage_digest=governed_paper_own_history_coverage_digest(seed))


def full_coverage(days: int) -> GovernedPaperOwnHistoryContext:
    return GovernedPaperOwnHistoryContext((coverage(FUNDING, ((G, G + days * DAY),)),), ())


def assemble(  # noqa: PLR0913 - one synthetic derivation
    rec: HistoricalExecutionOwnHistoryRecord,
    *,
    evals: tuple[oh._Evaluation, ...] = (),
    context: GovernedPaperOwnHistoryContext = GOVERNED_PAPER_OWN_HISTORY_EMPTY_CONTEXT,
    decisions: tuple[tuple[int, int, str], ...] = (),
    single: bool = True,
    consumed: frozenset[str] = frozenset(),
    table: GovernedPaperOwnHistoryTable = TEST_TABLE,
) -> oh.GovernedPaperOwnHistoryEvidence:
    with own_history_table(table):
        return oh._assemble(
            rec,
            recorded=True,
            evaluations=evals,
            semantics=True,
            subject=oh._Subject(GENESIS, EDGE, "BTC-USDT-PERP", single, consumed),
            bindings=oh._Bindings(*(["0" * 64] * 5)),
            context=context,
            decisions=decisions,
        )


def facts(
    rec: HistoricalExecutionOwnHistoryRecord, *, evals=(), context=GOVERNED_PAPER_OWN_HISTORY_EMPTY_CONTEXT, single=True
):  # noqa: ANN001, ANN201
    return oh._Facts(rec, evaluations=evals, scalar_semantics=True, single=single, coverages=context.coverages)


def at(day: float, phase: int = DECISION) -> tuple[int, int]:
    return (G + int(day * DAY), phase)


def transitions(evidence: oh.GovernedPaperOwnHistoryEvidence) -> list[tuple[float, str, bool]]:
    return [((item.time_ns - G) / DAY, item.state.value, item.episode) for item in evidence.transitions]


# --- the exact numerical contract ----------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("terms", "sign"),
    [
        (((F(1), F(2)), (F(-1), F(1))), 1),  # sqrt 2 - 1
        (((F(1), F(2)), (F(-3, 2), F(1))), -1),
        (((F(1), F(4)), (F(-2), F(1))), 0),  # a rational root folds exactly
        (((F(2), F(2)), (F(-1), F(8))), 0),  # 2 sqrt 2 == sqrt 8: equality is decided
        (((F(1), F(2)), (F(1), F(3)), (F(-3), F(1))), 1),  # 1.414 + 1.732 > 3
        (((F(1), F(2)), (F(1), F(3)), (F(-32, 10), F(1))), -1),
        (((F(1), F(2)), (F(-1), F(3))), -1),
        ((), 0),
    ],
)
def test_the_exact_surd_sign_decides_every_comparison_including_equality(terms: tuple, sign: int) -> None:
    assert oh._surd_sign(terms) == sign


def test_sharpe_thresholds_are_decided_exactly_never_on_a_rendering() -> None:
    # Sharpe = mean x sqrt(365 / variance) == 3/2 exactly when variance = 365 x 4 x mean^2 / 9
    mean = F(3, 1000)
    exact = oh._Sharpe(ST.DEFINED, "defined", 30, mean, 365 * 4 * mean * mean / 9)
    above = replace(exact, variance=exact.variance - F(1, 10**30))  # type: ignore[operator]
    assert oh._compare(exact.terms(), F(3, 2)) == 0
    assert oh._compare(above.terms(), F(3, 2)) == 1  # a value a rendering could not separate from 1.5


# --- D1: Sharpe_30d and Sharpe_90d ---------------------------------------------------------------------------------------


def test_sharpe_counts_only_completed_known_utc_days_and_blocks_on_an_unknown_one() -> None:
    navs = growing(40)
    found = facts(record(navs))
    insufficient = found.sharpe(30, at(29.5))
    assert (insufficient.status, insufficient.days) == (ST.INSUFFICIENT_HISTORY, 29)
    # the 30th day completes at its UTC-day-boundary valuation: not at that midnight's DECISION phase, only after it
    assert found.sharpe(30, at(30, DECISION)).status is ST.INSUFFICIENT_HISTORY
    defined = found.sharpe(30, at(30, 4))
    assert defined.status is ST.DEFINED
    returns = [navs[index + 1] / navs[index] - 1 for index in range(30)]
    mean = sum(returns, F(0)) / 30
    assert (defined.mean, defined.variance) == (mean, sum(((r - mean) ** 2 for r in returns), F(0)) / 29)
    # a completed day whose NAV awaits a settlement's publication is unproven, never insufficient
    late = facts(record(navs, known={10: G + 20 * DAY}))
    assert late.sharpe(30, at(15)).status is ST.UNPROVEN
    assert late.sharpe(30, at(25)).status is ST.INSUFFICIENT_HISTORY  # known from its publication on
    assert facts(record(navs), single=False).sharpe(30, at(35)).reason == "own_edge_exclusive_attribution_unproven"


def test_a_partial_genesis_day_is_never_a_completed_day() -> None:
    navs = growing(40)
    rec = record(navs)
    shifted = replace(rec, start_ns=G - 6 * HOUR)  # G is no longer a midnight: the first day is [G + 18 h, ...)
    found = facts(shifted)
    assert found.first_day == G and found.sharpe(30, at(29.5)).days == 29


def test_zero_variance_and_a_non_positive_basis_are_undefined_never_neutral() -> None:
    flat = facts(record([F(10_000)] * 40))
    assert (flat.sharpe(30, at(35)).status, flat.sharpe(30, at(35)).reason) == (ST.UNDEFINED, "zero_variance")
    navs = growing(40)
    navs[5] = F(0)
    assert facts(record(navs)).sharpe(30, at(35)).reason == "valuation_basis_not_positive"


# --- P-1: the signal ------------------------------------------------------------------------------------------------------


def test_the_signal_population_includes_non_trading_evaluations_and_needs_coverage() -> None:  # FA-1
    evals = evaluations(40)
    context = full_coverage(40)
    found = facts(record(growing(40)), evals=evals, context=context)
    reading = found.signal(at(35))
    members = [item for item in evals if G + 5 * DAY < item.time_ns <= G + 35 * DAY]
    assert {item.action for item in members} == {"NO_ACTION", "SHORT", "HOLD", "EXIT"}
    assert (reading.status, reading.count, reading.variance) == (ST.DEFINED, len(members), F(0))  # constant: CV = 0
    # an entry-only sample is not the population: dropping the non-trading evaluations changes the count
    assert len([item for item in members if item.action == "SHORT"]) < reading.count
    uncovered = facts(record(growing(40)), evals=evals)
    assert uncovered.signal(at(35)).reason == "funding_publication_coverage_unproven"


def test_signal_undefinedness_and_sign_rules() -> None:
    context = full_coverage(70)
    evals = list(evaluations(70))
    evals[90] = replace(evals[90], scalar=None)  # fewer than N visible rates at day 30
    found = facts(record(growing(70)), evals=tuple(evals), context=context)
    assert found.signal(at(35)).reason == "undefined_scheduled_evaluation_in_the_window"
    assert found.signal(at(61)).status is ST.DEFINED  # once it has left the window, never discarded before
    negative = facts(record(growing(40)), evals=evaluations(40, F(-1, 10_000)), context=context)
    assert negative.signal(at(35)).reason == "non_positive_signed_mean"
    single = facts(record(growing(2)), evals=evaluations(1)[:1], context=full_coverage(2))
    assert single.signal(at(0.5)).reason == "fewer_than_two_defined_scalars"


def test_an_inception_truncated_window_needs_complete_coverage_since_genesis() -> None:
    evals = evaluations(40)
    late = GovernedPaperOwnHistoryContext((coverage(FUNDING, ((G + DAY, G + 40 * DAY),)),), ())
    assert facts(record(growing(40)), evals=evals, context=late).signal(at(10)).status is ST.UNPROVEN
    assert facts(record(growing(40)), evals=evals, context=full_coverage(40)).signal(at(10)).status is ST.DEFINED


# --- P-6: the hit rate ----------------------------------------------------------------------------------------------------


def trade(day: float, pnl: Fraction, *, known: int | None = None, phase: int = 3) -> HistoricalExecutionClosedTrade:
    close = G + int(day * DAY)
    return HistoricalExecutionClosedTrade(close - HOUR, close, phase, pnl, close if known is None else known)


def test_hit_rate_counts_closed_excursions_with_zero_net_as_non_wins() -> None:  # FA-15, FA-16
    trades = tuple(trade(1 + index, F(5) if index % 2 else F(0)) for index in range(12))
    found = facts(record(growing(20), trades=trades))
    nine = found.hit(at(9.5))
    assert (nine.status, nine.trades, nine.score) == (ST.DEFINED, 9, F(1, 2))  # a proven count below 10: neutral
    twelve = found.hit(at(14))
    assert (twelve.trades, twelve.rate) == (12, F(6, 12))
    assert twelve.score == (F(1, 2) - F(35, 100)) / F(30, 100)
    zero = facts(record(growing(20))).hit(at(5))
    assert (zero.trades, zero.score) == (0, F(1, 2))  # proven zero closed trades: neutral, not blocked


def test_late_funding_blocks_earlier_hit_rates_and_never_rewrites_them() -> None:  # FA-17
    trades = (trade(2, F(5), known=G + 4 * DAY),)
    found = facts(record(growing(10), trades=trades))
    assert found.hit(at(3)).status is ST.UNPROVEN
    assert found.hit(at(4.5)).trades == 1
    # a close at (t, FILL) is not a closure at the DECISION of t (RD-11)
    same = facts(record(growing(10), trades=(trade(3, F(5)),)))
    assert (same.hit(at(3, DECISION)).trades, same.hit(at(3, 4)).trades) == (0, 1)


def test_hit_rate_alert_needs_two_complete_defined_windows_and_is_strict() -> None:
    long_ago = tuple(trade(2 + index, F(5)) for index in range(10))  # ten wins inside the 90-day window only
    recent = tuple(trade(85 + index * 0.5, F(-1) if index < 3 else F(5)) for index in range(10))
    found = facts(record(growing(100), trades=long_ago + recent))
    assert found.hit_alert(at(80)).value is TRI.UNKNOWN  # (t - 90 days) before G
    assert found.hit_alert(at(91)).value is TRI.TRUE  # HR_30d = 7/10 < HR_90d (17/20) - 0.10
    equal = tuple(trade(85 + index * 0.5, F(-1) if index < 2 else F(5)) for index in range(10))
    exact = facts(record(growing(100), trades=long_ago + equal)).hit_alert(at(91))
    assert exact.value is TRI.FALSE  # HR_30d = 8/10 = HR_90d (18/20) - 0.10 exactly: no alert (strict)


# --- P-5: the drawdown ----------------------------------------------------------------------------------------------------


def path(
    navs: list[tuple[float, Fraction]], *, late: dict[int, int] | None = None
) -> tuple[HistoricalExecutionNavPoint, ...]:
    late = late or {}
    rows = [HistoricalExecutionNavPoint(G, -1, navs[0][1], G, -1)]
    for index, (day, nav) in enumerate(navs[1:], start=1):
        time_ns = G + int(day * DAY)
        known = late.get(index)
        rows.append(HistoricalExecutionNavPoint(time_ns, 0, nav, known or time_ns, 0))
    return tuple(rows)


def test_an_exact_5pct_drawdown_disables_and_the_peak_is_never_reset() -> None:  # FA-14
    points = path([(0, F(10_000)), (1, F(10_500)), (2, F(9_975)), (3, F(9_976)), (40, F(9_976))])
    found = facts(record(growing(41), points=points))
    breach = found.drawdown(at(2.5))
    assert (breach.kind, breach.value, breach.breach) == (GovernedPaperOwnHistoryDrawdown.EXACT, F(1, 20), True)
    clear = found.drawdown(at(3.5))
    assert (clear.value < F(1, 20), clear.breach) == (True, False)
    assert found.drawdown(at(39)).value == 1 - F(9_976, 10_500)  # midnights do not reset the peak


def test_an_incomplete_valuation_path_proves_only_a_lower_bound_fail() -> None:  # FA-13
    points = path([(0, F(10_000)), (1, F(10_500)), (3, F(10_100)), (5, F(9_000))])  # 3.8% then 14.3% below the peak
    gapped = facts(record(growing(10), points=points, gaps=((G + 2 * DAY, G + 2 * DAY + HOUR),)))
    small = gapped.drawdown(at(4))
    assert (small.kind, small.breach) == (GovernedPaperOwnHistoryDrawdown.UNPROVEN, None)  # never PASS
    large = gapped.drawdown(at(6))
    assert (large.kind, large.breach) == (GovernedPaperOwnHistoryDrawdown.LOWER_BOUND, True)
    assert gapped.drawdown((G + 2 * DAY + 1, 0)).reason == "no_fresh_valuation_at_the_reading"  # inside the gap
    # whole-history: an interval with no valuation makes every later exact drawdown unprovable for good
    assert gapped.drawdown(at(9)).kind is not GovernedPaperOwnHistoryDrawdown.EXACT


def test_a_valuation_awaiting_a_settlement_publication_is_unknown_until_then() -> None:  # RD-8
    points = path([(0, F(10_000)), (1, F(10_100)), (2, F(10_200))], late={1: G + int(1.5 * DAY)})
    found = facts(record(growing(5), points=points))
    assert found.drawdown(at(1.25)).reason == "current_valuation_not_yet_known"
    assert found.drawdown(at(1.75)).kind is GovernedPaperOwnHistoryDrawdown.EXACT


# --- D4, D5, P-4: the fill rates -------------------------------------------------------------------------------------------


def submission(  # noqa: PLR0913 - one synthetic submission
    sequence: int,
    day: float,
    filled: Fraction | None,
    *,
    requested: Fraction = F(1),
    terminal: HistoricalExecutionSubmissionTerminal = HistoricalExecutionSubmissionTerminal.EXECUTED,
    resolve: float = 0.01,
    phase: int = DECISION,
) -> HistoricalExecutionSubmission:
    submitted = G + int(day * DAY)
    pending = terminal is HistoricalExecutionSubmissionTerminal.PENDING
    end = submitted + int(resolve * DAY)
    return HistoricalExecutionSubmission(
        sequence,
        HistoricalExecutionSubmissionKind.DECISION_INTENT,
        f"{sequence:064x}",
        submitted,
        phase,
        requested,
        sequence,
        terminal,
        None if pending else end,
        None if pending else 3,
        filled,
        end if terminal is HistoricalExecutionSubmissionTerminal.UNFILLED_NO_BOOK else None,
    )


def test_fill_rates_are_equal_weighted_exact_fractions_with_restrictive_boundaries() -> None:
    fractions = [F(1), F(1, 2), F(0), F(3, 4)] * 5  # 20 submissions
    subs = tuple(submission(index, 1 + index * 0.1, value) for index, value in enumerate(fractions))
    found = facts(record(growing(10), submissions=subs))
    ten, twenty = found.fill(10, at(5)), found.fill(20, at(5))
    assert (ten.status, ten.value) == (ST.DEFINED, sum(fractions[-10:], F(0)) / 10)
    assert (twenty.status, twenty.value) == (ST.DEFINED, sum(fractions, F(0)) / 20)
    assert [oh._fill_class(value) for value in (F(91, 100), F(9, 10), F(71, 100), F(7, 10), F(1, 2), F(49, 100))] == [
        "OPTIMAL",
        "DEGRADED",
        "DEGRADED",
        "IMPAIRED",  # 0.70 lies in two closed ranges: the more restrictive class
        "IMPAIRED",
        "HALTED",
    ]


def test_the_clamped_requested_quantity_is_the_denominator() -> None:  # FA-11
    # a close-only clamped intent requests the remaining position (2), never the unconstrained target delta (4)
    subs = tuple(submission(index, 1 + index * 0.1, F(1), requested=F(2)) for index in range(10))
    assert facts(record(growing(5), submissions=subs)).fill(10, at(3)).value == F(1, 2)


def test_an_unresolved_member_blocks_and_is_never_skipped() -> None:  # FA-10
    subs = [submission(index, 1 + index * 0.1, F(1)) for index in range(12)]
    subs[11] = submission(11, 2.1, None, terminal=HistoricalExecutionSubmissionTerminal.PENDING)
    found = facts(record(growing(5), submissions=tuple(subs)))
    blocked = found.fill(10, at(3))
    assert (blocked.status, blocked.reason) == (ST.UNPROVEN, "unresolved_submitted_order_in_the_window")
    fewer = facts(record(growing(5), submissions=tuple(subs[:9])))
    assert fewer.fill(10, at(3)).status is ST.INSUFFICIENT_HISTORY
    pending = facts(record(growing(5), submissions=(*subs[:8], subs[11])))
    assert pending.fill(10, at(3)).status is ST.UNPROVEN  # an unresolved member is never insufficient history


def test_a_same_instant_reading_never_sees_its_own_or_a_later_phase_resolution() -> None:  # FA-3
    subs = tuple(submission(index, 1 + index * 0.1, F(1), resolve=0) for index in range(10))
    found = facts(record(growing(5), submissions=subs))
    last = subs[-1].submitted_ns
    assert found.fill(10, (last, DECISION)).status is ST.INSUFFICIENT_HISTORY  # its own submission is not a member
    assert found.fill(10, (last, 4)).status is ST.DEFINED  # resolved at (t, FILL), visible afterwards


def test_a_no_book_intent_is_a_zero_only_on_proven_book_coverage() -> None:  # RD-12, E-1
    no_book = HistoricalExecutionSubmissionTerminal.UNFILLED_NO_BOOK
    subs = tuple(submission(index, 1 + index * 0.1, F(0), terminal=no_book) for index in range(10))
    rec = record(growing(5), submissions=subs)
    assert facts(rec).fill(10, at(3)).status is ST.UNPROVEN
    covered = GovernedPaperOwnHistoryContext((coverage(BOOK, ((G, G + 5 * DAY),)),), ())
    defined = facts(rec, context=covered).fill(10, at(3))
    assert (defined.status, defined.value) == (ST.DEFINED, F(0))


def test_insufficient_fill_history_fails_only_under_every_completion() -> None:
    subs = tuple(submission(index, 1 + index * 0.1, F(0)) for index in range(6))  # 6 zeros: (0 + 4) / 10 < 1/2
    evidence = assemble(record(growing(5), submissions=subs), decisions=((99, G + 3 * DAY, "SHORT"),))
    reading = governed_paper_own_history_reading_of(evidence, decision_sequence=99)
    assert (reading.fill_10_status, reading.fill_10_lt_0_5) == (ST.INSUFFICIENT_HISTORY.value, True)
    assert reading.fill_20_forbids_family_b is True  # (0 + 14) / 20 = 0.70: IMPAIRED under every completion
    five = tuple(submission(index, 1 + index * 0.1, F(0)) for index in range(5))
    other = assemble(record(growing(5), submissions=five), decisions=((99, G + 3 * DAY, "SHORT"),))
    reading = governed_paper_own_history_reading_of(other, decision_sequence=99)
    assert (reading.fill_10_lt_0_5, reading.fill_20_forbids_family_b) == (None, None)  # (0 + 5) / 10 = 0.50


# --- D3, P-3: EHS and the replayed state machine ------------------------------------------------------------------------


def healthy(days: int = 120, **changes: object) -> tuple:
    rec = record(growing(days), **changes)  # type: ignore[arg-type]
    return rec, evaluations(days), full_coverage(days)


def test_ehs_is_established_at_the_first_fully_defined_reading_never_by_default() -> None:
    rec, evals, context = healthy()
    evidence = assemble(rec, evals=evals, context=context, decisions=((7, G + 10 * DAY, "SHORT"),))
    first = evidence.transitions[0]
    assert ((first.time_ns, first.phase), first.state, first.reason) == (
        (G + 30 * DAY, 4),
        S.ACTIVE,
        "first_fully_defined_ehs",
    )
    early = governed_paper_own_history_reading_of(evidence, decision_sequence=7)
    assert (early.state, early.state_proven, early.ehs_status) == (
        S.STATE_NOT_ESTABLISHED,
        False,
        ST.INSUFFICIENT_HISTORY.value,  # undefined only for insufficient U1 history
    )
    assert early.ehs_max_le_0_50 is False and early.ehs_max_lt_0_70 is False


def test_ehs_thresholds_are_decided_exactly_at_the_boundary() -> None:
    # S_sharpe = 1 (Sharpe >= 2), S_hitrate = 1/2, S_stability = 1: EHS = 0.625 + 0.25 S_drawdown, so DD = 0.035 gives
    # EHS = 0.70 exactly, which is ACTIVE (>= 0.70)
    navs = growing(40)
    peak = max(navs[:39])
    points = (
        *path([(index, nav) for index, nav in enumerate(navs)]),
        HistoricalExecutionNavPoint(G + int(38.5 * DAY), 0, peak * F(965, 1000), G + int(38.5 * DAY), 0),
    )
    rec = record(navs, points=tuple(sorted(points, key=lambda item: (item.time_ns, item.phase))))
    found = facts(rec, evals=evaluations(40), context=full_coverage(40))
    snap = oh._snapshot(found, at(38.75))
    assert snap.drawdown.value == F(35, 1000)
    assert oh._compare(snap.ehs.value, F(7, 10)) == 0  # type: ignore[arg-type]
    assert snap.ehs.comparisons[3] is True  # EHS = 0.70 is ACTIVE


def breach_world(*drops: float, days: int = 120) -> tuple:
    """A healthy record whose valuation path drops 6% below its peak at each day in ``drops`` and recovers 12 h later."""

    navs = growing(days)
    rows: list[tuple[float, Fraction]] = [(index, nav) for index, nav in enumerate(navs)]
    for day in drops:
        base = max(nav for index, nav in enumerate(navs) if index <= day)
        rows += [(day + 0.25, base * F(94, 100)), (day + 0.75, base * F(99, 100))]
    rows.sort()
    return record(navs, points=path(rows)), evaluations(days), full_coverage(days)


def test_a_breach_disables_recovery_needs_48h_and_reaches_warning_first() -> None:
    rec, evals, context = breach_world(40)
    evidence = assemble(rec, evals=evals, context=context)
    found = transitions(evidence)
    assert found[:2] == [(30.0, "ACTIVE", False), (40.25, "DISABLED", True)]
    recovery = found[2]
    assert recovery[1] == "WARNING" and recovery[0] == pytest.approx(40.75 + 2)  # exactly 48 hours, WARNING first
    assert "ACTIVE" not in [item[1] for item in found[1:3]]  # no direct DISABLED -> ACTIVE


def test_two_distinct_episodes_inside_30_days_quarantine_for_good() -> None:  # FA-5, FA-6
    rec, evals, context = breach_world(40, 55)
    evidence = assemble(rec, evals=evals, context=context)
    states = transitions(evidence)
    assert (55.25, "QUARANTINE", True) in states
    assert states[-1][1] == "QUARANTINE"  # 14 days pass, but expiry alone never releases
    episodes = [item for item in states if item[2]]
    assert len(episodes) == 2  # repeated breach observations inside one episode count once


def test_an_episode_exactly_30_days_earlier_lies_outside_the_window() -> None:  # RD-4
    rec, evals, context = breach_world(40, 70)
    assert (70.25, "DISABLED", True) in transitions(assemble(rec, evals=evals, context=context))


def test_a_coverage_gap_interrupts_recovery_and_a_later_interval_restarts_it() -> None:  # FA-4 restart
    rec, _, _ = breach_world(40)
    evals = evaluations(120)
    gap = G + 41 * DAY
    context = GovernedPaperOwnHistoryContext((coverage(FUNDING, ((G, gap), (gap + HOUR, G + 120 * DAY))),), ())
    evidence = assemble(rec, evals=evals, context=context)
    states = transitions(evidence)
    recovery = next(item for item in states if item[1] == "WARNING")
    # the signal window holds the gap for 30 days; the proof restarts once it has left it, never bridging the gap
    assert recovery[0] == pytest.approx(41 + 30 + 1 / 24 + 2)
    found = facts(rec, evals=evals, context=context)
    snap = oh._snapshot(found, at(50))
    assert snap.signal.status is ST.UNPROVEN  # the window holds the gap
    assert snap.short.status is ST.DEFINED and snap.drawdown.kind is GovernedPaperOwnHistoryDrawdown.EXACT
    assert oh._snapshot(found, at(72)).signal.status is ST.DEFINED  # coverage resumed: the reading is complete again


def test_a_late_publication_interrupts_recovery_only_until_it_is_known() -> None:  # FA-4, RD-8
    navs = growing(120)
    rows: list[tuple[float, Fraction]] = [(index, nav) for index, nav in enumerate(navs)]
    base = navs[40]
    rows += [(40.25, base * F(94, 100)), (40.75, base * F(99, 100)), (41.5, base * F(995, 1000))]
    rows.sort()
    late_index = rows.index((41.5, base * F(995, 1000)))
    rec = record(navs, points=path(rows, late={late_index: G + 42 * DAY}))
    evidence = assemble(rec, evals=evaluations(120), context=full_coverage(120))
    recovery = next(item for item in transitions(evidence) if item[1] == "WARNING")
    assert recovery[0] == pytest.approx(42 + 2)  # unknown from 41.5 to 42: the proof restarts at 42


def test_a_breach_establishes_disabled_with_sharpe_still_undefined() -> None:
    navs = growing(40)
    rows = [(index, nav) for index, nav in enumerate(navs)] + [(5.5, navs[5] * F(94, 100))]
    rows.sort()
    evidence = assemble(record(navs, points=path(rows)), evals=evaluations(40), context=full_coverage(40))
    assert transitions(evidence)[0] == (5.5, "DISABLED", True)


def test_a_quarantine_release_is_verified_and_always_refused_on_r3() -> None:  # R-2, R-3, FA-6, RD-7
    rec, evals, context = breach_world(40, 55)
    entry = G + int(55.25 * DAY)

    def release(
        release_day: float, revalidation: str = "b" * 64, published_day: float | None = None
    ) -> GovernedPaperOwnHistoryRelease:
        published = G + int((published_day if published_day is not None else release_day) * DAY)
        seed = GovernedPaperOwnHistoryRelease(
            GOVERNED_PAPER_OWN_HISTORY_RELEASE_SCHEMA,
            GENESIS,
            EDGE,
            entry,
            G + int(release_day * DAY),
            revalidation,
            "synthetic-approver",
            "TEST_ONLY_SYNTHETIC",
            published,
            "",
        )
        return replace(seed, release_digest=governed_paper_own_history_release_digest(seed))

    cases = (
        ((release(60),), "release_before_the_14_day_minimum"),
        ((release(70, "c" * 64),), "revalidation_previously_consumed"),
        ((release(70),), "r3_revalidation_knowledge_coordinate_unproven"),
    )
    for releases, reason in cases:
        found = assemble(rec, evals=evals, context=replace(context, releases=releases), consumed=frozenset({"c" * 64}))
        assert transitions(found)[-1][1] == "QUARANTINE"
        reading = governed_paper_own_history_rebalances(found)[-1]
        assert (reading.state, reading.state_reason) == (S.QUARANTINE, f"quarantine_release_refused:{reason}")


def test_a_known_prefix_breach_blocks_establishment_for_good() -> None:
    navs = growing(40)
    rows = [(index, nav) for index, nav in enumerate(navs)] + [(5.5, navs[5] * F(94, 100)), (5.75, navs[5])]
    rows.sort()
    breach_index = rows.index((5.5, navs[5] * F(94, 100)))
    late = path(rows, late={breach_index: G + 6 * DAY, breach_index + 1: G + 6 * DAY})  # known after recovery
    found = facts(record(navs, points=late), evals=evaluations(40), context=full_coverage(40))
    assert found.prefix_breach(at(35)) is True
    evidence = assemble(record(navs, points=late), evals=evaluations(40), context=full_coverage(40))
    assert evidence.transitions == ()  # never established: the prefix holds an unresolved disable condition


# --- BOOST and DECAY_ALERT (OWN-HISTORY-C2-BOOST) --------------------------------------------------------------------------


def test_boost_is_decided_on_every_leg_and_reaches_the_allocation_consumer() -> None:  # OWN-HISTORY-C2-BOOST
    mean = F(3, 1000)
    exact = oh._Sharpe(ST.DEFINED, "defined", 30, mean, 365 * 4 * mean * mean / 9)  # Sharpe_30d = 1.5 exactly
    high = replace(exact, variance=exact.variance / 2)  # type: ignore[operator]
    strong = oh._Ehs(ST.DEFINED, "defined", ((F(9, 10), F(1)),), (True, True, True, True, True), None, None)
    weak = replace(strong, comparisons=(True, True, True, True, False))
    inactive, active = oh._Alert(TRI.FALSE, ""), oh._Alert(TRI.TRUE, "")
    unknown = oh._Alert(TRI.UNKNOWN, "")
    assert oh._boost(exact, strong, inactive).value is TRI.FALSE  # Sharpe_30d > 1.5 is strict
    assert oh._boost(high, strong, inactive).value is TRI.TRUE
    assert oh._boost(high, weak, inactive).value is TRI.FALSE
    assert oh._boost(high, strong, active).value is TRI.FALSE
    assert oh._boost(high, strong, unknown).value is TRI.UNKNOWN
    rec, evals, context = healthy()
    evidence = assemble(rec, evals=evals, context=context)
    rebalances = governed_paper_own_history_rebalances(evidence)
    assert {item.boost for item in rebalances[:30]} == {TRI.UNKNOWN}
    assert rebalances[100].boost is TRI.TRUE and rebalances[100].decay_alert is TRI.FALSE
    # the consumer: a proven single member's weight is identical under every BOOST value
    for boost in GovernedPaperAllocationCondition:
        result = derive_governed_paper_allocation_exact(
            (
                GovernedPaperAllocationExactCandidate(
                    EDGE, GovernedPaperAllocationActivation.PASS, True, True, boost, "r"
                ),
            )
        )
        assert (result.status, result.weights[0].weight, result.residual) == (
            GovernedPaperAllocationStatus.ALLOCATED,
            "2/5",
            "3/5",
        )
        assert result.boost == (
            "IDENTICAL_UNDER_EVERY_VALUE" if boost is GovernedPaperAllocationCondition.UNKNOWN else "PROVEN"
        )


def test_decay_alert_is_strict_and_needs_both_windows() -> None:
    long = oh._Sharpe(ST.DEFINED, "defined", 90, F(4, 1000), F(1, 10_000))
    half = oh._Sharpe(ST.DEFINED, "defined", 30, F(2, 1000), F(1, 10_000))  # exactly half of Sharpe_90d
    below = replace(half, mean=F(19, 10_000))
    assert oh._decay(half, long).value is TRI.FALSE
    assert oh._decay(below, long).value is TRI.TRUE
    insufficient = oh._Sharpe(ST.INSUFFICIENT_HISTORY, "fewer", 40, None, None)
    assert oh._decay(half, insufficient).reason == "undefined_only_for_insufficient_u1_or_u2_history"
    unproven = oh._Sharpe(ST.UNPROVEN, "unknown", 0, None, None)
    assert oh._decay(half, unproven).reason.startswith("sharpe_undefined:")


# --- completions, readings, the evidence and X1 ---------------------------------------------------------------------------


def test_completions_and_rebalance_readings_are_derived_from_the_record() -> None:
    rec, evals, context = healthy(100)
    subs = tuple(submission(index, 1 + index, F(1)) for index in range(25))
    evidence = assemble(replace(rec, submissions=subs), evals=evals, context=context)
    assert {item.reading_id: item.completed_ns for item in evidence.completions} == {
        "U1": G + 30 * DAY,
        "U2": G + 90 * DAY,
        "U3": subs[9].submitted_ns,
        "U4": subs[19].submitted_ns,
    }
    rebalances = governed_paper_own_history_rebalances(evidence)
    assert [item.time_ns for item in rebalances] == [G + index * DAY for index in range(100)]
    assert all(item.kind is GovernedPaperOwnHistoryReadingKind.REBALANCE for item in rebalances)
    assert all(governed_paper_own_history_reading_digest(item) == item.reading_digest for item in evidence.readings)
    assert governed_paper_own_history_evidence_digest(evidence) == evidence.evidence_digest
    with pytest.raises(GovernedPaperOwnHistoryError, match="decision_not_read_by_the_evidence$"):
        governed_paper_own_history_reading_of(evidence, decision_sequence=1)


def test_no_later_publication_rewrites_an_earlier_reading_or_prefix() -> None:  # FA-2, FA-12, X1
    rec, evals, _ = healthy(60)
    early = GovernedPaperOwnHistoryContext((coverage(FUNDING, ((G, G + 60 * DAY),), published=G),), ())
    later = replace(early, coverages=(*early.coverages, coverage(BOOK, ((G, G + 60 * DAY),), published=G + 50 * DAY)))
    first, second = assemble(rec, evals=evals, context=early), assemble(rec, evals=evals, context=later)
    cut = G + 50 * DAY
    assert governed_paper_own_history_prefix_digest(first, before_ns=cut) == governed_paper_own_history_prefix_digest(
        second, before_ns=cut
    )
    # an extension of the record keeps every earlier fact: the same prefix before the shorter record's end
    short = record(growing(60)[:40])
    long_ = record(growing(60))
    assert governed_paper_own_history_prefix_digest(
        assemble(short, evals=evals[:120], context=early), before_ns=G + 39 * DAY
    ) == governed_paper_own_history_prefix_digest(assemble(long_, evals=evals, context=early), before_ns=G + 39 * DAY)
    # a pending order keeps its identity unresolved in a prefix taken before its resolution
    pending = (submission(0, 1, F(1), resolve=2),)
    resolved = assemble(replace(rec, submissions=pending), evals=evals, context=early)
    before = governed_paper_own_history_prefix_digest(resolved, before_ns=G + 2 * DAY)
    unresolved = (
        replace(
            pending[0],
            terminal=HistoricalExecutionSubmissionTerminal.PENDING,
            terminal_ns=None,
            terminal_phase=None,
            filled=None,
        ),
    )
    assert before == governed_paper_own_history_prefix_digest(
        assemble(replace(rec, submissions=unresolved), evals=evals, context=early), before_ns=G + 2 * DAY
    )


def test_the_context_is_canonical_and_the_production_table_admits_nothing() -> None:
    good = full_coverage(10)
    assert canonical_governed_paper_own_history_context(good, genesis_digest=GENESIS, horizon_ns=G + 10 * DAY) == good
    forged = replace(good.coverages[0], source_id="other")
    adjacent = coverage(FUNDING, ((G, G + DAY), (G + 2 * DAY, G + 3 * DAY)))
    adjacent = replace(adjacent, segments=(adjacent.segments[0], GovernedPaperOwnHistoryInterval(G + DAY, G + 2 * DAY)))
    for context, horizon, pattern in (
        (replace(good, coverages=(forged,)), G + 10 * DAY, "coverage_digest_mismatch$"),
        (good, G - 1, "coverage_published_after_the_horizon$"),
        (replace(good, coverages=(adjacent,)), G + 10 * DAY, "coverage_malformed:segments_not_ordered_disjoint$"),
    ):
        with pytest.raises(GovernedPaperOwnHistoryError, match=pattern):
            canonical_governed_paper_own_history_context(context, genesis_digest=GENESIS, horizon_ns=horizon)
    with pytest.raises(GovernedPaperOwnHistoryError, match="coverage_of_another_genesis$"):
        canonical_governed_paper_own_history_context(good, genesis_digest="b" * 64, horizon_ns=G + 10 * DAY)
    rec, evals, context = healthy(40)
    production = assemble(rec, evals=evals, context=context, table=GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE)
    assert production.table_id == "production" and production.transitions == ()  # no coverage: S_stability unproven
    assert {item.stability_status for item in production.readings} == {ST.UNPROVEN.value}
    with pytest.raises(GovernedPaperOwnHistoryError, match="test_only_lists_nothing$"):
        with own_history_table(GovernedPaperOwnHistoryTable("test_only", "TEST_ONLY_SYNTHETIC", ("x",), ())):
            oh.governed_paper_own_history_active_table()


# --- the engine record (schedule v10) on the lifecycle HOLD world ---------------------------------------------------------


@functools.cache
def hold_runs() -> tuple:
    """The HOLD world re-run under a schedule v9 and its schedule v10 twin: the same SYNTHETIC permissive bounds, every
    entry on the incubation basis inside one fill window (U5 covered), so the excursions open and close."""

    result, world = rmt.hold_v2()
    base = rmt.v7_schedule(world, rmt.whole_hold(0, 0))
    probe = simulate_historical_execution_governed_paper(
        result, expected_result_digest=result.result_digest, schedule=base
    )
    entries = tuple(sorted({item.decision_sequence for item in probe.intents}))
    v9 = replace(
        base,
        schema_version=V9,
        incubation_decision_sequences=entries,
        incubation_fill_windows=(HistoricalExecutionIncubationWindow(lifet.ANCHOR, lifet.HOLD_END),),
        incubation_kelly_covered=True,
    )
    v10 = replace(v9, schema_version=V10)
    derive = functools.partial(
        simulate_historical_execution_governed_paper_derivation, result, expected_result_digest=result.result_digest
    )
    return result, derive(schedule=v9), derive(schedule=v10), v10


LEDGERS = (
    "intents",
    "fills",
    "position_transitions",
    "fee_cashflows",
    "funding_cashflows",
    "valuations",
    "trades",
    "protective_attempts",
    "protective_obligations",
    "excursion_protections",
)


def test_schedule_v10_records_without_changing_one_economic_byte() -> None:
    _, v9, v10, _ = hold_runs()
    assert v9.own_history is None and v10.own_history is not None
    for name in LEDGERS:
        assert getattr(v9.outcome, name) == getattr(v10.outcome, name), name
    record_ = v10.own_history
    assert record_.nav_states and len(record_.nav_states) == len(v10.outcome.valuations)
    assert [state.nav for state in record_.nav_states] == [F(item.equity) for item in v10.outcome.valuations]


def test_the_engine_submission_boundary_follows_p4() -> None:  # FA-8, FA-9, FA-11, RD-11, RD-12
    _, _, v10, _ = hold_runs()
    outcome, record_ = v10.outcome, v10.own_history
    intents = {item.intent_id: item for item in outcome.intents}
    fills_by_order: dict[str, list] = {}
    for fill in outcome.fills:
        fills_by_order.setdefault(fill.intent_id, []).append(fill)
    decided = [item for item in record_.submissions if item.kind is HistoricalExecutionSubmissionKind.DECISION_INTENT]
    refused_at_decision = [
        item
        for item in outcome.fills
        if item.intent_id in intents
        and item.outcome is HistoricalExecutionFillOutcome.REJECTED
        and item.execution_time_ns is None
    ]
    admitted = [
        item
        for item in intents.values()
        if not any(fill in refused_at_decision for fill in fills_by_order[item.intent_id])
    ]
    assert len(decided) == len(admitted)  # a pre-submission refusal creates no observation (FA-8)
    for entry, intent in zip(decided, admitted, strict=True):
        assert (entry.submitted_ns, entry.submitted_phase) == (intent.decision_time_ns, DECISION)
        assert entry.requested == F(intent.requested_quantity)  # the clamped, grid-normalized request (FA-11)
        (fill,) = fills_by_order[intent.intent_id]
        if fill.outcome in (HistoricalExecutionFillOutcome.FILLED, HistoricalExecutionFillOutcome.PARTIALLY_FILLED):
            assert (entry.terminal, entry.filled, entry.terminal_ns) == (
                HistoricalExecutionSubmissionTerminal.EXECUTED,
                F(fill.filled_quantity),
                fill.execution_time_ns,
            )
    attempts = [
        item for item in record_.submissions if item.kind is HistoricalExecutionSubmissionKind.PROTECTIVE_ATTEMPT
    ]
    assert len(attempts) == len(outcome.protective_attempts)  # every attempt here passed its protective admission
    assert {item.submitted_phase for item in attempts} <= {1, 3}  # a scheduled evaluation or a fill continuation
    assert [item.sequence for item in record_.submissions] == list(range(len(record_.submissions)))
    assert len(record_.closed_trades) == len([item for item in outcome.trades if item.status.value == "CLOSED"])


def test_a_governed_fill_time_refusal_stays_in_the_population_as_zero() -> None:  # FA-9
    result, _, _, v10 = hold_runs()
    refused = replace(v10, cvar_bounds=rmt.whole_hold(0, F(10)))  # a unit CVaR exhausting the 5% budget at any fill
    derivation = simulate_historical_execution_governed_paper_derivation(
        result, expected_result_digest=result.result_digest, schedule=refused
    )
    rejected = [
        item
        for item in derivation.own_history.submissions
        if item.terminal is HistoricalExecutionSubmissionTerminal.REJECTED
    ]
    assert rejected and all(item.filled == 0 for item in rejected)
    reasons = {
        fill.reason for fill in derivation.outcome.fills if fill.outcome is HistoricalExecutionFillOutcome.REJECTED
    }
    assert "governed_paper_cvar_budget_exhausted_at_fill" in reasons


def test_the_valuation_path_values_every_mark_visibility_while_positioned() -> None:  # RD-10, C-1
    _, _, v10, _ = hold_runs()
    record_ = v10.own_history
    states = {(item.time_ns, item.phase) for item in record_.nav_states}
    marks = [item for item in record_.nav_points if (item.time_ns, item.phase) not in states]
    assert marks  # positioned intervals add the engine's own valuation at each mark visibility
    assert all(item.phase == 0 for item in marks)
    coordinates = [(item.time_ns, item.phase) for item in record_.nav_points]
    assert coordinates == sorted(coordinates)
    knowledge = [(item.knowledge_ns, item.knowledge_phase) for item in record_.nav_points]
    assert knowledge == sorted(knowledge)  # monotone: a known point implies every earlier one is known


def test_the_governed_run_has_one_typed_return_contract() -> None:  # CI-CODEQL-665
    result, _, v10, schedule = hold_runs()
    found = hee._governed_run(result, result.result_digest, schedule, record_decision_portfolio=True)
    assert type(found) is hee._GovernedRunResult
    assert found.outcome == v10.outcome and found.own_history == v10.own_history
    portfolio = simulate_historical_execution_governed_paper_decision_portfolio(
        result, expected_result_digest=result.result_digest, schedule=schedule
    )
    assert portfolio == v10.portfolio
    source = inspect.getsource(hee)
    assert "= _governed_run(" not in source.replace("found = _governed_run(", "")  # no positional unpacking anywhere
    for name in ("_Sharpe", "_Signal", "_Hit", "_Drawdown", "_Fill", "_Ehs", "_Alert", "_Snapshot"):
        assert getattr(oh, name).__dataclass_params__.frozen  # every derivation result is a fixed typed contract


def test_the_recorder_has_one_owner() -> None:  # CODEQL-666
    base = inspect.getsource(hee._Simulation.__init__)
    governed = inspect.getsource(hee._GovernedPaperSimulation.__init__)
    stress = inspect.getsource(hee._StressSimulation.__init__)
    assert base.count("self.own_history") == 1
    assert "self.own_history" not in governed and "self.own_history" not in stress
    assert "own_history=schedule.schema_version" in governed  # the subclass only asks the base for it


# --- the exact allocation consumer (C-7, R-1) -----------------------------------------------------------------------------


def candidate(edge: str = EDGE, **changes: object) -> GovernedPaperAllocationExactCandidate:
    values: dict[str, object] = {
        "edge_id": edge,
        "activation": GovernedPaperAllocationActivation.PASS,
        "ehs_at_least_0_30": True,
        "sharpe_30d_defined": True,
        "boost": GovernedPaperAllocationCondition.FALSE,
        "reading_reason": "synthetic",
    }
    values.update(changes)
    return GovernedPaperAllocationExactCandidate(**values)  # type: ignore[arg-type]


def test_the_exact_allocation_follows_section_4_1_on_decided_facts() -> None:
    eligibility = GovernedPaperAllocationEligibility
    fail = derive_governed_paper_allocation_exact((candidate(activation=GovernedPaperAllocationActivation.FAIL),))
    assert (fail.status, fail.weights[0].eligibility) == (
        GovernedPaperAllocationStatus.NO_ALLOCATION,
        eligibility.NON_MEMBER,
    )
    disabled = derive_governed_paper_allocation_exact((candidate(ehs_at_least_0_30=False),))
    assert disabled.weights[0].reason == "edge_health_score_below_0_30_disabled"
    for changes, reason in (
        ({"activation": GovernedPaperAllocationActivation.UNKNOWN}, "activation_unproven"),
        ({"ehs_at_least_0_30": None}, "edge_health_score_undefined"),
        ({"sharpe_30d_defined": False}, "sharpe_30d_undefined"),
    ):
        blocked = derive_governed_paper_allocation_exact((candidate(**changes),))
        assert (blocked.status, blocked.weights[0].reason) == (GovernedPaperAllocationStatus.BLOCKED, reason)
    two = derive_governed_paper_allocation_exact((candidate(), candidate("other")))
    assert (two.status, two.reason) == (
        GovernedPaperAllocationStatus.BLOCKED,
        "r1_irrational_shares_of_two_or_more_members_pending_human_decision",
    )
    with pytest.raises(GovernedPaperAllocationError, match="candidate_edge_id_duplicated$"):
        derive_governed_paper_allocation_exact((candidate(), candidate()))


def test_the_exact_timeline_reads_a_rebalance_only_while_the_state_is_proven_unchanged() -> None:
    rebalances = tuple((G + index * DAY, (candidate(),), G + index * DAY + 12 * HOUR, 0) for index in range(3))
    timeline = derive_governed_paper_allocation_exact_timeline(
        genesis_digest=GENESIS, candidate_edge_ids=(EDGE,), start_ns=G, horizon_ns=G + 3 * DAY, rebalances=rebalances
    )
    inside = governed_paper_allocation_exact_reading_at(timeline, edge_id=EDGE, time_ns=G + DAY + HOUR)
    outside = governed_paper_allocation_exact_reading_at(timeline, edge_id=EDGE, time_ns=G + DAY + 13 * HOUR)
    assert (inside.eligibility, inside.weight) == (GovernedPaperAllocationEligibility.MEMBER, "2/5")
    assert (outside.eligibility, outside.reason) == (
        GovernedPaperAllocationEligibility.UNKNOWN,
        "edge_state_not_proven_unchanged_since_the_rebalance",
    )
    with pytest.raises(GovernedPaperAllocationError, match="exact_rebalances_not_the_utc_midnights_of_the_horizon$"):
        derive_governed_paper_allocation_exact_timeline(
            genesis_digest=GENESIS,
            candidate_edge_ids=(EDGE,),
            start_ns=G,
            horizon_ns=G + 3 * DAY,
            rebalances=rebalances[:2],
        )


# --- U1-U4 inside the incubation authority (C-6) ---------------------------------------------------------------------------


def selecting(covered: tuple[str, ...]) -> GovernedPaperIncubationContext:
    """An ACTIVE SYNTHETIC record of the incubation tests' 200-day key selecting ``covered``."""

    rec = iat.record(covered=covered)
    digest = governed_paper_incubation_record_digest(rec)
    bases = tuple(iat.basis(kind, ((iat.S, iat.X),), digest=digest) for kind in iat.K)
    return iat.context((iat.approval(0, rec),), bases)


def test_u1_to_u4_graduate_irreversibly_and_legacy_records_keep_their_rule() -> None:  # C-6
    with iat.table(iat.TEST_TABLE):
        legacy = iat.derive(selecting(("U1",)))
        assert legacy.graduation_ns is None and legacy.schema != GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA
        ends: dict[str, int | None] = {"U1": iat.S + 30 * DAY, "U2": None, "U3": iat.S + 5 * DAY, "U4": None}
        graduated = iat.derive(selecting(("U1", "U3")), reading_completions=ends)
        assert graduated.schema == GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA
        assert (graduated.graduation_ns, graduated.final_state) == (
            iat.S + 30 * DAY,
            GovernedPaperIncubationState.GRADUATED,
        )
        assert iat.state(graduated, iat.S + 30 * DAY) is GovernedPaperIncubationState.GRADUATED  # irreversible
        assert iat.derive(selecting(("U1", "U2")), reading_completions=ends).graduation_ns is None  # U2 never completes
        with pytest.raises(GovernedPaperIncubationError, match="reading_completions_malformed$"):
            iat.derive(selecting(("U1",)), reading_completions={"U1": 1})
        instant = iat.S + DAY
        coverage_of = functools.partial(
            governed_paper_incubation_reading_coverage,
            graduated,
            state=GovernedPaperIncubationState.ACTIVE,
            instant=instant,
        )
        cov = GovernedPaperIncubationCoverage
        assert coverage_of(reading_id="U1", completed_ns=ends["U1"], insufficient=True) is cov.COLD_START_EXCEPTED
        assert coverage_of(reading_id="U1", completed_ns=ends["U1"], insufficient=False) is cov.ORDINARY  # unproven
        assert coverage_of(reading_id="U3", completed_ns=instant, insufficient=True) is cov.COVERAGE_ENDED
        assert coverage_of(reading_id="U2", completed_ns=None, insufficient=True) is cov.NOT_COVERED  # not selected
        held = governed_paper_incubation_reading_coverage(
            graduated,
            reading_id="U1",
            state=GovernedPaperIncubationState.HOLD,
            instant=instant,
            completed_ns=None,
            insufficient=True,
        )
        assert held is cov.NOT_COVERED
