"""Stateless builders of SYNTHETIC, TEST_ONLY worlds for the own-history tests (not a test module, nothing is collected here).

A world is one lineage that trades one funding window at a time: the price of window ``j`` holds from 1 s after the window
opens, the decision on the final rate of window ``k`` comes ``settle_delay_ns`` (10 s) into window ``k + 1``, and its book is
visible 21 s after it. The builders are pure functions of frozen values; what they remember is the value itself.
"""

from __future__ import annotations

import functools
from collections.abc import Iterable
from dataclasses import dataclass, replace
from fractions import Fraction

import pytest

from crypto_core.data.requirements import data_requirement_registry_digest
from crypto_core.validation import governed_paper_own_history_source as source
from crypto_core.validation.governed_paper_own_history import (
    GovernedPaperOwnHistoryEvidence,
    derive_governed_paper_own_history,
)
from crypto_core.validation.governed_paper_own_history_source import (
    GovernedPaperOwnHistoryApprovalKind,
    GovernedPaperOwnHistoryApprovalTable,
    GovernedPaperOwnHistoryCapture,
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistoryLineage,
    GovernedPaperOwnHistoryQualification,
    GovernedPaperOwnHistorySeries,
    build_governed_paper_own_history_capture,
    build_governed_paper_own_history_qualification,
    governed_paper_own_history_coverage,
)
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionAdmissionSchedule,
    HistoricalExecutionAdmissionWindow,
    HistoricalExecutionCvarBound,
    HistoricalExecutionDepthCap,
    HistoricalExecutionEconomicsResult,
    HistoricalExecutionExposureEnvelope,
    HistoricalExecutionGovernedPaperOutcome,
    HistoricalExecutionIncubationWindow,
    HistoricalExecutionLiquidityWindow,
    HistoricalExecutionProtectivePlan,
    HistoricalExecutionProtectiveWindow,
    HistoricalExecutionReferenceAdv,
    HistoricalExecutionSide,
    build_historical_execution_economics,
    simulate_historical_execution_governed_paper,
)
from crypto_core.validation.historical_ohlc_bar_archive import (
    HistoricalOhlcPriceSemantics,
    build_historical_ohlc_bar_archive,
)
from crypto_core.validation.historical_pit_dataset import (
    HistoricalPitValue,
    build_historical_pit_dataset,
    build_historical_pit_record,
)
from crypto_core.validation.historical_position_management_policy import build_historical_position_management_policy_v3

try:  # the module objects pytest collects (basename import), so their one authority chain is shared
    import test_historical_execution_protective_lifecycle as lifet
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_historical_execution_protective_lifecycle as lifet

F = Fraction
d = lifet.d
SECOND, MINUTE, HOUR, DAY = lifet.SECOND, lifet.MINUTE, lifet.HOUR, lifet.DAY
WINDOW = 8 * HOUR
G = lifet.ANCHOR  # SYNTHETIC: a UTC midnight, the genesis
DECISION_AT = 10 * SECOND  # SYNTHETIC: the offset into a window at which the final rate of the one before is published
CARRY, FADE, FLAT = "0.000200000000000000", "-0.000200000000000000", "0.000010000000000000"  # short, long, exit
STEADY = ("0.000101000000000000", "0.000049900000000000")  # an entry and an exit rate that vary little
TEST_ONLY = GovernedPaperOwnHistoryApprovalKind.TEST_ONLY_SYNTHETIC
TEST_TABLE = GovernedPaperOwnHistoryApprovalTable("test_only", TEST_ONLY, (), ())


def decision_ns(k: int) -> int:
    """The instant of the decision on the final rate of window ``k``."""

    return G + (k + 1) * WINDOW + DECISION_AT


