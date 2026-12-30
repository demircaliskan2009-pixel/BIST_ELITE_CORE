"""Governed paper market volume (``S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1``): the frozen ADV and the complete market volume
of HD-04 A1 to A3, read from one qualified source.

Design authority: ``docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md`` section 1.2 (decision A) and
``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md`` sections 6 and 7.2 (PI-1 to PI-5, EX-10). The method is
approved; NO real source is qualified and this module creates no qualification. Paper-only, deterministic, point-in-time
and fail-closed. Arithmetic is exact (``int`` and ``Fraction``), and there is no IO, clock, randomness or network.

Source. A ``GovernedPaperMarketVolumeQualification`` names one source of executed trades: provider, channel, venue,
instrument, instrument specification, native quantity unit, and the exact number of native units in one engine quantity
unit of one named quantity semantics. That conversion is part of the approved record, so every reading here is stated in
the engine's own unit and none rests on an assumed one. The record also says whether the source covers every executed
trade of the instrument: a source that leaves a class of trades out covers no interval. An approval table decides whether a
qualification may be used, as for the CTR source: production lists none, and a test-only table admits synthetic ones only.

Capture. The source's trades and its completeness statements as received. A trade has the venue's identity, its execution
instant, its quantity and its receipt instant. A completeness statement says that the trades executed in one half-open
interval are final, how many there are and their total quantity; it cannot be received before that interval ended.

Proof of an interval, from what was received before one instant. Exact redeliveries of a trade count once. An identity with
two contents, one of them in the interval, proves nothing about it. The statements must cover the interval without a gap,
and each statement that touches it must agree with the trades received: a missing trade, a late one and a correction all
contradict it. Without such a statement an interval is unproven, however many trades were seen, and never zero.

ADV (A2). For an anchor ``t0``, the 30 UTC days before the UTC day of ``t0``, each proven from evidence received strictly
before ``t0``; their mean, strictly positive. A day without trades counts when it is proven. No other day stands in for an
unproven one. The reading is a function of the anchor alone, so later evidence never changes it.

Market volume (A3). The trades executed in ``[start, t)``, proven from evidence received at or before ``t``. A simulated
fill is no trade of the source and never enters either reading. No liquidity state is read or produced here.
"""

from __future__ import annotations

import bisect
from collections.abc import Callable, Sequence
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
)
from crypto_core.validation.historical_execution_economics_policy import (
    historical_execution_decimal_is_canonical,
    historical_execution_wire_int_is_valid,
)

_PREFIX = "governed_paper_market_volume"
_DAY_NS = 86_400_000_000_000
GOVERNED_PAPER_MARKET_VOLUME_CONTRACT_ID = "MARKET_VOLUME_SOURCE_QUALIFICATION_V1"
GOVERNED_PAPER_MARKET_VOLUME_QUALIFICATION_SCHEMA = "governed-paper-market-volume-qualification.v1"
GOVERNED_PAPER_MARKET_VOLUME_REVOCATION_SCHEMA = "governed-paper-market-volume-revocation.v1"
GOVERNED_PAPER_MARKET_VOLUME_CAPTURE_SCHEMA = "governed-paper-market-volume-capture.v1"
GOVERNED_PAPER_MARKET_VOLUME_REQUIRED_USE = "crypto_core_paper_protective_participation"
GOVERNED_PAPER_MARKET_VOLUME_ADV_DAYS = 30  # HD-04 A2; the policy's protective method states the same number
GOVERNED_PAPER_MARKET_VOLUME_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    ("paper_only", True),
    ("real_source_qualified", False),
    ("timestamp_origin_proven", False),
    ("venue_facts_proven", False),
    ("liquidity_state_produced", False),
    ("production_use_authorized", False),
)


class GovernedPaperMarketVolumeError(EdgeArtifactError):
    """Malformed input or a binding defect: no qualification, capture or reading is represented over it."""


class GovernedPaperMarketVolumeApprovalKind(str, Enum):
    """HUMAN_GOVERNANCE still needs a separate production authorization; TEST_ONLY_SYNTHETIC exists for tests only."""

    HUMAN_GOVERNANCE = "HUMAN_GOVERNANCE"
    TEST_ONLY_SYNTHETIC = "TEST_ONLY_SYNTHETIC"


