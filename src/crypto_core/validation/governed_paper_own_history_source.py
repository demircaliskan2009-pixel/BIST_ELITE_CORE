"""What an own-history measurement may rest on (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``): the qualified source of a lineage's
publications, its coverage statements and the releases of its quarantines.

Design authority: ``docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md`` (P-1 to P-3, RD-7, RD-12, RD-13 and
the gates E-1, E-2, R-2, R-3). Paper-only, exact, deterministic and fail-closed; no IO, clock, randomness, network or
environment.

A replay proves what its dataset holds, never that the dataset holds everything that was published. So three things come
from outside it, each a digest-bound artifact that an approval table admits:

* ``GovernedPaperOwnHistoryQualification``: which exchange, instrument and three series (funding, mark, order book) the
  lineage's dataset is, and which executed strategy binding its signal comes from (E-1, E-2). It ends with a revocation,
  never retroactively.
* ``GovernedPaperOwnHistoryCapture``: coverage segments. Each states that the dataset holds every publication of one series
  that became visible in ``[start, end)``, names their number and digest, and says from when on that is known. A live capture
  is known as it runs (``known_from_ns`` at or before ``start``); one completed later acts from its own knowledge instant.
  The segments of one series never overlap. Outside every segment nothing is known about what is missing.
* ``GovernedPaperEdgeHealthRelease``: the separate authorization to end one QUARANTINE, naming its entry, the fresh EF-7
  decision it rests on, from when that decision was known, and the release coordinate.

Trust boundary. The builders and verifiers prove form, identity and digest; the derivation proves every segment against the
dataset's own records. Who approved an artifact, whether a source really missed nothing and when a decision was really known
stay unproven here (E-1, E-2, R-2, R-3). The production table therefore admits no qualification and no release, so on the
production path no reading of the own history is ever defined. Only a test installs the test-only table.
"""

from __future__ import annotations

import bisect
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, fields, is_dataclass, replace
from enum import Enum

from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    EdgeEvidenceStatus,
    EdgeEvidenceVerification,
    EdgeGateVerdict,
    edge_authority_binding_snapshot,
    edge_canonical_json,
    edge_is_hex64,
    edge_payload_digest,
    edge_scope_violation,
    edge_sha256_text,
)
from crypto_core.validation.edge_kill_quarantine_decision import (
    EdgeKillQuarantineDecision,
    EdgeLifecycleState,
    verify_edge_kill_quarantine_decision,
)
from crypto_core.validation.edge_paper_admission_decision import (
    EdgePaperAdmissionDecision,
    verify_edge_paper_admission_decision,
)
from crypto_core.validation.edge_walk_forward_oos_evidence import (
    edge_walk_forward_oos_evidence_digest,
    edge_walk_forward_oos_evidence_from_payload,
)
from crypto_core.validation.governed_paper_execution_authority import GovernedPaperGenesisAuthority
from crypto_core.validation.historical_execution_economics_policy import historical_execution_wire_int_is_valid
from crypto_core.validation.historical_pit_dataset import HistoricalPitRecord

_PREFIX = "governed_paper_own_history_source"

GOVERNED_PAPER_OWN_HISTORY_QUALIFICATION_SCHEMA = "governed-paper-own-history-qualification.v1"
GOVERNED_PAPER_OWN_HISTORY_REVOCATION_SCHEMA = "governed-paper-own-history-revocation.v1"
GOVERNED_PAPER_OWN_HISTORY_CAPTURE_SCHEMA = "governed-paper-own-history-capture.v1"
GOVERNED_PAPER_EDGE_HEALTH_RELEASE_SCHEMA = "governed-paper-edge-health-release.v1"
# The lifecycle subject an EF-7 decision shares with the lineage's own lifecycle genesis (EF-8's subject).
_SUBJECT_FIELDS = (
    "candidate_strategy_id",
    "edge_family",
    "strategy_id",
    "strategy_version",
    "strategy_spec_digest",
    "strategy_spec_admission_digest",
    "source_manifest_digest",
    "market_type",
    "pinned_instrument_universe",
    "paper_sleeve_id",
)


class GovernedPaperOwnHistorySourceError(EdgeArtifactError):
    """Malformed input or a binding defect: no source, capture or release is represented over it."""


class GovernedPaperOwnHistoryApprovalKind(str, Enum):
    """HUMAN_GOVERNANCE still needs a separate production authorization; TEST_ONLY_SYNTHETIC exists for tests only."""

    HUMAN_GOVERNANCE = "HUMAN_GOVERNANCE"
    TEST_ONLY_SYNTHETIC = "TEST_ONLY_SYNTHETIC"


class GovernedPaperOwnHistorySeries(str, Enum):
    """The three series a lineage's engine reads."""

    FUNDING = "FUNDING"
    MARK = "MARK"
    ORDER_BOOK = "ORDER_BOOK"


# Every one of them, written out: a capture is checked series by series.
_SERIES = (
    GovernedPaperOwnHistorySeries.FUNDING,
    GovernedPaperOwnHistorySeries.MARK,
    GovernedPaperOwnHistorySeries.ORDER_BOOK,
)