@dataclass(frozen=True)
class World:
    """One SYNTHETIC lineage. ``prices[j]`` and ``rates[j]`` belong to window ``j``; the last value repeats."""

    days: int
    rates: tuple[str, ...] = (FLAT,)
    prices: tuple[Fraction, ...] = (F(100),)
    quantity: Fraction = F(7)  # 7 percent of the initial equity at 100, inside the incubation envelope
    lookback: int = 1
    depth: Fraction = F(10**6)
    depths: tuple[tuple[int, Fraction], ...] = ()  # the depth of the book in these windows
    no_book: frozenset[int] = frozenset()  # windows without a book
    no_mark: frozenset[int] = frozenset()  # windows without a mark
    extra_marks: tuple[tuple[int, Fraction], ...] = ()  # (event instant, price), visible 1 s later
    late_marks: tuple[tuple[int, int, Fraction], ...] = ()  # (event instant, instant of its publication, price)
    extra_books: tuple[tuple[int, Fraction, Fraction], ...] = ()  # (event instant, mid, depth), visible 1 s later
    atr: Fraction = F(10)
    latency_ns: int = 100_000_000  # SYNTHETIC 100 ms
    initial_equity: int = 10_000
    settle_delay_ns: int = DECISION_AT  # from the end of a window to the publication of its final rate
    published: tuple[
        tuple[int, int], ...
    ] = ()  # (window, instant): these final rates are published at their own instant
    delay_limit_ns: int = 5 * MINUTE  # how long an order waits for a book
    unread: bool = (
        False  # records and values that nothing may read: a mark and a rate never final, a second value of a rate
    )

    @property
    def windows(self) -> int:
        return self.days * 3

    @property
    def end_ns(self) -> int:
        return G + self.days * DAY

    def price(self, j: int) -> Fraction:
        return self.prices[min(j, len(self.prices) - 1)]


def _record(  # noqa: ANN202, PLR0913
    series: str, key: str, sequence: int, event: int, delay: int, values: dict[str, str], *, final: bool = True
):
    return build_historical_pit_record(
        series_id=series,
        data_requirement_key=key,
        instrument=lifet.INS,
        sequence_id=sequence,
        event_time_ns=event,
        available_at_ns=event + delay,
        finalized_at_ns=event + delay if final else None,
        revision_vintage_id=None,
        values=tuple(HistoricalPitValue(name, value) for name, value in sorted(values.items())),
    )


def records_of(world: World) -> tuple:
    rows, published = [], dict(world.published)
    second = {"a_second_value": d(F(1, 2))} if world.unread else {}
    for k in range(world.windows):
        rate = world.rates[min(k, len(world.rates) - 1)]
        event = G + k * WINDOW
        rows.append(
            _record(
                "funding-final",
                "funding_rate",
                k,
                event,
                published.get(k, event + WINDOW + world.settle_delay_ns) - event,
                {"funding_rate": rate, **second},
            )
        )
    marks = [(G + j * WINDOW + SECOND, world.price(j)) for j in range(world.windows + 1) if j not in world.no_mark]
    drafts = {G + WINDOW + HOUR: F(500)} if world.unread else {}
    prompt = [(event, event + SECOND, price) for event, price in (*marks, *world.extra_marks, *drafts.items())]
    for sequence, (event, known, price) in enumerate(sorted([*prompt, *world.late_marks])):
        values = {"mark_price": d(price)}
        rows.append(_record("mark", "mark_price", sequence, event, known - event, values, final=event not in drafts))
    if world.unread:
        event = G + world.windows * WINDOW
        rows.append(
            _record("funding-final", "funding_rate", world.windows, event, 1, {"funding_rate": CARRY}, final=False)
        )
    depths = dict(world.depths)
    books = [
        (G + j * WINDOW + world.settle_delay_ns + 20 * SECOND, world.price(j), depths.get(j, world.depth))
        for j in range(world.windows + 1)
        if j not in world.no_book
    ]
    books += world.extra_books
    for sequence, (event, mid, depth) in enumerate(sorted(books)):
        values = lifet.book_at(mid, half_spread=F(1, 100), depth=depth)
        rows.append(_record("book", "order_book", sequence, event, SECOND, values))
    return tuple(rows)


