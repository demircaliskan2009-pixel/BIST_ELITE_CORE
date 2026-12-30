"""Governed paper protective plan (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1): the declared facts of a schedule v11, derived
from authenticated sources.

Design authority: ``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md`` sections 3 to 9 with the amendments A1
and A2, over the accepted companion ``docs/crypto_core/s1_approved_doctrine_adoption_v1.md`` sections 5 and 6 and HD-04.
Paper-only, deterministic, point-in-time and fail-closed. Exact arithmetic, and no IO, clock, randomness or network.

Sources. ``GovernedPaperProtectiveSources`` proves the inputs of one evaluation once: the archive and its books, marks and
funding settlements, the two policies, the OHLC archive, the replayed economics (rebuilt from its own bindings: it names the
series, and it carries the run it replays with every decision), the DEC-1 authority, the IR-2 integrity proofs, the CTR
source and the market-volume source. The plan and the ledger (``governed_paper_protective_lifecycle_ledger``) read every
external fact through it, so both see the same evidence. What each concludes from that evidence is arithmetic of its own.

Authority. ``GovernedPaperProtectiveAuthorityProof`` rebuilds the one DEC-1 authority of the genesis lineage from its own
inputs and re-proves every human revocation of it; the window in which close-only protection is authorized is read off that
rebuild. A window or an authority digest that a schedule states is a claim about it and proves nothing. An authority covers
one lineage, so the sources take its proof only where the evaluation replays that very genesis, from its start and with its
instrument, StrategySpec, executable binding, parameters, economics policy, source manifest and data requirements, under the
position-management policy and the OHLC source the authority names. Without a proof no protective action is authorized at any
instant, and ``genesis_digest`` is no more than the name the caller gives the lineage. A revocation nobody supplies is not
seen here: the day seal keeps the list of a lineage append-only.

Threatened sources. From the instant of an admitted integrity proof on, a source that proof names as threatened, or any
source while its threat scope is not complete, proves nothing: no depth, no CTR, no ADV of a later reference and no market
volume. The proof carries no order against the other events of its nanosecond, so that whole nanosecond is included.

Plan. ``derive_governed_paper_protective_plan`` turns one evaluation's proven risk states into the neutral facts the engine
reads (``HistoricalExecutionProtectivePlan``):

* triggers. A ladder transition proves every level it newly reaches: KS-3 from there on, because it is absorbing, and KS-2
  until the bound falls below it. A system-state reading proves its state at its own instant and at no later one. An
  integrity proof opens its own kind at its own instant;
* the coordinate of each. A transition of the FUNDING phase precedes the protective phase of its nanosecond; one of the
  DECISION or FILL phase, and every system-state reading, follows it (CO-3). A transition of any other phase has no
  coordinate the engine supports and is refused;
* state steps: the highest bound of the kill switch and of the system state proven in what each coordinate covers, and what
  remains proven after it;
* the ADV every reference would freeze, by the instant it starts;
* the strict request bound of EX-9, for both sides, at every instant and book where a nonurgent child can be derived or
  executed: each visible book, each nonurgent trigger, the start of the DEC-1 window, and the retry after a book the fill
  model can refuse. An instant without a proven bound has no entry, and the engine then derives and admits nothing there.

No liquidity-state producer is authorized, so a plan never declares a liquidity window and every rate is the lower one.
A plan is derived, never accepted: the entry gate and the seal compare a schedule's plan with the one its own ladder and
readings imply. It proves no order, fill, permission or readiness.
"""

from __future__ import annotations

import bisect
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from fractions import Fraction

