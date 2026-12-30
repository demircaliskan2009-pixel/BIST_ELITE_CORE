"""The declared facts of a schedule v11, derived from authenticated sources (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1).

SYNTHETIC TEST VALUES ONLY. Every world, policy, approval, revocation, capture, qualification, proof, ladder and reading
here is a synthetic fixture that exercises structure. No ``HUMAN_GOVERNANCE`` record built here is a real human decision, no
real source is qualified, and the TEST-ONLY approval tables are installed by this module's own tests alone; the PRODUCTION
tables admit nothing.
"""

from __future__ import annotations

import ast
import contextlib
import functools
from collections.abc import Iterator
from dataclasses import MISSING, dataclass, fields, replace
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

from crypto_core.validation import governed_paper_ctr_qualification as ctr_module
from crypto_core.validation import governed_paper_protective_authority as authority_module
from crypto_core.validation import governed_paper_protective_plan as plan_module
from crypto_core.validation import historical_position_management_policy as policy_module
from crypto_core.validation.governed_paper_ctr_qualification import (
    GOVERNED_PAPER_CTR_REQUIRED_USE,
    GovernedPaperCtrSourceContext,
)
from crypto_core.validation.governed_paper_execution_authority import GovernedPaperApprovalKind
from crypto_core.validation.governed_paper_kill_switch import (
    GOVERNED_PAPER_KILL_SWITCH_RISK_RULE_DIGEST,
    GOVERNED_PAPER_KILL_SWITCH_RISK_RULE_ID,
    GovernedPaperKillSwitchLadder,
    GovernedPaperKillSwitchTransition,
    governed_paper_kill_switch_ladder_digest,
)
from crypto_core.validation.governed_paper_market_volume import GovernedPaperMarketVolumeContext
from crypto_core.validation.governed_paper_protective_authority import (
    GovernedPaperProtectiveAuthority,
    GovernedPaperProtectiveAuthorityApproval,
    GovernedPaperProtectiveAuthorityError,
    GovernedPaperProtectiveAuthorityInputs,
    GovernedPaperProtectiveAuthorityStatus,
    GovernedPaperProtectiveRevocation,
    build_governed_paper_protective_authority,
    build_governed_paper_protective_revocation,
    governed_paper_protective_authority_digest,
)
from crypto_core.validation.governed_paper_protective_ledger import (
    GovernedPaperIntegrityTriggerProof,
    GovernedPaperProtectiveLedgerContext,
    GovernedPaperProtectiveObligationKind,
)
from crypto_core.validation.governed_paper_protective_plan import (
    GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED,
    GovernedPaperProtectiveAuthorityProof,
    GovernedPaperProtectivePlanError,
    GovernedPaperProtectiveSources,
    derive_governed_paper_protective_plan,
)
from crypto_core.validation.governed_paper_system_state import (
    GovernedPaperSystemStateReading,
    governed_paper_system_state_reading_digest,
)
from crypto_core.validation.historical_execution_economics import (
    HistoricalExecutionProtectivePlan,
    historical_execution_economics_digest,
)
from crypto_core.validation.historical_execution_economics_policy import HistoricalExecutionApprovalKind
from crypto_core.validation.historical_ohlc_bar_archive import historical_ohlc_source_declaration_digest
from crypto_core.validation.historical_position_management_policy import (
    POSITION_MANAGEMENT_V3_METHOD_AUTHORITY,
    HistoricalPositionManagementApproval,
    PositionManagementMethodAuthority,
)
from crypto_core.validation.strategy_executable_profiles import profile_parameter_assignment_digest

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import test_governed_paper_ctr_qualification as ctrt
    import test_governed_paper_market_volume as gmvt
    import test_governed_paper_protective_ledger as plt
    import test_historical_execution_protective_lifecycle as lifet
    import test_historical_execution_protective_plan as pt
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_governed_paper_ctr_qualification as ctrt
    from tests.crypto_core.validation import test_governed_paper_market_volume as gmvt
    from tests.crypto_core.validation import test_governed_paper_protective_ledger as plt
    from tests.crypto_core.validation import test_historical_execution_protective_lifecycle as lifet
    from tests.crypto_core.validation import test_historical_execution_protective_plan as pt

F = Fraction
SECOND, MINUTE, HOUR, DAY = pt.SECOND, pt.MINUTE, pt.HOUR, pt.DAY
T0, INS, GENESIS = pt.T0, lifet.INS, plt.GENESIS
Book, Small = pt.Book, pt.Small
KS4, SS4, KS3, SS3, KS2, SS2 = pt.KS4, pt.SS4, pt.KS3, pt.SS3, pt.KS2, pt.SS2
BEFORE, AFTER, UNPROVEN = pt.BEFORE, pt.AFTER, pt.UNPROVEN
OLD = GovernedPaperProtectiveObligationKind  # the kinds an integrity proof names


# --- the synthetic sources -----------------------------------------------------------------------------------------------

ARCHIVE_PROOF = pt.remembered(ctr_module.verify_historical_pit_dataset)


@contextlib.contextmanager
def remembered_proofs() -> Iterator[None]:
    """One proof per archive and economics object (``pt.remembered``): every other object is proven in full."""

    with pt.remembered_proofs(), pytest.MonkeyPatch.context() as patch:
        patch.setattr(ctr_module, "verify_historical_pit_dataset", ARCHIVE_PROOF)
        patch.setattr(plan_module, "verify_historical_execution_economics", pt.ECONOMICS_PROOF)
        yield


@pytest.fixture(autouse=True, scope="module")
def _remembered_proofs() -> Iterator[None]:
    with remembered_proofs():
        yield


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


@dataclass(frozen=True)
class SyntheticGenesis:
    """TEST-ONLY stand-in for a proven genesis: the facts that a DEC-1 authority and its evaluation take from one.

    A genesis starts a lineage of its own, and these short worlds belong to none. Everything after it is the production
    code: the policy and its approval, the window, the authority's approval, its digest and its rebuild. The public ledger
    meets the authority of a real genesis in ``test_governed_paper_protective_lifecycle_lineage``.
    """

    strategy_spec_digest: str
    executable_binding_digest: str
    parameter_assignment_digest: str
    economics_policy_digest: str
    source_manifest_digest: str
    data_requirement_registry_digest: str
    genesis_digest: str = GENESIS
    instrument: str = INS
    genesis_id: str = "synthetic-genesis"
    sleeve_id: str = "synthetic-sleeve"
    genesis_start_ns: int = lifet.ANCHOR


