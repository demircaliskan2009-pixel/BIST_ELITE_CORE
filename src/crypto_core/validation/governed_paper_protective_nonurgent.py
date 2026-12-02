"""Governed paper protective nonurgent methodology (``S1_PROTECTIVE_NONURGENT_UNIFIED_CONSTRUCTION_V1``).

Design authority: the adopted human decisions ``S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1`` r1 (HC-11c, the cumulative
protective target; HC-11f, the authenticated impact pause; ``docs/crypto_core/s1_protective_nonurgent_method_doctrine_
adoption_v1.md``) and ``S1_HD04_PE1_METHOD_DECISION_V1`` r1 (HD-04, the layered participation method; PE-1, the half-open
pause interval; ``docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md``), over PROTECTIVE_OBLIGATION_LEDGER_V2
(``docs/crypto_core/s1_approved_doctrine_adoption_v1.md`` §6) and PRDV4 §1.14, §1.17, §1.19, §1.29, §7.8 and §9.3.
Paper-only, deterministic, point-in-time and fail-closed. Exact arithmetic (``int`` and ``Fraction``; no float, no
``decimal`` context), and no IO, clock, randomness, network or environment.

What it holds:

* the participation context the day seal supplies: the digest-bound participation policy that carries the adopted
  N = 30 with its approval, the instrument specification that binds the venue, instrument, specification revision,
  instrument-native quantity unit and the exact conversion from engine quantity, and for each of the two participation
  roles (the trade history of the frozen ADV, X-D1-D; the real-time trades of V_market, X-M1-A) a source qualification
  and its capture of trade records and positive coverage-and-finality attestations, each record with the instant it
  became known;
* the one approval table that decides which of these artifacts may be used. The PRODUCTION table admits only a
  HUMAN_GOVERNANCE artifact whose digest a separate human authorization lists, and it lists none, so in production no
  participation reading is ever established and every nonurgent derivation is ``CAP_UNPROVEN``. A TEST-ONLY table,
  installed by tests alone, admits only TEST_ONLY_SYNTHETIC artifacts. Building a fixture never qualifies a source;
* the neutral participation facts a schedule v10 declares (``governed_paper_nonurgent_participation_bounds``): the
  unique trades (an exact redelivery counts once), the coverage attestations, and the faults (two records of one trade
  identity with different content, or a trade known after a coverage attestation of its own execution instant), each
  from the instant it became known. Missing, unbound, unadmitted or another instrument's evidence yields no reading;
* the one exact nonurgent derivation at an injected instant (``governed_paper_nonurgent_derivation``), which the
  protective ledger's verifier evaluates independently of the engine from the sealed inputs: the history check, HC-11c's
  TARGET and DEMAND, HD-04's frozen ADV, V_market, applicability, rate and remaining allowance, the latest authenticated
  book visible at the instant and the fill model's depth cap on it, and the scale-18 truncation of the least bound.

Nothing here proves a venue fact, qualifies a source, approves a policy, grants DEC-1 authority or admits an entry.
"""

from __future__ import annotations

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
from crypto_core.validation.governed_paper_execution_authority import GovernedPaperApprovalKind
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_NONURGENT_ADV_DAY_NS,
    HISTORICAL_EXECUTION_NONURGENT_DEADLINE_NS,
    HistoricalExecutionNonurgentTriggerKind,
    HistoricalExecutionParticipationBounds,
    HistoricalExecutionParticipationCoverage,
    HistoricalExecutionParticipationFault,
    HistoricalExecutionParticipationReading,
    HistoricalExecutionParticipationSource,
    HistoricalExecutionParticipationTrade,
    HistoricalExecutionVisibleObservations,
    historical_execution_nonurgent_target,
    historical_execution_participation_reading,
)
from crypto_core.validation.historical_execution_economics_policy import (
    HistoricalExecutionEconomicsPolicy,
    historical_execution_decimal_is_canonical,
    historical_execution_quantize_quantity,
    historical_execution_wire_int_is_valid,
)

GOVERNED_PAPER_PROTECTIVE_NONURGENT_CONTRACT_ID = "S1_PROTECTIVE_NONURGENT_UNIFIED_CONSTRUCTION_V1"
GOVERNED_PAPER_PARTICIPATION_POLICY_SCHEMA = "governed-paper-participation-policy.v1"
GOVERNED_PAPER_PARTICIPATION_APPROVAL_SCHEMA = "governed-paper-participation-approval.v1"
GOVERNED_PAPER_INSTRUMENT_SPECIFICATION_SCHEMA = "governed-paper-instrument-specification.v1"
GOVERNED_PAPER_PARTICIPATION_QUALIFICATION_SCHEMA = "governed-paper-participation-source-qualification.v1"
GOVERNED_PAPER_PARTICIPATION_CAPTURE_SCHEMA = "governed-paper-participation-capture.v1"
GOVERNED_PAPER_TARGET_METHOD_ID = "DETERMINISTIC_CUMULATIVE_PROTECTIVE_TARGET_V1"  # HC-11c
GOVERNED_PAPER_IMPACT_METHOD_ID = "AUTHENTICATED_PROTECTIVE_IMPACT_PAUSE_V1"  # HC-11f
GOVERNED_PAPER_PARTICIPATION_METHOD_ID = "LAYERED_PARTICIPATION_METHOD_V1"  # HD-04
GOVERNED_PAPER_PAUSE_INTERVAL_METHOD_ID = "IMPACT_PAUSE_HALF_OPEN_INTERVAL_V1"  # PE-1
# HD-04 A2: N = 30 consecutive completed UTC calendar days, the adopted construction methodology choice. A policy artifact
# carrying any other N is not the adopted method.
GOVERNED_PAPER_PARTICIPATION_ADV_WINDOW_DAYS = 30
GOVERNED_PAPER_PROTECTIVE_NONURGENT_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    ("paper_only", True),
    ("real_source_qualified", False),
    ("production_policy_approved", False),
    ("venue_facts_proven", False),
    ("production_use_authorized", False),
)

_PREFIX = "governed_paper_protective_nonurgent"
_MAX_TEXT = 256


class GovernedPaperNonurgentError(EdgeArtifactError):
    """Malformed input or a binding defect: no context, reading or derivation is represented over it."""


