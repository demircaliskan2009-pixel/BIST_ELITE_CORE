"""A governed paper lineage's own history (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``, items C-1 to C-6).

Design authority: decisions D1 to D6 (``docs/crypto_core/s1_own_history_measurement_doctrine_adoption_v1.md``), P-1 to P-6 with
the readings RD-1 to RD-15 (``docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md``), PRDV4 §1.5 to §1.7 and the
companion §3.3 to §3.4. Paper-only, exact, deterministic, point-in-time and fail-closed; no IO, clock, randomness, network or
environment.

ONE derivation re-runs the ONE engine from an authenticated result and its anchor, under the schedule v12 the supplied outcome
declares, and measures what that replay shows. No count, score, flag, state or peak is ever supplied.

* Coordinates. ``(time_ns, phase)`` in the engine's equal-instant order; each has one atomic reading. Windows and deadlines
  depend on ``time_ns`` alone. A publication acts from the first phase of the instant it becomes visible. A reading in a
  DECISION sees that decision's own strategy evaluation and nothing it submits or fills.
* Truth and knowledge. A quantity at a coordinate has one truth and the instant from which this evidence knows it. A reading
  uses it only when that instant is not after its own; otherwise the quantity is MISSING there, for good, whatever is learned
  later. Everything that needs completeness rests on the coverage of an admitted source
  (``governed_paper_own_history_source``); without one nothing is defined.
* Own NAV (C-1). The engine's exact equity at every economic change, mark publication, mark expiry and day boundary. A
  settlement is booked at its liability and known with its final rate.
* Returns (C-2). ``NAV_end / NAV_start - 1`` of completed UTC days; Sharpe over the latest 30 or 90: arithmetic mean, sample
  deviation (n - 1), sqrt(365), no risk-free term. Fewer days are proven insufficient only when each one is known; zero
  variance and a NAV that is not positive leave a complete window undefined.
* Signal (C-3). The exact signed mean of the strategy's latest N visible final funding rates, at every scheduled evaluation
  of ``(t - 30 days, t]`` whatever its action or admission. One evaluation without a full input window, fewer than two
  evaluations, or a mean that is not positive leaves the stability undefined.
* Hit rate (P-6). Closed excursions by their closing coordinate; a net of zero is a non-win; fewer than ten known ones score
  0.5; one unknown outcome blocks.
* Drawdown (P-5). ``1 - NAV / peak`` with the peak since genesis, never reset. An unvalued or uncovered stretch of an open
  position ends every exact reading after it; without a position the NAV cannot move. A lower bound survives such a stretch:
  the NAV of now and one earlier NAV, each verified for itself, prove a fall at least as deep as the one between them, and
  so can prove a breach of the 5 percent limit, inclusive, because whatever lies between them can only raise the peak. A NAV
  is verified when the admitted source is known to hold every settlement and mark behind it; another one proves nothing.
* Score (C-4). ``0.30 S_sharpe + 0.25 S_hitrate + 0.25 S_drawdown + 0.20 S_stability``, kept as an exact rational plus one
  root minus another; every comparison is decided exactly and no rendering ever decides one. ``governed_paper_edge_state``
  replays the state machine over it.
* Orders (C-5). The engine's own submissions in submission order: 1 filled, the filled share of a partial fill, 0 for a
  terminal refusal or rejection, and 0 for a window that closed without a book only once the book series is known to be
  complete over it. Anything else is unresolved and blocks each latest-N window that holds it. A defined rate of the latest
  20 also has its exact execution class (D5), which is the fill leg of PRDV4 §1.5 and says nothing of the exchange's health.
* Completions (C-6). The first coordinate at which the latest 30 days, 90 days, 10 orders or 20 orders are all there and all
  known. It never moves and never returns.
* Decay (PRDV4 §1.7). Whether a DECAY_ALERT is proven, excluded or open, for every instant and not only where a reading was
  taken: the exposure limit of the allocation follows it.
* Prefix (X1). What a sealed day binds of this history is what was visible before its end. An amount published later is in
  none of its parts, whatever it turns out to be.

A check is decided here, never supplied: PASS or FAIL on a defined quantity, FAIL when every completion of the missing own
history refuses, INSUFFICIENT with the covered classes it is open for, BLOCKED otherwise. Whether an incubation record covers
an INSUFFICIENT one is the entry gate's question. Nothing here approves a source, admits an entry or claims an edge.
"""

from __future__ import annotations

import bisect
import itertools
import math
from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction
from typing import Any

from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    EdgeEvidenceVerification,
    edge_authority_binding_snapshot,
    edge_canonical_json,
    edge_payload_digest,
    edge_sha256_text,
)
from crypto_core.validation.edge_kill_quarantine_decision import EdgeKillQuarantineDecision
from crypto_core.validation.governed_paper_edge_state import (
    GOVERNED_PAPER_EDGE_REFUSING_STATES,
    GovernedPaperEdgeObservation,
    GovernedPaperEdgeRelease,
    GovernedPaperEdgeState,
    GovernedPaperEdgeStateHistory,
    replay_governed_paper_edge_states,
)
from crypto_core.validation.governed_paper_own_history_source import (
    GovernedPaperOwnHistoryApprovalKind,
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistoryCoverageView,
    GovernedPaperOwnHistoryLineage,
    GovernedPaperOwnHistorySeries,
    governed_paper_edge_health_release_grounds,
    governed_paper_own_history_canonical_context,
    governed_paper_own_history_coverage,
    governed_paper_own_history_lifecycle_refused_from,
    governed_paper_own_history_qualification_admission,
    governed_paper_own_history_visibility,
)
from crypto_core.validation.historical_decision_run import HistoricalDecisionRun, historical_decision_run_from_payload
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES,
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionEconomicsError,
    HistoricalExecutionEconomicsResult,
    HistoricalExecutionEquityPoint,
    HistoricalExecutionEquityPointKind,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionGovernedPaperDerivation,
    HistoricalExecutionGovernedPaperOutcome,
    HistoricalExecutionOrderObservation,
    HistoricalExecutionTradeStatus,
    simulate_historical_execution_governed_paper_derivation,
)
from crypto_core.validation.historical_execution_economics_policy import historical_execution_render_amount
from crypto_core.validation.historical_pit_dataset import (
    HistoricalPitDataset,
    HistoricalPitRecord,
    verify_historical_pit_dataset,
)
from crypto_core.validation.strategy_executable_profiles import (
    PASSIVE_FUNDING_CARRY_V1,
    get_strategy_executable_profile,
)

_PREFIX = "governed_paper_own_history"
_DIGEST_FIELD = "evidence_digest"
_DAY_NS = 86_400 * 1_000_000_000
_PHASES = HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES
_DECISION = _PHASES.index("DECISION")
_DAY_BOUNDARY = _PHASES.index("UTC_DAY_BOUNDARY")
_SCALE = 10**18
_ROOT_BITS = 160
_At = tuple[int, int]  # a coordinate: the instant and the index of the phase

GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID = "S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1"
GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA = "governed-paper-own-history-evidence.v2"
GOVERNED_PAPER_OWN_HISTORY_DRAWDOWN_LIMIT = Fraction(1, 20)  # PRDV4 §1.6, Family B, inclusive
_ANNUAL_DAYS = 365
_SIGNAL_WINDOW_NS = 30 * _DAY_NS
_MINIMUM_TRADES = 10  # PRDV4 §1.6 Component 2: below it the component is neutral
_ZERO, _ONE = Fraction(0), Fraction(1)
_SHARPE_WEIGHT, _HIT_WEIGHT = Fraction(3, 10), Fraction(1, 4)
_DRAWDOWN_WEIGHT, _STABILITY_WEIGHT = Fraction(1, 4), Fraction(1, 5)

# The covered classes measured here (companion §3.3); U5 stays with the Kelly reading.
_SHARPE_CLASSES = (("U1", 30), ("U2", 90))
_ORDER_CLASSES = (("U3", 10), ("U4", 20))

GOVERNED_PAPER_OWN_HISTORY_NOT_PROVEN = "own_history_not_proven_at_the_reading"


class GovernedPaperOwnHistoryError(EdgeArtifactError):
    """An input that is not authentic, or facts that contradict one another: no history is represented over them."""


class GovernedPaperOwnHistoryCategory(str, Enum):
    """What is proven about a quantity at a coordinate (decision D6; PASS and FAIL belong to the checks)."""

    DEFINED = "DEFINED"
    INSUFFICIENT = "PROVEN_INSUFFICIENT_HISTORY"
    MISSING = "MISSING_OR_UNPROVEN_HISTORY"
    UNDEFINED = "COMPLETE_BUT_MATHEMATICALLY_UNDEFINED"


class GovernedPaperOwnHistoryCheckStatus(str, Enum):
    PASS = "PASS"  # noqa: S105 - a check status, not a credential
    FAIL = "FAIL"
    INSUFFICIENT = "INSUFFICIENT"
    BLOCKED = "BLOCKED"


class GovernedPaperOwnHistoryCheckName(str, Enum):
    """The decided comparisons of one reading and what consumes each."""

    EDGE_HEALTH_AT_LEAST_0_30 = "edge_health_at_least_0_30"  # NT-E01, membership
    EDGE_HEALTH_ABOVE_0_50 = "edge_health_above_0_50"  # NT-E04
    EDGE_HEALTH_AT_LEAST_0_70 = "edge_health_at_least_0_70"  # alpha_edge is 1 (SCALE-1)
    EDGE_STATE_ENABLED = "edge_state_established_and_enabled"  # NT-E02
    NO_DECAY_ALERT = "no_decay_alert"  # DE-WEIGHT is not triggered (SCALE-1)
    BOOST_CONDITION = "boost_condition"  # the share vector of a rebalance
    FILL_RATE_10 = "last_10_orders_fill_rate_at_least_0_50"  # NT-X02
    FILL_RATE_20 = "last_20_orders_fill_rate_above_0_70"  # the PRDV4 §1.5 fill leg
    NO_HIT_RATE_ALERT = "no_hit_rate_alert"  # monitoring only: it blocks nothing


class GovernedPaperExecutionClass(str, Enum):
    """The fill-rate leg of the PRDV4 §1.5 execution condition, on the exact rate of the last 20 orders (decision D5)."""

    OPTIMAL = "OPTIMAL"  # above 0.90
    DEGRADED = "DEGRADED"  # above 0.70, up to 0.90 itself
    IMPAIRED = "IMPAIRED"  # from 0.50 itself up to 0.70 itself
    HALTED = "HALTED"  # below 0.50


# What Family B may enter in: "Execution condition: OPTIMAL or DEGRADED" (PRDV4 §1.5, row B).
GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED = (GovernedPaperExecutionClass.OPTIMAL, GovernedPaperExecutionClass.DEGRADED)


class GovernedPaperOwnHistoryTrigger(str, Enum):
    """Why a reading was taken: a decision of the lineage, or an allocation rebalance (PRDV4 §1.7)."""

    DECISION = "DECISION"
    UTC_MIDNIGHT = "UTC_MIDNIGHT"
    EDGE_STATE_TRANSITION = "EDGE_STATE_TRANSITION"


