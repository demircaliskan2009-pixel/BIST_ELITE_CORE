"""S1_PROTECTIVE_NONURGENT_UNIFIED_CONSTRUCTION_V1 tests: the adopted HC-11c, HC-11f, HD-04 and PE-1 methods in the one
engine (schedule v10, outcome v5), the independently reconstructing successor ledger (rule v3, evidence v2), entry rule
set v13 and the day seal v14 lineage.

SYNTHETIC TEST VALUES ONLY. Every world, participation policy, approval, instrument specification, source
qualification, capture, trade, coverage attestation, reading, proof, book, price and instant here is a synthetic fixture
that exercises structure. None is a calibrated value, a qualified source, an approved policy, an approved DEC-1 grant or
a real human decision. The TEST-ONLY participation table is installed only where a test says so; the PRODUCTION table
admits no participation artifact and stays in force everywhere else, so in production no nonurgent child is ever derived.

Every governed S1 entry is refused (entry rule sets v7-v13): the engine-level worlds therefore open their position under
a TEST-ONLY permissive admission of the entry fill alone (``permissive_entries``: the v7 R-5/CVaR and v8 Kelly fill gates,
which refuse every synthetic entry and are not under test here, are bypassed). The protective path under test, the
engine's nonurgent derivation and the verifier's reconstruction, runs unpatched.

It proves, by the validation matrix of the construction record (docs/crypto_core/s1_protective_nonurgent_unified_
construction_v1.md):

* A. the exact methods: TARGET and DEMAND (V01-V03, V39), the frozen ADV (V06-V09, V11, V12), V_market (V10-V12), the
  layered caps and their applicability (V13-V17), the impact measure (V20-V22) and the derivation's bounds (V29);
* B. the participation evidence boundary: the approval table, the policy's N = 30, the instrument binding, the capture
  binding and the neutral facts (V07, V08, V41);
* C. the engine and the independent verifier on authentic triggers: the positive end-to-end path (V42), the shared
  allowance and C versus F (V04, V18), the impact pause and its exact half-open interval (V20, V24, V25), the 30-second
  retry and the DEC-1 refusal (V28, V30), v1 precedence (V26), the integrity exemption (V27), the missed deadline and the
  verified-zero discharge (V31, V32), long and short symmetry (V33, V34), KS-3 on declared triggers (V02, V19), replay
  and prefix invariance (V35, V38) and the rejection of every rehashed forgery (V05, V23, V37);
* D. rule set v13, the world G seal v14 lineage (V36, V41) and the byte identity of every accepted artifact (V40).
"""

from __future__ import annotations

import contextlib
import functools
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction

import pytest

import crypto_core.validation.governed_paper_protective_nonurgent as nu
import crypto_core.validation.historical_execution_economics as econ_module
from crypto_core.validation.edge_artifact_core import edge_payload_digest
from crypto_core.validation.governed_admitted_variant_paper_execution import (
    GovernedPaperExecutionStatus,
    build_governed_paper_day_seal,
    governed_paper_day_seal_to_dict,
)
from crypto_core.validation.governed_paper_entry_safety import (
    GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET,
    GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST,
    GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_DIGEST,
    GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_NONURGENT_RULE_SET,
    GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_NONURGENT_RULE_SET_DIGEST,
    GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_NONURGENT_RULE_SET_ID,
    GovernedPaperEntrySafetyError,
    governed_paper_entry_safety_rule_set,
)
from crypto_core.validation.governed_paper_execution_authority import GovernedPaperApprovalKind
from crypto_core.validation.governed_paper_kill_switch import governed_paper_kill_switch_ladder_digest
from crypto_core.validation.governed_paper_protective_ledger import (
    GOVERNED_PAPER_PROTECTIVE_LEDGER_NONURGENT_EVIDENCE_SCHEMA,
    GOVERNED_PAPER_PROTECTIVE_LEDGER_NONURGENT_RULE_DIGEST,
    GOVERNED_PAPER_PROTECTIVE_LEDGER_RULE_DIGEST,
    GovernedPaperProtectiveLedgerContext,
    GovernedPaperProtectiveLedgerError,
    GovernedPaperProtectiveLedgerEventKind,
    GovernedPaperProtectiveLedgerNonurgentInputs,
    GovernedPaperProtectiveNonurgentLedgerEvidence,
    GovernedPaperProtectiveNonurgentSchedule,
    GovernedPaperProtectiveScheduleStatus,
    GovernedPaperUnfulfilledReason,
    derive_governed_paper_protective_ledger,
    governed_paper_protective_ledger_event_chain_intact,
    governed_paper_protective_ledger_evidence_digest,
    governed_paper_protective_ledger_nonurgent_triggers,
    governed_paper_protective_ledger_open_at,
    governed_paper_protective_ledger_prefix_digest,
    governed_paper_protective_ledger_schedule_bounds,
)
from crypto_core.validation.governed_paper_protective_nonurgent import (
    GOVERNED_PAPER_PARTICIPATION_ADV_WINDOW_DAYS,
    GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE,
    GovernedPaperNonurgentError,
    GovernedPaperNonurgentVerdict,
    GovernedPaperParticipationApprovalTable,
    GovernedPaperParticipationCoverageRecord,
    GovernedPaperParticipationRole,
    GovernedPaperParticipationTradeRecord,
    GovernedPaperProtectiveNonurgentContext,
    build_governed_paper_instrument_specification,
    build_governed_paper_participation_approval,
    build_governed_paper_participation_capture,
    build_governed_paper_participation_policy,
    build_governed_paper_participation_qualification,
    canonical_governed_paper_protective_nonurgent_context,
    governed_paper_nonurgent_decision_book,
    governed_paper_nonurgent_derivation,
    governed_paper_nonurgent_participation_bounds,
    governed_paper_nonurgent_participation_status,
    governed_paper_participation_admission,
)
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_NONURGENT_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_NONURGENT_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION,
    HistoricalExecutionEconomicsError,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionIntentAction,
    HistoricalExecutionLiquidityState,
    HistoricalExecutionNonurgentTrigger,
    HistoricalExecutionNonurgentTriggerKind,
    HistoricalExecutionParticipationBounds,
    HistoricalExecutionParticipationCoverage,
    HistoricalExecutionParticipationFault,
    HistoricalExecutionParticipationSource,
    HistoricalExecutionParticipationTrade,
    HistoricalExecutionProtectiveWindow,
    HistoricalExecutionSide,
    canonical_historical_execution_admission_schedule,
    historical_execution_admission_schedule_to_dict,
    historical_execution_governed_paper_outcome_digest,
    historical_execution_governed_paper_outcome_to_dict,
    historical_execution_nonurgent_impact,
    historical_execution_nonurgent_rate,
    historical_execution_nonurgent_target,
    historical_execution_participation_adv,
    historical_execution_participation_reading,
    historical_execution_participation_volume,
    historical_execution_visible_observations,
)

try:  # the module objects pytest collects (basename import): the shared synthetic worlds and their exact memos
    import test_governed_admitted_variant_paper_execution as gpe
    import test_governed_paper_incubation_authority_lineage as ilt
    import test_governed_paper_kill_switch as kst
    import test_governed_paper_protective_ledger as plt
    import test_governed_paper_risk_lineage as rlt
    import test_governed_paper_risk_measurement as rmt
    import test_governed_paper_sizing_chain as sct
    import test_historical_execution_protective_lifecycle as lifet
    from test_governed_paper_kelly_reading import _production_tables_with_exact_memos  # noqa: F401 - autouse memos
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_governed_admitted_variant_paper_execution as gpe
    from tests.crypto_core.validation import test_governed_paper_incubation_authority_lineage as ilt
    from tests.crypto_core.validation import test_governed_paper_kill_switch as kst
    from tests.crypto_core.validation import test_governed_paper_protective_ledger as plt
    from tests.crypto_core.validation import test_governed_paper_risk_lineage as rlt
    from tests.crypto_core.validation import test_governed_paper_risk_measurement as rmt
    from tests.crypto_core.validation import test_governed_paper_sizing_chain as sct
    from tests.crypto_core.validation import test_historical_execution_protective_lifecycle as lifet
    from tests.crypto_core.validation.test_governed_paper_kelly_reading import (  # noqa: F401 - autouse memos
        _production_tables_with_exact_memos,
    )

SECOND = 1_000_000_000
MINUTE = 60 * SECOND
HOUR = 60 * MINUTE
DAY = 24 * HOUR
NS = 1
V10 = HISTORICAL_EXECUTION_NONURGENT_ADMISSION_SCHEDULE_SCHEMA_VERSION
V9 = HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION
OUTCOME_V5 = HISTORICAL_EXECUTION_NONURGENT_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
OUTCOME_V4 = HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
SYNTHETIC = GovernedPaperApprovalKind.TEST_ONLY_SYNTHETIC
HUMAN = GovernedPaperApprovalKind.HUMAN_GOVERNANCE
KS3 = HistoricalExecutionNonurgentTriggerKind.KS3_CLOSE
SS3 = HistoricalExecutionNonurgentTriggerKind.SS3_CLOSE
E = GovernedPaperProtectiveLedgerEventKind
R = GovernedPaperUnfulfilledReason
Verdict = GovernedPaperNonurgentVerdict
DAILY = GovernedPaperParticipationRole.DAILY_TRADE_HISTORY
REAL_TIME = GovernedPaperParticipationRole.REAL_TIME_TRADES
TEST_TABLE = GovernedPaperParticipationApprovalTable("test_only", SYNTHETIC, ())
PRODUCTION_PARTICIPATION_TABLE = nu._APPROVAL_TABLE  # noqa: SLF001 - captured at import, before any patch
ANCHOR = lifet.ANCHOR  # a UTC midnight
APPROVED = ANCHOR - 40 * DAY  # every SYNTHETIC participation artifact is approved 40 days before the anchor's day
WINDOW = ANCHOR - 30 * DAY  # the 30 completed UTC days before the anchor's day
D1 = lifet.decision_instant(1)  # 16:00:10: world baseline()'s second decision, where the CRISIS reading proves SS-3
BOOK64 = lifet.book_visible(64)  # 16:00:31: the first authenticated book instant after D1
BOOK65, BOOK66, BOOK67 = lifet.book_visible(65), lifet.book_visible(66), lifet.book_visible(67)
GRID = Fraction(1, 10**18)  # the scale-18 quantity grid


def d(value: object) -> str:
    return lifet.d(value)


# --- TEST-ONLY scaffolds ----------------------------------------------------------------------------------------------------


@contextlib.contextmanager
def participation_table(table: GovernedPaperParticipationApprovalTable = TEST_TABLE) -> Iterator[None]:
    """SYNTHETIC, TEST-ONLY: the participation approval table for one block (the production table admits none)."""

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(nu, "_APPROVAL_TABLE", table)
        yield
    assert nu._APPROVAL_TABLE is PRODUCTION_PARTICIPATION_TABLE  # noqa: SLF001


@contextlib.contextmanager
def permissive_entries() -> Iterator[None]:
    """TEST-ONLY: admit the synthetic entry fill past the v7 R-5/CVaR and v8 Kelly fill gates, which refuse every
    synthetic entry and are not under test. Nothing protective is patched."""

    simulation = econ_module._GovernedPaperSimulation  # noqa: SLF001
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(simulation, "_risk_fill_admission", lambda self, *args: None)
        patch.setattr(simulation, "_kelly_fill_admission", lambda self, *args: None)
        yield


# --- the SYNTHETIC participation evidence -----------------------------------------------------------------------------------


def qualification(role: GovernedPaperParticipationRole, **changes: object):  # noqa: ANN201
    values: dict[str, object] = {
        "qualification_id": f"synthetic-{role.value.lower()}",
        "revision": "r1",
        "role": role,
        "provider": "synthetic-provider",
        "dataset_channel": "synthetic-channel",
        "venue": "SYNTHETIC-VENUE",
        "instrument": lifet.INS,
        "specification_revision": "spec-r1",
        "quantity_unit": "instrument-native-contract",
        "source_version": "v1",
        "approval_kind": SYNTHETIC,
        "approver_reference": "synthetic-approver",
        "approved_at_ns": APPROVED,
    }
    values.update(changes)
    return build_governed_paper_participation_qualification(**values)  # type: ignore[arg-type]