@dataclass(frozen=True)
class GovernedPaperMarketVolumeQualification:
    """One source of executed trades; ``qualification_digest`` covers every other field.

    One engine unit of ``engine_quantity_semantics_id`` is ``native_units_per_engine_unit`` units of
    ``native_quantity_unit``, an exact positive rational text.
    """

    schema_version: str
    qualification_id: str
    revision: str
    provider: str
    dataset_channel: str
    venue: str
    instrument: str
    instrument_specification_digest: str
    source_version: str
    native_quantity_unit: str
    engine_quantity_semantics_id: str
    native_units_per_engine_unit: str
    every_executed_trade_covered: bool
    licence_reference: str
    licence_digest: str
    permitted_uses: tuple[str, ...]
    processing_by_this_system_permitted: bool
    approval_kind: GovernedPaperMarketVolumeApprovalKind
    approver_reference: str
    approval_time_ns: int
    qualification_digest: str
    production_use_authorized: bool = False


@dataclass(frozen=True)
class GovernedPaperMarketVolumeRevocation:
    """The end of one qualification from ``effective_from_ns`` on, never retroactively."""

    schema_version: str
    revocation_id: str
    qualification_digest: str
    effective_from_ns: int
    approval_kind: GovernedPaperMarketVolumeApprovalKind
    approver_reference: str
    revocation_digest: str


@dataclass(frozen=True)
class GovernedPaperMarketVolumeApprovalTable:
    """Which qualifications may be used: ``production`` lists HUMAN_GOVERNANCE digests; ``test_only`` lists none."""

    table_id: str
    admitted_kind: GovernedPaperMarketVolumeApprovalKind
    admitted_qualification_digests: tuple[str, ...]


# No separate human authorization lists any qualification digest for production use, so this table refuses every one.
GOVERNED_PAPER_MARKET_VOLUME_PRODUCTION_APPROVAL_TABLE = GovernedPaperMarketVolumeApprovalTable(
    table_id="production",
    admitted_kind=GovernedPaperMarketVolumeApprovalKind.HUMAN_GOVERNANCE,
    admitted_qualification_digests=(),
)
_APPROVAL_TABLE = GOVERNED_PAPER_MARKET_VOLUME_PRODUCTION_APPROVAL_TABLE  # tests alone install a test-only table


@dataclass(frozen=True)
class GovernedPaperMarketTrade:
    """One executed market trade as received; ``quantity`` is a canonical decimal in the native unit."""

    trade_id: str
    execution_time_ns: int
    quantity: str
    receipt_time_ns: int


@dataclass(frozen=True)
class GovernedPaperCompletenessStatement:
    """The source's statement that the trades executed in ``[start, end)`` are final: their number and total quantity."""

    interval_start_ns: int
    interval_end_ns: int
    trade_count: int
    total_quantity: str
    receipt_time_ns: int


@dataclass(frozen=True)
class GovernedPaperMarketVolumeCapture:
    """The source's trades and statements, each in receipt order, complete through ``complete_through_receipt_ns``."""

    schema_version: str
    capture_id: str
    qualification_digest: str
    complete_through_receipt_ns: int
    trades: tuple[GovernedPaperMarketTrade, ...]
    statements: tuple[GovernedPaperCompletenessStatement, ...]
    capture_digest: str


@dataclass(frozen=True)
class GovernedPaperMarketVolumeContext:
    """One market-volume source as the day seal supplies it."""

    qualification: GovernedPaperMarketVolumeQualification
    revocations: tuple[GovernedPaperMarketVolumeRevocation, ...]
    capture: GovernedPaperMarketVolumeCapture


@dataclass(frozen=True)
class GovernedPaperAdvReading:
    """The ADV an anchor on one UTC day freezes, or why none is proven.

    ``day_quantities`` are the 30 proven day totals in the native unit, oldest first; ``adv`` is their mean in the engine's
    unit, an exact rational text. ``reading_digest`` identifies the evidence and names no anchor instant.
    """

    first_day_start_ns: int
    last_day_end_ns: int
    available: bool
    reason: str
    day_quantities: tuple[str, ...]
    adv: str | None
    qualification_digest: str
    reading_digest: str


@dataclass(frozen=True)
class GovernedPaperMarketVolumeReading:
    """The market volume of ``[start_ns, time_ns)`` known at ``time_ns``, in the engine's unit, or why it is unproven."""

    start_ns: int
    time_ns: int
    available: bool
    reason: str
    trade_count: int | None
    quantity: str | None
    qualification_digest: str
    reading_digest: str


# --- helpers -----------------------------------------------------------------------------------------------------------


def _reason(code: str) -> str:
    return f"{_PREFIX}:{code}"


def _fail(code: str) -> GovernedPaperMarketVolumeError:
    return GovernedPaperMarketVolumeError(_reason(code))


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


def _digest(kind: str, *parts: object) -> str:
    return edge_sha256_text(edge_canonical_json([kind, *parts]))


def _text(value: object, name: str) -> str:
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


