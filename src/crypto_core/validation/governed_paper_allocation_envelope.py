"""Governed paper allocation envelope (``S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1``): ALLOCATION_ENVELOPE_V1 and
ENVELOPE_FIT, the PRDV4 §1.7 bounded meta-layer allocation and its exposure envelope.

Design authority: ``docs/PRDV4_MULTI_MARKET_CRYPTO.md`` §1.7 (amendment D9) and the approved companion
``docs/crypto_core/s1_approved_doctrine_adoption_v1.md`` §4.1-§4.6 (ALLOCATION_ENVELOPE_V1, items 2.1-2.3; FCD-07),
adopted by PR #433. Paper-only, deterministic, point-in-time and fail-closed. Arithmetic is exact (``int`` and
``Fraction``; no float, no ``decimal`` context), and there is no IO, clock, randomness, network or environment.

Eligibility at one rebalance (§4.1), per candidate edge:

* MEMBER: activation ``A_e`` proven PASS, EHS defined and at least 0.30, Sharpe_30d defined, and (with more than five
  such edges) inside the top five by ``EHS x Sharpe_30d``, ties broken by the higher EHS, then by the ascending edge id
  compared as UTF-8 bytes;
* NON_MEMBER: ``A_e`` proven FAIL, EHS defined and below 0.30 (DISABLE), or proven outside the top five;
* UNKNOWN: anything else. One UNKNOWN candidate leaves the member count and every weight unproven, so the whole
  allocation is BLOCKED: no unknown is excluded, defaulted or normalized into a weight.
* INCUBATION_MEMBER is not represented: it needs an ACTIVE incubation record whose schema (item 1.7) and parameters
  (A_max, T_max, W_INC) are pending, so no candidate can reach it and no ``COLD_START_EXCEPTED`` is ever produced.

Share vector (§4.2): ``v_i = max(EHS_i x Sharpe_30d_i, 0)``, ``r_i = v_i / sum(v)``, or ``1/n`` when every numerator is
0. BOOST ``beta_i = 6/5`` when "Sharpe_30d > 3/2 AND EHS > 4/5 AND no DECAY_ALERT" is proven true and 1 when it is proven
false; an unknown condition (DECAY_ALERT unknown) is evaluated under every value, and the result stands only when every
value gives identical weights (otherwise BLOCKED). ``t = (r * beta) / sum(r * beta)``.

Bounded projection (§4.3), exact: for ``3 <= n <= 5`` the unique minimizer of ``sum((w_i - t_i)^2)`` subject to
``sum(w_i) = 1`` and ``1/20 <= w_i <= 2/5``, computed by the piecewise-linear breakpoint method of the KKT form
``w_i = min(2/5, max(1/20, t_i + lambda))``; for ``n`` in {1, 2}, ``w_i = min(2/5, max(1/20, t_i))`` and the residual
``1 - sum(w)`` stays unallocated; ``n = 0`` allocates nothing. A proven state reduction (DE-WEIGHT, the correlation
halving, the combined-drawdown reduction) is never applied to a weight here: it is a risk reduction that SCALE-1 reads
(§4.7), so the floor never undoes it and no reduction is redistributed.

Rebalances (§1.7): at every 00:00 UTC and on every edge state transition. On the governed paper path no activation
proof (paper fill-rate, exchange health X-H1), no EHS or Sharpe_30d method (FCD-13), no DECAY_ALERT and no PRDV4 edge
state machine is produced. So ``derive_governed_paper_allocation_timeline`` reads every candidate as UNKNOWN at every UTC
midnight, every allocation is BLOCKED, and because no edge state transition is observable, no rebalance is ever proven
to be the latest one after its own instant: a weight is read only at its rebalance instant. Construction only: these
readings are the absence of the pending methods, never a calibrated value.

ENVELOPE_FIT (§4.6), for an exposure-increasing entry only: with ``usage`` its envelope usage and ``B`` the
publication-visible NAV at the same instant, PASS needs a MEMBER with ``usage <= w x B``; FAIL is a MEMBER with
``usage > w x B``, a NON_MEMBER with ``usage > 0``, or ``usage > 2/5 x B`` for any eligibility; anything else is BLOCKED,
an unproven ``B`` or ``usage`` included. Nothing here creates a capital quantity or a capital commitment.

The decided timeline (v3, ``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``). An own-history lineage produces the readings the v1
timeline lacks for its own edge, but an EHS and a Sharpe ratio are irrational in general, so no canonical decimal of either
exists (R-1). ``derive_governed_paper_decided_allocation_timeline`` therefore reads decided comparisons only:

* at every UTC midnight and every edge state transition, whether the state allocates zero, ``A_e``, and EHS at least 0.30;
* exactly one proven member has the exact weight 2/5 whatever its share or its BOOST. Two or more are BLOCKED: their
  projected weights stay a pending decision, and no rounding stands in for them;
* a DECAY_ALERT halves what that weight allows and never the weight (§4.3): under a proven alert the exposure limit is 1/5,
  the projection and its residual stay as they were, and the released share goes to nobody. An alert that is neither proven
  nor excluded leaves the limit at 1/5 too, the only value both answers allow, and is named as unproven;
* INCUBATION_MEMBER: exactly one candidate whose fill-rate leg and Sharpe_30d are both cold-start excepted, the only open
  legs. It has no weight; its exposure envelope is the separate ``W_INC = 2/25``;
* another sleeve of the portfolio is UNKNOWN, because nothing measures it. It blocks a membership, never the own edge's
  proven NON_MEMBER.

The segments of a decided timeline are what a decision and a fill read, both by membership of their instant. Each carries the
weight and, apart from it, the limit: the largest share of the NAV an exposure-increasing order may leave. The limit follows
the alert from the instant it is decided, not from the next rebalance on. Where an unknown observation may hide a disable, a
membership of the latest rebalance is unproven; a proven NON_MEMBER stands, because no hidden disable can end it. A limit
binds what an order adds: nothing here sells a position that a lower limit finds open, and no reduction reads one.
"""

from __future__ import annotations

import bisect
import itertools
from collections.abc import Sequence
from dataclasses import dataclass, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction

from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    edge_canonical_json,
    edge_is_hex64,
    edge_payload_digest,
    edge_scope_violation,
    edge_sha256_text,
)
from crypto_core.validation.governed_paper_incubation_authority import GOVERNED_PAPER_INCUBATION_EXPOSURE_FRACTION
from crypto_core.validation.governed_paper_own_history import (
    GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED,
    GovernedPaperExecutionClass,
)
from crypto_core.validation.historical_execution_economics_policy import (
    historical_execution_decimal_is_canonical,
    historical_execution_render_amount,
    historical_execution_wire_int_is_valid,
)

_PREFIX = "governed_paper_allocation_envelope"
_DIGEST_FIELD = "timeline_digest"
_UTC_DAY_NS = 86_400 * 1_000_000_000
_SCALE = 10**18