def trade(trade_id: str, executed: int, quantity: object, known: int) -> GovernedPaperParticipationTradeRecord:
    return GovernedPaperParticipationTradeRecord(trade_id, executed, d(quantity), known)


def covered(start: int, end: int, known: int) -> GovernedPaperParticipationCoverageRecord:
    return GovernedPaperParticipationCoverageRecord(start, end, known)


def window_trades(quantity: object = 4800, *, skip: tuple[int, ...] = ()) -> tuple:
    """One SYNTHETIC trade per window day (none on the ``skip`` days), executed at 01:00 and known at 02:00 that day."""

    return tuple(
        trade(f"day-{k}", WINDOW + k * DAY + HOUR, quantity, WINDOW + k * DAY + 2 * HOUR)
        for k in range(GOVERNED_PAPER_PARTICIPATION_ADV_WINDOW_DAYS)
        if k not in skip
    )


WINDOW_COVERAGE = (covered(WINDOW, ANCHOR, ANCHOR - SECOND),)  # the whole window, complete and final 1 s before G


def real_time_records(
    per_minute: object = 6, *, start: int = ANCHOR + 15 * HOUR, end: int = ANCHOR + 18 * HOUR
) -> tuple:
    """SYNTHETIC real-time trades, one per minute over ``[start, end)``, each known 1 s after it executes, and one
    coverage-and-finality attestation of ``[start, b)`` known at every authenticated book instant ``b`` of the span."""

    trades = tuple(
        trade(f"rt-{k}", start + k * MINUTE, per_minute, start + k * MINUTE + SECOND)
        for k in range((end - start) // MINUTE)
    )
    instants = [lifet.book_visible(j) for j in range(96 * 2) if start < lifet.book_visible(j) <= end]
    return trades, tuple(covered(start, at, at) for at in instants)


def context(  # noqa: PLR0913
    *,
    daily_trades: tuple | None = None,
    daily_coverage: tuple = WINDOW_COVERAGE,
    real_time: tuple | None = None,
    spec_changes: dict[str, object] | None = None,
    policy: object = None,
    approval_kind: GovernedPaperApprovalKind = SYNTHETIC,
    approved: int = APPROVED,
    daily_changes: dict[str, object] | None = None,
) -> GovernedPaperProtectiveNonurgentContext:
    """A SYNTHETIC participation context: the N = 30 policy and its approval, the identity-conversion instrument
    specification of world baseline()'s instrument, both sources and their captures (TEST_ONLY_SYNTHETIC throughout)."""

    adopted = policy or build_governed_paper_participation_policy(
        policy_id="synthetic-participation", revision="r1", adv_window_days=30
    )
    approval = build_governed_paper_participation_approval(
        approval_id="synthetic-approval",
        policy_digest=adopted.policy_digest,  # type: ignore[attr-defined]
        approval_kind=approval_kind,
        approver_reference="synthetic-approver",
        approved_at_ns=approved,
    )
    spec_values: dict[str, object] = {
        "specification_id": "synthetic-spec",
        "venue": "SYNTHETIC-VENUE",
        "instrument": lifet.INS,
        "specification_revision": "spec-r1",
        "quantity_unit": "instrument-native-contract",
        "native_per_engine_quantity": "1",
        "conversion_reference": "synthetic:identity-conversion",
        "approval_kind": SYNTHETIC,
        "approver_reference": "synthetic-approver",
        "approved_at_ns": APPROVED,
    }
    spec_values.update(spec_changes or {})
    daily = qualification(DAILY, **(daily_changes or {}))
    live = qualification(REAL_TIME)
    rt_trades, rt_coverage = real_time if real_time is not None else ((), ())
    return GovernedPaperProtectiveNonurgentContext(
        policy=adopted,  # type: ignore[arg-type]
        approval=approval,
        specification=build_governed_paper_instrument_specification(**spec_values),  # type: ignore[arg-type]
        daily=daily,
        daily_capture=build_governed_paper_participation_capture(
            capture_id="synthetic-daily-capture",
            qualification=daily,
            trades=window_trades() if daily_trades is None else daily_trades,
            coverage=daily_coverage,
        ),
        real_time=live,
        real_time_capture=build_governed_paper_participation_capture(
            capture_id="synthetic-real-time-capture", qualification=live, trades=rt_trades, coverage=rt_coverage
        ),
    )


@functools.cache
def base_context() -> GovernedPaperProtectiveNonurgentContext:
    return context()


def bounds_of(ctx: GovernedPaperProtectiveNonurgentContext, table: object = TEST_TABLE):  # noqa: ANN201
    with participation_table(table):  # type: ignore[arg-type]
        return governed_paper_nonurgent_participation_bounds(ctx, instrument=lifet.INS)


# --- the engine and the verifier on one world ------------------------------------------------------------------------------


def crisis_at(world: tuple, *indexes: int) -> tuple:
    decisions = world[0].run.decisions
    return tuple(plt.crisis(decisions[index]) for index in indexes)


def run(  # noqa: PLR0913
    world: tuple,
    ctx: GovernedPaperProtectiveNonurgentContext,
    readings: tuple = (),
    *,
    protective: tuple | None = None,
    declared: tuple | None = None,
    proofs: tuple = (),
    table: object = TEST_TABLE,
) -> tuple:
    """World ``world``'s schedule v10 re-run under ``ctx`` (its participation facts) and its successor ledger.

    Without ``declared`` the triggers settle at the causal fixed point the day seal reaches (each round declares the
    triggers the previous round's ladder and readings prove); with it they are the declared ones (an unconverged ledger
    when they differ). Returns (outcome, ladder, evidence)."""

    w, result, schedule, reference = world
    policy = plt.policy_of(result)
    integrity = GovernedPaperProtectiveLedgerContext(proofs)
    with participation_table(table), permissive_entries(), plt.integrity_table(plt.TEST_ONLY_TABLE):  # type: ignore[arg-type]
        participation = governed_paper_nonurgent_participation_bounds(ctx, instrument=result.instrument)
        halt, flatten = governed_paper_protective_ledger_schedule_bounds(
            integrity, book_source_digest=w.dataset.source_manifest_digest, horizon_ns=result.evaluation_end_ns
        )
        entries = sct.entries_of(reference)
        changes = {} if protective is None else {"protective_windows": protective}
        base = replace(
            plt.v6_of(schedule, reference, **changes),
            depth_caps=sct.caps_for(entries, entries[0].side),  # the depth cap of the entry's own side
            schema_version=V10,
            participation=participation,
            exposure_halt_from_ns=halt,
            flatten_windows=flatten,
        )
        triggers = () if declared is None else declared
        for _ in range(6):
            derived = plt.derivation(world, replace(base, nonurgent_triggers=triggers))
            found = governed_paper_protective_ledger_nonurgent_triggers(derived.ladder, readings)
            if declared is not None or found == triggers:
                break
            triggers = found
        evidence = derive_governed_paper_protective_ledger(
            genesis_digest=plt.GENESIS,
            instrument=result.instrument,
            start_ns=result.evaluation_start_ns,
            outcome=derived.outcome,
            ladder=derived.ladder,
            system_states=readings,
            decision_instants=tuple(item.decision_time_ns for item in w.run.decisions),
            context=integrity,
            book_source_digest=w.dataset.source_manifest_digest,
            depth_cap_fraction=policy.visible_depth_cap_fraction,
            nonurgent=GovernedPaperProtectiveLedgerNonurgentInputs(ctx, w.dataset, policy),
        )
    assert evidence.evidence_digest == governed_paper_protective_ledger_evidence_digest(evidence)
    assert all(governed_paper_protective_ledger_event_chain_intact(item) for item in evidence.schedules)
    return derived.outcome, derived.ladder, evidence


def verify(
    world: tuple, outcome: object, ladder: object, ctx: object, readings: tuple = (), table: object = TEST_TABLE
):  # noqa: ANN201, PLR0913
    """The successor ledger re-derived from ``outcome`` and ``ladder`` (the verifier alone)."""

    w, result = world[0], world[1]
    policy = plt.policy_of(result)
    with participation_table(table), plt.integrity_table(plt.TEST_ONLY_TABLE):  # type: ignore[arg-type]
        return derive_governed_paper_protective_ledger(
            genesis_digest=plt.GENESIS,
            instrument=result.instrument,
            start_ns=result.evaluation_start_ns,
            outcome=outcome,  # type: ignore[arg-type]
            ladder=ladder,  # type: ignore[arg-type]
            system_states=readings,
            decision_instants=tuple(item.decision_time_ns for item in w.run.decisions),
            context=GovernedPaperProtectiveLedgerContext(),
            book_source_digest=w.dataset.source_manifest_digest,
            depth_cap_fraction=policy.visible_depth_cap_fraction,
            nonurgent=GovernedPaperProtectiveLedgerNonurgentInputs(ctx, w.dataset, policy),  # type: ignore[arg-type]
        )


def events_of(evidence: object) -> list[tuple]:
    (schedule,) = evidence.schedules  # type: ignore[attr-defined]
    return [
        (
            item.kind,
            item.time_ns,
            item.quantity,
            None if item.unfulfilled is None else item.unfulfilled.reason,
        )
        for item in schedule.events
    ]


def children_of(outcome: object) -> list[tuple]:
    fills = {item.intent_id: item for item in outcome.fills}  # type: ignore[attr-defined]
    return [(item, fills[item.child_id]) for item in outcome.nonurgent_children]  # type: ignore[attr-defined]


@functools.cache
def baseline() -> tuple:
    return plt.baseline()


@functools.cache
def scenario(name: str) -> tuple:
    """The SYNTHETIC end-to-end scenarios (the SS-3 CRISIS reading at D1 on the open SHORT unless stated)."""

    world, ctx, readings = baseline(), base_context(), crisis_at(baseline(), 1)
    options: dict[str, object] = {}
    if name == "production":
        options["table"] = GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE
    elif name == "real_time":  # ADV = 10, so ANCHOR_Q0 = 1 > ADV / 20 and P-B binds on the real-time trades
        ctx = context(daily_trades=window_trades(10), real_time=real_time_records())
    elif name == "impact":  # the execution book's mid jumps 2% above the decision mid (below the SHORT's v1 stop)
        world = plt.world_of(lifet.path_to(lifet.LONG_RUN, (lifet.POSITIVE,) * 6, mark=jumped(65, 102)))
        readings = crisis_at(world, 1)
    elif name == "stop":  # the mark crosses the SHORT's v1 stop while the child is in flight
        world = plt.world_of(lifet.path_to(lifet.LONG_RUN, (lifet.POSITIVE,) * 6, mark=jumped(65, 104)))
        readings = crisis_at(world, 1)
    elif name == "long":
        world = plt.world_of(lifet.path_to(lifet.LONG_RUN, (lifet.NEGATIVE,) * 6))
        readings = crisis_at(world, 1)
    elif name == "dec1":  # no DEC-1 window from 16:00 until 16:30
        options["protective"] = (
            HistoricalExecutionProtectiveWindow(ANCHOR, ANCHOR + 16 * HOUR, "a" * 64),
            HistoricalExecutionProtectiveWindow(ANCHOR + 16 * HOUR + 30 * MINUTE, lifet.LONG_RUN + DAY, "a" * 64),
        )
    elif name == "repeat":  # a second CRISIS reading at D2 repeats an open kind
        readings = crisis_at(world, 1, 2)
    elif name != "positive":
        raise AssertionError(name)
    outcome, ladder, evidence = run(world, ctx, readings, **options)  # type: ignore[arg-type]
    return world, ctx, readings, outcome, ladder, evidence


def jumped(slot: int, price: object):  # noqa: ANN201
    def mark(j: int) -> Fraction:
        return Fraction(price) if j >= slot else Fraction(100)  # type: ignore[arg-type]

    return mark


@functools.cache
def booked(*extra: tuple[int, object, object, int], mark_jump: tuple[int, object] | None = None) -> tuple:
    """A SYNTHETIC world with extra authenticated books (event instant, mid, half spread, depth), visible 1 s later."""

    changes: dict[str, object] = {
        "extra_books": tuple((at, Fraction(mid), Fraction(half), depth) for at, mid, half, depth in extra)
    }  # type: ignore[arg-type]
    if mark_jump is not None:
        changes["mark"] = jumped(*mark_jump)
    return plt.world_of(lifet.path_to(lifet.LONG_RUN, (lifet.POSITIVE,) * 6, **changes))


# --- A. the exact methods ---------------------------------------------------------------------------------------------------


def test_v01_v02_the_cumulative_target_before_at_and_after_the_deadline_and_an_earlier_joining_deadline() -> None:
    # PN-01: KS-3 at minute 0 on a position of 10, deadline minute 30
    def target(minute: object, deadline: int = 30) -> Fraction:
        return historical_execution_nonurgent_target(
            anchor_quantity=Fraction(10),
            anchor_ns=0,
            deadline_ns=deadline * MINUTE,
            time_ns=int(Fraction(minute) * MINUTE),
        )

    assert [target(0), target(12), target(30), target(45)] == [0, 4, 10, 10]
    assert target(10) == Fraction(10, 3) and target(20) == Fraction(20, 3)  # PN-05, PN-04 (exact, never rounded)
    # PN-03: SS-3 INTRADAY joins at minute 10 (deadline 25): D_eff = 25 without re-anchoring, TARGET(10) = 4
    assert target(10, deadline=25) == 4 and target(10, deadline=25) > target(10)
    assert [max(Fraction(0), target(10, deadline=25) - closed) for closed in (0, 2, 4)] == [4, 2, 0]
    # PN-02: a deadline at or before the anchor gives the whole ANCHOR_Q0 from the anchor
    assert (
        historical_execution_nonurgent_target(anchor_quantity=Fraction(10), anchor_ns=5, deadline_ns=5, time_ns=5) == 10
    )
    # T-PROT-32: monotone in t and in an earlier deadline, bounded by ANCHOR_Q0
    values = [target(Fraction(step, 7)) for step in range(0, 7 * 40)]
    assert values == sorted(values) and max(values) == 10 and min(values) == 0
    assert all(target(minute, 25) >= target(minute, 30) for minute in range(0, 40))


def test_v39_the_target_and_impact_compare_exact_rationals_without_premature_rounding() -> None:
    assert historical_execution_nonurgent_impact(fill_vwap=Fraction(101), decision_mid=Fraction(100)) == Fraction(
        1, 100
    )
    assert historical_execution_nonurgent_impact(fill_vwap=Fraction(99), decision_mid=Fraction(100)) == Fraction(1, 100)
    above = historical_execution_nonurgent_impact(fill_vwap=Fraction(10101, 100), decision_mid=Fraction(100))
    below = historical_execution_nonurgent_impact(fill_vwap=Fraction(10099, 100), decision_mid=Fraction(100))
    assert above == Fraction(101, 10000) and below == Fraction(99, 10000)  # PN-10
    # PN-19: 7.07 + 10^-30 against a mid of 7 opens a block although its 7.07 rendering would not
    tiny = historical_execution_nonurgent_impact(
        fill_vwap=Fraction(707, 100) + Fraction(1, 10**30), decision_mid=Fraction(7)
    )
    assert tiny is not None and tiny > Fraction(1, 100)
    # PN-10 / V21: fills of 1 at 101 and 2 at 101.005 give VWAP 303.01/3 and m = 301/30000
    vwap = (Fraction(101) + 2 * Fraction(101005, 1000)) / 3
    assert vwap == Fraction(30301, 300)
    assert historical_execution_nonurgent_impact(fill_vwap=vwap, decision_mid=Fraction(100)) == Fraction(301, 30000)


@pytest.mark.parametrize(
    ("vwap", "mid"),
    [
        (Fraction(100), Fraction(0)),
        (Fraction(100), Fraction(-1)),
        (Fraction(0), Fraction(100)),
        (Fraction(-1), Fraction(1)),
    ],
)
def test_v22_a_missing_zero_or_negative_mid_or_fill_never_measures_an_impact(vwap: Fraction, mid: Fraction) -> None:
    assert historical_execution_nonurgent_impact(fill_vwap=vwap, decision_mid=mid) is None
    assert historical_execution_nonurgent_impact(fill_vwap=1.0, decision_mid=Fraction(1)) is None  # type: ignore[arg-type]


def neutral(**changes: object) -> HistoricalExecutionParticipationBounds:
    values: dict[str, object] = {
        "admitted_from_ns": APPROVED,
        "adv_window_days": 30,
        "native_per_engine_quantity": "1",
        "daily": HistoricalExecutionParticipationSource(
            tuple(
                HistoricalExecutionParticipationTrade(WINDOW + k * DAY + HOUR, WINDOW + k * DAY + 2 * HOUR, d(4800))
                for k in range(30)
            ),
            (HistoricalExecutionParticipationCoverage(WINDOW, ANCHOR, ANCHOR - SECOND),),
            (),
        ),
        "market": HistoricalExecutionParticipationSource((), (), ()),
    }
    values.update(changes)
    return HistoricalExecutionParticipationBounds(**values)  # type: ignore[arg-type]


def test_v06_v07_the_frozen_adv_counts_verified_zero_days_and_refuses_a_missing_day_or_a_zero_adv() -> None:
    t0 = ANCHOR + 16 * HOUR
    assert historical_execution_participation_adv(neutral(), anchor_ns=t0) == (Fraction(4800), "")
    # HP-03: the window is the 30 completed UTC days before t0's day; t0's own day is excluded
    same_day_trade = neutral(
        daily=replace(
            neutral().daily,
            trades=(
                *neutral().daily.trades,
                HistoricalExecutionParticipationTrade(ANCHOR + HOUR, ANCHOR + HOUR, d(10**6)),
            ),
        )
    )
    assert historical_execution_participation_adv(same_day_trade, anchor_ns=t0) == (Fraction(4800), "")
    # HP-04: verified zero-volume days count as zero (covered, no trade); 15 days of 4800 give ADV 2400
    zero_days = neutral(daily=replace(neutral().daily, trades=neutral().daily.trades[::2]))
    assert historical_execution_participation_adv(zero_days, anchor_ns=t0) == (Fraction(2400), "")
    # an uncovered day is never zero and never replaced by an older day
    gap = neutral(
        daily=replace(
            neutral().daily,
            coverage=(
                HistoricalExecutionParticipationCoverage(WINDOW - DAY, WINDOW + 10 * DAY, ANCHOR - SECOND),
                HistoricalExecutionParticipationCoverage(WINDOW + 11 * DAY, ANCHOR, ANCHOR - SECOND),
            ),
        )
    )
    assert historical_execution_participation_adv(gap, anchor_ns=t0) == (None, "adv_coverage_or_finality_unproven")
    # HP-05: thirty verified zero days give ADV 0: no admissible reading
    empty = neutral(daily=replace(neutral().daily, trades=()))
    assert historical_execution_participation_adv(empty, anchor_ns=t0) == (None, "adv_not_positive")
    # the approvals must be known strictly before the anchor, and the window must exist
    assert historical_execution_participation_adv(neutral(admitted_from_ns=t0), anchor_ns=t0)[1] == (
        "participation_not_admitted_before_the_anchor"
    )
    assert historical_execution_participation_adv(neutral(admitted_from_ns=0), anchor_ns=29 * DAY)[1] == (
        "adv_window_before_the_epoch"
    )


def test_v09_v11_v12_the_adv_is_frozen_at_the_anchor_and_late_conflicting_or_unfinal_evidence_refuses_it() -> None:
    t0 = ANCHOR + 16 * HOUR
    # HP-06: coverage known only at t0 (not strictly before it) leaves the reading unproven for the whole schedule
    late_finality = neutral(
        daily=replace(neutral().daily, coverage=(HistoricalExecutionParticipationCoverage(WINDOW, ANCHOR, t0),))
    )
    assert historical_execution_participation_adv(late_finality, anchor_ns=t0)[0] is None
    assert historical_execution_participation_adv(late_finality, anchor_ns=t0 + 1)[0] == 4800
    # a backfill or correction known after t0 never rewrites the frozen reading
    backfill = neutral(
        daily=replace(
            neutral().daily,
            trades=(*neutral().daily.trades, HistoricalExecutionParticipationTrade(WINDOW + HOUR, t0 + HOUR, d(10**6))),
            faults=(HistoricalExecutionParticipationFault(WINDOW + HOUR, t0 + HOUR),),
        )
    )
    assert historical_execution_participation_adv(backfill, anchor_ns=t0) == (Fraction(4800), "")
    # a fault known before t0 (a conflicting identity, or a trade published after its coverage) refuses the reading
    known_fault = replace(backfill.daily, faults=(HistoricalExecutionParticipationFault(WINDOW + HOUR, t0 - 1),))
    assert historical_execution_participation_adv(neutral(daily=known_fault), anchor_ns=t0) == (
        None,
        "adv_source_fault",
    )


def test_the_neutral_facts_count_an_exact_redelivery_once_and_fault_a_conflict_or_a_late_publication() -> None:
    base = window_trades()
    redelivered = (*base, trade("day-0", WINDOW + HOUR, 4800, ANCHOR - 2 * SECOND))  # the same trade, received again
    conflict = (*base, trade("day-3", WINDOW + 3 * DAY + HOUR, 1, ANCHOR - 2 * SECOND))  # one identity, other content
    late = (*base, trade("late-1", WINDOW + 5 * DAY, 7, ANCHOR))  # published after the coverage known at ANCHOR - 1 s
    with participation_table():
        exact = governed_paper_nonurgent_participation_bounds(context(daily_trades=redelivered), instrument=lifet.INS)
        conflicting = governed_paper_nonurgent_participation_bounds(
            context(daily_trades=conflict), instrument=lifet.INS
        )
        published_late = governed_paper_nonurgent_participation_bounds(context(daily_trades=late), instrument=lifet.INS)
    assert exact is not None and len(exact.daily.trades) == 30 and exact.daily.faults == ()
    assert historical_execution_participation_adv(exact, anchor_ns=ANCHOR + HOUR) == (Fraction(4800), "")
    assert conflicting is not None
    assert conflicting.daily.faults == (
        HistoricalExecutionParticipationFault(WINDOW + 3 * DAY + HOUR, ANCHOR - 2 * SECOND),
    )  # the identity's execution, from the conflict's own knowledge instant; never resolved by choosing one
    assert historical_execution_participation_adv(conflicting, anchor_ns=ANCHOR + HOUR)[1] == "adv_source_fault"
    assert published_late is not None
    assert published_late.daily.faults == (HistoricalExecutionParticipationFault(WINDOW + 5 * DAY, ANCHOR),)
    assert historical_execution_participation_adv(published_late, anchor_ns=ANCHOR + HOUR)[1] == "adv_source_fault"
    # at an anchor before the late trade is known (strictly), the reading stands (no retrospective effect)
    assert historical_execution_participation_adv(published_late, anchor_ns=ANCHOR) == (Fraction(4800), "")


def market(trades: tuple = (), coverage: tuple = (), faults: tuple = ()) -> HistoricalExecutionParticipationBounds:
    return neutral(market=HistoricalExecutionParticipationSource(trades, coverage, faults))


def test_v10_v11_market_volume_is_the_half_open_execution_window_known_at_the_decision_coordinate() -> None:
    t0, t = ANCHOR + 16 * HOUR, ANCHOR + 16 * HOUR + 10 * MINUTE
    cover = (HistoricalExecutionParticipationCoverage(t0 - HOUR, t, t),)
    trades = (
        HistoricalExecutionParticipationTrade(t0 - 1, t0, d(1000)),  # executed before t0: never counted
        HistoricalExecutionParticipationTrade(t0, t0 + 1, d(3)),  # executed at t0: counted (HP-08)
        HistoricalExecutionParticipationTrade(t0 + MINUTE, t0 + MINUTE + 1, d(5)),
        HistoricalExecutionParticipationTrade(t - 1, t + 1, d(700)),  # known only after t: excluded at t
        HistoricalExecutionParticipationTrade(t, t, d(900)),  # executed at t: outside [t0, t)
    )
    assert historical_execution_participation_volume(market(trades, cover), anchor_ns=t0, time_ns=t) == (
        Fraction(8),
        "",
    )
    assert historical_execution_participation_volume(market(trades, cover), anchor_ns=t0, time_ns=t0) == (
        Fraction(0),
        "",
    )
    # the coverage must be known at the coordinate and cover the whole interval: a gap or a later attestation refuses it
    for coverage in (
        (HistoricalExecutionParticipationCoverage(t0 + 1, t, t),),
        (HistoricalExecutionParticipationCoverage(t0, t, t + 1),),
        (
            HistoricalExecutionParticipationCoverage(t0, t0 + MINUTE, t),
            HistoricalExecutionParticipationCoverage(t0 + MINUTE + 1, t, t),
        ),
    ):
        assert historical_execution_participation_volume(market(trades, coverage), anchor_ns=t0, time_ns=t) == (
            None,
            "market_volume_coverage_unproven",
        )
    # adjacent attestations do cover; a fault known at the coordinate refuses; a later-known fault does not reach back
    split = (
        HistoricalExecutionParticipationCoverage(t0, t0 + MINUTE, t),
        HistoricalExecutionParticipationCoverage(t0 + MINUTE, t, t),
    )
    assert historical_execution_participation_volume(market(trades, split), anchor_ns=t0, time_ns=t)[0] == 8
    fault = (HistoricalExecutionParticipationFault(t0 + MINUTE, t),)
    assert historical_execution_participation_volume(market(trades, cover, fault), anchor_ns=t0, time_ns=t)[1] == (
        "market_volume_source_fault"
    )
    later = (HistoricalExecutionParticipationFault(t0 + MINUTE, t + 1),)
    assert historical_execution_participation_volume(market(trades, cover, later), anchor_ns=t0, time_ns=t)[0] == 8


def reading_at(bounds: object, q0: object, minute: object, *, ks3: bool, consumed: object = 0, state: object = None):  # noqa: ANN201, PLR0913
    t0 = ANCHOR + 16 * HOUR
    return historical_execution_participation_reading(
        bounds,  # type: ignore[arg-type]
        anchor_ns=t0,
        anchor_quantity=Fraction(q0),  # type: ignore[arg-type]
        time_ns=t0 + int(Fraction(minute) * MINUTE),  # type: ignore[arg-type]
        adv_cap_applies=ks3,
        consumed=Fraction(consumed),  # type: ignore[arg-type]
        **({} if state is None else {"state": state}),
    )


def test_v13_v14_v15_applicability_reads_the_immutable_anchor_against_adv_over_20_and_both_caps_bind() -> None:
    t0 = ANCHOR + 16 * HOUR
    cover = (HistoricalExecutionParticipationCoverage(t0, t0 + DAY, t0),)
    trades = tuple(HistoricalExecutionParticipationTrade(t0 + k * MINUTE, t0 + k * MINUTE, d(20)) for k in range(60))
    live = market(trades, cover)  # 20 per minute: V_market at minute 15 is 300
    # HP-10 with ADV = 4800 (ADV / 20 = 240): KS-3 and Q0 10: P-A only
    only_adv = reading_at(live, 10, 15, ks3=True, state=HistoricalExecutionLiquidityState.NORMAL)
    assert (
        only_adv.adv_cap_applies,
        only_adv.real_time_cap_applies,
        only_adv.allowance_adv,
        only_adv.allowance_real_time,
    ) == (
        True,
        False,
        Fraction(1),
        None,
    )  # HP-13: r = 1/50 gives A_ADV(15) = 1
    # SS-3 alone and Q0 241: P-B only; KS-3 and Q0 241: both; SS-3 alone and Q0 10: neither (no fabricated allowance)
    only_rt = reading_at(live, 241, 15, ks3=False, state=HistoricalExecutionLiquidityState.NORMAL)
    assert (only_rt.allowance_adv, only_rt.allowance_real_time, only_rt.remaining) == (None, Fraction(6), Fraction(6))
    both = reading_at(live, 241, 15, ks3=True, state=HistoricalExecutionLiquidityState.NORMAL)
    assert (both.allowance_adv, both.allowance_real_time, both.remaining) == (Fraction(1), Fraction(6), Fraction(1))
    neither = reading_at(live, 10, 15, ks3=False)
    assert (neither.reason, neither.remaining, neither.allowance_adv, neither.allowance_real_time) == (
        "",
        None,
        None,
        None,
    )
    # HP-11: the strict 5% threshold: 239 and 240 leave P-B inapplicable, 241 makes it apply
    assert [reading_at(live, q0, 15, ks3=False).real_time_cap_applies for q0 in (239, 240, 241)] == [False, False, True]
    # HP-12: the test reads ANCHOR_Q0, never a child or the shrinking remainder: a consumed F leaves it applicable
    shrunk = reading_at(live, 241, 15, ks3=False, consumed=230, state=HistoricalExecutionLiquidityState.NORMAL)
    assert shrunk.real_time_cap_applies is True and shrunk.remaining == 0
    # an unproven ADV leaves applicability unproven (no child), whatever the obligation kind
    unproven = reading_at(neutral(daily=replace(neutral().daily, trades=())), 10, 15, ks3=False)
    assert (unproven.reason, unproven.real_time_cap_applies) == ("adv_not_positive", None)
    # an applicable P-B without a complete real-time reading is unproven
    gap = reading_at(neutral(), 241, 15, ks3=False)
    assert (gap.reason, gap.real_time_cap_applies) == ("market_volume_coverage_unproven", True)
    assert reading_at(None, 10, 15, ks3=True).reason == "participation_not_admitted"


def test_v16_v17_the_rate_halves_for_crisis_or_unknown_and_a_reduced_allowance_never_reverses_a_fill() -> None:
    assert [historical_execution_nonurgent_rate(state) for state in HistoricalExecutionLiquidityState] == [
        Fraction(1, 50),
        Fraction(1, 50),
        Fraction(1, 50),
        Fraction(1, 100),
        Fraction(1, 100),
    ]
    assert historical_execution_nonurgent_rate("NORMAL") == Fraction(1, 100)  # type: ignore[arg-type] - not a state
    # HP-13: CRISIS or unknown gives A_ADV(15) = 1/2; the engine and verifier read UNKNOWN (no §1.17 producer)
    assert reading_at(neutral(), 10, 15, ks3=True).allowance_adv == Fraction(1, 2)
    # HP-14: a child of 1 filled at minute 15 (F = 1); at minute 20, unknown: A_ADV = 2/3, R = 0, and the fill stands
    assert reading_at(neutral(), 10, 20, ks3=True, consumed=1).remaining == 0
    assert reading_at(neutral(), 10, 40, ks3=True, consumed=1).remaining == Fraction(1, 3)
    # HP-24: exact arithmetic: A_ADV(7) = 7/30 at r = 1/100 (7/15 at 1/50)
    assert reading_at(neutral(), 10, 7, ks3=True).allowance_adv == Fraction(7, 30)
    assert reading_at(
        neutral(), 10, 7, ks3=True, state=HistoricalExecutionLiquidityState.DEEP
    ).allowance_adv == Fraction(7, 15)
    # an exact conversion: native = engine x k; the allowance is converted back to engine quantity
    halved = neutral(native_per_engine_quantity="1/2")
    assert reading_at(halved, 10, 15, ks3=True).remaining == Fraction(1, 2) * 2  # R_native 1/2 -> engine 1


# --- B. the participation evidence boundary ---------------------------------------------------------------------------------


def test_v41_the_production_table_admits_no_participation_artifact_and_never_changes() -> None:
    assert nu._APPROVAL_TABLE is GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE  # noqa: SLF001
    assert GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE.admitted_digests == ()
    digest = "e" * 64
    assert (
        governed_paper_participation_admission(digest, SYNTHETIC)
        == "synthetic_artifact_refused_on_the_production_table"
    )
    assert governed_paper_participation_admission(digest, HUMAN) == "artifact_not_authorized_for_production_use"
    with participation_table():
        assert governed_paper_participation_admission(digest, SYNTHETIC) == ""
        assert governed_paper_participation_admission(digest, HUMAN) == (
            "only_test_only_synthetic_artifacts_on_the_test_only_table"
        )
    status = governed_paper_nonurgent_participation_status(base_context(), instrument=lifet.INS)
    assert (status.established, status.reason) == (
        False,
        "participation_policy_approval_not_admitted:synthetic_artifact_refused_on_the_production_table",
    )
    assert bounds_of(base_context(), GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE) is None
    human = context(approval_kind=HUMAN)
    assert (
        bounds_of(human, GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE) is None
    )  # listed by no authorization
    for table in (
        GovernedPaperParticipationApprovalTable("test_only", SYNTHETIC, ("e" * 64,)),
        GovernedPaperParticipationApprovalTable("production", SYNTHETIC, ()),
        GovernedPaperParticipationApprovalTable("other", HUMAN, ()),
    ):
        with participation_table(table), pytest.raises(GovernedPaperNonurgentError, match="approval_table_malformed"):
            governed_paper_participation_admission(digest, SYNTHETIC)


def test_the_policy_carries_exactly_the_adopted_method_and_n_30_and_every_artifact_is_digest_bound() -> None:
    policy = build_governed_paper_participation_policy(policy_id="p", revision="r1", adv_window_days=30)
    assert (policy.method_id, policy.adv_window_days) == ("LAYERED_PARTICIPATION_METHOD_V1", 30)
    for window in (29, 31, 0):
        with pytest.raises(GovernedPaperNonurgentError, match="policy_window_not_the_adopted_n_30"):
            build_governed_paper_participation_policy(policy_id="p", revision="r1", adv_window_days=window)
    forged = replace(policy, revision="r2")
    with pytest.raises(GovernedPaperNonurgentError, match="policy_digest_mismatch"):
        canonical_governed_paper_protective_nonurgent_context(GovernedPaperProtectiveNonurgentContext(policy=forged))
    ctx = base_context()
    other = build_governed_paper_participation_policy(policy_id="other", revision="r1", adv_window_days=30)
    for changed, reason in (
        (replace(ctx, policy=other), "approval_not_of_the_policy"),
        (replace(ctx, daily=ctx.real_time), "qualification_of_another_role"),
        (replace(ctx, daily_capture=ctx.real_time_capture), "capture_not_of_its_qualification"),
        (replace(ctx, daily=None), "capture_not_of_its_qualification"),
        (replace(ctx, specification=replace(ctx.specification, venue="FORGED")), "specification_digest_mismatch"),
    ):
        with pytest.raises(GovernedPaperNonurgentError, match=reason):
            canonical_governed_paper_protective_nonurgent_context(changed)
    with pytest.raises(GovernedPaperNonurgentError, match="capture_trades_not_in_knowledge_order"):
        build_governed_paper_participation_capture(
            capture_id="c", qualification=qualification(DAILY), trades=tuple(reversed(window_trades()[:2])), coverage=()
        )
    with pytest.raises(GovernedPaperNonurgentError, match="quantity_malformed"):
        build_governed_paper_participation_capture(
            capture_id="c", qualification=qualification(DAILY), trades=(trade("x", 1, 0, 2),), coverage=()
        )
    with pytest.raises(GovernedPaperNonurgentError, match="qualification_claims_production_use"):
        canonical_governed_paper_protective_nonurgent_context(
            replace(ctx, daily_capture=None, daily=replace(ctx.daily, production_use_authorized=True))
        )


def test_v07_v08_another_instrument_unit_or_revision_or_a_missing_conversion_yields_no_reading() -> None:
    # HP-02: the specification of another instrument, or no specification (no conversion evidence): no reading at all
    with participation_table():
        assert governed_paper_nonurgent_participation_status(
            context(spec_changes={"instrument": "OTHER"}), instrument=lifet.INS
        ).reason == ("instrument_specification_of_another_instrument")
        assert governed_paper_nonurgent_participation_status(
            replace(base_context(), specification=None), instrument=lifet.INS
        ).reason == ("instrument_specification_absent")
        for changes in (
            {"quantity_unit": "usd-notional"},
            {"specification_revision": "spec-r2"},
            {"instrument": "OTHER"},
        ):
            status = governed_paper_nonurgent_participation_status(context(daily_changes=changes), instrument=lifet.INS)
            assert (status.established, status.daily_reason) == (
                True,
                "participation_source_not_of_the_specified_instrument",
            )
            bounds = governed_paper_nonurgent_participation_bounds(context(daily_changes=changes), instrument=lifet.INS)
            assert bounds is not None and bounds.daily.trades == ()  # its evidence never counts
            assert historical_execution_participation_adv(bounds, anchor_ns=ANCHOR + HOUR)[0] is None
    with pytest.raises(GovernedPaperNonurgentError, match="rational_malformed:native_per_engine_quantity"):
        context(spec_changes={"native_per_engine_quantity": "0"})
    with pytest.raises(GovernedPaperNonurgentError, match="rational_malformed:native_per_engine_quantity"):
        context(spec_changes={"native_per_engine_quantity": "2/4"})  # an ambiguous, non-canonical conversion


def test_the_derivation_bounds_the_child_by_every_term_truncates_toward_zero_and_refuses_below_the_grid() -> None:
    world = baseline()
    w, result = world[0], world[1]
    observations = historical_execution_visible_observations(
        w.dataset, policy=plt.policy_of(result), instrument=result.instrument
    )
    policy = plt.policy_of(result)

    def derive(**changes: object):  # noqa: ANN202
        values: dict[str, object] = {
            "bounds": neutral(),
            "observations": observations,
            "policy": policy,
            "anchor_ns": D1,
            "anchor_quantity": Fraction(1),
            "obligations": ((D1, SS3),),
            "time_ns": BOOK64,
            "closed": Fraction(0),
            "position": Fraction(-1),
            "exposure_increased": False,
            "consumed": Fraction(0),
        }
        values.update(changes)
        return governed_paper_nonurgent_derivation(**values)  # type: ignore[arg-type]

    child = derive()
    assert (child.verdict, child.target, child.requested, child.binding) == (
        Verdict.CHILD,
        Fraction(7, 300),
        Fraction(23333333333333333, 10**18),  # truncated toward zero, never rounded up (V29)
        "DEMAND",
    )
    assert child.depth_cap == Fraction(2) and child.decision_mid == Fraction(100)  # 2% of the 100 asks a SHORT buys
    assert derive(position=Fraction(-2)).verdict is Verdict.POSITION_UNPROVEN  # ANCHOR_Q0 - C differs (V05)
    assert derive(exposure_increased=True).reason == "exposure_increased_after_the_anchor"
    assert derive(time_ns=D1).verdict is Verdict.NO_DEMAND  # TARGET(t0) = 0
    assert derive(bounds=None).verdict is Verdict.CAP_UNPROVEN
    # KS-3 (30-minute deadline): TARGET = 21 s / 30 min = 7/600 and, at ADV 4800, A_ADV = 4800 / 100 x 21 s / 1 day =
    # 7/600 too: a tie goes to the earlier term; at ADV 2400 the allowance (7/1200) strictly binds
    tie = derive(obligations=((D1, KS3),))
    assert (tie.binding, tie.demand, tie.reading.remaining) == ("DEMAND", Fraction(7, 600), Fraction(7, 600))  # type: ignore[union-attr]
    halved = neutral(
        daily=replace(neutral().daily, trades=tuple(replace(item, quantity=d(2400)) for item in neutral().daily.trades))
    )
    bound = derive(bounds=halved, obligations=((D1, KS3),))
    assert (bound.binding, bound.reading.remaining) == ("PARTICIPATION", Fraction(7, 1200))  # type: ignore[union-attr]
    assert derive(bounds=halved, obligations=((D1, KS3),), consumed=Fraction(7, 1200)).verdict is Verdict.CAP_BINDING
    # a least bound below 10^-18 truncates to zero: no child (V29); one grid unit above it is sent exactly
    tiny = Fraction(1, 10**12)
    assert derive(time_ns=D1 + 1, anchor_quantity=tiny, position=-tiny).verdict is Verdict.BELOW_GRID
    assert derive(time_ns=D1 + 1).requested == Fraction(1111111, 10**18)  # 1/(9 x 10^11) truncated, never rounded up
    # a future-visible book never proves the decision (V22): before 16:00:31 the latest visible book is 15:45:31's
    assert (
        governed_paper_nonurgent_decision_book(observations, policy, time_ns=BOOK64 - 1, long_position=False)
        is not None
    )
    assert governed_paper_nonurgent_decision_book(observations, policy, time_ns=ANCHOR, long_position=False) is None


# --- C. the engine and the independent verifier -------------------------------------------------------------------------------


def test_v42_one_synthetic_engine_to_verifier_path_derives_reconstructs_and_discharges_a_nonurgent_close() -> None:
    world, ctx, readings, outcome, ladder, evidence = scenario("positive")
    assert outcome.schema_version == OUTCOME_V5 and outcome.schedule.schema_version == V10
    assert outcome.schedule.nonurgent_triggers == (
        HistoricalExecutionNonurgentTrigger(D1, SS3, readings[0].reading_digest),
    )
    assert type(evidence) is GovernedPaperProtectiveNonurgentLedgerEvidence
    assert (evidence.schema_version, evidence.rule_digest, evidence.nonurgent_triggers_converged) == (
        GOVERNED_PAPER_PROTECTIVE_LEDGER_NONURGENT_EVIDENCE_SCHEMA,
        GOVERNED_PAPER_PROTECTIVE_LEDGER_NONURGENT_RULE_DIGEST,
        True,
    )
    (first, first_fill), (second, second_fill) = children_of(outcome)
    assert (first.attempt_time_ns, first.target_quantity, first.requested_quantity, first.binding_term) == (
        BOOK64,
        "7/300",
        d("0.023333333333333333"),
        "DEMAND",
    )
    assert (first.side, first.action, first.decision_mid_price, first.participation_allowance) == (
        HistoricalExecutionSide.BUY,
        HistoricalExecutionIntentAction.CLOSE_SHORT,
        "100",
        None,  # SS-3 alone and ANCHOR_Q0 = 1 <= ADV / 20 = 240: no participation cap applies (HP-10)
    )
    assert (first_fill.outcome, first_fill.execution_time_ns, second.attempt_time_ns) == (
        HistoricalExecutionFillOutcome.FILLED,
        BOOK65,
        BOOK65,  # the remainder is derived at the fill instant, after the fill outcome (equal-instant order)
    )
    assert (second.target_quantity, second.closed_quantity, second.requested_quantity) == (
        "1",  # past the 15-minute deadline TARGET is ANCHOR_Q0
        d("0.023333333333333333"),
        d("0.976666666666666667"),
    )
    assert second_fill.execution_time_ns == BOOK66
    assert events_of(evidence) == [
        (E.OPENED, D1, d(1), None),
        (E.CHILD_SENT, BOOK64, d("0.023333333333333333"), None),
        (E.CHILD_FILLED, BOOK65, d("0.023333333333333333"), None),
        (E.CHILD_SENT, BOOK65, d("0.976666666666666667"), None),
        (E.DEADLINE_MISSED, BOOK65, "", R.ENGINE_UNREPRESENTABLE),  # the first injected instant after 16:15:10
        (E.CHILD_FILLED, BOOK66, d("0.976666666666666667"), None),
        (E.DISCHARGED, BOOK66, "", None),  # V32: only on the verified zero position
    ]
    (schedule,) = evidence.schedules
    assert type(schedule) is GovernedPaperProtectiveNonurgentSchedule
    assert schedule.status is GovernedPaperProtectiveScheduleStatus.DISCHARGED
    assert (schedule.participation.adv, schedule.participation.adv_reason, schedule.participation.anchor_ns) == (
        "4800",
        "",
        D1,
    )  # type: ignore[union-attr]
    records = schedule.nonurgent_children
    assert [
        (item.requested_quantity, item.outcome, item.adv, item.rate, item.participation_allowance) for item in records
    ] == [
        (d("0.023333333333333333"), "FILLED", "4800", "1/100", None),
        (d("0.976666666666666667"), "FILLED", "4800", "1/100", None),
    ]
    assert all(item.pause_until_ns is None and Fraction(item.impact) < Fraction(1, 100) for item in records)  # type: ignore[arg-type]
    assert (evidence.nonurgent_child_sent, evidence.target_path_defined, evidence.participation_method_defined) == (
        True,
        True,
        True,
    )
    assert (evidence.production_authority_granted, evidence.venue_orders_created, evidence.entry_authorized) == (
        False,
        False,
        False,
    )
    # no synthetic-to-production leakage: the same inputs under the PRODUCTION table derive nothing
    assert scenario("production")[3].nonurgent_children == ()


def test_v41_under_the_production_table_every_nonurgent_obligation_is_cap_unproven_and_no_child_is_derived() -> None:
    _, _, _, outcome, _, evidence = scenario("production")
    assert outcome.schedule.participation is None and outcome.nonurgent_children == ()
    (schedule,) = evidence.schedules
    (obligation,) = schedule.obligations
    assert obligation.caps.participation_method == (
        "CAP_UNPROVEN:participation_policy_approval_not_admitted:synthetic_artifact_refused_on_the_production_table"
    )
    kinds = [
        (item.kind, item.reason, None if item.unfulfilled is None else item.unfulfilled.reason)
        for item in schedule.events
    ]
    assert kinds[:3] == [
        (E.OPENED, "", None),
        (E.CAP_UNPROVEN, "participation_not_admitted", None),
        (E.DEADLINE_MISSED, "", R.CAP_UNPROVEN),
    ]
    assert evidence.nonurgent_child_sent is False and evidence.participation_status.established is False  # type: ignore[union-attr]
    assert governed_paper_protective_ledger_open_at(evidence, D1) == (obligation.obligation_id,)  # entries stay refused


def test_v04_v18_the_real_time_cap_binds_on_shared_consumption_kept_apart_from_c_and_names_cap_binding() -> None:
    world, ctx, readings, outcome, ladder, evidence = scenario("real_time")
    children = [item for item, _ in children_of(outcome)]
    # 16:00:31: V_market over [D1, 16:00:31) is 0 (the 16:00 trade precedes D1): R = 0, no child (CAP_BINDING)
    # 16:15:31: 15 trades of 6 (16:01-16:15): A_RT = 90/100 = 9/10 < DEMAND = 1 (deadline passed): the cap binds
    # 16:30:31: F = 9/10 (the filled child), 30 trades: A_RT = 9/5, R = 9/10; DEMAND = 1/10 binds
    assert [
        (item.attempt_time_ns, item.requested_quantity, item.binding_term, item.participation_allowance)
        for item in children
    ] == [
        (BOOK65, d("0.9"), "PARTICIPATION", "9/10"),
        (BOOK66, d("0.1"), "DEMAND", "9/10"),
    ]
    (schedule,) = evidence.schedules
    first, second = schedule.nonurgent_children
    assert (first.real_time_cap_applies, first.market_volume, first.allowance_real_time, first.consumed_quantity) == (
        True,
        "90",
        "9/10",
        d(0),
    )
    assert (second.market_volume, second.consumed_quantity, second.closed_quantity) == ("180", d("0.9"), d("0.9"))
    missed = [item for item in schedule.events if item.kind is E.DEADLINE_MISSED]
    assert [item.unfulfilled.reason for item in missed] == [R.CAP_BINDING]  # type: ignore[union-attr]
    assert schedule.status is GovernedPaperProtectiveScheduleStatus.DISCHARGED
    assert evidence.nonurgent_triggers_converged is True


def test_v20_v24_v25_an_impact_above_1_percent_pauses_derivation_over_the_half_open_300_second_interval() -> None:
    world, ctx, readings, outcome, ladder, evidence = scenario("impact")
    (first, first_fill), (second, _) = children_of(outcome)
    measure = historical_execution_nonurgent_impact(
        fill_vwap=Fraction(first_fill.fill_price), decision_mid=Fraction(100)
    )  # type: ignore[arg-type]
    assert measure is not None and measure > Fraction(1, 100) and first_fill.execution_time_ns == BOOK65
    # the fill at t_f opens [t_f, t_f + 300 s): no derivation at t_f (the remainder waits), the next book instant is free
    assert second.attempt_time_ns == BOOK66
    (schedule,) = evidence.schedules
    paused = [item for item in schedule.events if item.kind is E.PAUSED]
    assert [(item.time_ns, item.reference) for item in paused] == [(BOOK65, schedule.nonurgent_children[0].child_id)]
    assert schedule.nonurgent_children[0].pause_until_ns == BOOK65 + 300 * SECOND
    assert schedule.nonurgent_children[0].impact == str(measure)
    assert [item.unfulfilled.reason for item in schedule.events if item.kind is E.DEADLINE_MISSED] == [R.IMPACT_PAUSE]  # type: ignore[union-attr]
    # PE-1 boundaries with books at t_f + 300 s - 1 ns, at t_f + 300 s exactly and at t_f + 300 s + 1 ns
    end = BOOK65 + 300 * SECOND
    for offset, derived_at in ((-NS, None), (0, end), (NS, end + NS)):
        extra = booked((end + offset - SECOND, 102, Fraction(5, 100), 100), mark_jump=(65, 102))
        found, _, checked = run(extra, ctx, crisis_at(extra, 1))
        instants = [item.attempt_time_ns for item in found.nonurgent_children]
        assert instants[0] == BOOK64 and checked.nonurgent_triggers_converged is True
        assert instants[1] == (BOOK66 if derived_at is None else derived_at), (
            offset
        )  # expiry alone derives nothing more


def test_v30_v28_a_bookless_instant_retries_30_seconds_later_and_a_dec1_refusal_resumes_at_the_next_window() -> None:
    wide = Fraction(5)  # a 1000 bps book: no admissible decision book
    world = booked(
        (
            BOOK64 - SECOND - 1,
            100,
            wide,
            100,
        ),  # visible at 16:00:31 - 1 ns: the instant's decision book is inadmissible
    )
    ctx = base_context()
    outcome, _, evidence = run(world, ctx, crisis_at(world, 1))
    # BOOK_UNAVAILABLE at 16:00:31 - 1 ns; the valid slot book 1 ns later lies inside the 30-second retry: skipped
    assert outcome.nonurgent_children[0].attempt_time_ns == BOOK65
    (schedule,) = evidence.schedules
    assert [item.time_ns for item in schedule.events if item.kind is E.BOOK_UNAVAILABLE] == [BOOK64 - 1]
    # the slot book at 16:00:30 itself wide: BOOK_UNAVAILABLE, then books at +10 s (skipped) and +30 s (derived)
    wide_world = plt.world_of(
        lifet.path_to(
            lifet.LONG_RUN,
            (lifet.POSITIVE,) * 6,
            book=lambda j, mid: lifet.book_at(mid, half_spread=wide) if j == 64 else lifet.book_at(mid),
            extra_books=(
                (BOOK64 + 10 * SECOND - SECOND, Fraction(100), Fraction(5, 100), 100),
                (BOOK64 + 30 * SECOND - SECOND, Fraction(100), Fraction(5, 100), 100),
            ),
        )
    )
    retried, _, retried_evidence = run(wide_world, ctx, crisis_at(wide_world, 1))
    assert retried.nonurgent_children[0].attempt_time_ns == BOOK64 + 30 * SECOND
    (schedule,) = retried_evidence.schedules
    assert [(item.kind, item.time_ns) for item in schedule.events if item.kind is E.BOOK_UNAVAILABLE] == [
        (E.BOOK_UNAVAILABLE, BOOK64)
    ]
    # DEC-1: no window at 16:00:31: the child is refused at its instant and recurs at the next window (16:30)
    _, _, _, refused, _, refused_evidence = scenario("dec1")
    first, first_fill = children_of(refused)[0]
    assert (first.attempt_time_ns, first_fill.outcome, first_fill.reason) == (
        BOOK64,
        HistoricalExecutionFillOutcome.REJECTED,
        "governed_paper_protective_authority_missing",
    )
    assert refused.nonurgent_children[1].attempt_time_ns == BOOK66  # the first book instant at or after 16:30
    (schedule,) = refused_evidence.schedules
    assert (E.AUTHORITY_UNPROVEN, BOOK64) in [(item.kind, item.time_ns) for item in schedule.events]
    assert [item.unfulfilled.reason for item in schedule.events if item.kind is E.DEADLINE_MISSED] == [
        R.AUTHORITY_UNPROVEN
    ]  # type: ignore[union-attr]


def test_v26_a_v1_stop_due_while_a_child_is_in_flight_waits_for_it_then_keeps_precedence() -> None:
    _, _, _, outcome, _, evidence = scenario("stop")
    ((child, fill),) = children_of(outcome)  # no second nonurgent child: the v1 obligation holds the slot
    assert (child.attempt_time_ns, fill.execution_time_ns) == (BOOK64, BOOK65)
    (obligation,) = outcome.protective_obligations
    (attempt,) = outcome.protective_attempts
    assert (
        attempt.attempt_time_ns == BOOK65 and obligation.created_at_ns < BOOK65
    )  # due at 16:15:01, attempted at the fill
    (schedule,) = evidence.schedules
    assert [item.unfulfilled.reason for item in schedule.events if item.kind is E.DEADLINE_MISSED] == [R.V1_PRECEDENCE]  # type: ignore[union-attr]
    assert schedule.status is GovernedPaperProtectiveScheduleStatus.DISCHARGED  # the v1 close to zero discharges it


def test_v27_a_proven_integrity_flatten_proceeds_during_an_active_impact_pause() -> None:
    world, ctx = scenario("impact")[0], base_context()
    proven = plt.proof(at=BOOK65 + MINUTE, genesis=plt.GENESIS)
    outcome, _, evidence = run(world, ctx, crisis_at(world, 1), proofs=(proven,))
    assert [item.attempt_time_ns for item in outcome.nonurgent_children] == [BOOK64]  # none after the halt (IR-5)
    (flatten,) = outcome.protective_children
    assert flatten.attempt_time_ns == BOOK65 + MINUTE  # inside [t_f, t_f + 300 s): the pause never blocks it
    (schedule,) = evidence.schedules
    assert [item.trigger_kind.value for item in schedule.obligations] == ["SS3_CLOSE", "KS4_FLATTEN"]
    assert schedule.status is GovernedPaperProtectiveScheduleStatus.DISCHARGED


def test_v33_v34_a_long_closes_by_selling_against_the_bids_and_no_child_ever_crosses_zero() -> None:
    _, _, _, outcome, _, evidence = scenario("long")
    children = [item for item, _ in children_of(outcome)]
    assert all(
        (item.side, item.action) == (HistoricalExecutionSide.SELL, HistoricalExecutionIntentAction.CLOSE_LONG)
        for item in children
    )
    assert [item.requested_quantity for item in children] == [d("0.023333333333333333"), d("0.976666666666666667")]
    for scenario_name in ("positive", "long", "real_time", "impact", "dec1", "stop"):
        found = scenario(scenario_name)[3]
        paced = {item.child_id for item in found.nonurgent_children}
        fills = {item.fill_digest: item for item in found.fills}
        for transition in found.position_transitions:
            prior, post = Fraction(transition.prior_quantity), Fraction(transition.post_quantity)
            assert prior * post >= 0, scenario_name  # never a reversal through zero
            if fills[transition.fill_digest].intent_id in paced:  # a nonurgent child only ever reduces or closes
                assert transition.transition_kind.value in ("REDUCE", "CLOSE") and abs(post) < abs(prior)
    assert evidence.schedules[0].status is GovernedPaperProtectiveScheduleStatus.DISCHARGED


def test_v03_a_repeated_trigger_of_an_open_kind_opens_and_appends_nothing() -> None:
    _, _, readings, outcome, _, evidence = scenario("repeat")
    assert len(outcome.schedule.nonurgent_triggers) == 2  # both readings are proven triggers
    (schedule,) = evidence.schedules
    assert [item.trigger_kind.value for item in schedule.obligations] == ["SS3_CLOSE"]
    assert [item.kind for item in schedule.events].count(E.MERGED) == 0
    assert [item.requested_quantity for item in outcome.nonurgent_children] == [
        item.requested_quantity for item in scenario("positive")[3].nonurgent_children
    ]


def test_v02_v19_a_joining_ks3_advances_nothing_later_binds_a_ADV_from_the_anchor_and_shares_f() -> None:
    world, ctx = baseline(), base_context()
    proof = "f" * 64
    declared = (
        HistoricalExecutionNonurgentTrigger(D1, SS3, crisis_at(world, 1)[0].reading_digest),
        HistoricalExecutionNonurgentTrigger(D1 + 5 * MINUTE, KS3, proof),
    )
    outcome, ladder, evidence = run(world, ctx, crisis_at(world, 1), declared=declared)
    # the declared KS-3 is not this re-run's proven trigger: the ledger is unconverged, reconstructs nothing, and is
    # never sealable; the engine semantics are checked here against the exact methods directly
    assert evidence.nonurgent_triggers_converged is False and evidence.schedules[0].nonurgent_children == ()  # type: ignore[attr-defined]
    first, second = outcome.nonurgent_children[:2]
    assert (first.attempt_time_ns, first.participation_allowance) == (BOOK64, None)  # SS-3 alone until 16:05:10
    # 16:15:31: KS-3 joined at 16:05:10 (its 16:35:10 deadline is later: D_eff stays 16:15:10): A_ADV accrues from the
    # anchor D1, never from the join, against the same F (the first child's fill)
    elapsed = BOOK65 - D1
    allowance = Fraction(1, 100) * 4800 * Fraction(elapsed, DAY) - Fraction(first.requested_quantity)
    assert (second.attempt_time_ns, second.anchor_time_ns, Fraction(second.participation_allowance)) == (  # type: ignore[arg-type]
        BOOK65,
        D1,
        allowance,
    )
    assert second.binding_term == "PARTICIPATION" and Fraction(second.requested_quantity) <= allowance
    # the verifier's own derivation at the same coordinate gives the same child
    w, result = world[0], world[1]
    policy = plt.policy_of(result)
    observations = historical_execution_visible_observations(w.dataset, policy=policy, instrument=result.instrument)
    with participation_table():
        bounds = governed_paper_nonurgent_participation_bounds(ctx, instrument=result.instrument)
    independent = governed_paper_nonurgent_derivation(
        bounds=bounds,
        observations=observations,
        policy=policy,
        anchor_ns=D1,
        anchor_quantity=Fraction(1),
        obligations=((D1, SS3), (D1 + 5 * MINUTE, KS3)),
        time_ns=BOOK65,
        closed=Fraction(first.requested_quantity),
        position=Fraction(first.requested_quantity) - 1,
        exposure_increased=False,
        consumed=Fraction(first.requested_quantity),
    )
    assert (str(independent.target), independent.requested) == (
        second.target_quantity,
        Fraction(second.requested_quantity),
    )


def test_v35_v38_replay_is_byte_identical_and_later_evidence_never_rewrites_an_earlier_prefix() -> None:
    world, ctx, readings, outcome, ladder, evidence = scenario("real_time")
    again = verify(world, outcome, ladder, ctx, readings)
    assert again == evidence and again.evidence_digest == evidence.evidence_digest
    # later-known evidence (real-time trades and coverage known after 17:00, a daily backfill known after D1) appended
    trades, coverage = real_time_records()
    late = (*trades, trade("late-rt", ANCHOR + 17 * HOUR + MINUTE, 50, ANCHOR + 18 * HOUR + MINUTE))
    later = context(
        daily_trades=(*window_trades(10), trade("late-day", WINDOW + HOUR, 999, D1 + HOUR)),
        real_time=(late, (*coverage, covered(ANCHOR + 15 * HOUR, ANCHOR + 18 * HOUR, ANCHOR + 18 * HOUR))),
    )
    _, _, extended = run(world, later, readings)
    for before in (D1, BOOK64, BOOK65, BOOK66, BOOK67):
        assert governed_paper_protective_ledger_prefix_digest(extended, before_ns=before) == (
            governed_paper_protective_ledger_prefix_digest(evidence, before_ns=before)
        )
    assert extended.schedules[0].participation == evidence.schedules[0].participation  # type: ignore[attr-defined]


def rehashed(outcome: object, ladder: object, **children: object) -> tuple:
    """A forged outcome whose children are replaced and every digest rehashed (child, ledger, outcome and ladder)."""

    forged = replace(outcome, **children)  # type: ignore[type-var]
    forged = replace(forged, outcome_digest=historical_execution_governed_paper_outcome_digest(forged))
    forged_ladder = replace(ladder, governed_outcome_digest=forged.outcome_digest)  # type: ignore[type-var]
    forged_ladder = replace(forged_ladder, ladder_digest=governed_paper_kill_switch_ladder_digest(forged_ladder))
    return forged, forged_ladder


def resealed_child(child: object, **changes: object):  # noqa: ANN201
    changed = replace(child, **changes)  # type: ignore[type-var]
    payload = econ_module._to_payload(changed)  # noqa: SLF001
    return replace(changed, child_digest=edge_payload_digest(payload, "child_digest"))


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"requested_quantity": d("0.02")}, "nonurgent_child_not_reconstructed:requested_quantity"),
        ({"target_quantity": "1/30"}, "nonurgent_child_not_reconstructed:target_quantity"),
        ({"decision_book_record_digest": "0" * 64}, "nonurgent_child_not_reconstructed:decision_book_record_digest"),
        ({"decision_mid_price": "101"}, "nonurgent_child_not_reconstructed:decision_mid_price"),
        ({"participation_allowance": "1"}, "nonurgent_child_not_reconstructed:participation_allowance"),
        ({"binding_term": "DEPTH"}, "nonurgent_child_not_reconstructed:binding_term"),
        ({"anchor_time_ns": D1 - 1}, "nonurgent_child_not_reconstructed:anchor_time_ns"),
    ],
)
def test_v23_v37_a_rehashed_forged_child_is_refused_by_the_independent_verifier(changes: dict, reason: str) -> None:
    world, ctx, readings, outcome, ladder, _ = scenario("positive")
    children = (resealed_child(outcome.nonurgent_children[0], **changes), *outcome.nonurgent_children[1:])
    forged, forged_ladder = rehashed(outcome, ladder, nonurgent_children=children)
    with pytest.raises(GovernedPaperProtectiveLedgerError, match=reason):
        verify(world, forged, forged_ladder, ctx, readings)


