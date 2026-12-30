"""The unified protective lifecycle end to end: rule set v14, seal v15, evidence v15, X1 and the public verifiers
(S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1).

SYNTHETIC TEST VALUES ONLY. Every record, policy, approval, qualification, capture, proof and registry row here is a synthetic
fixture; no ``HUMAN_GOVERNANCE`` record built here is a real human decision and none approves a method, a source or a policy.

The lineage runs on the 200-day genesis of ``test_governed_paper_incubation_authority_lineage`` with its own books and marks
from day 3 on. World G's profile then enters SHORT on days 3 and 5, and each position meets another part of the lifecycle.

TEST-ONLY SUBSTITUTIONS (``lifecycle_tables``). In production the four position methods await human approval, no source, risk
policy or incubation record is admitted, and the entry gate refuses every S1 entry, so no position could ever open. The
tables here admit the synthetic artifacts, and every entry rule but PROTECTIVE-LEDGER passes, as in the accepted ledger
lineage. The engine, the ladder's derivation, the plan, the ledger, the fixed point and the seal are the production code.
World G's NAV is 10,000 and its position one unit near 40, so a real drawdown never reaches a §1.19 threshold: the ladder
reads SYNTHETIC thresholds instead, a streak of one losing trade (T5) and a tier budget of 1 ns (T7), and in the closure
lineage a drawdown of 0.001% (T11).
"""

from __future__ import annotations

import contextlib
import functools
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from dataclasses import fields, replace
from fractions import Fraction
from types import SimpleNamespace

import pytest

from crypto_core.validation import governed_admitted_variant_paper_execution as seal_module
from crypto_core.validation import governed_paper_entry_safety as gate
from crypto_core.validation import governed_paper_kill_switch as ladder_module
from crypto_core.validation import governed_paper_protective_plan as plan_module
from crypto_core.validation import governed_paper_sizing_chain as sizing_module
from crypto_core.validation import historical_position_management_policy as policy_module
from crypto_core.validation.edge_artifact_core import edge_canonical_json, edge_sha256_text
from crypto_core.validation.governed_admitted_variant_paper_execution import (
    GovernedPaperDaySeal,
    GovernedPaperExecutionStatus,
    build_governed_paper_day_seal,
    build_governed_paper_execution_evidence,
    governed_paper_day_seal_to_dict,
    verify_governed_paper_day_seal,
    verify_governed_paper_execution_evidence,
)
from crypto_core.validation.governed_paper_entry_safety import (
    GovernedPaperEntrySafetyEvidence,
    GovernedPaperEntrySafetyPortfolio,
    build_governed_paper_entry_safety_evidence,
)
from crypto_core.validation.governed_paper_execution_authority import build_governed_paper_cycle_authority
from crypto_core.validation.governed_paper_incubation_authority import (
    GovernedPaperIncubationCoverage,
    GovernedPaperIncubationError,
    governed_paper_incubation_prefix_digest,
)
from crypto_core.validation.governed_paper_protective_authority import (
    GovernedPaperProtectiveAuthorityStatus,
    build_governed_paper_protective_authority,
)
from crypto_core.validation.governed_paper_protective_ledger import GovernedPaperProtectiveLedgerContext
from crypto_core.validation.governed_paper_protective_lifecycle_ledger import (
    GovernedPaperLifecycleCapStatus,
    GovernedPaperLifecycleEventKind,
    GovernedPaperLifecycleExcursion,
    GovernedPaperProtectiveLifecycleEvidence,
    governed_paper_protective_lifecycle_prefix_digest,
)
from crypto_core.validation.governed_paper_protective_plan import (
    GovernedPaperProtectiveAuthorityProof,
    GovernedPaperProtectiveLifecycleContext,
    GovernedPaperProtectivePlanError,
)
from crypto_core.validation.governed_paper_sizing_chain import GovernedPaperSizingContext
from crypto_core.validation.historical_execution_economics import (
    HistoricalExecutionLiquidityWindow,
    HistoricalExecutionProtectivePlan,
    historical_execution_admission_schedule_digest,
    simulate_historical_execution_governed_paper,
)
from crypto_core.validation.historical_ohlc_bar_archive import HistoricalOhlcPriceSemantics
from crypto_core.validation.historical_position_management_policy import (
    POSITION_MANAGEMENT_V3_METHOD_AUTHORITY,
    TIGHTENING_NOT_APPLIED_PENDING_DEC9,
    HistoricalProtectiveMissReason,
    PositionManagementMethodAuthority,
    build_historical_position_management_policy_v2,
    build_historical_position_management_policy_v3,
)

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import test_governed_admitted_variant_paper_execution as gpe
    import test_governed_paper_ctr_qualification as ctrt
    import test_governed_paper_entry_safety as est
    import test_governed_paper_incubation_authority as iat
    import test_governed_paper_incubation_authority_lineage as ilt
    import test_governed_paper_kill_switch as kst
    import test_governed_paper_market_volume as gmvt
    import test_governed_paper_protective_authority as prot
    import test_governed_paper_protective_ledger as plt
    import test_governed_paper_protective_lineage as lineage_tests
    import test_governed_paper_regime_state as rst
    import test_governed_paper_risk_lineage as rlt
    import test_historical_execution_protective_plan as pt
    from test_governed_paper_kelly_reading import _production_tables_with_exact_memos  # noqa: F401 - autouse memos
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_governed_admitted_variant_paper_execution as gpe
    from tests.crypto_core.validation import test_governed_paper_ctr_qualification as ctrt
    from tests.crypto_core.validation import test_governed_paper_entry_safety as est
    from tests.crypto_core.validation import test_governed_paper_incubation_authority as iat
    from tests.crypto_core.validation import test_governed_paper_incubation_authority_lineage as ilt
    from tests.crypto_core.validation import test_governed_paper_kill_switch as kst
    from tests.crypto_core.validation import test_governed_paper_market_volume as gmvt
    from tests.crypto_core.validation import test_governed_paper_protective_authority as prot
    from tests.crypto_core.validation import test_governed_paper_protective_ledger as plt
    from tests.crypto_core.validation import test_governed_paper_protective_lineage as lineage_tests
    from tests.crypto_core.validation import test_governed_paper_regime_state as rst
    from tests.crypto_core.validation import test_governed_paper_risk_lineage as rlt
    from tests.crypto_core.validation import test_historical_execution_protective_plan as pt
    from tests.crypto_core.validation.test_governed_paper_kelly_reading import (  # noqa: F401 - autouse memos
        _production_tables_with_exact_memos,
    )

F = Fraction
SECOND, MINUTE, HOUR, DAY = pt.SECOND, pt.MINUTE, pt.HOUR, pt.DAY
E = gpe.instant
FIRST, SECOND_OPENING = E(3) + 502, E(5) + 502  # the two opening fills
KS4, KS3 = pt.KS4, pt.KS3
EVENT, CAP, WHY = GovernedPaperLifecycleEventKind, GovernedPaperLifecycleCapStatus, HistoricalProtectiveMissReason
GATE, CLEAR = pt.GATE, pt.GATE.DOES_NOT_APPLY
SEALED, BLOCKED = gpe.SEALED, gpe.BLOCKED_SEAL
V15_SEAL, V15_EVIDENCE = "governed-paper-day-seal.v15", "governed-paper-execution-evidence.v15"
V11 = "historical-execution-admission-schedule.v11"
ADV = 48_000  # units per UTC day: the unit parent stays far below a hundredth of it
V15_VALUES: dict[str, object] = {
    "market_volume_qualification_digest": "0" * 64,
    "market_volume_revocation_digests": ("0" * 64,),
    "market_volume_capture_digest": "0" * 64,
    "market_volume_capture_record_count": 1,
    "protective_lifecycle_evidence_digest": "0" * 64,
    "protective_lifecycle_prefix_digest_open": "0" * 64,
    "protective_lifecycle_prefix_digest_close": "0" * 64,
}
V15_FIELDS = tuple(V15_VALUES)
V2_LEDGER_FIELDS = (
    "protective_ledger_evidence_digest",
    "protective_ledger_prefix_digest_open",
    "protective_ledger_prefix_digest_close",
)
PREFIXES = tuple(  # the engine's own, and those of the ladder, the regime, the risk, the Kelly, the incubation and this ledger
    item.name[: -len("_open")]
    for item in fields(GovernedPaperDaySeal)
    if item.name.endswith("_open") and item.name not in V2_LEDGER_FIELDS
)
POLICY_MISMATCH = "protective_lifecycle_and_position_management_policy_mismatch"
ACCEPTED_MAIN_RULE_SET_V12_DIGEST = "145c99e321dd87f5abe4b419d99d126ba49be77581e46262caebc8fe63699be1"