@functools.cache
def dataset_and_run(world: World):  # noqa: ANN201
    manifest, admission, registry = lifet._chain()  # noqa: SLF001 - the one EF-1 to EF-4 chain of the engine tests
    dataset = build_historical_pit_dataset(
        manifest,
        expected_source_manifest_digest=manifest.source_packet_evidence_digest,
        expected_data_requirement_registry_digest=data_requirement_registry_digest(registry),
        dataset_id="dataset-own-history",
        correlation_id="corr-1",
        source_reference="archive:history",
        rights_status="own_research",
        rights_reference="license-1",
        records=records_of(world),
    )
    run = lifet.runt.decision_run(
        dataset,
        lifet.bind.executable_binding(admission, binding_id="binding-1"),
        instrument=lifet.INS,
        evaluation_start_ns=G,
        evaluation_end_ns=world.end_ns,
        parameter_assignment=lifet.prof.params(n=str(world.lookback), unit=d(world.quantity)),
    )
    return lifet.econ.World(run, dataset, registry)


@functools.cache
def result_of(world: World) -> HistoricalExecutionEconomicsResult:
    w = dataset_and_run(world)
    policy = lifet.polt.cited_policy(
        latency_ns=world.latency_ns,
        max_execution_delay_ns=world.delay_limit_ns,
        max_mark_staleness_ns=9 * HOUR,
        funding_interval_ns=WINDOW,
        initial_equity=d(world.initial_equity),
    )
    management = build_historical_position_management_policy_v3(
        policy_id="pm-policy-own-history",
        policy_version="synthetic-1",
        instrument=lifet.INS,
        atr_bar_price_semantics=HistoricalOhlcPriceSemantics.MARK_PRICE,
        atr_max_bar_age_ns=8 * HOUR,
    )
    bars = tuple(lifet.bar(k, true_range=world.atr) for k in range(-24, world.days * 6 + 1))
    archive = build_historical_ohlc_bar_archive(archive_id="ohlc-own-history", source=lifet.ohlc_source(), bars=bars)
    return build_historical_execution_economics(
        w.run,
        expected_run_digest=w.run.run_digest,
        economics_policy=policy,
        expected_economics_policy_digest=policy.policy_digest,
        economics_approval=lifet.econ.approval(w, policy),
        result_id="result-own-history",
        correlation_id="corr-1",
        position_management=lifet.pm_inputs(w, policy=management, archive=archive),
    )


def schedule_of(world: World, **changes: object) -> HistoricalExecutionAdmissionSchedule:
    """A SYNTHETIC schedule v12 that admits every entry on the incubation basis and declares no protective trigger."""

    end = world.end_ns
    books = sorted(item.record_digest for item in dataset_and_run(world).dataset.records if item.series_id == "book")
    values: dict[str, object] = {
        "schema_version": HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
        "schedule_id": "own-history-schedule",
        "windows": tuple(  # one a day, as the cycles of a sealed lineage add them
            HistoricalExecutionAdmissionWindow(G + day * DAY, G + (day + 1) * DAY, d(10**6), d(10**6), d(10**8))
            for day in range(world.days)
        ),
        "invalidated_from_ns": None,
        "protective_windows": (HistoricalExecutionProtectiveWindow(G, end + DAY, "a" * 64),),
        "exposure_envelopes": (HistoricalExecutionExposureEnvelope(G, end, "1"),),
        "depth_caps": tuple(
            HistoricalExecutionDepthCap(record, side, str(10**9))
            for record in books
            for side in (HistoricalExecutionSide.BUY, HistoricalExecutionSide.SELL)
        ),
        "cvar_bounds": (HistoricalExecutionCvarBound(G, end, "0", "0"),),
        "incubation_decision_sequences": tuple(range(len(dataset_and_run(world).run.decisions))),
        "incubation_fill_windows": (HistoricalExecutionIncubationWindow(G, end),),
        "incubation_kelly_covered": True,
        "protective_plan": HistoricalExecutionProtectivePlan(
            triggers=(),
            state_steps=(),
            reference_advs=(HistoricalExecutionReferenceAdv(G, "4800", "b" * 64),),
            liquidity_windows=(HistoricalExecutionLiquidityWindow(G, end + DAY, "c" * 64),),
            request_bounds=(),
        ),
    }
    refused = tuple(changes.get("entry_refused_decision_sequences", ()))  # type: ignore[arg-type]
    values["incubation_decision_sequences"] = tuple(
        item
        for item in values["incubation_decision_sequences"]
        if item not in refused  # type: ignore[union-attr]
    )
    values.update(changes)
    return HistoricalExecutionAdmissionSchedule(**values)  # type: ignore[arg-type]


