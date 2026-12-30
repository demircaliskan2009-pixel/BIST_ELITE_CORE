"""The engine's unified protective lifecycle: policy v3's trailing stop, and schedule v11's position schedule from obligation
to fill (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1).

Every world, price, quantity, reading and approval here is SYNTHETIC and TEST_ONLY, and every declared plan is a stated fact:
the governance that must prove such facts is tested where it is built. Instants are written as offsets from the opening fill.
WC-nn and T/R/E-nn name the cases and requirements of
``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md``.
"""

from __future__ import annotations

import ast
import contextlib
import functools
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import pytest

from crypto_core.validation import historical_execution_economics as engine
from crypto_core.validation import historical_protective_lifecycle as lifecycle_module
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_PROTECTIVE_PLAN_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION,
    HistoricalExecutionAdmissionSchedule,
    HistoricalExecutionAdmissionWindow,
    HistoricalExecutionCvarBound,
    HistoricalExecutionDepthCap,
    HistoricalExecutionEconomicsError,
    HistoricalExecutionExposureEnvelope,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionFlattenWindow,
    HistoricalExecutionIncubationWindow,
    HistoricalExecutionLiquidityWindow,
    HistoricalExecutionProofOrder,
    HistoricalExecutionProtectivePlan,
    HistoricalExecutionProtectiveTriggerKind,
    HistoricalExecutionProtectiveWindow,
    HistoricalExecutionReferenceAdv,
    HistoricalExecutionRequestBound,
    HistoricalExecutionRiskStateStep,
    HistoricalExecutionScheduleEventKind,
    HistoricalExecutionSide,
    HistoricalExecutionSplittingGate,
    HistoricalExecutionTriggerProof,
    canonical_historical_execution_admission_schedule,
    historical_execution_admission_schedule_to_dict,
    historical_execution_economics_from_payload,
    historical_execution_economics_to_dict,
    historical_execution_governed_paper_outcome_digest,
    historical_execution_governed_paper_outcome_to_dict,
    historical_execution_governed_paper_prefix_digest,
    simulate_historical_execution_governed_paper,
    verify_historical_execution_economics,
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
from crypto_core.validation.historical_position_management_policy import (
    TIGHTENING_DEC9_READING_V1,
    HistoricalProtectiveObligationKind,
    build_historical_position_management_policy_v2,
    build_historical_position_management_policy_v3,
)

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import test_historical_execution_protective_lifecycle as lifet
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_historical_execution_protective_lifecycle as lifet

F = Fraction
d = lifet.d
SECOND, MINUTE, HOUR, DAY = lifet.SECOND, lifet.MINUTE, lifet.HOUR, lifet.DAY
V11 = HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION
OUTCOME_V6 = HISTORICAL_EXECUTION_PROTECTIVE_PLAN_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
T0 = lifet.book_visible(32)  # the opening fill of the first decision
UNIT = F(1, 10**18)
BUY, SELL = HistoricalExecutionSide.BUY, HistoricalExecutionSide.SELL
FILLED, PARTIAL = HistoricalExecutionFillOutcome.FILLED, HistoricalExecutionFillOutcome.PARTIALLY_FILLED
REJECTED = HistoricalExecutionFillOutcome.REJECTED
BEFORE, AFTER = HistoricalExecutionProofOrder.BEFORE_FILLS, HistoricalExecutionProofOrder.AFTER_FILLS
UNPROVEN = HistoricalExecutionProofOrder.UNPROVEN
KIND = HistoricalProtectiveObligationKind
KS4, SS4, KS3, SS3 = KIND.KS4_FLATTEN, KIND.SS4_FLATTEN, KIND.KS3_CLOSE, KIND.SS3_CLOSE
KS2, SS2 = KIND.KS2_REDUCE, KIND.SS2_REDUCE
EVENT = HistoricalExecutionScheduleEventKind
GATE = HistoricalExecutionSplittingGate
REFUSED = "governed_paper_protective_refused"

LONG, SHORT = "LONG", "SHORT"
SIDES = (LONG, SHORT)


def remembered(function: Callable) -> Callable:
    """``function``, a pure re-proof of frozen objects, remembered by their IDENTITY: a forgery is another object and is
    proven in full. The objects are kept alive, so no identity is ever reused."""

    found: dict[tuple[int, ...], tuple[tuple, object]] = {}

    def call(*arguments: object) -> object:
        key = tuple(id(item) for item in arguments)
        if key not in found:
            found[key] = (arguments, function(*arguments))  # a raising call is never remembered
        return found[key][1]

    return call


BASELINE_PROOF = remembered(engine._governed_baseline)  # noqa: SLF001 - the engine's re-proof of one economics result
ECONOMICS_PROOF = remembered(engine.verify_historical_execution_economics)  # its rebuild, which the sources ask for too


@contextlib.contextmanager
def remembered_proofs() -> Iterator[None]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(engine, "_governed_baseline", BASELINE_PROOF)
        patch.setattr(engine, "verify_historical_execution_economics", ECONOMICS_PROOF)
        yield


@pytest.fixture(autouse=True, scope="module")
def _remembered_proofs() -> Iterator[None]:
    with remembered_proofs():
        yield


def sign_of(side: str) -> int:
    return 1 if side == LONG else -1


@dataclass(frozen=True)
class Book:
    """One SYNTHETIC top-of-book observation, visible ``at`` ns after the opening fill and observed ``age`` ns earlier."""

    at: int
    depth: Fraction = F(10**6)  # on both sides; the fill model takes at most 2% of it
    mid: Fraction = F(100)
    half_spread: Fraction = F(1, 100)
    age: int = SECOND
    # A depth-50 tip (``Small.deep``) only: further quantity within 5 bps of the mid, and whether its 50 levels reach
    # beyond those 5 bps, without which its depth is a lower bound.
    inner: Fraction = F(0)
    covered: bool = True


@dataclass(frozen=True)
class Small:
    """One SYNTHETIC excursion of ``quantity`` units that opens at exactly 100 with a 4 h ATR of ``atr``.

    ``marks`` are ``(observed at, price)``, visible 1 s later, or after a third entry; quarter-hour marks of 100 keep the
    valuations fresh and never move a favourable reference. The first decision opens it; ``rates`` drives the later ones.
    """

    side: str = LONG
    quantity: Fraction = F(10)
    books: tuple[Book, ...] = ()
    marks: tuple[tuple, ...] = ()
    atr: Fraction = F(4, 5)
    hours: int = 4  # the evaluation end, after the opening decision's settlement
    rates: tuple[str, ...] = ()  # the final rates after the opening one (default: unchanged, so every decision holds)
    quiet: tuple[int, int] = (0, 0)  # no quarter-hour mark is observed inside [from, to), as offsets
    management: str = "v3"
    deep: bool = False  # every book is a depth-50 tip, as the depth index reads them

    @property
    def end(self) -> int:
        return lifet.ANCHOR + (8 + self.hours) * HOUR


def opening_mid(side: str) -> Fraction:
    """The mid whose opening fill, 5 bps beyond it, is exactly 100 on the price grid."""

    return F(round(F(100) / (1 + sign_of(side) * F(5, 10_000)) * 10**18), 10**18)


def book_values(book: Book, *, deep: bool = False) -> dict[str, str]:
    values = lifet.book_at(book.mid, half_spread=book.half_spread, depth=book.depth)
    if not deep:
        return values
    tick = F(1, 1000)
    beyond = max(book.half_spread, F(int(book.mid * F(6, 10_000) * 1000), 1000))  # past 5 bps of the mid
    offsets = [(beyond + tick * index, F(1)) for index in range(1, 50)]
    if not book.covered:  # every level stays inside 5 bps
        offsets = [(book.half_spread + F(index, 10**6), UNIT) for index in range(1, 50)]
    if book.inner:
        offsets[0] = (book.half_spread + F(1, 10**6) / 2, book.inner)
    for side, sign in (("bid", -1), ("ask", 1)):
        for index, (offset, quantity) in enumerate([(book.half_spread, book.depth), *offsets], start=1):
            values[f"{side}_{index:02d}_price"] = d(book.mid + sign * offset)
            values[f"{side}_{index:02d}_quantity"] = d(quantity)
    return values


@functools.cache
def small_world(small: Small, unit: Fraction | None = None) -> object:
    """The archive of ``small`` and a run over it that trades ``unit``: by default ``small.quantity``, which the archive is
    made for."""

    held = lifet.NEGATIVE if small.side == LONG else lifet.POSITIVE
    settlements = 1 + small.hours // 8 + 1
    rates = [held, *small.rates]
    rates += [held] * (settlements - len(rates))
    rows = []
    for k, rate in enumerate(rates):
        visible = lifet.ANCHOR + (k + 1) * lifet.FUNDING + lifet.PUBLISHED
        rows.append(
            build_historical_pit_record(
                series_id="funding-final",
                data_requirement_key="funding_rate",
                instrument=lifet.INS,
                sequence_id=k,
                event_time_ns=lifet.ANCHOR + k * lifet.FUNDING,
                available_at_ns=visible,
                finalized_at_ns=visible,
                revision_vintage_id=None,
                values=(HistoricalPitValue("funding_rate", rate),),
            )
        )
    slots = (8 + small.hours) * 4 + 1
    low, high = (T0 + offset for offset in small.quiet)
    marks = [(lifet.slot(j), F(100), SECOND) for j in range(slots) if not low <= lifet.slot(j) < high]
    marks = sorted(marks + [(T0 + at, price, *(delay or (SECOND,))) for at, price, *delay in small.marks])
    record = lifet.econ._record  # noqa: SLF001
    for sequence, (event, price, delay) in enumerate(marks):
        rows.append(record("mark", "mark_price", sequence, event, {"mark_price": d(price)}, delay, delay))
    opening = Book(0, small.quantity * 100, opening_mid(small.side))
    for sequence, book in enumerate(sorted((opening, *small.books), key=lambda item: (item.at - item.age, item.at))):
        values, event = book_values(book, deep=small.deep), T0 + book.at - book.age
        rows.append(record("book", "order_book", sequence, event, values, book.age, book.age))
    manifest, admission, registry = lifet._chain()  # noqa: SLF001
    dataset = build_historical_pit_dataset(
        manifest,
        expected_source_manifest_digest=manifest.source_packet_evidence_digest,
        expected_data_requirement_registry_digest=lifet.data_requirement_registry_digest(registry),
        dataset_id="dataset-protective-plan",
        correlation_id="corr-1",
        source_reference="archive:history",
        rights_status="own_research",
        rights_reference="license-1",
        records=tuple(rows),
    )
    run = lifet.runt.decision_run(
        dataset,
        lifet.bind.executable_binding(admission, binding_id="binding-1"),
        instrument=lifet.INS,
        evaluation_start_ns=lifet.ANCHOR,
        evaluation_end_ns=small.end,
        parameter_assignment=lifet.prof.params(n="1", unit=d(small.quantity if unit is None else unit)),
    )
    return lifet.econ.World(run, dataset, registry)


@functools.cache
def economics_policy():  # noqa: ANN201
    return lifet.polt.cited_policy(
        latency_ns=100_000_000,  # SYNTHETIC 100 ms
        max_execution_delay_ns=5 * MINUTE,
        max_mark_staleness_ns=HOUR,
        funding_interval_ns=lifet.FUNDING,
        initial_equity=d(10_000_000),  # SYNTHETIC: every quantity here stays far below every exposure bound
    )


@functools.cache
def management_policy(version: str):  # noqa: ANN201
    common = {
        "policy_id": "pm-policy-plan",
        "policy_version": "synthetic-1",
        "instrument": lifet.INS,
        "atr_bar_price_semantics": HistoricalOhlcPriceSemantics.MARK_PRICE,
        "atr_max_bar_age_ns": 8 * HOUR,
    }
    if version == "v3":
        return build_historical_position_management_policy_v3(**common)
    return build_historical_position_management_policy_v2(
        **common, stop_tightening_method_id=TIGHTENING_DEC9_READING_V1
    )


@functools.cache
def atr_archive(atr: Fraction):  # noqa: ANN201
    bars = tuple(lifet.bar(k, true_range=atr) for k in range(-24, 25))
    return build_historical_ohlc_bar_archive(archive_id="ohlc-plan", source=lifet.ohlc_source(), bars=bars)


@functools.cache
def baseline(small: Small, unit: Fraction | None = None):  # noqa: ANN201
    w, policy = small_world(small) if unit is None else small_world(small, unit), economics_policy()
    return lifet.build_historical_execution_economics(
        w.run,
        expected_run_digest=w.run.run_digest,
        economics_policy=policy,
        expected_economics_policy_digest=policy.policy_digest,
        economics_approval=lifet.econ.approval(w, policy),
        result_id="result-plan",
        correlation_id="corr-1",
        position_management=lifet.pm_inputs(
            w, policy=management_policy(small.management), archive=atr_archive(small.atr)
        ),
    )


# --- the declared plan ------------------------------------------------------------------------------------------------------


def digest(text: object) -> str:
    return engine.edge_sha256_text(repr(text))


def trigger(
    kind: HistoricalProtectiveObligationKind,
    at: int,
    order: HistoricalExecutionProofOrder = BEFORE,
    *,
    held: int | None = None,
    mark: str = "",
) -> HistoricalExecutionTriggerProof:
    """A SYNTHETIC proof ``at`` ns after the opening; its level is held until ``held`` (default: its own instant)."""

    until = None if kind is KS3 else T0 + (at if held is None else held)
    return HistoricalExecutionTriggerProof(kind, T0 + at, order, until, digest(("proof", kind.value, at, mark)))