def test_v05_v37_a_missing_child_a_moved_child_or_a_duplicate_sealed_fill_is_refused() -> None:
    world, ctx, readings, outcome, ladder, _ = scenario("positive")
    first, second = outcome.nonurgent_children
    fills = {item.intent_id: item for item in outcome.fills}
    without = tuple(item for item in outcome.fills if item.intent_id != second.child_id)
    for changes, reason in (
        ({"nonurgent_children": (first,), "fills": without}, "nonurgent_child_not_reconstructed:missing"),
        (
            {"nonurgent_children": (resealed_child(first, attempt_time_ns=BOOK64 + 1), second)},
            "nonurgent_child_not_reconstructed",
        ),
        ({"fills": (*outcome.fills, fills[first.child_id])}, "nonurgent_child_outcome_inconsistent"),
    ):
        forged, forged_ladder = rehashed(outcome, ladder, **changes)
        with pytest.raises(GovernedPaperProtectiveLedgerError, match=reason):
            verify(world, forged, forged_ladder, ctx, readings)
    # a context the schedule's declared participation facts do not match, or another archive, is refused
    with pytest.raises(GovernedPaperProtectiveLedgerError, match="schedule_participation_bounds_not_derived"):
        verify(world, outcome, ladder, context(daily_trades=window_trades(10)), readings)
    with pytest.raises(GovernedPaperProtectiveLedgerError, match="schedule_participation_bounds_not_derived"):
        verify(world, outcome, ladder, ctx, readings, table=GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE)
    with pytest.raises(GovernedPaperProtectiveLedgerError, match="outcome_needs_the_schedule_v10_re_run"):
        verify(world, plt.ledger_for(world)[0], ladder, ctx, readings)