GOVERNED_PAPER_ALLOCATION_CONTRACT_ID = "ALLOCATION_ENVELOPE_V1"
GOVERNED_PAPER_ALLOCATION_TIMELINE_SCHEMA = "governed-paper-allocation-timeline.v1"
GOVERNED_PAPER_ALLOCATION_DECIDED_TIMELINE_SCHEMA = "governed-paper-allocation-timeline.v3"
GOVERNED_PAPER_ALLOCATION_FLOOR = Fraction(1, 20)  # §1.7 floor per active edge: 5%
GOVERNED_PAPER_ALLOCATION_CAP = Fraction(2, 5)  # §1.7 cap per edge: 40%
GOVERNED_PAPER_ALLOCATION_MAX_ACTIVE_EDGES = 5  # §1.7 maximum concurrent active edges
_MEMBER_EHS = Fraction(3, 10)  # §1.7 E_active: EHS >= 0.30
_BOOST_FACTOR = Fraction(6, 5)  # §1.7 BOOST: x 1.2
_BOOST_SHARPE = Fraction(3, 2)  # §1.7 BOOST: Sharpe_30d > 1.5
_BOOST_EHS = Fraction(4, 5)  # §1.7 BOOST: EHS > 0.80
GOVERNED_PAPER_ALLOCATION_DE_WEIGHT = Fraction(1, 2)  # §1.7 DE-WEIGHT under a DECAY_ALERT, after the projection (§4.3)
_UTC_MIDNIGHT = "UTC_MIDNIGHT"
GOVERNED_PAPER_ALLOCATION_GOVERNED_READING_REASON = (
    "governed_paper_path_produces_no_activation_proof_x_h1_no_ehs_or_sharpe_30d_method_fcd13_and_no_decay_alert"
)
GOVERNED_PAPER_ALLOCATION_EDGE_STATE_REASON = (
    "prdv4_edge_state_machine_not_produced_so_no_rebalance_is_proven_the_latest_after_its_own_instant"
)
GOVERNED_PAPER_ALLOCATION_OTHER_SLEEVE_REASON = "no_own_history_of_another_sleeve_is_produced"
GOVERNED_PAPER_ALLOCATION_HIDDEN_DISABLE_REASON = "an_unknown_observation_may_hide_a_disable_since_the_rebalance"
GOVERNED_PAPER_ALLOCATION_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    ("paper_only", True),
    ("capital_allocated", False),
    ("incubation_basis_available", False),
    ("ehs_or_sharpe_method_approved", False),
    ("production_use_authorized", False),
)


class GovernedPaperAllocationError(EdgeArtifactError):
    """Malformed input: an allocation is never represented over it."""