@pytest.fixture(autouse=True, scope="module")
def _remembered_lineage_proofs() -> Iterator[None]:
    """Identity memos of two more pure re-proofs: one economics result, and the static identities of one genesis."""

    with pt.remembered_proofs(), pytest.MonkeyPatch.context() as patch:
        proven = gpe.SameObjects(gate.governed_paper_incubation_lineage)
        patch.setattr(gate, "governed_paper_incubation_lineage", proven)
        patch.setattr(plan_module, "verify_historical_execution_economics", pt.ECONOMICS_PROOF)
        yield


# --- the synthetic records: world G's own until day 2, then two families of them ----------------------------------------


def tip(at: int, mid: Fraction = F(40)) -> tuple:
    """A depth-50 book of 1,000 units inside 5 bps of ``mid``, observed at ``at`` and visible 2 ns later."""

    return "book", "order_book", at, pt.book_values(pt.Book(0, F(1_000), mid), deep=True)


def mark(at: int, price: Fraction | int | str) -> tuple:
    return "mark", "mark_price", at, {"mark_price": gpe.d(F(price))}


# SHORT from day 3: a favourable mark tightens the trailing stop, the next one meets it. SHORT again from day 5: a book
# every five minutes for 45 minutes, then none until one minute into day 6.
STOPPED = (
    tip(E(3) + 500),
    mark(E(3) + HOUR, "39.5"),
    mark(E(3) + 2 * HOUR, "40.3"),
    tip(E(3) + 2 * HOUR + SECOND, F("40.3")),
    mark(E(3) + 3 * HOUR, 40),
    *(tip(E(5) + 500 + slot * 5 * MINUTE) for slot in range(10)),
    tip(E(6) + MINUTE),
)
# SHORT from day 3 and held: no book from its opening until one minute into day 4; a mark meets the stop a minute before it.
HELD = (tip(E(3) + 500), mark(E(3) + HOUR, "39.5"), mark(E(4) - MINUTE, "40.2"), tip(E(4) + MINUTE), tip(E(5) + 500))


@functools.cache
def records(family: str) -> tuple:
    own = [
        (item.series_id, item.data_requirement_key, item.event_time_ns, {v.name: v.value for v in item.values})
        for item in gpe.paper_records()
        if item.series_id != "funding-final" and not (item.series_id == "book" and E(3) <= item.event_time_ns < E(7))
    ]
    calm = [
        mark(event, "39.5" if family == "held" and event > E(3) else 40) if series == "mark" and event > E(3) else row
        for row in own
        for series, _, event, _ in (row,)
    ]
    rows = sorted([*calm, *(HELD if family == "held" else STOPPED)], key=lambda row: (row[0], row[2]))
    series: dict[str, int] = {}
    made = []
    for name, key, event, values in rows:
        series[name] = series.get(name, 0) + 1
        made.append(gpe._record(name, key, series[name], event, event + 2, values))  # noqa: SLF001
    return (*(item for item in gpe.paper_records() if item.series_id == "funding-final"), *made)


@functools.cache
def archive(family: str, day: int):  # noqa: ANN201
    """The archive sealed at E_(day + 1); both families share the days before day 3."""

    if day < 3 and family != "stopped":  # noqa: PLR2004
        return archive("stopped", day)
    known = tuple(item for item in records(family) if gpe.visibility(item) <= E(day + 1))
    return gpe.archive_of(f"paper-archive-lifecycle-{day}", known)


# --- the synthetic sources ---------------------------------------------------------------------------------------------


@functools.cache
def ctr_source(day: int):  # noqa: ANN201
    """One trade and five full cancels every 30 s around both openings (CTR 5), as captured until E_(day + 1)."""

    rows = []
    for start, end in ((E(3) - 2 * MINUTE, E(3) + MINUTE), (E(5) - 2 * MINUTE, E(5) + HOUR)):
        for at in range(start, end, 30 * SECOND):
            for kind in (*[ctrt.K.ORDER_CANCEL_FULL] * 5, ctrt.K.TRADE):
                rows.append(ctrt.record(len(rows), kind, at))
    known = [item for item in rows if item.receipt_time_ns <= E(day + 1)]
    return ctrt.context(known, through=E(day + 1), instrument=gpe.INS)


@functools.cache
def volume_source(day: int, revoked: tuple[int, ...] = (), adv: int = ADV, again: int | None = None):  # noqa: ANN201
    """``adv`` units on every UTC day from 30 days before day 3 on, each stated at its very end, as captured until
    E_(day + 1). ``again`` receives a second content of the trade of 20 days before day 3, executed one ns earlier."""

    first, end = E(3) - 30 * DAY, E(day + 1)
    trades = gmvt.month([adv] * 34, first)[0]
    statements = [gmvt.statement(first + index * DAY, first + (index + 1) * DAY, trades) for index in range(34)]
    if again is not None:
        trades = [*trades, gmvt.Trade("t10", again - 1, gmvt.amount(7), again)]
    return gmvt.context(
        [item for item in trades if item.receipt_time_ns <= end],
        [item for item in statements if item.receipt_time_ns <= end],
        through=end,
        source=gmvt.qualification(
            instrument=gpe.INS, engine_quantity_semantics_id=gpe.pret.economics_policy_p().quantity_semantics_id
        ),
        revoked=revoked,
    )


# --- the TEST-ONLY substitutions ---------------------------------------------------------------------------------------


@contextlib.contextmanager
def approved_methods() -> Iterator[None]:
    """SYNTHETIC, TEST-ONLY: the four position methods of policy v3 as if a human had approved them."""

    pending = [
        name
        for name, authority in POSITION_MANAGEMENT_V3_METHOD_AUTHORITY.items()
        if authority is PositionManagementMethodAuthority.HUMAN_APPROVAL_REQUIRED
    ]
    with pytest.MonkeyPatch.context() as patch:
        for name in pending:
            patch.setitem(
                policy_module.POSITION_MANAGEMENT_V3_METHOD_AUTHORITY,
                name,
                PositionManagementMethodAuthority.HUMAN_AUTHORIZED,
            )
        yield


def _only_the_kelly_term_is_left(observation: object) -> object:
    """SYNTHETIC, TEST-ONLY SCALE-1: every other term is proven, so only the incubation record's own exception is left."""

    if observation.incubation.reading.u5 is not GovernedPaperIncubationCoverage.COLD_START_EXCEPTED:  # type: ignore[attr-defined]
        return gpe._test_only_permissive_check(observation)  # noqa: SLF001
    return gate._Outcome(gate.GovernedPaperEntrySafetyStatus.COLD_START_EXCEPTED, "", "test_only_kelly_term_excepted")  # noqa: SLF001


@contextlib.contextmanager
def permissive_entries() -> Iterator[None]:
    """SYNTHETIC, TEST-ONLY: every entry rule but PROTECTIVE-LEDGER passes and one envelope covers the horizon."""

    (ledger_check,) = [item for item in gate._PROTECTIVE_LEDGER_CHECKS if item.check_id == "PROTECTIVE-LEDGER"]  # noqa: SLF001
    scale = next(item for item in gate._RISK_MEASUREMENT_CHECKS if item.check_id == "SCALE-1")  # noqa: SLF001
    passing = gpe._test_only_permissive_check  # noqa: SLF001
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(gate, "_CHECKS", tuple(replace(item, evaluate=passing) for item in gate._CHECKS))  # noqa: SLF001
        patch.setattr(gate, "_REGIME_CHECKS", ())
        tail = (replace(scale, evaluate=_only_the_kelly_term_is_left), ledger_check)
        patch.setattr(gate, "_RISK_MEASUREMENT_CHECKS", tail)
        patch.setattr(sizing_module, "governed_paper_sizing_exposure_envelopes", plt.whole_horizon_envelope)
        yield


@contextlib.contextmanager
def synthetic_ladder(critical: Fraction | None = None) -> Iterator[None]:
    """SYNTHETIC, TEST-ONLY §1.19 thresholds (module docstring); the ladder's own derivation reads them unchanged."""

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ladder_module, "_LOSS_STREAK", 1)
        patch.setattr(
            ladder_module,
            "GOVERNED_PAPER_KILL_SWITCH_TIER_LATENCY_BUDGET_NS",
            dict.fromkeys(ladder_module.GOVERNED_PAPER_KILL_SWITCH_TIER_LATENCY_BUDGET_NS, 1),
        )
        if critical is not None:  # T11 beyond its threshold implies T2 beyond its own
            patch.setattr(ladder_module, "_PEAK_DRAWDOWN", critical)
            patch.setattr(ladder_module, "_CRITICAL_PEAK_DRAWDOWN", critical)
        yield


@contextlib.contextmanager
def lifecycle_tables(critical: Fraction | None = None) -> Iterator[None]:
    with rlt.tables(), ilt.incubation_table(), ctrt.ctr_table(ctrt.TEST_ONLY_TABLE):
        with gmvt.volume_table(gmvt.TEST_ONLY_TABLE), approved_methods(), permissive_entries():
            with synthetic_ladder(critical):
                yield