@dataclass(frozen=True)
class GovernedPaperOwnHistoryLineage:
    """The one-edge lineage a history belongs to, from a verified genesis authority (never from a caller's fields).

    One sleeve runs one admitted variant on one instrument, and its equity basis is its own initial equity, so every change
    of the engine's equity is that edge's: a fill, a fee, a settlement or a mark. No other flow is representable.
    """

    genesis_digest: str
    genesis_start_ns: int
    sleeve_id: str
    edge_id: str
    instrument: str
    initial_equity: str
    strategy_spec_digest: str
    executable_binding_digest: str
    profile_semantics_digest: str
    parameter_assignment_digest: str
    economics_policy_digest: str
    equity_basis_policy_digest: str
    lifecycle_subject_digest: str
    lifecycle_genesis_digest: str
    paper_admission_digest: str
    walk_forward_evidence_digest: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryQualification:
    """One qualified source of a lineage's publications and the executed binding its signal comes from."""

    schema_version: str
    qualification_id: str
    revision: str
    provider: str
    exchange: str
    instrument: str
    funding_series_id: str
    mark_series_id: str
    order_book_series_id: str
    profile_id: str
    profile_semantics_digest: str
    executable_binding_digest: str
    approval_kind: GovernedPaperOwnHistoryApprovalKind
    approver_reference: str
    approval_time_ns: int
    qualification_digest: str
    production_use_authorized: bool = False


@dataclass(frozen=True)
class GovernedPaperOwnHistoryRevocation:
    """The end of one qualification from ``effective_from_ns`` on, never retroactively."""

    schema_version: str
    revocation_id: str
    qualification_digest: str
    effective_from_ns: int
    approval_kind: GovernedPaperOwnHistoryApprovalKind
    approver_reference: str
    revocation_digest: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryCoverage:
    """Every publication of ``series`` that became visible in ``[start_ns, end_ns)`` is in the lineage's dataset."""

    series: GovernedPaperOwnHistorySeries
    start_ns: int
    end_ns: int
    known_from_ns: int
    record_count: int
    records_digest: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryCapture:
    """The coverage segments of one qualified source, in the order they became known."""

    schema_version: str
    capture_id: str
    qualification_digest: str
    segments: tuple[GovernedPaperOwnHistoryCoverage, ...]
    capture_digest: str


@dataclass(frozen=True)
class GovernedPaperEdgeHealthRelease:
    """The separate authorization to end the QUARANTINE entered at ``quarantine_entry_ns``, at ``release_ns``."""

    schema_version: str
    release_id: str
    genesis_digest: str
    edge_id: str
    lifecycle_subject_digest: str
    quarantine_entry_ns: int
    revalidation_decision_digest: str
    revalidation_known_ns: int
    release_ns: int
    approval_kind: GovernedPaperOwnHistoryApprovalKind
    approver_reference: str
    approval_time_ns: int
    release_digest: str
    production_use_authorized: bool = False


@dataclass(frozen=True)
class GovernedPaperOwnHistoryApprovalTable:
    """Which artifacts may be used: ``production`` lists HUMAN_GOVERNANCE digests; ``test_only`` lists none."""

    table_id: str
    admitted_kind: GovernedPaperOwnHistoryApprovalKind
    admitted_qualification_digests: tuple[str, ...]
    admitted_release_digests: tuple[str, ...]


# No separate human authorization lists any digest for production use, so this table refuses every artifact.
GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_APPROVAL_TABLE = GovernedPaperOwnHistoryApprovalTable(
    table_id="production",
    admitted_kind=GovernedPaperOwnHistoryApprovalKind.HUMAN_GOVERNANCE,
    admitted_qualification_digests=(),
    admitted_release_digests=(),
)
_APPROVAL_TABLE = GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_APPROVAL_TABLE  # tests alone install a test-only table


@dataclass(frozen=True)
class GovernedPaperOwnHistoryContext:
    """What the day seal supplies about a lineage's own history: one source, or none, and its quarantine releases.

    ``revalidations`` are the EF-7 decisions the releases name, each once and in the order they first name them. A context
    without a source opts in all the same: nothing it would have to prove is then defined.
    """

    qualification: GovernedPaperOwnHistoryQualification | None = None
    revocations: tuple[GovernedPaperOwnHistoryRevocation, ...] = ()
    capture: GovernedPaperOwnHistoryCapture | None = None
    releases: tuple[GovernedPaperEdgeHealthRelease, ...] = ()
    revalidations: tuple[EdgePaperAdmissionDecision, ...] = ()


@dataclass(frozen=True)
class GovernedPaperOwnHistoryBinding:
    """The identities of one context, as a day seal binds them. The releases name their revalidations."""

    qualification_digest: str = ""
    revocation_digests: tuple[str, ...] = ()
    capture_digest: str = ""
    capture_segment_count: int = 0
    release_digests: tuple[str, ...] = ()


# --- helpers -----------------------------------------------------------------------------------------------------------