@dataclass(frozen=True)
class GovernedPaperOwnHistoryQuantity:
    """One quantity at one coordinate: its category there, how many own observations it rests on and, while it is DEFINED,
    certified outward scale-18 bounds of its exact value. A MISSING drawdown can still show its proven lower bound. No
    threshold is ever decided on a bound."""

    name: str
    category: GovernedPaperOwnHistoryCategory
    observations: int
    lower: str | None
    upper: str | None
    reason: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryCheck:
    """One decided comparison. ``covered_classes`` name, for INSUFFICIENT only, the covered classes whose missing own history
    alone leaves it open. ``execution_class`` belongs to the last-20 fill rate alone and is None until that rate is defined,
    also where no completion of it could pass."""

    name: GovernedPaperOwnHistoryCheckName
    status: GovernedPaperOwnHistoryCheckStatus
    covered_classes: tuple[str, ...]
    reason: str
    execution_class: GovernedPaperExecutionClass | None = None

    def execution_class_fits(self) -> bool:
        """Whether the class is one this comparison can have: an admitted one with PASS, another one or none with FAIL."""

        found, passed = self.execution_class, self.status is GovernedPaperOwnHistoryCheckStatus.PASS
        if found is None:
            return not passed or self.name is not GovernedPaperOwnHistoryCheckName.FILL_RATE_20
        return (
            type(found) is GovernedPaperExecutionClass
            and self.name is GovernedPaperOwnHistoryCheckName.FILL_RATE_20
            and (passed or self.status is GovernedPaperOwnHistoryCheckStatus.FAIL)
            and passed is (found in GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED)
        )

    def excepted_by(self, classes: Collection[str]) -> bool:
        """Whether missing own history of ``classes``, and nothing else, leaves this comparison open."""

        return (
            self.status is GovernedPaperOwnHistoryCheckStatus.INSUFFICIENT
            and self.covered_classes != ()
            and set(self.covered_classes) <= set(classes)
        )


@dataclass(frozen=True)
class GovernedPaperOwnHistoryReading:
    """Everything this history proves at one coordinate. ``effective_from_ns`` is the first instant whose decision reads it."""

    trigger: GovernedPaperOwnHistoryTrigger
    decision_sequence: int | None
    time_ns: int
    phase: str
    effective_from_ns: int
    state: GovernedPaperEdgeState
    state_proven: bool
    quantities: tuple[GovernedPaperOwnHistoryQuantity, ...]
    checks: tuple[GovernedPaperOwnHistoryCheck, ...]

    def check(self, name: GovernedPaperOwnHistoryCheckName) -> GovernedPaperOwnHistoryCheck:
        return next(item for item in self.checks if item.name is name)

    def quantity(self, name: str) -> GovernedPaperOwnHistoryQuantity:
        return next(item for item in self.quantities if item.name == name)


@dataclass(frozen=True)
class GovernedPaperOwnHistoryDay:
    """One UTC day of the lineage: its opening NAV (bounds; None while a position has no fresh mark), from when every amount
    in it is visible, from when it is known to miss nothing (None: never), and the digest of the day's equity points.

    The digest holds what each point shows at its own instant: the position, the realized gross, the fees and the mark
    valuation, all exact. The funding is not among it, because a final rate can be published later: the settlements of the
    evidence carry it, each with its own publication, and with them the points give every equity exactly."""

    day_start_ns: int
    opening_nav_lower: str | None
    opening_nav_upper: str | None
    opening_nav_visible_from_ns: int | None
    known_from_ns: int | None
    equity_point_count: int
    equity_path_digest: str


@dataclass(frozen=True)
class GovernedPaperOwnHistorySettlement:
    """One funding settlement of the own position, booked at its liability. The rate behind it, and so its exact ``amount``
    (``str(Fraction)``), is visible from ``published_ns`` on."""

    liability_ns: int
    published_ns: int
    amount: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryEvaluation:
    """One scheduled strategy evaluation: the exact scalar (``str(Fraction)``), or None without a full input window."""

    decision_sequence: int
    time_ns: int
    action: str
    scalar: str | None
    input_count: int
    first_input_event_ns: int


@dataclass(frozen=True)
class GovernedPaperOwnHistoryTrade:
    """One closed excursion FLAT to nonzero to FLAT, at its closing coordinate. Its net result is visible from
    ``visible_from_ns`` on, when the last final rate it carries is, and known to miss nothing from ``known_from_ns`` on."""

    trade_id: str
    opened_at_ns: int
    closed_at_ns: int
    closed_phase: str
    visible_from_ns: int
    known_from_ns: int | None
    win: bool
    realized_net_lower: str
    realized_net_upper: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryOrder:
    """One logical simulated submission and its end. ``fill_fraction`` is exact and None while the order is unresolved;
    ``known_from_ns`` is None while its end, or the absence of a book behind it, is not proven.

    ``submission_id`` is the identity it keeps in every longer replay of its lineage, pending or ended. ``order_id``,
    ``order_digest`` and ``source_digest`` are the engine's own and name the run, which grows with every day."""

    submission_id: str
    submission_sequence: int
    order_kind: str
    order_id: str
    order_digest: str
    source_digest: str
    authority_digest: str
    authority_start_ns: int
    authority_end_ns: int
    submitted_at_ns: int
    submitted_phase: str
    requested_quantity: str
    ended_at_ns: int | None
    ended_phase: str | None
    outcome: str | None
    reason: str
    filled_quantity: str | None
    fill_fraction: str | None
    known_from_ns: int | None


@dataclass(frozen=True)
class GovernedPaperOwnHistoryTransition:
    time_ns: int
    phase: str
    previous: GovernedPaperEdgeState
    state: GovernedPaperEdgeState
    cause: str
    episode: int | None


@dataclass(frozen=True)
class GovernedPaperOwnHistoryReleaseResult:
    release_digest: str
    release_ns: int
    granted: bool
    reason: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryStateSpan:
    """The state decisions and fills read from ``effective_from_ns`` on, to the next span."""

    effective_from_ns: int
    state: GovernedPaperEdgeState
    proven: bool


@dataclass(frozen=True)
class GovernedPaperOwnHistoryDecaySpan:
    """The NO_DECAY_ALERT comparison decisions and fills read from ``effective_from_ns`` on, to the next span: FAIL is a
    proven DECAY_ALERT, PASS its proven absence, anything else leaves it open."""

    effective_from_ns: int
    status: GovernedPaperOwnHistoryCheckStatus


@dataclass(frozen=True)
class GovernedPaperOwnHistoryCompletion:
    """The irreversible end of one covered class's missing history."""

    covered_class: str
    time_ns: int
    phase: str
    effective_from_ns: int


@dataclass(frozen=True)
class GovernedPaperOwnHistoryEvidence:
    """The own history of one lineage over ``[genesis, horizon)``, as its own replay proves it."""

    schema_version: str
    contract_id: str
    genesis_digest: str
    sleeve_id: str
    edge_id: str
    lifecycle_subject_digest: str
    instrument: str
    exchange: str
    start_ns: int
    horizon_ns: int
    result_digest: str
    outcome_digest: str
    schedule_digest: str
    run_digest: str
    dataset_digest: str
    qualification_digest: str
    qualification_admission: str
    revocation_digests: tuple[str, ...]
    capture_digest: str
    lifecycle_decision_digests: tuple[str, ...]
    lifecycle_refused_from_ns: int | None
    days: tuple[GovernedPaperOwnHistoryDay, ...]
    settlements: tuple[GovernedPaperOwnHistorySettlement, ...]
    evaluations: tuple[GovernedPaperOwnHistoryEvaluation, ...]
    trades: tuple[GovernedPaperOwnHistoryTrade, ...]
    orders: tuple[GovernedPaperOwnHistoryOrder, ...]
    transitions: tuple[GovernedPaperOwnHistoryTransition, ...]
    releases: tuple[GovernedPaperOwnHistoryReleaseResult, ...]
    state_spans: tuple[GovernedPaperOwnHistoryStateSpan, ...]
    decay_spans: tuple[GovernedPaperOwnHistoryDecaySpan, ...]
    completions: tuple[GovernedPaperOwnHistoryCompletion, ...]
    rebalances: tuple[GovernedPaperOwnHistoryReading, ...]
    readings: tuple[GovernedPaperOwnHistoryReading, ...]
    evidence_digest: str
    paper_only: bool = True
    synthetic_source_used: bool = False
    real_source_qualified: bool = False
    entry_authorized: bool = False
    edge_proven: bool = False
    production_use_authorized: bool = False

    def reading_of(self, decision_sequence: int) -> GovernedPaperOwnHistoryReading:
        """The reading of one decision of the lineage."""

        index = bisect.bisect_left(self.readings, decision_sequence, key=lambda item: item.decision_sequence)
        if index == len(self.readings) or self.readings[index].decision_sequence != decision_sequence:
            raise _fail("decision_without_a_reading")
        return self.readings[index]

    def completed_from(self, covered_class: str) -> int | None:
        """The first instant whose decision finds the own history of ``covered_class`` complete, or None."""

        return next((item.effective_from_ns for item in self.completions if item.covered_class == covered_class), None)


# --- helpers -----------------------------------------------------------------------------------------------------------


def _fail(code: str) -> GovernedPaperOwnHistoryError:
    return GovernedPaperOwnHistoryError(f"{_PREFIX}:{code}")