@contextlib.contextmanager
def production_checks() -> Iterator[None]:
    """``lifecycle_tables`` with every entry rule as it is: the synthetic sources are admitted, no refusal is lifted."""

    with rlt.tables(), ilt.incubation_table(), ctrt.ctr_table(ctrt.TEST_ONLY_TABLE):
        with gmvt.volume_table(gmvt.TEST_ONLY_TABLE), approved_methods(), synthetic_ladder():
            yield


# --- the lineage ---------------------------------------------------------------------------------------------------------


@functools.cache
def v3_policy():  # noqa: ANN201
    return build_historical_position_management_policy_v3(
        policy_id="pm-policy-g-v3",
        policy_version="synthetic-v1",
        instrument=gpe.INS,
        atr_bar_price_semantics=HistoricalOhlcPriceSemantics.MARK_PRICE,
        atr_max_bar_age_ns=8 * HOUR,
    )


@functools.cache
def lifecycle_world() -> tuple:
    """The 200-day genesis with its protective authority over policy v3, AUTHORIZED under ``approved_methods`` alone."""

    world = ilt.h200_world()[0]
    with approved_methods():
        inputs = prot.authority_inputs(
            world, authority_id="gpe-protective-lifecycle", position_management_policy=v3_policy()
        )
        return world, inputs, build_governed_paper_protective_authority(inputs)


@functools.cache
def accepted_world() -> tuple:
    """The same genesis with an authority over the accepted policy v2."""

    world = ilt.h200_world()[0]
    policy = build_historical_position_management_policy_v2(
        policy_id="pm-policy-g-v2",
        policy_version="synthetic-v1",
        instrument=gpe.INS,
        atr_bar_price_semantics=HistoricalOhlcPriceSemantics.MARK_PRICE,
        atr_max_bar_age_ns=8 * HOUR,
        stop_tightening_method_id=TIGHTENING_NOT_APPLIED_PENDING_DEC9,
    )
    inputs = prot.authority_inputs(world, authority_id="gpe-protective-accepted", position_management_policy=policy)
    return world, inputs, build_governed_paper_protective_authority(inputs)


@functools.cache
def record_context():  # noqa: ANN201
    """The incubation record both entries fill under, published and ACTIVE from the first ns after E_3."""

    return ilt.static_context(ilt.h200_key(), E(3) + 1, E(3) + 1)


def lifecycle_inputs(days: tuple, family: str = "stopped", governed: tuple | None = None, **changes: object):  # noqa: ANN201
    """The cycle and seal inputs of the day after ``days``; ``changes`` replace fields of its protection inputs."""

    world, authority_inputs, authority = lifecycle_world() if governed is None else governed
    k, prior = len(days), (days[-1].seal if days else None)
    cycle_inputs = gpe.cycle_inputs_for(k, prior, world=world, reservation_dataset=archive(family, k - 1))
    cycle = build_governed_paper_cycle_authority(cycle_inputs)
    protection = replace(
        lineage_tests.protection_for(
            k,
            days,
            authority=(authority_inputs, authority),
            portfolio_no_trade=True,
            market_data_integrity=True,
            kill_switch_escalation=True,
        ),
        regime=rst.regime_context(k),
        system_safety=True,
        sizing=GovernedPaperSizingContext(ctr_source=ctr_source(k)),
        protective_ledger=plt.NO_PROOFS,
        risk=rlt.risk_context(k),
        kelly=True,
        incubation=ilt.EMPTY if k < 3 else record_context(),  # noqa: PLR2004
        protective_lifecycle=GovernedPaperProtectiveLifecycleContext(volume_source(k)),
    )
    seal_inputs = gpe.seal_inputs_for(
        k,
        cycle_inputs,
        cycle,
        prior,
        gpe.pending_of(days),
        world=world,
        protection=replace(protection, **changes),  # type: ignore[arg-type]
        dataset=archive(family, k),
    )
    return cycle_inputs, cycle, seal_inputs


def lifecycle_day(  # noqa: ANN201
    days: tuple,
    family: str = "stopped",
    critical: Fraction | None = None,
    tables: Callable[[], AbstractContextManager[None]] | None = None,
    **changes: object,
):
    """Open, run and seal the day after ``days``."""

    with lifecycle_tables(critical) if tables is None else tables():
        cycle_inputs, cycle, seal_inputs = lifecycle_inputs(days, family, **changes)  # type: ignore[arg-type]
        return gpe.Day(cycle_inputs, cycle, seal_inputs, build_governed_paper_day_seal(seal_inputs))


def accepted_day(days: tuple):  # noqa: ANN201
    """The same day in an accepted incubation lineage, seal v13, under the real entry rules."""

    return lifecycle_day(days, tables=production_checks, governed=accepted_world(), protective_lifecycle=None)


@functools.cache
def flat_days(count: int = 3) -> tuple:
    """Days 0 to 2: no entry is decided before day 3."""

    return () if count == 0 else (*(days := flat_days(count - 1)), lifecycle_day(days))


@functools.cache
def stopped_days() -> tuple:
    """Days 0 to 4: the SHORT of day 3 is stopped out at a loss, and the ladder stands at KS-2 from that close on."""

    days = flat_days()
    for _ in range(2):
        days = (*days, lifecycle_day(days))
    return days


@functools.cache
def reduced_days() -> tuple:
    """Days 0 to 6: the SHORT of day 5 opens under KS-2, halves at once, and MAX_HOLD closes the rest on day 6."""

    days = stopped_days()
    for _ in range(2):
        days = (*days, lifecycle_day(days))
    return days


CRITICAL = F(-1, 100_000)  # SYNTHETIC: the day-3 loss, 0.0036% of NAV, proves T11 at the next decision


@functools.cache
def closing_day():  # noqa: ANN201
    """Day 5 under that threshold: the decision proves KS-3, and the SHORT it opens is closed in full from its opening."""

    return lifecycle_day(stopped_days(), critical=CRITICAL)


@functools.cache
def integrity_proof(at: int, kind: object = plt.K.KS4_FLATTEN):  # noqa: ANN201
    return plt.proof(at, kind, genesis=lifecycle_world()[0].genesis.genesis_digest, approved_at_ns=E(0))  # type: ignore[arg-type]


@functools.cache
def flattened_days() -> tuple:
    """Days 0 to 5: a KS-4 proof five minutes before day 4 flattens the SHORT of day 3, whose child waits for its book
    across the day boundary; the entry of day 5 is halted."""

    context = GovernedPaperProtectiveLedgerContext((integrity_proof(E(4) - 5 * MINUTE),))
    days = flat_days()
    for _ in range(3):
        days = (*days, lifecycle_day(days, "held", protective_ledger=context))
    return days


# --- the independent rebuilds ----------------------------------------------------------------------------------------------


def verified(item: object, critical: Fraction | None = None):  # noqa: ANN201
    """The public seal verifier, without an identity memo of its own."""

    with lifecycle_tables(critical):
        return verify_governed_paper_day_seal(item.seal, item.seal_inputs)  # type: ignore[attr-defined]


@contextlib.contextmanager
def one_rebuild() -> Iterator[None]:
    """The verifier's pure rebuild, run once per inputs object, so that a table of forgeries costs one re-run."""

    with pytest.MonkeyPatch.context() as patch:
        rebuilt = gpe.SameObjects(build_governed_paper_day_seal)
        patch.setattr(seal_module, "build_governed_paper_day_seal", rebuilt)
        yield


def lineage_evidence(days: tuple, critical: Fraction | None = None) -> tuple:
    with lifecycle_tables(critical):
        inputs = gpe.evidence_inputs(days, world=lifecycle_world()[0])
        evidence = build_governed_paper_execution_evidence(inputs)
        return evidence, verify_governed_paper_execution_evidence(evidence, inputs)


_REPLAYED: dict[int, tuple[object, tuple]] = {}


def replayed(item: object) -> tuple:
    """The day's economics and its governed outcome, rebuilt once through the public engine functions."""

    kept = _REPLAYED.get(id(item))
    if kept is None or kept[0] is not item:
        with approved_methods():
            kept = _REPLAYED[id(item)] = (item, lineage_tests.protected_replay(item))
    return kept[1]


def authority_proof(item: object, *revoked: int) -> GovernedPaperProtectiveAuthorityProof:
    """The proof the seal builds once per day, rebuilt from the day's own inputs; ``revoked`` adds revocations."""

    given = item.seal_inputs.protection  # type: ignore[attr-defined]
    more = tuple(prot.revocation(given.authority, at) for at in revoked)
    return GovernedPaperProtectiveAuthorityProof(given.authority, given.authority_inputs, (*given.revocations, *more))