@functools.cache
def genesis_of(unit: Fraction = F(10)) -> SyntheticGenesis:
    """The stand-in that every small world of ``unit`` units replays. They share all of it but their one parameter."""

    replayed = pt.baseline(PLAIN)
    shared = {item.name: getattr(replayed, item.name) for item in fields(SyntheticGenesis) if item.default is MISSING}
    assigned = profile_parameter_assignment_digest(lifet.prof.params(n="1", unit=pt.d(unit)))
    return SyntheticGenesis(**{**shared, "parameter_assignment_digest": assigned})


GENESIS_INPUTS = object()  # the stand-in is proven from nothing
GENESIS_PROOF = authority_module.governed_paper_genesis_authority


def _genesis_proof(genesis: object, inputs: object) -> object:
    if type(genesis) is SyntheticGenesis and inputs is GENESIS_INPUTS:
        return SimpleNamespace(genesis=genesis)
    return GENESIS_PROOF(genesis, inputs)  # type: ignore[arg-type]


@contextlib.contextmanager
def synthetic_genesis() -> Iterator[None]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(authority_module, "governed_paper_genesis_authority", _genesis_proof)
        yield


@contextlib.contextmanager
def synthetic_tables() -> Iterator[None]:
    """The TEST-ONLY approvals together: the CTR source, the volume source, the integrity anchors and the four methods of
    policy v3, and beside them the stand-in genesis."""

    with ctrt.ctr_table(ctrt.TEST_ONLY_TABLE), gmvt.volume_table(gmvt.TEST_ONLY_TABLE):
        with plt.integrity_table(plt.TEST_ONLY_TABLE), approved_methods(), synthetic_genesis():
            yield


@pytest.fixture
def tables() -> Iterator[None]:
    with synthetic_tables():
        yield


def volume_source(**changes: object):  # noqa: ANN201
    arguments: dict[str, object] = {
        "instrument": INS,
        "engine_quantity_semantics_id": pt.economics_policy().quantity_semantics_id,
    }
    return gmvt.qualification(**{**arguments, **changes})


@functools.cache
def volume_context(
    adv: int = 4800, tape: tuple[tuple[int, object], ...] = (), minutes: int = 0, **changes: object
) -> GovernedPaperMarketVolumeContext:
    """Thirty days of ``adv`` before the evaluation's first UTC day, then a complete minute-by-minute tape from the opening
    on: ``tape`` holds ``(minute, quantity)`` trades, ``minutes`` says how many minutes a statement covers."""

    trades, statements = gmvt.month([adv] * 30, lifet.ANCHOR - 30 * DAY)
    for index, (minute, quantity) in enumerate(tape):
        at = T0 + minute * MINUTE
        trades.append(gmvt.Trade(f"tape-{index}", at, gmvt.amount(quantity), at))  # type: ignore[arg-type]
    for minute in range(minutes):
        start = T0 + minute * MINUTE
        statements.append(gmvt.statement(start, start + MINUTE, trades[30:]))
    return gmvt.context(trades, statements, through=lifet.ANCHOR + 40 * DAY, source=volume_source(**changes))


@functools.cache
def ctr_context(
    cancels: int | tuple[int, int] = 5,
    *,
    start: int = -2 * MINUTE,
    end: int = 5 * HOUR,
    gap: tuple[int, int] = (0, 0),
    then: tuple[int, int] | None = None,
    **changes: object,
) -> GovernedPaperCtrSourceContext:
    """One trade and ``cancels`` full cancels every 30 s from ``start`` to ``end`` (offsets): the CTR is ``cancels``, or the
    mean of two that take turns. ``then`` is an offset and the number of cancels from there on.

    Inside ``gap`` nothing is received, and the sequence shows it.
    """

    rows, sequence = [], 0
    turns = cancels if type(cancels) is tuple else (cancels, cancels)
    for index, at in enumerate(range(T0 + start, T0 + end, 30 * SECOND)):
        count = turns[index % 2] if then is None or at - T0 < then[0] else then[1]
        for kind in (*[ctrt.K.ORDER_CANCEL_FULL] * count, ctrt.K.TRADE):
            if not gap[0] <= at - T0 < gap[1]:
                rows.append(ctrt.record(sequence, kind, at))
            sequence += 1
    return ctrt.context(rows, through=T0 + 10 * DAY, **{"instrument": INS, **changes})


ANY = object()
HUMAN = GovernedPaperApprovalKind.HUMAN_GOVERNANCE


def authority_inputs(
    *, unit: Fraction = F(10), methods: object = None, **changes: object
) -> GovernedPaperProtectiveAuthorityInputs:
    """The inputs of the SYNTHETIC DEC-1 authority of the small worlds of ``unit``, valid for 40 days from the genesis.

    ``changes`` replace inputs before the two approvals commit to them; ``methods`` replaces fields of the policy's approval,
    and an ``approval`` given here stands as it is.
    """

    policy, source = pt.management_policy("v3"), lifet.ohlc_source()
    genesis = changes.pop("genesis", genesis_of(unit))
    exact = {
        "approval_reference": "synthetic-pm-adoption",
        "approval_digest": "f" * 64,
        "approval_kind": HistoricalExecutionApprovalKind.HUMAN_GOVERNANCE,
        "approved_policy_digest": policy.policy_digest,
        "approved_rule_set_digest": policy.rule_set_digest,
        "approved_instrument": INS,
        "approved_strategy_spec_digest": genesis.strategy_spec_digest,  # type: ignore[attr-defined]
        "approved_ohlc_source_digest": historical_ohlc_source_declaration_digest(source),
    }
    values: dict[str, object] = {
        "authority_id": "synthetic-protective-authority",
        "correlation_id": "corr-synthetic-protective",
        "genesis_inputs": GENESIS_INPUTS,
        "genesis": genesis,
        "position_management_policy": policy,
        "position_management_approval": HistoricalPositionManagementApproval(**{**exact, **(methods or {})}),  # type: ignore[arg-type,dict-item]
        "ohlc_source": source,
        "valid_from_ns": lifet.ANCHOR,
        "valid_until_ns": lifet.ANCHOR + 40 * DAY,
        "approval": None,
    }
    inputs = GovernedPaperProtectiveAuthorityInputs(**{**values, **changes})  # type: ignore[arg-type]
    if "approval" in changes:
        return inputs
    draft = build_governed_paper_protective_authority(inputs)
    commitments = (draft.authority_id, draft.authority_policy_digest, draft.rule_set_digest)
    approval = GovernedPaperProtectiveAuthorityApproval("synthetic-authority", "a" * 64, HUMAN, *commitments)
    return replace(inputs, approval=approval)