def test_v31_a_missed_deadline_stays_open_without_relaxing_a_cap_and_only_a_verified_zero_discharges() -> None:
    _, _, _, outcome, _, evidence = scenario("production")
    (schedule,) = evidence.schedules
    missed = [item for item in schedule.events if item.kind is E.DEADLINE_MISSED]
    assert len(missed) == 1 and missed[0].unfulfilled.remaining_exposure == d(1)  # type: ignore[union-attr]
    discharge = [item for item in schedule.events if item.kind is E.DISCHARGED]
    v1 = [
        item
        for item in outcome.fills
        if item.intent_id in {attempt.attempt_id for attempt in outcome.protective_attempts}
    ]
    assert discharge and discharge[0].time_ns == v1[-1].execution_time_ns  # the v1 MAX_HOLD close, never a deadline
    assert outcome.nonurgent_children == ()  # the deadline relaxed nothing: still no admitted reading


# --- D. rule set v13, the seal v14 lineage and the accepted identities ------------------------------------------------------


def test_rule_set_v13_is_rule_set_v12_with_the_successor_ledger_binding_and_v12_keeps_its_identity() -> None:
    v13 = GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_NONURGENT_RULE_SET
    v12 = GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET
    assert (
        v13["rule_set_id"]
        == GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_NONURGENT_RULE_SET_ID
        == "governed-paper-entry-safety.v13"
    )
    assert v13["checks"] == v12["checks"]
    assert {
        key: value
        for key, value in v13.items()
        if key not in ("rule_set_id", "contract_id", "protective_nonurgent_rule")
    } == {key: value for key, value in v12.items() if key not in ("rule_set_id", "contract_id")}
    rule = v13["protective_nonurgent_rule"]
    assert rule["ledger_rule_digest"] == GOVERNED_PAPER_PROTECTIVE_LEDGER_NONURGENT_RULE_DIGEST  # type: ignore[index]
    assert (
        GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_NONURGENT_RULE_SET_DIGEST
        != GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST
    )
    with pytest.raises(
        GovernedPaperEntrySafetyError, match="protective_nonurgent_rule_set_needs_the_incubation_rule_set"
    ):
        governed_paper_entry_safety_rule_set(protective_nonurgent=True)