def outcome_of(world: World, **changes: object) -> HistoricalExecutionGovernedPaperOutcome:
    result = result_of(world)
    outcome = simulate_historical_execution_governed_paper(
        result, expected_result_digest=result.result_digest, schedule=schedule_of(world, **changes)
    )
    assert outcome.simulated is True, outcome.reason_codes
    return outcome


# --- the lineage and its admitted source --------------------------------------------------------------------------------------


def lineage_of(world: World, **changes: object) -> GovernedPaperOwnHistoryLineage:
    """The lineage a verified genesis of this world would name (its digests of other authorities are SYNTHETIC)."""

    run, result = dataset_and_run(world).run, result_of(world)
    values: dict[str, object] = {
        "genesis_digest": "1" * 64,
        "genesis_start_ns": G,
        "sleeve_id": "sleeve-own",
        "edge_id": "variant-own",
        "instrument": run.instrument,
        "initial_equity": d(world.initial_equity),
        "strategy_spec_digest": run.strategy_spec_digest,
        "executable_binding_digest": run.executable_binding_digest,
        "profile_semantics_digest": run.profile_semantics_digest,
        "parameter_assignment_digest": run.parameter_assignment_digest,
        "economics_policy_digest": result.economics_policy_digest,
        "equity_basis_policy_digest": "2" * 64,
        "lifecycle_subject_digest": "3" * 64,
        "lifecycle_genesis_digest": "6" * 64,
        "paper_admission_digest": "4" * 64,
        "walk_forward_evidence_digest": "5" * 64,
    }
    values.update(changes)
    return GovernedPaperOwnHistoryLineage(**values)  # type: ignore[arg-type]


def qualification_of(
    lineage: GovernedPaperOwnHistoryLineage, **changes: object
) -> GovernedPaperOwnHistoryQualification:
    values: dict[str, object] = {
        "qualification_id": "synthetic-source-1",
        "revision": "1",
        "provider": "synthetic-provider",
        "exchange": "synthetic-exchange",
        "instrument": lineage.instrument,
        "funding_series_id": "funding-final",
        "mark_series_id": "mark",
        "order_book_series_id": "book",
        "profile_id": "passive_funding_carry.v1",
        "profile_semantics_digest": lineage.profile_semantics_digest,
        "executable_binding_digest": lineage.executable_binding_digest,
        "approval_kind": TEST_ONLY,
        "approver_reference": "test-only",
        "approval_time_ns": G - DAY,
    }
    values.update(changes)
    return build_governed_paper_own_history_qualification(**values)  # type: ignore[arg-type]


Segment = tuple[GovernedPaperOwnHistorySeries, int, int, int]  # series, start, end, known from


def capture_of(
    records: tuple, qualification: GovernedPaperOwnHistoryQualification, segments: tuple[Segment, ...]
) -> GovernedPaperOwnHistoryCapture:
    names = {
        GovernedPaperOwnHistorySeries.FUNDING: qualification.funding_series_id,
        GovernedPaperOwnHistorySeries.MARK: qualification.mark_series_id,
        GovernedPaperOwnHistorySeries.ORDER_BOOK: qualification.order_book_series_id,
    }
    found = tuple(
        governed_paper_own_history_coverage(
            records,
            series=series,
            series_id=names[series],
            instrument=qualification.instrument,
            start_ns=start,
            end_ns=end,
            known_from_ns=known,
        )
        for series, start, end, known in sorted(segments, key=lambda item: item[3])
    )
    return build_governed_paper_own_history_capture(
        capture_id="synthetic-capture-1", qualification_digest=qualification.qualification_digest, segments=found
    )