def revocation(
    authority: GovernedPaperProtectiveAuthority, at: int, **changes: object
) -> GovernedPaperProtectiveRevocation:
    """A SYNTHETIC human revocation of ``authority``, effective ``at`` ns after the opening."""

    values: dict[str, object] = {
        "revocation_id": f"synthetic-revocation-{at}",
        "authority_digest": authority.authority_digest,
        "effective_at_ns": T0 + at,
        "approval_reference": "synthetic-revocation",
        "approval_digest": "b" * 64,
        "approval_kind": HUMAN,
    }
    return build_governed_paper_protective_revocation(**{**values, **changes})  # type: ignore[arg-type]


@functools.cache
def authority_of(*revoked: int, start: int | None = None, end: int | None = None, **changes: object):  # noqa: ANN201
    """The proven authority of the small worlds (of 10 units, or of ``unit``) over ``[start, end)``, revoked at each of
    ``revoked`` (all offsets)."""

    window = {name: T0 + at for name, at in (("valid_from_ns", start), ("valid_until_ns", end)) if at is not None}
    inputs = authority_inputs(**window, **changes)
    authority = build_governed_paper_protective_authority(inputs)
    return GovernedPaperProtectiveAuthorityProof(authority, inputs, tuple(revocation(authority, at) for at in revoked))


def sources_of(
    small: Small,
    *,
    authority: object = ANY,
    proofs: tuple[GovernedPaperIntegrityTriggerProof, ...] = (),
    ctr: object = ANY,
    volume: object = ANY,
    **changes: object,
) -> GovernedPaperProtectiveSources:
    arguments: dict[str, object] = {
        "genesis_digest": GENESIS,
        "dataset": pt.small_world(small).dataset,  # type: ignore[attr-defined]
        "economics": pt.baseline(small),
        "economics_policy": pt.economics_policy(),
        "management_policy": pt.management_policy(small.management),
        "ohlc_archive": pt.atr_archive(small.atr),
        "authority": authority_of(unit=small.quantity) if authority is ANY else authority,
        "integrity": GovernedPaperProtectiveLedgerContext(proofs),
        "ctr": ctr_context() if ctr is ANY else ctr,
        "market_volume": volume_context() if volume is ANY else volume,
    }
    return GovernedPaperProtectiveSources(**{**arguments, **changes})  # type: ignore[arg-type]


def ladder_of(
    sources: GovernedPaperProtectiveSources, *transitions: tuple[int, str, int, int], **changes: object
) -> GovernedPaperKillSwitchLadder:
    """A SYNTHETIC ladder of the evaluation with the transitions ``(at, phase, from, to)``."""

    values: dict[str, object] = {
        "schema_version": "governed-paper-kill-switch-ladder.v2",
        "rule_id": GOVERNED_PAPER_KILL_SWITCH_RISK_RULE_ID,
        "rule_digest": GOVERNED_PAPER_KILL_SWITCH_RISK_RULE_DIGEST,
        "instrument": sources.instrument,
        "economics_result_digest": sources.economics.result_digest,
        "economics_policy_digest": sources.policy.policy_digest,
        "dataset_digest": sources.dataset_digest,
        "decision_portfolio_digest": "0" * 64,
        "governed_outcome_digest": "0" * 64,
        "schedule_digest": "0" * 64,
        "start_ns": sources.start_ns,
        "horizon_ns": sources.horizon_ns,
        "triggers": (),
        "readings": (),
        "transitions": tuple(
            GovernedPaperKillSwitchTransition(
                T0 + at, phase, before, after, (f"synthetic-{after}",), (), pt.digest((at, after))
            )
            for at, phase, before, after in transitions
        ),
        "ladder_digest": "",
    }
    seed = GovernedPaperKillSwitchLadder(**{**values, **changes})  # type: ignore[arg-type]
    return replace(seed, ladder_digest=governed_paper_kill_switch_ladder_digest(seed))


def state_reading(at: int, level: int) -> GovernedPaperSystemStateReading:
    """A SYNTHETIC system-state reading of ``level`` at an entry decision ``at`` ns after the opening."""

    seed = GovernedPaperSystemStateReading(0, T0 + at, (), pt.d(0), pt.d(1), level, "synthetic", (), (), "")
    return replace(seed, reading_digest=governed_paper_system_state_reading_digest(seed))


def proof(at: int, kind: GovernedPaperProtectiveObligationKind = OLD.KS4_FLATTEN, **changes: object):  # noqa: ANN201
    return plt.proof(T0 + at, kind, **changes)  # type: ignore[arg-type]


def derive(
    sources: GovernedPaperProtectiveSources,
    *transitions: tuple[int, str, int, int],
    states: tuple[GovernedPaperSystemStateReading, ...] = (),
) -> HistoricalExecutionProtectivePlan:
    return derive_governed_paper_protective_plan(sources, ladder=ladder_of(sources, *transitions), system_states=states)


def triggers(plan: HistoricalExecutionProtectivePlan) -> list[tuple]:
    return [
        (
            item.trigger_kind,
            item.time_ns - T0,
            item.order,
            None if item.held_until_ns is None else item.held_until_ns - T0,
        )
        for item in plan.triggers
    ]


def steps(plan: HistoricalExecutionProtectivePlan) -> list[tuple]:
    return [
        (
            item.time_ns - T0,
            item.order,
            (item.kill_switch_acting, item.system_state_acting),
            (item.kill_switch_after, item.system_state_after),
        )
        for item in plan.state_steps
    ]


PLAIN = Small(deep=True)


# --- A. triggers and risk states -------------------------------------------------------------------------------------------