from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    EdgeEvidenceStatus,
    EdgeGateVerdict,
    edge_authority_binding_snapshot,
    edge_canonical_json,
    edge_is_hex64,
    edge_sha256_text,
)
from crypto_core.validation.governed_paper_ctr_qualification import (
    GOVERNED_PAPER_CTR_DEPTH_BAND,
    GOVERNED_PAPER_CTR_DEPTH_FRACTION,
    GovernedPaperCtrError,
    GovernedPaperCtrReading,
    GovernedPaperCtrReadings,
    GovernedPaperCtrSourceContext,
    GovernedPaperDepthIndex,
    GovernedPaperVisibleDepth,
    governed_paper_ctr_depth_cap,
)
from crypto_core.validation.governed_paper_execution_authority import GovernedPaperApprovalKind
from crypto_core.validation.governed_paper_kill_switch import (
    GovernedPaperKillSwitchLadder,
    governed_paper_kill_switch_ladder_digest,
)
from crypto_core.validation.governed_paper_market_volume import (
    GOVERNED_PAPER_MARKET_VOLUME_ADV_DAYS,
    GovernedPaperAdvReading,
    GovernedPaperMarketVolumeContext,
    GovernedPaperMarketVolumeError,
    GovernedPaperMarketVolumeReading,
    GovernedPaperMarketVolumeReadings,
)
from crypto_core.validation.governed_paper_protective_authority import (
    GovernedPaperProtectiveAuthority,
    GovernedPaperProtectiveAuthorityInputs,
    GovernedPaperProtectiveContext,
    GovernedPaperProtectiveRevocation,
    governed_paper_protective_authority_context,
    governed_paper_protective_window,
    verify_governed_paper_protective_revocation,
)
from crypto_core.validation.governed_paper_protective_ledger import (
    GovernedPaperIntegrityTriggerProof,
    GovernedPaperProtectiveLedgerContext,
    GovernedPaperProtectiveLedgerError,
    GovernedPaperProtectiveObligationKind,
    governed_paper_protective_ledger_canonical_context,
)
from crypto_core.validation.governed_paper_system_state import (
    GovernedPaperSystemStateReading,
    governed_paper_system_state_reading_digest,
)
from crypto_core.validation.historical_decision_run import (
    HistoricalDecisionRecord,
    historical_decision_run_from_payload,
)
from crypto_core.validation.historical_execution_economics import (
    HistoricalExecutionEconomicsResult,
    HistoricalExecutionProofOrder,
    HistoricalExecutionProtectivePlan,
    HistoricalExecutionProtectiveWindow,
    HistoricalExecutionReferenceAdv,
    HistoricalExecutionRequestBound,
    HistoricalExecutionRiskStateStep,
    HistoricalExecutionSide,
    HistoricalExecutionTriggerProof,
    historical_execution_close_only_exit_quote,
    verify_historical_execution_economics,
)
from crypto_core.validation.historical_execution_economics_policy import (
    HistoricalExecutionEconomicsPolicy,
    historical_execution_quantize_quantity,
    verify_historical_execution_economics_policy,
)
from crypto_core.validation.historical_ohlc_bar_archive import (
    HistoricalOhlcBarArchive,
    verify_historical_ohlc_bar_archive,
)
from crypto_core.validation.historical_pit_dataset import HistoricalPitDataset, HistoricalPitRecord
from crypto_core.validation.historical_position_management_policy import (
    HISTORICAL_PROTECTIVE_NONURGENT_KINDS,
    HistoricalPositionManagementPolicy,
    HistoricalProtectiveObligationKind,
    historical_position_management_protective_method,
    verify_historical_position_management_policy,
)

_PREFIX = "governed_paper_protective_plan"
# Companion section 5: a depth observation older than 10 s proves nothing, at a decision or at an execution.
GOVERNED_PAPER_PROTECTIVE_DEPTH_MAX_AGE_NS = 10_000_000_000
GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED = "source_threatened_by_an_integrity_proof"
_GRID_UNIT = Fraction(1, 10**18)
_KIND = HistoricalProtectiveObligationKind
_ORDER = HistoricalExecutionProofOrder
# Where a ladder transition of one engine phase stands against the protective phase and the fills of its nanosecond.
_PHASE_ORDER = {"FUNDING": _ORDER.BEFORE_FILLS, "DECISION": _ORDER.AFTER_FILLS, "FILL": _ORDER.AFTER_FILLS}
_LADDER_KINDS = ((3, _KIND.KS3_CLOSE), (2, _KIND.KS2_REDUCE))
_STATE_KINDS = ((3, _KIND.SS3_CLOSE), (2, _KIND.SS2_REDUCE))
_INTEGRITY_KINDS = {
    GovernedPaperProtectiveObligationKind.KS4_FLATTEN: _KIND.KS4_FLATTEN,
    GovernedPaperProtectiveObligationKind.SS4_FLATTEN: _KIND.SS4_FLATTEN,
}
_INTEGRITY_LEVEL = 4


class GovernedPaperProtectivePlanError(EdgeArtifactError):
    """Malformed input or a binding defect: no plan is represented over it."""


def _fail(code: str) -> GovernedPaperProtectivePlanError:
    return GovernedPaperProtectivePlanError(f"{_PREFIX}:{code}")


def _digest(kind: str, *parts: object) -> str:
    return edge_sha256_text(edge_canonical_json([kind, *parts]))


# --- the sources ----------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class GovernedPaperProtectiveBook:
    """One final order-book observation of the evaluation's book series, exact, with the instant it became visible."""

    visible_ns: int
    event_time_ns: int
    sequence_id: int
    record_digest: str
    bid: Fraction
    ask: Fraction
    bid_quantity: Fraction
    ask_quantity: Fraction


@dataclass(frozen=True)
class GovernedPaperProtectiveMark:
    """One final mark of the evaluation's mark series."""

    visible_ns: int
    event_time_ns: int
    sequence_id: int
    record_digest: str
    price: Fraction