class GovernedPaperAllocationActivation(str, Enum):
    PASS = "PASS"  # noqa: S105 - activation status label, not a credential.
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class GovernedPaperAllocationDecayAlert(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    UNKNOWN = "UNKNOWN"


class GovernedPaperAllocationEligibility(str, Enum):
    MEMBER = "MEMBER"
    NON_MEMBER = "NON_MEMBER"
    UNKNOWN = "UNKNOWN"
    INCUBATION_MEMBER = "INCUBATION_MEMBER"  # a decided timeline only


class GovernedPaperAllocationDecision(str, Enum):
    """What is decided about one leg of a candidate's membership at one rebalance (a decided timeline only)."""

    PASS = "PASS"  # noqa: S105 - a decision label, not a credential.
    FAIL = "FAIL"
    COLD_START_EXCEPTED = "COLD_START_EXCEPTED"
    UNKNOWN = "UNKNOWN"


class GovernedPaperAllocationStatus(str, Enum):
    ALLOCATED = "ALLOCATED"
    NO_ALLOCATION = "NO_ALLOCATION"
    BLOCKED = "BLOCKED"


class GovernedPaperEnvelopeFitStatus(str, Enum):
    PASS = "PASS"  # noqa: S105 - check status label, not a credential.
    FAIL = "FAIL"
    BLOCKED = "BLOCKED"
    COLD_START_EXCEPTED = "COLD_START_EXCEPTED"  # an INCUBATION_MEMBER within W_INC of B


@dataclass(frozen=True)
class GovernedPaperAllocationCandidate:
    """One candidate edge's readings at one rebalance; ``ehs`` and ``sharpe_30d`` are canonical decimals or None."""

    edge_id: str
    activation: GovernedPaperAllocationActivation
    ehs: str | None
    sharpe_30d: str | None
    decay_alert: GovernedPaperAllocationDecayAlert
    reading_reason: str


@dataclass(frozen=True)
class GovernedPaperAllocationDecidedCandidate:
    """One candidate edge at one rebalance as decided comparisons: whether its state allocates zero (DISABLED or QUARANTINE),
    its activation ``A_e``, and whether its EHS is at least 0.30. ``execution_class`` is the class of the fill-rate leg
    behind ``A_e``, None while that leg has none: a PASS rests on an admitted class and an exception on none."""

    edge_id: str
    state_refuses: bool
    activation: GovernedPaperAllocationDecision
    health: GovernedPaperAllocationDecision
    reading_reason: str
    execution_class: GovernedPaperExecutionClass | None = None


@dataclass(frozen=True)
class GovernedPaperAllocationWeight:
    """One candidate's eligibility and, for a member of a proven allocation, its exact weight.

    ``weight`` is a canonical exact rational text (``str(Fraction)``); ``rendered`` is its scale-18 truncation, which
    never crosses the floor or the cap.
    """

    edge_id: str
    eligibility: GovernedPaperAllocationEligibility
    reason: str
    weight: str | None
    rendered: str | None


@dataclass(frozen=True)
class GovernedPaperAllocationResult:
    """The allocation of one rebalance: one weight entry per candidate, in candidate order."""

    status: GovernedPaperAllocationStatus
    reason: str
    member_count: int | None
    boost: str
    weights: tuple[GovernedPaperAllocationWeight, ...]
    residual: str | None


@dataclass(frozen=True)
class GovernedPaperAllocationRebalance:
    instant_ns: int
    trigger: str
    candidates: tuple[GovernedPaperAllocationCandidate, ...] | tuple[GovernedPaperAllocationDecidedCandidate, ...]
    result: GovernedPaperAllocationResult


@dataclass(frozen=True)
class GovernedPaperAllocationTimeline:
    """The derived allocation readings of one governed horizon ``[start_ns, horizon_ns)``; never accepted."""

    schema_version: str
    contract_id: str
    genesis_digest: str
    candidate_edge_ids: tuple[str, ...]
    start_ns: int
    horizon_ns: int
    rebalances: tuple[GovernedPaperAllocationRebalance, ...]
    edge_state_transitions_proven: bool
    edge_state_reason: str
    timeline_digest: str
    paper_only: bool = True
    capital_allocated: bool = False
    incubation_basis_available: bool = False
    ehs_or_sharpe_method_approved: bool = False
    production_use_authorized: bool = False


@dataclass(frozen=True)
class GovernedPaperAllocationSegment:
    """``[start_ns, end_ns)``: the own edge's eligibility and weight for every decision and fill inside it, from the rebalance
    at ``rebalance_ns``.

    ``limit`` is the exposure limit as a share of the NAV: the weight of a member, halved unless ``decay_alert`` is
    INACTIVE, W_INC for an incubation member, 0 for a non-member, None where nothing is proven. ``decay_alert`` is None
    where no weight is."""

    start_ns: int
    end_ns: int
    rebalance_ns: int
    eligibility: GovernedPaperAllocationEligibility
    weight: str | None
    reason: str
    decay_alert: GovernedPaperAllocationDecayAlert | None
    limit: str | None


@dataclass(frozen=True)
class GovernedPaperDecidedAllocationTimeline:
    """The decided allocation of one own-history lineage over ``[start_ns, horizon_ns)``, with the evidence behind its
    comparisons and the basis of its exchange-health leg; derived, never accepted."""

    schema_version: str
    contract_id: str
    genesis_digest: str
    candidate_edge_ids: tuple[str, ...]
    own_edge_id: str
    start_ns: int
    horizon_ns: int
    own_history_evidence_digest: str
    regime_evidence_digest: str
    exchange_health_basis_id: str
    rebalances: tuple[GovernedPaperAllocationRebalance, ...]
    segments: tuple[GovernedPaperAllocationSegment, ...]
    timeline_digest: str
    paper_only: bool = True
    capital_allocated: bool = False
    production_use_authorized: bool = False


@dataclass(frozen=True)
class GovernedPaperAllocationReading:
    """One edge's eligibility and weight as read at ``time_ns`` from the latest rebalance at or before it. Only a decided
    timeline also gives the alert and the limit of its segment."""

    edge_id: str
    time_ns: int
    rebalance_ns: int | None
    eligibility: GovernedPaperAllocationEligibility
    weight: str | None
    reason: str
    decay_alert: GovernedPaperAllocationDecayAlert | None = None
    limit: str | None = None


@dataclass(frozen=True)
class GovernedPaperEnvelopeFit:
    """One ENVELOPE_FIT reading: status, the observed usage share of B (empty when unavailable) and the reason."""

    status: GovernedPaperEnvelopeFitStatus
    observed: str
    reason: str


# --- helpers -----------------------------------------------------------------------------------------------------------


def _reason(code: str) -> str:
    return f"{_PREFIX}:{code}"


def _fail(code: str) -> GovernedPaperAllocationError:
    return GovernedPaperAllocationError(_reason(code))


def _serialize(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        return _to_payload(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [_serialize(item) for item in value]
    return value


def _to_payload(artifact: object) -> dict[str, object]:
    return {item.name: _serialize(getattr(artifact, item.name)) for item in fields(artifact)}  # type: ignore[arg-type]


def _require_text(value: object, name: str) -> str:
    if (
        type(value) is not str
        or value == ""
        or len(value) > 256
        or value != value.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise _fail(f"{name}_invalid")
    violation = edge_scope_violation(value)
    if violation is not None:
        raise _fail(f"{violation}:{name}")
    return value


def governed_paper_allocation_rational(value: Fraction) -> str:
    """The canonical exact rational text of a weight (``str(Fraction)``)."""

    return str(value)


def _render_truncated(value: Fraction) -> str:
    """The scale-18 decimal truncated toward zero: never above the value, so never above the cap or below a floor of
    two decimal places (T-ALLOC-20)."""

    if value < 0:  # pragma: no cover - weights are never negative
        raise _fail("weight_negative")
    units = value.numerator * _SCALE // value.denominator
    return f"{units // _SCALE}.{units % _SCALE:018d}"


# --- the bounded projection (§4.3) -------------------------------------------------------------------------------------


def _clip(value: Fraction) -> Fraction:
    return min(GOVERNED_PAPER_ALLOCATION_CAP, max(GOVERNED_PAPER_ALLOCATION_FLOOR, value))


def governed_paper_bounded_projection(shares: Sequence[Fraction]) -> tuple[Fraction, ...]:
    """The D9 bounded weights of a share vector ``t`` (exact; see the module docstring).

    ``t`` holds exact non-negative ``Fraction`` shares summing to 1 (empty for ``n = 0``). For ``3 <= n <= 20`` (where
    the constraint set is nonempty) it returns the unique Euclidean projection onto ``sum(w) = 1``, ``1/20 <= w <= 2/5``
    by the breakpoint method; for ``n`` in {1, 2} the clipped shares, whose residual stays unallocated. Anything else
    raises ``GovernedPaperAllocationError``. Pure.
    """

    if type(shares) is not tuple or any(type(item) is not Fraction or item < 0 for item in shares):
        raise _fail("shares_malformed")
    count = len(shares)
    if count == 0:
        return ()
    if sum(shares) != 1:
        raise _fail("shares_do_not_sum_to_1")
    if count <= 2:
        return tuple(_clip(item) for item in shares)
    if count * GOVERNED_PAPER_ALLOCATION_FLOOR > 1:
        raise _fail("projection_infeasible")
    floor, cap = GOVERNED_PAPER_ALLOCATION_FLOOR, GOVERNED_PAPER_ALLOCATION_CAP
    points = sorted({floor - item for item in shares} | {cap - item for item in shares})

    def total(shift: Fraction) -> Fraction:
        return sum((_clip(item + shift) for item in shares), Fraction(0))

    previous, shift = points[0], points[0]  # total(points[0]) == count x floor <= 1
    if total(previous) != 1:
        for point in points[1:]:
            value = total(point)
            if value >= 1:
                if value == 1:
                    shift = point
                else:  # inside (previous, point) no breakpoint lies, so each coordinate is clipped or free throughout
                    free = [item for item in shares if floor - item <= previous and cap - item >= point]
                    low = sum(1 for item in shares if floor - item >= point)
                    high = sum(1 for item in shares if cap - item <= previous)
                    shift = (1 - low * floor - high * cap - sum(free, Fraction(0))) / len(free)
                break
            previous = point
    weights = tuple(_clip(item + shift) for item in shares)
    if sum(weights) != 1:  # pragma: no cover - the breakpoint method is exact
        raise _fail("projection_not_exact")
    return weights


# --- one rebalance (§4.1, §4.2) ----------------------------------------------------------------------------------------


def _decimal(value: object, name: str) -> Fraction | None:
    if value is None:
        return None
    if type(value) is not str or not historical_execution_decimal_is_canonical(value):
        raise _fail(f"candidate_malformed:{name}")
    return Fraction(value)


def _canonical_candidates(candidates: object) -> tuple[GovernedPaperAllocationCandidate, ...]:
    if type(candidates) is not tuple or any(type(item) is not GovernedPaperAllocationCandidate for item in candidates):
        raise _fail("candidates_malformed")
    seen: set[str] = set()
    for item in candidates:
        _require_text(item.edge_id, "edge_id")
        _require_text(item.reading_reason, "reading_reason")
        if item.edge_id in seen:
            raise _fail("candidate_edge_id_duplicated")
        seen.add(item.edge_id)
        if type(item.activation) is not GovernedPaperAllocationActivation:
            raise _fail("candidate_malformed:activation")
        if type(item.decay_alert) is not GovernedPaperAllocationDecayAlert:
            raise _fail("candidate_malformed:decay_alert")
        ehs = _decimal(item.ehs, "ehs")
        if ehs is not None and not 0 <= ehs <= 1:
            raise _fail("candidate_malformed:ehs_outside_0_1")
        _decimal(item.sharpe_30d, "sharpe_30d")
    return candidates  # type: ignore[return-value]


def _boost(ehs: Fraction, sharpe: Fraction, decay: GovernedPaperAllocationDecayAlert) -> Fraction | None:
    """beta: 6/5 proven true, 1 proven false, None unknown (the DECAY_ALERT leg alone can be unknown)."""

    if sharpe <= _BOOST_SHARPE or ehs <= _BOOST_EHS or decay is GovernedPaperAllocationDecayAlert.ACTIVE:
        return Fraction(1)
    if decay is GovernedPaperAllocationDecayAlert.INACTIVE:
        return _BOOST_FACTOR
    return None


def _weights(shares: tuple[Fraction, ...], betas: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    boosted = tuple(share * beta for share, beta in zip(shares, betas, strict=True))
    scale = sum(boosted, Fraction(0))
    return governed_paper_bounded_projection(tuple(item / scale for item in boosted))


def derive_governed_paper_allocation(
    candidates: tuple[GovernedPaperAllocationCandidate, ...],
) -> GovernedPaperAllocationResult:
    """The ALLOCATION_ENVELOPE_V1 allocation of one rebalance over ``candidates`` (see the module docstring). Pure."""

    candidates = _canonical_candidates(candidates)
    eligibility: dict[str, tuple[GovernedPaperAllocationEligibility, str]] = {}
    active: list[tuple[GovernedPaperAllocationCandidate, Fraction, Fraction]] = []
    unknown: list[str] = []
    for item in candidates:
        ehs, sharpe = _decimal(item.ehs, "ehs"), _decimal(item.sharpe_30d, "sharpe_30d")
        if item.activation is GovernedPaperAllocationActivation.FAIL:
            eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.NON_MEMBER, "activation_proven_fail")
        elif ehs is not None and ehs < _MEMBER_EHS:
            reason = "edge_health_score_below_0_30_disabled"
            eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.NON_MEMBER, reason)
        elif item.activation is not GovernedPaperAllocationActivation.PASS:
            eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.UNKNOWN, "activation_unproven")
            unknown.append(item.edge_id)
        elif ehs is None:
            eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.UNKNOWN, "edge_health_score_undefined")
            unknown.append(item.edge_id)
        elif sharpe is None:
            eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.UNKNOWN, "sharpe_30d_undefined")
            unknown.append(item.edge_id)
        else:
            active.append((item, ehs, sharpe))

    def entries(weights: dict[str, Fraction]) -> tuple[GovernedPaperAllocationWeight, ...]:
        rows: list[GovernedPaperAllocationWeight] = []
        for item in candidates:
            state, why = eligibility[item.edge_id]
            weight = weights.get(item.edge_id)
            rows.append(
                GovernedPaperAllocationWeight(
                    edge_id=item.edge_id,
                    eligibility=state,
                    reason=why,
                    weight=None if weight is None else governed_paper_allocation_rational(weight),
                    rendered=None if weight is None else _render_truncated(weight),
                )
            )
        return tuple(rows)

    if unknown:
        for item, _, _ in active:  # n is unproven, so no provisional member's weight or selection is proven
            reason = "allocation_unproven_another_candidate_is_unknown"
            eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.UNKNOWN, reason)
        return GovernedPaperAllocationResult(
            status=GovernedPaperAllocationStatus.BLOCKED,
            reason=f"eligibility_unknown:{','.join(unknown)}",
            member_count=None,
            boost="NOT_EVALUATED",
            weights=entries({}),
            residual=None,
        )
    ranked = sorted(active, key=lambda row: (-(row[1] * row[2]), -row[1], row[0].edge_id.encode("utf-8")))
    members = ranked[:GOVERNED_PAPER_ALLOCATION_MAX_ACTIVE_EDGES]
    for item, _, _ in ranked[GOVERNED_PAPER_ALLOCATION_MAX_ACTIVE_EDGES:]:
        eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.NON_MEMBER, "proven_outside_the_top_five")
    for item, _, _ in members:
        eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.MEMBER, "proven_member")
    if not members:
        return GovernedPaperAllocationResult(
            status=GovernedPaperAllocationStatus.NO_ALLOCATION,
            reason="no_proven_member",
            member_count=0,
            boost="NOT_EVALUATED",
            weights=entries({}),
            residual=None,
        )
    numerators = tuple(max(ehs * sharpe, Fraction(0)) for _, ehs, sharpe in members)
    total = sum(numerators, Fraction(0))
    shares = (
        tuple(Fraction(1, len(members)) for _ in members) if total == 0 else tuple(item / total for item in numerators)
    )
    betas = [_boost(ehs, sharpe, item.decay_alert) for item, ehs, sharpe in members]
    open_legs = [index for index, beta in enumerate(betas) if beta is None]
    outcomes: set[tuple[Fraction, ...]] = set()
    for values in itertools.product((Fraction(1), _BOOST_FACTOR), repeat=len(open_legs)):
        chosen = list(betas)
        for index, value in zip(open_legs, values, strict=True):
            chosen[index] = value
        outcomes.add(_weights(shares, tuple(chosen)))  # type: ignore[arg-type]
    if len(outcomes) != 1:
        for item, _, _ in members:
            eligibility[item.edge_id] = (GovernedPaperAllocationEligibility.MEMBER, "proven_member_weight_unproven")
        return GovernedPaperAllocationResult(
            status=GovernedPaperAllocationStatus.BLOCKED,
            reason="boost_condition_unknown_and_the_weights_differ_under_its_values",
            member_count=len(members),
            boost="UNRESOLVED",
            weights=entries({}),
            residual=None,
        )
    (weights,) = outcomes
    boost = "IDENTICAL_UNDER_EVERY_VALUE" if open_legs else "PROVEN"
    return GovernedPaperAllocationResult(
        status=GovernedPaperAllocationStatus.ALLOCATED,
        reason="allocated",
        member_count=len(members),
        boost=boost,
        weights=entries({item.edge_id: weight for (item, _, _), weight in zip(members, weights, strict=True)}),
        residual=governed_paper_allocation_rational(1 - sum(weights, Fraction(0))),
    )