def _instant(value: object, name: str) -> int:
    if not historical_execution_wire_int_is_valid(value, minimum=0):
        raise _fail(f"{name}_invalid")
    return value  # type: ignore[return-value]


def _positive_rational(value: object, name: str) -> str:
    if type(value) is not str or not 0 < len(value) <= 128 or not all(char in "0123456789/" for char in value):
        raise _fail(f"{name}_invalid")
    try:
        parsed = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise _fail(f"{name}_invalid") from exc
    if parsed <= 0 or str(parsed) != value:
        raise _fail(f"{name}_invalid")
    return value


def _quantity(value: object, name: str, *, zero: bool) -> Fraction:
    if not historical_execution_decimal_is_canonical(value):
        raise _fail(f"{name}_invalid")
    parsed = Fraction(value)  # type: ignore[arg-type]
    if parsed < 0 or (parsed == 0 and not zero):
        raise _fail(f"{name}_invalid")
    return parsed


def _verify(
    artifact: object, cls: type, rebuild: Callable[[object], object], digest_field: str
) -> EdgeEvidenceVerification:
    """Re-derive one artifact through its builder; total: never raises."""

    def verdict(digest: str, reasons: tuple[str, ...]) -> EdgeEvidenceVerification:
        return EdgeEvidenceVerification(
            intact=not reasons, reason_codes=reasons, recomputed_digest=digest, canonical_json=""
        )

    if type(artifact) is not cls:
        return verdict("", (_reason(f"{cls.__name__}_malformed"),))
    try:
        rebuilt = rebuild(artifact)
    except GovernedPaperMarketVolumeError as exc:
        return verdict("", (str(exc),))
    except Exception:  # noqa: BLE001 - VERIFY_IS_TOTAL_FAIL_CLOSED_FOR_ANY_OBJECT
        return verdict("", (_reason(f"{cls.__name__}_rebuild_failed"),))
    same = _to_payload(artifact) == _to_payload(rebuilt)
    return verdict(getattr(rebuilt, digest_field), () if same else (_reason(f"{cls.__name__}_not_its_canonical_form"),))


# --- qualification, revocation, capture ----------------------------------------------------------------------------------


def build_governed_paper_market_volume_qualification(  # noqa: PLR0913 - the fields of one source record
    *,
    qualification_id: str,
    revision: str,
    provider: str,
    dataset_channel: str,
    venue: str,
    instrument: str,
    instrument_specification_digest: str,
    source_version: str,
    native_quantity_unit: str,
    engine_quantity_semantics_id: str,
    native_units_per_engine_unit: str,
    every_executed_trade_covered: bool,
    licence_reference: str,
    licence_digest: str,
    permitted_uses: tuple[str, ...],
    processing_by_this_system_permitted: bool,
    approval_kind: GovernedPaperMarketVolumeApprovalKind,
    approver_reference: str,
    approval_time_ns: int,
) -> GovernedPaperMarketVolumeQualification:
    """One market-volume source qualification (a record; never a production permission)."""

    if type(approval_kind) is not GovernedPaperMarketVolumeApprovalKind:
        raise _fail("qualification_malformed:approval_kind")
    for name, value in (
        ("instrument_specification_digest", instrument_specification_digest),
        ("licence_digest", licence_digest),
    ):
        if not edge_is_hex64(value):
            raise _fail(f"qualification_malformed:{name}")
    for name, flag in (
        ("every_executed_trade_covered", every_executed_trade_covered),
        ("processing_by_this_system_permitted", processing_by_this_system_permitted),
    ):
        if type(flag) is not bool:
            raise _fail(f"qualification_malformed:{name}")
    if type(permitted_uses) is not tuple:
        raise _fail("qualification_malformed:permitted_uses")
    uses = [_text(use, "permitted_use") for use in permitted_uses]
    if uses != sorted(set(uses)):
        raise _fail("qualification_malformed:permitted_uses_not_sorted_and_unique")
    seed = GovernedPaperMarketVolumeQualification(
        schema_version=GOVERNED_PAPER_MARKET_VOLUME_QUALIFICATION_SCHEMA,
        qualification_id=_text(qualification_id, "qualification_id"),
        revision=_text(revision, "revision"),
        provider=_text(provider, "provider"),
        dataset_channel=_text(dataset_channel, "dataset_channel"),
        venue=_text(venue, "venue"),
        instrument=_text(instrument, "instrument"),
        instrument_specification_digest=instrument_specification_digest,
        source_version=_text(source_version, "source_version"),
        native_quantity_unit=_text(native_quantity_unit, "native_quantity_unit"),
        engine_quantity_semantics_id=_text(engine_quantity_semantics_id, "engine_quantity_semantics_id"),
        native_units_per_engine_unit=_positive_rational(native_units_per_engine_unit, "native_units_per_engine_unit"),
        every_executed_trade_covered=every_executed_trade_covered,
        licence_reference=_text(licence_reference, "licence_reference"),
        licence_digest=licence_digest,
        permitted_uses=permitted_uses,
        processing_by_this_system_permitted=processing_by_this_system_permitted,
        approval_kind=approval_kind,
        approver_reference=_text(approver_reference, "approver_reference"),
        approval_time_ns=_instant(approval_time_ns, "approval_time_ns"),
        qualification_digest="",
    )
    return replace(seed, qualification_digest=edge_payload_digest(_to_payload(seed), "qualification_digest"))