def test_v40_schedule_v10_and_outcome_v5_fields_exist_only_on_their_versions_and_legacy_payloads_are_unchanged() -> (
    None
):
    _, _, _, outcome, _, _ = scenario("positive")
    payload = historical_execution_admission_schedule_to_dict(outcome.schedule)
    assert {"nonurgent_triggers", "participation"} <= set(payload)
    legacy = replace(outcome.schedule, schema_version=V9, nonurgent_triggers=(), participation=None)
    assert {"nonurgent_triggers", "participation"}.isdisjoint(historical_execution_admission_schedule_to_dict(legacy))
    for forged in (
        replace(legacy, participation=outcome.schedule.participation),
        replace(legacy, nonurgent_triggers=outcome.schedule.nonurgent_triggers),
    ):
        with pytest.raises(HistoricalExecutionEconomicsError, match="nonurgent_fields_need_schema_v10"):
            canonical_historical_execution_admission_schedule(forged)
    unordered = replace(outcome.schedule, nonurgent_triggers=(outcome.schedule.nonurgent_triggers[0],) * 2)
    with pytest.raises(HistoricalExecutionEconomicsError, match="nonurgent_triggers_not_ordered_unique"):
        canonical_historical_execution_admission_schedule(unordered)
    old = plt.ledger_for(baseline())[0]
    assert old.schema_version == OUTCOME_V4
    assert "nonurgent_children" not in historical_execution_governed_paper_outcome_to_dict(old)
    with pytest.raises(ValueError, match="legacy_schema_carries_an_extension_field:nonurgent_children"):
        historical_execution_governed_paper_outcome_to_dict(replace(old, nonurgent_children=outcome.nonurgent_children))