def test_a_ladder_transition_proves_every_level_it_newly_reaches_at_its_own_coordinate(tables: None) -> None:
    # WC-08, R-03, R-26, CO-6
    sources = sources_of(PLAIN)
    # 0 -> 3 in one step proves KS-3 for good and KS-2 with it: the ladder absorbs KS-3, so neither ever ends
    assert triggers(derive(sources, (MINUTE, "FUNDING", 0, 3))) == [
        (KS3, MINUTE, BEFORE, None),
        (KS2, MINUTE, BEFORE, None),
    ]
    # KS-2 is held until the bound falls below it; the second rise is a proof of its own
    rises = ((0, "DECISION", 0, 2), (0, "FILL", 2, 1), (HOUR, "FILL", 1, 2), (2 * HOUR, "FUNDING", 2, 0))
    plan = derive(sources, *rises)
    assert triggers(plan) == [(KS2, 0, AFTER, 0), (KS2, HOUR, AFTER, 2 * HOUR)]
    assert len({item.proof_digest for item in plan.triggers}) == 2
    # a rise from KS-2 to KS-3 proves only the level it newly reaches
    assert triggers(derive(sources, (0, "DECISION", 0, 2), (HOUR, "DECISION", 2, 3))) == [
        (KS2, 0, AFTER, None),
        (KS3, HOUR, AFTER, None),
    ]
    assert triggers(derive(sources, (0, "DECISION", 0, 1))) == []


def test_a_transition_in_a_phase_the_engine_has_no_coordinate_for_is_refused(tables: None) -> None:
    # R-26, CO-6
    sources = sources_of(PLAIN)
    for phase in ("PROTECTIVE", "UTC_DAY_BOUNDARY", "EVALUATION_END"):
        with pytest.raises(GovernedPaperProtectivePlanError, match="unsupported_coordinate"):
            derive(sources, (0, phase, 0, 3))


def test_a_system_state_reading_proves_its_state_at_its_own_instant_and_no_later_one(tables: None) -> None:
    # T-11, R-03, R-26, CO-3
    sources = sources_of(PLAIN)
    readings = (state_reading(0, 1), state_reading(MINUTE, 2), state_reading(HOUR, 3), state_reading(2 * HOUR, 0))
    plan = derive(sources, states=readings)
    assert triggers(plan) == [(SS2, MINUTE, AFTER, MINUTE), (SS3, HOUR, AFTER, HOUR), (SS2, HOUR, AFTER, HOUR)]
    assert [item.proof_digest for item in plan.triggers] == [
        readings[1].reading_digest,
        readings[2].reading_digest,
        readings[2].reading_digest,
    ]
    # each state acts in its own transition; nothing is proven once that transition has run, and 0 proves nothing
    assert steps(plan) == [(0, AFTER, (0, 1), (0, 0)), (MINUTE, AFTER, (0, 2), (0, 0)), (HOUR, AFTER, (0, 3), (0, 0))]


def test_an_integrity_proof_opens_its_own_kind_and_holds_the_highest_state(tables: None) -> None:
    # T-12, E-24, CO-5
    proofs = (proof(MINUTE), proof(HOUR, OLD.SS4_FLATTEN))
    plan = derive(sources_of(PLAIN, proofs=proofs), (MINUTE, "FILL", 0, 1))
    # its only instant is a timestamp: no order against the fills of its nanosecond is claimed
    assert triggers(plan) == [(KS4, MINUTE, UNPROVEN, MINUTE), (SS4, HOUR, UNPROVEN, HOUR)]
    assert [item.proof_digest for item in plan.triggers] == [item.proof_digest for item in proofs]
    assert steps(plan) == [(MINUTE, AFTER, (4, 0), (4, 0)), (HOUR, UNPROVEN, (4, 4), (4, 4))]


def test_a_state_step_covers_every_phase_of_its_coordinate(tables: None) -> None:
    # T-12, T-15, CO-6
    sources = sources_of(PLAIN)
    plan = derive(
        sources,
        (0, "FUNDING", 0, 1),
        (0, "DECISION", 1, 2),  # a point reading of the DECISION phase ...
        (0, "FILL", 2, 1),  # ... still acts in the transition that follows the fills
        (HOUR, "FUNDING", 1, 0),
        states=(state_reading(0, 1), state_reading(HOUR, 2)),
    )
    assert steps(plan) == [
        (0, BEFORE, (1, 0), (1, 0)),
        (0, AFTER, (2, 1), (1, 0)),
        (HOUR, BEFORE, (0, 0), (0, 0)),
        (HOUR, AFTER, (0, 2), (0, 0)),
    ]


def test_a_missing_ladder_leaves_the_integrity_proofs_alone(tables: None) -> None:
    # E-24
    sources = sources_of(PLAIN, proofs=(proof(MINUTE),))
    plan = derive_governed_paper_protective_plan(sources, ladder=None, system_states=())
    assert triggers(plan) == [(KS4, MINUTE, UNPROVEN, MINUTE)]
    assert plan.liquidity_windows == () and plan.request_bounds == ()  # no producer, and no nonurgent child to bound


# --- B. the frozen ADV --------------------------------------------------------------------------------------------------------


def test_the_adv_steps_are_the_readings_an_anchor_freezes(tables: None) -> None:
    # R-14, R-15
    sources = sources_of(PLAIN)
    advs = derive(sources).reference_advs
    # the last of the thirty days is proven one minute into the evaluation's first day
    assert [(item.from_ns - lifet.ANCHOR, item.adv) for item in advs] == [(0, None), (MINUTE + 1, "4800")]
    assert all(item.reading_digest == sources.adv(item.from_ns).reading_digest for item in advs)
    assert sources.adv(T0).adv == "4800"
    assert [item.adv for item in derive(sources_of(PLAIN, volume=None)).reference_advs] == [None]


# --- C. the strict request bound -----------------------------------------------------------------------------------------------


def bounds(plan: HistoricalExecutionProtectivePlan) -> dict[tuple[int, str], tuple]:
    """``(instant offset, side) -> [(passes_below, fails_from), ...]`` over every book named there."""

    found: dict[tuple[int, str], tuple] = {}
    for item in plan.request_bounds:
        pair = tuple(None if text is None else F(text) for text in (item.passes_below, item.fails_from))
        found[(item.time_ns - T0, item.side.value)] = (*found.get((item.time_ns - T0, item.side.value), ()), pair)
    return found