@dataclass(frozen=True)
class GovernedPaperProtectiveSettlement:
    """One funding settlement: its rate is due on the position held at ``liability_ns``. ``visible_ns`` is None while the
    rate is not final."""

    liability_ns: int
    sequence_id: int
    record_digest: str
    visible_ns: int | None
    rate: Fraction


@dataclass(frozen=True)
class GovernedPaperProtectiveLifecycleContext:
    """What the day seal supplies for the protective lifecycle beyond the accepted contexts: the market-volume source, or
    None for no source at all. The integrity proofs and the CTR source stay in the contexts that already carry them."""

    market_volume_source: GovernedPaperMarketVolumeContext | None


@dataclass(frozen=True, eq=False, repr=False)
class GovernedPaperProtectiveAuthorityProof:
    """The DEC-1 authority of one genesis lineage and its revocations, proven once, here (in memory only).

    The class is final: a subclass could skip that proof. ``authority`` must be the exact rebuild from ``inputs`` (genesis,
    position-management policy with its approval, OHLC source, validity window and the authority's own approval), else
    ``GovernedPaperProtectiveAuthorityError`` is raised. Every revocation must be an authentic human one of that authority, in
    the order they take effect, each later than the one before. ``context`` is None for an authentic authority that is not
    AUTHORIZED. ``window`` is the half-open window in which it authorizes a close-only action, from its start to its expiry
    or its earliest revocation, whichever comes first, and None when that leaves none.
    """

    authority: GovernedPaperProtectiveAuthority
    inputs: GovernedPaperProtectiveAuthorityInputs
    revocations: tuple[GovernedPaperProtectiveRevocation, ...] = ()
    context: GovernedPaperProtectiveContext | None = field(init=False)
    window: HistoricalExecutionProtectiveWindow | None = field(init=False)

    def __init_subclass__(cls, **kwargs: object) -> None:
        raise TypeError(f"{_PREFIX}:authority_proofs_are_final")

    def __post_init__(self) -> None:
        context = governed_paper_protective_authority_context(self.authority, self.inputs)
        if type(self.revocations) is not tuple:
            raise _fail("protective_revocations_malformed")
        previous = -1
        for item in self.revocations:
            if not verify_governed_paper_protective_revocation(item).intact:
                raise _fail("protective_revocation_not_authentic")
            if item.authority_digest != self.authority.authority_digest:
                raise _fail("protective_revocation_foreign")
            if item.approval_kind is not GovernedPaperApprovalKind.HUMAN_GOVERNANCE:
                raise _fail("protective_revocation_not_human_governance")
            if item.effective_at_ns <= previous:
                raise _fail("protective_revocations_not_ordered")
            previous = item.effective_at_ns
        window = None
        if context is not None:  # the rebuilt authority, never the caller's object
            window = governed_paper_protective_window(context.authority, revoked_from_ns=self.revoked_from_ns)
        object.__setattr__(self, "context", context)
        object.__setattr__(self, "window", window)

    @property
    def revoked_from_ns(self) -> int | None:
        """The instant of the earliest revocation, from which nothing is authorized any more."""

        return self.revocations[0].effective_at_ns if self.revocations else None


def _visible(record: HistoricalPitRecord) -> int | None:
    return None if record.finalized_at_ns is None else max(record.available_at_ns, record.finalized_at_ns)


# What the replayed economics and the genesis it replays state under one name; the run also starts where that genesis does.
_GENESIS_FACTS = (
    "instrument",
    "strategy_spec_digest",
    "executable_binding_digest",
    "parameter_assignment_digest",
    "economics_policy_digest",
    "source_manifest_digest",
    "data_requirement_registry_digest",
)


def _value(record: HistoricalPitRecord, name: str) -> Fraction:
    values = [item.value for item in record.values if item.name == name]
    if len(values) != 1:
        raise _fail("archive_value_missing")
    return Fraction(values[0])


