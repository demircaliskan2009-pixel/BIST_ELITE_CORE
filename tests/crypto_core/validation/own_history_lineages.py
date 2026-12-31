"""Builders of SYNTHETIC, TEST_ONLY governed lineages whose entry gate reads their own history (not a test module, nothing is
collected here).

SYNTHETIC TEST VALUES ONLY. Every record, qualification, capture, policy, approval, proof and registry row here is a synthetic
fixture; none is a real source or a human decision, and none approves anything.

A ``Story`` is what one paper period of the accepted 200-day genesis shows: its final funding rates, marks and books. The
strategy decides every second day at the publication of a final rate and enters SHORT one unit near 40 where that rate is
CARRY. ``sealed_days`` seals it day by day through the public builders. ``settled`` runs the seal's own replay, its fixed point
and entry gate included, over several days at once.

TEST-ONLY SUBSTITUTIONS (``tables``). In production no source, method or basis is admitted and the entry gate refuses every S1
entry. The tables here admit the synthetic artifacts. Every entry rule that no own history decides passes, and so do the
SCALE-1 terms of the calibration, margin, crowding, capacity and risk states. The rules under test stay the production code:
NT-E01, NT-E02, NT-E04, NT-X02, FB-ACTIVATION, ENVELOPE-FIT, SCALE-1's composition with its own-history and Kelly terms, and
PROTECTIVE-LEDGER, with everything behind them. The volatility, liquidity, spread and latency columns of the activation need
288 deep books a day: with ``market`` they are read from the story's own books, without it they are stated allowed.
"""

from __future__ import annotations

import contextlib
import functools
from collections.abc import Iterator
from dataclasses import dataclass, replace
from fractions import Fraction

import pytest

from crypto_core.validation import governed_admitted_variant_paper_execution as seal_module
from crypto_core.validation import governed_paper_edge_activation as activation_module
from crypto_core.validation import governed_paper_entry_safety as gate
from crypto_core.validation import governed_paper_own_history as history_module
from crypto_core.validation import governed_paper_own_history_source as source_module
from crypto_core.validation import governed_paper_protective_plan as plan_module
from crypto_core.validation import governed_paper_regime_state as regime_module
from crypto_core.validation import governed_paper_sizing_chain as sizing_module
from crypto_core.validation.governed_admitted_variant_paper_execution import (
    GovernedPaperDayOwnHistoryInputs,
    build_governed_paper_day_seal,
)
from crypto_core.validation.governed_paper_execution_authority import (
    build_governed_paper_cycle_authority,
    governed_paper_genesis_authority,
)
from crypto_core.validation.governed_paper_own_history_source import (
    GovernedPaperOwnHistoryContext,
    governed_paper_own_history_lineage,
)
from crypto_core.validation.governed_paper_protective_authority import build_governed_paper_protective_authority
from crypto_core.validation.governed_paper_protective_plan import GovernedPaperProtectiveLifecycleContext
from crypto_core.validation.governed_paper_sizing_chain import GovernedPaperSizingContext
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionAdmissionSchedule,
    HistoricalExecutionAdmissionWindow,
    HistoricalExecutionProtectivePlan,
)
from crypto_core.validation.historical_pit_dataset import build_historical_pit_record

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import own_history_worlds as worlds
    import test_governed_admitted_variant_paper_execution as gpe
    import test_governed_paper_ctr_qualification as ctrt
    import test_governed_paper_incubation_authority_lineage as ilt
    import test_governed_paper_market_volume as gmvt
    import test_governed_paper_protective_authority as prot
    import test_governed_paper_protective_ledger as plt
    import test_governed_paper_protective_lifecycle_lineage as life
    import test_governed_paper_protective_lineage as lineage_tests
    import test_governed_paper_regime_state as rst
    import test_governed_paper_risk_lineage as rlt
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import own_history_worlds as worlds
    from tests.crypto_core.validation import test_governed_admitted_variant_paper_execution as gpe
    from tests.crypto_core.validation import test_governed_paper_ctr_qualification as ctrt
    from tests.crypto_core.validation import test_governed_paper_incubation_authority_lineage as ilt
    from tests.crypto_core.validation import test_governed_paper_market_volume as gmvt
    from tests.crypto_core.validation import test_governed_paper_protective_authority as prot
    from tests.crypto_core.validation import test_governed_paper_protective_ledger as plt
    from tests.crypto_core.validation import test_governed_paper_protective_lifecycle_lineage as life
    from tests.crypto_core.validation import test_governed_paper_protective_lineage as lineage_tests
    from tests.crypto_core.validation import test_governed_paper_regime_state as rst
    from tests.crypto_core.validation import test_governed_paper_risk_lineage as rlt