def verify_governed_paper_market_volume_qualification(qualification: object) -> EdgeEvidenceVerification:
    """Re-derive a qualification through its builder (exact type, fields and digest). Total."""

    def rebuild(item: object) -> object:
        derived = ("schema_version", "qualification_digest", "production_use_authorized")
        names = [entry.name for entry in fields(GovernedPaperMarketVolumeQualification) if entry.name not in derived]
        return build_governed_paper_market_volume_qualification(**{name: getattr(item, name) for name in names})

    return _verify(qualification, GovernedPaperMarketVolumeQualification, rebuild, "qualification_digest")


def build_governed_paper_market_volume_revocation(
    *,
    revocation_id: str,
    qualification_digest: str,
    effective_from_ns: int,
    approval_kind: GovernedPaperMarketVolumeApprovalKind,
    approver_reference: str,
) -> GovernedPaperMarketVolumeRevocation:
    """The end of the qualification ``qualification_digest`` from ``effective_from_ns`` on."""

    if not edge_is_hex64(qualification_digest):
        raise _fail("revocation_malformed:qualification_digest")
    if type(approval_kind) is not GovernedPaperMarketVolumeApprovalKind:
        raise _fail("revocation_malformed:approval_kind")
    seed = GovernedPaperMarketVolumeRevocation(
        schema_version=GOVERNED_PAPER_MARKET_VOLUME_REVOCATION_SCHEMA,
        revocation_id=_text(revocation_id, "revocation_id"),
        qualification_digest=qualification_digest,
        effective_from_ns=_instant(effective_from_ns, "effective_from_ns"),
        approval_kind=approval_kind,
        approver_reference=_text(approver_reference, "approver_reference"),
        revocation_digest="",
    )
    return replace(seed, revocation_digest=edge_payload_digest(_to_payload(seed), "revocation_digest"))


def verify_governed_paper_market_volume_revocation(revocation: object) -> EdgeEvidenceVerification:
    """Re-derive a revocation through its builder. Total."""

    def rebuild(item: object) -> object:
        names = [entry.name for entry in fields(GovernedPaperMarketVolumeRevocation)]
        return build_governed_paper_market_volume_revocation(
            **{name: getattr(item, name) for name in names if name not in ("schema_version", "revocation_digest")}
        )

    return _verify(revocation, GovernedPaperMarketVolumeRevocation, rebuild, "revocation_digest")


def _in_receipt_order(records: Sequence[object], through_ns: int) -> None:
    previous = -1
    for record in records:
        received = record.receipt_time_ns  # type: ignore[attr-defined]
        if received < previous:
            raise _fail("capture_malformed:records_not_in_receipt_order")
        if received > through_ns:
            raise _fail("capture_malformed:record_received_after_the_completeness_instant")
        previous = received