def lifecycle_gate(
    item: object, critical: Fraction | None = None, schedule: object | None = None, **changes: object
) -> GovernedPaperEntrySafetyEvidence:
    """The day's rule set v14 evaluation, rebuilt through the public builder from the day's own inputs.

    A protection given in ``changes`` stands as it is; else it carries the authority proof exactly with the lifecycle.
    """

    inputs = item.seal_inputs  # type: ignore[attr-defined]
    given = inputs.protection
    with lifecycle_tables(critical):
        authority, run, _ = est.run_and_evidence(item)
        arguments: dict[str, object] = {
            "authority": authority,
            "run": run,
            "dataset": inputs.dataset,
            "invalidated_from_ns": None,
            "protection": est.seal_protection(item),
            "portfolio": GovernedPaperEntrySafetyPortfolio(
                replayed(item)[0],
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
        }
        arguments.update(changes)
        if "protection" not in changes and arguments["protective_lifecycle"] is not None:
            proof = authority_proof(item)
            arguments["protection"] = replace(arguments["protection"], protective_authority=proof)  # type: ignore[type-var]
        return build_governed_paper_entry_safety_evidence(**arguments)  # type: ignore[arg-type]


# --- what a day proves -------------------------------------------------------------------------------------------------------


_EVALUATED: dict[int, tuple[object, GovernedPaperEntrySafetyEvidence]] = {}


def evaluated(item: object, critical: Fraction | None = None) -> GovernedPaperEntrySafetyEvidence:
    """The rebuilt evaluation of a day, which must be the sealed one, once per day object."""

    kept = _EVALUATED.get(id(item))
    if kept is None or kept[0] is not item:
        found = lifecycle_gate(item, critical)
        assert found.evidence_digest == item.seal.entry_safety_evidence_digest  # type: ignore[attr-defined]
        kept = _EVALUATED[id(item)] = (item, found)
    return kept[1]


def ledger_of(item: object, critical: Fraction | None = None) -> GovernedPaperProtectiveLifecycleEvidence:
    """The rebuilt lifecycle ledger of a day; the seal binds its digest, both prefixes and its open obligations."""

    found = evaluated(item, critical)
    seal, ledger = item.seal, found.protective_lifecycle_evidence  # type: ignore[attr-defined]
    assert ledger is not None and ledger.plan_is_derived is True
    # the risk states it was given are named, and they are the ones this gate and this seal derived
    readings = tuple(reading.reading_digest for reading in found.system_state_evidence.readings)  # type: ignore[union-attr]
    assert (ledger.kill_switch_ladder_digest, ledger.system_state_reading_digests) == (
        seal.kill_switch_ladder_digest,
        readings,
    )
    assert (ledger.evidence_digest, ledger.open_obligation_count, ledger.governed_outcome_digest) == (
        seal.protective_lifecycle_evidence_digest,
        seal.open_protective_ledger_obligation_count,
        seal.governed_outcome_digest,
    )
    day = seal.day_index
    for before, sealed in (
        (E(day), seal.protective_lifecycle_prefix_digest_open),
        (E(day + 1), seal.protective_lifecycle_prefix_digest_close),
    ):
        assert governed_paper_protective_lifecycle_prefix_digest(ledger, before_ns=before) == sealed
    return ledger


def path(excursion: GovernedPaperLifecycleExcursion) -> list[tuple]:
    """``(event, ns after the opening, C, F, remaining)`` of one excursion."""

    return [
        (
            item.kind,
            item.time_ns - excursion.opened_ns,
            F(item.closed_quantity),
            F(item.consumed_quantity),
            F(item.remaining_quantity),
        )
        for item in excursion.events
    ]


def missed(excursion: GovernedPaperLifecycleExcursion) -> list[tuple]:
    """``(kind, owed, causes, each cap's status, each gate)`` of every missed deadline."""

    return [
        (
            item.content.kind,  # type: ignore[union-attr]
            F(item.content.owed_quantity),  # type: ignore[union-attr]
            item.content.causes,  # type: ignore[union-attr]
            [cap.status for cap in item.content.caps],  # type: ignore[union-attr]
            [reference.splitting_gate for reference in item.content.references],  # type: ignore[union-attr]
        )
        for item in excursion.events
        if item.kind is EVENT.DEADLINE_MISSED
    ]


def executed(item: object) -> list[tuple]:
    """``(at, side, quantity, price)`` of every fill since G."""

    return [
        (fill.execution_time_ns, fill.side.value, F(fill.filled_quantity), F(fill.fill_price))
        for fill in replayed(item)[1].fills
        if fill.fill_price is not None
    ]


def grid(value: Fraction) -> Fraction:
    return F(int(value * 10**18), 10**18)


def after(item: object, **changes: object) -> tuple:
    """A lineage of one day whose seal states ``changes``."""

    return (replace(item, seal=gpe.reseal_seal(item.seal, **changes)),)  # type: ignore[attr-defined,type-var]


def lifecycle_of(source: object) -> GovernedPaperProtectiveLifecycleContext:
    return GovernedPaperProtectiveLifecycleContext(source)  # type: ignore[arg-type]


# --- one lineage, two excursions, three exits ----------------------------------------------------------------------------------


def test_a_lineage_carries_a_trailing_stop_a_reduction_and_its_remainder_from_day_to_day() -> None:
    # T-01, T-02, T-03, T-06, T-18, T-20, R-01, R-18, R-27, E-13, E-30, E-31, E-36, E-38
    """Every number by hand, every day from its inputs."""

    days = reduced_days()
    for day, item in enumerate(days):
        seal = item.seal
        assert (seal.schema_version, seal.status, seal.reason_codes, seal.day_index) == (V15_SEAL, SEALED, (), day)
        assert seal.schedule.schema_version == V11
        payload = governed_paper_day_seal_to_dict(seal)
        assert set(V15_FIELDS) <= set(payload) and set(V2_LEDGER_FIELDS).isdisjoint(payload)
        if day:  # X1: what a day closed with is what the next one, rebuilt from G, starts from
            for name in PREFIXES:
                assert getattr(seal, f"{name}_open") == getattr(days[day - 1].seal, f"{name}_close"), (day, name)
    assert [F(item.seal.close_position_quantity) for item in days] == [0, 0, 0, 0, 0, F(-1, 2), 0]
    assert [item.seal.open_protective_ledger_obligation_count for item in days] == [0, 0, 0, 0, 0, 1, 0]
    assert [entry.entry_permitted for item in days for entry in item.seal.entry_safety_decisions] == [True, True]
    reduced = SECOND_OPENING + 5 * MINUTE
    assert executed(days[6]) == [
        (FIRST, "SELL", 1, F("39.98")),
        (E(3) + 2 * HOUR + SECOND + 2, "BUY", 1, F("40.32015")),  # the trailing stop
        (SECOND_OPENING, "SELL", 1, F("39.98")),
        (reduced, "BUY", F(1, 2), F("40.02")),  # KS-2 asks for half at once
        (E(6) + MINUTE + 2, "BUY", F(1, 2), F("40.02")),  # the 24 h deadline, on the first book of day 6
    ]
    assert executed(days[5]) == executed(days[6])[:4]
    # ATR 0.4, so 3/2 of it is 0.6 and 1.5% of 39.98 is 0.5997: three quarters of it once KS-1 is proven. H follows the
    # mark of 39.5 down, and at 40.3 the mark is beyond the stop.
    first, second = ledger_of(days[6]).excursions
    width = F(3, 4) * F("0.5997")
    steps = [item.content for item in first.events if item.kind is EVENT.STOP_STEP]
    assert [(F(step.width), F(step.stop_price)) for step in steps] == [  # type: ignore[union-attr]
        (width, F("39.98") + width),
        (width, F("39.5") + width),
    ]
    (stop,) = replayed(days[6])[1].protective_obligations[0].triggers
    assert (F(stop.stop_price), F(stop.mark_price)) == (F("39.949775"), F("40.3"))
    assert first.schedule_id == ""  # no reduction and no closure: the v1 exit alone
    # KS-2, held since the loss of day 3, opens the schedule at the opening fill itself
    half = F(1, 2)
    assert [row for row in path(second) if row[0] is not EVENT.STOP_STEP] == [
        (EVENT.EXCURSION_OPENED, 0, 0, 0, 1),
        (EVENT.OPENED, 0, 0, 0, 1),
        (EVENT.CHILD_SENT, 0, 0, 0, 1),
        (EVENT.CHILD_FILLED, 5 * MINUTE, half, half, half),
        (EVENT.REDUCTION_SATISFIED, 5 * MINUTE, half, half, half),
        (EVENT.V1_TRIGGERED, DAY, half, half, half),
        (EVENT.V1_SENT, DAY, half, half, half),
        (EVENT.V1_FILLED, DAY + MINUTE - 500, 1, half, 0),
        (EVENT.DISCHARGED, DAY + MINUTE - 500, 1, half, 0),  # of the v1 obligation
        (EVENT.DISCHARGED, DAY + MINUTE - 500, 1, half, 0),  # and of KS-2, at verified zero only
        (EVENT.EXCURSION_CLOSED, DAY + MINUTE - 500, 1, half, 0),
    ]
    # the reduction moves neither B, t_open nor ATR0: the milestones of 8 h and 16 h come from the opening
    later = [(at, item.content) for item in second.events if item.kind is EVENT.STOP_STEP for at in (item.time_ns,)]
    assert [(at - second.opened_ns, F(item.width), F(item.stop_price)) for at, item in later] == [  # type: ignore[union-attr]
        (0, width, F("39.98") + width),
        (8 * HOUR, width, F("39.98") + width),
        (16 * HOUR, F("0.384"), F("39.98") + F("0.384")),
    ]
    assert ledger_of(days[5]).excursions[-1].closed_ns is None


def test_a_closure_seals_every_child_of_its_line_with_its_exact_pnl() -> None:
    # WC-08, R-10, R-11, E-13, E-14, E-32, E-38
    """30 minutes of a line in six children, a missed deadline and a verified zero."""

    item = closing_day()
    seal = item.seal
    assert (seal.schema_version, seal.status, seal.close_position_quantity) == (
        V15_SEAL,
        SEALED,
        "0.000000000000000000",
    )
    closed, children = F(0), []
    for slot in range(1, 7):  # sent at the book of minute 5 * slot, filled by the next one
        children.append((SECOND_OPENING + (slot + 1) * 5 * MINUTE, "BUY", grid(F(slot, 6) - closed), F("40.02")))
        closed += children[-1][2]
    assert closed == 1 and children[0][2] == F("0.166666666666666666")
    assert executed(item)[3:] == children
    (excursion,) = ledger_of(item, CRITICAL).excursions[1:]
    sent = children[4][0] - SECOND_OPENING  # the deadline: the fifth child fills there, the last sixth is still owed
    rest = children[5][2]
    assert [row for row in path(excursion) if row[0] in (EVENT.OPENED, EVENT.COVERED, EVENT.DEADLINE_MISSED)] == [
        (EVENT.OPENED, 0, 0, 0, 1),
        (EVENT.COVERED, 0, 0, 0, 1),  # KS-2 asks for nothing KS-3 does not
        (EVENT.DEADLINE_MISSED, 30 * MINUTE, 1 - rest, 1 - rest, rest),
    ]
    assert sent == 30 * MINUTE
    assert missed(excursion) == [
        (KS3, rest, (WHY.ENGINE_UNREPRESENTABLE,), [CAP.ALLOWS_ENOUGH, CAP.DOES_NOT_APPLY, CAP.ALLOWS_ENOUGH], [CLEAR])
    ]
    assert path(excursion)[-1] == (EVENT.EXCURSION_CLOSED, 35 * MINUTE, 1, 1, 0)
    # X4: the chain carries -0.04 x each quantity exactly; the engine renders it at scale 18, which loses digits here
    episodes = seal.episodes[-6:]
    exact = [-F("0.04") * child[2] for child in children]
    assert [F(episode.realized_pnl_event.realized_pnl) for episode in episodes] == exact and sum(exact) == F("-0.04")
    rendered = [F(one.realized_gross_pnl) for one in replayed(item)[1].position_transitions[-6:]]
    assert rendered != exact and all(abs(left - right) < F(1, 10**18) for left, right in zip(rendered, exact))
    assert verified(item, CRITICAL).intact is True


def test_the_exact_pnl_is_refused_unless_the_engines_rendering_is_its_own() -> None:
    # E-13
    outcome = replayed(closing_day())[1]
    fills = {fill.fill_digest: fill for fill in outcome.fills}
    for transition in outcome.position_transitions:
        fill = fills[transition.fill_digest]
        opening = F(transition.closed_quantity) == 0
        expected = F(0) if opening else F(transition.closed_quantity) * (F("39.98") - F(fill.fill_price))
        assert seal_module._realized_over_factors(fill, transition) == expected  # noqa: SLF001
        for forged in (
            replace(transition, realized_gross_pnl=gpe.d(F(transition.realized_gross_pnl) + F(1, 10**18))),
            replace(transition, realized_gross_pnl=gpe.d(-F(transition.realized_gross_pnl) + F(1, 10**18))),
        ):
            with pytest.raises(seal_module._Blocked, match="^projection_not_exact:realized_pnl_rendering$"):  # noqa: SLF001
                seal_module._realized_over_factors(fill, forged)  # noqa: SLF001


def only_the_v1_exit(**lost: object) -> tuple:
    """Days 5 and 6 on a volume source that proves no ADV when KS-3 anchors at the opening of day 5: the gate is unproven,
    so KS-3 stays owed across midnight and MAX_HOLD closes."""

    days = stopped_days()
    for day in (5, 6):
        source = lifecycle_of(volume_source(day, **lost))  # type: ignore[arg-type]
        days = (*days, lifecycle_day(days, critical=CRITICAL, protective_lifecycle=source))
    fifth, sixth = days[5].seal, days[6].seal
    assert (fifth.status, sixth.status) == (SEALED, SEALED)
    assert (F(fifth.close_position_quantity), fifth.open_protective_ledger_obligation_count) == (-1, 1)
    assert (F(sixth.close_position_quantity), sixth.open_protective_ledger_obligation_count) == (0, 0)
    excursion = ledger_of(days[6], CRITICAL).excursions[-1]
    assert [item.kind for item in excursion.events if item.kind is EVENT.CHILD_SENT] == []
    unproven = [
        CAP.UNPROVEN,
        CAP.UNPROVEN,
        CAP.ALLOWS_ENOUGH,
    ]  # P-A, P-B, and the request bound of a proven book and CTR
    assert missed(excursion) == [(KS3, 1, (WHY.CAP_UNPROVEN,), unproven, [GATE.UNPROVEN])]
    assert executed(days[6])[3:] == [(E(6) + MINUTE + 2, "BUY", 1, F("40.02"))]  # MAX_HOLD needs no volume
    assert [row[0] for row in path(excursion)][-3:] == [EVENT.DISCHARGED, EVENT.DISCHARGED, EVENT.EXCURSION_CLOSED]
    return days


def test_a_revoked_volume_source_leaves_only_the_v1_exit() -> None:
    # WC-43, R-15, E-22, E-32, E-38
    fifth, sixth = (item.seal for item in only_the_v1_exit(revoked=(E(5) + 1,))[5:])
    assert fifth.market_volume_revocation_digests == sixth.market_volume_revocation_digests != ()


def test_a_trade_with_a_second_content_leaves_only_the_v1_exit() -> None:
    # WC-40, WC-43, R-15, E-22, E-32, E-38, CO-6
    """Its second content is executed on day 5, outside the thirty days, and unproves them from its receipt on. The day is
    sealed with the reason it has: engine, ledger and seal read the same ADV."""

    fifth, sixth = (item.seal for item in only_the_v1_exit(again=E(5) + 1)[5:])
    assert fifth.market_volume_revocation_digests == sixth.market_volume_revocation_digests == ()


def test_a_proven_integrity_trigger_halts_entries_and_its_child_waits_across_the_day() -> None:
    # WC-28, T-20, R-22, E-17, E-20, E-21, E-24, E-38, IR-3, OB-4
    """One child asks for everything, waits for its book, and no entry follows."""

    days = flattened_days()
    third, fourth, fifth = (days[day].seal for day in (3, 4, 5))
    assert [seal.status for seal in (third, fourth, fifth)] == [SEALED] * 3
    proven = E(4) - 5 * MINUTE
    assert (third.pending_protective_child_time_ns, F(third.close_position_quantity)) == (proven, -1)
    assert [seal.open_protective_ledger_obligation_count for seal in (third, fourth, fifth)] == [1, 0, 0]
    assert third.integrity_proof_digests == fifth.integrity_proof_digests != ()
    filled = E(4) + MINUTE + 2
    assert executed(days[5]) == [(FIRST, "SELL", 1, F("39.98")), (filled, "BUY", 1, F("40.02"))]
    ledger = ledger_of(days[5])
    (excursion,) = ledger.excursions
    assert ledger.integrity_halt_from_ns == proven
    rows = [row for row in path(excursion) if row[0] is not EVENT.STOP_STEP]
    start = proven - FIRST
    assert rows == [
        (EVENT.EXCURSION_OPENED, 0, 0, 0, 1),
        (EVENT.OPENED, start, 0, 0, 1),
        (EVENT.CHILD_SENT, start, 0, 0, 1),
        (EVENT.DEADLINE_MISSED, start, 0, 0, 1),  # it is due where it is proven
        (EVENT.V1_TRIGGERED, start + 4 * MINUTE + 2, 0, 0, 1),  # the stop waits behind the child in flight
        (EVENT.V1_TRIGGERED, DAY, 0, 0, 1),
        (EVENT.CHILD_FILLED, filled - FIRST, 1, 1, 0),
        (EVENT.DISCHARGED, filled - FIRST, 1, 1, 0),
        (EVENT.DISCHARGED, filled - FIRST, 1, 1, 0),
        (EVENT.EXCURSION_CLOSED, filled - FIRST, 1, 1, 0),
    ]
    assert missed(excursion) == [(KS4, 1, (WHY.ENGINE_UNREPRESENTABLE,), [], [CLEAR])]
    (entry,) = fifth.entry_safety_decisions
    assert (entry.entry_permitted, entry.first_failure_check_id) == (False, "PROTECTIVE-LEDGER")
    assert entry.first_failure_reason.endswith(":proven_integrity_trigger_halts_every_exposure_increase")
    assert fifth.schedule.entry_refused_decision_sequences == (2,)
    for item in days[3:5]:
        assert verified(item).intact is True


def test_a_revocation_ends_the_exits_of_a_lineage_and_no_later_day_forgets_it() -> None:
    # WC-22, R-27, E-23, E-36, E-38, EX-18, CO-7
    """An hour into day 5 the authority is revoked: the stop of day 3 and the half of day 5 were filled before, and the
    24 h deadline of day 6 finds no authority."""

    authority, at = lifecycle_world()[2], E(5) + HOUR
    first, second = prot.revocation(authority, at), prot.revocation(authority, E(6) + 1)
    days = (*stopped_days(), lifecycle_day(stopped_days(), revocations=(first,)))
    days = (*days, lifecycle_day(days, revocations=(first, second)))  # a day supplies all of them, its own last
    seals = [item.seal for item in days]
    assert [seal.status for seal in seals] == [SEALED] * 7
    assert [seal.protective_revocation_digests for seal in seals[4:]] == [
        (),
        (first.revocation_digest,),
        (first.revocation_digest, second.revocation_digest),
    ]
    assert [seal.protective_revoked_from_ns for seal in seals[4:]] == [None, at, at]  # the earliest ends it for good
    assert [seal.schedule.protective_windows[0].window_end_ns for seal in seals[5:]] == [at, at]
    untouched = reduced_days()
    assert executed(days[6]) == executed(untouched[5])
    assert [F(seal.close_position_quantity) for seal in seals[5:]] == [F(-1, 2), F(-1, 2)]
    prefix, revoked = governed_paper_protective_lifecycle_prefix_digest, ledger_of(days[6])
    assert prefix(revoked, before_ns=at) == prefix(ledger_of(untouched[6]), before_ns=at)
    assert revoked.protective_revocation_digests == seals[6].protective_revocation_digests
    excursion = revoked.excursions[-1]
    half = F(1, 2)
    assert (excursion.closed_ns, path(excursion)[-2:]) == (
        None,
        [(EVENT.V1_TRIGGERED, DAY, half, half, half), (EVENT.AUTHORITY_UNPROVEN, DAY, half, half, half)],
    )
    assert verified(days[6]).intact is True
    evidence, verification = lineage_evidence(days)
    assert (evidence.status, verification.intact) == (GovernedPaperExecutionStatus.READY, True)
    assert evidence.terminal_protective_revoked_from_ns == at
    outside, unproven = "protective_revocation_outside_the_sealed_day", "protective_revocations_not_authentic"
    for given, reason in (
        ((), "protective_revocations_rewritten"),
        ((prot.revocation(authority, at + 1),), "protective_revocations_rewritten"),
        ((first, prot.revocation(authority, E(6))), outside),
        ((first, prot.revocation(authority, E(7) + 1)), outside),
        ((second, first), unproven),  # not in the order they take effect
        ((first, replace(second, effective_at_ns=E(6) + 2)), unproven),
        ((first, prot.revocation(authority, E(6) + 1, authority_digest="c" * 64)), unproven),
        ((first, prot.revocation(authority, E(6) + 1, approval_kind=prot.SYNTHETIC)), unproven),
        ([first], unproven),
    ):
        with gpe.refused(reason):
            lifecycle_day(days[:6], revocations=given)


# --- what stays refused ---------------------------------------------------------------------------------------------------------


def test_in_production_a_policy_v3_authorizes_nothing_and_its_first_day_is_blocked() -> None:
    # T-25, R-32, E-40, VV-6
    """Four position methods await human approval; no table here changes that."""

    world = lifecycle_world()[0]
    inputs = prot.authority_inputs(
        world, authority_id="gpe-protective-lifecycle", position_management_policy=v3_policy()
    )
    authority = build_governed_paper_protective_authority(inputs)
    assert authority.status is GovernedPaperProtectiveAuthorityStatus.NEEDS_GOVERNANCE_APPROVAL
    pending = [name for name, kind in POSITION_MANAGEMENT_V3_METHOD_AUTHORITY.items() if "HUMAN_APPROVAL" in kind.value]
    assert len(pending) == 4 and [text.rsplit(":", 1)[1] for text in authority.reason_codes] == sorted(pending)  # noqa: PLR2004
    with rlt.tables(), ilt.incubation_table():
        seal_inputs = lifecycle_inputs(
            (),
            authority=authority,
            authority_inputs=inputs,
            sizing=GovernedPaperSizingContext(ctr_source=None),
            protective_lifecycle=lifecycle_of(None),
        )[2]
        seal = build_governed_paper_day_seal(seal_inputs)
        assert verify_governed_paper_day_seal(seal, seal_inputs).intact is True
    assert (seal.schema_version, seal.status) == (V15_SEAL, BLOCKED)
    assert seal.reason_codes == (gpe.code("protective_authority_not_authorized"),)
    assert (seal.schedule.schema_version, seal.schedule.protective_plan) == (V11, HistoricalExecutionProtectivePlan())
    assert seal.episodes == () and seal.protective_lifecycle_evidence_digest == ""


def test_the_real_entry_rules_refuse_this_entry_check_by_check_as_the_accepted_rule_set_does() -> None:
    # T-25, T-28, R-32, VV-2
    """Over the same records the two rule sets differ in no status, and in the reason of one check only."""

    new = lifecycle_day(flat_days(), tables=production_checks).seal
    accepted = ()
    for _ in range(4):
        accepted = (*accepted, accepted_day(accepted))
    old = accepted[3].seal
    assert (new.schema_version, old.schema_version) == (V15_SEAL, "governed-paper-day-seal.v13")
    assert (new.status, old.status, new.episodes, old.episodes) == (SEALED, SEALED, (), ())
    assert (new.entry_safety_rule_set_digest, old.entry_safety_rule_set_digest) == (
        gate.GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_DIGEST,
        gate.GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST,
    )
    (mine,), (theirs,) = new.entry_safety_decisions, old.entry_safety_decisions
    assert not mine.entry_permitted and not theirs.entry_permitted
    assert (mine.first_failure_check_id, mine.first_failure_reason) == (
        theirs.first_failure_check_id,
        theirs.first_failure_reason,
    )
    assert [(item.check_id, item.status) for item in mine.checks] == [
        (item.check_id, item.status) for item in theirs.checks
    ]
    moved = [left.check_id for left, right in zip(mine.checks, theirs.checks) if left.reason != right.reason]
    assert moved == ["FB-STOP-TIGHTENING"]
    (tightening,) = [item for item in mine.checks if item.check_id == "FB-STOP-TIGHTENING"]
    assert tightening.status is gate.GovernedPaperEntrySafetyStatus.BLOCKED_PROTECTION_UNREPRESENTABLE
    assert tightening.reason.endswith(":unified_protective_policy_requires_human_approval")


def test_a_lineage_runs_the_lifecycle_from_day_0_or_never() -> None:
    # VV-1, VV-2
    day0, day1 = flat_days(2)
    accepted = ilt.incubation_days(2)
    for item, changes, reason in (
        (day1, {"protective_lifecycle": None}, "protective_lifecycle_lineage_switched"),
        (accepted[1], {"protective_lifecycle": lifecycle_of(None)}, "protective_lifecycle_lineage_switched"),
        (day0, {"incubation": None}, "protective_lifecycle_needs_the_incubation_lineage"),
        (day0, {"protective_lifecycle": object()}, "protection_inputs_malformed:protective_lifecycle"),
        (day0, {"protective_lifecycle": None}, POLICY_MISMATCH),
        (accepted[0], {"protective_lifecycle": lifecycle_of(None)}, POLICY_MISMATCH),
    ):
        with lifecycle_tables(), gpe.refused(reason):
            build_governed_paper_day_seal(kst.switched(item, **changes))


def test_the_volume_source_is_one_append_only_source_complete_through_each_seal() -> None:
    # R-27
    """X1 for the ADV and the market volume: what a sealed day read is what every later day reads."""

    (day0,) = flat_days(1)
    kept, changed = volume_source(1), "market_volume_source_changed_inside_the_lineage"
    outside = "market_volume_revocation_outside_the_sealed_day"
    incomplete = "market_volume_capture_not_complete_through_the_seal"
    name = "market_volume_qualification_digest"
    for prior, source, reason in (
        ({}, None, changed),
        ({name: "0" * 64}, kept, changed),
        ({name: "", "market_volume_capture_digest": "", "market_volume_capture_record_count": 0}, kept, changed),
        (
            {},
            replace(kept, capture=replace(kept.capture, capture_digest="0" * 64)),
            "market_volume_source_not_authentic",
        ),
        ({"market_volume_revocation_digests": ("0" * 64,)}, kept, "market_volume_revocations_rewritten"),
        ({}, volume_source(1, revoked=(E(1),)), outside),
        ({}, volume_source(1, revoked=(E(2) + 1,)), outside),
        ({}, volume_source(0), incomplete),
        ({}, volume_source(2), incomplete),
    ):
        with gpe.refused(reason):
            lifecycle_day(after(day0, **prior), protective_lifecycle=lifecycle_of(source))
    revoked = lifecycle_day((day0,), protective_lifecycle=lifecycle_of(volume_source(1, revoked=(E(1) + 1, E(2)))))
    assert (revoked.seal.status, len(revoked.seal.market_volume_revocation_digests)) == (SEALED, 2)
    capture = kept.capture
    assert (
        flat_days(2)[1].seal.market_volume_capture_digest,
        flat_days(2)[1].seal.market_volume_capture_record_count,
    ) == (
        capture.capture_digest,
        len(capture.trades) + len(capture.statements),
    )


def test_a_forged_lifecycle_fact_never_verifies_even_resealed() -> None:
    # WC-27, T-22, R-29, E-35, VV-3
    """A seal agrees with itself and still proves nothing its inputs do not."""

    item = reduced_days()[5]
    schedule = item.seal.schedule
    plan = schedule.protective_plan
    known = tuple(replace(step, adv=None if step.adv is None else "1") for step in plan.reference_advs)
    fast = HistoricalExecutionLiquidityWindow(E(5), E(6), "a" * 64)  # a liquidity state nobody may prove yet
    (window,) = schedule.protective_windows
    forged_plans = (
        replace(plan, triggers=()),
        replace(plan, state_steps=plan.state_steps[:1]),
        replace(plan, reference_advs=known),
        replace(plan, request_bounds=plan.request_bounds[1:]),
        replace(plan, liquidity_windows=(fast,)),
    )
    changes = [
        {name: "0" * 64} for name in V15_FIELDS if name.endswith(("_digest", "_open", "_close"))
    ]  # the seven v15 facts but the two that are no digest
    changes += [
        {"market_volume_revocation_digests": ("0" * 64,)},
        {"market_volume_capture_record_count": item.seal.market_volume_capture_record_count + 1},
        {"open_protective_ledger_obligation_count": 0},
        {"pending_protective_child_time_ns": E(6) - 1},
        {"incubation_prefix_digest_close": "0" * 64},
        {"protective_revocation_digests": ("0" * 64,)},
        {"protective_revoked_from_ns": E(5)},
    ]
    stated_schedules = [replace(schedule, protective_plan=forged) for forged in forged_plans]
    stated_schedules += [
        replace(schedule, protective_windows=(replace(window, authority_digest="f" * 64),)),
        replace(schedule, protective_windows=(replace(window, window_end_ns=window.window_end_ns + 1),)),
        replace(schedule, protective_windows=()),
    ]
    for stated in stated_schedules:
        assert stated != schedule
        changes.append({"schedule": stated, "schedule_digest": historical_execution_admission_schedule_digest(stated)})
    assert verified(item).intact is True
    with one_rebuild():
        for change in changes:
            assert verified(replace(item, seal=gpe.reseal_seal(item.seal, **change))).intact is False, change
        assert verified(item).intact is True


def test_no_replay_rewrites_what_a_day_sealed_of_the_lifecycle() -> None:
    # T-20, R-27, E-36
    """X1: the next day re-derives the ledger from G and must find the sealed prefix; the two incubation forms never mix."""

    days, sealed = reduced_days(), ledger_of(reduced_days()[5])
    incubation = evaluated(days[5]).incubation_evidence
    accepted_form = governed_paper_incubation_prefix_digest(incubation, before_ns=E(6))  # type: ignore[arg-type]
    assert sealed.excursions[-1].closed_ns is None
    for change, reason in (
        ({"protective_lifecycle_prefix_digest_close": "0" * 64}, "protective_lifecycle_prefix_rewritten"),
        ({"incubation_prefix_digest_close": accepted_form}, "incubation_prefix_rewritten"),
    ):
        with gpe.refused(reason):
            lifecycle_day((*days[:5], *after(days[5], **change)))


def test_the_incubation_prefix_of_this_lineage_outlives_an_entry_that_knows_a_closed_trade() -> None:
    # R-27, E-36
    """The accepted form binds a Kelly reading that names the trade by its own re-run, so it changes with the next day."""

    sealed, later = (evaluated(reduced_days()[day]).incubation_evidence for day in (5, 6))
    assert sealed is not None and later is not None
    names = [
        (left.kelly_reading_digest == right.kelly_reading_digest)
        for left, right in zip(sealed.readings, later.readings)
    ]
    assert names == [True, False]  # the entry of day 5 knows the trade that closed on day 3
    accepted = [governed_paper_incubation_prefix_digest(one, before_ns=E(6)) for one in (sealed, later)]
    stable = [
        governed_paper_incubation_prefix_digest(one, before_ns=E(6), run_independent=True) for one in (sealed, later)
    ]
    assert accepted[0] != accepted[1] and stable[0] == stable[1]
    assert stable[0] == reduced_days()[6].seal.incubation_prefix_digest_open
    # before that entry both forms are stable, and they never share a digest
    early = [
        governed_paper_incubation_prefix_digest(one, before_ns=E(5), run_independent=form)
        for form in (False, True)
        for one in (sealed, later)
    ]
    assert early[0] == early[1] != early[2] == early[3]
    # every other fact of a reading still moves the stable form
    moved = replace(sealed, readings=(sealed.readings[0], replace(sealed.readings[1], attempts_before=9)))
    assert governed_paper_incubation_prefix_digest(moved, before_ns=E(6), run_independent=True) != stable[0]
    with pytest.raises(GovernedPaperIncubationError, match="prefix_query_malformed$"):
        governed_paper_incubation_prefix_digest(sealed, before_ns=E(6), run_independent=1)  # type: ignore[arg-type]


def test_the_lineage_evidence_is_v15_and_refuses_a_rewritten_or_backfilled_volume_capture() -> None:
    # T-22, R-29
    evidence, verification = lineage_evidence(reduced_days())
    assert (evidence.schema_version, evidence.status) == (V15_EVIDENCE, GovernedPaperExecutionStatus.READY)
    assert (verification.intact, verification.reason_codes) == (True, ())
    (day0,) = flat_days(1)
    capture = volume_source(1).capture
    late = gmvt.Trade("late", E(1) - HOUR, gmvt.amount(1), E(1))  # received before day 1 opened, stated only after it
    sealed = [item for item in capture.trades if item.receipt_time_ns <= E(1)]
    backfilled = gmvt.context(
        [*sealed, late, *capture.trades[len(sealed) :]],
        capture.statements,
        through=E(2),
        source=volume_source(1).qualification,
    )
    for source, reason in (
        (volume_source(1, adv=ADV + 1), "market_volume_capture_rewritten:1"),
        (backfilled, "market_volume_capture_backfilled_before_the_day:1"),
    ):
        days = (day0, lifecycle_day((day0,), protective_lifecycle=lifecycle_of(source)))
        assert days[1].seal.status is SEALED  # a seal is a local derivation; the lineage is what the evidence proves
        with gpe.refused(reason):
            lineage_evidence(days)


# --- the version lines ----------------------------------------------------------------------------------------------------------


def test_no_other_seal_or_evaluation_carries_a_lifecycle_fact_and_this_one_carries_no_v2_ledger() -> None:
    # T-24, R-30, E-37, VV-1, VV-2
    """A payload states exactly what its version has."""

    item = flat_days(2)[1]
    accepted = ilt.incubation_days(2)[1].seal
    assert set(V15_FIELDS).isdisjoint(governed_paper_day_seal_to_dict(accepted))
    refusal = "legacy_schema_carries_an_extension_field"
    for seal, change, reason in (
        *((accepted, {name: value}, name) for name, value in V15_VALUES.items()),
        *((item.seal, {name: "0" * 64}, name) for name in V2_LEDGER_FIELDS),
    ):
        with pytest.raises(ValueError, match=f"{refusal}:{reason}$"):
            gpe.reseal_seal(seal, **change)
    found = evaluated(item)
    payload = gate.governed_paper_entry_safety_evidence_to_dict(found)
    assert "protective_lifecycle_evidence" in payload and "protective_ledger_evidence" not in payload
    v2 = plt.ledger_gate(plt.ledger_days(2)[1], 1, plt.NO_PROOFS)
    assert "protective_lifecycle_evidence" not in gate.governed_paper_entry_safety_evidence_to_dict(v2)
    for evidence, change, reason in (
        (found, {"protective_ledger_evidence": v2.protective_ledger_evidence}, "a_protective_ledger_evidence"),
        (v2, {"protective_lifecycle_evidence": found.protective_lifecycle_evidence}, "a_protective_lifecycle_evidence"),
    ):
        with pytest.raises(ValueError, match=f"legacy_rule_set_carries_{reason}$"):
            gate.governed_paper_entry_safety_evidence_to_dict(replace(evidence, **change))


def test_rule_set_v14_is_v12_read_on_the_lifecycle_ledger_and_v12_keeps_its_bytes() -> None:
    # T-24, R-30, E-37, VV-2
    rules = gate.GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET
    accepted = gate.GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET
    digest = gate.GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_DIGEST
    assert gate.GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST == ACCEPTED_MAIN_RULE_SET_V12_DIGEST
    assert (rules["rule_set_id"], digest) == (
        "governed-paper-entry-safety.v14",
        edge_sha256_text(edge_canonical_json(rules)),
    )
    assert set(rules) == set(accepted) - {"protective_ledger_rule"} | {"protective_lifecycle_rule"}
    moved = {name for name in set(rules) & set(accepted) if rules[name] != accepted[name]}
    assert moved == {"rule_set_id", "contract_id", "checks", "protective_rule"}
    changed = [(new, old) for new, old in zip(rules["checks"], accepted["checks"]) if new != old]  # type: ignore[call-overload]
    assert len(rules["checks"]) == len(accepted["checks"]) and len(changed) == 1  # type: ignore[arg-type]
    ((new, old),) = changed
    assert new["check_id"] == "PROTECTIVE-LEDGER" and {**new, "clause": ""} == {**old, "clause": ""}
    stated = rules["protective_lifecycle_rule"]
    assert stated["ledger_rule_id"] == "governed-paper-protective-obligation-ledger.v4"  # type: ignore[index]
    assert stated["without_a_producer"] == ["liquidity_state", "compliant_splitting_construction", "HC-05d"]  # type: ignore[index]
    needs = "protective_lifecycle_rule_set_needs_the_incubation_rule_set$"
    with pytest.raises(gate.GovernedPaperEntrySafetyError, match=needs):
        gate.governed_paper_entry_safety_rule_set(protective_lifecycle=True)


def test_the_gate_refuses_a_lifecycle_without_its_policy_its_schedule_or_its_facts() -> None:
    # VV-1, VV-2
    (new,), old = flat_days(1), accepted_day(())
    lifecycle = new.seal_inputs.protection.protective_lifecycle
    halted = replace(new.seal.schedule, exposure_halt_from_ns=E(0))  # a halt no proof implies
    for item, changes, reason in (
        (new, {"protective_lifecycle": object()}, "protective_lifecycle_context_malformed"),
        (new, {"incubation": None}, "protective_lifecycle_without_the_incubation_rule_set"),
        (new, {"protective_lifecycle": None}, "protective_lifecycle_policy_and_rule_set_mismatch"),
        (old, {"protective_lifecycle": lifecycle}, "protective_lifecycle_policy_and_rule_set_mismatch"),
        (
            new,
            {"schedule": old.seal.schedule},
            "portfolio_not_derivable",
        ),  # the engine: a policy v3 needs a schedule v11
        (old, {"schedule": new.seal.schedule}, "portfolio_not_derivable"),  # and a schedule v11 needs a policy v3
        (new, {"schedule": halted}, "protective_lifecycle_not_derivable"),
    ):
        with pytest.raises(gate.GovernedPaperEntrySafetyError, match=f"^{est.code(reason)}$"):
            lifecycle_gate(item, **changes)
    observation = iat.v12(True)
    for change, reason in (
        ({"protective_lifecycle": 1}, "protective_lifecycle"),
        ({"protective_lifecycle": True, "incubation": None}, "protective_lifecycle_without_the_incubation_facts"),
    ):
        with pytest.raises(
            gate.GovernedPaperEntrySafetyError, match=f"^{est.code(f'observation_malformed:{reason}')}$"
        ):
            gate.evaluate_governed_paper_entry_safety(replace(observation, **change))
    plain, unified = (
        {item.check_id: item for item in gate.evaluate_governed_paper_entry_safety(one).checks}
        for one in (observation, replace(observation, protective_lifecycle=True))
    )
    assert {name for name, check in unified.items() if check.status is not plain[name].status} == set()


def test_the_gate_takes_only_the_window_that_its_proven_authority_leaves() -> None:
    # T-22, R-29, E-23, E-35, VV-3, VV-4, EX-18
    """Over the 200-day genesis: a schedule may name an authority nobody gave, and the engine fills under it all the same."""

    item = reduced_days()[5]
    economics, schedule = replayed(item)[0], item.seal.schedule
    (window,) = schedule.protective_windows
    nobodys = replace(window, authority_digest="f" * 64)
    stated = replace(schedule, protective_windows=(nobodys,))
    forged = simulate_historical_execution_governed_paper(
        economics, expected_result_digest=economics.result_digest, schedule=stated
    )
    assert [(fill.outcome, fill.filled_quantity) for fill in forged.fills] == [
        (fill.outcome, fill.filled_quantity) for fill in replayed(item)[1].fills
    ]
    with lifecycle_tables():
        proven, given = authority_proof(item), est.seal_protection(item)
        ended = authority_proof(item, SECOND_OPENING)
    assert (proven.window, ended.window) == (window, replace(window, window_end_ns=SECOND_OPENING))
    foreign, unread = "protective_window_not_of_the_proven_authority", "protective_lifecycle_not_derivable"
    for changes, declared, reason in (
        ({}, schedule, foreign),  # a window without a proof
        ({"protective_authority": ended}, schedule, foreign),  # or with the proof of a shorter one
        ({"protective_authority": proven, "protective_window": None}, schedule, foreign),
        ({"protective_authority": proven, "protective_window": nobodys}, stated, foreign),
        ({"protective_authority": object()}, schedule, "protective_authority_proof_malformed"),
        ({"protective_authority": proven}, stated, unread),  # the schedule alone names it
        ({"protective_window": None}, schedule, unread),  # no authority at all, and a schedule that states one
    ):
        with pytest.raises(gate.GovernedPaperEntrySafetyError, match=f"^{est.code(reason)}$") as raised:
            lifecycle_gate(item, schedule=declared, protection=replace(given, **changes))  # type: ignore[arg-type]
        if reason == unread:
            cause = "schedule_protective_windows_not_of_the_proven_authority"
            assert str(raised.value.__cause__).endswith(f":{cause}")
    # the accepted rule sets read no such proof
    old = accepted_day(())
    with lifecycle_tables():
        carried = replace(est.seal_protection(old), protective_authority=authority_proof(old))
    refused = "protective_authority_proof_without_the_protective_lifecycle"
    with pytest.raises(gate.GovernedPaperEntrySafetyError, match=f"^{est.code(refused)}$"):
        lifecycle_gate(old, protection=carried)


# --- the fixed point -------------------------------------------------------------------------------------------------------------


def test_the_fixed_point_takes_the_one_state_that_reproduces_itself_and_settles_no_cycle() -> None:
    # VV-5
    """An order that is not causal raises; the seal never chooses one of its states."""

    plans = [HistoricalExecutionProtectivePlan(), replace(HistoricalExecutionProtectivePlan(), triggers=("a",))]  # type: ignore[arg-type]
    bounds = ((), (), False)

    def settle(following: dict[tuple, tuple]) -> tuple:
        asked: list[tuple] = []

        def under(refused: tuple, incubation: object, plan: object) -> object:
            asked.append((refused, plan))
            refusals, planned = following[(refused, plans.index(plan))]  # type: ignore[arg-type]
            return SimpleNamespace(
                refused_decision_sequences=refusals, incubation_evidence=object(), planned=plans[planned]
            )

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(seal_module, "governed_paper_incubation_schedule_bounds", lambda _: bounds)
            state = seal_module._lifecycle_fixed_point(  # noqa: SLF001
                (1, 2), under, lambda found: plans[0] if found is None else found.planned
            )
        assert len(asked) == len(set(asked))  # no state is ever asked twice
        return state

    # every entry starts refused; the first is then admitted, which proves a trigger, which refuses the second
    causal = {((1, 2), 0): ((2,), 0), ((2,), 0): ((), 1), ((), 1): ((2,), 1), ((2,), 1): ((2,), 1)}
    assert settle(causal) == ((2,), bounds, plans[1])
    circular = {((1, 2), 0): ((2,), 1), ((2,), 1): ((1, 2), 0)}
    with gpe.refused("protective_lifecycle_fixed_point_not_converged"):
        settle(circular)


def test_a_source_the_plan_cannot_read_stops_the_seal() -> None:
    # VV-3
    def unreadable(*_: object, **__: object) -> object:
        raise GovernedPaperProtectivePlanError("governed_paper_protective_plan:sources_malformed")

    with pytest.MonkeyPatch.context() as patch, gpe.refused("protective_plan_not_derivable"):
        patch.setattr(seal_module, "derive_governed_paper_protective_plan", unreadable)
        lifecycle_day(())