def bounds_of(small: Small, instants: tuple[int, ...], limit: object) -> tuple[HistoricalExecutionRequestBound, ...]:
    """The strict bound of each book at its visibility, and of the newest one there and at ``instants``, for the closing side.

    ``limit`` is one quantity for every book, or a function of the book's offset and the instant's offset that gives one
    quantity, a ``(passes_below, fails_from)`` pair, or None for no entry at all.
    """

    records = sorted(
        (item for item in small_world(small).dataset.records if item.series_id == "book"),  # type: ignore[attr-defined]
        key=lambda item: (item.event_time_ns, item.sequence_id),
    )
    side = SELL if small.side == LONG else BUY
    found = {}
    for at in sorted({*(T0 + item for item in instants), *(item.available_at_ns for item in records)}):
        visible = [item for item in records if item.available_at_ns <= at]
        if at < T0:
            continue
        for book in (*visible[-1:], *(item for item in visible if item.available_at_ns == at)):
            value = limit(book.available_at_ns - T0, at - T0) if callable(limit) else limit
            if value is None:
                continue
            pair = value if type(value) is tuple else (value, value)
            below, above = (None if item is None else str(F(item)) for item in pair)  # type: ignore[arg-type]
            key = (at, book.record_digest)
            found[key] = HistoricalExecutionRequestBound(*key, side, below, above)
    return tuple(found[key] for key in sorted(found))


ADV = F(4800)


def adv_at(*entries: tuple[int, object]) -> tuple[HistoricalExecutionReferenceAdv, ...]:
    """ADV readings ``(from offset, adv)``; an adv of None is a reading that proves none."""

    return tuple(
        HistoricalExecutionReferenceAdv(T0 + at, None if adv is None else str(F(adv)), digest(("adv", at, adv)))  # type: ignore[arg-type]
        for at, adv in entries
    )


def plan_of(  # noqa: PLR0913 - the declared facts of one scenario
    small: Small,
    *triggers: HistoricalExecutionTriggerProof,
    adv: object = ADV,
    limit: object = F(10**6),
    healthy: bool = True,
    steps: tuple[HistoricalExecutionRiskStateStep, ...] = (),
    instants: tuple[int, ...] = (),
) -> HistoricalExecutionProtectivePlan:
    kinds = list(KIND)
    ordered = sorted(
        triggers,
        key=lambda item: (item.time_ns, item.order is not BEFORE, kinds.index(item.trigger_kind), item.proof_digest),
    )
    return HistoricalExecutionProtectivePlan(
        triggers=tuple(ordered),
        state_steps=steps,
        reference_advs=adv if type(adv) is tuple else adv_at((-HOUR, adv)),  # type: ignore[arg-type]
        liquidity_windows=(HistoricalExecutionLiquidityWindow(T0 - HOUR, T0 + 10 * DAY, digest("liquidity")),)
        if healthy
        else (),
        request_bounds=bounds_of(small, (*instants, *(item.time_ns - T0 for item in triggers)), limit),
    )


def schedule_of(
    small: Small, plan: HistoricalExecutionProtectivePlan, **changes: object
) -> HistoricalExecutionAdmissionSchedule:
    """A SYNTHETIC schedule v11 whose bounds admit the opening fill on the incubation basis and refuse nothing else."""

    start, end = lifet.ANCHOR, small.end
    proofs = [item for item in plan.triggers if item.trigger_kind in (KS4, SS4)]
    halt = min((item.time_ns for item in proofs), default=None)
    books = sorted(
        item.record_digest
        for item in small_world(small).dataset.records  # type: ignore[attr-defined]
        if item.series_id == "book"
    )
    values: dict[str, object] = {
        "schema_version": V11,
        "schedule_id": "plan-schedule",
        "windows": (HistoricalExecutionAdmissionWindow(start, end, d(small.quantity), d(small.quantity), d(10**8)),),
        "invalidated_from_ns": None,
        "protective_windows": (HistoricalExecutionProtectiveWindow(start, end + DAY, "a" * 64),),
        "exposure_envelopes": (HistoricalExecutionExposureEnvelope(start, end, "1"),),
        "depth_caps": tuple(
            HistoricalExecutionDepthCap(record, side, str(10**9)) for record in books for side in (BUY, SELL)
        ),
        "cvar_bounds": (HistoricalExecutionCvarBound(start, end, "0", "0"),),
        "exposure_halt_from_ns": halt,
        "flatten_windows": ()
        if halt is None
        else (HistoricalExecutionFlattenWindow(halt, end + DAY, digest("flatten")),),
        "incubation_decision_sequences": (0,),
        "incubation_fill_windows": (HistoricalExecutionIncubationWindow(start, end),),
        "incubation_kelly_covered": True,
        "protective_plan": plan,
    }
    values.update(changes)
    return HistoricalExecutionAdmissionSchedule(**values)  # type: ignore[arg-type]


def governed(small: Small, plan: HistoricalExecutionProtectivePlan, **changes: object):  # noqa: ANN201
    result = baseline(small)
    outcome = simulate_historical_execution_governed_paper(
        result, expected_result_digest=result.result_digest, schedule=schedule_of(small, plan, **changes)
    )
    assert outcome.simulated is True, outcome.reason_codes
    assert outcome.schema_version == OUTCOME_V6
    assert outcome.outcome_digest == historical_execution_governed_paper_outcome_digest(outcome)
    return outcome


def children(outcome: object) -> list[tuple]:
    """``(kind, sent at, requested, outcome, filled, executed at, reason)`` of every schedule child, in order."""

    fills = {item.intent_id: item for item in outcome.fills}  # type: ignore[attr-defined]
    found = []
    for child in outcome.protective_children:  # type: ignore[attr-defined]
        fill = fills[child.child_id]
        found.append(
            (
                child.obligation_kind,
                child.attempt_time_ns - T0,
                F(child.requested_quantity),
                fill.outcome,
                F(fill.filled_quantity),
                None if fill.execution_time_ns is None else fill.execution_time_ns - T0,
                fill.reason,
            )
        )
    return found


def events(outcome: object) -> list[tuple]:
    """``(event, kind, at, transition, deadline, closed, consumed, remaining)`` of every schedule event, in order."""

    return [
        (
            item.event_kind,
            item.obligation_kind,
            item.time_ns - T0,
            item.transition,
            None if item.deadline_ns is None else item.deadline_ns - T0,
            F(item.closed_quantity),
            F(item.consumed_quantity),
            F(item.remaining_quantity),
        )
        for item in outcome.protective_schedule_events  # type: ignore[attr-defined]
    ]


def position_at_end(outcome: object) -> Fraction:
    return F(outcome.position_transitions[-1].post_quantity)  # type: ignore[attr-defined]


# --- A. the trailing stop -------------------------------------------------------------------------------------------------------


def state_step(
    at: int,
    ks: int = 0,
    ss: int = 0,
    *,
    order: HistoricalExecutionProofOrder = BEFORE,
    after: tuple[int, int] | None = None,
) -> HistoricalExecutionRiskStateStep:
    """A SYNTHETIC change of the proven bounds: the kill switch keeps its level, a system-state reading is one point."""

    kept = (ks, 0) if after is None else after
    return HistoricalExecutionRiskStateStep(T0 + at, order, ks, ss, *kept)


def stop_rows(outcome: object) -> list[tuple]:
    """``(at, transition, milestone, KS, SS, favourable, width, stop)`` of every recorded step of the stop path."""

    return [
        (
            item.time_ns - T0,
            item.transition,
            item.milestone,
            item.kill_switch_level,
            item.system_state_level,
            F(item.favourable_price),
            F(item.stop_width),
            F(item.stop_price),
        )
        for item in outcome.stop_steps  # type: ignore[attr-defined]
    ]


def seen(at: int) -> int:
    """The observation instant of a mark that becomes visible ``at`` ns after the opening."""

    return at - SECOND


def favourable(side: str, distance: str) -> Fraction:
    """The price ``distance`` beyond 100 on the favourable side."""

    return 100 + sign_of(side) * F(distance)


@functools.cache
def vector_world(side: str, last: str) -> Small:
    """13.1: the marks of the worked vector, 1 beyond the opening price from +1 h, silence, then ``last`` at +17 h 10 min."""

    marks = [(seen(HOUR + k * 30 * MINUTE), favourable(side, "1")) for k in range(18)]
    marks += [(seen(10 * HOUR + k * 30 * MINUTE), favourable(side, "0.8")) for k in range(12)]
    marks.append((seen(17 * HOUR + 10 * MINUTE), favourable(side, last)))
    return Small(
        side=side,
        books=(Book(17 * HOUR + 11 * MINUTE),),
        marks=tuple(marks),
        hours=18,
        quiet=(40 * MINUTE, 2 * DAY),
    )


VECTOR_STEPS = (
    state_step(9 * HOUR, 1),
    state_step(10 * HOUR - MINUTE, 0),
    state_step(17 * HOUR, 0, 2, order=AFTER),
)


@pytest.mark.parametrize("side", SIDES)
def test_the_engine_reproduces_the_worked_stop_vector_and_triggers_at_equality(side: str) -> None:
    # 13.1; T-01, T-02, T-04, T-05, T-06, T-07, T-10, T-16
    small = vector_world(side, "0.4")
    outcome = governed(small, plan_of(small, steps=VECTOR_STEPS))
    assert stop_rows(outcome) == [
        (0, "AFTER_FILLS", 0, 0, 0, F(100), F("1.2"), favourable(side, "-1.2")),
        (HOUR, "BEFORE_FILLS", 0, 0, 0, favourable(side, "1"), F("1.2"), favourable(side, "-0.2")),
        (8 * HOUR, "BEFORE_FILLS", 1, 0, 0, favourable(side, "1"), F("0.96"), favourable(side, "0.04")),
        (9 * HOUR, "BEFORE_FILLS", 1, 1, 0, favourable(side, "1"), F("0.9"), favourable(side, "0.1")),
        (16 * HOUR, "BEFORE_FILLS", 2, 0, 0, favourable(side, "1"), F("0.768"), favourable(side, "0.232")),
        (17 * HOUR, "AFTER_FILLS", 2, 0, 2, favourable(side, "1"), F("0.6"), favourable(side, "0.4")),
    ]
    first = outcome.stop_steps[0]
    assert (F(first.initial_stop_price), F(first.atr_stop_price)) == (
        favourable(side, "-1.5"),
        favourable(side, "-1.2"),
    )
    (obligation,) = outcome.protective_obligations
    (found,) = obligation.triggers
    assert (found.trigger_kind, found.trigger_time_ns - T0, F(found.stop_price), F(found.mark_price)) == (
        HistoricalExecutionProtectiveTriggerKind.STOP,
        17 * HOUR + 10 * MINUTE,
        favourable(side, "0.4"),
        favourable(side, "0.4"),
    )
    assert position_at_end(outcome) == 0


@pytest.mark.parametrize("side", SIDES)
def test_one_grid_unit_on_the_favourable_side_of_the_stop_does_not_trigger(side: str) -> None:
    # T-16
    small = vector_world(side, "0.400000000000000001")
    outcome = governed(small, plan_of(small, steps=VECTOR_STEPS))
    assert outcome.protective_obligations == ()
    assert position_at_end(outcome) == sign_of(side) * small.quantity


@pytest.mark.parametrize("side", SIDES)
def test_both_factors_before_the_first_milestone_take_the_tightest_and_never_their_product(side: str) -> None:
    # WC-03, T-08
    small = Small(side=side, hours=2)
    outcome = governed(small, plan_of(small, steps=(state_step(20 * MINUTE, 1, 1, order=AFTER),)))
    at, transition, _, ks, ss, _, width, stop = stop_rows(outcome)[-1]
    assert (at, transition, ks, ss, width, stop) == (
        20 * MINUTE,
        "AFTER_FILLS",
        1,
        1,
        F("0.9"),
        favourable(side, "-0.9"),
    )


def test_a_state_proven_in_the_decision_phase_moves_no_stop_before_the_fills_of_its_nanosecond() -> None:
    # WC-04, T-15, R-26, E-33
    # the mark of that nanosecond, 99.35, lies beyond the SS-2 stop of 99.4 and not beyond the stop in force, 98.8
    at = 20 * MINUTE
    marks = ((seen(at), F("99.35")),)
    small = Small(marks=marks, hours=2, books=(Book(at + 5 * MINUTE),))
    before = governed(small, plan_of(small, steps=(state_step(at, 0, 2, order=BEFORE),)))
    after = governed(small, plan_of(small, steps=(state_step(at, 0, 2, order=AFTER),)))
    for outcome in (before, after):
        (obligation,) = outcome.protective_obligations
        assert obligation.triggers[0].trigger_time_ns == T0 + at
        assert F(obligation.triggers[0].stop_price) == F("99.4")
    assert [row[:2] for row in stop_rows(before)] == [(0, "AFTER_FILLS"), (at, "BEFORE_FILLS")]
    assert [row[:2] for row in stop_rows(after)] == [(0, "AFTER_FILLS"), (at, "AFTER_FILLS")]