def _reason(code: str) -> str:
    return f"{_PREFIX}:{code}"


def _fail(code: str) -> GovernedPaperOwnHistorySourceError:
    return GovernedPaperOwnHistorySourceError(_reason(code))


def _serialize(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        return {item.name: _serialize(getattr(value, item.name)) for item in fields(value)}
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [_serialize(item) for item in value]
    return value


def _payload(artifact: object) -> dict[str, object]:
    return _serialize(artifact)  # type: ignore[return-value]


def _sealed(artifact: object, digest_field: str) -> object:
    return replace(artifact, **{digest_field: edge_payload_digest(_payload(artifact), digest_field)})  # type: ignore[type-var]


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


def _hex(value: object, name: str) -> str:
    if not edge_is_hex64(value):
        raise _fail(f"{name}_invalid")
    return value  # type: ignore[return-value]


def _instant(value: object, name: str) -> int:
    if not historical_execution_wire_int_is_valid(value, minimum=0):
        raise _fail(f"{name}_invalid")
    return value  # type: ignore[return-value]


def _kind(value: object) -> GovernedPaperOwnHistoryApprovalKind:
    if type(value) is not GovernedPaperOwnHistoryApprovalKind:
        raise _fail("approval_kind_invalid")
    return value


def _verify(
    artifact: object, cls: type, build: Callable[..., object], digest_field: str, derived: Iterable[str] = ()
) -> EdgeEvidenceVerification:
    """Re-derive one artifact through its builder; total: never raises."""

    def verdict(digest: str, reasons: tuple[str, ...]) -> EdgeEvidenceVerification:
        return EdgeEvidenceVerification(
            intact=not reasons, reason_codes=reasons, recomputed_digest=digest, canonical_json=""
        )

    if type(artifact) is not cls:
        return verdict("", (_reason(f"{cls.__name__}_malformed"),))
    skipped = {"schema_version", digest_field, "production_use_authorized", *derived}
    try:
        names = [item.name for item in fields(cls) if item.name not in skipped]
        rebuilt = build(**{name: getattr(artifact, name) for name in names})
    except GovernedPaperOwnHistorySourceError as exc:
        return verdict("", (str(exc),))
    except Exception:  # noqa: BLE001 - VERIFY_IS_TOTAL_FAIL_CLOSED_FOR_ANY_OBJECT
        return verdict("", (_reason(f"{cls.__name__}_rebuild_failed"),))
    same = _payload(artifact) == _payload(rebuilt)
    return verdict(getattr(rebuilt, digest_field), () if same else (_reason(f"{cls.__name__}_not_its_canonical_form"),))


# --- the artifacts -----------------------------------------------------------------------------------------------------


def governed_paper_own_history_lineage(authority: GovernedPaperGenesisAuthority) -> GovernedPaperOwnHistoryLineage:
    """The lineage of a verified genesis authority (module and class docstrings)."""

    if type(authority) is not GovernedPaperGenesisAuthority:
        raise _fail("genesis_authority_malformed")
    genesis = authority.genesis
    return GovernedPaperOwnHistoryLineage(
        genesis_digest=genesis.genesis_digest,
        genesis_start_ns=genesis.genesis_start_ns,
        sleeve_id=genesis.sleeve_id,
        edge_id=genesis.admitted_variant_id,
        instrument=genesis.instrument,
        initial_equity=authority.economics_policy.initial_equity,
        strategy_spec_digest=genesis.strategy_spec_digest,
        executable_binding_digest=genesis.executable_binding_digest,
        profile_semantics_digest=genesis.profile_semantics_digest,
        parameter_assignment_digest=genesis.parameter_assignment_digest,
        economics_policy_digest=genesis.economics_policy_digest,
        equity_basis_policy_digest=genesis.equity_basis_policy_digest,
        lifecycle_subject_digest=genesis.lifecycle_subject_digest,
        lifecycle_genesis_digest=genesis.lifecycle_genesis_digest,
        paper_admission_digest=genesis.paper_admission_digest,
        walk_forward_evidence_digest=genesis.walk_forward_evidence_digest,
    )


def build_governed_paper_own_history_qualification(  # noqa: PLR0913 - the fields of one source record
    *,
    qualification_id: str,
    revision: str,
    provider: str,
    exchange: str,
    instrument: str,
    funding_series_id: str,
    mark_series_id: str,
    order_book_series_id: str,
    profile_id: str,
    profile_semantics_digest: str,
    executable_binding_digest: str,
    approval_kind: GovernedPaperOwnHistoryApprovalKind,
    approver_reference: str,
    approval_time_ns: int,
) -> GovernedPaperOwnHistoryQualification:
    """One source qualification (a record; never a production permission)."""

    return _sealed(  # type: ignore[return-value]
        GovernedPaperOwnHistoryQualification(
            schema_version=GOVERNED_PAPER_OWN_HISTORY_QUALIFICATION_SCHEMA,
            qualification_id=_text(qualification_id, "qualification_id"),
            revision=_text(revision, "revision"),
            provider=_text(provider, "provider"),
            exchange=_text(exchange, "exchange"),
            instrument=_text(instrument, "instrument"),
            funding_series_id=_text(funding_series_id, "funding_series_id"),
            mark_series_id=_text(mark_series_id, "mark_series_id"),
            order_book_series_id=_text(order_book_series_id, "order_book_series_id"),
            profile_id=_text(profile_id, "profile_id"),
            profile_semantics_digest=_hex(profile_semantics_digest, "profile_semantics_digest"),
            executable_binding_digest=_hex(executable_binding_digest, "executable_binding_digest"),
            approval_kind=_kind(approval_kind),
            approver_reference=_text(approver_reference, "approver_reference"),
            approval_time_ns=_instant(approval_time_ns, "approval_time_ns"),
            qualification_digest="",
        ),
        "qualification_digest",
    )


def verify_governed_paper_own_history_qualification(qualification: object) -> EdgeEvidenceVerification:
    """Re-derive a qualification through its builder. Total."""

    return _verify(
        qualification,
        GovernedPaperOwnHistoryQualification,
        build_governed_paper_own_history_qualification,
        "qualification_digest",
    )


def build_governed_paper_own_history_revocation(
    *,
    revocation_id: str,
    qualification_digest: str,
    effective_from_ns: int,
    approval_kind: GovernedPaperOwnHistoryApprovalKind,
    approver_reference: str,
) -> GovernedPaperOwnHistoryRevocation:
    """The end of the qualification ``qualification_digest`` from ``effective_from_ns`` on."""

    return _sealed(  # type: ignore[return-value]
        GovernedPaperOwnHistoryRevocation(
            schema_version=GOVERNED_PAPER_OWN_HISTORY_REVOCATION_SCHEMA,
            revocation_id=_text(revocation_id, "revocation_id"),
            qualification_digest=_hex(qualification_digest, "qualification_digest"),
            effective_from_ns=_instant(effective_from_ns, "effective_from_ns"),
            approval_kind=_kind(approval_kind),
            approver_reference=_text(approver_reference, "approver_reference"),
            revocation_digest="",
        ),
        "revocation_digest",
    )


def verify_governed_paper_own_history_revocation(revocation: object) -> EdgeEvidenceVerification:
    """Re-derive a revocation through its builder. Total."""

    return _verify(
        revocation, GovernedPaperOwnHistoryRevocation, build_governed_paper_own_history_revocation, "revocation_digest"
    )


def governed_paper_own_history_visibility(record: HistoricalPitRecord) -> int | None:
    """The engine's visibility of one record: available and final, or never."""

    return None if record.finalized_at_ns is None else max(record.available_at_ns, record.finalized_at_ns)


def governed_paper_own_history_coverage(
    records: Iterable[HistoricalPitRecord],
    *,
    series: GovernedPaperOwnHistorySeries,
    series_id: str,
    instrument: str,
    start_ns: int,
    end_ns: int,
    known_from_ns: int,
) -> GovernedPaperOwnHistoryCoverage:
    """The coverage segment that ``records`` answer to: their number and digest over ``[start_ns, end_ns)``."""

    if type(series) is not GovernedPaperOwnHistorySeries:
        raise _fail("coverage_series_invalid")
    found = []
    for record in records:
        if record.series_id != series_id or record.instrument != instrument:
            continue
        visible = governed_paper_own_history_visibility(record)
        if visible is not None and start_ns <= visible < end_ns:
            found.append((visible, record.event_time_ns, record.sequence_id, record.record_digest))
    found.sort()
    return GovernedPaperOwnHistoryCoverage(
        series=series,
        start_ns=_instant(start_ns, "coverage_start_ns"),
        end_ns=_instant(end_ns, "coverage_end_ns"),
        known_from_ns=_instant(known_from_ns, "coverage_known_from_ns"),
        record_count=len(found),
        records_digest=edge_sha256_text(edge_canonical_json([item[3] for item in found])),
    )


def build_governed_paper_own_history_capture(
    *, capture_id: str, qualification_digest: str, segments: tuple[GovernedPaperOwnHistoryCoverage, ...]
) -> GovernedPaperOwnHistoryCapture:
    """The coverage segments of one source, in the order they became known; those of one series never overlap."""

    if type(segments) is not tuple or any(type(item) is not GovernedPaperOwnHistoryCoverage for item in segments):
        raise _fail("capture_malformed:segments")
    previous = -1
    for item in segments:
        if type(item.series) is not GovernedPaperOwnHistorySeries:
            raise _fail("capture_malformed:series")
        if _instant(item.start_ns, "coverage_start_ns") >= _instant(item.end_ns, "coverage_end_ns"):
            raise _fail("capture_malformed:segment_empty")
        _instant(item.record_count, "coverage_record_count")
        _hex(item.records_digest, "coverage_records_digest")
        if _instant(item.known_from_ns, "coverage_known_from_ns") < previous:
            raise _fail("capture_malformed:segments_not_in_knowledge_order")
        previous = item.known_from_ns
    for series in _SERIES:
        spans = sorted((item.start_ns, item.end_ns) for item in segments if item.series is series)
        if any(later[0] < earlier[1] for earlier, later in zip(spans, spans[1:], strict=False)):
            raise _fail("capture_malformed:segments_overlap")
    return _sealed(  # type: ignore[return-value]
        GovernedPaperOwnHistoryCapture(
            schema_version=GOVERNED_PAPER_OWN_HISTORY_CAPTURE_SCHEMA,
            capture_id=_text(capture_id, "capture_id"),
            qualification_digest=_hex(qualification_digest, "qualification_digest"),
            segments=segments,
            capture_digest="",
        ),
        "capture_digest",
    )


def verify_governed_paper_own_history_capture(capture: object) -> EdgeEvidenceVerification:
    """Re-derive a capture through its builder. Total; its segments are proven against the dataset by the derivation."""

    return _verify(capture, GovernedPaperOwnHistoryCapture, build_governed_paper_own_history_capture, "capture_digest")


def build_governed_paper_edge_health_release(  # noqa: PLR0913 - the fields of one authorization
    *,
    release_id: str,
    genesis_digest: str,
    edge_id: str,
    lifecycle_subject_digest: str,
    quarantine_entry_ns: int,
    revalidation_decision_digest: str,
    revalidation_known_ns: int,
    release_ns: int,
    approval_kind: GovernedPaperOwnHistoryApprovalKind,
    approver_reference: str,
    approval_time_ns: int,
) -> GovernedPaperEdgeHealthRelease:
    """One quarantine release authorization (a record; its grounds are proven where it is used)."""

    return _sealed(  # type: ignore[return-value]
        GovernedPaperEdgeHealthRelease(
            schema_version=GOVERNED_PAPER_EDGE_HEALTH_RELEASE_SCHEMA,
            release_id=_text(release_id, "release_id"),
            genesis_digest=_hex(genesis_digest, "genesis_digest"),
            edge_id=_text(edge_id, "edge_id"),
            lifecycle_subject_digest=_hex(lifecycle_subject_digest, "lifecycle_subject_digest"),
            quarantine_entry_ns=_instant(quarantine_entry_ns, "quarantine_entry_ns"),
            revalidation_decision_digest=_hex(revalidation_decision_digest, "revalidation_decision_digest"),
            revalidation_known_ns=_instant(revalidation_known_ns, "revalidation_known_ns"),
            release_ns=_instant(release_ns, "release_ns"),
            approval_kind=_kind(approval_kind),
            approver_reference=_text(approver_reference, "approver_reference"),
            approval_time_ns=_instant(approval_time_ns, "approval_time_ns"),
            release_digest="",
        ),
        "release_digest",
    )


def verify_governed_paper_edge_health_release(release: object) -> EdgeEvidenceVerification:
    """Re-derive a release through its builder. Total."""

    return _verify(release, GovernedPaperEdgeHealthRelease, build_governed_paper_edge_health_release, "release_digest")


# --- the approval table ------------------------------------------------------------------------------------------------


def _canonical_table(table: object) -> GovernedPaperOwnHistoryApprovalTable:
    if type(table) is not GovernedPaperOwnHistoryApprovalTable:
        raise _fail("approval_table_malformed")
    lists, kind = (table.admitted_qualification_digests, table.admitted_release_digests), table.admitted_kind
    if any(type(digests) is not tuple or any(not edge_is_hex64(item) for item in digests) for digests in lists):
        raise _fail("approval_table_malformed")
    production = table.table_id == "production" and kind is GovernedPaperOwnHistoryApprovalKind.HUMAN_GOVERNANCE
    test_only = table.table_id == "test_only" and kind is GovernedPaperOwnHistoryApprovalKind.TEST_ONLY_SYNTHETIC
    if production or (test_only and not any(lists)):
        return table
    raise _fail("approval_table_malformed")


def _admission(kind: GovernedPaperOwnHistoryApprovalKind, digest: str, admitted: tuple[str, ...], what: str) -> str:
    """Why the active table admits no artifact of this kind and digest ("" when it does)."""

    table = _canonical_table(_APPROVAL_TABLE)
    synthetic = kind is GovernedPaperOwnHistoryApprovalKind.TEST_ONLY_SYNTHETIC
    if table.table_id == "production":
        if synthetic:
            return f"synthetic_{what}_refused_on_the_production_table"
        return "" if digest in admitted else f"{what}_not_authorized_for_production_use"
    return "" if synthetic else f"only_test_only_synthetic_{what}s_on_the_test_only_table"


def governed_paper_own_history_qualification_admission(qualification: GovernedPaperOwnHistoryQualification) -> str:
    """Why the active approval table does not admit ``qualification`` (empty when it does)."""

    listed = _canonical_table(_APPROVAL_TABLE).admitted_qualification_digests
    return _admission(qualification.approval_kind, qualification.qualification_digest, listed, "qualification")


# --- the context ---------------------------------------------------------------------------------------------------------


def governed_paper_own_history_canonical_context(
    context: object, *, lineage: GovernedPaperOwnHistoryLineage, horizon_ns: int
) -> GovernedPaperOwnHistoryContext:
    """A context whose artifacts are authentic, of one another and of ``lineage``, and none from after the horizon."""

    if type(context) is not GovernedPaperOwnHistoryContext or type(lineage) is not GovernedPaperOwnHistoryLineage:
        raise _fail("context_malformed")
    for name in ("revocations", "releases", "revalidations"):
        if type(getattr(context, name)) is not tuple:
            raise _fail(f"context_malformed:{name}")
    qualification, capture = context.qualification, context.capture
    if qualification is None:
        if capture is not None or context.revocations:
            raise _fail("context_malformed:capture_or_revocation_without_a_qualification")
    else:
        if not verify_governed_paper_own_history_qualification(qualification).intact:
            raise _fail("qualification_not_authentic")
        if (
            qualification.instrument != lineage.instrument
            or qualification.executable_binding_digest != lineage.executable_binding_digest
            or qualification.profile_semantics_digest != lineage.profile_semantics_digest
        ):
            raise _fail("qualification_of_another_lineage")
        if qualification.approval_time_ns > horizon_ns:
            raise _fail("context_carries_an_artifact_from_after_the_horizon")
    previous = -1
    for revocation in context.revocations:
        if not verify_governed_paper_own_history_revocation(revocation).intact:
            raise _fail("revocation_not_authentic")
        if revocation.qualification_digest != qualification.qualification_digest:  # type: ignore[union-attr]
            raise _fail("revocation_foreign")
        if revocation.effective_from_ns < previous:
            raise _fail("revocations_not_ordered")
        if revocation.effective_from_ns > horizon_ns:
            raise _fail("context_carries_an_artifact_from_after_the_horizon")
        previous = revocation.effective_from_ns
    if capture is not None:
        if not verify_governed_paper_own_history_capture(capture).intact:
            raise _fail("capture_not_authentic")
        if capture.qualification_digest != qualification.qualification_digest:  # type: ignore[union-attr]
            raise _fail("capture_foreign")
        if any(max(item.end_ns, item.known_from_ns) > horizon_ns for item in capture.segments):
            raise _fail("context_carries_an_artifact_from_after_the_horizon")
    order: tuple[int, str] | None = None
    for release in context.releases:
        if not verify_governed_paper_edge_health_release(release).intact:
            raise _fail("release_not_authentic")
        if (release.genesis_digest, release.edge_id, release.lifecycle_subject_digest) != (
            lineage.genesis_digest,
            lineage.edge_id,
            lineage.lifecycle_subject_digest,
        ):
            raise _fail("release_of_another_subject")
        if order is not None and (release.release_ns, release.release_id) <= order:
            raise _fail("releases_not_strictly_ordered")
        if release.approval_time_ns > horizon_ns:
            raise _fail("context_carries_an_artifact_from_after_the_horizon")
        order = (release.release_ns, release.release_id)
    if any(type(item) is not EdgePaperAdmissionDecision for item in context.revalidations):
        raise _fail("context_malformed:revalidations")
    # exactly the decisions the releases name, in their order: a later one can never change what an earlier release rested on
    named = tuple(dict.fromkeys(item.revalidation_decision_digest for item in context.releases))
    if tuple(item.paper_admission_decision_digest for item in context.revalidations) != named:
        raise _fail("revalidations_not_the_ones_the_releases_name")
    return context


def governed_paper_own_history_binding(context: GovernedPaperOwnHistoryContext) -> GovernedPaperOwnHistoryBinding:
    """What a day seal binds of a canonical context."""

    qualification, capture = context.qualification, context.capture
    return GovernedPaperOwnHistoryBinding(
        qualification_digest="" if qualification is None else qualification.qualification_digest,
        revocation_digests=tuple(item.revocation_digest for item in context.revocations),
        capture_digest="" if capture is None else capture.capture_digest,
        capture_segment_count=0 if capture is None else len(capture.segments),
        release_digests=tuple(item.release_digest for item in context.releases),
    )


def governed_paper_own_history_extension(
    earlier: GovernedPaperOwnHistoryBinding, context: GovernedPaperOwnHistoryContext, *, start_ns: int
) -> str:
    """Why a canonical ``context`` is not the one ``earlier`` binds with only artifacts from ``start_ns`` on added ("" when it
    is): ``rewritten`` when one was changed, dropped or reordered, ``backfilled_before_the_day`` when an added one was already
    known before. A capture grows under its own id, so its first segments alone must still give the digest bound earlier."""

    qualification, capture = context.qualification, context.capture
    count, revoked, released = (
        earlier.capture_segment_count,
        len(earlier.revocation_digests),
        len(earlier.release_digests),
    )
    kept = GovernedPaperOwnHistoryContext(
        qualification=qualification if earlier.qualification_digest else None,
        revocations=context.revocations[:revoked],
        capture=_sealed(replace(capture, segments=capture.segments[:count]), "capture_digest")  # type: ignore[arg-type]
        if capture is not None and earlier.capture_digest
        else None,
        releases=context.releases[:released],
    )
    if governed_paper_own_history_binding(kept) != earlier:
        return "rewritten"
    added = [item.effective_from_ns for item in context.revocations[revoked:]]
    added += [] if capture is None else [item.known_from_ns for item in capture.segments[count:]]
    added += [min(item.approval_time_ns, item.release_ns) for item in context.releases[released:]]
    if qualification is not None and not earlier.qualification_digest:
        added.append(qualification.approval_time_ns)
    return "backfilled_before_the_day" if any(item < start_ns for item in added) else ""


def governed_paper_own_history_lifecycle_refused_from(
    receipts: Sequence[EdgeKillQuarantineDecision], *, lineage: GovernedPaperOwnHistoryLineage, horizon_ns: int
) -> int | None:
    """From which instant the EF-8 receipts of ``lineage`` refuse its entries (None: never). Each receipt is re-proven by
    EF-8's public verifier, and together they are one unbroken chain from the lineage's own genesis receipt on, none of it
    from after the horizon."""

    previous = lineage.lifecycle_genesis_digest
    refused: int | None = None
    for index, receipt in enumerate(receipts):
        if type(receipt) is not EdgeKillQuarantineDecision:
            raise _fail("lifecycle_malformed")
        verification = verify_edge_kill_quarantine_decision(receipt)
        digest = receipt.kill_quarantine_decision_digest
        if not verification.intact or verification.recomputed_digest != digest or receipt.advances is not True:
            raise _fail("lifecycle_receipt_not_authentic")
        if (digest if index == 0 else receipt.prior_digest) != previous:
            raise _fail("lifecycle_receipts_not_one_chain_from_the_genesis")
        if (receipt.paper_sleeve_id, receipt.lifecycle_subject_digest) != (
            lineage.sleeve_id,
            lineage.lifecycle_subject_digest,
        ):
            raise _fail("lifecycle_receipt_of_another_subject")
        if receipt.effective_at_ns > horizon_ns:
            raise _fail("lifecycle_receipt_from_after_the_horizon")
        if refused is None and receipt.resulting_lifecycle_state is not EdgeLifecycleState.ACTIVE:
            refused = receipt.effective_at_ns
        previous = digest
    return refused


# --- coverage ------------------------------------------------------------------------------------------------------------


class GovernedPaperOwnHistoryCoverageView:
    """What one admitted source proves about one series: from when on an interval's publications are known to be complete.

    ``approved_ns`` is None while no source is admitted; ``revoked_ns`` ends what can still become known.
    """

    def __init__(
        self, segments: Sequence[GovernedPaperOwnHistoryCoverage], approved_ns: int | None, revoked_ns: int | None
    ) -> None:
        ordered = sorted(segments, key=lambda item: item.start_ns)
        self._starts = [item.start_ns for item in ordered]
        self._spans = [(item.start_ns, item.end_ns, item.known_from_ns) for item in ordered]
        self._approved_ns, self._revoked_ns = approved_ns, revoked_ns

    def usable_from(self, known_ns: int) -> int | None:
        """When something the evidence shows at ``known_ns`` may be used: once approved, and never from a revocation on."""

        if self._approved_ns is None:
            return None
        known = max(known_ns, self._approved_ns)
        return known if self._revoked_ns is None or known < self._revoked_ns else None

    def proven_from(self, first_ns: int, last_ns: int) -> int | None:
        """When every publication visible in ``[first_ns, last_ns]`` is known to be in the dataset, or None."""

        reached, known = first_ns, last_ns
        index = max(bisect.bisect_right(self._starts, first_ns) - 1, 0)
        while reached <= last_ns:
            if index >= len(self._spans) or not self._spans[index][0] <= reached < self._spans[index][1]:
                return None
            known = max(known, self._spans[index][2])
            reached = self._spans[index][1]
            index += 1
        return self.usable_from(known)


# --- the quarantine release ----------------------------------------------------------------------------------------------


def governed_paper_edge_health_release_grounds(  # noqa: C901, PLR0911 - one linear verification, every refusal named
    release: GovernedPaperEdgeHealthRelease,
    context: GovernedPaperOwnHistoryContext,
    *,
    lineage: GovernedPaperOwnHistoryLineage,
    lifecycle: Sequence[EdgeKillQuarantineDecision],
) -> tuple[tuple[str, ...], str]:
    """The validation evidence a release rests on and why it may not end the quarantine it names ("" when it may).

    The revalidation is re-proven through EF-7's public verifier, which re-proves EF-6 and EF-5 behind it. It must pass, be
    of the lifecycle's own subject, seal, executed variant and binding, rest on out-of-sample windows that all start after
    the quarantine's own disable, have been known after they ended and strictly before both the authorization that names it
    and the release, and not have been consumed before by the genesis admission or by an EF-8 receipt in force at the
    release (RD-7; equal instants count as before). Whether an earlier release consumed it, and the 14 days, are the state
    machine's.
    """

    listed = _canonical_table(_APPROVAL_TABLE).admitted_release_digests
    refused = _admission(release.approval_kind, release.release_digest, listed, "release")
    if refused:
        return (), refused
    if release.approval_time_ns > release.release_ns:
        return (), "release_authority_known_after_the_release"
    decision = next(
        (
            item
            for item in context.revalidations
            if item.paper_admission_decision_digest == release.revalidation_decision_digest
        ),
        None,
    )
    if decision is None:
        return (), "revalidation_not_supplied"
    verification = verify_edge_paper_admission_decision(decision)
    if not verification.intact or verification.recomputed_digest != release.revalidation_decision_digest:
        return (), "revalidation_not_authentic"
    if (
        decision.status is not EdgeEvidenceStatus.READY
        or decision.gate_verdict is not EdgeGateVerdict.PASS
        or decision.advances is not True
    ):
        return (), "revalidation_does_not_pass"
    if not lifecycle:
        return (), "lifecycle_genesis_not_supplied"
    genesis = lifecycle[0]
    variants = {(item.variant_id, item.parameter_assignment_digest) for item in decision.admitted_variants}
    if (
        any(getattr(decision, name) != getattr(genesis, name) for name in _SUBJECT_FIELDS)
        or genesis.lifecycle_subject_digest != lineage.lifecycle_subject_digest
        or decision.kill_criteria_record_digest != genesis.sealed_kill_criteria_digest
        or decision.executable_binding_digest != lineage.executable_binding_digest
        or decision.profile_semantics_digest != lineage.profile_semantics_digest
        or (lineage.edge_id, lineage.parameter_assignment_digest) not in variants
    ):
        return (), "revalidation_of_another_subject"
    evidence = edge_walk_forward_oos_evidence_from_payload(
        edge_authority_binding_snapshot(decision.predecessor_binding)
    )
    walk_forward = edge_walk_forward_oos_evidence_digest(evidence)
    if walk_forward != decision.predecessor_digest or not evidence.window_frames:
        return (), "revalidation_not_authentic"
    consumed = {lineage.paper_admission_digest, lineage.walk_forward_evidence_digest}
    for receipt in lifecycle:
        if receipt.effective_at_ns <= release.release_ns:
            consumed.update(receipt.consumed_admission_decision_digests)
            consumed.update(receipt.consumed_walk_forward_evidence_digests)
    evidence_ids = (release.revalidation_decision_digest, walk_forward)
    if consumed.intersection(evidence_ids):
        return evidence_ids, "revalidation_already_consumed"
    if min(item.out_of_sample_start_ns for item in evidence.window_frames) <= release.quarantine_entry_ns:
        return evidence_ids, "revalidation_evidence_not_after_the_disable"
    if release.revalidation_known_ns < max(item.out_of_sample_end_ns for item in evidence.window_frames):
        return evidence_ids, "revalidation_known_before_its_own_evidence_ended"
    if release.revalidation_known_ns >= release.release_ns:
        return evidence_ids, "revalidation_not_known_before_the_release"
    if release.revalidation_known_ns >= release.approval_time_ns:
        return evidence_ids, "release_authorized_before_its_revalidation_was_known"
    return evidence_ids, ""


__all__ = [
    "GOVERNED_PAPER_EDGE_HEALTH_RELEASE_SCHEMA",
    "GOVERNED_PAPER_OWN_HISTORY_CAPTURE_SCHEMA",
    "GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_APPROVAL_TABLE",
    "GOVERNED_PAPER_OWN_HISTORY_QUALIFICATION_SCHEMA",
    "GOVERNED_PAPER_OWN_HISTORY_REVOCATION_SCHEMA",
    "GovernedPaperEdgeHealthRelease",
    "GovernedPaperOwnHistoryApprovalKind",
    "GovernedPaperOwnHistoryApprovalTable",
    "GovernedPaperOwnHistoryBinding",
    "GovernedPaperOwnHistoryCapture",
    "GovernedPaperOwnHistoryContext",
    "GovernedPaperOwnHistoryCoverage",
    "GovernedPaperOwnHistoryCoverageView",
    "GovernedPaperOwnHistoryLineage",
    "GovernedPaperOwnHistoryQualification",
    "GovernedPaperOwnHistoryRevocation",
    "GovernedPaperOwnHistorySeries",
    "GovernedPaperOwnHistorySourceError",
    "build_governed_paper_edge_health_release",
    "build_governed_paper_own_history_capture",
    "build_governed_paper_own_history_qualification",
    "build_governed_paper_own_history_revocation",
    "governed_paper_edge_health_release_grounds",
    "governed_paper_own_history_binding",
    "governed_paper_own_history_canonical_context",
    "governed_paper_own_history_coverage",
    "governed_paper_own_history_extension",
    "governed_paper_own_history_lifecycle_refused_from",
    "governed_paper_own_history_lineage",
    "governed_paper_own_history_qualification_admission",
    "governed_paper_own_history_visibility",
    "verify_governed_paper_edge_health_release",
    "verify_governed_paper_own_history_capture",
    "verify_governed_paper_own_history_qualification",
    "verify_governed_paper_own_history_revocation",
]