class GovernedPaperProtectiveSources:
    """The authenticated inputs of one evaluation's protective lifecycle, proven once, here (in memory only).

    The class is final and an object of it is immutable: a subclass or an assignment could replace what was proven.
    ``economics`` is the replayed protective economics of the evaluation. It binds the archive, both policies and the OHLC
    archive by digest, names the series and carries the run it replays, so it is rebuilt here in full: a digest that recomputes
    proves none of that. ``decisions`` and ``unit_quantity`` are what that run decided and the unit it trades. ``authority`` is
    None where no DEC-1 authority is proven, and ``protective_windows`` is then empty, as it is for an authority that
    authorizes nothing. ``ctr`` and ``market_volume`` are None where no source exists.
    """

    _proven = False

    def __init_subclass__(cls, **kwargs: object) -> None:
        raise TypeError(f"{_PREFIX}:sources_are_final")

    def __setattr__(self, name: str, value: object) -> None:
        if self._proven:
            raise AttributeError(f"{_PREFIX}:sources_are_immutable")
        super().__setattr__(name, value)

    def __init__(  # noqa: PLR0913 - one evaluation's authoritative inputs
        self,
        *,
        genesis_digest: str,
        dataset: HistoricalPitDataset,
        economics: HistoricalExecutionEconomicsResult,
        economics_policy: HistoricalExecutionEconomicsPolicy,
        management_policy: HistoricalPositionManagementPolicy,
        ohlc_archive: HistoricalOhlcBarArchive,
        authority: GovernedPaperProtectiveAuthorityProof | None,
        integrity: GovernedPaperProtectiveLedgerContext,
        ctr: GovernedPaperCtrSourceContext | None,
        market_volume: GovernedPaperMarketVolumeContext | None,
    ) -> None:
        if not edge_is_hex64(genesis_digest):
            raise _fail("genesis_digest_malformed")
        if not verify_historical_execution_economics(economics).intact:
            raise _fail("economics_not_authentic")
        if (economics.status, economics.gate_verdict, economics.simulated_economics_computed) != (
            EdgeEvidenceStatus.READY,
            EdgeGateVerdict.PASS,
            True,
        ):
            raise _fail("economics_not_computed")
        if (
            type(economics_policy) is not HistoricalExecutionEconomicsPolicy
            or not verify_historical_execution_economics_policy(economics_policy).intact
            or economics_policy.policy_digest != economics.economics_policy_digest
        ):
            raise _fail("economics_policy_not_authentic")
        if (
            type(management_policy) is not HistoricalPositionManagementPolicy
            or not verify_historical_position_management_policy(management_policy).intact
            or management_policy.policy_digest != economics.position_management_policy_digest
        ):
            raise _fail("position_management_policy_not_authentic")
        if (
            type(ohlc_archive) is not HistoricalOhlcBarArchive
            or not verify_historical_ohlc_bar_archive(ohlc_archive).intact
            or ohlc_archive.archive_digest != economics.ohlc_archive_digest
        ):
            raise _fail("ohlc_archive_not_authentic")
        method = historical_position_management_protective_method(management_policy)
        if method is None:
            raise _fail("position_management_policy_has_no_unified_protective_method")
        if (
            Fraction(method.request_depth_fraction) != GOVERNED_PAPER_CTR_DEPTH_FRACTION
            or Fraction(method.request_depth_band_ratio) != GOVERNED_PAPER_CTR_DEPTH_BAND
            or method.adv_day_count != GOVERNED_PAPER_MARKET_VOLUME_ADV_DAYS
        ):
            raise _fail("method_and_evidence_modules_disagree")
        self._bind_authority(authority, genesis_digest, economics, ohlc_archive)
        self.genesis_digest = genesis_digest
        self.economics = economics
        run = historical_decision_run_from_payload(edge_authority_binding_snapshot(economics.run_binding))
        self.decisions: tuple[HistoricalDecisionRecord, ...] = run.decisions  # one per instant, in order
        self.unit_quantity = next(  # exactly one valid unit, or these economics would not have been computed
            Fraction(item.value) for item in run.parameter_assignment if item.parameter_id == "unit_size"
        )
        self.instrument = economics.instrument
        self.start_ns, self.horizon_ns = economics.evaluation_start_ns, economics.evaluation_end_ns
        self.policy, self.management_policy, self.method = economics_policy, management_policy, method
        self.ohlc_archive = ohlc_archive
        try:
            self.depth = GovernedPaperDepthIndex(dataset, instrument=self.instrument)  # proves the whole archive
            self.ctr = GovernedPaperCtrReadings(ctr, instrument=self.instrument)
        except GovernedPaperCtrError as exc:
            raise _fail("archive_or_ctr_source_not_authentic") from exc
        if (
            self.depth.dataset_digest != economics.dataset_digest
            or dataset.source_manifest_digest != economics.source_manifest_digest
        ):
            raise _fail("archive_not_of_the_economics")
        self.dataset_digest = self.depth.dataset_digest
        self.book_source_digest = dataset.source_manifest_digest
        try:
            self.volumes = GovernedPaperMarketVolumeReadings(
                market_volume,
                instrument=self.instrument,
                quantity_semantics_id=economics_policy.quantity_semantics_id,
            )
        except GovernedPaperMarketVolumeError as exc:
            raise _fail("market_volume_source_not_authentic") from exc
        try:
            context = governed_paper_protective_ledger_canonical_context(
                integrity, genesis_digest=genesis_digest, horizon_ns=self.horizon_ns
            )
        except GovernedPaperProtectiveLedgerError as exc:
            raise _fail("integrity_context_not_authentic") from exc
        self.integrity_proofs = context.integrity_proofs
        self.ctr_digests = () if ctr is None else (ctr.qualification.qualification_digest, ctr.capture.capture_digest)
        self.volume_digests = (
            ()
            if market_volume is None
            else (market_volume.qualification.qualification_digest, market_volume.capture.capture_digest)
        )
        self.book_threatened_from = self._threatened_from((self.book_source_digest,))
        self.ctr_threatened_from = self._threatened_from(self.ctr_digests)
        self.volume_threatened_from = self._threatened_from(self.volume_digests)
        self._read_archive(dataset)
        self._proven = True

    def _bind_authority(
        self,
        proof: GovernedPaperProtectiveAuthorityProof | None,
        genesis_digest: str,
        economics: HistoricalExecutionEconomicsResult,
        ohlc_archive: HistoricalOhlcBarArchive,
    ) -> None:
        """The proven DEC-1 authority of the lineage this evaluation replays: its digest, its revocations and the window it
        leaves."""

        self.protective_authority_digest: str | None = None
        self.protective_revocation_digests: tuple[str, ...] = ()
        self.protective_windows: tuple[HistoricalExecutionProtectiveWindow, ...] = ()
        if proof is None:
            return
        if type(proof) is not GovernedPaperProtectiveAuthorityProof:
            raise _fail("protective_authority_not_proven")
        genesis, given = proof.inputs.genesis, proof.authority  # both exact rebuilds, by the proof
        if (
            genesis.genesis_digest != genesis_digest
            or genesis.genesis_start_ns != economics.evaluation_start_ns
            or any(getattr(genesis, name) != getattr(economics, name) for name in _GENESIS_FACTS)
            or given.position_management_policy_digest != economics.position_management_policy_digest
            or given.ohlc_source_digest != ohlc_archive.source_digest
        ):
            raise _fail("protective_authority_not_of_the_evaluation")
        self.protective_authority_digest = proof.authority.authority_digest
        self.protective_revocation_digests = tuple(item.revocation_digest for item in proof.revocations)
        self.protective_windows = () if proof.window is None else (proof.window,)

    def _threatened_from(self, digests: tuple[str, ...]) -> int | None:
        """The first proof under which none of ``digests`` is still independent of the threatened components (IR-4)."""

        def threatens(proof: GovernedPaperIntegrityTriggerProof) -> bool:
            return not proof.threat_scope_complete or any(item in proof.threat_scope_digests for item in digests)

        return min((item.trigger_time_ns for item in self.integrity_proofs if threatens(item)), default=None)

    def _read_archive(self, dataset: HistoricalPitDataset) -> None:
        """The engine's own selection: every final record of the named series and instrument, in visibility order."""

        policy, economics = self.policy, self.economics
        marks: list[GovernedPaperProtectiveMark] = []
        books: list[GovernedPaperProtectiveBook] = []
        settlements: list[GovernedPaperProtectiveSettlement] = []
        for record in dataset.records:
            if record.instrument != self.instrument:
                continue
            visible = _visible(record)
            base = (visible, record.event_time_ns, record.sequence_id, record.record_digest)
            if record.series_id == economics.funding_series_id:
                liability = record.event_time_ns + policy.funding_interval_ns
                rate = _value(record, policy.funding_value_name)
                settlements.append(
                    GovernedPaperProtectiveSettlement(
                        liability, record.sequence_id, record.record_digest, visible, rate
                    )
                )
            if visible is None:
                continue
            if record.series_id == economics.mark_series_id:
                marks.append(GovernedPaperProtectiveMark(*base, _value(record, policy.mark_value_name)))  # type: ignore[arg-type]
            if record.series_id == economics.order_book_series_id:
                names = (
                    policy.best_bid_price_name,
                    policy.best_ask_price_name,
                    policy.best_bid_quantity_name,
                    policy.best_ask_quantity_name,
                )
                books.append(GovernedPaperProtectiveBook(*base, *(_value(record, name) for name in names)))  # type: ignore[arg-type]
        self.marks = tuple(sorted(marks, key=lambda item: (item.visible_ns, item.event_time_ns, item.sequence_id)))
        self.books = tuple(
            sorted(books, key=lambda item: (item.visible_ns, item.event_time_ns, item.sequence_id, item.record_digest))
        )
        self.settlements = tuple(sorted(settlements, key=lambda item: item.sequence_id))
        self.book_instants = tuple(item.visible_ns for item in self.books)
        latest: list[GovernedPaperProtectiveBook] = []
        for book in self.books:
            best = latest[-1] if latest else None
            newer = best is None or (book.event_time_ns, book.sequence_id) > (best.event_time_ns, best.sequence_id)
            latest.append(book if newer else best)  # type: ignore[arg-type]
        self._latest_book = tuple(latest)

    # -- point-in-time readings --

    def decision_book(self, time_ns: int) -> GovernedPaperProtectiveBook | None:
        """The latest book visible at ``time_ns``, by event time and then sequence; None before the first one."""

        index = bisect.bisect_right(self.book_instants, time_ns)
        return self._latest_book[index - 1] if index else None

    def visible_depth(
        self, time_ns: int, book: GovernedPaperProtectiveBook, side: HistoricalExecutionSide
    ) -> GovernedPaperVisibleDepth:
        """The depth of ``book`` within 5 bps on the side an order of ``side`` consumes, as evidence at ``time_ns``."""

        reason = ""
        if self.book_threatened_from is not None and time_ns >= self.book_threatened_from:
            reason = GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED
        elif book.visible_ns > time_ns:
            reason = "order_book_tip_not_visible_at_the_instant"
        elif time_ns - book.event_time_ns > GOVERNED_PAPER_PROTECTIVE_DEPTH_MAX_AGE_NS:
            reason = "order_book_tip_older_than_10s"
        elif self.depth.reason:
            reason = self.depth.reason
        if reason:
            return GovernedPaperVisibleDepth(side, book.record_digest, None, False, reason)
        return self.depth.of_record(book.record_digest, side)

    def ctr_reading(self, time_ns: int) -> GovernedPaperCtrReading:
        """The CTR reading at ``time_ns`` (companion section 5)."""

        if self.ctr_threatened_from is not None and time_ns >= self.ctr_threatened_from:
            return GovernedPaperCtrReading(
                time_ns, False, GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED, None, None, None, None
            )
        return self.ctr.at(time_ns)

    def adv(self, anchor_ns: int) -> GovernedPaperAdvReading:
        """The ADV a reference starting at ``anchor_ns`` freezes (HD-04 A2)."""

        threatened = self.volume_threatened_from
        if threatened is None or anchor_ns < threatened:
            return self.volumes.adv(anchor_ns)
        last = self.volumes.adv(max(threatened, self.start_ns))
        return replace(
            last,
            available=False,
            reason=GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED,
            day_quantities=(),
            adv=None,
            reading_digest=_digest("protective_plan_threatened_adv", threatened, last.reading_digest),
        )

    def adv_steps(self) -> tuple[HistoricalExecutionReferenceAdv, ...]:
        """Every ADV a reference of this evaluation can freeze, by the first instant that freezes it."""

        threatened = self.volume_threatened_from
        steps = [
            HistoricalExecutionReferenceAdv(first, reading.adv, reading.reading_digest)
            for first, reading in self.volumes.adv_steps(self.start_ns, self.horizon_ns)
            if threatened is None or first < threatened
        ]
        if threatened is not None:
            first = max(threatened, self.start_ns)
            steps.append(HistoricalExecutionReferenceAdv(first, None, self.adv(first).reading_digest))
        return tuple(steps)

    def market_volume(self, start_ns: int, time_ns: int) -> GovernedPaperMarketVolumeReading:
        """The market volume executed in ``[start_ns, time_ns)`` and known at ``time_ns`` (HD-04 A3)."""

        reading = self.volumes.market_volume(start_ns, time_ns)
        if self.volume_threatened_from is None or time_ns < self.volume_threatened_from:
            return reading
        return replace(
            reading,
            available=False,
            reason=GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED,
            trade_count=None,
            quantity=None,
            reading_digest=_digest("protective_plan_threatened_volume", start_ns, time_ns, reading.reading_digest),
        )