def test_an_unproven_state_adds_no_factor_and_a_repeated_one_changes_nothing() -> None:
    # T-09, T-11
    small = Small(hours=2)
    unproven = governed(small, plan_of(small, steps=(state_step(20 * MINUTE, 0, 0), state_step(30 * MINUTE, 0, 0))))
    assert [row[0] for row in stop_rows(unproven)] == [0]
    again = (state_step(20 * MINUTE, 1), state_step(30 * MINUTE, 1), state_step(40 * MINUTE, 1, 1))
    repeated = governed(small, plan_of(small, steps=again))
    assert [(row[0], row[6]) for row in stop_rows(repeated)] == [(0, F("1.2")), (20 * MINUTE, F("0.9"))]


def test_a_mark_counts_from_its_visibility_and_only_when_observed_within_the_excursion() -> None:
    # WC-06, T-13, T-14
    late = 10 * MINUTE
    marks = (
        (0, F(101)),  # observed at the very instant of the opening fill: no order proves it part of the excursion
        (late, F("100.5"), 20 * MINUTE),  # visible 20 minutes after its observation
        (12 * MINUTE, F("100.2")),
        (13 * MINUTE, F(130), 70 * MINUTE),  # past the staleness bound when it becomes visible
        (14 * MINUTE, F(0)),  # no price: a LONG stop is not reached by it
        (-MINUTE, F(120), 30 * MINUTE),  # observed before the opening, visible after it
    )
    small = Small(marks=marks, hours=2)
    outcome = governed(small, plan_of(small))
    assert [(row[0], row[5]) for row in stop_rows(outcome)] == [
        (0, F(100)),
        (12 * MINUTE + SECOND, F("100.2")),
        (30 * MINUTE, F("100.5")),
    ]
    assert outcome.protective_obligations == ()
    short = Small(side=SHORT, marks=((14 * MINUTE, F(0)), (15 * MINUTE, F("99.8"))), hours=2)  # nor is it a best price
    assert [(row[0], row[5]) for row in stop_rows(governed(short, plan_of(short)))] == [
        (0, F(100)),
        (15 * MINUTE + SECOND, F("99.8")),
    ]


@pytest.mark.parametrize("side", SIDES)
def test_a_partial_reduction_leaves_the_stop_and_its_inputs_as_they_were(side: str) -> None:
    # T-18, R-24, E-31, OB-6
    moves = ((10 * MINUTE, "0.5"), (50 * MINUTE, "0.9"), (9 * HOUR, "-0.06"))
    small = Small(
        side=side,
        books=(Book(21 * MINUTE, F(200)), Book(22 * MINUTE), Book(9 * HOUR + MINUTE)),
        marks=tuple((seen(at), favourable(side, to)) for at, to in moves),
        hours=10,
    )
    steps = (state_step(20 * MINUTE, 2), state_step(40 * MINUTE, 0))
    whole = governed(small, plan_of(small, steps=steps))
    reduced = governed(small, plan_of(small, trigger(KS2, 20 * MINUTE), steps=steps))
    assert [row[2:5] for row in children(reduced)] == [(5, PARTIAL, 4), (1, FILLED, 1)]
    # the same levels at the same instants, a milestone and the exit at the stop among them; only its quantity is smaller
    assert stop_rows(reduced) == stop_rows(whole)
    assert [(row[0], row[2], row[7]) for row in stop_rows(whole)] == [
        (0, 0, favourable(side, "-1.2")),
        (10 * MINUTE, 0, favourable(side, "-0.7")),
        (20 * MINUTE, 0, favourable(side, "-0.4")),  # 0.9 behind the best price, and it stays when the bound falls
        (50 * MINUTE, 0, favourable(side, "-0.3")),
        (8 * HOUR, 1, favourable(side, "-0.06")),
    ]
    before, after = whole.excursion_protections[0], reduced.excursion_protections[0]
    kept = ("opened_at_ns", "basis_price", "atr_value", "atr_window_digest", "stop_levels", "max_hold_deadline_ns")
    assert [getattr(before, name) for name in kept] == [getattr(after, name) for name in kept]
    triggered = [item.protective_obligations[0].triggers for item in (whole, reduced)]
    assert triggered[0] == triggered[1] and triggered[0][0].trigger_time_ns == T0 + 9 * HOUR
    assert [F(item.protective_attempts[0].requested_quantity) for item in (whole, reduced)] == [10, 5]
    assert position_at_end(whole) == position_at_end(reduced) == 0


def test_the_price_may_gap_through_the_stop_and_the_fill_takes_a_later_book() -> None:
    # WC-05, T-17, E-05
    at = 20 * MINUTE
    small = Small(marks=((seen(at), F(90)),), books=(Book(at + MINUTE, mid=F(90)),), hours=1)
    outcome = governed(small, plan_of(small))
    close = [item for item in outcome.fills if item.filled_quantity != d(0)][-1]
    assert (close.execution_time_ns - T0, close.outcome) == (at + MINUTE, FILLED)
    assert F(close.fill_price) == F(90) * (1 - F(5, 10_000))


# --- B. the position schedule and its children ------------------------------------------------------------------------------------

START = 5 * MINUTE  # minute 0 of every scenario below, after the opening fill
D1 = lifet.decision_instant(1) - T0  # the second decision, 8 h after the opening one


def minute(value: object) -> int:
    offset = F(value) * MINUTE  # type: ignore[arg-type]
    assert offset.denominator == 1
    return START + int(offset)


def refusal(code: str, test: str) -> str:
    return f"{REFUSED}:{code}:{test}"


GATE_AT_FILL = refusal("ENGINE_UNREPRESENTABLE", "splitting_gate_at_fill")
GATE_UNPROVEN_AT_FILL = refusal("CAP_UNPROVEN", "splitting_gate_at_fill")


@pytest.mark.parametrize("side", SIDES)
def test_a_kill_switch_reduction_takes_half_at_once_and_repeats_add_nothing(side: str) -> None:
    # WC-07, R-01, R-04, R-05, R-08, E-02, E-14
    small = Small(side=side, books=tuple(Book(minute(k)) for k in (1, 2, 3, 40)))
    outcome = governed(
        small,
        plan_of(
            small,
            trigger(KS2, minute(0)),
            trigger(KS2, minute(2), mark="again"),
            trigger(SS2, minute(3), AFTER),
            trigger(SS2, minute(9), AFTER, mark="again"),
        ),
    )
    assert children(outcome) == [(KS2, minute(0), 5, FILLED, 5, minute(1), "filled")]
    assert events(outcome) == [
        (EVENT.OPENED, KS2, minute(0), "BEFORE_FILLS", None, 0, 0, 10),
        (EVENT.JOINED, SS2, minute(3), "AFTER_FILLS", minute(33), 5, 5, 5),
    ]
    assert position_at_end(outcome) == sign_of(side) * 5  # the target stays one half, and nothing is discharged
    opened = outcome.protective_schedule_events[0]
    assert (opened.reference_quantities, F(opened.reference_adv), opened.splitting_gate) == (  # type: ignore[arg-type]
        (d(10),),
        ADV,
        GATE.DOES_NOT_APPLY,
    )
    joined = outcome.protective_schedule_events[1]
    assert (joined.schedule_id, joined.reference_quantities, joined.splitting_gate) == (opened.schedule_id, (), None)
    child = outcome.protective_children[0]
    assert (child.side, child.obligation_id, child.protective_authority_digest) == (
        SELL if side == LONG else BUY,
        opened.obligation_id,
        "a" * 64,
    )
    fill = next(item for item in outcome.fills if item.intent_id == child.child_id)
    assert fill.decision_digest == child.obligation_id


@pytest.mark.parametrize(("kill_switch", "width"), [(0, "1.02"), (1, "0.9")])
def test_a_level_one_state_tightens_the_stop_and_opens_no_reduction(kill_switch: int, width: str) -> None:
    # WC-09, T-07, R-03
    small = Small(books=(Book(minute(1)),), hours=1)
    outcome = governed(small, plan_of(small, steps=(state_step(minute(0), kill_switch, 1, order=AFTER),)))
    assert stop_rows(outcome)[-1][6] == F(width)
    assert (outcome.protective_children, outcome.protective_schedule_events) == ((), ())


def test_the_linear_reduction_sends_what_is_due_at_each_supported_instant() -> None:
    # R-02, R-06
    small = Small(books=tuple(Book(minute(k)) for k in (3, 6, 21, 24, 31, 32)))
    outcome = governed(small, plan_of(small, trigger(SS2, minute(0), AFTER)))
    assert children(outcome) == [
        (SS2, minute(3), F(1, 2), FILLED, F(1, 2), minute(6), "filled"),
        (SS2, minute(6), F(1, 2), FILLED, F(1, 2), minute(21), "filled"),  # one target of 1 at minute 6, less C
        (SS2, minute(21), F(5, 2), FILLED, F(5, 2), minute(24), "filled"),
        (SS2, minute(24), F(1, 2), FILLED, F(1, 2), minute(31), "filled"),
        (SS2, minute(31), 1, FILLED, 1, minute(32), "filled"),
    ]
    assert position_at_end(outcome) == 5


def test_joined_targets_reach_the_children_as_exact_rationals() -> None:
    # 13.2; R-09, R-10, E-29, FC-3 to FC-6
    # 1.9 of 10 are closed when KS-3 joins at minute 12, so C_full = 1.9 and Q_full = 8.1; SS-3 joins at minute 20 and is
    # due at minute 35, before KS-3's 42. The later execution books are crossed, so each later child states its own demand.
    good = tuple(Book(minute(k)) for k in ("11.4", "11.9", "19", "27", "35"))
    crossed = tuple(Book(minute(k), half_spread=F(-1, 100)) for k in ("20.5", "27.5", "35.5"))
    small = Small(books=(*good, *crossed), hours=1)
    supported = {minute(k) for k in ("11.4", "11.9", "20", "27", "35")}
    outcome = governed(
        small,
        plan_of(
            small,
            trigger(SS2, minute(0), AFTER),
            trigger(KS3, minute(12)),
            trigger(SS3, minute(20), AFTER),
            adv=F(4_800_000),  # the time-weighted cap allows more than every demand here
            limit=lambda book, at: F(10**6) if at in supported else None,
        ),
    )
    rows = [
        (item.obligation_kind, item.attempt_time_ns - T0, item.demanded_quantity)
        for item in outcome.protective_children
    ]
    assert rows == [
        (SS2, minute("11.4"), "19/10"),
        (SS2, minute("11.9"), "1/12"),  # refused at minute 19, where no bound is proven
        (KS3, minute(20), "324/115"),  # 8.1 x 8 / 23
        (KS3, minute(27), "243/46"),  # 8.1 x 15 / 23
        (KS3, minute(35), "81/10"),
    ]
    assert [row[2] for row in children(outcome)][2:4] == [F("2.817391304347826086"), F("5.282608695652173913")]
    assert [item.deadline_ns - T0 for item in outcome.protective_schedule_events] == [
        minute(30),
        minute(42),
        minute(35),
    ]
    assert [(F(item.closed_quantity), item.reference_quantities) for item in outcome.protective_schedule_events] == [
        (0, (d(10),)),
        (F("1.9"), (d(F("8.1")),)),
        (F("1.9"), ()),
    ]


def test_a_nonurgent_child_is_derived_only_at_a_supported_coordinate() -> None:
    # R-26, E-33, CO-3, CO-6
    def first_child(small: Small, *triggers: HistoricalExecutionTriggerProof, instants: tuple[int, ...] = ()) -> tuple:
        plan = plan_of(
            small,
            trigger(SS2, minute(0), AFTER),
            *triggers,
            limit=lambda book, at: F(10**6) if at >= minute(15) else None,  # half of the reduction is due, none is sent
            instants=instants,
        )
        child = governed(small, plan).protective_children[0]
        return child.obligation_kind, child.attempt_time_ns - T0, child.transition

    # a mark becomes visible at minute 15, where a bound is declared but no book appears: nothing is derived there
    marked = Small(books=tuple(Book(minute(k)) for k in (1, 16, 17)), marks=((seen(minute(15)), F(100)),), hours=1)
    assert first_child(marked, instants=(minute(15),)) == (SS2, minute(16), "BEFORE_FILLS")
    # an SS-3 reading of the DECISION phase of minute 15 brings a bound to that instant. The PROTECTIVE phase of the same
    # nanosecond, which the mark opens, derives nothing from it; the reading's own transition derives the first child
    assert first_child(marked, trigger(SS3, minute(15), AFTER)) == (SS3, minute(15), "AFTER_FILLS")
    # a book that becomes visible there supports both
    booked = replace(marked, books=(*marked.books, Book(minute(15))))
    assert first_child(booked, trigger(SS3, minute(15), AFTER)) == (SS2, minute(15), "BEFORE_FILLS")


def test_one_wait_of_thirty_seconds_follows_an_unusable_book_and_nothing_else() -> None:
    # WC-18, WC-19, E-15, E-18, E-19
    step = 30 * SECOND
    books = (
        Book(minute(1), half_spread=F(-1)),  # crossed
        Book(minute(1) + step - 1),
        Book(minute(1) + step),
        Book(minute(2), depth=F(200)),  # the fill model takes 4 of it
        Book(minute("2.1")),
    )
    small = Small(books=books, hours=1)
    outcome = governed(small, plan_of(small, trigger(KS2, minute(0)), instants=(minute(1) + step,)))
    assert children(outcome) == [
        (KS2, minute(0), 5, REJECTED, 0, minute(1), "book_crossed"),
        (KS2, minute(1) + step, 5, PARTIAL, 4, minute(2), "visible_depth_cap_partial_remainder_cancelled"),
        (KS2, minute(2), 1, FILLED, 1, minute("2.1"), "filled"),  # a partial fill waits for nothing (WC-18)
    ]