def live_segments(start_ns: int, end_ns: int) -> tuple[Segment, ...]:
    """One live capture of all three series: known as it runs."""

    return tuple((series, start_ns, end_ns, start_ns) for series in GovernedPaperOwnHistorySeries)


def daily_segments(world: World) -> tuple[Segment, ...]:
    """A live capture that adds one day of all three series at a time."""

    return tuple(item for day in range(-1, world.days) for item in live_segments(G + day * DAY, G + (day + 1) * DAY))


def context_of(world: World, segments: tuple[Segment, ...], **changes: object) -> GovernedPaperOwnHistoryContext:
    """A TEST_ONLY source over ``world`` that covers exactly ``segments``."""

    qualification = qualification_of(lineage_of(world), **changes)
    capture = capture_of(dataset_and_run(world).dataset.records, qualification, segments)
    return GovernedPaperOwnHistoryContext(qualification=qualification, capture=capture)


@functools.cache
def full_context(world: World) -> GovernedPaperOwnHistoryContext:
    """A TEST_ONLY source that proves every publication of ``world`` from a day before its genesis on."""

    return context_of(world, live_segments(G - DAY, world.end_ns))


# --- the measured history -----------------------------------------------------------------------------------------------------


def arguments_of(world: World, outcome: object) -> dict[str, object]:
    result = result_of(world)
    return {
        "lineage": lineage_of(world),
        "lifecycle": (),
        "result": result,
        "expected_result_digest": result.result_digest,
        "outcome": outcome,
        "dataset": dataset_and_run(world).dataset,
    }


def history_over(
    world: World, context: GovernedPaperOwnHistoryContext, outcome: object
) -> GovernedPaperOwnHistoryEvidence:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(source, "_APPROVAL_TABLE", TEST_TABLE)
        return derive_governed_paper_own_history(context, **arguments_of(world, outcome))  # type: ignore[arg-type]


def derived(
    world: World, context: GovernedPaperOwnHistoryContext | None = None, **changes: object
) -> GovernedPaperOwnHistoryEvidence:
    """The own history of ``world`` under the test-only approval table (default: a source that covers all of it)."""

    outcome = outcome_of(world, **changes)
    return history_over(world, full_context(world) if context is None else context, outcome)


# --- shapes of worlds ---------------------------------------------------------------------------------------------------------


def trading(
    days: int, trips: Iterable[tuple[int, object]], *, rates: tuple[str, str] = (CARRY, FLAT), **changes: object
) -> World:
    """A lineage that shorts at decision ``k`` and exits at decision ``k + 1`` for every ``(k, move)`` of ``trips``, each
    earning ``move`` per unit before fees and funding; between trips the price is 100 and the edge is flat. ``rates`` are
    the final rates of an entry and of every other window."""

    carry, rest = rates
    path, prices = [rest] * (days * 3), [F(100)] * (days * 3 + 2)
    for k, move in trips:
        path[k] = carry
        prices[k + 2] = 100 - F(move)  # type: ignore[arg-type]
    return World(days=days, rates=tuple(path), prices=tuple(prices), **changes)  # type: ignore[arg-type]


def every_other(first: int, count: int, *moves: object) -> tuple[tuple[int, object], ...]:
    """``count`` back-to-back trips from decision ``first`` on, their moves repeating ``moves``."""

    return tuple((first + 2 * index, moves[index % len(moves)]) for index in range(count))


__all__ = [
    "CARRY",
    "DAY",
    "DECISION_AT",
    "F",
    "FADE",
    "FLAT",
    "G",
    "HOUR",
    "MINUTE",
    "SECOND",
    "STEADY",
    "TEST_ONLY",
    "TEST_TABLE",
    "WINDOW",
    "World",
    "arguments_of",
    "capture_of",
    "context_of",
    "d",
    "daily_segments",
    "dataset_and_run",
    "decision_ns",
    "derived",
    "every_other",
    "full_context",
    "history_over",
    "lineage_of",
    "live_segments",
    "outcome_of",
    "qualification_of",
    "replace",
    "result_of",
    "schedule_of",
    "trading",
]