F = Fraction
SECOND, MINUTE, HOUR, DAY = life.SECOND, life.MINUTE, life.HOUR, life.DAY
E = gpe.instant
CARRY, FLAT = "0.003000000000000000", "0.000040000000000000"  # an entry rate, and a positive one that enters nothing
FIRST_SETTLEMENT = 316  # the first funding record: its liability is three days before the genesis
GRID = 5 * MINUTE
CLASSES = ("U1", "U2", "U3", "U4", "U5")
RECORD_START = E(4) + HOUR  # the incubation record: published and ACTIVE from here on
OWN_CHECKS = ("NT-E01", "NT-E02", "NT-E04", "NT-X02")
OWN_TERMS = ("edge_health_alpha_1_6", "de_weight_1_7")


def rate_day(k: int) -> int:
    """The day at whose start the funding record ``k`` is settled and, 10 ns later, published and decided on."""

    return 2 * k - gpe.G_DAY


@dataclass(frozen=True)
class Tip:
    """One SYNTHETIC depth-50 book observation, visible 2 ns after its event."""

    at: int
    mid: Fraction = F(40)
    depth: Fraction = F(1_000)
    half_spread: Fraction = F(1, 100)


@dataclass(frozen=True)
class Story:
    """What one paper period shows (module docstring); a mark of 40 closes every day unless ``marks`` names that instant."""

    days: int
    carries: tuple[int, ...] = ()  # the days whose final rate is CARRY
    marks: tuple[tuple[int, Fraction], ...] = ()  # (event instant, price)
    tips: tuple[Tip, ...] = ()
    delayed: tuple[tuple[int, int], ...] = ()  # (day, delay): the rate settled at its start is published that late
    sampled: tuple[int, ...] = ()  # days with a book before each 5-minute instant, from an hour before to the day's end
    protected_until: int = prot.VALID_UNTIL_DAY  # the day at whose start the lineage's protective authority ends
    reserved: tuple[int, Fraction] | None = None  # (day, price): the reservation price ``settled`` states from it on


@functools.cache
def _values(mid: Fraction, depth: Fraction, half_spread: Fraction) -> dict[str, str]:
    return life.pt.book_values(life.pt.Book(0, depth, mid, half_spread), deep=True)


def _rate(story: Story, k: int):  # noqa: ANN202
    day = rate_day(k)
    record = gpe.funding_record(k, CARRY if day in story.carries else FLAT)
    delay = dict(story.delayed).get(day)
    if delay is None:
        return record
    return build_historical_pit_record(
        series_id=record.series_id,
        data_requirement_key=record.data_requirement_key,
        instrument=record.instrument,
        sequence_id=record.sequence_id,
        event_time_ns=record.event_time_ns,
        available_at_ns=E(day) + delay,
        finalized_at_ns=E(day) + delay,
        revision_vintage_id=record.revision_vintage_id,
        values=record.values,
    )