@pytest.mark.parametrize(("cancels", "alpha"), [(5, F(1)), (6, F(5, 6)), (10, F(1, 2))])
def test_the_bound_is_two_percent_of_the_ctr_adjusted_depth_within_5_bps(
    tables: None, cancels: int, alpha: Fraction
) -> None:
    # 13.8; WC-58, E-10, E-11
    small = Small(deep=True, books=(Book(MINUTE, F(2, 5), inner=F(1, 10)),))
    plan = derive(sources_of(small, ctr=ctr_context(cancels)), (MINUTE, "FUNDING", 0, 2))
    limit = F(2, 100) * alpha * F(1, 2)  # the best level and the inner one: 0.5 in all
    assert bounds(plan) == {(MINUTE, "BUY"): ((limit, limit),), (MINUTE, "SELL"): ((limit, limit),)}


def test_a_depth_that_may_be_larger_proves_what_passes_and_never_what_fails(tables: None) -> None:
    # R-17, E-10
    small = Small(deep=True, books=(Book(MINUTE, F(2, 5), covered=False),))
    found = bounds(derive(sources_of(small), (MINUTE, "FUNDING", 0, 2)))
    seen = F(2, 5) + 49 * pt.UNIT  # fifty levels, all inside the band
    assert found[(MINUTE, "SELL")] == ((F(2, 100) * seen, None),)


def test_without_a_ctr_only_the_unadjusted_share_proves_a_refusal(tables: None) -> None:
    # WC-45, WC-73, E-10, E-11
    small = Small(deep=True, books=(Book(MINUTE, F(10)), Book(10 * MINUTE, F(10)), Book(20 * MINUTE, F(10))))
    broken = ctr_context(gap=(8 * MINUTE, 9 * MINUTE + 30 * SECOND))
    found = bounds(derive(sources_of(small, ctr=broken), (MINUTE, "FUNDING", 0, 2)))
    assert found == {
        (MINUTE, "BUY"): ((F(1, 5), F(1, 5)),),
        (MINUTE, "SELL"): ((F(1, 5), F(1, 5)),),
        (10 * MINUTE, "BUY"): ((None, F(1, 5)),),  # the sequence gap leaves the CTR unproven for one window
        (10 * MINUTE, "SELL"): ((None, F(1, 5)),),
        (20 * MINUTE, "BUY"): ((F(1, 5), F(1, 5)),),
        (20 * MINUTE, "SELL"): ((F(1, 5), F(1, 5)),),
    }
    # with no source at all nothing is ever proven to pass, so no child exists and no bound is declared
    assert derive(sources_of(small, ctr=None), (MINUTE, "FUNDING", 0, 2)).request_bounds == ()


def test_a_stale_or_uncovering_book_proves_no_bound_and_a_wide_spread_proves_that_nothing_passes(tables: None) -> None:
    # E-08, E-10
    small = Small(
        deep=True,
        books=(
            Book(MINUTE, F(10)),
            Book(2 * MINUTE, F(10), age=10 * SECOND),
            Book(3 * MINUTE, F(10), age=10 * SECOND + 1),
            Book(4 * MINUTE, F(10), half_spread=F(6, 100)),  # its best levels lie outside 5 bps of the mid
        ),
    )
    found = bounds(derive(sources_of(small), (MINUTE, "FUNDING", 0, 2)))
    share = F(1, 5)
    assert found[(2 * MINUTE, "SELL")] == ((share, share),)  # ten seconds old is not older than ten seconds
    assert (3 * MINUTE, "SELL") not in found
    assert found[(4 * MINUTE, "SELL")] == ((F(0), F(0)),)


def test_a_bound_exists_exactly_where_a_nonurgent_child_can_be_derived_or_executed(tables: None) -> None:
    # E-07
    unusable = Book(5 * MINUTE, F(10), half_spread=F(3, 10))  # 60 bps: the fill model refuses its spread
    small = Small(deep=True, books=(Book(-MINUTE, F(10)), Book(2 * MINUTE, F(10)), unusable))
    late = authority_of(start=2 * MINUTE + 5 * SECOND)
    # the first trigger is not a book's instant: the book it is decided on is 4 s old there
    plan = derive(sources_of(small, authority=late), (2 * MINUTE + 3 * SECOND, "DECISION", 0, 2))
    assert sorted(bounds(plan)) == [
        (instant, side)
        for instant in (
            2 * MINUTE + 3 * SECOND,  # the trigger
            2 * MINUTE + 5 * SECOND,  # the DEC-1 authority starts
            5 * MINUTE,  # the visible book; its retry 30 s later would read a tip older than 10 s
        )
        for side in ("BUY", "SELL")
    ]
    assert derive(sources_of(small)).request_bounds == ()  # no nonurgent trigger: nothing to bound


def test_the_retry_after_an_unusable_book_has_a_bound_where_a_fresh_book_is_visible(tables: None) -> None:
    # E-07, E-18
    unusable = Book(5 * MINUTE, F(10), half_spread=F(3, 10))
    later = Book(5 * MINUTE + 28 * SECOND, F(10))
    small = Small(deep=True, books=(Book(2 * MINUTE, F(10)), unusable, later))
    plan = derive(sources_of(small), (2 * MINUTE, "FUNDING", 0, 2))
    retry = 5 * MINUTE + 30 * SECOND
    record = next(item for item in plan.request_bounds if item.time_ns == T0 + retry).book_record_digest
    known = sources_of(small).decision_book(T0 + retry)
    assert known is not None and known.record_digest == record and known.visible_ns == T0 + later.at


# --- D. threatened sources ----------------------------------------------------------------------------------------------------