@pytest.mark.parametrize("kind", [KS2, KS4])
def test_a_child_takes_the_first_book_observed_after_it_and_no_sooner_than_its_latency(
    kind: HistoricalProtectiveObligationKind,
) -> None:
    # E-05, E-06, EX-11
    sent, latency = minute(0), economics_policy().latency_ns
    early = Book(sent + latency - 1, age=1)  # observed in time, visible one nanosecond too soon
    known = Book(sent + latency + 1, age=latency + 1)  # observed at the very instant of the child
    later = Book(sent + latency + 2, age=latency + 1)  # observed one nanosecond after it
    exact = Book(sent + latency, age=1)
    for books, expected in (((early, known, later), later.at), ((early, exact), exact.at)):
        small = Small(books=books, hours=1)
        first = children(governed(small, plan_of(small, trigger(kind, sent, UNPROVEN if kind is KS4 else BEFORE))))[0]
        assert (first[0], first[1], first[3], first[5]) == (kind, sent, FILLED, expected)


def test_a_strict_request_bound_cuts_every_nonurgent_kind_below_its_bound() -> None:
    # WC-58, R-17, E-01, E-10, E-11
    for kind, quantity in ((KS3, 48), (SS3, 48), (KS2, 48), (SS2, 48)):
        for bound, expected in (
            (F(2), F("1.999999999999999999")),
            (F(4, 3), F("1.333333333333333333")),
            (F(1), F("0.999999999999999999")),
        ):
            small = Small(quantity=F(quantity), books=(Book(minute(31)), Book(minute(32))), hours=1)
            outcome = governed(
                small,
                plan_of(
                    small, trigger(kind, minute(0), AFTER), limit=lambda book, at, bound=bound: bound if book else None
                ),
            )
            sent = children(outcome)
            assert sent[0] == (kind, minute(31), expected, FILLED, expected, minute(32), "filled"), (kind, bound)


def test_without_a_proven_bound_no_nonurgent_child_exists() -> None:
    # WC-45, R-17, E-11
    small = Small(books=tuple(Book(minute(k)) for k in (1, 2, 40)), hours=1)
    for limit in (lambda book, at: None, lambda book, at: (None, F(2)), lambda book, at: (F(0), F(0))):
        for kind in (KS2, SS2, KS3, SS3):
            outcome = governed(small, plan_of(small, trigger(kind, minute(0)), limit=limit))
            assert children(outcome) == []
            assert [row[0] for row in events(outcome)] == [EVENT.OPENED]


def test_the_sent_request_is_tested_again_as_sent_and_never_resized() -> None:
    # WC-59, WC-60, R-17, E-07, E-10, E-11, E-16
    small = Small(quantity=F("3.8"), books=(Book(minute(1)), Book(minute(2))), hours=1)
    for at_execution, reason in (
        (F("1.8"), refusal("DEPTH_CAP_EXCEEDED", "request_bound_at_fill")),
        (F("1.9"), refusal("DEPTH_CAP_EXCEEDED", "request_bound_at_fill")),  # equality fails
        ((None, F(2)), refusal("CAP_UNPROVEN", "request_bound_at_fill")),  # the volume of the last minute is not proven
        (None, refusal("CAP_UNPROVEN", "request_bound_at_fill")),
    ):
        outcome = governed(
            small,
            plan_of(
                small,
                trigger(KS2, minute(0)),
                limit=lambda book, at, late=at_execution: {0: F(2), minute(1): late}.get(book),
            ),
        )
        assert children(outcome) == [(KS2, minute(0), F("1.9"), REJECTED, 0, minute(1), reason)]
        assert position_at_end(outcome) == F("3.8")
        assert len(outcome.fee_cashflows) == 1  # the opening fill's alone
    passing = governed(
        small,
        plan_of(small, trigger(KS2, minute(0)), limit=lambda book, at: {0: F(2), minute(1): F("1.9") + UNIT}.get(book)),
    )
    assert children(passing) == [(KS2, minute(0), F("1.9"), FILLED, F("1.9"), minute(1), "filled")]


def test_a_child_refused_at_execution_is_followed_only_from_a_later_instant() -> None:
    # 13.6; E-16, E-19, CO-3
    small = Small(books=tuple(Book(minute(k)) for k in (1, 2, 3)), hours=1)
    outcome = governed(
        small,
        plan_of(small, trigger(KS2, minute(0)), limit=lambda book, at: F(1) if book == minute(1) else F(100)),
    )
    # the refusal at minute 1 derives nothing at minute 1; the next supported instant is the next visible book, and no
    # wait of 30 seconds is invented for a refusal by a request bound
    assert children(outcome) == [
        (KS2, minute(0), 5, REJECTED, 0, minute(1), refusal("DEPTH_CAP_EXCEEDED", "request_bound_at_fill")),
        (KS2, minute(2), 5, FILLED, 5, minute(3), "filled"),
    ]


def test_an_attempt_needs_its_protective_window_at_both_instants_and_resumes_at_the_next_one() -> None:
    # WC-22, R-17, E-23
    small = Small(books=tuple(Book(minute(k)) for k in (1, 2, 3, 4)), hours=1)

    def windows(*spans: tuple[int, int]) -> tuple:
        return tuple(
            HistoricalExecutionProtectiveWindow(T0 + start, T0 + end, digest(("window", start))) for start, end in spans
        )

    plan = plan_of(small, trigger(KS2, minute(0)), instants=(minute("2.5"),))
    at_decision = governed(small, plan, protective_windows=windows((-HOUR, minute(0)), (minute("2.5"), HOUR)))
    assert children(at_decision) == [
        (KS2, minute(0), 5, REJECTED, 0, None, "governed_paper_protective_authority_missing"),  # the end is excluded
        (KS2, minute("2.5"), 5, FILLED, 5, minute(3), "filled"),
    ]
    at_fill = governed(small, plan, protective_windows=windows((-HOUR, minute(1)), (minute("2.5"), HOUR)))
    assert children(at_fill) == [
        (KS2, minute(0), 5, REJECTED, 0, minute(1), "governed_paper_protective_authority_missing_at_fill"),
        (KS2, minute("2.5"), 5, FILLED, 5, minute(3), "filled"),
    ]
    assert [item.protective_authority_digest for item in at_decision.protective_children] == [
        "",
        digest(("window", minute("2.5"))),
    ]


def test_an_entry_keeps_its_own_depth_cap() -> None:
    # WC-73
    # the exemption of a v1 exit and of the integrity class reaches no entry: its request stays strictly below its cap
    small = Small(hours=1)
    plan = plan_of(small)
    declared = schedule_of(small, plan).depth_caps
    for most, reason in (
        (small.quantity, "governed_paper_depth_cap_exceeded_at_fill"),
        (small.quantity + UNIT, "filled"),
    ):
        capped = tuple(HistoricalExecutionDepthCap(item.book_record_digest, item.side, str(most)) for item in declared)
        outcome = governed(small, plan, depth_caps=capped)
        assert [item.reason for item in outcome.fills] == [reason]


# --- C. obligations that meet --------------------------------------------------------------------------------------------------------


def test_a_reduction_under_full_closure_is_covered_and_changes_no_record() -> None:
    # WC-08, R-11, R-21, FC-2
    small = Small(books=tuple(Book(minute(k)) for k in (10, 11)), hours=1)
    outcome = governed(
        small,
        plan_of(
            small,
            trigger(KS3, minute(0)),
            trigger(KS2, minute(0), held=DAY),
            trigger(SS2, minute(5), AFTER),
            trigger(KS2, minute(6), mark="again", held=DAY),
        ),
    )
    closure = outcome.protective_schedule_events[0]
    assert [(row[0], row[1], row[2]) for row in events(outcome)] == [
        (EVENT.OPENED, KS3, minute(0)),
        (EVENT.COVERED, KS2, minute(0)),
        (EVENT.COVERED, SS2, minute(5)),
        (EVENT.COVERED, KS2, minute(6)),
    ]
    for item in outcome.protective_schedule_events[1:]:
        assert (item.covering_obligation_ids, item.obligation_id, item.deadline_ns, item.schedule_id) == (
            (closure.obligation_id,),
            "",
            None,
            closure.schedule_id,
        )
        assert item.trigger_proof_digest
    # the covered SS-2 proof of minute 5 is a supported instant like any other: 1/50 x 4800 x 300 s / 86,400 s is due then
    assert children(outcome)[0] == (
        KS3,
        minute(5),
        F("0.333333333333333333"),
        FILLED,
        F("0.333333333333333333"),
        minute(10),
        "filled",
    )


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("cause", ["STOP", "MAX_HOLD"])
def test_a_reduction_proven_behind_a_v1_exit_is_covered_and_opens_nothing(side: str, cause: str) -> None:
    # WC-29, R-21, E-22
    due = minute(0) if cause == "STOP" else DAY
    crossed = Book(due + MINUTE, half_spread=F(-1))
    small = Small(
        side=side,
        marks=((seen(due), favourable(side, "-1.2")),) if cause == "STOP" else (),
        books=(crossed, Book(due + 9 * MINUTE)),
        hours=2 if cause == "STOP" else 26,
    )
    outcome = governed(
        small,
        plan_of(
            small,
            trigger(KS2, due + 2 * MINUTE, held=due + DAY),
            trigger(SS2, due + 3 * MINUTE, AFTER),
            steps=(state_step(due + 2 * MINUTE, 2),),
        ),
    )
    (obligation,) = outcome.protective_obligations
    covered = outcome.protective_schedule_events
    assert [(item.event_kind, item.obligation_kind, item.covering_obligation_ids) for item in covered] == [
        (EVENT.COVERED, KS2, (obligation.obligation_id,)),
        (EVENT.COVERED, SS2, (obligation.obligation_id,)),
    ]
    assert all(
        (item.schedule_id, item.deadline_ns, item.reference_quantities, item.splitting_gate) == ("", None, (), None)
        for item in covered
    )
    assert outcome.protective_children == ()
    plain = governed(small, plan_of(small))
    assert outcome.protective_attempts == plain.protective_attempts  # the v1 records stay byte for byte
    assert outcome.protective_obligations == plain.protective_obligations
    assert position_at_end(outcome) == 0


def test_a_v1_stop_of_the_same_instant_covers_the_reduction() -> None:
    # WC-30, R-21, R-26, E-33
    at = minute(0)
    small = Small(marks=((seen(at), F("98.8")),), books=(Book(at + MINUTE),), hours=1)
    for order in (BEFORE, AFTER):
        outcome = governed(small, plan_of(small, trigger(SS2, at, order)))
        assert [(row[0], row[1], row[2]) for row in events(outcome)] == [(EVENT.COVERED, SS2, at)]
        assert outcome.protective_children == ()


@pytest.mark.parametrize("side", SIDES)
def test_a_stop_takes_the_whole_position_after_the_child_in_flight_and_binds_no_reference(side: str) -> None:
    # WC-16, T-27, R-21, E-20, E-21, E-22
    small = Small(
        side=side,
        marks=((seen(minute(1)), favourable(side, "-1.2")),),
        books=(Book(minute(2), depth=F(100)), Book(minute(3))),
        hours=1,
    )
    outcome = governed(small, plan_of(small, trigger(KS2, minute(0))))
    assert children(outcome) == [
        (KS2, minute(0), 5, PARTIAL, 2, minute(2), "visible_depth_cap_partial_remainder_cancelled")
    ]
    (attempt,) = outcome.protective_attempts
    assert (attempt.attempt_time_ns - T0, F(attempt.requested_quantity)) == (minute(2), 8)  # all that is left, at once
    assert events(outcome) == [
        (EVENT.OPENED, KS2, minute(0), "BEFORE_FILLS", None, 0, 0, 10),
        (EVENT.DISCHARGED, None, minute(3), "FILL", None, 10, 2, 0),  # the v1 fill counts in C and not in F
    ]


def test_a_stop_starts_no_reference_and_a_closure_behind_it_waits() -> None:
    # WC-78, T-27, E-22, FC-8
    small = Small(
        quantity=F(40),
        marks=((seen(minute(1)), F("98.8")),),
        books=(Book(minute(3), half_spread=F(-1)), Book(minute(5))),
        hours=1,
    )
    outcome = governed(small, plan_of(small, trigger(KS3, minute(2)), adv=F(3600)))
    assert outcome.protective_children == ()  # the outstanding STOP keeps the one place although KS-3 opened a schedule
    assert [(row[0], row[1], row[2], row[5], row[6]) for row in events(outcome)] == [
        (EVENT.OPENED, KS3, minute(2), 0, 0),
        (EVENT.DISCHARGED, None, minute(5), 40, 0),
    ]
    assert outcome.protective_schedule_events[0].splitting_gate is GATE.APPLIES  # 40 > 36, and it stops no v1 attempt


# --- D. the splitting gate, and children in flight when a reference starts ---------------------------------------------------------------


@functools.cache
def in_flight(side: str = LONG, books: tuple[Book, ...] = (Book(minute(5)), Book(minute(7)), Book(minute(9)))) -> Small:
    """WC-74: Q0 = 40, and the decision book of minute 5 lets limit (a) pass exactly 0.01."""

    return Small(side=side, quantity=F(40), books=books, hours=1)


def one_hundredth(book: int, at: int) -> Fraction | None:
    return None if book == 0 else F("0.01") + UNIT if book == minute(5) else F(10**6)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("kind", [KS3, SS3, KS4, SS4])