def build_governed_paper_market_volume_capture(
    *,
    capture_id: str,
    qualification: GovernedPaperMarketVolumeQualification,
    complete_through_receipt_ns: int,
    trades: tuple[GovernedPaperMarketTrade, ...],
    statements: tuple[GovernedPaperCompletenessStatement, ...],
) -> GovernedPaperMarketVolumeCapture:
    """One capture of ``qualification``'s source: trades and statements, each in receipt order."""

    if not verify_governed_paper_market_volume_qualification(qualification).intact:
        raise _fail("capture_qualification_not_authentic")
    through = _instant(complete_through_receipt_ns, "complete_through_receipt_ns")
    if type(trades) is not tuple or any(type(item) is not GovernedPaperMarketTrade for item in trades):
        raise _fail("capture_malformed:trades")
    if type(statements) is not tuple or any(
        type(item) is not GovernedPaperCompletenessStatement for item in statements
    ):
        raise _fail("capture_malformed:statements")
    for trade in trades:
        _text(trade.trade_id, "trade_id")
        _quantity(trade.quantity, "trade_quantity", zero=False)
        if _instant(trade.receipt_time_ns, "receipt_time_ns") < _instant(trade.execution_time_ns, "execution_time_ns"):
            raise _fail("capture_malformed:trade_received_before_its_execution")
    for statement in statements:
        start = _instant(statement.interval_start_ns, "interval_start_ns")
        end = _instant(statement.interval_end_ns, "interval_end_ns")
        if start >= end:
            raise _fail("capture_malformed:statement_interval_empty")
        if _instant(statement.receipt_time_ns, "receipt_time_ns") < end:
            raise _fail("capture_malformed:statement_received_before_its_interval_ended")
        count = _instant(statement.trade_count, "trade_count")
        total = _quantity(statement.total_quantity, "total_quantity", zero=True)
        if (count == 0) is not (total == 0):
            raise _fail("capture_malformed:statement_count_and_quantity_disagree")
    _in_receipt_order(trades, through)
    _in_receipt_order(statements, through)
    seed = GovernedPaperMarketVolumeCapture(
        schema_version=GOVERNED_PAPER_MARKET_VOLUME_CAPTURE_SCHEMA,
        capture_id=_text(capture_id, "capture_id"),
        qualification_digest=qualification.qualification_digest,
        complete_through_receipt_ns=through,
        trades=trades,
        statements=statements,
        capture_digest="",
    )
    return replace(seed, capture_digest=edge_payload_digest(_to_payload(seed), "capture_digest"))


def verify_governed_paper_market_volume_capture(capture: object, qualification: object) -> EdgeEvidenceVerification:
    """Re-derive a capture of ``qualification`` through its builder. Total."""

    def rebuild(item: object) -> object:
        return build_governed_paper_market_volume_capture(
            capture_id=item.capture_id,  # type: ignore[attr-defined]
            qualification=qualification,  # type: ignore[arg-type]
            complete_through_receipt_ns=item.complete_through_receipt_ns,  # type: ignore[attr-defined]
            trades=item.trades,  # type: ignore[attr-defined]
            statements=item.statements,  # type: ignore[attr-defined]
        )

    return _verify(capture, GovernedPaperMarketVolumeCapture, rebuild, "capture_digest")


def governed_paper_market_volume_canonical_context(
    context: object, *, instrument: str
) -> GovernedPaperMarketVolumeContext:
    """A context whose qualification, revocations and capture are authentic, of ``instrument`` and of one another."""

    if type(context) is not GovernedPaperMarketVolumeContext:
        raise _fail("context_malformed")
    qualification = context.qualification
    if not verify_governed_paper_market_volume_qualification(qualification).intact:
        raise _fail("qualification_not_authentic")
    if qualification.instrument != instrument:
        raise _fail("qualification_of_another_instrument")
    if type(context.revocations) is not tuple:
        raise _fail("revocations_malformed")
    previous = -1
    for revocation in context.revocations:
        if not verify_governed_paper_market_volume_revocation(revocation).intact:
            raise _fail("revocation_not_authentic")
        if revocation.qualification_digest != qualification.qualification_digest:
            raise _fail("revocation_foreign")
        if revocation.effective_from_ns < previous:
            raise _fail("revocations_not_ordered")
        previous = revocation.effective_from_ns
    if not verify_governed_paper_market_volume_capture(context.capture, qualification).intact:
        raise _fail("capture_not_authentic")
    return context


# --- the approval table ----------------------------------------------------------------------------------------------------


def _canonical_table(table: object) -> GovernedPaperMarketVolumeApprovalTable:
    if type(table) is not GovernedPaperMarketVolumeApprovalTable:
        raise _fail("approval_table_malformed")
    digests, kind = table.admitted_qualification_digests, table.admitted_kind
    if type(digests) is not tuple or any(not edge_is_hex64(item) for item in digests):
        raise _fail("approval_table_malformed")
    production = table.table_id == "production" and kind is GovernedPaperMarketVolumeApprovalKind.HUMAN_GOVERNANCE
    test_only = table.table_id == "test_only" and kind is GovernedPaperMarketVolumeApprovalKind.TEST_ONLY_SYNTHETIC
    if production or (test_only and not digests):
        return table
    raise _fail("approval_table_malformed")


def governed_paper_market_volume_admission(
    table: GovernedPaperMarketVolumeApprovalTable, qualification: GovernedPaperMarketVolumeQualification
) -> str:
    """Why ``qualification`` may not be used under ``table`` (empty when it may)."""

    table = _canonical_table(table)
    synthetic = qualification.approval_kind is GovernedPaperMarketVolumeApprovalKind.TEST_ONLY_SYNTHETIC
    if table.table_id == "production":
        if synthetic:
            return "synthetic_qualification_refused_on_the_production_table"
        if qualification.qualification_digest not in table.admitted_qualification_digests:
            return "qualification_not_authorized_for_production_use"
        return ""
    return "" if synthetic else "only_test_only_synthetic_qualifications_on_the_test_only_table"