class GovernedPaperParticipationRole(str, Enum):
    DAILY_TRADE_HISTORY = "DAILY_TRADE_HISTORY"  # X-D1-D: the trade history of the frozen ADV (HD-04 A2)
    REAL_TIME_TRADES = "REAL_TIME_TRADES"  # X-M1-A: the real-time trades of V_market (HD-04 A3)


class GovernedPaperNonurgentVerdict(str, Enum):
    """The outcome of one nonurgent derivation, in the order its bounds are evaluated."""

    POSITION_UNPROVEN = (
        "POSITION_UNPROVEN"  # the anchor minus C(t) differs from the verified position, or exposure rose
    )
    CAP_UNPROVEN = "CAP_UNPROVEN"  # an applicable participation cap, or its applicability, is unproven
    NO_DEMAND = "NO_DEMAND"  # DEMAND(t) or the remaining position is not positive
    CAP_BINDING = "CAP_BINDING"  # the remaining participation allowance is not positive
    BOOK_UNAVAILABLE = "BOOK_UNAVAILABLE"  # no admissible authenticated book at the instant (§1.19 item 4 retry)
    BELOW_GRID = "BELOW_GRID"  # the least bound truncates to zero on the scale-18 grid
    CHILD = "CHILD"


# --- records -------------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class GovernedPaperParticipationPolicy:
    """The digest-bound participation policy (HD-04 A7): the method and its one fixed number N; ``policy_digest`` covers
    every other field. A record, never an approval: only an admitted approval of its digest makes it usable."""

    schema_version: str
    policy_id: str
    revision: str
    method_id: str
    adv_window_days: int
    policy_digest: str


@dataclass(frozen=True)
class GovernedPaperParticipationApproval:
    """One approval of a participation policy digest, known from ``approved_at_ns``; ``approval_digest`` covers the rest."""

    schema_version: str
    approval_id: str
    policy_digest: str
    approval_kind: GovernedPaperApprovalKind
    approver_reference: str
    approved_at_ns: int
    approval_digest: str


@dataclass(frozen=True)
class GovernedPaperInstrumentSpecification:
    """The instrument binding of HD-04 A1: venue, instrument, specification revision, the instrument-native quantity
    unit and the exact conversion ``native_per_engine_quantity`` (a canonical positive ``str(Fraction)``) with its
    provenance; ``specification_digest`` covers every other field. Usable only once admitted."""

    schema_version: str
    specification_id: str
    venue: str
    instrument: str
    specification_revision: str
    quantity_unit: str
    native_per_engine_quantity: str
    conversion_reference: str
    approval_kind: GovernedPaperApprovalKind
    approver_reference: str
    approved_at_ns: int
    specification_digest: str


@dataclass(frozen=True)
class GovernedPaperParticipationQualification:
    """One participation source qualification for one role, bound to the exact venue, instrument, specification
    revision and quantity unit; ``qualification_digest`` covers every other field. Usable only once admitted."""

    schema_version: str
    qualification_id: str
    revision: str
    role: GovernedPaperParticipationRole
    provider: str
    dataset_channel: str
    venue: str
    instrument: str
    specification_revision: str
    quantity_unit: str
    source_version: str
    approval_kind: GovernedPaperApprovalKind
    approver_reference: str
    approved_at_ns: int
    qualification_digest: str
    production_use_authorized: bool = False


@dataclass(frozen=True)
class GovernedPaperParticipationTradeRecord:
    """One executed trade as the source delivered it: its identity, execution instant, exact positive quantity in the
    instrument-native unit, and the instant it became known to this system (its knowledge coordinate)."""

    trade_id: str
    execution_time_ns: int
    quantity: str
    known_at_ns: int


@dataclass(frozen=True)
class GovernedPaperParticipationCoverageRecord:
    """One positive coverage-and-finality attestation of the source: every executed trade of the instrument in the
    execution interval ``[interval_start_ns, interval_end_ns)`` is in the capture, known at or before ``known_at_ns``."""

    interval_start_ns: int
    interval_end_ns: int
    known_at_ns: int


@dataclass(frozen=True)
class GovernedPaperParticipationCapture:
    """The records of one qualified source as received, each tuple in knowledge order (never re-sorted), bound to its
    qualification by digest and by the exact source identity; ``capture_digest`` covers every other field."""

    schema_version: str
    capture_id: str
    qualification_digest: str
    role: GovernedPaperParticipationRole
    venue: str
    instrument: str
    specification_revision: str
    quantity_unit: str
    trades: tuple[GovernedPaperParticipationTradeRecord, ...]
    coverage: tuple[GovernedPaperParticipationCoverageRecord, ...]
    capture_digest: str


@dataclass(frozen=True)
class GovernedPaperParticipationApprovalTable:
    """Which participation artifacts may be used: ``production`` lists HUMAN_GOVERNANCE digests; ``test_only`` lists
    none and admits only TEST_ONLY_SYNTHETIC artifacts."""

    table_id: str
    admitted_kind: GovernedPaperApprovalKind
    admitted_digests: tuple[str, ...]


# No separate human authorization lists any participation artifact digest for production use: this table refuses every
# policy approval, instrument specification and source qualification.
GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE = GovernedPaperParticipationApprovalTable(
    table_id="production",
    admitted_kind=GovernedPaperApprovalKind.HUMAN_GOVERNANCE,
    admitted_digests=(),
)
_APPROVAL_TABLE = GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE  # tests alone install a test-only table


@dataclass(frozen=True)
class GovernedPaperProtectiveNonurgentContext:
    """The participation context the day seal supplies; every part may be absent (no reading is then established).

    ``daily`` and ``daily_capture`` are the trade-history source and its capture (HD-04 A2), ``real_time`` and
    ``real_time_capture`` the real-time source and its capture (HD-04 A3). A capture needs its qualification.
    """

    policy: GovernedPaperParticipationPolicy | None = None
    approval: GovernedPaperParticipationApproval | None = None
    specification: GovernedPaperInstrumentSpecification | None = None
    daily: GovernedPaperParticipationQualification | None = None
    daily_capture: GovernedPaperParticipationCapture | None = None
    real_time: GovernedPaperParticipationQualification | None = None
    real_time_capture: GovernedPaperParticipationCapture | None = None