def test_a_reference_that_starts_while_a_child_is_in_flight_brings_its_gate(side: str, kind: object) -> None:
    # WC-21, WC-74, WC-78, R-07, R-12, E-07, E-16, E-21, E-34
    small = in_flight(side)
    outcome = governed(
        small,
        plan_of(
            small,
            trigger(SS2, minute(0), AFTER),
            trigger(kind, minute(6)),  # type: ignore[arg-type]
            adv=adv_at((-HOUR, 4800), (minute(6), 3600)),
            limit=one_hundredth,
        ),
    )
    sent = children(outcome)
    assert sent[0] == (SS2, minute(5), F("0.01"), REJECTED, 0, minute(7), GATE_AT_FILL)
    if kind in (KS4, SS4):  # the next attempt asks for the whole remainder, once: the gate's answer never changes
        assert sent[1:] == [
            (kind, minute(7), 40, REJECTED, 0, None, refusal("ENGINE_UNREPRESENTABLE", "splitting_gate"))
        ]
    else:
        assert sent[1:] == []
    assert position_at_end(outcome) == sign_of(side) * 40
    joined = outcome.protective_schedule_events[-1]
    assert (joined.event_kind, joined.splitting_gate, joined.reference_quantities) == (
        EVENT.JOINED,
        GATE.APPLIES,
        (d(40),),
    )
    assert (F(joined.closed_quantity), F(joined.consumed_quantity)) == (0, 0)


def test_the_gate_of_a_join_is_exact_at_equality_and_blocks_while_it_is_unproven() -> None:
    # WC-75, WC-76, R-12, R-15, E-34
    small = in_flight()
    admitted = ("filled", refusal("CAP_UNPROVEN", "request_bound_at_fill"))  # the next child meets no proven bound
    for adv, reasons in (
        (None, (GATE_UNPROVEN_AT_FILL,)),
        (F(4000) - F(1, 10**12), (GATE_AT_FILL,)),
        (F(4000), admitted),
        (F(4800), admitted),
    ):
        outcome = governed(
            small,
            plan_of(
                small,
                trigger(SS2, minute(0), AFTER),
                trigger(KS3, minute(6)),
                # a reading that becomes qualified one minute after the fill repairs nothing
                adv=adv_at((-HOUR, 4800), (minute(6), adv), (minute(8), 4800)),
                limit=lambda book, at: one_hundredth(book, at) if at <= minute(7) else None,
            ),
        )
        assert tuple(row[-1] for row in children(outcome)) == reasons, adv
        assert position_at_end(outcome) == (F("39.99") if reasons is admitted else 40)


def test_a_fill_and_the_start_of_a_reference_at_one_instant_follow_their_proven_order() -> None:
    # WC-77, R-13, R-26, E-33, E-34
    small = in_flight()
    facts = {"adv": adv_at((-HOUR, 4800), (minute(6), 3600)), "limit": one_hundredth}
    before = in_flight(LONG, (Book(minute(5)), Book(minute("5.5")), Book(minute(7))))
    unproven = refusal("CAP_UNPROVEN", "reference_order_at_fill")
    rows = (  # the world, the join, the end of every child, the quantity at the join
        (before, trigger(KS3, minute(6)), ["filled", GATE_AT_FILL], F("39.99")),  # the second one was sent at 5.5
        (small, trigger(KS3, minute(7), AFTER), ["filled"], F("39.99")),
        (small, trigger(KS3, minute(7), BEFORE), [GATE_AT_FILL], F(40)),
        (small, trigger(KS3, minute(7), UNPROVEN), [unproven], F(40)),
    )
    for world, join, reasons, quantity in rows:
        outcome = governed(world, plan_of(world, trigger(SS2, minute(0), AFTER), join, **facts))
        assert [row[-1] for row in children(outcome)] == reasons, join
        joined = outcome.protective_schedule_events[-1]
        assert (joined.event_kind, F(joined.remaining_quantity), joined.splitting_gate) == (
            EVENT.JOINED,
            quantity,
            GATE.APPLIES,
        )
        assert F(joined.closed_quantity) == F(joined.consumed_quantity) == 40 - quantity


def test_an_unproven_order_against_a_v1_fill_proves_no_parent_quantity() -> None:
    # WC-77, FC-3, CO-5; E-34
    # a STOP closes 12 of 50 at minute 2, and an integrity proof carries the same timestamp and no phase
    small = Small(
        quantity=F(50),
        marks=((seen(minute(0)), F("98.8")),),
        books=(Book(minute(2), depth=F(600)), Book(minute(3), half_spread=F(-1))),
        hours=1,
    )
    for adv in (
        F(5000),  # 50 and 38 are both at most its hundredth
        F(4800),  # only 38 is
        F(3700),  # neither is
    ):
        outcome = governed(small, plan_of(small, trigger(KS4, minute(2), UNPROVEN), adv=adv))
        opened = outcome.protective_schedule_events[0]
        assert (opened.reference_quantities, opened.splitting_gate) == ((d(50), d(38)), GATE.UNPROVEN), adv
        assert F(opened.remaining_quantity) == 38
        # one nanosecond later the fill precedes the proof, and the gate has its answer
        settled = governed(small, plan_of(small, trigger(KS4, minute(2) + 1, UNPROVEN), adv=adv))
        opened = settled.protective_schedule_events[0]
        gate = GATE.APPLIES if 38 * 100 > adv else GATE.DOES_NOT_APPLY
        assert (opened.reference_quantities, opened.splitting_gate) == ((d(38),), gate), adv


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("kind", [KS4, SS4])
@pytest.mark.parametrize("reduced", [False, True], ids=["it opens the schedule", "it joins SS-2"])
def test_an_integrity_proof_at_the_instant_of_a_decision_fill_admits_no_attempt(
    side: str, kind: HistoricalProtectiveObligationKind, reduced: bool
) -> None:
    # WC-53, WC-77, WC-94, FC-3, CO-5; R-15, R-22, E-34
    # a decision exit takes 20 of 40, and the proof carries the timestamp of that fill and no phase
    at = D1 + 21 * SECOND
    books = (Book(at, F(1000)), *(Book(at + k * MINUTE) for k in (1, 2)))
    small = Small(side=side, quantity=F(40), books=books, hours=9, rates=(lifet.NEUTRAL,))
    earlier = (trigger(SS2, D1 - 5 * MINUTE, AFTER),) if reduced else ()
    for adv in (
        F(4800),  # 40 and 20 are both below its hundredth
        F(4000),  # 40 is exactly its hundredth
        F(4000) - F(1, 10**12),  # 20 is below it, 40 no longer
        F(2000) - F(1, 10**12),  # 40 and 20 are both above it
        F(400) - F(1, 10**12),  # and above its twentieth
    ):
        # the shared reference of SS-2 froze 4,800, and no reading after the proof changes a frozen one
        facts = {"adv": adv_at((-HOUR, 4800), (D1 - MINUTE, adv), (at + SECOND, 10**9))}
        outcome = governed(small, plan_of(small, *earlier, trigger(kind, at, UNPROVEN), **facts))
        started = outcome.protective_schedule_events[-1]
        assert (started.event_kind, started.obligation_kind, started.reference_quantities, started.splitting_gate) == (
            EVENT.JOINED if reduced else EVENT.OPENED,
            kind,
            (d(40), d(20)),
            GATE.UNPROVEN,
        ), adv
        # the exit keeps its fill, and the 20 it left are asked for once and admitted nowhere
        assert children(outcome) == [(kind, at, 20, REJECTED, 0, None, refusal("CAP_UNPROVEN", "splitting_gate"))]
        assert position_at_end(outcome) == sign_of(side) * 20
        assert len(outcome.fee_cashflows) == 2  # noqa: PLR2004 - the opening and the exit
        # one nanosecond later the exit precedes the proof: its parent quantity is 20 alone, and the gate has its answer
        outcome = governed(small, plan_of(small, *earlier, trigger(kind, at + 1, UNPROVEN), **facts))
        started = outcome.protective_schedule_events[-1 if 20 * 100 > adv else -2]
        applies = refusal("ENGINE_UNREPRESENTABLE", "splitting_gate")
        assert started.reference_quantities == (d(20),)
        assert children(outcome) == [
            (kind, at + 1, 20, REJECTED, 0, None, applies)
            if 20 * 100 > adv
            else (kind, at + 1, 20, FILLED, 20, at + MINUTE, "filled")
        ], adv


def test_an_unproven_order_matters_only_to_a_proof_that_starts_a_reference() -> None:
    # WC-77, WC-78, FC-3, CO-5
    # SS-3 is the first full closure, so KS-4 starts nothing at the instant of the decision fill and leaves the gate alone
    at = D1 + 21 * SECOND
    small = Small(quantity=F(40), books=(Book(at, F(1000)), Book(at + MINUTE)), hours=9, rates=(lifet.NEUTRAL,))
    facts = (trigger(SS3, D1 - 5 * MINUTE, AFTER), trigger(KS4, at, UNPROVEN))
    outcome = governed(small, plan_of(small, *facts))
    joined = outcome.protective_schedule_events[1]
    assert (joined.event_kind, joined.reference_quantities, joined.splitting_gate) == (EVENT.JOINED, (), None)
    assert children(outcome) == [(KS4, at, 20, FILLED, 20, at + MINUTE, "filled")]


@pytest.mark.parametrize("kind", [KS4, SS4])
def test_no_nonurgent_child_is_derived_before_a_proof_without_an_order_against_it(
    kind: HistoricalProtectiveObligationKind,
) -> None:
    # CO-4, CO-5, CO-6; R-22, R-26, E-33
    # the book of minute 1 is the first instant that supports a child of KS-2, and the integrity proof shares that instant
    small = Small(books=tuple(Book(minute(k)) for k in (1, 2, 3)), hours=1)

    def proven_at(offset: int) -> list[tuple]:
        plan = plan_of(
            small,
            trigger(KS2, minute(0)),
            trigger(kind, minute(1) + offset, UNPROVEN),
            limit=lambda book, at: F(10**6) if at >= minute(1) else None,
        )
        return children(governed(small, plan))

    reduction = (KS2, minute(1), 5, FILLED, 5, minute(2), "filled")
    assert proven_at(-1) == [(kind, minute(1) - 1, 10, FILLED, 10, minute(2), "filled")]
    assert proven_at(0) == [
        (kind, minute(1), 10, FILLED, 10, minute(2), "filled")
    ]  # the one place goes to the stronger
    assert proven_at(1) == [
        reduction,
        (kind, minute(2), 5, FILLED, 5, minute(3), "filled"),
    ]  # which waits for the child


def test_a_join_that_is_not_the_first_closure_starts_no_reference() -> None:
    # WC-78, FC-3
    small = in_flight()
    outcome = governed(
        small,
        plan_of(
            small,
            trigger(SS2, minute(0), AFTER),
            trigger(KS3, minute(6)),
            trigger(KS4, minute("6.5")),
            adv=adv_at((-HOUR, 4800), (minute(6), 4000), (minute("6.5"), 100)),
            limit=one_hundredth,
        ),
    )
    assert [item.reference_quantities for item in outcome.protective_schedule_events[:3]] == [(d(40),), (d(40),), ()]
    assert children(outcome)[0][:5] == (SS2, minute(5), F("0.01"), FILLED, F("0.01"))
    assert children(outcome)[1][:3] == (KS4, minute(7), F("39.99"))  # admitted: the ADV of minute 6.5 opens nothing


def test_the_gate_reads_the_parent_of_its_reference_and_never_what_is_left() -> None:
    # WC-39, WC-40, WC-41, WC-42, WC-79, R-12, R-14, E-34
    books = tuple(Book(minute(k)) for k in (1, 2, 3, 8, 9))
    for quantity, adv, filled in (
        (F(48), F(4800), F(24)),
        (F(48) + 2 * UNIT, F(4800), F(0)),
        (F(90), F(4800), F(0)),  # neither the target of 45 nor any child is tested
    ):
        small = Small(quantity=quantity, books=books, hours=1)
        outcome = governed(small, plan_of(small, trigger(KS2, minute(0)), adv=adv))
        assert quantity - position_at_end(outcome) == filled
        assert (outcome.protective_children == ()) is (filled == 0)
    # KS-2 and SS-2 with 3 or 4 units filled, one unit per child, and one more in flight when KS-3 joins at an ADV of 3,600
    for units, gate, reason in ((3, GATE.APPLIES, GATE_AT_FILL), (4, GATE.DOES_NOT_APPLY, "filled")):
        small = Small(quantity=F(40), books=tuple(Book(minute(k)) for k in range(1, 12)), hours=1)
        outcome = governed(
            small,
            plan_of(
                small,
                trigger(KS2, minute(0)),
                trigger(SS2, minute(0), AFTER),
                trigger(KS3, minute(units) + SECOND),
                adv=adv_at((-HOUR, 4800), (minute(units), 3600)),
                limit=lambda book, at: 1 + UNIT,
            ),
        )
        joined = outcome.protective_schedule_events[-1]
        assert (joined.reference_quantities, joined.splitting_gate) == ((d(40 - units),), gate)
        assert [row[-1] for row in children(outcome)] == ["filled"] * units + [reason]
        assert position_at_end(outcome) == 40 - units - (reason == "filled")
    # the shared reference still blocks behind a full-closure reference that does not
    small = Small(quantity=F(100), books=books, hours=1)
    outcome = governed(
        small,
        plan_of(
            small,
            trigger(SS2, minute(0), AFTER),
            trigger(KS3, minute(1)),
            adv=adv_at((-HOUR, 4800), (minute(1), 12_000)),
        ),
    )
    assert [item.splitting_gate for item in outcome.protective_schedule_events] == [GATE.APPLIES, GATE.DOES_NOT_APPLY]
    assert outcome.protective_children == ()