# --- the plan -------------------------------------------------------------------------------------------------------------


def _canonical_ladder(
    sources: GovernedPaperProtectiveSources, ladder: GovernedPaperKillSwitchLadder | None
) -> GovernedPaperKillSwitchLadder | None:
    if ladder is None:
        return None
    if (
        type(ladder) is not GovernedPaperKillSwitchLadder
        or governed_paper_kill_switch_ladder_digest(ladder) != ladder.ladder_digest
    ):
        raise _fail("ladder_not_authentic")
    if (
        ladder.instrument != sources.instrument
        or ladder.dataset_digest != sources.dataset_digest
        or ladder.economics_result_digest != sources.economics.result_digest
        or ladder.economics_policy_digest != sources.policy.policy_digest
        or (ladder.start_ns, ladder.horizon_ns) != (sources.start_ns, sources.horizon_ns)
    ):
        raise _fail("ladder_not_of_the_evaluation")
    return ladder


def _canonical_states(
    sources: GovernedPaperProtectiveSources, system_states: Sequence[GovernedPaperSystemStateReading]
) -> tuple[GovernedPaperSystemStateReading, ...]:
    readings, previous = tuple(system_states), sources.start_ns
    for reading in readings:
        if (
            type(reading) is not GovernedPaperSystemStateReading
            or governed_paper_system_state_reading_digest(reading) != reading.reading_digest
        ):
            raise _fail("system_state_reading_not_authentic")
        if not previous <= reading.decision_time_ns < sources.horizon_ns:
            raise _fail("system_state_readings_not_of_the_evaluation")
        previous = reading.decision_time_ns
    return readings