@dataclass(frozen=True)
class GovernedPaperNonurgentParticipationStatus:
    """What a context establishes: each bound artifact's digest (empty when absent), whether a participation reading can
    be established at all, why not, and the per-source admission reasons (empty when admitted and bound)."""

    policy_digest: str
    approval_digest: str
    specification_digest: str
    daily_qualification_digest: str
    daily_capture_digest: str
    real_time_qualification_digest: str
    real_time_capture_digest: str
    established: bool
    reason: str
    daily_reason: str
    real_time_reason: str


@dataclass(frozen=True)
class GovernedPaperNonurgentDerivation:
    """One exact nonurgent derivation at one instant (in memory only): the verdict, the reason for a refusal, and every
    exact term that a CHILD binds (absent terms are None)."""

    verdict: GovernedPaperNonurgentVerdict
    reason: str
    target: Fraction | None = None
    closed: Fraction | None = None
    demand: Fraction | None = None
    remaining: Fraction | None = None
    reading: HistoricalExecutionParticipationReading | None = None
    decision_book_record_digest: str = ""
    decision_mid: Fraction | None = None
    depth_cap: Fraction | None = None
    requested: Fraction | None = None
    binding: str = ""


# --- helpers -------------------------------------------------------------------------------------------------------------


def _fail(code: str) -> GovernedPaperNonurgentError:
    return GovernedPaperNonurgentError(f"{_PREFIX}:{code}")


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