def test_a_child_without_an_eligible_book_stays_pending_through_a_join() -> None:
    # WC-28, WC-80, E-17
    whole, short = in_flight(), in_flight(LONG, (Book(minute(5)),))
    facts = (trigger(SS2, minute(0), AFTER), trigger(KS3, minute(6)))
    adv = adv_at((-HOUR, 4800), (minute(6), 3600))
    pending = governed(short, plan_of(short, *facts, adv=adv, limit=one_hundredth))
    (child,) = pending.protective_children
    assert pending.pending_protective_child_digest == child.child_digest
    assert [row[0] for row in events(pending)] == [EVENT.OPENED, EVENT.JOINED]
    resolved = governed(whole, plan_of(whole, *facts, adv=adv, limit=one_hundredth))
    assert resolved.pending_protective_child_digest is None
    assert children(resolved)[0][-1] == GATE_AT_FILL


# --- E. the proven integrity class ----------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("kind", [KS4, SS4])
def test_an_integrity_attempt_asks_for_the_whole_remainder_outside_every_size_limit(side: str, kind: object) -> None:
    # WC-17, WC-44, WC-49, R-22, E-01, E-10, E-11, E-12, E-15
    # the fill model takes 4 of a book of 200, no request bound is proven, and the ADV is small
    small = Small(side=side, books=tuple(Book(minute(k), depth=F(200)) for k in (1, 2, 3, 4)), hours=1)
    outcome = governed(small, plan_of(small, trigger(kind, minute(0), UNPROVEN), limit=lambda book, at: None))  # type: ignore[arg-type]
    assert children(outcome) == [
        (kind, minute(0), 10, PARTIAL, 4, minute(1), "visible_depth_cap_partial_remainder_cancelled"),
        (kind, minute(1), 6, PARTIAL, 4, minute(2), "visible_depth_cap_partial_remainder_cancelled"),
        (kind, minute(2), 2, FILLED, 2, minute(3), "filled"),
    ]
    assert events(outcome) == [
        (EVENT.OPENED, kind, minute(0), "AFTER_FILLS", minute(0), 0, 0, 10),  # its deadline is its own instant
        (EVENT.DISCHARGED, None, minute(3), "FILL", None, 10, 10, 0),
    ]
    assert position_at_end(outcome) == 0


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("kind", [KS4, SS4])
def test_the_gate_admits_an_integrity_attempt_at_equality_and_refuses_it_above(side: str, kind: object) -> None:
    # WC-48, WC-49, WC-50, WC-51, WC-53, R-15, R-22, E-16, E-34
    # the parent quantity is tested, never a cap, and an unproven ADV admits nothing either
    applies = refusal("ENGINE_UNREPRESENTABLE", "splitting_gate")
    for quantity, adv, reason in (
        (F(48), F(4800), "filled"),
        (F(48) + UNIT, F(4800), applies),
        (F(100), F(4800), applies),
        (F(240), F(4800), applies),
        (F(10), None, refusal("CAP_UNPROVEN", "splitting_gate")),
    ):
        small = Small(side=side, quantity=quantity, books=tuple(Book(minute(k)) for k in (1, 2, 3)), hours=1)
        outcome = governed(small, plan_of(small, trigger(kind, minute(0), UNPROVEN), adv=adv))  # type: ignore[arg-type]
        executed = minute(1) if reason == "filled" else None
        sent = children(outcome)
        assert sent == [
            (kind, minute(0), quantity, FILLED if executed else REJECTED, quantity if executed else 0, executed, reason)
        ], quantity
        assert abs(position_at_end(outcome)) == (0 if executed else quantity)
        assert len(outcome.fee_cashflows) == (2 if executed else 1)  # a refused attempt has no fill and no fee
        assert (outcome.protective_children[0].decision_book_record_digest is None) is False


def test_a_refused_integrity_attempt_recurs_only_when_the_remainder_changed() -> None:
    # WC-54, R-22, E-34, FC-8
    applies = refusal("ENGINE_UNREPRESENTABLE", "splitting_gate")
    # a decision exit takes 70 of 100 off after the gate refused KS-4's attempt: the 30 left are asked for whole and refused
    # again, though they lie below 48, and no later book brings a third attempt for the same 30
    small = Small(
        quantity=F(100),
        rates=(lifet.NEUTRAL,),
        books=(Book(D1 + 21 * SECOND, depth=F(3500)), *(Book(D1 + minute(k)) for k in (10, 11, 12))),
        hours=9,
    )
    outcome = governed(small, plan_of(small, trigger(KS4, D1 - minute(10), UNPROVEN)))
    assert children(outcome) == [
        (KS4, D1 - minute(10), 100, REJECTED, 0, None, applies),
        (KS4, D1 + 21 * SECOND, 30, REJECTED, 0, None, applies),
    ]
    assert position_at_end(outcome) == 30
    # behind a STOP it never competes: the v1 obligation keeps the one place until it has closed the position
    small = Small(
        quantity=F(100),
        marks=((seen(minute(1)), F("98.8")),),
        books=(Book(minute(2), depth=F(3500)), Book(minute(3), half_spread=F(-1)), Book(minute(4))),
        hours=1,
    )
    outcome = governed(small, plan_of(small, trigger(KS4, minute(0), UNPROVEN)))
    assert children(outcome) == [(KS4, minute(0), 100, REJECTED, 0, None, applies)]
    assert [F(item.requested_quantity) for item in outcome.protective_attempts] == [100, 30, 30]
    assert events(outcome)[-1] == (EVENT.DISCHARGED, None, minute(4), "FILL", None, 100, 0, 0)


def test_an_integrity_join_after_a_reduction_is_decided_by_both_references() -> None:
    # WC-52, R-12, R-22, E-34
    # KS-2 has filled 2 of 40, one per child, when KS-4 joins; the ADV frozen there decides
    small = Small(quantity=F(40), books=tuple(Book(minute(k)) for k in (1, 2, 8, 9)), hours=1)
    for adv, reason in ((F(3600), refusal("ENGINE_UNREPRESENTABLE", "splitting_gate")), (F(3800), "filled")):
        outcome = governed(
            small,
            plan_of(
                small,
                trigger(KS2, minute(0)),
                trigger(KS4, minute(3), UNPROVEN),
                adv=adv_at((-HOUR, 4800), (minute(3), adv)),
                limit=lambda book, at: 1 + UNIT if at <= minute(2) else None,  # and no bound for the attempt of KS-4
            ),
        )
        integrity = [row for row in children(outcome) if row[0] is KS4]
        assert integrity[0][2] == 38 and integrity[0][-1] == reason, adv
        joined = next(item for item in outcome.protective_schedule_events if item.obligation_kind is KS4)
        assert (joined.reference_quantities, F(joined.closed_quantity), F(joined.consumed_quantity)) == ((d(38),), 2, 2)
    # and the gate of the shared reference blocks behind a full-closure one whose own gate does not apply
    small = replace(small, quantity=F(100))
    facts = (trigger(KS2, minute(0)), trigger(KS4, minute(3), UNPROVEN))
    outcome = governed(small, plan_of(small, *facts, adv=adv_at((-HOUR, 4800), (minute(3), 12_000))))
    gates = [item.splitting_gate for item in outcome.protective_schedule_events]
    assert gates == [GATE.APPLIES, GATE.DOES_NOT_APPLY]
    assert children(outcome) == [
        (KS4, minute(3), 100, REJECTED, 0, None, refusal("ENGINE_UNREPRESENTABLE", "splitting_gate"))
    ]


def test_an_integrity_attempt_needs_a_flatten_window_and_the_protective_window() -> None:
    # WC-46, E-08, E-23, E-24
    small = Small(books=tuple(Book(minute(k)) for k in (1, 2, 3)), hours=1)
    plan = plan_of(small, trigger(KS4, minute(0), UNPROVEN))
    none = governed(small, plan, flatten_windows=())
    assert none.protective_children == ()  # every book comes from the threatened component: nothing is even asked
    assert [row[0] for row in events(none)] == [EVENT.OPENED]
    until = (HistoricalExecutionFlattenWindow(T0 + minute(0), T0 + minute(1), digest("flatten")),)
    lost = governed(small, plan, flatten_windows=until)
    assert children(lost) == [
        (KS4, minute(0), 10, REJECTED, 0, minute(1), "governed_paper_flatten_authority_missing_at_fill")
    ]
    window = (HistoricalExecutionProtectiveWindow(T0 - HOUR, T0 + minute(0), "a" * 64),)
    unauthorized = governed(small, plan, protective_windows=window)
    assert children(unauthorized) == [
        (KS4, minute(0), 10, REJECTED, 0, None, "governed_paper_protective_authority_missing")
    ]


def test_the_attempt_after_a_refused_reduction_child_serves_the_integrity_trigger_whole() -> None:
    # WC-61, WC-87, WC-88, R-22, E-21
    # the child of 0.01 sent at minute 28 meets, 1 ns before minute 30, a book whose limit (a) is 0.008; KS-4 joined at 29
    books = (
        Book(minute(28)),
        Book(minute(30) - 1, depth=F(800)),
        Book(minute(31), depth=F(800)),
        Book(minute(32), depth=F(800)),
    )
    for side in SIDES:
        small = Small(side=side, quantity=F(40), books=books, hours=1)
        for adv, first, later in (
            (F(3600), GATE_AT_FILL, [(40, REJECTED, 0)]),
            (F(4000), refusal("DEPTH_CAP_EXCEEDED", "request_bound_at_fill"), [(40, PARTIAL, 16), (24, PARTIAL, 16)]),
        ):
            outcome = governed(
                small,
                plan_of(
                    small,
                    trigger(SS2, minute(0), AFTER),
                    trigger(KS4, minute(29), UNPROVEN),
                    adv=adv_at((-HOUR, 4800), (minute(29), adv)),
                    limit=lambda book, at: {minute(28): F("0.01") + UNIT, minute(30) - 1: F("0.008")}.get(book),
                ),
            )
            sent = children(outcome)
            assert sent[0] == (SS2, minute(28), F("0.01"), REJECTED, 0, minute(30) - 1, first)
            assert [(row[0], *row[2:5]) for row in sent[1 : 1 + len(later)]] == [(KS4, *row) for row in later]
            assert sent[1][1] == minute(30) - 1


# --- F. participation, impact and exposure ---------------------------------------------------------------------------------------------------


def test_the_time_weighted_cap_binds_every_reference_and_halves_without_a_proven_state() -> None:
    # 13.3; WC-83, T-11, R-12, R-13, R-16, R-35
    # 5 of 10 were closed by reduction children, KS-3 joins at minute 20: nothing is allowed through minute 50
    books = tuple(Book(minute(k)) for k in (1, 21, 49, 50, 95, 96, 97))
    small = Small(books=books, hours=3)
    late = minute(95)  # 75 minutes from the full-closure reference the cap equals F = 5: still nothing
    for healthy, expected in ((True, [(minute(96), F("0.066666666666666666"))]), (False, [])):
        outcome = governed(small, plan_of(small, trigger(KS2, minute(0)), trigger(KS3, minute(20)), healthy=healthy))
        sent = [(row[1], row[2]) for row in children(outcome)]
        assert sent[0] == (minute(0), 5)
        assert late not in [at for at, _ in sent]
        assert sent[1:2] == expected, healthy


def test_a_closure_by_ss3_alone_has_no_time_weighted_cap_and_a_missing_reading_blocks() -> None:
    # 13.3; WC-11, R-15, R-35
    small = Small(books=tuple(Book(minute(k)) for k in (3, 4)), hours=1)
    outcome = governed(small, plan_of(small, trigger(SS3, minute(0), AFTER)))
    assert children(outcome)[0][:3] == (SS3, minute(3), 2)  # 10 x 3 / 15
    blocked = governed(
        small,
        plan_of(
            small,
            trigger(SS2, minute(0), AFTER),
            trigger(SS3, minute(1), AFTER),
            adv=adv_at((-HOUR, 4800), (minute(1), None)),
        ),
    )
    assert blocked.protective_children == ()
    assert [item.splitting_gate for item in blocked.protective_schedule_events] == [GATE.DOES_NOT_APPLY, GATE.UNPROVEN]
    unread = governed(small, plan_of(small, trigger(KS2, minute(0)), adv=()))
    assert unread.protective_children == ()
    assert unread.protective_schedule_events[0].reference_adv is None


@pytest.mark.parametrize("side", SIDES)
def test_an_impact_above_one_percent_pauses_nonurgent_children_for_exactly_300_seconds(
    side: str,
) -> None:
    # WC-12, WC-13, R-16, R-35, E-26, E-27
    # the decision mid is 100; the fill price lands exactly 1 away from it, and one price unit further
    pause = 300 * SECOND
    for price, paused in ((favourable(side, "-1"), False), (favourable(side, "-1.000000000000000001"), True)):
        raw = price / (1 - sign_of(side) * F(5, 10_000))  # the fill model moves the mid by its floor of 5 bps
        books = (
            Book(minute(0)),
            Book(minute(1), mid=F(round(raw * 10**18), 10**18), depth=F(100)),
            Book(minute(2)),
            Book(minute(1) + pause - 1),
            Book(minute(1) + pause),
            Book(minute(7)),
        )
        small = Small(side=side, books=books, hours=1)
        outcome = governed(small, plan_of(small, trigger(KS2, minute(0)), limit=F(3)))
        sent = children(outcome)
        assert sent[0][:5] == (KS2, minute(0), 3 - UNIT, PARTIAL, 2)
        fill = next(item for item in outcome.fills if item.intent_id == outcome.protective_children[0].child_id)
        assert F(fill.fill_price) == price
        assert sent[1][1] == (minute(1) + pause if paused else minute(1)), price