# BASE 08ca2c4c identities, computed in a detached BASE worktree before any change (the accepted artifacts this
# construction must leave byte-identical): world baseline()'s schedule v6 re-run and its SS-3 ledger (rule v2), the
# accepted rule set v9 and v12 and ledger rule v2 digests, and world G's incubation lineage (seal v13) over days 0-3.
BASE_PINS = {
    "baseline_v6_outcome_digest": "ee8479de63775ed12a6650d587a4e40613921fa7789420453327258c08036e86",
    "baseline_ss3_ledger_evidence_digest": "824907e15150368ca4429edc0c69f33821579ad0e3b9dc6bf981b77028e9b0e1",
    "ledger_rule_v2_digest": "1b6a3ef7e88a241159157635484fe37218bd293e6bc4dd8621568056d9e3040c",
    "rule_set_v12_digest": "145c99e321dd87f5abe4b419d99d126ba49be77581e46262caebc8fe63699be1",
    "rule_set_v9_digest": "f67a63a2d9ac494f74a20700c489369e9a749c1ab82cc58ba0a389efe0622512",
}
BASE_V13_SEAL_DIGESTS = (
    "967ba19266a48f82da167c6f5322bd05e4152c85cd639ab6986e3206b78a6f77",
    "4d903b18c0d4415928334c6f2d4e948e1bc7683e50a0d28b6138b43a0fcb87c3",
    "eb97a2121cae91a8945735a9646d7426b09f6cffc6ff3bf47f73aa4389e31ead",
    "2c6cb12922c7fdb54d4cc8d78737173c76f7f8e972138f9ebce815c440f5c1a5",
)
BASE_V13_SCHEDULE_DIGESTS = (
    "32f59567aba4a83bc0af0b98bb1506260de11247e67dc63c17bcf9936c32722d",
    "1ec0a567d68e8418cd2d2ff4a4487a6f40869c9c78cd482b62ae4e28c1a04496",
    "5ddcbe58645cc03435d0ecfc98b979231f7520b64f711f744884bbb911da6f6a",
    "b629c3eb81e9f5d6e3d3553a530713d189045a147ce1f11dbcd97f9dea0f43c4",
)
BASE_V13_ENTRY_EVIDENCE_DIGESTS = (
    "b0759a0ff6862908176cd899b18811deb9617aad4535141f7b598c245ee5dc1c",
    "0ba20d21a9abb51c3f21ac268e38c3332dbff29657af164d5d4ae1fc5d2f00e8",
    "529490fa3f92f61edc46d4bcf8c06a5d5800f516a58af3b4272757772be0223d",
    "831da83fb61a677263eb2d0be28dbd802e1065689cc593aebc11f23c95376626",
)
BASE_V13_LEDGER_EVIDENCE_DIGESTS = (
    "55468397512713a919cd75f1777b123cce5971e39267018461840c310b696827",
    "2e5f5556339d48f0e35024fa3921a09c21e4130f4da306d252af2a375a4fc993",
    "9cd1178ce121ec9db53277cd4bf518c77ed515e95aac4419af443b01eab0684e",
    "0b8a3c866a091a30ab4c8d101917a3f6fcc96151233d2bcce4bfd362c750a5e7",
)
BASE_V13_LINEAGE_EVIDENCE_DIGEST = "84e26960f9bfee428e35812ef457718eaa5698c6330c03eb2e4e2c919594365a"