def test_a_source_an_integrity_proof_threatens_proves_nothing_from_its_nanosecond_on(tables: None) -> None:
    # WC-46, R-15, E-08
    small = Small(deep=True, books=tuple(Book(minute * MINUTE, F(10)) for minute in range(1, 6)))
    free = sources_of(small)
    at, rise = 3 * MINUTE, (MINUTE, "FUNDING", 0, 2)
    instants = {instant for instant, _ in bounds(derive(free, rise))}
    assert instants == {minute * MINUTE for minute in range(1, 6)}
    other = derive(sources_of(small, proofs=(proof(at),)), rise)  # a complete scope that names none of the sources
    assert other.request_bounds == derive(free, rise).request_bounds
    assert other.reference_advs == derive(free, rise).reference_advs

    for scope in (
        {"scope": (free.book_source_digest,)},
        {"complete": False},  # an unknown threat scope threatens every source
    ):
        plan = derive(sources_of(small, proofs=(proof(at, **scope),)), rise)  # type: ignore[arg-type]
        assert {instant for instant, _ in bounds(plan)} == {MINUTE, 2 * MINUTE}
    ctr = derive(sources_of(small, proofs=(proof(at, scope=(free.ctr_digests[1],)),)), rise)
    assert [bounds(ctr)[(minute * MINUTE, "SELL")][0][0] for minute in range(1, 6)] == [
        F(1, 5),
        F(1, 5),
        None,
        None,
        None,
    ]
    volume = sources_of(small, proofs=(proof(at, scope=tuple(sorted(free.volume_digests))),))
    assert [(item.from_ns - T0, item.adv) for item in derive(volume).reference_advs][-2:] == [
        (lifet.ANCHOR + MINUTE + 1 - T0, "4800"),
        (at, None),
    ]
    assert volume.adv(T0 + at - 1).adv == "4800" and volume.adv(T0 + at).reason == (
        GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED
    )
    # one reading stands for every later anchor, as the plan's one entry says
    assert volume.adv(T0 + at) == volume.adv(T0 + 2 * HOUR)
    assert volume.market_volume(T0, T0 + at).reason == GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED


# --- E. the DEC-1 authority ----------------------------------------------------------------------------------------------------


def test_the_proven_window_ends_at_the_expiry_or_the_earliest_revocation(tables: None) -> None:
    # WC-22, R-17, E-23, EX-18
    end = lifet.ANCHOR + 40 * DAY - T0
    for given, expected in (
        (authority_of(), (lifet.ANCHOR - T0, end)),
        (authority_of(start=MINUTE, end=HOUR), (MINUTE, HOUR)),
        (authority_of(HOUR), (lifet.ANCHOR - T0, HOUR)),
        (authority_of(HOUR, 2 * HOUR), (lifet.ANCHOR - T0, HOUR)),  # a later one takes nothing back
        (authority_of(end), (lifet.ANCHOR - T0, end)),
        (authority_of(MINUTE + 1, start=MINUTE), (MINUTE, MINUTE + 1)),
        (authority_of(MINUTE, start=MINUTE), None),  # revoked as it would start
        (authority_of(0, start=MINUTE), None),
    ):
        window = given.window
        assert (None if window is None else (window.window_start_ns - T0, window.window_end_ns - T0)) == expected
        sources = sources_of(PLAIN, authority=given)
        assert sources.protective_windows == (() if window is None else (window,))
        assert window is None or window.authority_digest == given.authority.authority_digest
        assert sources.protective_authority_digest == given.authority.authority_digest
        assert sources.protective_revocation_digests == tuple(item.revocation_digest for item in given.revocations)
        assert given.revoked_from_ns == (given.revocations[0].effective_at_ns if given.revocations else None)
    none = sources_of(PLAIN, authority=None)
    assert (none.protective_windows, none.protective_authority_digest, none.protective_revocation_digests) == (
        (),
        None,
        (),
    )


def test_an_authority_no_human_approved_is_authentic_and_authorizes_nothing(tables: None) -> None:
    # R-32, E-23, E-40, EX-18
    waiting = GovernedPaperProtectiveAuthorityStatus.NEEDS_GOVERNANCE_APPROVAL
    cases = {
        "no approval": {"approval": None},
        "a policy approval of another kind": {
            "methods": {"approval_kind": HistoricalExecutionApprovalKind.TEST_ONLY_SYNTHETIC}
        },
        "an approval of another StrategySpec": {"methods": {"approved_strategy_spec_digest": "0" * 64}},
        "no policy approval": {"position_management_approval": None},
    }
    for changes in cases.values():
        inputs = authority_inputs(**changes)  # type: ignore[arg-type]
        authority = build_governed_paper_protective_authority(inputs)
        given = GovernedPaperProtectiveAuthorityProof(authority, inputs)
        assert (authority.status, given.context, given.window) == (waiting, None, None)
        assert sources_of(PLAIN, authority=given).protective_windows == ()
    blocked = authority_inputs(valid_from_ns=lifet.ANCHOR - 1)  # before its own genesis
    authority = build_governed_paper_protective_authority(blocked)
    assert authority.status is GovernedPaperProtectiveAuthorityStatus.BLOCKED
    assert GovernedPaperProtectiveAuthorityProof(authority, blocked).window is None


def test_a_forged_authority_is_never_proven(tables: None) -> None:
    # T-22, R-29, E-23, VV-4
    inputs = authority_inputs()
    authority = build_governed_paper_protective_authority(inputs)
    longer = replace(authority, valid_until_ns=authority.valid_until_ns + DAY)
    resealed = replace(longer, authority_digest=governed_paper_protective_authority_digest(longer))
    assert resealed.authority_digest != authority.authority_digest  # it recomputes, and is no rebuild of its inputs
    others = authority_inputs(valid_until_ns=authority.valid_until_ns + DAY)
    unapproved = replace(others, approval=inputs.approval)
    for wrong, given in (
        (replace(authority, authority_digest="f" * 64), inputs),
        (longer, inputs),
        (resealed, inputs),
        (resealed, unapproved),  # the approval is of another window, so this one is not AUTHORIZED
        (authority, others),
        (authority, replace(inputs, position_management_policy=pt.management_policy("v2"))),
        (authority, replace(inputs, genesis=replace(inputs.genesis, genesis_digest="d" * 64))),
        (authority, replace(inputs, genesis_inputs=object())),  # a genesis nothing proves
        (authority, None),
        (None, inputs),
        (authority_module.governed_paper_protective_authority_to_dict(authority), inputs),
    ):
        with pytest.raises(GovernedPaperProtectiveAuthorityError, match="protective_authority_not_authentic"):
            GovernedPaperProtectiveAuthorityProof(wrong, given)  # type: ignore[arg-type]
    given = GovernedPaperProtectiveAuthorityProof(authority, inputs)
    for name in ("window", "context", "authority"):
        with pytest.raises(AttributeError):
            setattr(given, name, None)
    with pytest.raises(TypeError):  # no caller states its own window
        GovernedPaperProtectiveAuthorityProof(authority, inputs, (), given.window)  # type: ignore[call-arg]
    with pytest.raises(TypeError, match="authority_proofs_are_final"):
        type("Lenient", (GovernedPaperProtectiveAuthorityProof,), {})