def governed_paper_market_volume_active_table() -> GovernedPaperMarketVolumeApprovalTable:
    """The active approval table (the production table unless a test installed the test-only one)."""

    return _canonical_table(_APPROVAL_TABLE)


# --- the readings ------------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Known:
    """What was received before one instant: the contents of every trade identity, and the statements."""

    contents: dict[str, set[tuple[int, Fraction]]]
    statements: tuple[GovernedPaperCompletenessStatement, ...]


@dataclass(frozen=True)
class _Interval:
    """One interval's unique trades, ordered by execution then identity, or why their set is not proven."""

    reason: str
    trades: tuple[tuple[int, str, Fraction], ...] = ()

    @property
    def quantity(self) -> Fraction:
        return sum((item[2] for item in self.trades), Fraction(0))


def _members(known: _Known, start_ns: int, end_ns: int) -> _Interval:
    """The unique trades of ``[start, end)``; an identity with a second content anywhere makes the set ambiguous."""

    found: list[tuple[int, str, Fraction]] = []
    for trade_id, contents in known.contents.items():
        inside = [item for item in contents if start_ns <= item[0] < end_ns]
        if inside and len(contents) > 1:
            return _Interval("trade_identity_with_conflicting_contents")
        found.extend((executed, trade_id, quantity) for executed, quantity in inside)
    return _Interval("", tuple(sorted(found)))


def _proven(known: _Known, start_ns: int, end_ns: int) -> _Interval:
    """The trades of ``[start, end)`` when statements cover it without a gap and none that touches it is contradicted."""

    touching = [
        item for item in known.statements if item.interval_start_ns < end_ns and item.interval_end_ns > start_ns
    ]
    covered = start_ns
    for statement in sorted(touching, key=lambda item: item.interval_start_ns):
        if statement.interval_start_ns > covered:
            break
        covered = max(covered, statement.interval_end_ns)
    if covered < end_ns:
        return _Interval("interval_without_complete_coverage")
    for statement in touching:
        stated = _members(known, statement.interval_start_ns, statement.interval_end_ns)
        if stated.reason:
            return stated
        if (len(stated.trades), stated.quantity) != (statement.trade_count, Fraction(statement.total_quantity)):
            return _Interval("completeness_statement_contradicted_by_the_received_trades")
    return _members(known, start_ns, end_ns)