def test_v40_every_accepted_engine_ledger_and_rule_set_identity_is_byte_identical_to_base() -> None:
    world = baseline()
    outcome, evidence = plt.ledger_for(world, readings=crisis_at(world, 1))
    assert outcome.outcome_digest == BASE_PINS["baseline_v6_outcome_digest"]
    assert evidence.evidence_digest == BASE_PINS["baseline_ss3_ledger_evidence_digest"]
    assert GOVERNED_PAPER_PROTECTIVE_LEDGER_RULE_DIGEST == BASE_PINS["ledger_rule_v2_digest"]
    assert GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST == BASE_PINS["rule_set_v12_digest"]
    assert GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LEDGER_RULE_SET_DIGEST == BASE_PINS["rule_set_v9_digest"]
    (schedule,) = evidence.schedules
    assert type(schedule).__name__ == "GovernedPaperProtectiveSchedule"  # never the successor class
    assert [item.reason for item in schedule.events if item.kind is E.CAP_UNPROVEN] == [
        "nonurgent_demand_undefined_target_hc_11c_impact_hc_11f_participation_hd_04"
    ]  # the accepted rule v2 refusal reason is unchanged


def test_v40_world_g_v13_seals_schedules_ledger_and_lineage_evidence_are_byte_identical_to_base() -> None:
    days = ilt.incubation_days(4)
    assert tuple(item.seal.seal_digest for item in days) == BASE_V13_SEAL_DIGESTS
    assert tuple(item.seal.schedule_digest for item in days) == BASE_V13_SCHEDULE_DIGESTS
    assert tuple(item.seal.entry_safety_evidence_digest for item in days) == BASE_V13_ENTRY_EVIDENCE_DIGESTS
    assert tuple(item.seal.protective_ledger_evidence_digest for item in days) == BASE_V13_LEDGER_EVIDENCE_DIGESTS
    evidence, verification = ilt.lineage_evidence(days)
    assert (evidence.evidence_digest, verification.intact) == (BASE_V13_LINEAGE_EVIDENCE_DIGEST, True)


# --- the world G seal v14 lineage -----------------------------------------------------------------------------------------------

V14_SEAL = "governed-paper-day-seal.v14"
V14_EVIDENCE = "governed-paper-execution-evidence.v14"
V14_FIELDS = (
    "participation_artifact_digests",
    "participation_capture_digests",
    "participation_capture_counts",
    "participation_bounds_digest",
    "nonurgent_triggers_digest",
    "nonurgent_child_count",
    "pending_nonurgent_child_time_ns",
)