# --- the governed timeline ---------------------------------------------------------------------------------------------


def governed_paper_allocation_timeline_digest(
    timeline: GovernedPaperAllocationTimeline | GovernedPaperDecidedAllocationTimeline,
) -> str:
    """Recompute the canonical timeline digest, excluding only ``timeline_digest``."""

    return edge_payload_digest(_to_payload(timeline), _DIGEST_FIELD)


def governed_paper_allocation_timeline_to_dict(
    timeline: GovernedPaperAllocationTimeline | GovernedPaperDecidedAllocationTimeline,
) -> dict[str, object]:
    return _to_payload(timeline)


def derive_governed_paper_allocation_timeline(
    *,
    genesis_digest: str,
    candidate_edge_ids: tuple[str, ...],
    start_ns: int,
    horizon_ns: int,
) -> GovernedPaperAllocationTimeline:
    """The allocation readings of the governed paper path over ``[start_ns, horizon_ns)`` (see the module docstring).

    ``candidate_edge_ids`` are the sleeves the genesis portfolio envelope declares. Every UTC midnight of the horizon is a
    rebalance; every candidate is UNKNOWN there, because none of the readings membership needs is produced. Pure.
    """

    if not edge_is_hex64(genesis_digest):
        raise _fail("genesis_digest_invalid")
    if type(candidate_edge_ids) is not tuple or not candidate_edge_ids:
        raise _fail("candidate_edge_ids_malformed")
    if not historical_execution_wire_int_is_valid(start_ns, minimum=0):
        raise _fail("start_ns_invalid")
    if not historical_execution_wire_int_is_valid(horizon_ns, minimum=0):
        raise _fail("horizon_ns_invalid")
    if horizon_ns <= start_ns:
        raise _fail("horizon_not_after_start")
    candidates = tuple(
        GovernedPaperAllocationCandidate(
            edge_id=edge_id,
            activation=GovernedPaperAllocationActivation.UNKNOWN,
            ehs=None,
            sharpe_30d=None,
            decay_alert=GovernedPaperAllocationDecayAlert.UNKNOWN,
            reading_reason=GOVERNED_PAPER_ALLOCATION_GOVERNED_READING_REASON,
        )
        for edge_id in candidate_edge_ids
    )
    result = derive_governed_paper_allocation(candidates)  # validates the edge ids
    first = -(-start_ns // _UTC_DAY_NS) * _UTC_DAY_NS
    rebalances = tuple(
        GovernedPaperAllocationRebalance(instant, _UTC_MIDNIGHT, candidates, result)
        for instant in range(first, horizon_ns, _UTC_DAY_NS)
    )
    seed = GovernedPaperAllocationTimeline(
        schema_version=GOVERNED_PAPER_ALLOCATION_TIMELINE_SCHEMA,
        contract_id=GOVERNED_PAPER_ALLOCATION_CONTRACT_ID,
        genesis_digest=genesis_digest,
        candidate_edge_ids=candidate_edge_ids,
        start_ns=start_ns,
        horizon_ns=horizon_ns,
        rebalances=rebalances,
        edge_state_transitions_proven=False,
        edge_state_reason=GOVERNED_PAPER_ALLOCATION_EDGE_STATE_REASON,
        timeline_digest="",
    )
    return replace(seed, timeline_digest=governed_paper_allocation_timeline_digest(seed))


def _canonical_decided(candidates: object) -> tuple[GovernedPaperAllocationDecidedCandidate, ...]:
    if type(candidates) is not tuple or any(
        type(item) is not GovernedPaperAllocationDecidedCandidate for item in candidates
    ):
        raise _fail("candidates_malformed")
    for item in candidates:
        _require_text(item.edge_id, "edge_id")
        _require_text(item.reading_reason, "reading_reason")
        if (
            type(item.state_refuses) is not bool
            or type(item.activation) is not GovernedPaperAllocationDecision
            or type(item.health) is not GovernedPaperAllocationDecision
        ):
            raise _fail("candidate_malformed:decision")
        found = item.execution_class
        if (
            (found is not None and type(found) is not GovernedPaperExecutionClass)
            or (
                item.activation is GovernedPaperAllocationDecision.PASS
                and found not in GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED
            )
            or (item.activation is GovernedPaperAllocationDecision.COLD_START_EXCEPTED and found is not None)
        ):
            raise _fail("candidate_malformed:execution_class")
    if len({item.edge_id for item in candidates}) != len(candidates):
        raise _fail("candidate_edge_id_duplicated")
    return candidates  # type: ignore[return-value]


def _decided_eligibility(
    item: GovernedPaperAllocationDecidedCandidate, *, alone: bool
) -> tuple[GovernedPaperAllocationEligibility, str]:
    """One candidate's eligibility by itself (§4.1): one proven refusal decides it, whatever else is open."""

    passed, failed, excepted = (
        GovernedPaperAllocationDecision.PASS,
        GovernedPaperAllocationDecision.FAIL,
        GovernedPaperAllocationDecision.COLD_START_EXCEPTED,
    )
    if item.state_refuses:
        return GovernedPaperAllocationEligibility.NON_MEMBER, "edge_state_allocates_zero"
    if item.activation is failed:
        return GovernedPaperAllocationEligibility.NON_MEMBER, "activation_proven_fail"
    if item.health is failed:
        return GovernedPaperAllocationEligibility.NON_MEMBER, "edge_health_score_below_0_30_disabled"
    if (item.activation, item.health) == (passed, passed):
        return GovernedPaperAllocationEligibility.MEMBER, "proven_member"
    if (item.activation, item.health) == (excepted, excepted) and alone:
        return GovernedPaperAllocationEligibility.INCUBATION_MEMBER, "fill_rate_leg_and_sharpe_30d_cold_start_excepted"
    unknown = GovernedPaperAllocationEligibility.UNKNOWN
    if item.activation is GovernedPaperAllocationDecision.UNKNOWN:
        return unknown, "activation_unproven"
    if item.health is GovernedPaperAllocationDecision.UNKNOWN:
        return unknown, "edge_health_score_undefined"
    if not alone:
        return unknown, "incubation_needs_exactly_one_candidate"
    return unknown, "incubation_needs_the_fill_rate_leg_and_sharpe_30d_open_together"


def derive_governed_paper_decided_allocation(
    candidates: tuple[GovernedPaperAllocationDecidedCandidate, ...],
) -> GovernedPaperAllocationResult:
    """The allocation of one rebalance over decided comparisons (the module docstring's decided timeline). Pure."""

    candidates = _canonical_decided(candidates)
    member, unknown = GovernedPaperAllocationEligibility.MEMBER, GovernedPaperAllocationEligibility.UNKNOWN
    found = {item.edge_id: _decided_eligibility(item, alone=len(candidates) == 1) for item in candidates}
    open_ids = [name for name, (eligibility, _) in found.items() if eligibility is unknown]
    members = [name for name, (eligibility, _) in found.items() if eligibility is member]
    status, count, boost = GovernedPaperAllocationStatus.NO_ALLOCATION, 0, "NOT_EVALUATED"
    weights: dict[str, Fraction] = {}
    reason = "no_proven_member"
    if open_ids:  # n is unproven, so no other candidate's membership gives a weight
        found.update(dict.fromkeys(members, (unknown, "allocation_unproven_another_candidate_is_unknown")))
        status, reason = GovernedPaperAllocationStatus.BLOCKED, f"eligibility_unknown:{','.join(open_ids)}"
    elif len(members) == 1:
        weights[members[0]] = governed_paper_bounded_projection((Fraction(1),))[0]
        status, reason = GovernedPaperAllocationStatus.ALLOCATED, "allocated"
        count, boost = 1, "IDENTICAL_UNDER_EVERY_VALUE"
    elif members:
        found.update(dict.fromkeys(members, (member, "proven_member_weight_unproven")))
        status, reason = GovernedPaperAllocationStatus.BLOCKED, "projected_weights_of_two_or_more_members_pending_r_1"
        count = len(members)
    elif any(item[0] is GovernedPaperAllocationEligibility.INCUBATION_MEMBER for item in found.values()):
        reason = "incubation_member_has_a_separate_exposure_envelope_and_no_weight"
    return GovernedPaperAllocationResult(
        status=status,
        reason=reason,
        member_count=None if open_ids else count,
        boost=boost,
        weights=tuple(
            GovernedPaperAllocationWeight(
                edge_id=item.edge_id,
                eligibility=found[item.edge_id][0],
                reason=found[item.edge_id][1],
                weight=governed_paper_allocation_rational(weights[item.edge_id]) if item.edge_id in weights else None,
                rendered=_render_truncated(weights[item.edge_id]) if item.edge_id in weights else None,
            )
            for item in candidates
        ),
        residual=governed_paper_allocation_rational(1 - sum(weights.values(), Fraction(0))) if weights else None,
    )


def governed_paper_allocation_limit(weight: Fraction, decay_alert: GovernedPaperAllocationDecayAlert) -> Fraction:
    """The exposure limit of a member's weight: DE-WEIGHT after the projection unless the alert is proven absent, so neither
    the floor nor another edge takes the reduction back (§4.3)."""

    if type(weight) is not Fraction or type(decay_alert) is not GovernedPaperAllocationDecayAlert:
        raise _fail("limit_inputs_malformed")
    if decay_alert is GovernedPaperAllocationDecayAlert.INACTIVE:
        return weight
    return weight * GOVERNED_PAPER_ALLOCATION_DE_WEIGHT


_Held = tuple[GovernedPaperAllocationEligibility, str | None, str, GovernedPaperAllocationDecayAlert | None, str | None]


def _held(
    entry: GovernedPaperAllocationWeight, *, proven: bool, decay_alert: GovernedPaperAllocationDecayAlert
) -> _Held:
    """What one weight entry of a rebalance gives where the states are ``proven`` or not and the alert is ``decay_alert``."""

    eligibility = entry.eligibility
    if eligibility is GovernedPaperAllocationEligibility.NON_MEMBER:
        return eligibility, None, entry.reason, None, governed_paper_allocation_rational(Fraction(0))
    if not proven:
        reason = GOVERNED_PAPER_ALLOCATION_HIDDEN_DISABLE_REASON
        return GovernedPaperAllocationEligibility.UNKNOWN, None, reason, None, None
    if eligibility is GovernedPaperAllocationEligibility.INCUBATION_MEMBER:
        limit = governed_paper_allocation_rational(GOVERNED_PAPER_INCUBATION_EXPOSURE_FRACTION)
        return eligibility, None, entry.reason, None, limit
    if entry.weight is None:
        return eligibility, None, entry.reason, None, None
    limit = governed_paper_allocation_rational(governed_paper_allocation_limit(Fraction(entry.weight), decay_alert))
    return eligibility, entry.weight, entry.reason, decay_alert, limit


def _segments(
    rebalances: tuple[GovernedPaperAllocationRebalance, ...],
    *,
    own_edge_id: str,
    horizon_ns: int,
    proven_spans: Sequence[tuple[int, bool]],
    decay_spans: Sequence[tuple[int, GovernedPaperAllocationDecayAlert]],
) -> tuple[GovernedPaperAllocationSegment, ...]:
    """What holds for the own edge between the rebalances (module docstring)."""

    proofs, alerts = [item[0] for item in proven_spans], [item[0] for item in decay_spans]
    starts = sorted({*proofs, *alerts})
    segments: list[GovernedPaperAllocationSegment] = []
    for index, rebalance in enumerate(rebalances):
        entry = next(item for item in rebalance.result.weights if item.edge_id == own_edge_id)
        end = rebalances[index + 1].instant_ns if index + 1 < len(rebalances) else horizon_ns
        cuts = [rebalance.instant_ns, *(item for item in starts if rebalance.instant_ns < item < end), end]
        for low, high in itertools.pairwise(cuts):
            found = _held(
                entry,
                proven=proven_spans[bisect.bisect_right(proofs, low) - 1][1],
                decay_alert=decay_spans[bisect.bisect_right(alerts, low) - 1][1],
            )
            last = segments[-1] if segments else None
            if (
                last is not None
                and last.rebalance_ns == rebalance.instant_ns
                and (last.eligibility, last.weight, last.reason, last.decay_alert, last.limit) == found
            ):
                segments[-1] = replace(last, end_ns=high)
            else:
                segments.append(GovernedPaperAllocationSegment(low, high, rebalance.instant_ns, *found))
    return tuple(segments)


def derive_governed_paper_decided_allocation_timeline(  # noqa: PLR0913 - the identities and every decided rebalance
    *,
    genesis_digest: str,
    candidate_edge_ids: tuple[str, ...],
    own_edge_id: str,
    start_ns: int,
    horizon_ns: int,
    own_history_evidence_digest: str,
    regime_evidence_digest: str,
    exchange_health_basis_id: str,
    rebalances: Sequence[tuple[int, str, GovernedPaperAllocationDecidedCandidate]],
    proven_spans: Sequence[tuple[int, bool]],
    decay_spans: Sequence[tuple[int, GovernedPaperAllocationDecayAlert]],
) -> GovernedPaperDecidedAllocationTimeline:
    """The decided allocation timeline over ``[start_ns, horizon_ns)``. ``rebalances`` are ``(instant, trigger, the own edge as
    decided there)`` in time order from ``start_ns`` on; ``proven_spans`` say from which instant on no unknown observation
    (True) or one (False) may hide a disable, and ``decay_spans`` from which instant on a DECAY_ALERT is proven, excluded or
    neither. The caller derives all three from the evidence it names. Pure."""

    for value in (genesis_digest, own_history_evidence_digest, regime_evidence_digest):
        if not edge_is_hex64(value):
            raise _fail("identity_digest_invalid")
    _require_text(exchange_health_basis_id, "exchange_health_basis_id")
    if type(candidate_edge_ids) is not tuple or own_edge_id not in candidate_edge_ids:
        raise _fail("candidate_edge_ids_malformed")
    for name, value in (("start_ns", start_ns), ("horizon_ns", horizon_ns)):
        if not historical_execution_wire_int_is_valid(value, minimum=0):
            raise _fail(f"{name}_invalid")
    for name, instants in (
        ("rebalances", [item[0] for item in rebalances]),
        ("proven_spans", [item[0] for item in proven_spans]),
        ("decay_spans", [item[0] for item in decay_spans]),
    ):
        if (
            not instants
            or any(not historical_execution_wire_int_is_valid(item, minimum=0) for item in instants)
            or instants[0] != start_ns
            or instants[-1] >= horizon_ns
            or any(later <= earlier for earlier, later in itertools.pairwise(instants))
        ):
            raise _fail(f"{name}_not_ordered_from_the_start")
    if any(type(proven) is not bool for _, proven in proven_spans):
        raise _fail("proven_spans_malformed")
    if any(type(alert) is not GovernedPaperAllocationDecayAlert for _, alert in decay_spans):
        raise _fail("decay_spans_malformed")
    found: list[GovernedPaperAllocationRebalance] = []
    for instant, trigger, own in rebalances:
        if type(own) is not GovernedPaperAllocationDecidedCandidate or own.edge_id != own_edge_id:
            raise _fail("rebalance_not_of_the_own_edge")
        candidates = tuple(
            own
            if edge_id == own_edge_id
            else GovernedPaperAllocationDecidedCandidate(
                edge_id=edge_id,
                state_refuses=False,
                activation=GovernedPaperAllocationDecision.UNKNOWN,
                health=GovernedPaperAllocationDecision.UNKNOWN,
                reading_reason=GOVERNED_PAPER_ALLOCATION_OTHER_SLEEVE_REASON,
            )
            for edge_id in candidate_edge_ids
        )
        result = derive_governed_paper_decided_allocation(candidates)
        found.append(GovernedPaperAllocationRebalance(instant, _require_text(trigger, "trigger"), candidates, result))
    seed = GovernedPaperDecidedAllocationTimeline(
        schema_version=GOVERNED_PAPER_ALLOCATION_DECIDED_TIMELINE_SCHEMA,
        contract_id=GOVERNED_PAPER_ALLOCATION_CONTRACT_ID,
        genesis_digest=genesis_digest,
        candidate_edge_ids=candidate_edge_ids,
        own_edge_id=own_edge_id,
        start_ns=start_ns,
        horizon_ns=horizon_ns,
        own_history_evidence_digest=own_history_evidence_digest,
        regime_evidence_digest=regime_evidence_digest,
        exchange_health_basis_id=exchange_health_basis_id,
        rebalances=tuple(found),
        segments=_segments(
            tuple(found),
            own_edge_id=own_edge_id,
            horizon_ns=horizon_ns,
            proven_spans=tuple(proven_spans),
            decay_spans=tuple(decay_spans),
        ),
        timeline_digest="",
    )
    return replace(seed, timeline_digest=governed_paper_allocation_timeline_digest(seed))


def governed_paper_allocation_timeline_prefix_digest(
    timeline: GovernedPaperDecidedAllocationTimeline, *, before_ns: int
) -> str:
    """The digest of every rebalance and segment of a decided timeline before ``before_ns``, which a longer replay of the
    same lineage has to reproduce. Pure."""

    if (
        type(timeline) is not GovernedPaperDecidedAllocationTimeline
        or not historical_execution_wire_int_is_valid(before_ns, minimum=0)
        or not timeline.start_ns <= before_ns <= timeline.horizon_ns
    ):
        raise _fail("timeline_prefix_malformed")
    payload = {
        "genesis_digest": timeline.genesis_digest,
        "candidate_edge_ids": list(timeline.candidate_edge_ids),
        "own_edge_id": timeline.own_edge_id,
        "exchange_health_basis_id": timeline.exchange_health_basis_id,
        "rebalances": [_to_payload(item) for item in timeline.rebalances if item.instant_ns < before_ns],
        "segments": [
            _to_payload(replace(item, end_ns=min(item.end_ns, before_ns)))
            for item in timeline.segments
            if item.start_ns < before_ns
        ],
    }
    return edge_sha256_text(edge_canonical_json(payload))


def _decided_reading_at(
    timeline: GovernedPaperDecidedAllocationTimeline, *, edge_id: str, time_ns: int
) -> GovernedPaperAllocationReading:
    if edge_id != timeline.own_edge_id:
        raise _fail("timeline_or_edge_malformed")
    if not historical_execution_wire_int_is_valid(time_ns, minimum=0):
        raise _fail("time_ns_invalid")
    index = bisect.bisect_right([item.start_ns for item in timeline.segments], time_ns) - 1
    if index < 0 or time_ns >= timeline.segments[index].end_ns:
        raise _fail("time_ns_outside_the_timeline")
    found = timeline.segments[index]
    return GovernedPaperAllocationReading(
        edge_id,
        time_ns,
        found.rebalance_ns,
        found.eligibility,
        found.weight,
        found.reason,
        found.decay_alert,
        found.limit,
    )


def governed_paper_allocation_reading_at(
    timeline: GovernedPaperAllocationTimeline | GovernedPaperDecidedAllocationTimeline, *, edge_id: str, time_ns: int
) -> GovernedPaperAllocationReading:
    """``edge_id``'s eligibility and weight at ``time_ns``: from the latest rebalance at or before it, and only while no
    later rebalance can lie between them (a proven edge-state record); otherwise UNKNOWN. A decided timeline answers by its
    segments, for its own edge. Pure."""

    if type(timeline) is GovernedPaperDecidedAllocationTimeline:
        return _decided_reading_at(timeline, edge_id=edge_id, time_ns=time_ns)
    if type(timeline) is not GovernedPaperAllocationTimeline or edge_id not in timeline.candidate_edge_ids:
        raise _fail("timeline_or_edge_malformed")
    if not historical_execution_wire_int_is_valid(time_ns, minimum=0):
        raise _fail("time_ns_invalid")
    instants = [item.instant_ns for item in timeline.rebalances]
    index = bisect.bisect_right(instants, time_ns) - 1
    if index < 0:
        return GovernedPaperAllocationReading(
            edge_id,
            time_ns,
            None,
            GovernedPaperAllocationEligibility.UNKNOWN,
            None,
            "no_rebalance_at_or_before_the_instant",
        )
    rebalance = timeline.rebalances[index]
    entry = next(item for item in rebalance.result.weights if item.edge_id == edge_id)
    unknown = GovernedPaperAllocationEligibility.UNKNOWN
    if rebalance.result.status is GovernedPaperAllocationStatus.BLOCKED:
        reason = f"allocation_blocked_at_the_rebalance:{rebalance.result.reason}"
        return GovernedPaperAllocationReading(edge_id, time_ns, rebalance.instant_ns, unknown, None, reason)
    if time_ns > rebalance.instant_ns and not timeline.edge_state_transitions_proven:
        reason = "edge_state_transitions_since_the_rebalance_unproven"
        return GovernedPaperAllocationReading(edge_id, time_ns, rebalance.instant_ns, unknown, None, reason)
    return GovernedPaperAllocationReading(
        edge_id, time_ns, rebalance.instant_ns, entry.eligibility, entry.weight, entry.reason
    )


# --- ENVELOPE_FIT (§4.6) -----------------------------------------------------------------------------------------------


def evaluate_governed_paper_envelope_fit(
    *,
    eligibility: GovernedPaperAllocationEligibility,
    weight: Fraction | None,
    nav: Fraction | None,
    usage_lower: Fraction | None,
    usage_exact: bool,
    decay_alert: GovernedPaperAllocationDecayAlert | None = None,
) -> GovernedPaperEnvelopeFit:
    """ENVELOPE_FIT of one exposure-increasing entry at one instant (§4.6 status table). Pure.

    ``usage_lower`` is a proven lower bound of the usage (its exact value when ``usage_exact``), ``nav`` the
    publication-visible NAV ``B`` at the same instant and ``weight`` the edge's weight there. A FAIL needs only a proven
    bound: a NON_MEMBER with a positive usage, a usage above 2/5 of ``B`` for any eligibility, or a MEMBER above its
    weight. A PASS needs a MEMBER, a proven weight, a positive ``B`` and the exact usage within ``w x B``. An
    INCUBATION_MEMBER is measured the same way against ``W_INC x B`` and is excepted instead of passing.

    ``decay_alert`` comes with a member's weight from a decided timeline, whose limit it decides: a usage above half the
    weight and within it is a FAIL under a proven alert, and BLOCKED while the alert is unproven. Without it (the v1
    timeline) the weight is the limit and the reduction is SCALE-1's alone.
    """

    if type(eligibility) is not GovernedPaperAllocationEligibility or type(usage_exact) is not bool:
        raise _fail("envelope_inputs_malformed")
    if decay_alert is not None and (
        type(decay_alert) is not GovernedPaperAllocationDecayAlert
        or eligibility is not GovernedPaperAllocationEligibility.MEMBER
        or weight is None
    ):
        raise _fail("envelope_inputs_malformed:decay_alert")
    for name, value in (("weight", weight), ("nav", nav), ("usage_lower", usage_lower)):
        if value is not None and type(value) is not Fraction:
            raise _fail(f"envelope_inputs_malformed:{name}")
    if usage_lower is not None and usage_lower < 0:
        raise _fail("envelope_inputs_malformed:usage_negative")
    if weight is not None and not GOVERNED_PAPER_ALLOCATION_FLOOR <= weight <= GOVERNED_PAPER_ALLOCATION_CAP:
        raise _fail("envelope_inputs_malformed:weight_outside_the_bounds")
    if usage_exact and usage_lower is None:
        raise _fail("envelope_inputs_malformed:exact_usage_missing")
    fail, blocked, passed = (
        GovernedPaperEnvelopeFitStatus.FAIL,
        GovernedPaperEnvelopeFitStatus.BLOCKED,
        GovernedPaperEnvelopeFitStatus.PASS,
    )
    observed = ""
    if usage_lower is not None and nav is not None and nav > 0:
        observed = historical_execution_render_amount(usage_lower / nav) or ""
    if eligibility is GovernedPaperAllocationEligibility.NON_MEMBER and usage_lower is not None and usage_lower > 0:
        return GovernedPaperEnvelopeFit(fail, observed, "non_member_with_a_positive_usage")
    if nav is None:
        return GovernedPaperEnvelopeFit(blocked, observed, "publication_visible_nav_unavailable")
    if nav <= 0:
        return GovernedPaperEnvelopeFit(blocked, observed, "publication_visible_nav_not_positive")
    if usage_lower is not None and usage_lower > GOVERNED_PAPER_ALLOCATION_CAP * nav:
        return GovernedPaperEnvelopeFit(fail, observed, "usage_above_0_40_of_nav_for_any_eligibility")
    if eligibility is GovernedPaperAllocationEligibility.MEMBER and weight is not None:
        if usage_lower is not None and usage_lower > weight * nav:
            return GovernedPaperEnvelopeFit(fail, observed, "member_usage_above_its_weight_times_nav")
        limit = weight if decay_alert is None else governed_paper_allocation_limit(weight, decay_alert)
        if usage_lower is not None and usage_lower > limit * nav:
            if decay_alert is GovernedPaperAllocationDecayAlert.ACTIVE:
                return GovernedPaperEnvelopeFit(fail, observed, "member_usage_above_its_de_weighted_limit")
            return GovernedPaperEnvelopeFit(blocked, observed, "member_usage_needs_a_decay_alert_proven_absent")
        if usage_exact:
            return GovernedPaperEnvelopeFit(passed, observed, "member_usage_within_its_weight_times_nav")
        return GovernedPaperEnvelopeFit(blocked, observed, "usage_not_proven_exactly")
    if eligibility is GovernedPaperAllocationEligibility.INCUBATION_MEMBER:
        if usage_lower is not None and usage_lower > GOVERNED_PAPER_INCUBATION_EXPOSURE_FRACTION * nav:
            return GovernedPaperEnvelopeFit(fail, observed, "incubation_member_usage_above_0_08_of_nav")
        if usage_exact:
            excepted = GovernedPaperEnvelopeFitStatus.COLD_START_EXCEPTED
            return GovernedPaperEnvelopeFit(excepted, observed, "incubation_member_usage_within_0_08_of_nav")
        return GovernedPaperEnvelopeFit(blocked, observed, "usage_not_proven_exactly")
    if usage_lower is None:
        return GovernedPaperEnvelopeFit(blocked, observed, "usage_unavailable")
    if eligibility is GovernedPaperAllocationEligibility.MEMBER:
        return GovernedPaperEnvelopeFit(blocked, observed, "member_weight_unproven")
    return GovernedPaperEnvelopeFit(blocked, observed, "eligibility_unknown_and_usage_within_0_40_of_nav")


__all__ = [
    "GOVERNED_PAPER_ALLOCATION_CAP",
    "GOVERNED_PAPER_ALLOCATION_CONTRACT_ID",
    "GOVERNED_PAPER_ALLOCATION_DECIDED_TIMELINE_SCHEMA",
    "GOVERNED_PAPER_ALLOCATION_DE_WEIGHT",
    "GOVERNED_PAPER_ALLOCATION_EDGE_STATE_REASON",
    "GOVERNED_PAPER_ALLOCATION_FLOOR",
    "GOVERNED_PAPER_ALLOCATION_GOVERNED_READING_REASON",
    "GOVERNED_PAPER_ALLOCATION_HIDDEN_DISABLE_REASON",
    "GOVERNED_PAPER_ALLOCATION_MAX_ACTIVE_EDGES",
    "GOVERNED_PAPER_ALLOCATION_NON_CLAIM_FLAGS",
    "GOVERNED_PAPER_ALLOCATION_OTHER_SLEEVE_REASON",
    "GOVERNED_PAPER_ALLOCATION_TIMELINE_SCHEMA",
    "GovernedPaperAllocationActivation",
    "GovernedPaperAllocationCandidate",
    "GovernedPaperAllocationDecayAlert",
    "GovernedPaperAllocationDecidedCandidate",
    "GovernedPaperAllocationDecision",
    "GovernedPaperAllocationEligibility",
    "GovernedPaperAllocationError",
    "GovernedPaperAllocationReading",
    "GovernedPaperAllocationRebalance",
    "GovernedPaperAllocationResult",
    "GovernedPaperAllocationSegment",
    "GovernedPaperAllocationStatus",
    "GovernedPaperAllocationTimeline",
    "GovernedPaperAllocationWeight",
    "GovernedPaperDecidedAllocationTimeline",
    "GovernedPaperEnvelopeFit",
    "GovernedPaperEnvelopeFitStatus",
    "derive_governed_paper_allocation",
    "derive_governed_paper_allocation_timeline",
    "derive_governed_paper_decided_allocation",
    "derive_governed_paper_decided_allocation_timeline",
    "evaluate_governed_paper_envelope_fit",
    "governed_paper_allocation_limit",
    "governed_paper_allocation_rational",
    "governed_paper_allocation_reading_at",
    "governed_paper_allocation_timeline_digest",
    "governed_paper_allocation_timeline_prefix_digest",
    "governed_paper_allocation_timeline_to_dict",
    "governed_paper_bounded_projection",
]