@functools.cache
def records_of(story: Story) -> tuple:
    last = (gpe.G_DAY + story.days) // 2
    funding = [_rate(story, k) for k in range(FIRST_SETTLEMENT, last + 1)]
    marks = {E(day) - 1_000: F(40) for day in range(-12, story.days + 1)}
    marks.update(story.marks)
    tips = {item.at: item for item in story.tips}
    for day in story.sampled:
        for index in range(-HOUR // GRID, DAY // GRID + 1):
            tips.setdefault(at := E(day) + index * GRID - SECOND, Tip(at))
    rows = [("mark", "mark_price", at, {"mark_price": gpe.d(price)}) for at, price in sorted(marks.items())]
    rows += [
        ("book", "order_book", at, _values(item.mid, item.depth, item.half_spread)) for at, item in sorted(tips.items())
    ]
    series: dict[str, int] = {}
    made = []
    for name, key, event, values in rows:
        series[name] = series.get(name, 0) + 1
        made.append(gpe._record(name, key, series[name], event, event + 2, values))  # noqa: SLF001
    return (*funding, *made)


@functools.cache
def archive(story: Story, day: int):  # noqa: ANN201
    """The archive sealed at E_(day + 1): exactly the records known then."""

    known = tuple(item for item in records_of(story) if gpe.visibility(item) <= E(day + 1))
    return gpe.archive_of(f"paper-archive-own-history-{day}", known)


# --- the synthetic sources ---------------------------------------------------------------------------------------------


@functools.cache
def ctr_source(openings: tuple[int, ...], day: int):  # noqa: ANN201
    """One trade and five full cancels every 30 s around every opening day's first 6 minutes (CTR 5), captured until
    E_(day + 1)."""

    rows = []
    for opening in openings:
        for at in range(E(opening) - 2 * MINUTE, E(opening) + 6 * MINUTE, 30 * SECOND):
            for kind in (*[ctrt.K.ORDER_CANCEL_FULL] * 5, ctrt.K.TRADE):
                rows.append(ctrt.record(len(rows), kind, at))
    known = [item for item in rows if item.receipt_time_ns <= E(day + 1)]
    return ctrt.context(known, through=E(day + 1), instrument=gpe.INS)


@functools.cache
def volume_source(day: int):  # noqa: ANN201
    """The same volume on every UTC day from 32 days before the genesis on, each stated at its very end."""

    first, count = E(-32), 32 + day + 1
    trades = gmvt.month([life.ADV] * count, first)[0]
    statements = [gmvt.statement(first + index * DAY, first + (index + 1) * DAY, trades) for index in range(count)]
    return gmvt.context(
        trades,
        statements,
        through=E(day + 1),
        source=gmvt.qualification(
            instrument=gpe.INS, engine_quantity_semantics_id=gpe.pret.economics_policy_p().quantity_semantics_id
        ),
    )


@functools.cache
def protective_authority(until_day: int = prot.VALID_UNTIL_DAY) -> tuple:
    """The accepted protective authority of the lineage, or one of its kind that is valid until another day."""

    world, inputs, authority = life.lifecycle_world()
    if until_day == prot.VALID_UNTIL_DAY:
        return inputs, authority
    with life.approved_methods():
        other = prot.authority_inputs(
            world,
            authority_id=f"gpe-protective-until-{until_day}",
            position_management_policy=life.v3_policy(),
            valid_until_ns=E(until_day),
        )
        return other, build_governed_paper_protective_authority(other)


@functools.cache
def genesis_authority():  # noqa: ANN201
    world = life.lifecycle_world()[0]
    return governed_paper_genesis_authority(world.genesis, world.genesis_inputs)


@functools.cache
def lineage():  # noqa: ANN201
    return governed_paper_own_history_lineage(genesis_authority())


@functools.cache
def own_source(story: Story, day: int, **changes: object) -> GovernedPaperOwnHistoryContext:
    """The TEST_ONLY source of ``story`` as known at E_(day + 1): a live capture that grows by one segment a day per series."""

    qualification = worlds.qualification_of(lineage(), approval_time_ns=E(-3), **changes)
    segments = [*worlds.live_segments(E(-3), E(0))]
    for index in range(day + 1):
        segments += worlds.live_segments(E(index), E(index + 1))
    return GovernedPaperOwnHistoryContext(
        qualification=qualification, capture=worlds.capture_of(records_of(story), qualification, tuple(segments))
    )


@functools.cache
def incubation_record(covered: tuple[str, ...] = CLASSES):  # noqa: ANN201
    """The incubation record of the lineage over ``covered``, published and ACTIVE from ``RECORD_START`` on."""

    return ilt.static_context(ilt.h200_key(), RECORD_START, RECORD_START, covered=covered)


# --- the TEST-ONLY substitutions ---------------------------------------------------------------------------------------


def _own_history_scale(observation: object) -> object:
    """SYNTHETIC, TEST-ONLY SCALE-1: its production composition over the real ENVELOPE_FIT, own-history and Kelly terms, with
    every other term stated as proven 1."""

    real = gate.governed_paper_entry_safety_a9_multipliers
    kept = (*OWN_TERMS, "kelly_fit_1_28")

    def terms(item: object) -> tuple:
        return tuple(
            term if term[0] in kept else (term[0], gate._PROVEN_ONE, "test_only_term_stated_proven")  # noqa: SLF001
            for term in real(item)  # type: ignore[arg-type]
        )

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(gate, "governed_paper_entry_safety_a9_multipliers", terms)
        patch.setattr(gate, "_scale", gpe._test_only_permissive_check)  # noqa: SLF001 - the kill-switch and system states
        return gate._scale_a9(observation)  # type: ignore[arg-type]  # noqa: SLF001


@contextlib.contextmanager
def own_history_entries() -> Iterator[None]:
    """SYNTHETIC, TEST-ONLY: only the entry rules the own history decides are real (module docstring)."""

    passing = gpe._test_only_permissive_check  # noqa: SLF001
    real = {
        item.check_id: item
        for item in (*gate._REGIME_CHECKS, *gate._RISK_MEASUREMENT_CHECKS)  # noqa: SLF001
        if item.check_id in ("FB-ACTIVATION", "ENVELOPE-FIT", "SCALE-1", "PROTECTIVE-LEDGER")
    }
    scale = replace(real["SCALE-1"], evaluate=_own_history_scale)
    checks = tuple(
        item if item.check_id in OWN_CHECKS else replace(item, evaluate=passing)
        for item in gate._CHECKS  # noqa: SLF001
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(gate, "_CHECKS", checks)
        patch.setattr(gate, "_REGIME_CHECKS", (real["FB-ACTIVATION"],))
        patch.setattr(gate, "_RISK_MEASUREMENT_CHECKS", (real["ENVELOPE-FIT"], scale, real["PROTECTIVE-LEDGER"]))
        yield


@contextlib.contextmanager
def exchange_health(proven: bool = True) -> Iterator[None]:
    """SYNTHETIC, TEST-ONLY: the X-H1 leg as if its source were qualified (or the production basis)."""

    basis = activation_module.GOVERNED_PAPER_EXCHANGE_HEALTH_PRODUCTION_BASIS
    if proven:
        basis = activation_module.GovernedPaperExchangeHealthBasis("test_only", True)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(activation_module, "_BASIS", basis)
        yield


@contextlib.contextmanager
def stated_market_state() -> Iterator[None]:
    """SYNTHETIC, TEST-ONLY: the volatility, liquidity, spread and latency columns stated as allowed; the price-regime leg
    beside them stays the regime evidence's own."""

    real = regime_module.governed_paper_regime_activation_legs
    stated = regime_module._check(  # noqa: SLF001
        "FB-ACTIVATION",
        regime_module.GovernedPaperRegimeStatus.PASS,
        "test_only",
        "test_only_market_state_stated_allowed",
    )

    def legs(evidence: object, instants: tuple[int, ...]) -> tuple:
        return tuple((price_regime, stated) for price_regime, _ in real(evidence, instants))  # type: ignore[arg-type]

    with pytest.MonkeyPatch.context() as patch:
        for module in (gate, sizing_module):
            patch.setattr(module, "governed_paper_regime_activation_legs", legs)
        yield


@contextlib.contextmanager
def tables(*, health: bool = True, admitted: bool = True, entries: bool = True, market: bool = False) -> Iterator[None]:
    """Every TEST-ONLY table: ``health`` False keeps the production X-H1 basis, ``admitted`` False the production table of
    own-history sources, ``entries`` False every production entry rule, and ``market`` True the market state of the books."""

    chosen = worlds.TEST_TABLE if admitted else source_module.GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_APPROVAL_TABLE
    with rlt.tables(), ilt.incubation_table(), ctrt.ctr_table(ctrt.TEST_ONLY_TABLE):
        with gmvt.volume_table(gmvt.TEST_ONLY_TABLE), life.approved_methods(), life.synthetic_ladder():
            with exchange_health(health), own_history_entries() if entries else contextlib.nullcontext():
                with contextlib.nullcontext() if market else stated_market_state(), pytest.MonkeyPatch.context() as patch:
                    patch.setattr(source_module, "_APPROVAL_TABLE", chosen)
                    yield


@contextlib.contextmanager
def remembered_proofs() -> Iterator[None]:
    """Identity memos of pure re-proofs the lineage and this contract's modules repeat over the very same frozen objects."""

    receipts = gpe.ef8t._EF8_MEMOS["verify_edge_kill_quarantine_decision"]  # noqa: SLF001
    datasets = gpe.pret._PRE_MEMOS[(gpe.pret.ev_module, "verify_historical_pit_dataset")]  # noqa: SLF001
    with life.pt.remembered_proofs(), pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            gate, "governed_paper_incubation_lineage", gpe.SameObjects(gate.governed_paper_incubation_lineage)
        )
        patch.setattr(plan_module, "verify_historical_execution_economics", life.pt.ECONOMICS_PROOF)
        patch.setattr(source_module, "verify_edge_kill_quarantine_decision", receipts)
        patch.setattr(history_module, "verify_historical_pit_dataset", datasets)
        patch.setattr(gate, "derive_governed_paper_regime_evidence", _REGIME)
        yield


_REGIME = gpe.SameObjects(gate.derive_governed_paper_regime_evidence)


# --- a sealed lineage ----------------------------------------------------------------------------------------------------


def openings_of(story: Story) -> tuple[int, ...]:
    return tuple(sorted(story.carries))


def protection_of(story: Story, day: int, days: tuple = (), **changes: object):  # noqa: ANN201
    """The protective inputs of ``day``, its own-history source included; ``changes`` replace fields."""

    values: dict[str, object] = {
        "regime": rst.regime_context(day),
        "system_safety": True,
        "sizing": GovernedPaperSizingContext(ctr_source=ctr_source(openings_of(story), day)),
        "protective_ledger": plt.NO_PROOFS,
        "risk": rlt.risk_context(day),
        "kelly": True,
        "incubation": incubation_record() if E(day + 1) > RECORD_START else ilt.EMPTY,
        "protective_lifecycle": GovernedPaperProtectiveLifecycleContext(volume_source(day)),
        "own_history": GovernedPaperDayOwnHistoryInputs(own_source(story, day)),
    }
    values.update(changes)
    return replace(
        lineage_tests.protection_for(
            day,
            days,
            authority=protective_authority(story.protected_until),
            portfolio_no_trade=True,
            market_data_integrity=True,
            kill_switch_escalation=True,
        ),
        **values,
    )


def lineage_inputs(days: tuple, story: Story, receipts: tuple = (), **changes: object):  # noqa: ANN201
    """The cycle and seal inputs of the day after ``days``, over a lineage whose genesis receipt is followed by the EF-8
    ``receipts``; ``changes`` replace fields of its protection inputs."""

    world = life.lifecycle_world()[0]
    world = replace(world, receipts=(*world.receipts, *receipts))
    k, prior = len(days), (days[-1].seal if days else None)
    cycle_inputs = gpe.cycle_inputs_for(k, prior, world=world, reservation_dataset=archive(story, k - 1))
    cycle = build_governed_paper_cycle_authority(cycle_inputs)
    seal_inputs = gpe.seal_inputs_for(
        k,
        cycle_inputs,
        cycle,
        prior,
        gpe.pending_of(days),
        world=world,
        protection=protection_of(story, k, days, **changes),
        dataset=archive(story, k),
    )
    return cycle_inputs, cycle, seal_inputs


def sealed_day(days: tuple, story: Story, receipts: tuple = (), **changes: object):  # noqa: ANN201
    """Open, run and seal the day after ``days`` under the tables now in force."""

    cycle_inputs, cycle, seal_inputs = lineage_inputs(days, story, receipts, **changes)
    return gpe.Day(cycle_inputs, cycle, seal_inputs, build_governed_paper_day_seal(seal_inputs))


@functools.cache
def sealed_days(story: Story, count: int) -> tuple:
    """The first ``count`` days of ``story``, each sealed on the one before under ``tables()``."""

    if count == 0:
        return ()
    days = sealed_days(story, count - 1)
    with tables():
        return (*days, sealed_day(days, story))


# --- one replay over several days --------------------------------------------------------------------------------------------


def _reservations(story: Story, end: int) -> list[tuple[int, int, Fraction]]:
    """One window up to the day from which another reservation price applies, if any, and one after it."""

    if story.reserved is None:
        return [(E(0), end, F(50))]
    day, price = story.reserved
    return [(E(0), E(day), F(50)), (E(day), end, price)]


def settled(story: Story, **changes: object):  # noqa: ANN201
    """The seal's own replay of ``story`` over ``[G, E_days)``, its fixed point included, as if one day were that long.

    ``changes`` replace fields of its protection inputs. The admission windows are SYNTHETIC: no cycle reserved them, and
    they state a reservation price of 50 for marks near 40, or that of ``story.reserved``.
    """

    last, end = story.days - 1, E(story.days)
    authority = genesis_authority()
    world = life.lifecycle_world()[0]
    cycle_inputs = gpe.cycle_inputs_for(0, None, world=world, reservation_dataset=archive(story, -1))
    cycle = build_governed_paper_cycle_authority(cycle_inputs)
    inputs = gpe.seal_inputs_for(
        0,
        cycle_inputs,
        cycle,
        None,
        None,
        world=world,
        protection=protection_of(story, last, **changes),
        dataset=archive(story, last),
    )
    protection = seal_module._day_protection(  # noqa: SLF001
        inputs,
        None,
        genesis_authority=authority,
        closing_head=authority.lifecycle_genesis.kill_quarantine_decision_digest,
        start=E(0),
        end=end,
    )
    schedule = HistoricalExecutionAdmissionSchedule(
        schema_version=HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
        schedule_id="synthetic-long-window",
        windows=tuple(
            HistoricalExecutionAdmissionWindow(start, until, gpe.d(10), gpe.d(10), gpe.d(price))
            for start, until, price in _reservations(story, end)
        ),
        invalidated_from_ns=None,
        protective_windows=(protection.window,),
        protective_plan=HistoricalExecutionProtectivePlan(),
    )
    return seal_module._replay(inputs, authority, schedule, E(0), end, protection)  # noqa: SLF001


__all__ = [
    "CARRY",
    "CLASSES",
    "DAY",
    "E",
    "F",
    "FLAT",
    "GRID",
    "HOUR",
    "MINUTE",
    "OWN_CHECKS",
    "OWN_TERMS",
    "RECORD_START",
    "SECOND",
    "Story",
    "Tip",
    "archive",
    "exchange_health",
    "genesis_authority",
    "incubation_record",
    "lineage",
    "lineage_inputs",
    "own_history_entries",
    "own_source",
    "protection_of",
    "records_of",
    "remembered_proofs",
    "sealed_day",
    "sealed_days",
    "settled",
    "stated_market_state",
    "tables",
    "volume_source",
]