def test_an_impact_pause_never_holds_an_integrity_attempt() -> None:
    # WC-95, R-22, IR-5
    books = (Book(minute(1), mid=F(98), depth=F(100)), Book(minute(3)), Book(minute(4)))
    small = Small(books=books, hours=1)
    outcome = governed(small, plan_of(small, trigger(KS2, minute(0)), trigger(KS4, minute(2), UNPROVEN)))
    assert [(row[0], row[1], row[2]) for row in children(outcome)] == [(KS2, minute(0), 5), (KS4, minute(2), 8)]
    assert position_at_end(outcome) == 0


def test_an_odd_position_ends_half_a_unit_short_of_its_reduction_target() -> None:
    # 13.4; R-34, E-29, OB-7
    small = Small(quantity=1 + UNIT, books=tuple(Book(minute(k)) for k in (1, 2, 3)), hours=1)
    outcome = governed(small, plan_of(small, trigger(KS2, minute(0))))
    assert [row[2] for row in children(outcome)] == [F(1, 2)]
    assert position_at_end(outcome) == F(1, 2) + UNIT  # half a unit is still owed, and nothing is rounded up


# --- G. decision exits, day changes, restarts and replays ---------------------------------------------------------------------------------------


def test_a_decision_exit_counts_in_what_is_closed_and_never_in_what_children_consumed() -> None:
    # WC-71, WC-94, R-06, E-34
    # KS-3 opens 10 minutes before the second decision, whose exit fills 70 of 100; the gate (100 > 48) admits no child
    small = Small(
        quantity=F(100),
        rates=(lifet.NEUTRAL,),
        books=(Book(D1 + 21 * SECOND, depth=F(3500)), Book(D1 + 10 * MINUTE)),
        hours=9,
    )
    at = D1 - 10 * MINUTE
    outcome = governed(small, plan_of(small, trigger(KS3, at)))
    assert outcome.protective_children == ()
    assert [(F(item.requested_quantity), F(item.filled_quantity)) for item in outcome.fills] == [(100, 100), (100, 70)]
    assert position_at_end(outcome) == 30
    # with room under the gate, the closure goes on from what is left: the exit's 7 count in C and not in F
    small = replace(small, quantity=F(10), books=(Book(D1 + 21 * SECOND, depth=F(350)), Book(D1 + 25 * MINUTE)))
    outcome = governed(small, plan_of(small, trigger(KS3, at), trigger(SS3, D1 + MINUTE, AFTER), adv=F(10**7)))
    joined = outcome.protective_schedule_events[1]
    assert (F(joined.closed_quantity), F(joined.consumed_quantity), F(joined.remaining_quantity)) == (7, 0, 3)
    first = next(row for row in children(outcome) if row[1] > D1 + 21 * SECOND)
    assert first[0] is KS3 and first[2] <= 3


def test_a_held_direction_never_adds_back_what_a_reduction_closed() -> None:
    # WC-26, R-23, R-33, E-04, OB-4
    small = Small(books=(Book(minute(1)), Book(D1 + 21 * SECOND)), hours=9)
    outcome = governed(small, plan_of(small, trigger(KS2, minute(0))))
    later = [item for item in outcome.intents if item.decision_sequence == 1]
    assert [F(item.delta_quantity) for item in later] == [5]  # the strategy would buy the half back
    refused = next(item for item in outcome.fills if item.intent_id == later[0].intent_id)
    assert (refused.outcome, refused.reason) == (REJECTED, "governed_paper_same_side_add_unsupported")
    assert position_at_end(outcome) == 5


def test_an_entry_after_the_discharge_starts_a_fresh_excursion() -> None:
    # T-19, OB-5
    # KS-3 closes the first excursion; the next decision enters again and carries neither schedule, budget nor stop over
    books = (
        *(Book(minute(k)) for k in (31, 32)),
        Book(D1 + 21 * SECOND, depth=F(1000), mid=opening_mid(LONG)),
        Book(D1 + 10 * MINUTE),
        Book(D1 + 11 * MINUTE),
    )
    small = Small(books=books, marks=((seen(minute(20)), F(101)),), hours=9)
    end = small.end - T0
    outcome = governed(
        small,
        plan_of(small, trigger(SS3, minute(0), AFTER), trigger(KS2, D1 + 5 * MINUTE), limit=lambda book, at: F(10**6)),
        incubation_decision_sequences=(0, 1),
    )
    assert [(row[0], row[1], row[2]) for row in children(outcome)] == [(SS3, minute(31), 10), (KS2, D1 + 5 * MINUTE, 5)]
    first, second = outcome.excursion_protections
    assert (first.closed_at_ns - T0, second.opened_at_ns - T0, second.closed_at_ns) == (
        minute(32),
        D1 + 21 * SECOND,
        None,
    )
    assert second.max_hold_deadline_ns == second.opened_at_ns + DAY > T0 + end
    steps = [item for item in outcome.stop_steps if item.protection_id == second.protection_id]
    assert F(steps[0].favourable_price) == F(second.basis_price) and steps[0].step_sequence == 0
    schedules = [(item.schedule_id, item.event_sequence) for item in outcome.protective_schedule_events]
    assert [sequence for _, sequence in schedules] == [0, 1, 0] and schedules[0][0] != schedules[2][0]
    ids = [item.child_sequence for item in outcome.protective_children]
    assert ids == [0, 1]


def test_an_absorbing_level_meets_a_later_opening_and_an_expired_one_does_not() -> None:
    # R-26, RD-2, CO-2
    small = Small(books=tuple(Book(minute(k)) for k in (1, 2, 40)), hours=1)
    held = (
        (trigger(KS3, -HOUR), True),
        (trigger(KS2, -HOUR, held=minute(0)), True),
        (trigger(KS2, -HOUR, held=0), False),  # the bound fell at the opening's own instant
        (trigger(SS2, -HOUR, AFTER), False),  # one reading of the system state claims no persistence
        (trigger(SS2, 0, AFTER), True),
        (trigger(KS2, 0, BEFORE, held=1), True),
    )
    for proof, acts in held:
        outcome = governed(small, plan_of(small, proof))
        found = [(row[0], row[1], row[2], row[3]) for row in events(outcome)][:1]
        assert found == ([(EVENT.OPENED, proof.trigger_kind, 0, "AFTER_FILLS")] if acts else []), proof


def test_a_schedule_crosses_the_utc_day_and_a_shorter_evaluation_is_its_prefix() -> None:
    # T-20, R-27, E-17, E-36, CO-7
    midnight = lifet.ANCHOR + DAY - T0
    books = tuple(Book(midnight + k * MINUTE) for k in (-20, -10, -3, 0, 4, 9, 14, 25))
    small = Small(books=books, marks=((midnight - 30 * MINUTE, F("100.6")),), hours=18)
    whole = governed(
        small,
        plan_of(small, trigger(KS3, midnight - 15 * MINUTE), trigger(SS3, midnight - 8 * MINUTE, AFTER), adv=F(10**7)),
    )
    assert position_at_end(whole) == 0
    rows = children(whole)
    assert min(row[1] for row in rows) < midnight < max(row[5] for row in rows if row[5] is not None)
    short = replace(small, hours=16)  # the same facts, evaluated to midnight alone
    cut = governed(
        short,
        plan_of(short, trigger(KS3, midnight - 15 * MINUTE), trigger(SS3, midnight - 8 * MINUTE, AFTER), adv=F(10**7)),
    )
    assert cut.evaluation_end_ns == T0 + midnight
    (pending,) = [item for item in cut.protective_children if item.child_digest == cut.pending_protective_child_digest]
    assert children(cut)[-1][-1] == "execution_window_closed"  # its book is the one of midnight itself

    def prefix(outcome: object, *excluded: int) -> str:
        return historical_execution_governed_paper_prefix_digest(
            outcome,  # type: ignore[arg-type]
            before_ns=T0 + midnight,
            excluded_protective_child_times=excluded,
        )

    assert prefix(whole, pending.attempt_time_ns) == prefix(cut, pending.attempt_time_ns)
    assert prefix(whole) != prefix(cut)  # the end of the shorter evaluation left that one child unresolved
    changed = replace(cut, protective_schedule_events=cut.protective_schedule_events[:1])
    assert prefix(whole, pending.attempt_time_ns) != prefix(changed, pending.attempt_time_ns)
    changed = replace(cut, stop_steps=cut.stop_steps[:1])
    assert prefix(whole, pending.attempt_time_ns) != prefix(changed, pending.attempt_time_ns)


def test_a_replay_reproduces_every_byte_and_the_payload_names_its_own_fields() -> None:
    # T-23, R-29, E-36
    small = in_flight()
    plan = plan_of(small, trigger(SS2, minute(0), AFTER), trigger(KS4, minute(6), UNPROVEN), limit=one_hundredth)
    first, second = governed(small, plan), governed(small, plan)
    payload = historical_execution_governed_paper_outcome_to_dict(first)
    assert payload == historical_execution_governed_paper_outcome_to_dict(second)
    assert {"stop_steps", "protective_schedule_events", "protective_schedule_ledger_digest"} <= set(payload)
    for name in ("stop_steps", "protective_schedule_events", "protective_children"):
        assert len(payload[name]) == len(getattr(first, name)) > 0  # type: ignore[arg-type]
    for changed in (
        replace(first, protective_schedule_events=first.protective_schedule_events[1:]),
        replace(first, stop_steps=()),
        replace(first, protective_children=()),
    ):
        assert historical_execution_governed_paper_outcome_digest(changed) != first.outcome_digest


# --- H. versions, canonical form and the economics result v3 --------------------------------------------------------------------------------------


def test_policy_v3_and_schedule_v11_need_each_other() -> None:
    # T-24, R-30, E-37, VV-1, VV-2
    unified, accepted = Small(hours=1), Small(hours=1, management="v2")
    plan = plan_of(unified)
    v9 = schedule_of(
        accepted,
        plan,
        schema_version=HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
        protective_plan=None,
    )
    for small, schedule in ((accepted, schedule_of(accepted, plan)), (unified, v9)):
        result = baseline(small)
        with pytest.raises(HistoricalExecutionEconomicsError, match="admission_schedule_version_mismatch"):
            simulate_historical_execution_governed_paper(
                result, expected_result_digest=result.result_digest, schedule=schedule
            )
    result = baseline(accepted)
    outcome = simulate_historical_execution_governed_paper(
        result, expected_result_digest=result.result_digest, schedule=v9
    )
    assert outcome.simulated and outcome.schema_version == "historical-execution-governed-paper-outcome.v4"
    names = set(historical_execution_governed_paper_outcome_to_dict(outcome))
    assert not names & {"stop_steps", "protective_schedule_events"}


def test_without_a_trigger_the_unified_rerun_differs_from_the_accepted_one_by_its_stop_alone() -> None:
    # VV-2
    unified, accepted = Small(hours=1), Small(hours=1, management="v2")
    result = baseline(accepted)
    legacy = simulate_historical_execution_governed_paper(
        result,
        expected_result_digest=result.result_digest,
        schedule=schedule_of(
            accepted,
            plan_of(accepted),
            schema_version=HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
            protective_plan=None,
        ),
    )
    outcome = governed(unified, plan_of(unified))
    facts = ("fill_price", "filled_quantity", "execution_time_ns", "outcome", "reason")
    assert [[getattr(item, name) for name in facts] for item in outcome.fills] == [
        [getattr(item, name) for name in facts] for item in legacy.fills
    ]
    assert [item.equity for item in outcome.valuations] == [item.equity for item in legacy.valuations]


def test_schedule_v11_carries_its_plan_alone_and_v9_keeps_its_payload() -> None:
    # T-24, R-30, E-37, VV-2
    small = Small(hours=1)
    v11 = schedule_of(small, plan_of(small, trigger(KS2, minute(0))))
    assert canonical_historical_execution_admission_schedule(v11) == v11
    payload = historical_execution_admission_schedule_to_dict(v11)
    v9 = replace(
        v11,
        schema_version=HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
        protective_plan=None,
    )
    assert set(payload) - set(historical_execution_admission_schedule_to_dict(v9)) == {"protective_plan"}
    for changed, code in (
        (replace(v9, protective_plan=v11.protective_plan), "protective_plan_needs_schema_v11"),
        (replace(v11, protective_plan=None), "admission_schedule_malformed:protective_plan"),
        (replace(v11, protective_plan={}), "admission_schedule_malformed:protective_plan"),
    ):
        with pytest.raises(HistoricalExecutionEconomicsError, match=code):
            canonical_historical_execution_admission_schedule(changed)