def test_a_revocation_that_is_not_an_ordered_human_one_of_this_authority_proves_nothing(tables: None) -> None:
    # T-22, R-29, E-23, EX-18
    inputs = authority_inputs()
    authority = build_governed_paper_protective_authority(inputs)
    first, second = revocation(authority, HOUR), revocation(authority, 2 * HOUR)
    moved = replace(first, effective_at_ns=T0 + 3 * HOUR)
    for given, reason in (
        ([first], "protective_revocations_malformed"),
        (None, "protective_revocations_malformed"),
        ((None,), "protective_revocation_not_authentic"),
        ((moved,), "protective_revocation_not_authentic"),
        ((revocation(authority, HOUR, authority_digest="c" * 64),), "protective_revocation_foreign"),
        (
            (revocation(authority, HOUR, approval_kind=GovernedPaperApprovalKind.TEST_ONLY_SYNTHETIC),),
            "protective_revocation_not_human_governance",
        ),
        ((second, first), "protective_revocations_not_ordered"),
        ((first, first), "protective_revocations_not_ordered"),
    ):
        with pytest.raises(GovernedPaperProtectivePlanError, match=reason):
            GovernedPaperProtectiveAuthorityProof(authority, inputs, given)  # type: ignore[arg-type]


def test_the_sources_take_only_a_proven_authority_of_the_very_evaluation(tables: None) -> None:
    # T-22, R-29, E-23, VV-3
    proven = authority_of()
    stated = SimpleNamespace(authority=proven.authority, revocations=(), window=proven.window)
    for wrong in (proven.authority, proven.window, (proven.window,), stated, "a" * 64):
        with pytest.raises(GovernedPaperProtectivePlanError, match="protective_authority_not_proven"):
            sources_of(PLAIN, authority=wrong)
    genesis = proven.inputs.genesis
    replayed = ("strategy_spec", "executable_binding", "parameter_assignment", "economics_policy", "source_manifest")
    foreign: list[dict[str, object]] = [
        {"genesis": replace(genesis, genesis_digest="d" * 64)},
        *({"genesis": replace(genesis, **{f"{name}_digest": "0" * 64})} for name in replayed),
        {"genesis": replace(genesis, data_requirement_registry_digest="0" * 64)},
        {"genesis": replace(genesis, genesis_start_ns=lifet.ANCHOR - DAY)},  # the same strategy, started a day earlier
        {"genesis": replace(genesis, instrument="ETH-USDT-PERP")},
        {"unit": F(11)},  # the lineage of another parameter
        {"ohlc_source": replace(lifet.ohlc_source(), source_id="another-source")},
        {"position_management_policy": pt.management_policy("v2")},
    ]
    for changes in foreign:
        inputs = authority_inputs(**changes)
        authority = build_governed_paper_protective_authority(inputs)
        other = GovernedPaperProtectiveAuthorityProof(authority, inputs)  # authentic, and not of this evaluation
        with pytest.raises(GovernedPaperProtectivePlanError, match="protective_authority_not_of_the_evaluation"):
            sources_of(PLAIN, authority=other)


def test_the_decisions_and_the_unit_are_those_of_the_run_the_economics_replay(tables: None) -> None:
    # R-29, E-35, VV-3
    small = Small(quantity=F(40), hours=9, rates=(lifet.NEUTRAL,))
    sources, run = sources_of(small, authority=None), pt.small_world(small).run  # type: ignore[attr-defined]
    assert sources.decisions == run.decisions
    assert [item.resulting_direction for item in sources.decisions] == ["LONG", "FLAT"]
    assert sources.unit_quantity == 40


def test_no_resealed_economics_lends_an_evaluation_the_authority_of_another(tables: None) -> None:
    # T-22, R-29, E-23, E-35, VV-3, VV-4
    """The economics says which lineage an evaluation replays and which series it reads. Its digest recomputes over any
    claim, so only its rebuild counts."""

    replayed = pt.baseline(PLAIN)
    stranger = authority_of(genesis=replace(genesis_of(), strategy_spec_digest="0" * 64))
    with pytest.raises(GovernedPaperProtectivePlanError, match="protective_authority_not_of_the_evaluation"):
        sources_of(PLAIN, authority=stranger)
    for claim in (
        {"strategy_spec_digest": "0" * 64},  # the stranger's own
        {"parameter_assignment_digest": "0" * 64},
        {"executable_binding_digest": "0" * 64},
        {"evaluation_start_ns": replayed.evaluation_start_ns + 1},
        {"evaluation_end_ns": replayed.evaluation_end_ns + 1},
        {"order_book_series_id": "mark"},
        {"run_digest": "0" * 64},
    ):
        seed = replace(replayed, **claim)
        resealed = replace(seed, result_digest=historical_execution_economics_digest(seed))
        assert historical_execution_economics_digest(resealed) == resealed.result_digest != replayed.result_digest
        for authority in (stranger, authority_of(), None):
            with pytest.raises(GovernedPaperProtectivePlanError, match="economics_not_authentic"):
                sources_of(PLAIN, authority=authority, economics=resealed)
    world = pt.small_world(PLAIN)
    waiting = (
        lifet.build_historical_execution_economics(  # authentic, but no human approved its policy: it has no result
            world.run,  # type: ignore[attr-defined]
            expected_run_digest=world.run.run_digest,  # type: ignore[attr-defined]
            economics_policy=pt.economics_policy(),
            expected_economics_policy_digest=pt.economics_policy().policy_digest,
            economics_approval=None,
            result_id="result-plan",
            correlation_id="corr-1",
            position_management=lifet.pm_inputs(
                world, policy=pt.management_policy("v3"), archive=pt.atr_archive(PLAIN.atr)
            ),
        )
    )
    with pytest.raises(GovernedPaperProtectivePlanError, match="economics_not_computed"):
        sources_of(PLAIN, economics=waiting)


def test_nothing_proven_can_be_assigned_again(tables: None) -> None:
    # T-22, R-29, VV-4
    sources = sources_of(PLAIN, authority=None)
    assert not any(type(value) in (list, dict, set) for value in vars(sources).values())  # nor changed in place
    window = authority_of().window
    for name, value in (("protective_windows", (window,)), ("protective_authority_digest", "a" * 64), ("books", ())):
        with pytest.raises(AttributeError, match="sources_are_immutable"):
            setattr(sources, name, value)
    assert (sources.protective_windows, sources.protective_authority_digest) == ((), None)


# --- F. authentic inputs only -------------------------------------------------------------------------------------------------