def _triggers(
    ladder: GovernedPaperKillSwitchLadder | None,
    readings: tuple[GovernedPaperSystemStateReading, ...],
    proofs: tuple[GovernedPaperIntegrityTriggerProof, ...],
) -> tuple[HistoricalExecutionTriggerProof, ...]:
    found: list[HistoricalExecutionTriggerProof] = []
    transitions = () if ladder is None else ladder.transitions
    for index, item in enumerate(transitions):
        if item.phase not in _PHASE_ORDER:
            raise _fail("ladder_transition_at_an_unsupported_coordinate")
        for level, kind in _LADDER_KINDS:
            if not item.from_level < level <= item.to_level:
                continue
            ended = next((later.time_ns for later in transitions[index + 1 :] if later.to_level < level), None)
            proof = _digest(
                "protective_plan_ladder_proof",
                kind.value,
                ladder.rule_digest,  # type: ignore[union-attr]
                item.time_ns,
                item.phase,
                item.from_level,
                item.to_level,
                list(item.proven_trigger_ids),
            )
            found.append(HistoricalExecutionTriggerProof(kind, item.time_ns, _PHASE_ORDER[item.phase], ended, proof))
    for reading in readings:
        instant = reading.decision_time_ns
        found.extend(
            HistoricalExecutionTriggerProof(kind, instant, _ORDER.AFTER_FILLS, instant, reading.reading_digest)
            for level, kind in _STATE_KINDS
            if reading.state_lower_bound >= level
        )
    found.extend(
        HistoricalExecutionTriggerProof(
            _INTEGRITY_KINDS[proof.trigger_kind],
            proof.trigger_time_ns,
            _ORDER.UNPROVEN,
            proof.trigger_time_ns,
            proof.proof_digest,
        )
        for proof in proofs
    )
    kinds = list(_KIND)
    return tuple(
        sorted(
            found,
            key=lambda item: (
                item.time_ns,
                item.order is not _ORDER.BEFORE_FILLS,
                kinds.index(item.trigger_kind),
                item.proof_digest,
            ),
        )
    )