@functools.cache
def world_g_context(day: int) -> GovernedPaperProtectiveNonurgentContext:
    """World G's SYNTHETIC participation context known at E_{day+1}: the window history before G and one real-time
    trade and attestation per sealed day, each known inside its own day (append-only)."""

    genesis = gpe.instant(0)
    daily = qualification(DAILY, instrument=gpe.INS, approved_at_ns=genesis - 40 * DAY)
    live = qualification(REAL_TIME, instrument=daily.instrument, approved_at_ns=genesis - 40 * DAY)
    first = genesis - genesis % DAY - 30 * DAY
    history = tuple(trade(f"g-{k}", first + k * DAY + HOUR, 4800, first + k * DAY + 2 * HOUR) for k in range(30))
    live_trades = tuple(
        trade(f"g-rt-{k}", gpe.instant(k) + HOUR, 5, gpe.instant(k) + HOUR + SECOND) for k in range(day + 1)
    )
    live_coverage = tuple(
        covered(genesis, gpe.instant(k) + HOUR + SECOND, gpe.instant(k) + HOUR + SECOND) for k in range(day + 1)
    )
    policy = build_governed_paper_participation_policy(
        policy_id="world-g-participation", revision="r1", adv_window_days=30
    )
    return GovernedPaperProtectiveNonurgentContext(
        policy=policy,
        approval=build_governed_paper_participation_approval(
            approval_id="world-g-approval",
            policy_digest=policy.policy_digest,
            approval_kind=SYNTHETIC,
            approver_reference="synthetic-approver",
            approved_at_ns=genesis - 40 * DAY,
        ),
        specification=build_governed_paper_instrument_specification(
            specification_id="world-g-spec",
            venue="SYNTHETIC-VENUE",
            instrument=daily.instrument,
            specification_revision="spec-r1",
            quantity_unit="instrument-native-contract",
            native_per_engine_quantity="1",
            conversion_reference="synthetic:identity-conversion",
            approval_kind=SYNTHETIC,
            approver_reference="synthetic-approver",
            approved_at_ns=genesis - 40 * DAY,
        ),
        daily=daily,
        daily_capture=build_governed_paper_participation_capture(
            capture_id="world-g-daily",
            qualification=daily,
            trades=history,
            coverage=(covered(first, first + 30 * DAY, genesis - SECOND),),
        ),
        real_time=live,
        real_time_capture=build_governed_paper_participation_capture(
            capture_id="world-g-real-time", qualification=live, trades=live_trades, coverage=live_coverage
        ),
    )


def nonurgent_day(days: tuple, ctx: object, table: object = TEST_TABLE):  # noqa: ANN201
    cycle_inputs, cycle, seal_inputs = rlt.risk_inputs(days, rlt.risk_context(len(days)))
    protection = replace(seal_inputs.protection, kelly=True, incubation=ilt.EMPTY, protective_nonurgent=ctx)
    with rlt.tables(rmt.TEST_ONLY_TABLE), ilt.incubation_table(), participation_table(table):  # type: ignore[arg-type]
        seal = build_governed_paper_day_seal(replace(seal_inputs, protection=protection))
    return gpe.Day(cycle_inputs, cycle, replace(seal_inputs, protection=protection), seal)


@functools.cache
def nonurgent_days(count: int, production: bool = False) -> tuple:
    if count == 0:
        return ()
    days = nonurgent_days(count - 1, production)
    table = GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE if production else TEST_TABLE
    return (*days, nonurgent_day(days, world_g_context(len(days)), table))


def seal_verified(item: object, table: object = TEST_TABLE):  # noqa: ANN201
    with participation_table(table):  # type: ignore[arg-type]
        return ilt.verified(item)


def test_v36_world_g_nonurgent_lineage_seals_v14_binds_its_participation_and_refuses_every_entry() -> None:
    days, legacy = nonurgent_days(4), ilt.incubation_days(4)
    moved = {
        "schema_version",
        "schedule",
        "schedule_digest",
        "entry_safety_rule_set_digest",
        "entry_safety_evidence_digest",
        "protective_ledger_evidence_digest",
        "protective_ledger_prefix_digest_open",
        "protective_ledger_prefix_digest_close",
        "seal_digest",
        "governed_outcome_digest",
        "kelly_evidence_digest",
        "risk_evidence_digest",
        "incubation_evidence_digest",
        "sizing_evidence_digest",
        "kill_switch_ladder_digest",
        "regime_evidence_digest",
        "system_state_evidence_digest",
        "kill_switch_prefix_digest_open",
        "kill_switch_prefix_digest_close",
        "risk_prefix_digest_open",
        "risk_prefix_digest_close",
        "kelly_prefix_digest_open",
        "kelly_prefix_digest_close",
        "incubation_prefix_digest_open",
        "incubation_prefix_digest_close",
        "regime_prefix_digest_open",
        "regime_prefix_digest_close",
        "sealed_history_digest",
        "prefix_digest_open",  # the outcome v5 prefix adds its (empty) nonurgent children
        "prefix_digest_close",
        "prior_seal_digest",  # chains the (successor) seal digest of the day before
        "entry_safety_decisions",  # compared below: identical apart from evidence records rebound to successors
        *V14_FIELDS,
    }
    for day, (item, old) in enumerate(zip(days, legacy, strict=True)):
        seal = item.seal
        assert (seal.schema_version, seal.status, seal.reason_codes) == (V14_SEAL, gpe.SEALED, ())
        assert seal.entry_safety_rule_set_digest == GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_NONURGENT_RULE_SET_DIGEST
        assert seal.schedule.schema_version == V10 and seal.schedule.participation is not None
        assert seal.schedule.nonurgent_triggers == () and seal.nonurgent_child_count == 0  # world G proves no trigger
        assert replace(seal.schedule, schema_version=V9, participation=None) == old.seal.schedule
        assert seal.episodes == old.seal.episodes
        # every entry decision and check outcome is v13's; a check's evidence records rebind only from a moved v13
        # artifact to its successor (the ledger evidence v2, the outcome v5 lineage), never to anything else
        old_moved = {getattr(old.seal, name) for name in moved if isinstance(getattr(old.seal, name, None), str)}
        new_moved = {getattr(seal, name) for name in moved if isinstance(getattr(seal, name, None), str)}
        assert len(seal.entry_safety_decisions) == len(old.seal.entry_safety_decisions)
        for entry, prior in zip(seal.entry_safety_decisions, old.seal.entry_safety_decisions, strict=True):
            assert replace(entry, checks=()) == replace(prior, checks=())
            for check, prior_check in zip(entry.checks, prior.checks, strict=True):
                assert replace(check, evidence_record_digests=()) == replace(prior_check, evidence_record_digests=())
                for record, prior_record in zip(
                    check.evidence_record_digests, prior_check.evidence_record_digests, strict=True
                ):
                    assert record == prior_record or (record in new_moved and prior_record in old_moved), check.check_id
                if check.check_id == "PROTECTIVE-LEDGER":
                    assert check.evidence_record_digests == (seal.protective_ledger_evidence_digest,)
        for name in governed_paper_day_seal_to_dict(old.seal):
            if name not in moved:
                assert getattr(seal, name) == getattr(old.seal, name), name
        assert seal.participation_capture_counts == (30, 1, day + 1, day + 1)
        if day:
            assert seal.prior_seal_digest == days[day - 1].seal.seal_digest
            assert seal.protective_ledger_prefix_digest_open == days[day - 1].seal.protective_ledger_prefix_digest_close
            assert seal.participation_artifact_digests == days[day - 1].seal.participation_artifact_digests
        assert all(not entry.entry_permitted for entry in seal.entry_safety_decisions)
        verification = seal_verified(item)
        assert (verification.intact, verification.reason_codes) == (True, ())
    payload = governed_paper_day_seal_to_dict(days[1].seal)
    assert set(payload) - set(V14_FIELDS) == set(governed_paper_day_seal_to_dict(legacy[1].seal))
    with participation_table():
        evidence, verification = ilt.lineage_evidence(days)
    assert (evidence.schema_version, evidence.status) == (V14_EVIDENCE, GovernedPaperExecutionStatus.READY)
    assert (verification.intact, verification.reason_codes) == (True, ())


def test_v36_a_participation_context_is_append_only_inside_its_day_and_the_lineage_never_switches() -> None:
    days = nonurgent_days(3)
    context2 = world_g_context(2)
    rewritten = replace(
        context2,
        real_time_capture=build_governed_paper_participation_capture(
            capture_id="world-g-real-time",
            qualification=context2.real_time,  # type: ignore[arg-type]
            trades=(
                trade("g-rt-0", gpe.instant(0) + HOUR, 6, gpe.instant(0) + HOUR + SECOND),
                *context2.real_time_capture.trades[1:],
            ),  # type: ignore[union-attr]
            coverage=context2.real_time_capture.coverage,  # type: ignore[union-attr]
        ),
    )
    backdated = replace(
        context2,
        real_time_capture=build_governed_paper_participation_capture(
            capture_id="world-g-real-time",
            qualification=context2.real_time,  # type: ignore[arg-type]
            trades=(
                *world_g_context(1).real_time_capture.trades,
                trade("g-rt-x", gpe.instant(1), 5, gpe.instant(2) - 1),
            ),  # type: ignore[union-attr]
            coverage=world_g_context(1).real_time_capture.coverage,  # type: ignore[union-attr]
        ),
    )
    future = world_g_context(3)
    other_policy = build_governed_paper_participation_policy(policy_id="other", revision="r1", adv_window_days=30)
    swapped = replace(
        context2,
        policy=other_policy,
        approval=build_governed_paper_participation_approval(
            approval_id="world-g-approval",
            policy_digest=other_policy.policy_digest,
            approval_kind=SYNTHETIC,
            approver_reference="synthetic-approver",
            approved_at_ns=context2.approval.approved_at_ns,  # type: ignore[union-attr]
        ),
    )
    for item, changes, reason in (
        (days[2], {"protective_nonurgent": rewritten}, "participation_capture_rewritten"),
        (days[2], {"protective_nonurgent": backdated}, "participation_record_backdated_before_the_day"),
        (days[2], {"protective_nonurgent": future}, "participation_record_known_after_the_seal"),
        (days[2], {"protective_nonurgent": swapped}, "participation_artifacts_changed_inside_the_lineage"),
        (days[2], {"protective_nonurgent": None}, "protective_nonurgent_lineage_switched"),
        (
            ilt.incubation_days(2)[1],
            {"protective_nonurgent": world_g_context(1)},
            "protective_nonurgent_lineage_switched",
        ),
        (days[0], {"incubation": None}, "protective_nonurgent_needs_the_incubation_lineage"),
        (days[1], {"protective_nonurgent": object()}, "protection_inputs_malformed:protective_nonurgent"),
    ):
        with rlt.tables(rmt.TEST_ONLY_TABLE), ilt.incubation_table(), participation_table(), gpe.refused(reason):
            build_governed_paper_day_seal(kst.switched(item, **changes))


def test_v37_a_seal_never_promotes_a_forged_participation_or_nonurgent_fact() -> None:
    item = nonurgent_days(2)[1]
    for changes in (
        {"participation_bounds_digest": "0" * 64},
        {"nonurgent_triggers_digest": "0" * 64},
        {"nonurgent_child_count": 1},
        {"participation_capture_counts": (30, 1, 1, 1)},
        {"participation_artifact_digests": ()},
        {"schedule": replace(item.seal.schedule, participation=None)},
    ):
        assert seal_verified(replace(item, seal=gpe.reseal_seal(item.seal, **changes))).intact is False, changes
    assert seal_verified(item).intact is True
    with pytest.raises(ValueError, match="legacy_schema_carries_an_extension_field:participation_artifact_digests"):
        gpe.reseal_seal(item.seal, schema_version="governed-paper-day-seal.v13")


def test_v41_on_the_production_table_a_v14_lineage_declares_no_participation_and_never_verifies_across_tables() -> None:
    days = nonurgent_days(2, production=True)
    for item in days:
        assert (item.seal.schema_version, item.seal.status) == (V14_SEAL, gpe.SEALED)
        assert item.seal.schedule.participation is None and item.seal.participation_bounds_digest == ""
        assert seal_verified(item, GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE).intact is True
        assert all(not entry.entry_permitted for entry in item.seal.entry_safety_decisions)
    assert seal_verified(days[1], TEST_TABLE).intact is False  # a production seal never re-proves under the test table