def _text(value: object, name: str) -> str:
    if (
        type(value) is not str
        or not value
        or len(value) > _MAX_TEXT
        or value != value.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise _fail(f"text_malformed:{name}")
    if edge_scope_violation(value) is not None:
        raise _fail(f"text_out_of_scope:{name}")
    return value


def _instant(value: object, name: str) -> int:
    if not historical_execution_wire_int_is_valid(value, minimum=0):
        raise _fail(f"instant_malformed:{name}")
    return value  # type: ignore[return-value]


def _positive_decimal(value: object, name: str) -> Fraction:
    if not historical_execution_decimal_is_canonical(value) or Fraction(value) <= 0:  # type: ignore[arg-type]
        raise _fail(f"quantity_malformed:{name}")
    return Fraction(value)  # type: ignore[arg-type]


def _positive_rational(value: object, name: str) -> Fraction:
    if type(value) is not str or not value or len(value) > _MAX_TEXT or not value.isascii():
        raise _fail(f"rational_malformed:{name}")
    try:
        parsed = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise _fail(f"rational_malformed:{name}") from exc
    if str(parsed) != value or parsed <= 0:
        raise _fail(f"rational_malformed:{name}")
    return parsed


def _kind(value: object, name: str) -> GovernedPaperApprovalKind:
    if type(value) is not GovernedPaperApprovalKind:
        raise _fail(f"approval_kind_malformed:{name}")
    return value


def _role(value: object) -> GovernedPaperParticipationRole:
    if type(value) is not GovernedPaperParticipationRole:
        raise _fail("role_malformed")
    return value


def _check_digest(artifact: object, field_name: str, *, digest: bool) -> None:
    if digest and edge_payload_digest(_to_payload(artifact), field_name) != getattr(artifact, field_name):
        raise _fail(f"{field_name}_mismatch")


def _sealed(seed: object, field_name: str) -> object:
    return replace(seed, **{field_name: edge_payload_digest(_to_payload(seed), field_name)})  # type: ignore[type-var]


# --- builders and canonical forms ---------------------------------------------------------------------------------------


def build_governed_paper_participation_policy(
    *, policy_id: str, revision: str, adv_window_days: int
) -> GovernedPaperParticipationPolicy:
    """The participation policy record with its digest (a record; never an approval)."""

    seed = GovernedPaperParticipationPolicy(
        schema_version=GOVERNED_PAPER_PARTICIPATION_POLICY_SCHEMA,
        policy_id=policy_id,
        revision=revision,
        method_id=GOVERNED_PAPER_PARTICIPATION_METHOD_ID,
        adv_window_days=adv_window_days,
        policy_digest="",
    )
    _canonical_policy(seed, digest=False)
    return _sealed(seed, "policy_digest")  # type: ignore[return-value]


def _canonical_policy(policy: object, *, digest: bool = True) -> GovernedPaperParticipationPolicy:
    if type(policy) is not GovernedPaperParticipationPolicy:
        raise _fail("policy_malformed")
    if policy.schema_version != GOVERNED_PAPER_PARTICIPATION_POLICY_SCHEMA:
        raise _fail("policy_malformed:schema_version")
    _text(policy.policy_id, "policy_id")
    _text(policy.revision, "revision")
    if policy.method_id != GOVERNED_PAPER_PARTICIPATION_METHOD_ID:
        raise _fail("policy_not_the_adopted_method")
    if (
        type(policy.adv_window_days) is not int
        or policy.adv_window_days != GOVERNED_PAPER_PARTICIPATION_ADV_WINDOW_DAYS
    ):
        raise _fail("policy_window_not_the_adopted_n_30")
    _check_digest(policy, "policy_digest", digest=digest)
    return policy


def build_governed_paper_participation_approval(  # noqa: PLR0913
    *,
    approval_id: str,
    policy_digest: str,
    approval_kind: GovernedPaperApprovalKind,
    approver_reference: str,
    approved_at_ns: int,
) -> GovernedPaperParticipationApproval:
    """One approval record of a policy digest (it approves only once its digest is admitted by the active table)."""

    seed = GovernedPaperParticipationApproval(
        schema_version=GOVERNED_PAPER_PARTICIPATION_APPROVAL_SCHEMA,
        approval_id=approval_id,
        policy_digest=policy_digest,
        approval_kind=approval_kind,
        approver_reference=approver_reference,
        approved_at_ns=approved_at_ns,
        approval_digest="",
    )
    _canonical_approval(seed, digest=False)
    return _sealed(seed, "approval_digest")  # type: ignore[return-value]


def _canonical_approval(approval: object, *, digest: bool = True) -> GovernedPaperParticipationApproval:
    if type(approval) is not GovernedPaperParticipationApproval:
        raise _fail("approval_malformed")
    if approval.schema_version != GOVERNED_PAPER_PARTICIPATION_APPROVAL_SCHEMA:
        raise _fail("approval_malformed:schema_version")
    _text(approval.approval_id, "approval_id")
    if not edge_is_hex64(approval.policy_digest):
        raise _fail("approval_malformed:policy_digest")
    _kind(approval.approval_kind, "approval")
    _text(approval.approver_reference, "approver_reference")
    _instant(approval.approved_at_ns, "approved_at_ns")
    _check_digest(approval, "approval_digest", digest=digest)
    return approval


def build_governed_paper_instrument_specification(  # noqa: PLR0913
    *,
    specification_id: str,
    venue: str,
    instrument: str,
    specification_revision: str,
    quantity_unit: str,
    native_per_engine_quantity: str,
    conversion_reference: str,
    approval_kind: GovernedPaperApprovalKind,
    approver_reference: str,
    approved_at_ns: int,
) -> GovernedPaperInstrumentSpecification:
    """One instrument specification with its digest (a record; usable only once admitted)."""

    seed = GovernedPaperInstrumentSpecification(
        schema_version=GOVERNED_PAPER_INSTRUMENT_SPECIFICATION_SCHEMA,
        specification_id=specification_id,
        venue=venue,
        instrument=instrument,
        specification_revision=specification_revision,
        quantity_unit=quantity_unit,
        native_per_engine_quantity=native_per_engine_quantity,
        conversion_reference=conversion_reference,
        approval_kind=approval_kind,
        approver_reference=approver_reference,
        approved_at_ns=approved_at_ns,
        specification_digest="",
    )
    _canonical_specification(seed, digest=False)
    return _sealed(seed, "specification_digest")  # type: ignore[return-value]


def _canonical_specification(spec: object, *, digest: bool = True) -> GovernedPaperInstrumentSpecification:
    if type(spec) is not GovernedPaperInstrumentSpecification:
        raise _fail("specification_malformed")
    if spec.schema_version != GOVERNED_PAPER_INSTRUMENT_SPECIFICATION_SCHEMA:
        raise _fail("specification_malformed:schema_version")
    for name in (
        "specification_id",
        "venue",
        "instrument",
        "specification_revision",
        "quantity_unit",
        "conversion_reference",
        "approver_reference",
    ):
        _text(getattr(spec, name), name)
    _positive_rational(spec.native_per_engine_quantity, "native_per_engine_quantity")
    _kind(spec.approval_kind, "specification")
    _instant(spec.approved_at_ns, "approved_at_ns")
    _check_digest(spec, "specification_digest", digest=digest)
    return spec


def build_governed_paper_participation_qualification(  # noqa: PLR0913
    *,
    qualification_id: str,
    revision: str,
    role: GovernedPaperParticipationRole,
    provider: str,
    dataset_channel: str,
    venue: str,
    instrument: str,
    specification_revision: str,
    quantity_unit: str,
    source_version: str,
    approval_kind: GovernedPaperApprovalKind,
    approver_reference: str,
    approved_at_ns: int,
) -> GovernedPaperParticipationQualification:
    """One source qualification with its digest (a record; it qualifies nothing until admitted)."""

    seed = GovernedPaperParticipationQualification(
        schema_version=GOVERNED_PAPER_PARTICIPATION_QUALIFICATION_SCHEMA,
        qualification_id=qualification_id,
        revision=revision,
        role=role,
        provider=provider,
        dataset_channel=dataset_channel,
        venue=venue,
        instrument=instrument,
        specification_revision=specification_revision,
        quantity_unit=quantity_unit,
        source_version=source_version,
        approval_kind=approval_kind,
        approver_reference=approver_reference,
        approved_at_ns=approved_at_ns,
        qualification_digest="",
    )
    _canonical_qualification(seed, digest=False)
    return _sealed(seed, "qualification_digest")  # type: ignore[return-value]


def _canonical_qualification(source: object, *, digest: bool = True) -> GovernedPaperParticipationQualification:
    if type(source) is not GovernedPaperParticipationQualification:
        raise _fail("qualification_malformed")
    if source.schema_version != GOVERNED_PAPER_PARTICIPATION_QUALIFICATION_SCHEMA:
        raise _fail("qualification_malformed:schema_version")
    _role(source.role)
    for name in (
        "qualification_id",
        "revision",
        "provider",
        "dataset_channel",
        "venue",
        "instrument",
        "specification_revision",
        "quantity_unit",
        "source_version",
        "approver_reference",
    ):
        _text(getattr(source, name), name)
    _kind(source.approval_kind, "qualification")
    _instant(source.approved_at_ns, "approved_at_ns")
    if source.production_use_authorized is not False:
        raise _fail("qualification_claims_production_use")
    _check_digest(source, "qualification_digest", digest=digest)
    return source


def build_governed_paper_participation_capture(
    *,
    capture_id: str,
    qualification: GovernedPaperParticipationQualification,
    trades: tuple[GovernedPaperParticipationTradeRecord, ...],
    coverage: tuple[GovernedPaperParticipationCoverageRecord, ...],
) -> GovernedPaperParticipationCapture:
    """The capture of one qualification's records (each tuple in knowledge order), bound to it by digest and identity."""

    qualification = _canonical_qualification(qualification)
    seed = GovernedPaperParticipationCapture(
        schema_version=GOVERNED_PAPER_PARTICIPATION_CAPTURE_SCHEMA,
        capture_id=capture_id,
        qualification_digest=qualification.qualification_digest,
        role=qualification.role,
        venue=qualification.venue,
        instrument=qualification.instrument,
        specification_revision=qualification.specification_revision,
        quantity_unit=qualification.quantity_unit,
        trades=trades,
        coverage=coverage,
        capture_digest="",
    )
    _canonical_capture(seed, digest=False)
    return _sealed(seed, "capture_digest")  # type: ignore[return-value]


def _canonical_capture(capture: object, *, digest: bool = True) -> GovernedPaperParticipationCapture:
    if type(capture) is not GovernedPaperParticipationCapture:
        raise _fail("capture_malformed")
    if capture.schema_version != GOVERNED_PAPER_PARTICIPATION_CAPTURE_SCHEMA:
        raise _fail("capture_malformed:schema_version")
    _text(capture.capture_id, "capture_id")
    if not edge_is_hex64(capture.qualification_digest):
        raise _fail("capture_malformed:qualification_digest")
    _role(capture.role)
    for name in ("venue", "instrument", "specification_revision", "quantity_unit"):
        _text(getattr(capture, name), name)
    if type(capture.trades) is not tuple or type(capture.coverage) is not tuple:
        raise _fail("capture_malformed:records")
    known = 0
    for trade in capture.trades:
        if type(trade) is not GovernedPaperParticipationTradeRecord:
            raise _fail("capture_malformed:trade")
        _text(trade.trade_id, "trade_id")
        _instant(trade.execution_time_ns, "execution_time_ns")
        _positive_decimal(trade.quantity, "trade_quantity")
        if _instant(trade.known_at_ns, "known_at_ns") < known:
            raise _fail("capture_trades_not_in_knowledge_order")
        known = trade.known_at_ns
    known = 0
    for item in capture.coverage:
        if type(item) is not GovernedPaperParticipationCoverageRecord:
            raise _fail("capture_malformed:coverage")
        if _instant(item.interval_end_ns, "interval_end_ns") <= _instant(item.interval_start_ns, "interval_start_ns"):
            raise _fail("capture_coverage_interval_empty")
        if _instant(item.known_at_ns, "known_at_ns") < known:
            raise _fail("capture_coverage_not_in_knowledge_order")
        known = item.known_at_ns
    _check_digest(capture, "capture_digest", digest=digest)
    return capture


def canonical_governed_paper_protective_nonurgent_context(context: object) -> GovernedPaperProtectiveNonurgentContext:
    """Re-prove a context whole: every present artifact canonical and authentic, each capture bound by digest to its own
    qualification of the right role, and the approval bound to the policy. A forged, rehashed-inconsistent or unbound
    artifact raises; absence and non-admission are never errors (they leave the reading unestablished)."""

    if type(context) is not GovernedPaperProtectiveNonurgentContext:
        raise _fail("context_malformed")
    if context.policy is not None:
        _canonical_policy(context.policy)
    if context.approval is not None:
        approval = _canonical_approval(context.approval)
        if context.policy is None or approval.policy_digest != context.policy.policy_digest:
            raise _fail("approval_not_of_the_policy")
    if context.specification is not None:
        _canonical_specification(context.specification)
    for role, source, capture in (
        (GovernedPaperParticipationRole.DAILY_TRADE_HISTORY, context.daily, context.daily_capture),
        (GovernedPaperParticipationRole.REAL_TIME_TRADES, context.real_time, context.real_time_capture),
    ):
        if source is not None and _canonical_qualification(source).role is not role:
            raise _fail(f"qualification_of_another_role:{role.value}")
        if capture is None:
            continue
        capture = _canonical_capture(capture)
        if source is None or capture.qualification_digest != source.qualification_digest:
            raise _fail(f"capture_not_of_its_qualification:{role.value}")
        if (capture.role, capture.venue, capture.instrument, capture.specification_revision, capture.quantity_unit) != (
            source.role,
            source.venue,
            source.instrument,
            source.specification_revision,
            source.quantity_unit,
        ):
            raise _fail(f"capture_identity_not_its_qualification:{role.value}")
    return context


# --- the approval table --------------------------------------------------------------------------------------------------


def _canonical_table(table: object) -> GovernedPaperParticipationApprovalTable:
    if type(table) is not GovernedPaperParticipationApprovalTable:
        raise _fail("approval_table_malformed")
    digests = table.admitted_digests
    if type(digests) is not tuple or any(not edge_is_hex64(item) for item in digests):
        raise _fail("approval_table_malformed")
    if table.table_id == "production" and table.admitted_kind is GovernedPaperApprovalKind.HUMAN_GOVERNANCE:
        return table
    if (
        table.table_id == "test_only"
        and table.admitted_kind is GovernedPaperApprovalKind.TEST_ONLY_SYNTHETIC
        and not digests
    ):
        return table
    raise _fail("approval_table_malformed")


def governed_paper_participation_active_table() -> GovernedPaperParticipationApprovalTable:
    """The active approval table (the production table unless a test installed the test-only one)."""

    return _canonical_table(_APPROVAL_TABLE)


def governed_paper_participation_admission(digest: str, approval_kind: GovernedPaperApprovalKind) -> str:
    """Why an artifact of ``digest`` and ``approval_kind`` may not be used under the active table (empty when it may)."""

    table = governed_paper_participation_active_table()
    if table.table_id == "production":
        if approval_kind is GovernedPaperApprovalKind.TEST_ONLY_SYNTHETIC:
            return "synthetic_artifact_refused_on_the_production_table"
        if digest not in table.admitted_digests:
            return "artifact_not_authorized_for_production_use"
        return ""
    if approval_kind is not GovernedPaperApprovalKind.TEST_ONLY_SYNTHETIC:
        return "only_test_only_synthetic_artifacts_on_the_test_only_table"
    return ""


# --- the neutral participation facts ------------------------------------------------------------------------------------


_EMPTY_SOURCE = HistoricalExecutionParticipationSource((), (), ())


def _neutral_source(capture: GovernedPaperParticipationCapture) -> HistoricalExecutionParticipationSource:
    """The unique trades, coverage and faults of one capture, each known from its own knowledge instant.

    Records are read in knowledge order: the first delivery of a trade identity counts once, an exact redelivery adds
    nothing, and a later record of the same identity with different content is a fault of both execution instants from
    its own knowledge instant (never resolved by choosing one). A trade known after a coverage attestation of an interval
    containing its execution instant contradicts that attestation: a fault from the trade's knowledge instant.
    """

    first: dict[str, GovernedPaperParticipationTradeRecord] = {}
    faults: set[tuple[int, int]] = set()
    for trade in capture.trades:
        prior = first.get(trade.trade_id)
        if prior is None:
            first[trade.trade_id] = trade
        elif (prior.execution_time_ns, Fraction(prior.quantity)) != (trade.execution_time_ns, Fraction(trade.quantity)):
            faults.add((prior.execution_time_ns, trade.known_at_ns))
            faults.add((trade.execution_time_ns, trade.known_at_ns))
    coverage = sorted({(item.interval_start_ns, item.interval_end_ns, item.known_at_ns) for item in capture.coverage})
    for trade in first.values():
        if any(start <= trade.execution_time_ns < end and known < trade.known_at_ns for start, end, known in coverage):
            faults.add((trade.execution_time_ns, trade.known_at_ns))
    trades = sorted(
        (item.execution_time_ns, item.known_at_ns, Fraction(item.quantity), item.quantity) for item in first.values()
    )
    return HistoricalExecutionParticipationSource(
        trades=tuple(
            HistoricalExecutionParticipationTrade(execution, known, text) for execution, known, _, text in trades
        ),
        coverage=tuple(HistoricalExecutionParticipationCoverage(start, end, known) for start, end, known in coverage),
        faults=tuple(HistoricalExecutionParticipationFault(execution, known) for execution, known in sorted(faults)),
    )


def _source_status(
    source: GovernedPaperParticipationQualification | None,
    capture: GovernedPaperParticipationCapture | None,
    spec: GovernedPaperInstrumentSpecification,
) -> str:
    """Why one role's source yields no evidence (empty when it is admitted and bound to the specification)."""

    if source is None:
        return "participation_source_absent"
    reason = governed_paper_participation_admission(source.qualification_digest, source.approval_kind)
    if reason:
        return f"participation_source_not_admitted:{reason}"
    if (source.venue, source.instrument, source.specification_revision, source.quantity_unit) != (
        spec.venue,
        spec.instrument,
        spec.specification_revision,
        spec.quantity_unit,
    ):
        return "participation_source_not_of_the_specified_instrument"
    if capture is None:
        return "participation_capture_absent"
    return ""


def governed_paper_nonurgent_participation_status(
    context: GovernedPaperProtectiveNonurgentContext, *, instrument: str
) -> GovernedPaperNonurgentParticipationStatus:
    """What ``context`` establishes for the genesis ``instrument`` under the active table (see the module docstring).

    The reading is established only with an admitted approval of an adopted-method policy and an admitted instrument
    specification of exactly this instrument; an unadmitted, absent or foreign source contributes no evidence, which
    leaves the readings that need it unproven. Raises on a malformed or unbound context.
    """

    context = canonical_governed_paper_protective_nonurgent_context(context)
    _text(instrument, "instrument")
    policy, approval, spec = context.policy, context.approval, context.specification
    reason = ""
    if policy is None or approval is None:
        reason = "participation_policy_or_approval_absent"
    elif admission := governed_paper_participation_admission(approval.approval_digest, approval.approval_kind):
        reason = f"participation_policy_approval_not_admitted:{admission}"
    elif spec is None:
        reason = "instrument_specification_absent"
    elif admission := governed_paper_participation_admission(spec.specification_digest, spec.approval_kind):
        reason = f"instrument_specification_not_admitted:{admission}"
    elif spec.instrument != instrument:
        reason = "instrument_specification_of_another_instrument"
    daily_reason = real_time_reason = "participation_reading_not_established"
    if not reason and spec is not None:
        daily_reason = _source_status(context.daily, context.daily_capture, spec)
        real_time_reason = _source_status(context.real_time, context.real_time_capture, spec)
    return GovernedPaperNonurgentParticipationStatus(
        policy_digest="" if policy is None else policy.policy_digest,
        approval_digest="" if approval is None else approval.approval_digest,
        specification_digest="" if spec is None else spec.specification_digest,
        daily_qualification_digest="" if context.daily is None else context.daily.qualification_digest,
        daily_capture_digest="" if context.daily_capture is None else context.daily_capture.capture_digest,
        real_time_qualification_digest="" if context.real_time is None else context.real_time.qualification_digest,
        real_time_capture_digest="" if context.real_time_capture is None else context.real_time_capture.capture_digest,
        established=not reason,
        reason=reason,
        daily_reason=daily_reason,
        real_time_reason=real_time_reason,
    )


def governed_paper_nonurgent_participation_bounds(
    context: GovernedPaperProtectiveNonurgentContext, *, instrument: str
) -> HistoricalExecutionParticipationBounds | None:
    """The neutral participation facts a schedule v10 declares for ``context`` (facts of the sealed inputs alone), or
    None when no participation reading can be established (every nonurgent derivation is then ``CAP_UNPROVEN``).

    ``admitted_from_ns`` is the latest approval instant of the policy approval, the specification and every admitted
    source; an unadmitted, absent or foreign source contributes an empty source. Pure; raises on a malformed context.
    """

    status = governed_paper_nonurgent_participation_status(context, instrument=instrument)
    if not status.established:
        return None
    policy, approval, spec = context.policy, context.approval, context.specification
    if policy is None or approval is None or spec is None:  # pragma: no cover - an established status binds all three
        raise _fail("participation_status_inconsistent")
    approved = [approval.approved_at_ns, spec.approved_at_ns]
    sources: list[HistoricalExecutionParticipationSource] = []
    for reason, source, capture in (
        (status.daily_reason, context.daily, context.daily_capture),
        (status.real_time_reason, context.real_time, context.real_time_capture),
    ):
        if reason or source is None or capture is None:
            sources.append(_EMPTY_SOURCE)
            continue
        approved.append(source.approved_at_ns)
        sources.append(_neutral_source(capture))
    return HistoricalExecutionParticipationBounds(
        admitted_from_ns=max(approved),
        adv_window_days=policy.adv_window_days,
        native_per_engine_quantity=spec.native_per_engine_quantity,
        daily=sources[0],
        market=sources[1],
    )


def governed_paper_nonurgent_adv_evidence_digest(
    bounds: HistoricalExecutionParticipationBounds | None,
    status: GovernedPaperNonurgentParticipationStatus,
    *,
    anchor_ns: int,
) -> str:
    """The evidence identity of a schedule's frozen ADV reading at its anchor (HD-04 A2): the policy, approval,
    specification and trade-history qualification, the window and every daily fact known strictly before the anchor in
    it. It never binds the capture's whole digest, which grows with later records: later evidence never moves it."""

    _instant(anchor_ns, "anchor_ns")
    window: list[object] = []
    facts: dict[str, object] = {}
    if bounds is not None:
        day = HISTORICAL_EXECUTION_NONURGENT_ADV_DAY_NS
        end = anchor_ns - anchor_ns % day
        start = end - bounds.adv_window_days * day
        window = [start, end]
        source = bounds.daily
        facts = {
            "trades": [
                _to_payload(item)
                for item in source.trades
                if start <= item.execution_time_ns < end and item.known_from_ns < anchor_ns
            ],
            "coverage": [
                _to_payload(item)
                for item in source.coverage
                if item.known_from_ns < anchor_ns and item.interval_start_ns < end and start < item.interval_end_ns
            ],
            "faults": [
                _to_payload(item)
                for item in source.faults
                if start <= item.execution_time_ns < end and item.known_from_ns < anchor_ns
            ],
            "admitted_from_ns": bounds.admitted_from_ns,
            "native_per_engine_quantity": bounds.native_per_engine_quantity,
        }
    return edge_sha256_text(
        edge_canonical_json(
            {
                "policy_digest": status.policy_digest,
                "approval_digest": status.approval_digest,
                "specification_digest": status.specification_digest,
                "daily_qualification_digest": status.daily_qualification_digest,
                "anchor_ns": anchor_ns,
                "window": window,
                "facts": facts,
            }
        )
    )


# --- the one exact derivation --------------------------------------------------------------------------------------------


def _book_value(record: object, name: str) -> Fraction | None:
    values = [item.value for item in record.values if item.name == name]  # type: ignore[attr-defined]
    if len(values) != 1 or not historical_execution_decimal_is_canonical(values[0]):
        return None
    return Fraction(values[0])


def governed_paper_nonurgent_decision_book(
    observations: HistoricalExecutionVisibleObservations,
    policy: HistoricalExecutionEconomicsPolicy,
    *,
    time_ns: int,
    long_position: bool,
) -> tuple[str, Fraction, Fraction] | None:
    """The decision book of a nonurgent child at ``time_ns``: the latest authenticated order-book update visible then,
    when the fill model's own gates admit it (positive prices, non-negative quantities, ask above bid, spread at most the
    governed maximum, positive visible depth on the closing side). Returns its record digest, its exact mid and the fill
    model's depth cap on the closing side (truncated on the scale-18 grid); None when no such book is admissible."""

    record = observations.latest_book_record(time_ns)
    if record is None:
        return None
    bid = _book_value(record, policy.best_bid_price_name)
    ask = _book_value(record, policy.best_ask_price_name)
    bid_quantity = _book_value(record, policy.best_bid_quantity_name)
    ask_quantity = _book_value(record, policy.best_ask_quantity_name)
    if bid is None or ask is None or bid_quantity is None or ask_quantity is None:
        return None
    if bid <= 0 or ask <= 0 or bid_quantity < 0 or ask_quantity < 0 or ask <= bid:
        return None
    mid = (bid + ask) / 2
    if (ask - bid) / mid * 10_000 > Fraction(policy.max_spread_bps):
        return None
    depth = bid_quantity if long_position else ask_quantity  # a LONG closes by selling against the bids
    if depth <= 0:
        return None
    cap = historical_execution_quantize_quantity(Fraction(policy.visible_depth_cap_fraction) * depth)
    if cap is None:
        return None
    return record.record_digest, mid, cap[0]


def governed_paper_nonurgent_derivation(  # noqa: PLR0913, PLR0911 - one exact derivation, every refusal named
    *,
    bounds: HistoricalExecutionParticipationBounds | None,
    observations: HistoricalExecutionVisibleObservations,
    policy: HistoricalExecutionEconomicsPolicy,
    anchor_ns: int,
    anchor_quantity: Fraction,
    obligations: Sequence[tuple[int, HistoricalExecutionNonurgentTriggerKind]],
    time_ns: int,
    closed: Fraction,
    position: Fraction,
    exposure_increased: bool,
    consumed: Fraction,
) -> GovernedPaperNonurgentDerivation:
    """The nonurgent child the adopted methods derive at ``time_ns`` on the schedule anchored at ``anchor_ns`` with
    ``anchor_quantity``, or why none (see the module docstring).

    ``obligations`` are the schedule's nonurgent obligations opened at or before the instant as (instant, kind);
    ``closed`` is C(t), ``position`` the verified signed position after the instant's fill outcomes,
    ``exposure_increased`` whether any fill after the anchor increased exposure, and ``consumed`` F(t). The caller has
    already applied the gates that are not bounds (the halt, v1 precedence, one order in flight, the retry and refusal
    gates and the impact pause). Exact; pure.
    """

    if not obligations:  # pragma: no cover - a derivation is evaluated only on an opened schedule
        raise _fail("derivation_without_an_obligation")
    held = abs(position)
    if exposure_increased or anchor_quantity - closed != held:
        return GovernedPaperNonurgentDerivation(
            GovernedPaperNonurgentVerdict.POSITION_UNPROVEN,
            "exposure_increased_after_the_anchor" if exposure_increased else "anchor_minus_closed_differs",
            closed=closed,
        )
    deadline = min(start + HISTORICAL_EXECUTION_NONURGENT_DEADLINE_NS[kind] for start, kind in obligations)
    target = historical_execution_nonurgent_target(
        anchor_quantity=anchor_quantity, anchor_ns=anchor_ns, deadline_ns=deadline, time_ns=time_ns
    )
    demand = max(Fraction(0), target - closed)
    reading = historical_execution_participation_reading(
        bounds,
        anchor_ns=anchor_ns,
        anchor_quantity=anchor_quantity,
        time_ns=time_ns,
        adv_cap_applies=any(kind is HistoricalExecutionNonurgentTriggerKind.KS3_CLOSE for _, kind in obligations),
        consumed=consumed,
    )
    terms = {"target": target, "closed": closed, "demand": demand, "remaining": held, "reading": reading}
    if reading.reason:
        return GovernedPaperNonurgentDerivation(GovernedPaperNonurgentVerdict.CAP_UNPROVEN, reading.reason, **terms)
    if demand <= 0 or held <= 0:
        return GovernedPaperNonurgentDerivation(GovernedPaperNonurgentVerdict.NO_DEMAND, "demand_not_positive", **terms)
    if reading.remaining is not None and reading.remaining <= 0:
        return GovernedPaperNonurgentDerivation(
            GovernedPaperNonurgentVerdict.CAP_BINDING, "participation_allowance_exhausted", **terms
        )
    book = governed_paper_nonurgent_decision_book(observations, policy, time_ns=time_ns, long_position=position > 0)
    if book is None:
        return GovernedPaperNonurgentDerivation(
            GovernedPaperNonurgentVerdict.BOOK_UNAVAILABLE, "no_admissible_authenticated_book", **terms
        )
    digest, mid, depth_cap = book
    candidates: list[tuple[str, Fraction]] = [("DEMAND", demand), ("REMAINING", held)]
    if reading.remaining is not None:
        candidates.append(("PARTICIPATION", reading.remaining))
    candidates.append(("DEPTH", depth_cap))
    least = min(value for _, value in candidates)
    binding = next(name for name, value in candidates if value == least)
    quantized = historical_execution_quantize_quantity(least)
    requested = None if quantized is None else quantized[0]
    verdict = (
        GovernedPaperNonurgentVerdict.CHILD
        if requested is not None and requested > 0
        else GovernedPaperNonurgentVerdict.BELOW_GRID
    )
    return GovernedPaperNonurgentDerivation(
        verdict,
        "" if verdict is GovernedPaperNonurgentVerdict.CHILD else "least_bound_below_the_quantity_grid",
        **terms,
        decision_book_record_digest=digest,
        decision_mid=mid,
        depth_cap=depth_cap,
        requested=requested,
        binding=binding,
    )


def governed_paper_protective_nonurgent_rule() -> dict[str, object]:
    """The construction rule the successor ledger binds by digest (methods, numbers and their doctrine anchors)."""

    return {
        "contract_id": GOVERNED_PAPER_PROTECTIVE_NONURGENT_CONTRACT_ID,
        "methods": {
            "HC-11c": GOVERNED_PAPER_TARGET_METHOD_ID,
            "HC-11f": GOVERNED_PAPER_IMPACT_METHOD_ID,
            "HD-04": GOVERNED_PAPER_PARTICIPATION_METHOD_ID,
            "PE-1": GOVERNED_PAPER_PAUSE_INTERVAL_METHOD_ID,
        },
        "decisions": ["S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1 r1", "S1_HD04_PE1_METHOD_DECISION_V1 r1"],
        "adv_window_days": GOVERNED_PAPER_PARTICIPATION_ADV_WINDOW_DAYS,
        "adv_knowledge": "strictly_before_the_anchor",
        "market_volume_knowledge": "at_or_before_the_decision_instant",
        "rates": {"proven_non_crisis": "1/50", "crisis_or_unknown": "1/100", "producer": "none_so_unknown"},
        "large_order_threshold": "anchor_q0_strictly_above_adv_over_20",
        "impact_threshold": "strictly_above_1/100",
        "pause_interval": "[t_f, t_f + 300 s)",
        "retry": "first_authenticated_book_instant_at_least_30_s_later",
        "derivation_instants": "authenticated_book_visibility_instants",
        "decision_book": "latest_authenticated_book_visible_at_the_instant_under_the_fill_model_gates",
        "child": "trunc_scale_18(min(DEMAND, Rem, R, fill_model_depth_cap_on_the_decision_book))",
        "approval_table": "production_admits_none",
    }


GOVERNED_PAPER_PROTECTIVE_NONURGENT_RULE = governed_paper_protective_nonurgent_rule()
GOVERNED_PAPER_PROTECTIVE_NONURGENT_RULE_DIGEST = edge_sha256_text(
    edge_canonical_json(GOVERNED_PAPER_PROTECTIVE_NONURGENT_RULE)
)


def governed_paper_protective_nonurgent_context_to_dict(
    context: GovernedPaperProtectiveNonurgentContext,
) -> dict[str, object]:
    return _to_payload(canonical_governed_paper_protective_nonurgent_context(context))


def governed_paper_protective_nonurgent_context_digest(context: GovernedPaperProtectiveNonurgentContext) -> str:
    """The canonical digest of a re-proven context."""

    return edge_sha256_text(edge_canonical_json(governed_paper_protective_nonurgent_context_to_dict(context)))


__all__ = [
    "GOVERNED_PAPER_IMPACT_METHOD_ID",
    "GOVERNED_PAPER_INSTRUMENT_SPECIFICATION_SCHEMA",
    "GOVERNED_PAPER_PARTICIPATION_ADV_WINDOW_DAYS",
    "GOVERNED_PAPER_PARTICIPATION_APPROVAL_SCHEMA",
    "GOVERNED_PAPER_PARTICIPATION_CAPTURE_SCHEMA",
    "GOVERNED_PAPER_PARTICIPATION_METHOD_ID",
    "GOVERNED_PAPER_PARTICIPATION_POLICY_SCHEMA",
    "GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE",
    "GOVERNED_PAPER_PARTICIPATION_QUALIFICATION_SCHEMA",
    "GOVERNED_PAPER_PAUSE_INTERVAL_METHOD_ID",
    "GOVERNED_PAPER_PROTECTIVE_NONURGENT_CONTRACT_ID",
    "GOVERNED_PAPER_PROTECTIVE_NONURGENT_NON_CLAIM_FLAGS",
    "GOVERNED_PAPER_PROTECTIVE_NONURGENT_RULE",
    "GOVERNED_PAPER_PROTECTIVE_NONURGENT_RULE_DIGEST",
    "GOVERNED_PAPER_TARGET_METHOD_ID",
    "GovernedPaperInstrumentSpecification",
    "GovernedPaperNonurgentDerivation",
    "GovernedPaperNonurgentError",
    "GovernedPaperNonurgentParticipationStatus",
    "GovernedPaperNonurgentVerdict",
    "GovernedPaperParticipationApproval",
    "GovernedPaperParticipationApprovalTable",
    "GovernedPaperParticipationCapture",
    "GovernedPaperParticipationCoverageRecord",
    "GovernedPaperParticipationPolicy",
    "GovernedPaperParticipationQualification",
    "GovernedPaperParticipationRole",
    "GovernedPaperParticipationTradeRecord",
    "GovernedPaperProtectiveNonurgentContext",
    "build_governed_paper_instrument_specification",
    "build_governed_paper_participation_approval",
    "build_governed_paper_participation_capture",
    "build_governed_paper_participation_policy",
    "build_governed_paper_participation_qualification",
    "canonical_governed_paper_protective_nonurgent_context",
    "governed_paper_nonurgent_adv_evidence_digest",
    "governed_paper_nonurgent_decision_book",
    "governed_paper_nonurgent_derivation",
    "governed_paper_nonurgent_participation_bounds",
    "governed_paper_nonurgent_participation_status",
    "governed_paper_participation_active_table",
    "governed_paper_participation_admission",
    "governed_paper_protective_nonurgent_context_digest",
    "governed_paper_protective_nonurgent_context_to_dict",
    "governed_paper_protective_nonurgent_rule",
]