def _state_steps(
    ladder: GovernedPaperKillSwitchLadder | None,
    readings: tuple[GovernedPaperSystemStateReading, ...],
    proofs: tuple[GovernedPaperIntegrityTriggerProof, ...],
) -> tuple[HistoricalExecutionRiskStateStep, ...]:
    """The proven bounds by coordinate: ``(nanosecond, whether it follows the fills)``."""

    levels: dict[tuple[int, bool], list[int]] = {}
    states: dict[tuple[int, bool], int] = {}
    raised: dict[tuple[int, bool], list[HistoricalProtectiveObligationKind]] = {}
    for item in () if ladder is None else ladder.transitions:
        at = (item.time_ns, _PHASE_ORDER[item.phase] is not _ORDER.BEFORE_FILLS)
        levels.setdefault(at, []).append(item.to_level)
    for reading in readings:
        at = (reading.decision_time_ns, True)
        states[at] = max(states.get(at, 0), reading.state_lower_bound)
    for proof in proofs:
        raised.setdefault((proof.trigger_time_ns, True), []).append(_INTEGRITY_KINDS[proof.trigger_kind])
    steps: list[HistoricalExecutionRiskStateStep] = []
    # the ladder's own bound, and what integrity proofs hold from their instant on
    bound = kill_switch = system_state = 0
    standing = (0, 0)
    for at in sorted({*levels, *states, *raised}):
        reached = levels.get(at, [bound])
        bound = reached[-1]
        if _KIND.KS4_FLATTEN in raised.get(at, ()):
            kill_switch = _INTEGRITY_LEVEL
        if _KIND.SS4_FLATTEN in raised.get(at, ()):
            system_state = _INTEGRITY_LEVEL
        acting = max(kill_switch, *reached), max(system_state, states.get(at, 0))
        after = max(kill_switch, bound), system_state
        if acting == after == standing:
            continue
        standing = after
        time_ns, follows = at
        order = _ORDER.BEFORE_FILLS
        if follows:
            order = _ORDER.AFTER_FILLS if at in levels or at in states else _ORDER.UNPROVEN
        steps.append(HistoricalExecutionRiskStateStep(time_ns, order, *acting, *after))
    return tuple(steps)


def _may_refuse(policy: HistoricalExecutionEconomicsPolicy, book: GovernedPaperProtectiveBook) -> bool:
    """Whether the fill model can reject a close-only order against ``book`` for the book's own sake, on either side: it
    does so for the largest quantity it would fill, or for one grid unit when it would fill none."""

    for sign, visible in ((1, book.bid_quantity), (-1, book.ask_quantity)):
        most = historical_execution_quantize_quantity(Fraction(policy.visible_depth_cap_fraction) * max(visible, 0))
        reason, _ = historical_execution_close_only_exit_quote(
            policy,
            position_quantity=sign * max(_GRID_UNIT, _GRID_UNIT if most is None else most[0]),
            best_bid_price=book.bid,
            best_ask_price=book.ask,
            best_bid_quantity=book.bid_quantity,
            best_ask_quantity=book.ask_quantity,
            depth_multiplier=Fraction(1),
        )
        if reason:
            return True
    return False