def test_production_qualifies_no_source_and_admits_no_proof() -> None:
    # T-25, T-28, R-32, E-40
    small = Small(deep=True, books=(Book(MINUTE, F(10)),))
    with synthetic_tables():
        integrity, ctr, volume, approved = (proof(MINUTE),), ctr_context(), volume_context(), authority_inputs()
        authority = build_governed_paper_protective_authority(approved)
    assert authority.status is GovernedPaperProtectiveAuthorityStatus.AUTHORIZED  # under the TEST-ONLY table alone
    with synthetic_genesis():  # with every approval in place, no human has approved the four methods of policy v3
        with pytest.raises(GovernedPaperProtectiveAuthorityError, match="protective_authority_not_authentic"):
            GovernedPaperProtectiveAuthorityProof(authority, approved)
        waiting = build_governed_paper_protective_authority(approved)
        assert waiting.status is GovernedPaperProtectiveAuthorityStatus.NEEDS_GOVERNANCE_APPROVAL
        unauthorized = GovernedPaperProtectiveAuthorityProof(waiting, approved)
    sources = sources_of(small, authority=unauthorized, ctr=ctr, volume=volume)
    assert sources.protective_windows == ()
    plan = derive(sources, (MINUTE, "FUNDING", 0, 3))
    assert plan.request_bounds == () and {item.adv for item in plan.reference_advs} == {None}
    with pytest.raises(GovernedPaperProtectivePlanError, match="integrity_context_not_authentic"):
        sources_of(small, authority=None, proofs=integrity, ctr=ctr, volume=volume)


def test_a_foreign_or_forged_input_builds_no_sources(tables: None) -> None:
    # T-22, R-29
    other = Small(deep=True, books=(Book(MINUTE, F(10)),))
    result = pt.baseline(PLAIN)
    foreign_use = ctr_context(permitted_uses=("another_use",))
    assert not sources_of(PLAIN, ctr=foreign_use).ctr_reading(T0).available  # a licence for another use reads nothing
    assert GOVERNED_PAPER_CTR_REQUIRED_USE not in foreign_use.qualification.permitted_uses
    cases: list[tuple[dict[str, object], str]] = [
        ({"genesis_digest": "x"}, "genesis_digest_malformed"),
        ({"economics": replace(result, order_book_series_id="mark")}, "economics_not_authentic"),
        ({"economics": None}, "economics_not_authentic"),
        ({"dataset": pt.small_world(other).dataset}, "archive_not_of_the_economics"),  # type: ignore[attr-defined]
        ({"economics_policy": lifet.economics_policy()}, "economics_policy_not_authentic"),
        ({"management_policy": pt.management_policy("v2")}, "position_management_policy_not_authentic"),
        ({"ohlc_archive": pt.atr_archive(F(1))}, "ohlc_archive_not_authentic"),
        ({"integrity": None}, "integrity_context_not_authentic"),
        ({"ctr": ctr_context(instrument="ETH-USDT-PERP")}, "archive_or_ctr_source_not_authentic"),
        ({"market_volume": gmvt.context(*gmvt.month(gmvt.VOLUMES))}, "market_volume_source_not_authentic"),
    ]
    for changes, reason in cases:
        with pytest.raises(GovernedPaperProtectivePlanError, match=reason):
            sources_of(PLAIN, **changes)
    # a policy v2 world has no unified method to plan for
    with pytest.raises(GovernedPaperProtectivePlanError, match="no_unified_protective_method"):
        sources_of(Small(deep=True, management="v2"))
    with pytest.raises(TypeError, match="sources_are_final"):

        class Lenient(GovernedPaperProtectiveSources):
            pass


def test_a_foreign_or_forged_ladder_or_reading_plans_nothing(tables: None) -> None:
    # WC-23, T-22, R-29, E-24
    sources = sources_of(PLAIN)
    ladder, reading = ladder_of(sources, (0, "FUNDING", 0, 3)), state_reading(0, 3)
    cases = [
        (replace(ladder, transitions=()), (), "ladder_not_authentic"),
        (ladder_of(sources, dataset_digest="1" * 64), (), "ladder_not_of_the_evaluation"),
        (ladder_of(sources, horizon_ns=sources.horizon_ns + 1), (), "ladder_not_of_the_evaluation"),
        (ladder, (replace(reading, state_lower_bound=1),), "system_state_reading_not_authentic"),
        (ladder, (state_reading(HOUR, 1), state_reading(0, 1)), "system_state_readings_not_of_the_evaluation"),
        (ladder, (state_reading(10 * DAY, 1),), "system_state_readings_not_of_the_evaluation"),
    ]
    for given, states, reason in cases:
        with pytest.raises(GovernedPaperProtectivePlanError, match=reason):
            derive_governed_paper_protective_plan(sources, ladder=given, system_states=states)


# --- G. the engine reads it ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("side", pt.SIDES)
def test_the_engine_sends_the_child_a_derived_plan_admits(tables: None, side: str) -> None:
    # E-07, E-10, E-38
    """KS-2 on 10 units: 5 are due at once, and the depth of 100 admits strictly less than 2 at the decision and at the
    fill."""

    books = (Book(MINUTE, F(100)), Book(2 * MINUTE, F(100)), Book(3 * MINUTE, F(100)))
    small = Small(side=side, deep=True, books=books)
    plan = derive(sources_of(small), (MINUTE, "FUNDING", 0, 2))
    sent = pt.children(pt.governed(small, plan))
    below = F(2) - pt.UNIT
    assert [(item[0], item[1], item[2], item[3], item[5]) for item in sent][:2] == [
        (KS2, MINUTE, below, pt.FILLED, 2 * MINUTE),
        (KS2, 2 * MINUTE, below, pt.FILLED, 3 * MINUTE),
    ]


def test_the_module_is_exact_and_reads_no_clock_file_or_network() -> None:
    # T-23, R-30
    tree = ast.parse(Path(plan_module.__file__).read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not names & {"float", "open", "print", "input", "eval", "exec", "round"}
    imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names} | {
        node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
    }
    assert {name for name in imported if not str(name).startswith("crypto_core.validation.")} == {
        "__future__",
        "bisect",
        "collections.abc",
        "dataclasses",
        "fractions",
    }
    assert not any(isinstance(node, ast.Constant) and type(node.value) is float for node in ast.walk(tree))