class GovernedPaperMarketVolumeReadings:
    """The readings of one source context for one instrument and one engine quantity semantics.

    The context is re-proven once here (``None``: no source at all). Every reading is a pure function of the instants it is
    asked for, so the class only avoids proving the same capture again. It is final: a subclass could skip that proof.
    """

    def __init_subclass__(cls, **kwargs: object) -> None:
        raise TypeError(_reason("readings_are_final"))

    def __init__(
        self, context: GovernedPaperMarketVolumeContext | None, *, instrument: str, quantity_semantics_id: str
    ) -> None:
        _text(instrument, "instrument")
        _text(quantity_semantics_id, "quantity_semantics_id")
        self._context: GovernedPaperMarketVolumeContext | None = None
        self.qualification_digest = ""
        self._refused = "no_market_volume_source_supplied"
        self._known: dict[tuple[int, int], _Known] = {}
        if context is None:
            return
        self._context = governed_paper_market_volume_canonical_context(context, instrument=instrument)
        qualification, capture = context.qualification, context.capture
        self.qualification_digest = qualification.qualification_digest
        self._refused = governed_paper_market_volume_admission(
            governed_paper_market_volume_active_table(), qualification
        )
        if not self._refused and (
            not qualification.processing_by_this_system_permitted
            or GOVERNED_PAPER_MARKET_VOLUME_REQUIRED_USE not in qualification.permitted_uses
        ):
            self._refused = "source_rights_do_not_permit_this_use"
        if not self._refused and not qualification.every_executed_trade_covered:
            self._refused = "source_does_not_cover_every_executed_trade"
        if not self._refused and qualification.engine_quantity_semantics_id != quantity_semantics_id:
            self._refused = "no_unit_conversion_for_the_engine_quantity"
        self._native = Fraction(qualification.native_units_per_engine_unit)
        self._trade_receipts = [item.receipt_time_ns for item in capture.trades]
        self._statement_receipts = [item.receipt_time_ns for item in capture.statements]

    def _unusable(self, before_ns: int, time_ns: int) -> str:
        """Why the source proves nothing at ``time_ns`` from what was known before ``before_ns``."""

        if self._refused or self._context is None:
            return self._refused
        qualification, capture = self._context.qualification, self._context.capture
        if qualification.approval_time_ns >= before_ns:
            return "qualification_not_yet_approved"
        if any(item.effective_from_ns <= time_ns for item in self._context.revocations):
            return "qualification_revoked"
        if capture.complete_through_receipt_ns < before_ns - 1:
            return "capture_not_complete_at_the_instant"
        return ""

    def _knowledge(self, before_ns: int) -> _Known:
        capture = self._context.capture  # type: ignore[union-attr]
        trades = bisect.bisect_left(self._trade_receipts, before_ns)
        statements = bisect.bisect_left(self._statement_receipts, before_ns)
        key = (trades, statements)
        if key not in self._known:
            contents: dict[str, set[tuple[int, Fraction]]] = {}
            for item in capture.trades[:trades]:
                contents.setdefault(item.trade_id, set()).add((item.execution_time_ns, Fraction(item.quantity)))
            self._known[key] = _Known(contents, capture.statements[:statements])
        return self._known[key]

    def adv(self, anchor_ns: int) -> GovernedPaperAdvReading:
        """The ADV frozen by a reference that starts at ``anchor_ns`` (HD-04 A2)."""

        _instant(anchor_ns, "anchor_ns")
        end = anchor_ns // _DAY_NS * _DAY_NS
        first = end - GOVERNED_PAPER_MARKET_VOLUME_ADV_DAYS * _DAY_NS
        reason, days = self._unusable(anchor_ns, anchor_ns), []
        if not reason and first < 0:
            reason = "fewer_than_30_days_before_the_anchor"
        if not reason:
            known = self._knowledge(anchor_ns)
            for start in range(first, end, _DAY_NS):
                day = _proven(known, start, start + _DAY_NS)
                if day.reason:
                    reason = f"day_{(start - first) // _DAY_NS}_of_30:{day.reason}"
                    break
                days.append(day)
        total = sum((item.quantity for item in days), Fraction(0))
        if not reason and total == 0:
            reason = "adv_not_positive"
        digest = _digest(
            "governed_paper_adv_reading",
            self.qualification_digest,
            end,
            reason,
            [[[executed, name, str(quantity)] for executed, name, quantity in item.trades] for item in days],
        )
        return GovernedPaperAdvReading(
            first_day_start_ns=max(first, 0),
            last_day_end_ns=end,
            available=not reason,
            reason=reason or "thirty_complete_days_known_before_the_anchor",
            day_quantities=() if reason else tuple(str(item.quantity) for item in days),
            adv=None if reason else str(total / GOVERNED_PAPER_MARKET_VOLUME_ADV_DAYS / self._native),
            qualification_digest=self.qualification_digest,
            reading_digest=digest,
        )

    def adv_steps(self, start_ns: int, end_ns: int) -> tuple[tuple[int, GovernedPaperAdvReading], ...]:
        """Every ADV reading an anchor in ``[start, end)`` can freeze, each with the first anchor that freezes it.

        It is ``adv`` itself, asked wherever its answer can change: at a UTC midnight, where the source starts, ends or is
        revoked, and just after every receipt that bears on the 30 days (``_receipts_behind_an_adv``).
        """

        if _instant(start_ns, "start_ns") >= _instant(end_ns, "end_ns"):
            raise _fail("adv_steps_interval_empty")
        instants = {start_ns, *range((start_ns // _DAY_NS + 1) * _DAY_NS, end_ns, _DAY_NS)}
        if self._context is not None:
            instants.add(self._context.qualification.approval_time_ns + 1)
            instants.add(self._context.capture.complete_through_receipt_ns + 2)
            instants.update(item.effective_from_ns for item in self._context.revocations)
            instants.update(self._receipts_behind_an_adv(self._context.capture, start_ns, end_ns))
        steps: list[tuple[int, GovernedPaperAdvReading]] = []
        for instant in sorted(item for item in instants if start_ns <= item < end_ns):
            reading = self.adv(instant)
            if not steps or reading != steps[-1][1]:
                steps.append((instant, reading))
        return tuple(steps)

    def _receipts_behind_an_adv(
        self, capture: GovernedPaperMarketVolumeCapture, start_ns: int, end_ns: int
    ) -> set[int]:
        """The instants of ``[start, end)`` that follow a receipt which can change the ADV asked for there.

        What counts is not where the received trade itself was executed. Once an identity has two contents, no interval that
        holds one of them is proven, so a trade of today matters when an earlier content of its identity lies in the 30
        days. A statement that reaches out of the 30 days is contradicted there as well. So a trade bears on them when a
        content received for its identity lies in them or in such a statement, and a statement when it touches them.
        """

        span = GOVERNED_PAPER_MARKET_VOLUME_ADV_DAYS * _DAY_NS
        found: set[int] = set()
        for statement in capture.statements:
            instant = statement.receipt_time_ns + 1
            end = instant // _DAY_NS * _DAY_NS
            if (
                start_ns <= instant < end_ns
                and statement.interval_start_ns < end
                and statement.interval_end_ns > end - span
            ):
                found.add(instant)
        executed: dict[str, list[int]] = {}  # what was received so far, by identity
        reaching: dict[int, list[GovernedPaperCompletenessStatement]] = {}  # by the day of the anchor
        for trade in capture.trades:
            contents = executed.setdefault(trade.trade_id, [])
            contents.append(trade.execution_time_ns)
            instant = trade.receipt_time_ns + 1
            if not start_ns <= instant < end_ns:
                continue
            end = instant // _DAY_NS * _DAY_NS
            if end not in reaching:
                reaching[end] = [
                    item
                    for item in capture.statements
                    if any(item.interval_start_ns < edge < item.interval_end_ns for edge in (end - span, end))
                ]
            intervals = [(end - span, end)]
            intervals += [
                (item.interval_start_ns, item.interval_end_ns)
                for item in reaching[end]
                if item.receipt_time_ns < instant
            ]
            if any(first <= content < last for content in contents for first, last in intervals):
                found.add(instant)
        return found

    def market_volume(self, start_ns: int, time_ns: int) -> GovernedPaperMarketVolumeReading:
        """The market volume executed in ``[start_ns, time_ns)`` and known at ``time_ns`` (HD-04 A3)."""

        if _instant(start_ns, "start_ns") > _instant(time_ns, "time_ns"):
            raise _fail("market_volume_interval_reversed")
        reason, found = self._unusable(time_ns + 1, time_ns), _Interval("")
        if not reason and start_ns < time_ns:
            found = _proven(self._knowledge(time_ns + 1), start_ns, time_ns)
            reason = found.reason
        digest = _digest(
            "governed_paper_market_volume_reading",
            self.qualification_digest,
            start_ns,
            time_ns,
            reason,
            [] if reason else [[executed, name, str(quantity)] for executed, name, quantity in found.trades],
        )
        return GovernedPaperMarketVolumeReading(
            start_ns=start_ns,
            time_ns=time_ns,
            available=not reason,
            reason=reason or "complete_interval_known_at_the_instant",
            trade_count=None if reason else len(found.trades),
            quantity=None if reason else str(found.quantity / self._native),
            qualification_digest=self.qualification_digest,
            reading_digest=digest,
        )


__all__ = [
    "GOVERNED_PAPER_MARKET_VOLUME_ADV_DAYS",
    "GOVERNED_PAPER_MARKET_VOLUME_CAPTURE_SCHEMA",
    "GOVERNED_PAPER_MARKET_VOLUME_CONTRACT_ID",
    "GOVERNED_PAPER_MARKET_VOLUME_NON_CLAIM_FLAGS",
    "GOVERNED_PAPER_MARKET_VOLUME_PRODUCTION_APPROVAL_TABLE",
    "GOVERNED_PAPER_MARKET_VOLUME_QUALIFICATION_SCHEMA",
    "GOVERNED_PAPER_MARKET_VOLUME_REQUIRED_USE",
    "GOVERNED_PAPER_MARKET_VOLUME_REVOCATION_SCHEMA",
    "GovernedPaperAdvReading",
    "GovernedPaperCompletenessStatement",
    "GovernedPaperMarketTrade",
    "GovernedPaperMarketVolumeApprovalKind",
    "GovernedPaperMarketVolumeApprovalTable",
    "GovernedPaperMarketVolumeCapture",
    "GovernedPaperMarketVolumeContext",
    "GovernedPaperMarketVolumeError",
    "GovernedPaperMarketVolumeQualification",
    "GovernedPaperMarketVolumeReading",
    "GovernedPaperMarketVolumeReadings",
    "GovernedPaperMarketVolumeRevocation",
    "build_governed_paper_market_volume_capture",
    "build_governed_paper_market_volume_qualification",
    "build_governed_paper_market_volume_revocation",
    "governed_paper_market_volume_active_table",
    "governed_paper_market_volume_admission",
    "governed_paper_market_volume_canonical_context",
    "verify_governed_paper_market_volume_capture",
    "verify_governed_paper_market_volume_qualification",
    "verify_governed_paper_market_volume_revocation",
]