def _serialize(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        return {item.name: _serialize(getattr(value, item.name)) for item in fields(value)}
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [_serialize(item) for item in value]
    return value


def _latest(*instants: int | None) -> int | None:
    """The instant from which all of them hold, or None when one never does."""

    known = [item for item in instants if item is not None]
    return max(known) if len(known) == len(instants) else None


def _effective(at: _At) -> int:
    """The first instant whose decision reads what happens at ``at``."""

    return at[0] if at[1] <= _DECISION else at[0] + 1


# --- exact numbers -------------------------------------------------------------------------------------------------------


def _text(units: int) -> str:
    whole, part = divmod(abs(units), _SCALE)
    return f"{'-' if units < 0 else ''}{whole}.{part:018d}"


def _bounds(low: Fraction, high: Fraction) -> tuple[str, str]:
    """Outward scale-18 decimals around ``[low, high]``."""

    floor = low.numerator * _SCALE // low.denominator
    return _text(floor), _text(-(-high.numerator * _SCALE // high.denominator))


@dataclass(frozen=True)
class _Root:
    """An exact square root: its radicand, and integers around the root at scale ``2 ** 160`` (equal when exact)."""

    square: Fraction
    low: int
    high: int

    @staticmethod
    def of(square: Fraction) -> _Root:
        scaled, rest = divmod(square.numerator << 2 * _ROOT_BITS, square.denominator)
        low = math.isqrt(scaled)
        return _Root(square, low, low if low * low == scaled and rest == 0 else low + 1)

    def interval(self) -> tuple[Fraction, Fraction]:
        return Fraction(self.low, 1 << _ROOT_BITS), Fraction(self.high, 1 << _ROOT_BITS)


_NO_ROOT = _Root(_ZERO, 0, 0)


def _sign(value: Fraction) -> int:
    return (value > 0) - (value < 0)


def _sign_with_root(offset: Fraction, factor: Fraction, square: Fraction) -> int:
    """The exact sign of ``offset + factor * sqrt(square)``."""

    if factor == 0 or square == 0:
        return _sign(offset)
    if _sign(offset) * _sign(factor) >= 0:
        return _sign(factor)
    return _sign(offset) * _sign(offset * offset - factor * factor * square)


@dataclass(frozen=True)
class _Score:
    """An exact edge-health value ``rational + sqrt(plus) - sqrt(minus)``."""

    rational: Fraction
    plus: _Root
    minus: _Root

    def sign_against(self, threshold: Fraction) -> int:
        """The exact sign of ``self - threshold``: by the integer bounds where they decide it, by squaring otherwise."""

        offset = self.rational - threshold
        low, rest = divmod(offset.numerator << _ROOT_BITS, offset.denominator)
        if low + self.plus.low - self.minus.high > 0:
            return 1
        if low + (rest > 0) + self.plus.high - self.minus.low < 0:
            return -1
        if _sign_with_root(offset, _ONE, self.plus.square) < 0:
            return -1
        # both sides of offset + sqrt(plus) >= 0 and sqrt(minus) >= 0 are squared, which keeps their order
        squares = offset * offset + self.plus.square - self.minus.square
        return _sign_with_root(squares, 2 * offset, self.plus.square)

    def bounds(self) -> tuple[str, str]:
        plus, minus = self.plus.interval(), self.minus.interval()
        return _bounds(self.rational + plus[0] - minus[1], self.rational + plus[1] - minus[0])


@dataclass(frozen=True)
class _Sharpe:
    """An annualized Sharpe ratio: the sign of the mean, and the exact square ``365 mean^2 / variance``."""

    sign: int
    root: _Root

    @property
    def signed_square(self) -> Fraction:
        return self.sign * self.root.square

    def bounds(self) -> tuple[str, str]:
        low, high = self.root.interval()
        return _bounds(low, high) if self.sign >= 0 else _bounds(-high, -low)


# --- the truth about one quantity ----------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Fact:
    """The truth about one quantity at one coordinate and the instant from which it is known (None: never)."""

    known_ns: int | None
    category: GovernedPaperOwnHistoryCategory
    count: int
    value: Any = None
    reason: str = ""

    def known_at(self, now_ns: int) -> bool:
        return self.known_ns is not None and self.known_ns <= now_ns

    def is_at(self, now_ns: int, category: GovernedPaperOwnHistoryCategory) -> bool:
        """Whether it is known at ``now_ns`` to be of ``category``: what is learned later never answers for then."""

        return self.category is category and self.known_at(now_ns)


_DEFINED = GovernedPaperOwnHistoryCategory.DEFINED
_INSUFFICIENT = GovernedPaperOwnHistoryCategory.INSUFFICIENT
_MISSING = GovernedPaperOwnHistoryCategory.MISSING
_UNDEFINED = GovernedPaperOwnHistoryCategory.UNDEFINED


@dataclass(frozen=True)
class _PathPoint:
    """The own NAV from one coordinate on: the last valuation there and the highest NAV since genesis; then from when its
    amounts are visible, from when no settlement behind it can be missing, and from when nothing of the whole path up to it can
    be (None: never)."""

    at: _At
    equity: Fraction | None
    peak: Fraction
    open: bool  # a position is open from here on
    mark_event_ns: int | None  # the mark that values it
    known_ns: int
    funded_ns: int | None
    path_ns: int | None


@dataclass(frozen=True)
class _Evaluation:
    time_ns: int
    scalar: Fraction | None
    first_input_ns: int


@dataclass(frozen=True)
class _ClosedTrade:
    at: _At
    opened_ns: int
    net: Fraction
    visible_ns: int
    known_ns: int | None


@dataclass(frozen=True)
class _Order:
    submitted: _At
    ended: _At | None
    fraction: Fraction | None
    known_ns: int | None


class _Coverage:
    """The three series of the one admitted source, each proven against the dataset's own records."""

    def __init__(
        self,
        context: GovernedPaperOwnHistoryContext,
        dataset: HistoricalPitDataset,
        *,
        lineage: GovernedPaperOwnHistoryLineage,
        run: HistoricalDecisionRun,
        result: HistoricalExecutionEconomicsResult,
    ) -> None:
        qualification = context.qualification
        self.admission = "no_own_history_source_supplied"
        approved: int | None = None
        series_ids = {
            GovernedPaperOwnHistorySeries.FUNDING: result.funding_series_id,
            GovernedPaperOwnHistorySeries.MARK: result.mark_series_id,
            GovernedPaperOwnHistorySeries.ORDER_BOOK: result.order_book_series_id,
        }
        if qualification is not None:
            if (
                qualification.funding_series_id,
                qualification.mark_series_id,
                qualification.order_book_series_id,
                qualification.profile_id,
                qualification.profile_semantics_digest,
                qualification.executable_binding_digest,
            ) != (
                *series_ids.values(),
                run.profile_id,
                run.profile_semantics_digest,
                run.executable_binding_digest,
            ):
                raise _fail("qualification_of_another_source_or_binding")
            self.admission = governed_paper_own_history_qualification_admission(qualification)
            approved = None if self.admission else qualification.approval_time_ns
        revoked = min((item.effective_from_ns for item in context.revocations), default=None)
        segments = () if context.capture is None else context.capture.segments
        by_series: dict[str, list[tuple[int, HistoricalPitRecord]]] = {name: [] for name in series_ids.values()}
        for record in dataset.records:
            visible = governed_paper_own_history_visibility(record)
            if visible is not None and record.series_id in by_series:
                by_series[record.series_id].append((visible, record))
        for found in by_series.values():
            found.sort(key=lambda item: item[0])
        self.funding_starts = [
            item.start_ns for item in segments if item.series is GovernedPaperOwnHistorySeries.FUNDING
        ]
        self.instants = {item.known_from_ns for item in segments}
        self.instants.update(edge for item in segments for edge in (item.start_ns, item.end_ns))
        self.instants.update(item for item in (approved, revoked) if item is not None)
        views = {}
        for series, name in series_ids.items():
            own = [item for item in segments if item.series is series]
            visibilities = [visible for visible, _ in by_series[name]]
            for item in own:
                low, high = (bisect.bisect_left(visibilities, edge) for edge in (item.start_ns, item.end_ns))
                if item != governed_paper_own_history_coverage(
                    (record for _, record in by_series[name][low:high]),
                    series=series,
                    series_id=name,
                    instrument=lineage.instrument,
                    start_ns=item.start_ns,
                    end_ns=item.end_ns,
                    known_from_ns=item.known_from_ns,
                ):
                    raise _fail("capture_contradicts_the_dataset")
            views[series] = GovernedPaperOwnHistoryCoverageView(own, approved, revoked)
        self.funding = views[GovernedPaperOwnHistorySeries.FUNDING]
        self.marks = views[GovernedPaperOwnHistorySeries.MARK]
        self.books = views[GovernedPaperOwnHistorySeries.ORDER_BOOK]
        self.usable_from = self.funding.usable_from


# --- the measurement -------------------------------------------------------------------------------------------------------


class _History:
    """The one measurement over one authenticated replay (module docstring)."""

    def __init__(
        self,
        derivation: HistoricalExecutionGovernedPaperDerivation,
        *,
        lineage: GovernedPaperOwnHistoryLineage,
        run: HistoricalDecisionRun,
        dataset: HistoricalPitDataset,
        coverage: _Coverage,
    ) -> None:
        self.start_ns, self.horizon_ns = run.evaluation_start_ns, run.evaluation_end_ns
        self.coverage = coverage
        self.path = self._own_path(derivation.equity_path)
        self.path_keys = [item.at for item in self.path]
        self.peaks = self._verified_peaks()
        self.evaluations = self._signal(run, dataset)
        self.evaluation_keys = [(item.time_ns, _DECISION) for item in self.evaluations]
        self.trades = self._closed_trades(derivation)
        self.trade_keys = [item.at for item in self.trades]
        self.orders = [self._order(item) for item in derivation.order_observations]
        self.order_keys = [item.submitted for item in self.orders]
        first = -(-self.start_ns // _DAY_NS) * _DAY_NS
        self.days = range(first, self.horizon_ns, _DAY_NS)
        self.navs = [self._opening_nav(day) for day in self.days]
        self.sharpes: dict[tuple[int, int], _Fact] = {}
        self.signals: dict[tuple[int, int], _Fact] = {}
        self.hits: dict[tuple[int, int], _Fact] = {}
        self.states: GovernedPaperEdgeStateHistory | None = None

    # -- the engine's facts --

    def _own_path(self, points: Sequence[HistoricalExecutionEquityPoint]) -> list[_PathPoint]:
        path: list[_PathPoint] = []
        for item in points:
            at = (item.time_ns, _PHASES.index(item.phase))
            if at[0] >= self.horizon_ns:  # a settlement liable at the end is booked by a longer replay only
                break
            before = path[-1] if path else None
            if before is not None and before.at == at:  # one coordinate, one reading: the last valuation there
                path.pop()
                before = path[-1] if path else None
            funded: int | None = item.known_from_ns
            complete = funded
            if before is not None:
                funded = _latest(before.funded_ns, self._funded(before, item.known_from_ns))
                complete = _latest(before.path_ns, funded, self._marked(before, at[0]))
            peak = item.equity if before is None else before.peak
            if peak is None or peak <= 0:
                raise _fail("genesis_equity_not_positive")
            path.append(
                _PathPoint(
                    at=at,
                    equity=item.equity,
                    peak=peak if item.equity is None else max(peak, item.equity),
                    open=item.position_quantity != 0,
                    mark_event_ns=item.mark_event_ns,
                    known_ns=item.known_from_ns,
                    funded_ns=funded,
                    path_ns=None if item.equity is None else complete,
                )
            )
        if not path or path[0].at[0] != self.start_ns:
            raise _fail("equity_path_without_the_genesis_valuation")
        return path

    def _funded(self, point: _PathPoint, now_ns: int) -> int | None:
        """From when no settlement of the position open since ``point`` can be missing up to ``now_ns``. None can apply while
        there is no position; the engine itself refuses a replay without one its funding grid expects."""

        return self.coverage.funding.proven_from(point.at[0], now_ns) if point.open else now_ns

    def _marked(self, point: _PathPoint, now_ns: int) -> int | None:
        """From when it is known that no better mark existed for the position open since ``point`` up to ``now_ns``: a better
        one is newer than the mark in use, so it became visible after that mark's own instant."""

        if not point.open:
            return now_ns
        return None if point.mark_event_ns is None else self.coverage.marks.proven_from(point.mark_event_ns, now_ns)

    def _verified(self, point: _PathPoint, now_ns: int) -> int | None:
        """From when the source verifies that the NAV of ``point`` is the own NAV up to ``now_ns``, with every settlement and
        mark behind it, or None. What the path does before the point's position opened, or while no mark valued it, is not
        asked."""

        known = _latest(point.funded_ns, self._funded(point, now_ns), self._marked(point, now_ns))
        return None if known is None else self.coverage.usable_from(known)

    def _verified_peaks(self) -> list[tuple[tuple[int, Fraction], ...]]:
        """Per point, the verified NAVs up to it that can be a peak: each with the instant from which it is one, increasing
        in both. A NAV another one reaches no later is left out; the instants before the point's own count as its own."""

        found: list[tuple[tuple[int, Fraction], ...]] = []
        for point in self.path:
            sampled = list(found[-1]) if found else []
            verified = None if point.equity is None else self._verified(point, point.at[0])
            if verified is not None:
                sampled.append((verified, point.equity))  # type: ignore[arg-type]
            kept: list[tuple[int, Fraction]] = []
            reached = ((max(known, point.at[0]), nav) for known, nav in sampled)
            for known, nav in sorted(reached, key=lambda item: (item[0], -item[1])):
                if not kept or nav > kept[-1][1]:
                    kept.append((known, nav))
            found.append(tuple(kept))
        return found

    def _signal(self, run: HistoricalDecisionRun, dataset: HistoricalPitDataset) -> list[_Evaluation]:
        lookback = next(
            int(item.value) for item in run.parameter_assignment if item.parameter_id == "final_funding_lookback_count"
        )
        rate_name = get_strategy_executable_profile(run.profile_id).required_value_names[0]
        records = {item.record_digest: item for item in dataset.records}
        found: list[_Evaluation] = []
        for decision in run.decisions:
            used = [records[digest] for digest in decision.input_record_digests]
            rates = [Fraction(value.value) for record in used for value in record.values if value.name == rate_name]
            full = len(used) == lookback == decision.used_observation_count and len(rates) == lookback
            first = min((record.event_time_ns for record in used), default=decision.decision_time_ns)
            found.append(_Evaluation(decision.decision_time_ns, sum(rates, _ZERO) / lookback if full else None, first))
        return found

    def _closed_trades(self, derivation: HistoricalExecutionGovernedPaperDerivation) -> list[_ClosedTrade]:
        closed = [item for item in derivation.outcome.trades if item.status is HistoricalExecutionTradeStatus.CLOSED]
        found: list[_ClosedTrade] = []
        for record, values, phase in zip(
            closed, derivation.trade_exact_values, derivation.trade_close_phases, strict=True
        ):
            net = historical_execution_render_amount(values.realized_net_pnl)
            if (record.trade_id, record.realized_net_pnl) != (values.trade_id, net) or record.end_time_ns is None:
                raise _fail("trade_facts_not_of_the_trade_ledger")
            found.append(
                _ClosedTrade(
                    (record.end_time_ns, _PHASES.index(phase)),
                    record.start_time_ns,
                    values.realized_net_pnl,
                    values.knowledge_ns,
                    self.coverage.funding.proven_from(record.start_time_ns, values.knowledge_ns),
                )
            )
        return found

    def _order(self, item: HistoricalExecutionOrderObservation) -> _Order:
        submitted = (item.submitted_ns, _PHASES.index(item.submitted_phase))
        if item.end_ns is None or item.end_phase is None or item.filled_quantity is None:
            return _Order(submitted, None, None, None)
        if (
            item.without_a_book
        ):  # nothing executable was seen: conclusive only where every publication is known to be there
            known = self.coverage.books.proven_from(item.submitted_ns, item.end_ns)
        else:
            known = item.end_ns
        fraction = item.filled_quantity / item.requested_quantity
        if not 0 <= fraction <= 1:
            raise _fail("fill_fraction_outside_0_1")
        return _Order(submitted, (item.end_ns, _PHASES.index(item.end_phase)), fraction, known)

    # -- facts --

    def _index(self, at: _At) -> int:
        return bisect.bisect_right(self.path_keys, at) - 1

    def _point(self, at: _At) -> _PathPoint:
        return self.path[self._index(at)]

    def opening_point(self, day_ns: int) -> _PathPoint:
        """What a day opens with, which is what the day before ends with; the genesis day opens with the genesis."""

        return self.path[0] if day_ns == self.start_ns else self._point((day_ns, _DAY_BOUNDARY))

    def _opening_nav(self, day_ns: int) -> tuple[Fraction | None, int | None]:
        point = self.opening_point(day_ns)
        if point.equity is None:
            return None, None
        return point.equity, _latest(point.funded_ns, self._funded(point, day_ns), self._marked(point, day_ns))

    def completed_days(self, at: _At) -> int:
        """How many UTC days of the lineage are complete at ``at``: a day ends in the UTC_DAY_BOUNDARY phase of its last
        instant's successor."""

        opened = bisect.bisect_right(self.days, at[0] if at[1] >= _DAY_BOUNDARY else at[0] - 1)
        return max(opened - 1, 0)

    def sharpe(self, size: int, at: _At) -> _Fact:
        completed = self.completed_days(at)
        fact = self.sharpes.get((size, completed))
        if fact is None:
            fact = self.sharpes[size, completed] = self._sharpe(size, completed)
        return replace(fact, known_ns=_latest(fact.known_ns, self.coverage.usable_from(at[0])))

    def _sharpe(self, size: int, completed: int) -> _Fact:
        navs = self.navs[max(completed - size, 0) : completed + 1]
        known = _latest(0, *(item[1] for item in navs))
        values = [item[0] for item in navs]
        count = min(size, completed)
        if known is None or None in values:
            return _Fact(None, _MISSING, count)
        if any(value <= 0 for value in values):  # type: ignore[operator]
            return _Fact(known, _UNDEFINED, count, reason="own_nav_not_positive")
        if completed < size:
            return _Fact(known, _INSUFFICIENT, count, reason=f"fewer_than_{size}_completed_utc_days")
        returns = [later / earlier - 1 for earlier, later in itertools.pairwise(values)]  # type: ignore[operator]
        mean = sum(returns, _ZERO) / size
        variance = (sum((item * item for item in returns), _ZERO) - size * mean * mean) / (size - 1)
        if variance == 0:
            return _Fact(known, _UNDEFINED, count, reason="zero_variance")
        root = _Root.of(_ANNUAL_DAYS * mean * mean / variance)
        return _Fact(known, _DEFINED, count, _Sharpe(_sign(mean), root))

    def stability(self, at: _At) -> _Fact:
        """The signal's coefficient of variation, as its exact square."""

        high = bisect.bisect_right(self.evaluation_keys, at)
        low = bisect.bisect_right(self.evaluation_keys, (at[0] - _SIGNAL_WINDOW_NS, len(_PHASES)))
        fact = self.signals.get((low, high))
        if fact is None:
            fact = self.signals[low, high] = self._stability(self.evaluations[low:high])
        first = max(self.start_ns, at[0] - _SIGNAL_WINDOW_NS)
        if low < high:  # an evaluation is its latest N inputs: a missing one would be newer than the oldest it used
            first = min(first, self.evaluations[low].first_input_ns)
        return replace(fact, known_ns=self.coverage.funding.proven_from(first, at[0]))

    @staticmethod
    def _stability(window: Sequence[_Evaluation]) -> _Fact:
        scalars = [item.scalar for item in window if item.scalar is not None]
        count = len(window)
        if len(scalars) != count:
            return _Fact(None, _UNDEFINED, count, reason="an_evaluation_without_a_full_input_window")
        if count < 2:
            return _Fact(None, _INSUFFICIENT, count, reason="fewer_than_2_strategy_evaluations")
        mean = sum(scalars, _ZERO) / count
        if mean <= 0:
            return _Fact(None, _UNDEFINED, count, reason="signal_mean_not_positive")
        variance = (sum((item * item for item in scalars), _ZERO) - count * mean * mean) / (count - 1)
        return _Fact(None, _DEFINED, count, variance / (mean * mean))

    def hit_rate(self, days: int, at: _At) -> _Fact:
        """The wins and closed excursions of the trailing window, as ``(wins, total)``."""

        window_ns = days * _DAY_NS
        high = bisect.bisect_right(self.trade_keys, at)
        low = bisect.bisect_right(self.trade_keys, (at[0] - window_ns, len(_PHASES)))
        fact = self.hits.get((low, high))
        if fact is None:
            members = self.trades[low:high]
            known = _latest(0, *(item.known_ns for item in members))
            wins = sum(1 for item in members if item.net > 0)
            fact = self.hits[low, high] = _Fact(known, _DEFINED, len(members), (wins, len(members)))
        covered = self.coverage.funding.proven_from(max(self.start_ns, at[0] - window_ns), at[0])
        return replace(fact, known_ns=_latest(fact.known_ns, covered))

    def drawdown(self, at: _At) -> _Fact:
        """The exact drawdown from the highest own NAV since genesis."""

        point, now = self._point(at), at[0]
        if point.equity is None:
            return _Fact(None, _MISSING, 0)
        known = _latest(
            point.path_ns, self._funded(point, now), self._marked(point, now), self.coverage.usable_from(now)
        )
        return _Fact(known, _DEFINED, 0, 1 - point.equity / point.peak)

    def breached_from(self, at: _At) -> int | None:
        """From when two verified NAVs prove a drawdown at or above the limit at ``at`` (RD-9): the one there, and an earlier
        one that it lies the limit or more below. None when they never do."""

        index = self._index(at)
        point, limit = self.path[index], 1 - GOVERNED_PAPER_OWN_HISTORY_DRAWDOWN_LIMIT
        if point.equity is None:
            return None
        peak = next((known for known, nav in self.peaks[index] if point.equity <= limit * nav), None)
        return None if peak is None else _latest(peak, self._verified(point, at[0]))

    def decay(self, at: _At) -> GovernedPaperOwnHistoryCheck:
        return _decay_check(self.sharpe(30, at), self.sharpe(90, at), at[0])

    def others(self, at: _At) -> tuple[_Fact, ...]:
        """The three components of the score beside the Sharpe one."""

        return self.hit_rate(30, at), self.drawdown(at), self.stability(at)

    @staticmethod
    def _score(others: Sequence[_Fact], sharpe: _Sharpe | None) -> _Score:
        """The exact score; without a Sharpe ratio its highest completion, whose component is 1."""

        (wins, total), drawdown, square = (item.value for item in others)
        rational = _HIT_WEIGHT * (
            Fraction(1, 2)
            if total < _MINIMUM_TRADES
            else min(max((Fraction(wins, total) - Fraction(7, 20)) / Fraction(3, 10), _ZERO), _ONE)
        )
        rational += _DRAWDOWN_WEIGHT * max(1 - drawdown / GOVERNED_PAPER_OWN_HISTORY_DRAWDOWN_LIMIT, _ZERO)
        minus = _NO_ROOT
        if square < 4:  # S_stability = 1 - CV / 2, and 0 from a coefficient of 2 on
            rational += _STABILITY_WEIGHT
            minus = _Root.of(_STABILITY_WEIGHT * _STABILITY_WEIGHT * square / 4)
        plus = _NO_ROOT
        if sharpe is None or sharpe.signed_square >= 4:  # S_sharpe = Sharpe / 2, clamped to [0, 1]
            rational += _SHARPE_WEIGHT
        elif sharpe.sign > 0:
            plus = _Root.of(_SHARPE_WEIGHT * _SHARPE_WEIGHT * sharpe.root.square / 4)
        return _Score(rational, plus, minus)

    def score(self, at: _At) -> _Fact:
        sharpe, others = self.sharpe(30, at), self.others(at)
        known = _latest(sharpe.known_ns, *(item.known_ns for item in others))
        missing = next((item for item in others if item.category is not _DEFINED), None)
        if missing is not None:  # none of these is ever a covered reading
            return _Fact(
                known, missing.category if missing.category is _MISSING else _UNDEFINED, 0, None, missing.reason
            )
        if sharpe.category is not _DEFINED:
            return _Fact(known, sharpe.category, 0, None, sharpe.reason)
        return _Fact(known, _DEFINED, 0, self._score(others, sharpe.value))

    # -- the state machine --

    def observation(self, at: _At) -> GovernedPaperEdgeObservation:
        """What is proven about the edge at ``at`` from what is known there, and what may stay hidden behind it."""

        now = at[0]
        breached = self.breached_from(at)
        if breached is not None and breached <= now:
            return GovernedPaperEdgeObservation(now, at[1], True, None, None, None)
        score = self.score(at)
        if score.is_at(now, _DEFINED):
            return GovernedPaperEdgeObservation(
                now,
                at[1],
                False,
                score.value.sign_against(Fraction(3, 10)) < 0,
                score.value.sign_against(Fraction(2, 5)) >= 0,
                score.value.sign_against(Fraction(7, 10)) >= 0,
            )
        # Two questions, each with the instant its answer is known and whether that answer is a disable condition. The score
        # has no value where the calendar or one known component rules it out, whatever else is unknown.
        parts = (self.sharpe(30, at), *self.others(at))
        ruled_out = [item.known_ns for item in parts if item.known_ns is not None and item.category is not _DEFINED]
        if self.completed_days(at) < 30:
            ruled_out.append(now)
        drawdown = (breached, True) if breached is not None else (self.drawdown(at).known_ns, False)
        if ruled_out:
            health = (min(ruled_out), False)
        elif score.category is _DEFINED and score.known_ns is not None:
            health = (score.known_ns, score.value.sign_against(Fraction(3, 10)) < 0)
        else:
            health = (None, False)
        answers = (drawdown, health)
        if all(known is not None and known <= now for known, _ in answers):
            return GovernedPaperEdgeObservation(now, at[1], False, None, None, None)
        shown = [known for known, disables in answers if disables and known is not None]
        settles = min(shown) if shown else _latest(*(known for known, _ in answers))
        return GovernedPaperEdgeObservation(
            now, at[1], False, None, None, None, open=True, settles_ns=settles, hidden_disable=bool(shown)
        )

    def coordinates(self, releases: Iterable[GovernedPaperEdgeRelease]) -> list[_At]:
        """Every coordinate at which anything the score, the drawdown or their knowledge reads can change."""

        found = {*self.path_keys, *self.evaluation_keys, *self.trade_keys}
        instants = set(self.coverage.instants)
        known = [item.known_ns for item in self.path] + [item.path_ns for item in self.path]
        known += [item.known_ns for item in self.trades] + [item[1] for item in self.navs]
        instants.update(item for item in known if item is not None)
        instants.update(item.time_ns + _SIGNAL_WINDOW_NS for item in self.evaluations)
        # a 30-day window leaves an uncovered stretch behind where it starts with the coverage that follows
        instants.update(item + 30 * _DAY_NS for item in self.coverage.funding_starts)
        instants.update(item.at[0] + 30 * _DAY_NS for item in self.trades)
        instants.update(item.release_ns for item in releases)
        found.update((item, 0) for item in instants if self.start_ns <= item < self.horizon_ns)
        return sorted(found)

    def replay_states(self, releases: Sequence[GovernedPaperEdgeRelease]) -> GovernedPaperEdgeStateHistory:
        observations = [self.observation(at) for at in self.coordinates(releases)]
        self.states = replay_governed_paper_edge_states(observations, releases, horizon_ns=self.horizon_ns)
        return self.states

    # -- orders --

    def _latest_orders(self, size: int, at: _At) -> list[_Order]:
        """The latest ``size`` submissions before ``at``; what a decision itself submits comes after its reading."""

        place = bisect.bisect_left if at[1] == _DECISION else bisect.bisect_right
        end = place(self.order_keys, at)
        return self.orders[max(end - size, 0) : end]

    def fill_rate(self, size: int, at: _At) -> tuple[_Fact, Fraction]:
        """The equal-weighted fill rate of the latest ``size`` orders and the highest value any completion of it gives."""

        members, total, unresolved = self._latest_orders(size, at), _ZERO, 0
        for item in members:
            if item.ended is None or item.ended > at or item.known_ns is None or item.known_ns > at[0]:
                unresolved += 1
            else:
                total += item.fraction  # type: ignore[operator]
        highest = (total + unresolved + size - len(members)) / size
        if unresolved or self.coverage.usable_from(at[0]) != at[0]:
            return _Fact(None, _MISSING, len(members)), highest
        if len(members) < size:
            return _Fact(at[0], _INSUFFICIENT, len(members), reason=f"fewer_than_{size}_completed_orders"), highest
        return _Fact(at[0], _DEFINED, size, total / size), highest

    # -- completions --

    def completions(self) -> list[tuple[str, _At]]:
        """The first coordinate at which each covered class has a full and known window."""

        found: list[tuple[str, _At]] = []
        for name, size in _SHARPE_CLASSES:
            for completed in range(size, len(self.days)):
                ends = (self.days[completed], _DAY_BOUNDARY)
                known = self.sharpe(size, ends).known_ns
                if known is None:
                    continue
                at = (known, 0) if known > ends[0] else ends
                if known < self.horizon_ns and self.completed_days(at) == completed:  # still the latest window there
                    found.append((name, at))
                    break
        settled = {item.ended for item in self.orders if item.ended is not None}
        settled.update((item.known_ns, 0) for item in self.orders if item.known_ns is not None)
        settled.update((item, 0) for item in self.coverage.instants)
        places = sorted(at for at in settled if self.start_ns <= at[0] < self.horizon_ns)
        for name, size in _ORDER_CLASSES:
            if len(self.orders) >= size:
                at = next((item for item in places if self.fill_rate(size, item)[0].category is _DEFINED), None)
                if at is not None:
                    found.append((name, at))
        return found

    # -- readings --

    def reading(
        self, trigger: GovernedPaperOwnHistoryTrigger, at: _At, sequence: int | None = None
    ) -> GovernedPaperOwnHistoryReading:
        if self.states is None:  # pragma: no cover - the derivation replays the states first
            raise _fail("states_not_replayed")
        now = at[0]
        status = self.states.at(*at)
        short, long = self.sharpe(30, at), self.sharpe(90, at)
        hits, drawdown, stability = others = self.others(at)
        quarter, score = self.hit_rate(90, at), self.score(at)
        (ten, ten_highest), (twenty, twenty_highest) = self.fill_rate(10, at), self.fill_rate(20, at)
        ceiling = self._score(others, None) if all(item.is_at(now, _DEFINED) for item in others) else None
        checks = (
            _health_check(
                GovernedPaperOwnHistoryCheckName.EDGE_HEALTH_AT_LEAST_0_30, score, ceiling, now, Fraction(3, 10), 0
            ),
            _health_check(
                GovernedPaperOwnHistoryCheckName.EDGE_HEALTH_ABOVE_0_50, score, ceiling, now, Fraction(1, 2), 1
            ),
            _health_check(
                GovernedPaperOwnHistoryCheckName.EDGE_HEALTH_AT_LEAST_0_70, score, ceiling, now, Fraction(7, 10), 0
            ),
            _state_check(status.state, status.open_observations, score, now),
            _decay_check(short, long, now),
            _boost_check(short, long, score, ceiling, now),
            _rate_check(GovernedPaperOwnHistoryCheckName.FILL_RATE_10, "U3", ten, ten_highest, Fraction(1, 2), False),
            _rate_check(
                GovernedPaperOwnHistoryCheckName.FILL_RATE_20, "U4", twenty, twenty_highest, Fraction(7, 10), True
            ),
            _hit_rate_alert_check(hits, quarter, now, complete=now - 90 * _DAY_NS >= self.start_ns),
        )
        return GovernedPaperOwnHistoryReading(
            trigger=trigger,
            decision_sequence=sequence,
            time_ns=now,
            phase=_PHASES[at[1]],
            effective_from_ns=_effective(at),
            state=status.state,
            state_proven=status.open_observations == 0,
            quantities=(
                _quantity("sharpe_30d", short, now),
                _quantity("sharpe_90d", long, now),
                _quantity("hit_rate_30d", _raw_hit_rate(hits), now),
                _quantity("hit_rate_90d", _raw_hit_rate(quarter), now),
                self._drawdown_quantity(drawdown, at),
                _quantity("signal_coefficient_of_variation_30d", _coefficient(stability), now),
                _quantity("edge_health", score, now),
                _quantity("fill_rate_10", ten, now),
                _quantity("fill_rate_20", twenty, now),
            ),
            checks=checks,
        )

    def _drawdown_quantity(self, drawdown: _Fact, at: _At) -> GovernedPaperOwnHistoryQuantity:
        """The exact drawdown, or beside a missing one the lower bound two NAVs verified by now prove (RD-9)."""

        found, now, index = _quantity("drawdown", drawdown, at[0]), at[0], self._index(at)
        point = self.path[index]
        if found.category is _DEFINED or point.equity is None or self._verified(point, now) != now:
            return found
        peak = max((nav for known, nav in self.peaks[index] if known <= now), default=None)
        if peak is None:
            return found
        proven = min(1 - point.equity / peak, _ONE)
        return replace(found, lower=_bounds(proven, proven)[0])


# --- the decided checks --------------------------------------------------------------------------------------------------


_PASS = GovernedPaperOwnHistoryCheckStatus.PASS
_FAIL = GovernedPaperOwnHistoryCheckStatus.FAIL
_OPEN = GovernedPaperOwnHistoryCheckStatus.INSUFFICIENT
_BLOCKED = GovernedPaperOwnHistoryCheckStatus.BLOCKED


def _blocked(fact: _Fact, now_ns: int) -> str:
    return fact.reason if fact.known_at(now_ns) and fact.reason else GOVERNED_PAPER_OWN_HISTORY_NOT_PROVEN


def _health_check(  # noqa: PLR0913 - one comparison and everything it may be decided on
    name: GovernedPaperOwnHistoryCheckName,
    score: _Fact,
    ceiling: _Score | None,
    now_ns: int,
    threshold: Fraction,
    least_sign: int,
) -> GovernedPaperOwnHistoryCheck:
    """The score against ``threshold``: at least it (``least_sign`` 0) or above it (1)."""

    if score.is_at(now_ns, _DEFINED):
        passed = score.value.sign_against(threshold) >= least_sign
        return GovernedPaperOwnHistoryCheck(name, _PASS if passed else _FAIL, (), "edge_health_defined")
    refused = ceiling is not None and ceiling.sign_against(threshold) < least_sign
    if refused and not score.is_at(now_ns, _UNDEFINED):
        return GovernedPaperOwnHistoryCheck(name, _FAIL, (), "refused_under_every_completion_of_sharpe_30d")
    if score.is_at(now_ns, _INSUFFICIENT):
        return GovernedPaperOwnHistoryCheck(name, _OPEN, ("U1",), score.reason)
    return GovernedPaperOwnHistoryCheck(name, _BLOCKED, (), _blocked(score, now_ns))


def _state_check(
    state: GovernedPaperEdgeState, open_observations: int, score: _Fact, now_ns: int
) -> GovernedPaperOwnHistoryCheck:
    name = GovernedPaperOwnHistoryCheckName.EDGE_STATE_ENABLED
    if state in GOVERNED_PAPER_EDGE_REFUSING_STATES:
        return GovernedPaperOwnHistoryCheck(name, _FAIL, (), f"edge_state_{state.value.lower()}")
    if open_observations:
        return GovernedPaperOwnHistoryCheck(name, _BLOCKED, (), "an_earlier_unknown_observation_may_hide_a_disable")
    if state is not GovernedPaperEdgeState.STATE_NOT_ESTABLISHED:
        return GovernedPaperOwnHistoryCheck(name, _PASS, (), f"edge_state_{state.value.lower()}")
    if score.is_at(now_ns, _INSUFFICIENT):
        return GovernedPaperOwnHistoryCheck(name, _OPEN, ("U1",), "edge_state_not_established")
    return GovernedPaperOwnHistoryCheck(name, _BLOCKED, (), "edge_state_not_established")


def _decay_alert(short: _Fact, long: _Fact) -> bool:
    """DECAY_ALERT on two defined ratios, ``Sharpe_30d < 0.5 Sharpe_90d``: squaring with the sign kept is increasing."""

    return short.value.signed_square < long.value.signed_square / 4


def _open_classes(short: _Fact, long: _Fact, now_ns: int) -> tuple[str, ...] | None:
    """The covered classes whose missing own history alone leaves a comparison of both ratios open, or None."""

    pairs = (("U1", short), ("U2", long))
    if not all(item.is_at(now_ns, _DEFINED) or item.is_at(now_ns, _INSUFFICIENT) for _, item in pairs):
        return None
    return tuple(name for name, item in pairs if item.category is _INSUFFICIENT)


def _decay_check(short: _Fact, long: _Fact, now_ns: int) -> GovernedPaperOwnHistoryCheck:
    name = GovernedPaperOwnHistoryCheckName.NO_DECAY_ALERT
    classes = _open_classes(short, long, now_ns)
    if classes is None:
        blocking = next(item for item in (short, long) if not item.known_at(now_ns) or item.category is _UNDEFINED)
        return GovernedPaperOwnHistoryCheck(name, _BLOCKED, (), _blocked(blocking, now_ns))
    if classes:
        return GovernedPaperOwnHistoryCheck(name, _OPEN, classes, long.reason)
    alert = _decay_alert(short, long)
    return GovernedPaperOwnHistoryCheck(
        name, _FAIL if alert else _PASS, (), "decay_alert" if alert else "no_decay_alert"
    )


def _boost_check(
    short: _Fact, long: _Fact, score: _Fact, ceiling: _Score | None, now_ns: int
) -> GovernedPaperOwnHistoryCheck:
    """PRDV4 §1.7 BOOST: proven true (PASS), proven false (FAIL) or open; one false leg decides it."""

    name = GovernedPaperOwnHistoryCheckName.BOOST_CONDITION
    limit = Fraction(4, 5)
    if score.is_at(now_ns, _DEFINED):
        healthy: bool | None = score.value.sign_against(limit) > 0
    else:
        healthy = False if ceiling is not None and ceiling.sign_against(limit) <= 0 else None
    strong = short.value.signed_square > Fraction(9, 4) if short.is_at(now_ns, _DEFINED) else None
    classes = _open_classes(short, long, now_ns)
    steady = None if classes != () else not _decay_alert(short, long)
    if False in (healthy, strong, steady):
        return GovernedPaperOwnHistoryCheck(name, _FAIL, (), "boost_condition_proven_false")
    if healthy and strong and steady:
        return GovernedPaperOwnHistoryCheck(name, _PASS, (), "boost_condition_proven_true")
    if classes and (healthy or score.is_at(now_ns, _INSUFFICIENT)):
        return GovernedPaperOwnHistoryCheck(name, _OPEN, classes, "boost_condition_open")
    return GovernedPaperOwnHistoryCheck(name, _BLOCKED, (), GOVERNED_PAPER_OWN_HISTORY_NOT_PROVEN)


def governed_paper_execution_class(rate: Fraction) -> GovernedPaperExecutionClass:
    """The class of one exact fill rate: exactly 0.90 is DEGRADED, exactly 0.70 and exactly 0.50 are IMPAIRED (D5)."""

    if type(rate) is not Fraction or not 0 <= rate <= 1:
        raise _fail("fill_rate_malformed")
    if rate > Fraction(9, 10):
        return GovernedPaperExecutionClass.OPTIMAL
    if rate > Fraction(7, 10):
        return GovernedPaperExecutionClass.DEGRADED
    return GovernedPaperExecutionClass.IMPAIRED if rate >= Fraction(1, 2) else GovernedPaperExecutionClass.HALTED


def _rate_check(  # noqa: PLR0913 - one comparison and everything it may be decided on
    name: GovernedPaperOwnHistoryCheckName,
    covered_class: str,
    rate: _Fact,
    highest: Fraction,
    limit: Fraction,
    strict: bool,
) -> GovernedPaperOwnHistoryCheck:
    """A fill rate against its limit: at least it, or above it (``strict``). ``highest`` bounds every completion, and proves a
    refusal without the rate and so without its class."""

    refused = highest <= limit if strict else highest < limit
    if rate.category is _DEFINED:
        found = (
            governed_paper_execution_class(rate.value)
            if name is GovernedPaperOwnHistoryCheckName.FILL_RATE_20
            else None
        )
        return GovernedPaperOwnHistoryCheck(name, _FAIL if refused else _PASS, (), "fill_rate_defined", found)
    if refused:
        return GovernedPaperOwnHistoryCheck(name, _FAIL, (), "refused_under_every_completion")
    if rate.category is _INSUFFICIENT:
        return GovernedPaperOwnHistoryCheck(name, _OPEN, (covered_class,), rate.reason)
    return GovernedPaperOwnHistoryCheck(name, _BLOCKED, (), "an_unresolved_or_unproven_order_in_the_window")


def _hit_rate_alert_check(month: _Fact, quarter: _Fact, now_ns: int, *, complete: bool) -> GovernedPaperOwnHistoryCheck:
    """PRDV4 §1.6 HIT_RATE_ALERT, ``HR_30d < HR_90d - 0.10``, only on two complete windows with raw rates (RD-14)."""

    name = GovernedPaperOwnHistoryCheckName.NO_HIT_RATE_ALERT
    if not complete or not all(item.known_at(now_ns) and item.count for item in (month, quarter)):
        return GovernedPaperOwnHistoryCheck(name, _BLOCKED, (), "hit_rate_alert_undefined")
    alert = Fraction(*month.value) < Fraction(*quarter.value) - Fraction(1, 10)
    return GovernedPaperOwnHistoryCheck(name, _FAIL if alert else _PASS, (), "raw_hit_rates_defined")


# --- rendering -----------------------------------------------------------------------------------------------------------


def _raw_hit_rate(fact: _Fact) -> _Fact:
    wins, total = fact.value
    if total == 0:
        return replace(fact, category=_UNDEFINED, value=None, reason="no_closed_trade_in_the_window")
    return replace(fact, value=Fraction(wins, total))


def _coefficient(fact: _Fact) -> _Fact:
    return fact if fact.category is not _DEFINED else replace(fact, value=_Sharpe(1, _Root.of(fact.value)))


def _quantity(name: str, fact: _Fact, now_ns: int) -> GovernedPaperOwnHistoryQuantity:
    if not fact.known_at(now_ns):
        return GovernedPaperOwnHistoryQuantity(
            name, _MISSING, fact.count, None, None, GOVERNED_PAPER_OWN_HISTORY_NOT_PROVEN
        )
    if fact.category is not _DEFINED:
        return GovernedPaperOwnHistoryQuantity(name, fact.category, fact.count, None, None, fact.reason)
    value = fact.value
    lower, upper = _bounds(value, value) if type(value) is Fraction else value.bounds()
    return GovernedPaperOwnHistoryQuantity(name, _DEFINED, fact.count, lower, upper, "")


def _exact_point(item: HistoricalExecutionEquityPoint) -> list[object]:
    """What one equity point shows at its own instant, for a digest; the rationals in hexadecimal, which has no length limit.
    The funding booked by it, and with it the equity and their visibility, are left to the settlements."""

    amounts = (item.position_quantity, item.realized_gross, item.fees, item.unrealized)
    return [
        item.kind.value,
        item.time_ns,
        item.phase,
        *(None if value is None else f"{value.numerator:x}/{value.denominator:x}" for value in amounts),
        item.mark_record_digest,
        item.mark_event_ns,
    ]


def _day_records(
    history: _History, derivation: HistoricalExecutionGovernedPaperDerivation
) -> tuple[GovernedPaperOwnHistoryDay, ...]:
    points: dict[int, list[object]] = {day: [] for day in history.days}
    for item in derivation.equity_path:
        day = item.time_ns // _DAY_NS * _DAY_NS
        if item.time_ns < history.horizon_ns and day in points:
            points[day].append(_exact_point(item))
    records = []
    for day, (nav, known) in zip(history.days, history.navs, strict=True):
        lower, upper = (None, None) if nav is None else _bounds(nav, nav)
        visible = None if nav is None else history.opening_point(day).known_ns
        digest = edge_sha256_text(edge_canonical_json(points[day]))
        records.append(GovernedPaperOwnHistoryDay(day, lower, upper, visible, known, len(points[day]), digest))
    return tuple(records)


def _settlement_records(
    derivation: HistoricalExecutionGovernedPaperDerivation, dataset: HistoricalPitDataset
) -> tuple[GovernedPaperOwnHistorySettlement, ...]:
    """Every settlement of the replay: the exact amount its point adds to the path, held against the engine's own ledger, and
    the publication of the final rate that ledger names."""

    published = {item.record_digest: governed_paper_own_history_visibility(item) for item in dataset.records}
    booked, amounts = _ZERO, []
    for item in derivation.equity_path:
        if item.kind is HistoricalExecutionEquityPointKind.FUNDING_SETTLEMENT:
            amounts.append((item.time_ns, item.funding - booked))
        booked = item.funding
    cashflows = derivation.outcome.funding_cashflows
    if [(item.liability_time_ns, item.cashflow_amount) for item in cashflows] != [
        (at, historical_execution_render_amount(amount)) for at, amount in amounts
    ]:
        raise _fail("settlements_not_of_the_funding_ledger")
    records = []
    for item, (at, amount) in zip(cashflows, amounts, strict=True):
        visible = published.get(item.funding_record_digest)
        if visible is None:
            raise _fail("settlement_without_a_published_final_rate")
        records.append(GovernedPaperOwnHistorySettlement(at, visible, str(amount)))
    return tuple(records)


def _evaluation_records(history: _History, run: HistoricalDecisionRun) -> tuple[GovernedPaperOwnHistoryEvaluation, ...]:
    return tuple(
        GovernedPaperOwnHistoryEvaluation(
            decision_sequence=decision.decision_sequence,
            time_ns=decision.decision_time_ns,
            action=decision.action,
            scalar=None if item.scalar is None else str(item.scalar),
            input_count=decision.used_observation_count,
            first_input_event_ns=item.first_input_ns,
        )
        for decision, item in zip(run.decisions, history.evaluations, strict=True)
    )


def _trade_records(
    history: _History, derivation: HistoricalExecutionGovernedPaperDerivation
) -> tuple[GovernedPaperOwnHistoryTrade, ...]:
    records = []
    for values, item in zip(derivation.trade_exact_values, history.trades, strict=True):
        lower, upper = _bounds(item.net, item.net)
        records.append(
            GovernedPaperOwnHistoryTrade(
                trade_id=values.trade_id,
                opened_at_ns=item.opened_ns,
                closed_at_ns=item.at[0],
                closed_phase=_PHASES[item.at[1]],
                visible_from_ns=item.visible_ns,
                known_from_ns=item.known_ns,
                win=item.net > 0,
                realized_net_lower=lower,
                realized_net_upper=upper,
            )
        )
    return tuple(records)


def _submission_id(genesis_digest: str, exchange: str, item: HistoricalExecutionOrderObservation) -> str:
    """The lineage, the exchange and what the submission itself fixed; nothing of its end, and nothing that names the run."""

    return edge_sha256_text(
        edge_canonical_json(
            {
                "contract_id": GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID,
                "genesis_digest": genesis_digest,
                "exchange": exchange,
                "order_kind": item.order_kind.value,
                "submission_sequence": item.submission_sequence,
                "submitted_at_ns": item.submitted_ns,
                "submitted_phase": item.submitted_phase,
                "requested_quantity": str(item.requested_quantity),
                "authority_digest": item.authority_digest,
                "authority_start_ns": item.authority_start_ns,
            }
        )
    )


def _order_records(
    history: _History, derivation: HistoricalExecutionGovernedPaperDerivation, *, genesis_digest: str, exchange: str
) -> tuple[GovernedPaperOwnHistoryOrder, ...]:
    return tuple(
        GovernedPaperOwnHistoryOrder(
            submission_id=_submission_id(genesis_digest, exchange, item),
            submission_sequence=item.submission_sequence,
            order_kind=item.order_kind.value,
            order_id=item.order_id,
            order_digest=item.order_digest,
            source_digest=item.source_digest,
            authority_digest=item.authority_digest,
            authority_start_ns=item.authority_start_ns,
            authority_end_ns=item.authority_end_ns,
            submitted_at_ns=item.submitted_ns,
            submitted_phase=item.submitted_phase,
            requested_quantity=str(item.requested_quantity),
            ended_at_ns=item.end_ns,
            ended_phase=item.end_phase,
            outcome=None if item.outcome is None else item.outcome.value,
            reason=item.reason,
            filled_quantity=None if item.filled_quantity is None else str(item.filled_quantity),
            fill_fraction=None if order.fraction is None else str(order.fraction),
            known_from_ns=order.known_ns,
        )
        for item, order in zip(derivation.order_observations, history.orders, strict=True)
    )


# --- the derivation ------------------------------------------------------------------------------------------------------


def _authenticated(
    result: object, expected_result_digest: object, outcome: object, dataset: object
) -> tuple[HistoricalExecutionGovernedPaperDerivation, HistoricalDecisionRun]:
    """The ONE engine's own replay of ``outcome``, and the decision run of its result (public verifiers throughout)."""

    if type(outcome) is not HistoricalExecutionGovernedPaperOutcome or outcome.simulated is not True:
        raise _fail("governed_outcome_malformed")
    if outcome.schedule.schema_version != HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION:
        raise _fail("own_history_needs_the_schedule_v12")
    try:
        derivation = simulate_historical_execution_governed_paper_derivation(
            result,  # type: ignore[arg-type]
            expected_result_digest=expected_result_digest,  # type: ignore[arg-type]
            schedule=outcome.schedule,
        )
    except HistoricalExecutionEconomicsError as exc:
        raise _fail("replay_authority_rejected") from exc
    if derivation.outcome != outcome:
        raise _fail("governed_outcome_not_the_authenticated_replay")
    authentic: HistoricalExecutionEconomicsResult = result  # type: ignore[assignment] - re-proven by the engine above
    verification = verify_historical_pit_dataset(dataset)
    if not verification.intact or verification.recomputed_digest != authentic.dataset_digest:
        raise _fail("dataset_not_of_the_replay")
    run = historical_decision_run_from_payload(edge_authority_binding_snapshot(authentic.run_binding))
    if run.run_digest != authentic.run_digest or run.dataset_digest != authentic.dataset_digest:
        raise _fail("replay_run_not_derivable")
    return derivation, run


def _reconciled(derivation: HistoricalExecutionGovernedPaperDerivation) -> None:
    """The observed facts against the ledgers of the same replay: every amount of every valuation, nothing booked between two
    of them, and both quantities and the end of every order. A closed trade is held against its ledger where it is read."""

    outcome = derivation.outcome

    def rendered(*amounts: Fraction | None) -> list[str | None]:
        return [None if value is None else historical_execution_render_amount(value) for value in amounts]

    marks = {"MARK", "MARK_STALE"}  # the points between two valuations of the ledger
    booked = [item for item in derivation.equity_path if item.kind.value not in marks]
    if [
        [item.kind.value, item.time_ns, item.mark_record_digest]
        + rendered(item.position_quantity, item.unrealized, item.realized_gross, item.fees, item.funding, item.equity)
        for item in booked
    ] != [
        [
            item.valuation_kind.value,
            item.time_ns,
            item.mark_record_digest,
            item.position_quantity,
            item.unrealized_pnl,
            item.cumulative_realized_gross_pnl,
            item.cumulative_fees,
            item.cumulative_funding,
            item.equity,
        ]
        for item in outcome.valuations
    ]:
        raise _fail("equity_path_not_of_the_valuation_ledger")
    before: HistoricalExecutionEquityPoint | None = None
    for item in derivation.equity_path:
        if item.kind.value in marks and (
            before is None
            or (item.position_quantity, item.realized_gross, item.fees, item.funding)
            != (before.position_quantity, before.realized_gross, before.fees, before.funding)
        ):
            raise _fail("equity_path_with_an_unaccounted_flow")
        before = item
        if item.equity is None or item.unrealized is None:
            continue
        # the initial equity and the four engine amounts: any other flow would show here
        if item.equity != booked[0].equity + item.realized_gross - item.fees + item.funding + item.unrealized:  # type: ignore[operator]
            raise _fail("equity_path_with_an_unaccounted_flow")
    observed = {}
    for item in derivation.order_observations:
        executed = item.end_ns is not None and not item.without_a_book
        observed[item.order_id] = [
            *rendered(item.requested_quantity, item.filled_quantity or _ZERO),
            item.outcome if executed else HistoricalExecutionFillOutcome.UNFILLED,
            *((item.end_ns, item.reason) if executed else (None, None)),
        ]
    # the ledger also holds what was refused before its submission, REJECTED without an execution: that is no order
    recorded = {
        item.intent_id: [
            item.requested_quantity,
            item.filled_quantity,
            item.outcome,
            *((None, None) if item.execution_time_ns is None else (item.execution_time_ns, item.reason)),
        ]
        for item in outcome.fills
        if item.execution_time_ns is not None or item.outcome is not HistoricalExecutionFillOutcome.REJECTED
    }
    if observed != recorded or len(observed) != len(derivation.order_observations):
        raise _fail("order_observations_not_of_the_fill_ledger")


def derive_governed_paper_own_history(  # noqa: PLR0913 - the replay authority and every input bound to it
    context: GovernedPaperOwnHistoryContext,
    *,
    lineage: GovernedPaperOwnHistoryLineage,
    lifecycle: Sequence[EdgeKillQuarantineDecision],
    result: HistoricalExecutionEconomicsResult,
    expected_result_digest: str,
    outcome: HistoricalExecutionGovernedPaperOutcome,
    dataset: HistoricalPitDataset,
) -> GovernedPaperOwnHistoryEvidence:
    """The own history of ``lineage`` over its replay ``outcome`` (module docstring).

    ``result`` and ``expected_result_digest`` are the replay authority; ``outcome`` is a claim that must be the engine's own
    re-run of them under its own schedule. ``lineage`` comes from the genesis authority the caller verified, and
    ``lifecycle`` holds the EF-8 receipts of that lineage from its genesis on, re-proven here as one chain; without them no
    quarantine release has grounds. Pure; raises ``GovernedPaperOwnHistoryError`` (or the source module's error) for anything
    not authentic.
    """

    derivation, run = _authenticated(result, expected_result_digest, outcome, dataset)
    if (
        run.instrument != lineage.instrument
        or run.evaluation_start_ns != lineage.genesis_start_ns
        or run.executable_binding_digest != lineage.executable_binding_digest
        or run.parameter_assignment_digest != lineage.parameter_assignment_digest
        or run.profile_semantics_digest != lineage.profile_semantics_digest
        or result.economics_policy_digest != lineage.economics_policy_digest
    ):
        raise _fail("replay_of_another_lineage")
    if run.profile_id != PASSIVE_FUNDING_CARRY_V1:
        raise _fail("signal_semantics_of_the_profile_not_selected")
    _reconciled(derivation)
    if derivation.equity_path[0].equity != Fraction(lineage.initial_equity):
        raise _fail("genesis_equity_not_the_lineages")
    horizon = run.evaluation_end_ns
    context = governed_paper_own_history_canonical_context(context, lineage=lineage, horizon_ns=horizon)
    refused_from = governed_paper_own_history_lifecycle_refused_from(lifecycle, lineage=lineage, horizon_ns=horizon)
    coverage = _Coverage(context, dataset, lineage=lineage, run=run, result=result)
    history = _History(derivation, lineage=lineage, run=run, dataset=dataset, coverage=coverage)
    releases = []
    for item in context.releases:
        consumed, refusal = governed_paper_edge_health_release_grounds(
            item, context, lineage=lineage, lifecycle=lifecycle
        )
        releases.append(
            GovernedPaperEdgeRelease(item.release_digest, item.quarantine_entry_ns, item.release_ns, consumed, refusal)
        )
    states = history.replay_states(releases)
    transitions = tuple(
        GovernedPaperOwnHistoryTransition(
            item.time_ns, _PHASES[item.phase], item.previous, item.state, item.cause, item.episode
        )
        for item in states.transitions
    )
    spans: list[GovernedPaperOwnHistoryStateSpan] = []
    for status in states.statuses:
        span = GovernedPaperOwnHistoryStateSpan(
            _effective((status.time_ns, status.phase)), status.state, status.open_observations == 0
        )
        while spans and spans[-1].effective_from_ns == span.effective_from_ns:
            spans.pop()
        if span.effective_from_ns < horizon and (
            not spans or (spans[-1].state, spans[-1].proven) != (span.state, span.proven)
        ):
            spans.append(span)
    decays: list[GovernedPaperOwnHistoryDecaySpan] = []
    for at in history.coordinates(releases):
        decay = GovernedPaperOwnHistoryDecaySpan(_effective(at), history.decay(at).status)
        while decays and decays[-1].effective_from_ns == decay.effective_from_ns:
            decays.pop()
        if decay.effective_from_ns < horizon and (not decays or decays[-1].status is not decay.status):
            decays.append(decay)
    due: dict[int, tuple[_At, GovernedPaperOwnHistoryTrigger]] = {}
    for transition in states.transitions:
        at = (transition.time_ns, transition.phase)
        if _effective(at) < horizon:
            due[_effective(at)] = (at, GovernedPaperOwnHistoryTrigger.EDGE_STATE_TRANSITION)
    for day in history.days:  # a midnight rebalance reads what a decision of that instant reads
        due[day] = ((day, _DECISION), GovernedPaperOwnHistoryTrigger.UTC_MIDNIGHT)
    qualification = context.qualification
    exchange = "" if qualification is None else qualification.exchange
    seed = GovernedPaperOwnHistoryEvidence(
        schema_version=GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA,
        contract_id=GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID,
        genesis_digest=lineage.genesis_digest,
        sleeve_id=lineage.sleeve_id,
        edge_id=lineage.edge_id,
        lifecycle_subject_digest=lineage.lifecycle_subject_digest,
        instrument=lineage.instrument,
        exchange=exchange,
        start_ns=run.evaluation_start_ns,
        horizon_ns=horizon,
        result_digest=expected_result_digest,
        outcome_digest=outcome.outcome_digest,
        schedule_digest=outcome.schedule_digest,
        run_digest=run.run_digest,
        dataset_digest=run.dataset_digest,
        qualification_digest="" if qualification is None else qualification.qualification_digest,
        qualification_admission=coverage.admission,
        revocation_digests=tuple(item.revocation_digest for item in context.revocations),
        capture_digest="" if context.capture is None else context.capture.capture_digest,
        lifecycle_decision_digests=tuple(item.kill_quarantine_decision_digest for item in lifecycle),
        lifecycle_refused_from_ns=refused_from,
        days=_day_records(history, derivation),
        settlements=_settlement_records(derivation, dataset),
        evaluations=_evaluation_records(history, run),
        trades=_trade_records(history, derivation),
        orders=_order_records(history, derivation, genesis_digest=lineage.genesis_digest, exchange=exchange),
        transitions=transitions,
        releases=tuple(
            GovernedPaperOwnHistoryReleaseResult(item.release_id, item.release_ns, item.granted, item.reason)
            for item in states.releases
        ),
        state_spans=tuple(spans),
        decay_spans=tuple(decays),
        completions=tuple(
            GovernedPaperOwnHistoryCompletion(name, at[0], _PHASES[at[1]], _effective(at))
            for name, at in history.completions()
        ),
        rebalances=tuple(history.reading(trigger, at) for _, (at, trigger) in sorted(due.items())),
        readings=tuple(
            history.reading(
                GovernedPaperOwnHistoryTrigger.DECISION, (item.decision_time_ns, _DECISION), item.decision_sequence
            )
            for item in run.decisions
        ),
        evidence_digest="",
        synthetic_source_used=qualification is not None
        and coverage.admission == ""
        and qualification.approval_kind is GovernedPaperOwnHistoryApprovalKind.TEST_ONLY_SYNTHETIC,
    )
    return replace(seed, evidence_digest=governed_paper_own_history_evidence_digest(seed))


def governed_paper_own_history_evidence_to_dict(evidence: GovernedPaperOwnHistoryEvidence) -> dict[str, object]:
    return _serialize(evidence)  # type: ignore[return-value]


def governed_paper_own_history_evidence_digest(evidence: GovernedPaperOwnHistoryEvidence) -> str:
    """Recompute the canonical evidence digest, excluding only ``evidence_digest``."""

    return edge_payload_digest(governed_paper_own_history_evidence_to_dict(evidence), _DIGEST_FIELD)


def verify_governed_paper_own_history(  # noqa: PLR0913 - the replay authority and every input bound to it
    evidence: object,
    context: GovernedPaperOwnHistoryContext,
    *,
    lineage: GovernedPaperOwnHistoryLineage,
    lifecycle: Sequence[EdgeKillQuarantineDecision],
    result: HistoricalExecutionEconomicsResult,
    expected_result_digest: str,
    outcome: HistoricalExecutionGovernedPaperOutcome,
    dataset: HistoricalPitDataset,
) -> EdgeEvidenceVerification:
    """Reconstruct the evidence from its authorities and compare every field, never the claimed digest alone. Total."""

    def verdict(digest: str, reasons: tuple[str, ...], text: str = "") -> EdgeEvidenceVerification:
        return EdgeEvidenceVerification(
            intact=not reasons, reason_codes=reasons, recomputed_digest=digest, canonical_json=text
        )

    if type(evidence) is not GovernedPaperOwnHistoryEvidence:
        return verdict("", (f"{_PREFIX}:evidence_malformed",))
    try:
        rebuilt = derive_governed_paper_own_history(
            context,
            lineage=lineage,
            lifecycle=lifecycle,
            result=result,
            expected_result_digest=expected_result_digest,
            outcome=outcome,
            dataset=dataset,
        )
        claimed = edge_canonical_json(governed_paper_own_history_evidence_to_dict(evidence))
    except EdgeArtifactError as exc:
        return verdict("", (str(exc),))
    except Exception:  # noqa: BLE001 - VERIFY_IS_TOTAL_FAIL_CLOSED_FOR_ANY_OBJECT
        return verdict("", (f"{_PREFIX}:evidence_not_reconstructible",))
    text = edge_canonical_json(governed_paper_own_history_evidence_to_dict(rebuilt))
    reasons = () if claimed == text else (f"{_PREFIX}:evidence_not_the_authenticated_replays",)
    return verdict(rebuilt.evidence_digest, reasons, text)


# --- the knowledge-stable prefix (X1) --------------------------------------------------------------------------------------

_ENGINE_ORDER_IDENTITIES = ("order_id", "order_digest", "source_digest")  # they name the run (submission_id does not)
# What a final rate decides in each record that carries one: nothing of it exists for a day sealed before its publication.
_DAY_AMOUNTS = ("opening_nav_lower", "opening_nav_upper", "opening_nav_visible_from_ns")
_SETTLEMENT_AMOUNTS = ("published_ns", "amount")
_TRADE_AMOUNTS = ("visible_from_ns", "win", "realized_net_lower", "realized_net_upper")


def _known_before(instant: int | None, before_ns: int) -> int | None:
    return instant if instant is not None and instant < before_ns else None


def _visible_before(record: Any, visible_ns: int | None, amounts: tuple[str, ...], before_ns: int) -> Any:
    """``record`` as a day sealed at ``before_ns`` has it: without ``amounts`` while they are not visible before it."""

    return record if _known_before(visible_ns, before_ns) is not None else replace(record, **dict.fromkeys(amounts))


def governed_paper_own_history_prefix_digest(evidence: GovernedPaperOwnHistoryEvidence, *, before_ns: int) -> str:
    """The digest of everything this history proves strictly before ``before_ns`` (a UTC midnight): a longer replay of the
    same lineage has to reproduce it, and so has every history that differs from it only in what is published later. What was
    still ahead then (the amount of a settlement whose final rate was not published, with the opening NAV and the closed
    trade that contain it, a later knowledge, the end of an order, the end of its authority, which a revocation can still
    bring forward) and the identities that name the longer run are left out."""

    if before_ns % _DAY_NS or not evidence.start_ns <= before_ns <= evidence.horizon_ns:
        raise _fail("prefix_instant_invalid")
    days = [
        replace(
            _visible_before(item, item.opening_nav_visible_from_ns, _DAY_AMOUNTS, before_ns),
            known_from_ns=_known_before(item.known_from_ns, before_ns),
        )
        for item in evidence.days
        if item.day_start_ns < before_ns
    ]
    settlements = [
        _visible_before(item, item.published_ns, _SETTLEMENT_AMOUNTS, before_ns)
        for item in evidence.settlements
        if item.liability_ns < before_ns
    ]
    trades = [
        replace(
            _visible_before(item, item.visible_from_ns, _TRADE_AMOUNTS, before_ns),
            trade_id="",
            known_from_ns=_known_before(item.known_from_ns, before_ns),
        )
        for item in evidence.trades
        if item.closed_at_ns < before_ns
    ]
    orders = []
    for item in evidence.orders:
        if item.submitted_at_ns < before_ns:
            kept = replace(
                item,
                authority_end_ns=_known_before(item.authority_end_ns, before_ns),
                **dict.fromkeys(_ENGINE_ORDER_IDENTITIES, ""),
            )
            if item.ended_at_ns is None or item.ended_at_ns >= before_ns:
                kept = replace(
                    kept,
                    ended_at_ns=None,
                    ended_phase=None,
                    outcome=None,
                    reason="",
                    filled_quantity=None,
                    fill_fraction=None,
                )
            orders.append(replace(kept, known_from_ns=_known_before(kept.known_from_ns, before_ns)))
    payload = {
        "genesis_digest": evidence.genesis_digest,
        "lifecycle_refused_from_ns": _known_before(evidence.lifecycle_refused_from_ns, before_ns),
        "days": days,
        "settlements": settlements,
        "evaluations": [item for item in evidence.evaluations if item.time_ns < before_ns],
        "trades": trades,
        "orders": orders,
        "transitions": [item for item in evidence.transitions if item.time_ns < before_ns],
        "releases": [item for item in evidence.releases if item.release_ns < before_ns],
        "state_spans": [item for item in evidence.state_spans if item.effective_from_ns < before_ns],
        "decay_spans": [item for item in evidence.decay_spans if item.effective_from_ns < before_ns],
        "completions": [item for item in evidence.completions if item.time_ns < before_ns],
        "rebalances": [item for item in evidence.rebalances if item.effective_from_ns < before_ns],
        "readings": [item for item in evidence.readings if item.time_ns < before_ns],
    }
    return edge_sha256_text(edge_canonical_json({name: _serialize(value) for name, value in payload.items()}))


__all__ = [
    "GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED",
    "GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID",
    "GOVERNED_PAPER_OWN_HISTORY_DRAWDOWN_LIMIT",
    "GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA",
    "GOVERNED_PAPER_OWN_HISTORY_NOT_PROVEN",
    "GovernedPaperExecutionClass",
    "GovernedPaperOwnHistoryCategory",
    "GovernedPaperOwnHistoryCheck",
    "GovernedPaperOwnHistoryCheckName",
    "GovernedPaperOwnHistoryCheckStatus",
    "GovernedPaperOwnHistoryCompletion",
    "GovernedPaperOwnHistoryDay",
    "GovernedPaperOwnHistoryDecaySpan",
    "GovernedPaperOwnHistoryError",
    "GovernedPaperOwnHistoryEvaluation",
    "GovernedPaperOwnHistoryEvidence",
    "GovernedPaperOwnHistoryOrder",
    "GovernedPaperOwnHistoryQuantity",
    "GovernedPaperOwnHistoryReading",
    "GovernedPaperOwnHistoryReleaseResult",
    "GovernedPaperOwnHistorySettlement",
    "GovernedPaperOwnHistoryStateSpan",
    "GovernedPaperOwnHistoryTrade",
    "GovernedPaperOwnHistoryTransition",
    "GovernedPaperOwnHistoryTrigger",
    "derive_governed_paper_own_history",
    "governed_paper_execution_class",
    "governed_paper_own_history_evidence_digest",
    "governed_paper_own_history_evidence_to_dict",
    "governed_paper_own_history_prefix_digest",
    "verify_governed_paper_own_history",
]
