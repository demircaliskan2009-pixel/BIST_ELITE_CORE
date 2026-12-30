"""Versioned protective position-management policy (PROTECTIVE_POSITION_LIFECYCLE_V1).

PRDV4 §1.9 "Position Management for Funding Trades" as ONE versioned, digest-bound policy that the one economics
engine (``historical_execution_economics``) applies identically to the historical backtest and to governed paper:

* maximum holding period: a close-only protective obligation at exactly 24 h after the first FLAT -> non-zero executed
  fill of an excursion. Adding to or reducing the excursion never moves that anchor;
* mandatory stop: ``1.5 x ATR_4h`` from the excursion's opening fill price, with ATR_4h by the human-approved DEC-7
  method (``WILDER_ATR_14_EXACT_OVER_THE_FULL_CONTIGUOUS_RUN_V1``: the exact Wilder recurrence from the seed of the
  contiguous run through every later true range) over an authenticated ``HistoricalOhlcBarArchive``, read at the
  decision instant of the opening intent. A PIT-visible mark at or beyond the stop (LONG: at or below, SHORT: at or
  above) triggers the close-only obligation; a trigger is never a fill;
* time-decay stop: PRDV4 asks for a 20% tightening every 8 h. Its exact reading is DEC-9 (see below).

Rule identities and PRDV4 doctrine values are code-defined and committed by ``POSITION_MANAGEMENT_RULE_SET_DIGEST``;
the builder copies them into every policy and the verifier refuses any other value. The governed caller inputs have
no default: the instrument, the OHLC price semantics the ATR reads, the maximum age of the latest ATR bar and the
stop-tightening method.

Method authority. Every method id this module implements carries its authority:

* ``PRDV4_DOCTRINE``: the published 24 h, 1.5 x ATR_4h, 20% and 8 h values;
* ``HUMAN_AUTHORIZED``: DEC-7, the exact Wilder ATR(14) recurrence (the mean of the first 14 true ranges, then every
  later true range of the contiguous run), approved by the human for this contract. Where the method has no reading
  (warmup, a gap, a stale bar, a value without a positive scale-18 rendering) it is unavailable and the entry is
  refused: a fail-closed boundary, never another ATR;
* ``CONTRACT_SPECIFIED``: the engineering of this contract under DEC-1 and its invariants, namely the PIT mark trigger
  and the close-only standing obligation executed by the unchanged fill model. A standing obligation waits for the
  first eligible book: ``max_execution_delay_ns`` bounds the staleness of a decision intent, and a close-only
  obligation never goes stale;
* ``HUMAN_APPROVAL_REQUIRED`` (DEC-9): the controller's proposed reading of the time-decay stop
  (``PRDV4_1_9_TIGHTEN_GEOMETRIC_0_8_PER_COMPLETE_8H_FROM_FIRST_OPEN_FILL_V1``: after k complete 8 h periods since the
  first opening fill the distance is ``d0 x 0.8^k``, it never loosens, and the 24 h maximum hold stays independent).
  The repository records interpretations of PRDV4 methods as human-authorized readings by method id
  (``edge_factory_design.md`` section 1a), and no human has authorized this one. It is executed only under a
  ``TEST_ONLY_SYNTHETIC`` approval, which is always surfaced as synthetic. A ``HUMAN_GOVERNANCE`` approval of a policy
  that applies it never advances;
* ``TIGHTENING_NOT_APPLIED_PENDING_DEC9``: the stop keeps its initial distance and no tightening is claimed.

A policy that does not apply the time-decay stop is never §1.9-complete. Under either choice the paper entry gate keeps
FB-STOP-TIGHTENING blocked (``governed_paper_entry_safety``).

Policy v2 (``S1_INTEGRATED_RISK_AND_SYSTEM_SAFETY_CLOSURE_V1``; ``build_historical_position_management_policy_v2``) adds
the PRDV4 §1.27 / §8.3 INTRADAY initial stop to the same policy, as the human-approved interpretation CL2-10 of
``S1_COMPLETE_ENTRY_METHODOLOGY_DECISION_V1`` r2 reads it: the §1.27/§8.3 stop applies to the Family B INTRADAY horizon
and the nearer stop binds.

* The initial stop is ``1.5%`` from the excursion's opening fill price (PRDV4 doctrine: §1.27 "stop-loss from entry",
  INTRADAY 1.5%; §8.3 "initial stop (per-horizon)", INTRA 1.5%), on the same basis as the §1.9 stop.
* The two stops are separate: at every milestone the effective distance is the lesser of the ATR distance and the
  initial distance, and the stop in force is the one that lies nearer the basis. The DEC-9 reading, where a policy applies
  it, tightens the §1.9 ATR distance alone; the initial distance never moves. Both distances are non-increasing, so the
  stop never loosens.
* The trigger, the close-only standing obligation and the fill model are the v1 rules. The ATR stays mandatory: an entry
  without a DEC-7 reading is refused exactly as under v1. The effective distance never exceeds 1.5% of the basis, so the
  stop in force of a LONG excursion is always positive and the v1 refusal of a non-positive LONG stop never applies.

A v1 policy, payload, digest and rule set stay byte-identical: a v1 payload never carries a v2 field.

Policy v3 (``S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1``; ``build_historical_position_management_policy_v3``) carries the
adopted unified protective doctrine V2 with its amendments A1 and A2
(``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md``): the policy v2 stop, always with the DEC-9 milestones,
plus the trailing stop of record T, and the reduction, full-closure, participation, impact, request-depth and splitting
values of records R and E. ``HistoricalProtectiveMethod`` holds every one of those numbers, so each lives in this one
digest-bound artifact; the engine and the independent verifier read them from the verified policy, never from a caller.

The human decided those methods, and no human approved this artifact for production (OD-11). Its method ids therefore stay
``HUMAN_APPROVAL_REQUIRED``: a policy v3 runs only under a ``TEST_ONLY_SYNTHETIC`` approval, and a ``HUMAN_GOVERNANCE``
approval of one never advances. v1 and v2 policies, payloads, digests and rule sets stay byte-identical.

``HistoricalPositionManagementApproval`` binds the exact policy digest, the rule-set digest, the instrument, the
authenticated StrategySpec digest and the adopted OHLC source declaration digest. Matching is decided by the consumer
(the economics result). Deterministic and pure: no IO, clock, randomness, network or environment. It proves no edge,
profitability, venue fact or readiness.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction

from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    EdgeEvidenceVerification,
    edge_canonical_json,
    edge_is_hex64,
    edge_payload_digest,
    edge_scope_violation,
    edge_sha256_text,
    verify_edge_artifact_total,
)
from crypto_core.validation.historical_execution_economics_policy import (
    HistoricalExecutionApprovalKind,
    historical_execution_render_amount,
    historical_execution_wire_int_is_valid,
)
from crypto_core.validation.historical_ohlc_bar_archive import WILDER_ATR_METHOD_ID, HistoricalOhlcPriceSemantics

_SCHEMA_VERSION = "historical-position-management-policy.v1"
# Policy v2: the v1 policy with the PRDV4 §1.27/§8.3 INTRADAY initial stop (CL2-10, the nearer stop binds).
_SCHEMA_VERSION_V2 = "historical-position-management-policy.v2"
# Policy v3: policy v2 with the DEC-9 milestones always applied and the adopted unified protective method (records T, R, E).
_SCHEMA_VERSION_V3 = "historical-position-management-policy.v3"
_PREFIX = "historical_position_management_policy"
_DIGEST_FIELD = "policy_digest"
_HOUR_NS = 3_600_000_000_000
_INSTRUMENT_EXTRA_CHARS = frozenset("-_./:")

MAX_HOLD_RULE_V1 = "PRDV4_1_9_MAX_HOLD_24H_FROM_FIRST_OPEN_FILL_V1"
STOP_RULE_V1 = "PRDV4_1_9_STOP_1_5_ATR_4H_FROM_OPENING_FILL_PRICE_V1"
STOP_TRIGGER_RULE_V1 = "PIT_VISIBLE_MARK_AT_OR_BEYOND_THE_STOP_V1"
PROTECTIVE_EXECUTION_RULE_V1 = "CLOSE_ONLY_STANDING_OBLIGATION_ENGINE_FILL_MODEL_V1"
EVENT_PRIORITY_RULE_V1 = "funding_then_protective_then_decision_then_fill_then_valuation_v1"
RE_ENTRY_RULE_V1 = "fresh_entry_admission_after_a_protective_close_v1"
TIGHTENING_DEC9_READING_V1 = "PRDV4_1_9_TIGHTEN_GEOMETRIC_0_8_PER_COMPLETE_8H_FROM_FIRST_OPEN_FILL_V1"
TIGHTENING_NOT_APPLIED_PENDING_DEC9 = "TIGHTENING_NOT_APPLIED_PENDING_DEC9"
# Policy v2 only: the §1.27/§8.3 INTRADAY initial stop and the CL2-10 binding rule.
INITIAL_STOP_RULE_V1 = "PRDV4_1_27_8_3_INTRADAY_INITIAL_STOP_1_5PCT_FROM_OPENING_FILL_PRICE_V1"
STOP_BINDING_RULE_V1 = "CL2_10_THE_NEARER_OF_THE_INITIAL_STOP_AND_THE_ATR_STOP_BINDS_V1"
INITIAL_STOP_HORIZON = "INTRADAY"  # PRDV4 §1.27: Funding (B) is an INTRADAY edge family
# Policy v3 only: the three human decision records the unified protective doctrine V2 (A1, A2) adopts.
TRAILING_STOP_METHOD_V1 = "S1_TRAILING_STOP_METHOD_DECISION_V1_R1"
PROTECTIVE_REDUCTION_METHOD_V1 = "S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1_R1"
PROTECTIVE_EXIT_METHOD_V1 = "S1_PROTECTIVE_EXIT_METHOD_DECISION_V1_R1"

# PRDV4 §1.9 doctrine values: published, never governed parameters.
MAX_HOLD_NS = 24 * _HOUR_NS
STOP_ATR_MULTIPLE = Fraction(3, 2)
ATR_INTERVAL_NS = 4 * _HOUR_NS
ATR_PERIOD = 14
TIGHTENING_PERIOD_NS = 8 * _HOUR_NS
TIGHTENING_FACTOR = Fraction(4, 5)
# PRDV4 §1.27 INTRADAY "stop-loss from entry" and §8.3 "initial stop (per-horizon)" INTRA: 1.5% (policy v2 only).
INITIAL_STOP_FRACTION = Fraction(3, 200)


class PositionManagementMethodAuthority(str, Enum):
    PRDV4_DOCTRINE = "PRDV4_DOCTRINE"
    HUMAN_AUTHORIZED = "HUMAN_AUTHORIZED"
    CONTRACT_SPECIFIED = "CONTRACT_SPECIFIED"
    HUMAN_APPROVAL_REQUIRED = "HUMAN_APPROVAL_REQUIRED"
    NOT_APPLIED = "NOT_APPLIED"


POSITION_MANAGEMENT_METHOD_AUTHORITY: dict[str, PositionManagementMethodAuthority] = {
    MAX_HOLD_RULE_V1: PositionManagementMethodAuthority.PRDV4_DOCTRINE,
    STOP_RULE_V1: PositionManagementMethodAuthority.PRDV4_DOCTRINE,
    WILDER_ATR_METHOD_ID: PositionManagementMethodAuthority.HUMAN_AUTHORIZED,
    STOP_TRIGGER_RULE_V1: PositionManagementMethodAuthority.CONTRACT_SPECIFIED,
    PROTECTIVE_EXECUTION_RULE_V1: PositionManagementMethodAuthority.CONTRACT_SPECIFIED,
    TIGHTENING_DEC9_READING_V1: PositionManagementMethodAuthority.HUMAN_APPROVAL_REQUIRED,
    TIGHTENING_NOT_APPLIED_PENDING_DEC9: PositionManagementMethodAuthority.NOT_APPLIED,
}
_TIGHTENING_METHODS = (TIGHTENING_DEC9_READING_V1, TIGHTENING_NOT_APPLIED_PENDING_DEC9)


def _render(value: Fraction) -> str:
    rendered = historical_execution_render_amount(value)
    if rendered is None:  # pragma: no cover - code constants are representable
        raise ValueError("position management constant unrepresentable")
    return rendered


POSITION_MANAGEMENT_RULE_SET: dict[str, object] = {
    "rule_set_id": "historical-position-management.v1",
    "contract_id": "PROTECTIVE_POSITION_LIFECYCLE_V1",
    "authorities": ["PRDV4 §1.9", "DEC-1 protective close-only authority", "DEC-7 Wilder ATR(14)"],
    "max_hold_rule_id": MAX_HOLD_RULE_V1,
    "max_hold_ns": MAX_HOLD_NS,
    "max_hold_anchor": "first_flat_to_nonzero_executed_fill_of_the_excursion",
    "stop_rule_id": STOP_RULE_V1,
    "stop_atr_multiple": _render(STOP_ATR_MULTIPLE),
    "stop_basis": "executed_price_of_the_opening_fill",
    "stop_atr_instant": "decision_instant_of_the_opening_intent",
    "atr_method_id": WILDER_ATR_METHOD_ID,
    "atr_interval_ns": ATR_INTERVAL_NS,
    "atr_period": ATR_PERIOD,
    "stop_trigger_rule_id": STOP_TRIGGER_RULE_V1,
    "stop_trigger_observations": "every_mark_visibility_after_the_open_and_every_tightening_milestone",
    "tightening_methods": list(_TIGHTENING_METHODS),
    "tightening_period_ns": TIGHTENING_PERIOD_NS,
    "tightening_factor": _render(TIGHTENING_FACTOR),
    "protective_execution_rule_id": PROTECTIVE_EXECUTION_RULE_V1,
    "event_priority_rule_id": EVENT_PRIORITY_RULE_V1,
    "re_entry_rule_id": RE_ENTRY_RULE_V1,
    "method_authority": {key: value.value for key, value in sorted(POSITION_MANAGEMENT_METHOD_AUTHORITY.items())},
}
POSITION_MANAGEMENT_RULE_SET_DIGEST = edge_sha256_text(edge_canonical_json(POSITION_MANAGEMENT_RULE_SET))
POSITION_MANAGEMENT_RULE_SET_ID = str(POSITION_MANAGEMENT_RULE_SET["rule_set_id"])

# Policy v2: every v1 method keeps its authority; the 1.5% value is PRDV4 doctrine and the binding rule is the human's
# construction approval CL2-10 (S1_COMPLETE_ENTRY_METHODOLOGY_DECISION_V1 r2). The v1 table above is never extended, so
# the v1 rule set and its digest stay byte-identical.
POSITION_MANAGEMENT_V2_METHOD_AUTHORITY: dict[str, PositionManagementMethodAuthority] = {
    **POSITION_MANAGEMENT_METHOD_AUTHORITY,
    INITIAL_STOP_RULE_V1: PositionManagementMethodAuthority.PRDV4_DOCTRINE,
    STOP_BINDING_RULE_V1: PositionManagementMethodAuthority.HUMAN_AUTHORIZED,
}
POSITION_MANAGEMENT_V2_RULE_SET: dict[str, object] = {
    **POSITION_MANAGEMENT_RULE_SET,
    "rule_set_id": "historical-position-management.v2",
    "contract_id": "S1_INTEGRATED_RISK_AND_SYSTEM_SAFETY_CLOSURE_V1",
    "authorities": [
        "PRDV4 §1.9",
        "DEC-1 protective close-only authority",
        "DEC-7 Wilder ATR(14)",
        "PRDV4 §1.27 INTRADAY stop-loss from entry",
        "PRDV4 §8.3 initial stop per horizon",
        "CL2-10 S1_COMPLETE_ENTRY_METHODOLOGY_DECISION_V1 r2: the nearer stop binds",
    ],
    "initial_stop_rule_id": INITIAL_STOP_RULE_V1,
    "initial_stop_horizon": INITIAL_STOP_HORIZON,
    "initial_stop_fraction": _render(INITIAL_STOP_FRACTION),
    "initial_stop_basis": "executed_price_of_the_opening_fill",
    "stop_binding_rule_id": STOP_BINDING_RULE_V1,
    "stop_binding": "at_every_milestone_the_effective_distance_is_the_lesser_of_the_atr_distance_and_the_initial_distance",
    "stop_binding_tightening": "the_dec9_reading_tightens_the_atr_distance_alone_and_the_initial_distance_never_moves",
    "method_authority": {key: value.value for key, value in sorted(POSITION_MANAGEMENT_V2_METHOD_AUTHORITY.items())},
}
POSITION_MANAGEMENT_V2_RULE_SET_DIGEST = edge_sha256_text(edge_canonical_json(POSITION_MANAGEMENT_V2_RULE_SET))
POSITION_MANAGEMENT_V2_RULE_SET_ID = str(POSITION_MANAGEMENT_V2_RULE_SET["rule_set_id"])


class HistoricalProtectiveObligationKind(str, Enum):
    """The six v2 obligation kinds, in the order one protective transition processes their triggers (CO-4)."""

    KS4_FLATTEN = "KS4_FLATTEN"
    SS4_FLATTEN = "SS4_FLATTEN"
    KS3_CLOSE = "KS3_CLOSE"
    SS3_CLOSE = "SS3_CLOSE"
    KS2_REDUCE = "KS2_REDUCE"
    SS2_REDUCE = "SS2_REDUCE"


class HistoricalProtectiveMissReason(str, Enum):
    """Why a deadline was missed, in the order the record names one of several true causes (EX-10).

    ``CAP_UNPROVEN`` has two places: the first one for a nonurgent obligation, the second one (directly before
    ``ENGINE_UNREPRESENTABLE``) for the integrity class. ``HISTORICAL_PROTECTIVE_MISS_REASON_ORDER`` states both.
    """

    POSITION_UNPROVEN = "POSITION_UNPROVEN"
    V1_PRECEDENCE = "V1_PRECEDENCE"
    CAP_UNPROVEN = "CAP_UNPROVEN"
    INTEGRITY_UNPROVEN = "INTEGRITY_UNPROVEN"
    AUTHORITY_UNPROVEN = "AUTHORITY_UNPROVEN"
    BOOK_UNAVAILABLE = "BOOK_UNAVAILABLE"
    CAP_BINDING = "CAP_BINDING"
    IMPACT_PAUSE = "IMPACT_PAUSE"
    ENGINE_UNREPRESENTABLE = "ENGINE_UNREPRESENTABLE"


HISTORICAL_PROTECTIVE_INTEGRITY_KINDS = (
    HistoricalProtectiveObligationKind.KS4_FLATTEN,
    HistoricalProtectiveObligationKind.SS4_FLATTEN,
)
HISTORICAL_PROTECTIVE_CLOSURE_KINDS = (
    HistoricalProtectiveObligationKind.KS3_CLOSE,
    HistoricalProtectiveObligationKind.SS3_CLOSE,
)
HISTORICAL_PROTECTIVE_REDUCTION_KINDS = (
    HistoricalProtectiveObligationKind.KS2_REDUCE,
    HistoricalProtectiveObligationKind.SS2_REDUCE,
)
HISTORICAL_PROTECTIVE_NONURGENT_KINDS = (*HISTORICAL_PROTECTIVE_CLOSURE_KINDS, *HISTORICAL_PROTECTIVE_REDUCTION_KINDS)
# The seven accepted reasons keep their relative order (governed_paper_protective_ledger rule v2). The construction places
# the two that the accepted build never records after a missing book and before the reason that is left when nothing else is
# proven, so a cap that binds is named before it whether or not a gate also supplies it.
HISTORICAL_PROTECTIVE_MISS_REASON_ORDER = (
    "POSITION_UNPROVEN",
    "V1_PRECEDENCE",
    "CAP_UNPROVEN_nonurgent",
    "INTEGRITY_UNPROVEN",
    "AUTHORITY_UNPROVEN",
    "BOOK_UNAVAILABLE",
    "CAP_BINDING_nonurgent",
    "IMPACT_PAUSE_nonurgent",
    "CAP_UNPROVEN_integrity",
    "ENGINE_UNREPRESENTABLE",
)


class HistoricalPositionManagementPolicyError(EdgeArtifactError):
    """Malformed input or a value outside the code-defined rule set: a policy is never represented over it."""


@dataclass(frozen=True)
class HistoricalProtectiveMethod:
    """Every number of the adopted unified protective doctrine (policy v3 only), code-defined and digest-bound.

    Ratios are exact decimals and instants integer nanoseconds. Every comparison with ``splitting_parent_ratio``,
    ``market_volume_parent_ratio``, ``request_depth_fraction`` and ``impact_pause_ratio`` is strict.
    """

    trailing_method_id: str
    reduction_method_id: str
    exit_method_id: str
    # record T: the milestones of the ATR distance and the risk-state factors on the normal trailing width
    tightening_milestones: int
    kill_switch_width_level: int
    kill_switch_width_factor: str
    system_state_1_width_factor: str
    system_state_2_width_factor: str
    # record R: the reduction targets and the INTRADAY full-closure deadlines
    reduction_fraction: str
    system_state_2_reduction_period_ns: int
    kill_switch_3_deadline_ns: int
    system_state_3_deadline_ns: int
    # HD-04, HC-11f and PE-1 as record R extends them: participation and impact
    adv_day_count: int
    participation_rate: str
    participation_rate_crisis_or_unknown: str
    market_volume_parent_ratio: str
    impact_pause_ratio: str
    impact_pause_ns: int
    # record E: the strict request bound, the retry after an unusable book, and the splitting gate
    request_depth_fraction: str
    request_depth_band_ratio: str
    unusable_book_retry_ns: int
    splitting_parent_ratio: str
    compliant_splitting_construction: str  # "" while none is proven (OD-5)


@dataclass(frozen=True)
class HistoricalPositionManagementPolicy:
    """One versioned protective position-management policy; ``policy_digest`` covers every other field."""

    schema_version: str
    policy_id: str
    policy_version: str
    instrument: str
    rule_set_id: str
    rule_set_digest: str
    max_hold_rule_id: str
    max_hold_ns: int
    stop_rule_id: str
    stop_atr_multiple: str
    atr_method_id: str
    atr_interval_ns: int
    atr_period: int
    atr_bar_price_semantics: HistoricalOhlcPriceSemantics
    atr_max_bar_age_ns: int
    stop_trigger_rule_id: str
    stop_tightening_method_id: str
    stop_tightening_period_ns: int
    stop_tightening_factor: str
    protective_execution_rule_id: str
    event_priority_rule_id: str
    re_entry_rule_id: str
    policy_digest: str
    # Policy v2 only (the §1.27/§8.3 INTRADAY initial stop, CL2-10): empty on v1, and a v1 payload never carries them.
    initial_stop_rule_id: str = ""
    initial_stop_horizon: str = ""
    initial_stop_fraction: str = ""
    stop_binding_rule_id: str = ""
    # Policy v3 only (records T, R and E): None on v1 and v2, whose payloads never carry it.
    protective_method: HistoricalProtectiveMethod | None = None


_V2_FIELDS = ("initial_stop_rule_id", "initial_stop_horizon", "initial_stop_fraction", "stop_binding_rule_id")
_V3_FIELDS = ("protective_method",)
_INITIAL_STOP_SCHEMAS = (_SCHEMA_VERSION_V2, _SCHEMA_VERSION_V3)


@dataclass(frozen=True)
class HistoricalPositionManagementApproval:
    """Governance approval of one exact policy for one strategy, instrument and adopted OHLC source."""

    approval_reference: str
    approval_digest: str
    approval_kind: HistoricalExecutionApprovalKind
    approved_policy_digest: str
    approved_rule_set_digest: str
    approved_instrument: str
    approved_strategy_spec_digest: str
    approved_ohlc_source_digest: str


# --- helpers -----------------------------------------------------------------------------------------------------------


def _reason(code: str) -> str:
    return f"{_PREFIX}:{code}"


def _fail(code: str) -> HistoricalPositionManagementPolicyError:
    return HistoricalPositionManagementPolicyError(_reason(code))


def _require_text(value: object, field_name: str) -> str:
    if (
        type(value) is not str
        or value == ""
        or len(value) > 256
        or value != value.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise _fail(f"{field_name}_invalid")
    violation = edge_scope_violation(value)
    if violation is not None:
        raise _fail(f"{violation}:{field_name}")
    return value


def _require_instrument(value: object, field_name: str) -> str:
    if type(value) is not str or not value or len(value) > 64 or not (value[0].isascii() and value[0].isalnum()):
        raise _fail(f"{field_name}_invalid")
    if any(not (char.isascii() and (char.isalnum() or char in _INSTRUMENT_EXTRA_CHARS)) for char in value):
        raise _fail(f"{field_name}_invalid")
    return _require_text(value, field_name)


def _require_hex64(value: object, field_name: str) -> str:
    if not edge_is_hex64(value):
        raise _fail(f"{field_name}_invalid")
    return value  # type: ignore[return-value]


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


def _policy_payload(policy: object) -> dict[str, object]:
    """The wire payload of one policy: a v1 policy carries exactly its accepted v1 fields, a v2 policy its v2 fields.

    A policy that holds a non-empty field of a later schema is never serialized (``ValueError``): a later rule never hides
    behind an earlier payload.
    """

    payload = _to_payload(policy)
    schema = getattr(policy, "schema_version", None)
    absent = () if schema in _INITIAL_STOP_SCHEMAS else tuple((name, "") for name in _V2_FIELDS)
    if schema != _SCHEMA_VERSION_V3:
        absent = (*absent, *((name, None) for name in _V3_FIELDS))
    for name, empty in absent:
        if payload[name] != empty:
            raise ValueError(_reason(f"legacy_schema_carries_an_extension_field:{name}"))
        del payload[name]
    return payload


# --- policy v3: the unified protective method (records T, R and E) -----------------------------------------------------

_MINUTE_NS = 60_000_000_000

HISTORICAL_PROTECTIVE_METHOD = HistoricalProtectiveMethod(
    trailing_method_id=TRAILING_STOP_METHOD_V1,
    reduction_method_id=PROTECTIVE_REDUCTION_METHOD_V1,
    exit_method_id=PROTECTIVE_EXIT_METHOD_V1,
    tightening_milestones=2,
    kill_switch_width_level=1,
    kill_switch_width_factor=_render(Fraction(3, 4)),
    system_state_1_width_factor=_render(Fraction(17, 20)),
    system_state_2_width_factor=_render(Fraction(1, 2)),
    reduction_fraction=_render(Fraction(1, 2)),
    system_state_2_reduction_period_ns=30 * _MINUTE_NS,
    kill_switch_3_deadline_ns=30 * _MINUTE_NS,
    system_state_3_deadline_ns=15 * _MINUTE_NS,
    adv_day_count=30,
    participation_rate=_render(Fraction(1, 50)),
    participation_rate_crisis_or_unknown=_render(Fraction(1, 100)),
    market_volume_parent_ratio=_render(Fraction(1, 20)),
    impact_pause_ratio=_render(Fraction(1, 100)),
    impact_pause_ns=5 * _MINUTE_NS,
    request_depth_fraction=_render(Fraction(1, 50)),
    request_depth_band_ratio=_render(Fraction(1, 2000)),
    unusable_book_retry_ns=_MINUTE_NS // 2,
    splitting_parent_ratio=_render(Fraction(1, 100)),
    compliant_splitting_construction="",
)
_NONURGENT = [kind.value for kind in HISTORICAL_PROTECTIVE_NONURGENT_KINDS]
_INTEGRITY = [kind.value for kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS]
_V1_CLASSES = ["STOP", "MAX_HOLD"]

# The human decided the three methods, not this artifact: production use of a policy v3 needs its own approval (OD-11).
POSITION_MANAGEMENT_V3_METHOD_AUTHORITY: dict[str, PositionManagementMethodAuthority] = {
    **POSITION_MANAGEMENT_V2_METHOD_AUTHORITY,
    TRAILING_STOP_METHOD_V1: PositionManagementMethodAuthority.HUMAN_APPROVAL_REQUIRED,
    PROTECTIVE_REDUCTION_METHOD_V1: PositionManagementMethodAuthority.HUMAN_APPROVAL_REQUIRED,
    PROTECTIVE_EXIT_METHOD_V1: PositionManagementMethodAuthority.HUMAN_APPROVAL_REQUIRED,
}
POSITION_MANAGEMENT_V3_RULE_SET: dict[str, object] = {
    **POSITION_MANAGEMENT_V2_RULE_SET,
    "rule_set_id": "historical-position-management.v3",
    "contract_id": "S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1",
    "authorities": [
        *POSITION_MANAGEMENT_V2_RULE_SET["authorities"],  # type: ignore[misc]
        "s1_unified_protective_doctrine_adoption_v2: records T, R and E with the amendments A1 and A2",
        "s1_hd04_pe1_method_doctrine_adoption_v1: HD-04 and PE-1",
        "PRDV4 §1.12 Mechanism 2 with its scoped STOP and MAX_HOLD exception, §1.19, §1.25, §1.27, §1.29, §7.2",
    ],
    "tightening_methods": [TIGHTENING_DEC9_READING_V1],
    "protective_method": _to_payload(HISTORICAL_PROTECTIVE_METHOD),
    "stop": {
        "opening_inputs": "opening_fill_price_opening_instant_and_atr_reading_fixed_for_the_excursion",
        "normal_width": "lesser_of_the_atr_distance_and_the_initial_distance_at_the_opening",
        "favourable_reference": "opening_price_then_the_best_eligible_mark_of_the_excursion_for_the_direction_held",
        "eligible_mark": "authenticated_positive_of_the_instrument_visible_and_fresh_at_the_evaluation_and_observed_"
        "strictly_after_the_opening",
        "marks_of_one_event_time": "ordered_by_their_native_sequence_two_contents_of_one_sequence_refuse_the_dataset",
        "width_in_force": "least_of_initial_distance_decayed_atr_distance_and_each_state_factor_times_the_normal_width",
        "state_factors": "each_applies_to_the_normal_width_alone_never_to_another_factor",
        "state_in_force": "the_highest_lower_bound_proven_in_a_phase_the_transition_covers_then_what_is_still_proven",
        "unproven_state": "contributes_no_factor_removes_no_tightening_and_proves_no_health",
        "effective_stop": "nearest_of_previous_stop_initial_stop_atr_stop_and_trailing_stop_never_loosened",
        "evaluation_order": ["visible_facts", "favourable_reference_and_components", "effective_stop", "trigger_test"],
        "trigger": "current_mark_at_or_beyond_the_effective_stop_raises_the_accepted_stop_obligation",
        "end": "verified_zero_position_only",
    },
    "coordinates": {
        "transitions_of_one_nanosecond": ["protective_phase", "after_the_fills"],
        "proof_acts_in": "the_first_transition_after_the_phase_that_made_it_available",
        "timestamp_only_proof": {
            "acts": "after_the_fills_of_its_nanosecond",
            "nonurgent_child": "none_is_derived_there_before_it_acts_and_none_executes_there_if_it_starts_a_reference",
            "parent_quantity": "unproven_where_a_fill_shares_that_nanosecond",
            "closed_quantity": "where_it_opens_the_schedule_only_the_fills_proven_to_follow_it",
        },
        "transition_order": [
            "preceding_fill_outcomes",
            "stop_and_max_hold",
            *[kind.value for kind in HistoricalProtectiveObligationKind],
            "at_most_one_attempt",
            "deadlines",
            "exposure_increases_refused",
        ],
        "within_a_kind": "ascending_trigger_proof_digest",
    },
    "reduction": {
        "KS2_REDUCE": "half_of_the_anchor_quantity_at_once_without_a_deadline",
        "SS2_REDUCE": "straight_line_to_half_of_the_anchor_quantity_over_the_reduction_period_which_ends_at_its_deadline",
        "combination": "larger_target_never_the_sum",
        "opens_only_when": "no_v1_obligation_is_outstanding_and_no_full_closure_obligation_is_open",
        "covered_trigger": "recorded_with_its_proof_and_the_covering_obligations_opens_nothing_then_or_later",
        "anchor": "position_after_every_fill_that_precedes_the_opening_never_moved",
    },
    "full_closure": {
        "deadlines": "each_from_its_own_opening_the_earliest_open_one_paces_the_target",
        "opened_by_a_reduction": "binds_instant_closed_quantity_and_remaining_quantity_once_at_the_first_full_closure",
        "target": "straight_line_over_the_remaining_quantity_to_the_earliest_deadline_all_of_it_from_then_on",
        "demand": "larger_of_both_targets_less_the_verified_closed_quantity",
        "integrity_class": "whole_remaining_position",
        "v1_obligations": "stay_off_the_schedule_and_block_every_other_attempt_while_outstanding",
    },
    "participation": {
        "references": "the_anchor_and_when_a_reduction_opened_the_schedule_the_first_full_closure",
        "reference_adv": "mean_of_the_completed_utc_days_before_the_reference_frozen_there_and_strictly_positive",
        "time_cap": "rate_times_adv_times_elapsed_share_of_a_day_only_while_ks3_close_is_open",
        "volume_cap": "rate_times_complete_market_volume_since_the_reference_only_if_parent_gt_ratio_times_adv",
        "consumption": "every_v2_child_fill_since_the_anchor_once_shared_by_both_references",
        "rate": "full_only_while_a_liquidity_state_other_than_crisis_is_proven",
        "unproven": "an_unproven_applicable_cap_or_applicability_refuses_the_nonurgent_child",
        "impact": "fill_vwap_against_the_mid_of_the_decision_book_strictly_above_the_ratio_pauses_missing_evidence_blocks",
    },
    "request": {
        "whole_remaining_position": [*_V1_CLASSES, *_INTEGRITY],
        "least_of_demand_remainder_and_caps": _NONURGENT,
        "grid": "truncated_toward_zero_a_strict_bound_stays_strict",
        "strict_bound": "requested_quantity_lt_fraction_times_alpha_ctr_times_depth_within_the_band_of_mid",
        "strict_bound_gates": _NONURGENT,
        "strict_bound_instants": ["decision", "execution"],
        "strict_bound_never_gates": [*_V1_CLASSES, *_INTEGRITY],
        "strict_bound_answers": {
            "PASS": "strictly_below_a_proven_bound",
            "FAIL": "at_or_above_the_bound_of_a_complete_depth_while_the_ctr_is_unknown_at_or_above_the_fraction_alone",
            "BLOCKED": "neither_is_proven",
        },
        "execution_admission": {
            "before_the_fill_model": ["protective_authority", "flatten_authority", "splitting_gate", "reference_order"],
            "after_the_book_tests_of_the_model": ["strict_bound"],
            "refused_or_pending": "never_judged_by_the_model_so_nothing_is_filled_charged_or_cancelled",
            "cancelled": "what_the_model_left_of_a_request_it_judged_a_rejected_book_leaves_all_of_it",
        },
        "execution_refusal": "typed_refusal_the_request_is_never_resized_the_next_child_only_from_a_strictly_later_coordinate",
        "class_of_an_attempt": "the_obligation_it_serves_until_its_outcome",
    },
    "splitting_gate": {
        "test": "parent_quantity_gt_ratio_times_frozen_adv_once_per_reference",
        "parents": ["anchor_quantity", "quantity_left_at_the_first_full_closure"],
        "binds": {
            "nonurgent_child_derivation": _NONURGENT,
            "nonurgent_child_execution_admission": _NONURGENT,
            "integrity_attempt_execution_admission": _INTEGRITY,
        },
        "undecided_for": _V1_CLASSES,
        "answered_by": "no_compliant_splitting_construction_is_proven",
        "unproven_operand": "blocks_like_a_gate_that_applies",
        "two_possible_parents": "are_an_unproven_operand_of_both_tests_whatever_each_of_them_would_answer",
    },
    "missed_deadline": {
        "half_target": "judged_by_the_fills_at_or_before_the_deadline_against_half_of_the_anchor_quantity",
        "full_closure": "judged_by_the_remaining_exposure",
        "tested": "at_the_first_injected_instant_at_or_after_the_deadline_after_that_instants_fills_and_triggers",
        "causes_asked": "as_of_the_deadline",
        "permanent": "no_later_fill_trigger_or_discharge_changes_the_record",
        "caps_asked_by": "the_class_of_the_obligation_that_owns_the_deadline_never_another_open_obligation",
        "cap_binds_when": "proven_to_apply_every_operand_proven_and_its_most_is_less_than_what_was_still_owed",
        "reason_order": list(HISTORICAL_PROTECTIVE_MISS_REASON_ORDER),
        "every_true_cause": "recorded_with_its_evidence_beside_the_one_named",
        "reasons": {
            "POSITION_UNPROVEN": "the_fills_and_the_verified_position_disagree",
            "V1_PRECEDENCE": "a_stop_or_max_hold_obligation_is_outstanding",
            "CAP_UNPROVEN": "nonurgent_an_applicable_cap_or_gate_is_unproven_integrity_a_gate_is_unproven",
            "INTEGRITY_UNPROVEN": "no_book_independent_of_the_proven_threat",
            "AUTHORITY_UNPROVEN": "no_dec1_window_covers_the_deadline",
            "BOOK_UNAVAILABLE": "the_latest_resolved_attempt_found_no_usable_book_and_none_is_in_flight",
            "CAP_BINDING": "a_proven_cap_on_a_nonurgent_child_allows_less_than_what_was_owed",
            "IMPACT_PAUSE": "a_proven_impact_pause_covers_the_deadline",
            "ENGINE_UNREPRESENTABLE": "a_gate_is_proven_to_apply_and_no_compliant_construction_exists_or_nothing_else_is_"
            "proven_and_no_fill_at_the_deadline_instant_is_representable",
        },
    },
    "method_authority": {key: value.value for key, value in sorted(POSITION_MANAGEMENT_V3_METHOD_AUTHORITY.items())},
}
POSITION_MANAGEMENT_V3_RULE_SET_DIGEST = edge_sha256_text(edge_canonical_json(POSITION_MANAGEMENT_V3_RULE_SET))
POSITION_MANAGEMENT_V3_RULE_SET_ID = str(POSITION_MANAGEMENT_V3_RULE_SET["rule_set_id"])


_CODE_DEFINED: dict[str, object] = {
    "schema_version": _SCHEMA_VERSION,
    "rule_set_id": POSITION_MANAGEMENT_RULE_SET_ID,
    "rule_set_digest": POSITION_MANAGEMENT_RULE_SET_DIGEST,
    "max_hold_rule_id": MAX_HOLD_RULE_V1,
    "max_hold_ns": MAX_HOLD_NS,
    "stop_rule_id": STOP_RULE_V1,
    "stop_atr_multiple": _render(STOP_ATR_MULTIPLE),
    "atr_method_id": WILDER_ATR_METHOD_ID,
    "atr_interval_ns": ATR_INTERVAL_NS,
    "atr_period": ATR_PERIOD,
    "stop_trigger_rule_id": STOP_TRIGGER_RULE_V1,
    "stop_tightening_period_ns": TIGHTENING_PERIOD_NS,
    "stop_tightening_factor": _render(TIGHTENING_FACTOR),
    "protective_execution_rule_id": PROTECTIVE_EXECUTION_RULE_V1,
    "event_priority_rule_id": EVENT_PRIORITY_RULE_V1,
    "re_entry_rule_id": RE_ENTRY_RULE_V1,
}
# Policy v2: the v1 code-defined values with its own schema and rule set, and the initial stop's code-defined values.
_CODE_DEFINED_V2: dict[str, object] = {
    **_CODE_DEFINED,
    "schema_version": _SCHEMA_VERSION_V2,
    "rule_set_id": POSITION_MANAGEMENT_V2_RULE_SET_ID,
    "rule_set_digest": POSITION_MANAGEMENT_V2_RULE_SET_DIGEST,
    "initial_stop_rule_id": INITIAL_STOP_RULE_V1,
    "initial_stop_horizon": INITIAL_STOP_HORIZON,
    "initial_stop_fraction": _render(INITIAL_STOP_FRACTION),
    "stop_binding_rule_id": STOP_BINDING_RULE_V1,
}
_CODE_DEFINED_V3: dict[str, object] = {
    **_CODE_DEFINED_V2,
    "schema_version": _SCHEMA_VERSION_V3,
    "rule_set_id": POSITION_MANAGEMENT_V3_RULE_SET_ID,
    "rule_set_digest": POSITION_MANAGEMENT_V3_RULE_SET_DIGEST,
    "protective_method": HISTORICAL_PROTECTIVE_METHOD,
}
_CODE_DEFINED_BY_SCHEMA = {
    _SCHEMA_VERSION: _CODE_DEFINED,
    _SCHEMA_VERSION_V2: _CODE_DEFINED_V2,
    _SCHEMA_VERSION_V3: _CODE_DEFINED_V3,
}


def _assemble_policy(
    *,
    policy_id: object,
    policy_version: object,
    instrument: object,
    atr_bar_price_semantics: object,
    atr_max_bar_age_ns: object,
    stop_tightening_method_id: object,
    schema_version: object = _SCHEMA_VERSION,
) -> HistoricalPositionManagementPolicy:
    """The one policy assembly path, shared by the builders and the verifier (``schema_version`` selects the policy)."""

    defined = _CODE_DEFINED_BY_SCHEMA.get(schema_version) if type(schema_version) is str else None
    if defined is None:
        defined = _CODE_DEFINED  # an unknown schema never reproduces its own digest
    if defined is _CODE_DEFINED_V3 and stop_tightening_method_id != TIGHTENING_DEC9_READING_V1:
        raise _fail("stop_tightening_method_unsupported")

    if type(atr_bar_price_semantics) is not HistoricalOhlcPriceSemantics:
        raise _fail("atr_bar_price_semantics_invalid")
    if not historical_execution_wire_int_is_valid(atr_max_bar_age_ns, minimum=1):
        raise _fail("atr_max_bar_age_ns_invalid")
    if type(stop_tightening_method_id) is not str or stop_tightening_method_id not in _TIGHTENING_METHODS:
        raise _fail("stop_tightening_method_unsupported")
    seed = HistoricalPositionManagementPolicy(
        policy_id=_require_text(policy_id, "policy_id"),
        policy_version=_require_text(policy_version, "policy_version"),
        instrument=_require_instrument(instrument, "instrument"),
        atr_bar_price_semantics=atr_bar_price_semantics,
        atr_max_bar_age_ns=atr_max_bar_age_ns,  # type: ignore[arg-type]
        stop_tightening_method_id=stop_tightening_method_id,
        policy_digest="",
        **defined,  # type: ignore[arg-type]
    )
    return replace(seed, policy_digest=edge_payload_digest(_policy_payload(seed), _DIGEST_FIELD))


def build_historical_position_management_policy(
    *,
    policy_id: str,
    policy_version: str,
    instrument: str,
    atr_bar_price_semantics: HistoricalOhlcPriceSemantics,
    atr_max_bar_age_ns: int,
    stop_tightening_method_id: str,
) -> HistoricalPositionManagementPolicy:
    """Build one policy from its governed inputs; the rule identities and doctrine values are code-defined.

    Nothing is defaulted. A malformed or unsupported governed input raises ``HistoricalPositionManagementPolicyError``.
    """

    return _assemble_policy(
        policy_id=policy_id,
        policy_version=policy_version,
        instrument=instrument,
        atr_bar_price_semantics=atr_bar_price_semantics,
        atr_max_bar_age_ns=atr_max_bar_age_ns,
        stop_tightening_method_id=stop_tightening_method_id,
    )


def build_historical_position_management_policy_v2(
    *,
    policy_id: str,
    policy_version: str,
    instrument: str,
    atr_bar_price_semantics: HistoricalOhlcPriceSemantics,
    atr_max_bar_age_ns: int,
    stop_tightening_method_id: str,
) -> HistoricalPositionManagementPolicy:
    """Build one policy v2: the v1 policy with the PRDV4 §1.27/§8.3 INTRADAY initial stop, the nearer stop binding.

    The governed inputs are exactly the v1 builder's, with no default; the initial stop's rule identities and its 1.5%
    value are code-defined. A malformed or unsupported governed input raises ``HistoricalPositionManagementPolicyError``.
    """

    return _assemble_policy(
        policy_id=policy_id,
        policy_version=policy_version,
        instrument=instrument,
        atr_bar_price_semantics=atr_bar_price_semantics,
        atr_max_bar_age_ns=atr_max_bar_age_ns,
        stop_tightening_method_id=stop_tightening_method_id,
        schema_version=_SCHEMA_VERSION_V2,
    )


def build_historical_position_management_policy_v3(
    *,
    policy_id: str,
    policy_version: str,
    instrument: str,
    atr_bar_price_semantics: HistoricalOhlcPriceSemantics,
    atr_max_bar_age_ns: int,
) -> HistoricalPositionManagementPolicy:
    """Build one policy v3: policy v2 with the DEC-9 milestones and the adopted unified protective method.

    The governed inputs are the v2 builder's without a tightening choice: record T always applies the DEC-9 reading. Every
    method value is code-defined. A malformed governed input raises ``HistoricalPositionManagementPolicyError``.
    """

    return _assemble_policy(
        policy_id=policy_id,
        policy_version=policy_version,
        instrument=instrument,
        atr_bar_price_semantics=atr_bar_price_semantics,
        atr_max_bar_age_ns=atr_max_bar_age_ns,
        stop_tightening_method_id=TIGHTENING_DEC9_READING_V1,
        schema_version=_SCHEMA_VERSION_V3,
    )


def historical_position_management_policy_to_dict(policy: HistoricalPositionManagementPolicy) -> dict[str, object]:
    """Canonical JSON-ready mapping of a policy, including its self-digest (an earlier policy carries no later field)."""

    return _policy_payload(policy)


def historical_position_management_policy_digest(policy: HistoricalPositionManagementPolicy) -> str:
    """Recompute the canonical policy digest, excluding only ``policy_digest``."""

    return edge_payload_digest(_policy_payload(policy), _DIGEST_FIELD)


def _as_str(value: object) -> str:
    if type(value) is not str:
        raise _fail("payload_field_malformed")
    return value


def _as_int(value: object) -> int:
    if not historical_execution_wire_int_is_valid(value, minimum=0):
        raise _fail("payload_field_malformed")
    return value  # type: ignore[return-value]


def _as_enum(enum_cls: type[Enum]) -> Callable[[object], Enum]:
    def convert(value: object) -> Enum:
        try:
            return enum_cls(_as_str(value))
        except ValueError as exc:
            raise _fail("payload_field_malformed") from exc

    return convert


def _parse_exact(cls: type, payload: object, converters: Mapping[str, Callable[[object], object]]) -> object:
    names = [item.name for item in fields(cls)]
    if type(payload) is not dict or set(payload) != set(names):
        raise _fail("payload_fields_malformed")
    return cls(**{name: converters.get(name, _as_str)(payload[name]) for name in names})


_METHOD_CONVERTERS: dict[str, Callable[[object], object]] = {
    "tightening_milestones": _as_int,
    "kill_switch_width_level": _as_int,
    "system_state_2_reduction_period_ns": _as_int,
    "kill_switch_3_deadline_ns": _as_int,
    "system_state_3_deadline_ns": _as_int,
    "adv_day_count": _as_int,
    "impact_pause_ns": _as_int,
    "unusable_book_retry_ns": _as_int,
}
_POLICY_CONVERTERS: dict[str, Callable[[object], object]] = {
    "max_hold_ns": _as_int,
    "atr_interval_ns": _as_int,
    "atr_period": _as_int,
    "atr_bar_price_semantics": _as_enum(HistoricalOhlcPriceSemantics),
    "atr_max_bar_age_ns": _as_int,
    "stop_tightening_period_ns": _as_int,
    "protective_method": lambda value: _parse_exact(HistoricalProtectiveMethod, value, _METHOD_CONVERTERS),
}


def historical_position_management_policy_from_payload(payload: object) -> HistoricalPositionManagementPolicy:
    """Strictly reconstruct a policy from its serialized payload (exact fields and types; no proof).

    A payload of schema v3 carries exactly every field, one of schema v2 every field but the v3 one, and any other exactly
    the v1 fields; the fields it does not carry are empty. Matching the schema to its rules is the verifier's reassembly.
    """

    schema = payload.get("schema_version") if type(payload) is dict else None
    if schema == _SCHEMA_VERSION_V3:
        return _parse_exact(HistoricalPositionManagementPolicy, payload, _POLICY_CONVERTERS)  # type: ignore[return-value]
    absent = _V3_FIELDS if schema == _SCHEMA_VERSION_V2 else (*_V2_FIELDS, *_V3_FIELDS)
    names = [item.name for item in fields(HistoricalPositionManagementPolicy) if item.name not in absent]
    if type(payload) is not dict or set(payload) != set(names):
        raise _fail("payload_fields_malformed")
    return HistoricalPositionManagementPolicy(
        **{name: _POLICY_CONVERTERS.get(name, _as_str)(payload[name]) for name in names}
    )  # type: ignore[arg-type]


def historical_position_management_policy_payload_is_well_formed(payload: object) -> bool:
    """Binding shape predicate for a policy snapshot."""

    try:
        historical_position_management_policy_from_payload(payload)
    except Exception:  # noqa: BLE001 - well-formedness is exactly "the strict parser accepts it"
        return False
    return True


def _reassemble_policy(policy: object) -> HistoricalPositionManagementPolicy:
    return _assemble_policy(
        policy_id=policy.policy_id,  # type: ignore[attr-defined]
        policy_version=policy.policy_version,  # type: ignore[attr-defined]
        instrument=policy.instrument,  # type: ignore[attr-defined]
        atr_bar_price_semantics=policy.atr_bar_price_semantics,  # type: ignore[attr-defined]
        atr_max_bar_age_ns=policy.atr_max_bar_age_ns,  # type: ignore[attr-defined]
        stop_tightening_method_id=policy.stop_tightening_method_id,  # type: ignore[attr-defined]
        schema_version=policy.schema_version,  # type: ignore[attr-defined]
    )


def verify_historical_position_management_policy(policy: object) -> EdgeEvidenceVerification:
    """Re-prove a policy (v1 to v3): strict parse, digest recomputation and reassembly from its governed inputs. Total."""

    return verify_edge_artifact_total(
        policy,
        cls=HistoricalPositionManagementPolicy,
        to_payload=_policy_payload,
        parse_payload=historical_position_management_policy_from_payload,
        reassemble=_reassemble_policy,
        self_digest_field=_DIGEST_FIELD,
        reason=_reason,
    )


def historical_position_management_tightening_applied(policy: HistoricalPositionManagementPolicy) -> bool:
    """Whether the policy applies the DEC-9 time-decay reading (never §1.9-complete otherwise)."""

    return policy.stop_tightening_method_id == TIGHTENING_DEC9_READING_V1


def historical_position_management_initial_stop_fraction(policy: HistoricalPositionManagementPolicy) -> Fraction | None:
    """The §1.27/§8.3 INTRADAY initial stop of a verified policy v2 or v3 (1.5% of the basis), or None for a v1 policy."""

    return INITIAL_STOP_FRACTION if policy.schema_version in _INITIAL_STOP_SCHEMAS else None


def historical_position_management_protective_method(
    policy: HistoricalPositionManagementPolicy,
) -> HistoricalProtectiveMethod | None:
    """The unified protective method a verified policy v3 carries, or None for a v1 or v2 policy."""

    return policy.protective_method if policy.schema_version == _SCHEMA_VERSION_V3 else None


def historical_position_management_methods_requiring_human_approval(
    policy: HistoricalPositionManagementPolicy,
) -> tuple[str, ...]:
    """The applied method ids no human has authorized yet (sorted); a HUMAN_GOVERNANCE approval never covers them."""

    applied = (
        policy.max_hold_rule_id,
        policy.stop_rule_id,
        policy.atr_method_id,
        policy.stop_trigger_rule_id,
        policy.stop_tightening_method_id,
        policy.protective_execution_rule_id,
        *(
            (policy.initial_stop_rule_id, policy.stop_binding_rule_id)
            if policy.schema_version in _INITIAL_STOP_SCHEMAS
            else ()
        ),
        *(
            ()
            if policy.protective_method is None
            else (
                policy.protective_method.trailing_method_id,
                policy.protective_method.reduction_method_id,
                policy.protective_method.exit_method_id,
            )
        ),
    )
    return tuple(
        sorted(
            method
            for method in applied
            if POSITION_MANAGEMENT_V3_METHOD_AUTHORITY.get(method)
            is PositionManagementMethodAuthority.HUMAN_APPROVAL_REQUIRED
        )
    )


# --- approval ----------------------------------------------------------------------------------------------------------


def canonical_historical_position_management_approval(
    approval: object,
) -> HistoricalPositionManagementApproval | None:
    """Structurally validate an approval (``None`` stays ``None``); raises on any malformed state."""

    if approval is None:
        return None
    if type(approval) is not HistoricalPositionManagementApproval:
        raise _fail("approval_malformed")
    if type(approval.approval_kind) is not HistoricalExecutionApprovalKind:
        raise _fail("approval_kind_invalid")
    return HistoricalPositionManagementApproval(
        approval_reference=_require_text(approval.approval_reference, "approval_reference"),
        approval_digest=_require_hex64(approval.approval_digest, "approval_digest"),
        approval_kind=approval.approval_kind,
        approved_policy_digest=_require_hex64(approval.approved_policy_digest, "approved_policy_digest"),
        approved_rule_set_digest=_require_hex64(approval.approved_rule_set_digest, "approved_rule_set_digest"),
        approved_instrument=_require_instrument(approval.approved_instrument, "approved_instrument"),
        approved_strategy_spec_digest=_require_hex64(
            approval.approved_strategy_spec_digest, "approved_strategy_spec_digest"
        ),
        approved_ohlc_source_digest=_require_hex64(approval.approved_ohlc_source_digest, "approved_ohlc_source_digest"),
    )


def historical_position_management_approval_mismatches(
    approval: HistoricalPositionManagementApproval,
    *,
    policy: HistoricalPositionManagementPolicy,
    strategy_spec_digest: str,
    instrument: str,
    ohlc_source_digest: str,
) -> tuple[str, ...]:
    """Names of approval fields that do not match the exact policy and authenticated context (sorted)."""

    expected = {
        "approved_policy_digest": policy.policy_digest,
        "approved_rule_set_digest": policy.rule_set_digest,
        "approved_instrument": instrument,
        "approved_strategy_spec_digest": strategy_spec_digest,
        "approved_ohlc_source_digest": ohlc_source_digest,
    }
    return tuple(sorted(name for name, value in expected.items() if getattr(approval, name) != value))


_APPROVAL_CONVERTERS: dict[str, Callable[[object], object]] = {
    "approval_kind": _as_enum(HistoricalExecutionApprovalKind),
}


def historical_position_management_approval_from_payload(payload: object) -> HistoricalPositionManagementApproval:
    """Strictly reconstruct an approval from its serialized payload (exact fields and types; no proof)."""

    return _parse_exact(HistoricalPositionManagementApproval, payload, _APPROVAL_CONVERTERS)  # type: ignore[return-value]


__all__ = [
    "ATR_INTERVAL_NS",
    "ATR_PERIOD",
    "EVENT_PRIORITY_RULE_V1",
    "HISTORICAL_PROTECTIVE_CLOSURE_KINDS",
    "HISTORICAL_PROTECTIVE_INTEGRITY_KINDS",
    "HISTORICAL_PROTECTIVE_METHOD",
    "HISTORICAL_PROTECTIVE_MISS_REASON_ORDER",
    "HISTORICAL_PROTECTIVE_NONURGENT_KINDS",
    "HISTORICAL_PROTECTIVE_REDUCTION_KINDS",
    "INITIAL_STOP_FRACTION",
    "INITIAL_STOP_HORIZON",
    "INITIAL_STOP_RULE_V1",
    "MAX_HOLD_NS",
    "MAX_HOLD_RULE_V1",
    "POSITION_MANAGEMENT_METHOD_AUTHORITY",
    "POSITION_MANAGEMENT_RULE_SET",
    "POSITION_MANAGEMENT_RULE_SET_DIGEST",
    "POSITION_MANAGEMENT_RULE_SET_ID",
    "POSITION_MANAGEMENT_V2_METHOD_AUTHORITY",
    "POSITION_MANAGEMENT_V2_RULE_SET",
    "POSITION_MANAGEMENT_V2_RULE_SET_DIGEST",
    "POSITION_MANAGEMENT_V2_RULE_SET_ID",
    "POSITION_MANAGEMENT_V3_METHOD_AUTHORITY",
    "POSITION_MANAGEMENT_V3_RULE_SET",
    "POSITION_MANAGEMENT_V3_RULE_SET_DIGEST",
    "POSITION_MANAGEMENT_V3_RULE_SET_ID",
    "PROTECTIVE_EXECUTION_RULE_V1",
    "PROTECTIVE_EXIT_METHOD_V1",
    "PROTECTIVE_REDUCTION_METHOD_V1",
    "RE_ENTRY_RULE_V1",
    "STOP_ATR_MULTIPLE",
    "STOP_BINDING_RULE_V1",
    "STOP_RULE_V1",
    "STOP_TRIGGER_RULE_V1",
    "TIGHTENING_DEC9_READING_V1",
    "TIGHTENING_FACTOR",
    "TIGHTENING_NOT_APPLIED_PENDING_DEC9",
    "TIGHTENING_PERIOD_NS",
    "TRAILING_STOP_METHOD_V1",
    "HistoricalPositionManagementApproval",
    "HistoricalPositionManagementPolicy",
    "HistoricalPositionManagementPolicyError",
    "HistoricalProtectiveMethod",
    "HistoricalProtectiveMissReason",
    "HistoricalProtectiveObligationKind",
    "PositionManagementMethodAuthority",
    "build_historical_position_management_policy",
    "build_historical_position_management_policy_v2",
    "build_historical_position_management_policy_v3",
    "canonical_historical_position_management_approval",
    "historical_position_management_approval_from_payload",
    "historical_position_management_approval_mismatches",
    "historical_position_management_initial_stop_fraction",
    "historical_position_management_methods_requiring_human_approval",
    "historical_position_management_policy_digest",
    "historical_position_management_policy_from_payload",
    "historical_position_management_policy_payload_is_well_formed",
    "historical_position_management_policy_to_dict",
    "historical_position_management_protective_method",
    "historical_position_management_tightening_applied",
    "verify_historical_position_management_policy",
]