def test_a_malformed_plan_is_refused_field_by_field() -> None:
    # VV-1
    small = Small(hours=1)
    proof, step = trigger(KS2, minute(0), held=minute(1)), state_step(minute(0), 2)
    adv, window = adv_at((0, 5))[0], HistoricalExecutionLiquidityWindow(1, 2, "a" * 64)
    bound = HistoricalExecutionRequestBound(1, "a" * 64, BUY, "1/2", "1")
    cases = (
        ("triggers", (proof, proof), "protective_triggers_not_strictly_increasing"),
        ("triggers", [proof], "admission_schedule_malformed:protective_plan"),
        ("triggers", (replace(proof, trigger_kind="KS2_REDUCE"),), "protective_trigger"),
        ("triggers", (replace(proof, order="BEFORE_FILLS"),), "protective_trigger"),
        ("triggers", (replace(proof, time_ns=True),), "protective_trigger_time_ns"),
        ("triggers", (replace(proof, proof_digest="A" * 64),), "protective_trigger_proof_digest"),
        ("triggers", (replace(proof, held_until_ns=proof.time_ns - 1),), "held_until_before_its_proof"),
        ("state_steps", (step, step), "risk_state_steps_not_strictly_increasing"),
        ("state_steps", (replace(step, kill_switch_after=3),), "risk_state_step_levels"),
        ("state_steps", (replace(step, kill_switch_acting=5),), "risk_state_step_levels"),
        ("state_steps", (replace(step, system_state_acting=-1),), "risk_state_step_system_state_acting"),
        ("reference_advs", (adv, adv), "reference_advs_not_strictly_increasing"),
        ("reference_advs", (replace(adv, adv="0"),), "reference_adv_not_positive"),
        ("reference_advs", (replace(adv, adv="5.0"),), "reference_adv"),
        ("reference_advs", (replace(adv, adv=5),), "reference_adv"),
        ("liquidity_windows", (window, window), "liquidity_windows_not_ordered_disjoint"),
        ("liquidity_windows", (replace(window, window_end_ns=1),), "liquidity_window_empty"),
        ("request_bounds", (bound, bound), "request_bounds_not_strictly_increasing"),
        ("request_bounds", (replace(bound, passes_below="2"),), "request_bound_contradictory"),
        ("request_bounds", (replace(bound, passes_below="-1"),), "request_bound_negative"),
        ("request_bounds", (replace(bound, side="BUY"),), "request_bound"),
    )
    for name, value, code in cases:
        plan = replace(HistoricalExecutionProtectivePlan(), **{name: value})
        with pytest.raises(HistoricalExecutionEconomicsError, match=code):
            canonical_historical_execution_admission_schedule(schedule_of(small, plan))


def test_the_economics_result_v3_seals_its_stop_path_and_survives_no_change() -> None:
    # T-22, T-24, VV-1
    small = Small(marks=((seen(20 * MINUTE), F("100.7")),), hours=1)
    result = baseline(small)
    assert result.schema_version == "historical-execution-economics.v3"
    assert [F(item.favourable_price) for item in result.stop_steps] == [100, F("100.7")]
    assert verify_historical_execution_economics(result).intact
    payload = historical_execution_economics_to_dict(result)
    assert historical_execution_economics_from_payload(payload) == result
    forged = replace(result, stop_steps=result.stop_steps[:1])
    assert not verify_historical_execution_economics(forged).intact
    legacy = baseline(replace(small, management="v2"))
    assert legacy.schema_version == "historical-execution-economics.v2"
    assert "stop_steps" not in historical_execution_economics_to_dict(legacy)


# --- I. what the record of an order says of its request ---------------------------------------------------------------------------------------------

NO_WINDOW = "governed_paper_protective_authority_missing"
NO_WINDOW_AT_FILL = f"{NO_WINDOW}_at_fill"
UNUSABLE = {  # books the fill model rejects, with the reason it gives
    "book_crossed": {"half_spread": F(-1, 100)},
    "spread_exceeds_max": {"half_spread": F(1)},
    "insufficient_depth": {"depth": F(0)},
}


def window_until(end: int) -> dict[str, object]:
    return {"protective_windows": (HistoricalExecutionProtectiveWindow(T0 - HOUR, T0 + end, "a" * 64),)}


def accounts(outcome: object) -> list[tuple]:
    """``(reason, requested, filled, cancelled)`` of every protective order, in the order of their records."""

    orders = {item.attempt_id for item in outcome.protective_attempts}  # type: ignore[attr-defined]
    orders |= {item.child_id for item in outcome.protective_children}  # type: ignore[attr-defined]
    return [
        (item.reason, F(item.requested_quantity), F(item.filled_quantity), F(item.cancelled_quantity))
        for item in outcome.fills  # type: ignore[attr-defined]
        if item.intent_id in orders
    ]


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("unusable", [None, *UNUSABLE], ids=lambda item: item or "usable")
def test_a_nonurgent_child_that_was_not_admitted_has_nothing_cancelled(side: str, unusable: str | None) -> None:
    # WC-20, WC-22, WC-28, WC-59, WC-60, WC-74, WC-76, WC-77; R-17, E-07, E-16, E-17, E-23, EX-6, EX-14
    """KS-2 asks for 20 of 40 at minute 0, and minute 1 brings the first book. Everything but the request bound is asked
    before the model reads that book, so its state changes nothing."""

    first = Book(minute(1), **({} if unusable is None else UNUSABLE[unusable]))  # type: ignore[arg-type]
    small = Small(side=side, quantity=F(40), books=(first,), hours=1)
    half = trigger(KS2, minute(0))
    joins, late = trigger(KS3, minute(F(1, 2))), minute(F(1, 4))
    for reason, plan, bounds in (
        (NO_WINDOW, plan_of(small, half), window_until(minute(0))),
        (NO_WINDOW_AT_FILL, plan_of(small, half), window_until(minute(1))),
        (GATE_AT_FILL, plan_of(small, half, joins, adv=adv_at((-HOUR, 4800), (late, 3600))), {}),
        (GATE_UNPROVEN_AT_FILL, plan_of(small, half, joins, adv=adv_at((-HOUR, 4800), (late, None))), {}),
    ):
        outcome = governed(small, plan, **bounds)
        assert accounts(outcome) == [(reason, 20, 0, 0)]
        assert (position_at_end(outcome), len(outcome.fee_cashflows)) == (sign_of(side) * 40, 1)
        assert outcome.pending_protective_child_digest is None
    # a reference whose start has no order against the fill; the attempt of KS-4 behind it then meets no book at all
    outcome = governed(small, plan_of(small, half, trigger(KS4, minute(1), UNPROVEN)))
    unordered = refusal("CAP_UNPROVEN", "reference_order_at_fill")
    assert accounts(outcome) == [(unordered, 20, 0, 0), ("no_eligible_book_observation", 40, 0, 0)]
    # the strict bound is read off the book, behind the model's own tests of it
    for at_execution, code in ((F(20), "DEPTH_CAP_EXCEEDED"), ((None, F(21)), "CAP_UNPROVEN"), (None, "CAP_UNPROVEN")):
        plan = plan_of(small, half, limit=lambda book, at, late=at_execution: {0: F(21)}.get(book, late))
        found = accounts(governed(small, plan))
        assert found[0] == (
            (refusal(code, "request_bound_at_fill"), 20, 0, 0) if unusable is None else (unusable, 20, 0, 20)
        )


@pytest.mark.parametrize("kind", [KS4, SS4])
@pytest.mark.parametrize("unusable", [None, *UNUSABLE], ids=lambda item: item or "usable")
def test_an_integrity_attempt_that_was_not_admitted_has_nothing_cancelled(
    kind: HistoricalProtectiveObligationKind, unusable: str | None
) -> None:
    # WC-46, WC-49, WC-50, WC-51, WC-53, R-15, R-22, E-16, E-17, E-23, E-24, E-34, EX-6, EX-14
    first = Book(minute(1), **({} if unusable is None else UNUSABLE[unusable]))  # type: ignore[arg-type]
    small = Small(quantity=F(40), books=(first,), hours=1)
    proof = trigger(kind, minute(0), UNPROVEN)
    flatten = (HistoricalExecutionFlattenWindow(T0 + minute(0), T0 + minute(1), digest("flatten")),)
    for reason, adv, bounds in (
        (NO_WINDOW, ADV, window_until(minute(0))),
        (NO_WINDOW_AT_FILL, ADV, window_until(minute(1))),
        ("governed_paper_flatten_authority_missing_at_fill", ADV, {"flatten_windows": flatten}),
        (refusal("ENGINE_UNREPRESENTABLE", "splitting_gate"), F(3600), {}),
        (refusal("CAP_UNPROVEN", "splitting_gate"), None, {}),
    ):
        outcome = governed(small, plan_of(small, proof, adv=adv), **bounds)
        assert accounts(outcome) == [(reason, 40, 0, 0)]
        assert (position_at_end(outcome), len(outcome.fee_cashflows)) == (40, 1)
        assert F(outcome.protective_children[0].demanded_quantity) == 40  # the whole remainder is demanded all the same
    admitted = accounts(governed(small, plan_of(small, proof)))
    assert admitted[0] == (("filled", 40, 40, 0) if unusable is None else (unusable, 40, 0, 40))


@pytest.mark.parametrize("cause", ["STOP", "MAX_HOLD"])
@pytest.mark.parametrize("unusable", [None, *UNUSABLE], ids=lambda item: item or "usable")
def test_a_v1_attempt_that_was_not_admitted_has_nothing_cancelled(cause: str, unusable: str | None) -> None:
    # WC-22, WC-72, E-15, E-17, E-22, E-23, EX-14, EX-18
    due = minute(0) if cause == "STOP" else DAY
    first = Book(due + MINUTE, **({} if unusable is None else UNUSABLE[unusable]))  # type: ignore[arg-type]
    small = Small(
        books=(first,),
        marks=((seen(due), F("98.8")),) if cause == "STOP" else (),
        hours=1 if cause == "STOP" else 25,
    )
    plan = plan_of(small)
    for reason, end in ((NO_WINDOW, due), (NO_WINDOW_AT_FILL, due + MINUTE)):
        outcome = governed(small, plan, **window_until(end))
        assert accounts(outcome) == [(reason, 10, 0, 0)]
        assert (position_at_end(outcome), len(outcome.fee_cashflows)) == (10, 1)
        assert outcome.protective_obligations[0].discharged_at_ns is None
    # with its window the attempt reaches the model; the one behind a rejected book finds no other book and stays pending
    admitted = governed(small, plan)
    pending = ("no_eligible_book_observation", 10, 0, 0)
    assert accounts(admitted) == ([("filled", 10, 10, 0)] if unusable is None else [(unusable, 10, 0, 10), pending])
    assert (admitted.pending_protective_attempt_digest is None) is (unusable is None)


def test_the_model_cancels_exactly_what_it_leaves_of_a_request_it_judged() -> None:
    # WC-17, WC-18, WC-72, E-12, E-15, EX-14, EX-15
    partial = "visible_depth_cap_partial_remainder_cancelled"
    books = tuple(Book(minute(k), depth=F(100)) for k in (1, 2, 3, 4, 5, 6))  # the model takes 2 of each
    small = Small(books=books, hours=1)
    whole = [(partial, 10 - 2 * k, 2, 8 - 2 * k) for k in range(4)]
    assert accounts(governed(small, plan_of(small, trigger(KS4, minute(0), UNPROVEN)))) == [*whole, ("filled", 2, 2, 0)]
    assert accounts(governed(small, plan_of(small, trigger(KS2, minute(0))))) == [
        (partial, 5, 2, 3),
        (partial, 3, 2, 1),
        ("filled", 1, 1, 0),
    ]
    stopped = replace(small, marks=((seen(minute(0)), F("98.8")),))
    assert accounts(governed(stopped, plan_of(stopped))) == [*whole, ("filled", 2, 2, 0)]


def test_every_accepted_schedule_keeps_the_cancelled_quantity_it_states() -> None:
    # VV-2; T-24, E-37
    accepted = Small(books=(Book(minute(1)),), marks=((seen(minute(0)), F("98.8")),), hours=1, management="v2")
    bare = replace(accepted, books=())
    v9 = HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION
    for small, reason, bounds in (
        (accepted, NO_WINDOW, window_until(minute(0))),
        (accepted, NO_WINDOW_AT_FILL, window_until(minute(1))),
        (bare, "no_eligible_book_observation", {}),
    ):
        result = baseline(small)
        schedule = schedule_of(small, plan_of(small), schema_version=v9, protective_plan=None, **bounds)
        outcome = simulate_historical_execution_governed_paper(
            result, expected_result_digest=result.result_digest, schedule=schedule
        )
        assert accounts(outcome) == [(reason, 10, 0, 10)]  # the whole request, as every accepted record states it
        unified = replace(small, management="v3")
        assert accounts(governed(unified, plan_of(unified), **bounds)) == [(reason, 10, 0, 0)]


def test_a_decision_order_keeps_its_accepted_record_under_the_unified_schedule() -> None:
    # EX-17; E-04, VV-2
    small = Small(books=(Book(D1 + 21 * SECOND),), hours=9)
    outcome = governed(small, plan_of(small, trigger(KS4, 0, UNPROVEN)))
    decided = {item.intent_id for item in outcome.intents}
    rows = [(item.reason, item.requested_quantity, item.cancelled_quantity) for item in outcome.fills]
    assert len(decided) == len(rows) == 2  # noqa: PLR2004
    assert rows == [
        ("governed_paper_exposure_halted_at_fill", d(10), d(10)),
        ("governed_paper_exposure_halted", d(10), d(10)),
    ]


def test_the_new_engine_paths_read_no_clock_file_or_float() -> None:
    # T-23, R-30
    for module in (engine, lifecycle_module):
        for node in ast.walk(ast.parse(Path(module.__file__).read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant):
                assert type(node.value) is not float
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {"open", "float", "eval", "exec", "setattr"}