def _request_bounds(
    sources: GovernedPaperProtectiveSources, triggers: tuple[HistoricalExecutionTriggerProof, ...]
) -> tuple[HistoricalExecutionRequestBound, ...]:
    """EX-9's strict bound wherever a nonurgent child can be derived or executed (module docstring)."""

    demanded = [item.time_ns for item in triggers if item.trigger_kind in HISTORICAL_PROTECTIVE_NONURGENT_KINDS]
    if not demanded:
        return ()
    first, end = demanded[0], sources.horizon_ns
    if sources.book_threatened_from is not None:
        end = min(end, sources.book_threatened_from)
    known: dict[int, dict[str, GovernedPaperProtectiveBook]] = {}
    instants = {*demanded, *(item.window_start_ns for item in sources.protective_windows)}
    for book in sources.books:
        if first <= book.visible_ns < end:
            known.setdefault(book.visible_ns, {})[book.record_digest] = book
            instants.add(book.visible_ns)
            if _may_refuse(sources.policy, book):
                instants.add(book.visible_ns + sources.method.unusable_book_retry_ns)
    for instant in instants:
        decided = sources.decision_book(instant) if first <= instant < end else None
        if decided is not None:
            known.setdefault(instant, {})[decided.record_digest] = decided
    bounds: list[HistoricalExecutionRequestBound] = []
    for instant in sorted(known):
        ctr = sources.ctr_reading(instant)
        for digest in sorted(known[instant]):
            for side in sorted(HistoricalExecutionSide, key=lambda item: item.value):
                depth = sources.visible_depth(instant, known[instant][digest], side)
                if depth.depth is None:
                    continue
                # Below the CTR-adjusted bound a request passes. An exact depth also proves which one does not: with a
                # qualified CTR every other, without one those at 2% of the unadjusted depth or more.
                passes = governed_paper_ctr_depth_cap(depth, ctr)
                fails = None
                if depth.exact:
                    fails = GOVERNED_PAPER_CTR_DEPTH_FRACTION * Fraction(depth.depth) if passes is None else passes
                if passes is None and fails is None:
                    continue
                bounds.append(
                    HistoricalExecutionRequestBound(
                        time_ns=instant,
                        book_record_digest=digest,
                        side=side,
                        passes_below=None if passes is None else str(passes),
                        fails_from=None if fails is None else str(fails),
                    )
                )
    # Without one quantity proven to pass anywhere no nonurgent child is ever derived, so none is ever asked again.
    if not any(item.passes_below not in (None, "0") for item in bounds):
        return ()
    return tuple(bounds)


def derive_governed_paper_protective_plan(
    sources: GovernedPaperProtectiveSources,
    *,
    ladder: GovernedPaperKillSwitchLadder | None,
    system_states: Sequence[GovernedPaperSystemStateReading],
) -> HistoricalExecutionProtectivePlan:
    """The plan one evaluation's proven risk states imply (module docstring).

    ``ladder`` and ``system_states`` are those of the evaluation itself; ``ladder=None`` states that none exists yet, which
    leaves the integrity proofs as the only triggers. A malformed or foreign input raises
    ``GovernedPaperProtectivePlanError``. Pure.
    """

    if type(sources) is not GovernedPaperProtectiveSources:
        raise _fail("sources_malformed")
    ladder = _canonical_ladder(sources, ladder)
    readings = _canonical_states(sources, system_states)
    triggers = _triggers(ladder, readings, sources.integrity_proofs)
    return HistoricalExecutionProtectivePlan(
        triggers=triggers,
        state_steps=_state_steps(ladder, readings, sources.integrity_proofs),
        reference_advs=sources.adv_steps(),
        liquidity_windows=(),
        request_bounds=_request_bounds(sources, triggers),
    )


__all__ = [
    "GOVERNED_PAPER_PROTECTIVE_DEPTH_MAX_AGE_NS",
    "GOVERNED_PAPER_PROTECTIVE_SOURCE_THREATENED",
    "GovernedPaperProtectiveAuthorityProof",
    "GovernedPaperProtectiveBook",
    "GovernedPaperProtectiveLifecycleContext",
    "GovernedPaperProtectiveMark",
    "GovernedPaperProtectivePlanError",
    "GovernedPaperProtectiveSettlement",
    "GovernedPaperProtectiveSources",
    "derive_governed_paper_protective_plan",
]
