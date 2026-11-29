"""Governed paper own-history measurement (S1_OWN_HISTORY_CAUSAL_UNIFIED_CONSTRUCTION_V2): one causal authority.

Design authority: ``docs/crypto_core/s1_own_history_measurement_doctrine_adoption_v1.md`` (D1-D7) and
``docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md`` (P-1 to P-6, RD-1 to RD-15, FA-1 to FA-19), read
with PRDV4 §0.3, §1.5, §1.6, §1.7 and §1.21 and the approved companion ``s1_approved_doctrine_adoption_v1.md``
§§3.3-3.5 and §4. Paper-only, deterministic, point-in-time and fail-closed. It creates no order, approves nothing and
grants no production authority. Exact arithmetic (``int`` and ``Fraction``); no float, no ``decimal`` context, no IO,
clock, randomness, network or environment.

One authority. Every reading is derived from ONE schedule v10 re-run of the one economics engine
(``simulate_historical_execution_governed_paper_derivation``), the authenticated decision run and the dataset it was
built from, and never accepted from a caller: no observation count, score, submission flag, state or NAV peak is an
input. The engine records the own-edge valuation path (C-1), every order at its logical simulated-submission boundary
(C-5) and every closed excursion; this module derives the readings from that record.

One causal timeline. Every fact carries a knowledge coordinate ``(time_ns, phase)`` on the engine's unchanged
equal-instant order (FUNDING, PROTECTIVE, DECISION, FILL, UTC_DAY_BOUNDARY, EVALUATION_END; the initial anchor is phase
-1). A reading at ``(t, q)`` reads exactly the facts whose knowledge coordinate is at or before ``(t, q)``: a decision at
``(t, DECISION)`` sees the funding and protective events of ``t`` and its own evaluation, never a fill of ``t`` (FA-3).
A later publication acts only from its own coordinate (FA-2); a time-defined condition (window membership, the 48 hours,
the 14 days, the episode interval) depends on ``t`` alone (RD-2).

Three separated notions of completeness (the FA-4 root cause, ``OWN-HISTORY-FA4-COVERAGE-RESTART``):

* reading-specific completeness: each reading checks only its own window (30/90 completed UTC days, the trailing 30-day
  signal window, the 30/90-day trade windows, the latest 10/20 submitted orders), never a global flag;
* irreversible historical events: the drawdown high-water mark is from genesis, so an interval with no valuation
  (RD-10) makes every later exact drawdown unprovable for good (whole-history, never weakened); only a proven lower bound
  can still prove a breach (RD-9);
* recoverable coverage: qualified source coverage (funding publications for the signal window, order books for a
  conclusive non-fill, E-1) is a set of knowledge-time intervals admitted by the active table. A coverage gap blocks only
  the readings whose window contains it and stops blocking once the window has moved past it, so an interrupted 48-hour
  recovery proof restarts on an independently proven later interval.

Readings, each with a typed status (``GovernedPaperOwnHistoryStatus``: DEFINED, INSUFFICIENT_HISTORY, UNPROVEN or
UNDEFINED; only INSUFFICIENT_HISTORY can ever be covered by incubation):

* Sharpe_30d and Sharpe_90d (D1): the latest 30 or 90 consecutive completed UTC days of the edge's own NAV, ``r_d =
  NAV_end / NAV_start - 1`` at the engine's UTC-day-boundary valuations, exact mean, sample variance (n - 1), sqrt(365);
  zero variance is UNDEFINED; a partial genesis day is never a completed day; a day whose NAV awaits a settlement's
  publication is UNPROVEN until then; exclusive one-edge attribution is required (a one-sleeve, one-instrument
  portfolio with no capital flow);
* the signal (P-1): the exact signed mean of the latest N visible final funding rates of every H2 evaluation (NO_ACTION,
  HOLD and EXIT included) in ``(t - 30 days, t]`` from G (an inception-truncated window only on proven complete funding
  coverage since G), at least two defined scalars, an undefined evaluation in the window UNDEFINED, a non-positive mean
  UNDEFINED, ``CV = s / mean`` and ``S_stability = max(0, 1 - CV / 2)``;
* the hit rate (P-6): closed excursions by closing coordinate in the trailing window, wins strictly positive net, a
  proven count below 10 (zero included) giving ``S_hitrate = 1/2``, an unknown outcome UNPROVEN; HIT_RATE_ALERT only on
  two complete windows wholly after G, both defined, ``HR_30d < HR_90d - 0.10``;
* the drawdown (P-5): ``peak(t) = max NAV(s), G <= s <= t`` over the valuation path, ``DD = 1 - NAV / peak``, 5% Family B
  inclusive; EXACT only on a complete known path since G; otherwise a proven LOWER_BOUND can establish the breach only;
* the fill rates (D4, D5, P-4): the latest 10 and 20 submitted orders by submission coordinate and native sequence, each
  ``filled / requested`` exact, an unresolved member UNPROVEN, fewer than N with none unresolved INSUFFICIENT_HISTORY;
* EHS (D3): ``0.30 S_sharpe + 0.25 S_hitrate + 0.25 S_drawdown + 0.20 S_stability``. Sharpe and CV are irrational, so
  every threshold (0.30, 0.40, 0.50, 0.70, 0.80, Sharpe 1.5, the DECAY_ALERT ratio) is decided by an exact sign
  computation over sums of rational multiples of square roots, never by a rendering (the shared numerical contract);
* DECAY_ALERT (``Sharpe_30d < 0.5 Sharpe_90d``) and BOOST (``Sharpe_30d > 1.5 AND EHS > 0.80 AND no DECAY_ALERT``), each
  ACTIVE/INACTIVE (TRUE/FALSE) only when decided, otherwise UNKNOWN.

The state machine (P-3) is replayed forward over every coordinate at which an input, a window or a deadline changes, one
atomic evaluation per coordinate: STATE_NOT_ESTABLISHED until the first fully defined EHS (never a default ACTIVE or
WARNING), a proven drawdown breach establishing DISABLED, no direct DISABLED -> ACTIVE, recovery to WARNING only after
48 hours of proven continuous EHS >= 0.40 (an unknown interval interrupts it; a fresh interval restarts it), one
episode per genuine DISABLED transition, the second episode in ``(t - 30 days, t]`` entering QUARANTINE, and QUARANTINE
locked at least 14 UTC days and released only on a fresh revalidation with a separate release authorization. The
release artifact (R-2) is constructed and verified here, but the revalidation's knowledge coordinate (R-3) is unproven,
so no release is ever granted. EF-8 stays an independent authority read by the entry gate.

Non-claims. A reading proves only the construction over its inputs: no qualified source (M1, E-1), qualified strategy
scalar provenance (E-2), registry basis (E-3), release provenance (R-2, R-3), venue health (X-H1), production approval,
readiness, profitability or edge. The production coverage table admits no coverage and no release.
"""

from __future__ import annotations

import bisect
import heapq
import math
from collections.abc import Sequence
from dataclasses import dataclass, field, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction

from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    EdgeEvidenceStatus,
    EdgeGateVerdict,
    edge_canonical_json,
    edge_is_hex64,
    edge_payload_digest,
    edge_sha256_text,
)
from crypto_core.validation.historical_decision_run import HistoricalDecisionRun
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionAdmissionSchedule,
    HistoricalExecutionClosedTrade,
    HistoricalExecutionEconomicsError,
    HistoricalExecutionEconomicsResult,
    HistoricalExecutionNavState,
    HistoricalExecutionOwnHistoryRecord,
    HistoricalExecutionSubmission,
    HistoricalExecutionSubmissionTerminal,
    HistoricalExecutionValuationKind,
    historical_execution_risk_rational_text,
    simulate_historical_execution_governed_paper_derivation,
)
from crypto_core.validation.historical_pit_dataset import HistoricalPitDataset
from crypto_core.validation.strategy_executable_profiles import (
    PASSIVE_FUNDING_CARRY_V1,
    get_strategy_executable_profile,
)

GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID = "S1_OWN_HISTORY_CAUSAL_UNIFIED_CONSTRUCTION_V2"
GOVERNED_PAPER_OWN_HISTORY_DECISION_IDS: tuple[str, ...] = (
    "S1_OWN_HISTORY_MEASUREMENT_METHOD_DECISION_V1",
    "S1_OWN_HISTORY_RESIDUAL_METHOD_DECISION_V1",
)
GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA = "governed-paper-own-history-evidence.v1"
GOVERNED_PAPER_OWN_HISTORY_COVERAGE_SCHEMA = "governed-paper-own-history-coverage.v1"
GOVERNED_PAPER_OWN_HISTORY_RELEASE_SCHEMA = "governed-paper-own-history-quarantine-release.v1"
GOVERNED_PAPER_OWN_HISTORY_HUMAN_CHANNEL = "HUMAN_GOVERNANCE"
GOVERNED_PAPER_OWN_HISTORY_TEST_CHANNEL = "TEST_ONLY_SYNTHETIC"
GOVERNED_PAPER_OWN_HISTORY_READINGS: tuple[str, ...] = ("U1", "U2", "U3", "U4")

_PREFIX = "governed_paper_own_history"
_DAY_NS = 86_400 * 10**9
_HOUR_NS = 3_600 * 10**9
# Equal-instant phases (HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES); the initial anchor (-1) precedes every event.
_FIRST, _DECISION, _BOUNDARY = 0, 2, 4
_SHARPE_SHORT_DAYS, _SHARPE_LONG_DAYS = 30, 90  # D1
_ANNUALIZATION_DAYS = 365  # D1: sqrt(365)
_W_SHARPE, _W_HIT, _W_DRAWDOWN, _W_STABILITY = Fraction(3, 10), Fraction(1, 4), Fraction(1, 4), Fraction(1, 5)  # §1.6
_SHARPE_FULL_SCORE = 2  # §1.6: S_sharpe = min(1, max(0, Sharpe_30d / 2))
_HIT_FLOOR, _HIT_SPAN = Fraction(35, 100), Fraction(30, 100)  # §1.6: (HR - 0.35) / 0.30
_HIT_MIN_SAMPLE, _HIT_NEUTRAL = 10, Fraction(1, 2)  # §1.6: fewer than 10 trades -> 0.5
_HIT_ALERT_MARGIN = Fraction(1, 10)  # §1.6: HR_30d < HR_90d - 0.10
_DRAWDOWN_LIMIT = Fraction(1, 20)  # §1.6 Family B maximum drawdown, inclusive (P-5)
_CV_SPAN = 2  # §1.6: S_stability = min(1, max(0, 1 - CV / 2))
_EHS_ACTIVE, _EHS_DISABLE, _EHS_RECOVERY = Fraction(7, 10), Fraction(3, 10), Fraction(2, 5)  # §1.6 and hysteresis
_EHS_VALID_EDGE = Fraction(1, 2)  # §1.21 NT-E04: zero edges with EHS > 0.50
_BOOST_EHS, _BOOST_SHARPE = Fraction(4, 5), Fraction(3, 2)  # §1.7 BOOST
_DECAY_RATIO = Fraction(1, 2)  # §1.6 DECAY_ALERT: Sharpe_30d < 0.5 x Sharpe_90d
_RECOVERY_NS = 48 * _HOUR_NS  # §1.6 hysteresis: 48 hours
_QUARANTINE_NS = 14 * _DAY_NS  # §1.6 QUARANTINE: at least 14 UTC days
_EPISODE_WINDOW_NS = 30 * _DAY_NS  # §1.6 and P-3: (t - 30 UTC days, t]
_SIGNAL_WINDOW_NS = 30 * _DAY_NS  # P-1
_HIT_SHORT_NS, _HIT_LONG_NS = 30 * _DAY_NS, 90 * _DAY_NS  # P-6, RD-1
_FILL_SHORT, _FILL_LONG = 10, 20  # D5: NT-X02 and the §1.5 fill leg
_FILL_FLOOR, _FILL_IMPAIRED, _FILL_OPTIMAL = Fraction(1, 2), Fraction(7, 10), Fraction(9, 10)  # §1.5 and NT-X02
_LOOKBACK_PARAMETER = "final_funding_lookback_count"


class GovernedPaperOwnHistoryError(EdgeArtifactError):
    """Malformed input or a binding defect: an own-history evidence is never represented over it."""


class GovernedPaperOwnHistoryStatus(str, Enum):
    """D6's evidence categories of a reading (PASS and FAIL are the consumers' verdicts on a DEFINED reading)."""

    DEFINED = "DEFINED"
    INSUFFICIENT_HISTORY = "INSUFFICIENT_HISTORY"  # proven insufficient own history: the only excepted category
    UNPROVEN = "UNPROVEN"  # missing or unproven history
    UNDEFINED = "UNDEFINED"  # complete but mathematically undefined


class GovernedPaperOwnHistoryDrawdown(str, Enum):
    EXACT = "EXACT"
    LOWER_BOUND = "LOWER_BOUND"  # a proven lower bound at or above the limit: a breach, never an exact value
    UNPROVEN = "UNPROVEN"


class GovernedPaperOwnHistoryState(str, Enum):
    """The four PRDV4 states and the evidence status before any state is established (never a fifth FSM state)."""

    STATE_NOT_ESTABLISHED = "STATE_NOT_ESTABLISHED"
    ACTIVE = "ACTIVE"
    WARNING = "WARNING"
    DISABLED = "DISABLED"
    QUARANTINE = "QUARANTINE"


class GovernedPaperOwnHistoryTriState(str, Enum):
    """A decided condition (DECAY_ALERT, BOOST, HIT_RATE_ALERT) or UNKNOWN; UNKNOWN is never defaulted."""

    TRUE = "TRUE"
    FALSE = "FALSE"
    UNKNOWN = "UNKNOWN"


class GovernedPaperOwnHistorySource(str, Enum):
    """The sources whose completeness deterministic replay cannot prove (E-1)."""

    FUNDING_PUBLICATIONS = "FUNDING_PUBLICATIONS"  # the signal window's expected H2 evaluations (P-1, RD-13)
    ORDER_BOOK = "ORDER_BOOK"  # a conclusive non-fill of an intent no eligible book reached (RD-12)


class GovernedPaperOwnHistoryReadingKind(str, Enum):
    ENTRY_DECISION = "ENTRY_DECISION"
    REBALANCE = "REBALANCE"  # a §1.7 UTC-midnight rebalance, read at the midnight's DECISION phase


# --- inputs ------------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class GovernedPaperOwnHistoryInterval:
    """One half-open interval ``[start_ns, end_ns)``, nonempty."""

    start_ns: int
    end_ns: int


@dataclass(frozen=True)
class GovernedPaperOwnHistoryCoverage:
    """One qualified-coverage artifact of one source of the lineage (E-1); ``coverage_digest`` covers every other field.

    ``segments`` (ordered, disjoint, non-adjacent) are the intervals over which the source's publications are qualified
    complete. It is knowledge only from ``published_at_ns`` and confers coverage only when the active table admits it.
    """

    schema: str
    genesis_digest: str
    source: GovernedPaperOwnHistorySource
    source_id: str
    channel: str
    published_at_ns: int
    segments: tuple[GovernedPaperOwnHistoryInterval, ...]
    coverage_digest: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryRelease:
    """The R-2 quarantine release authorization: digest-bound, naming the QUARANTINE entry it releases, the subject, the
    revalidation (an EF-7 v2 decision digest) and the release coordinate; ``release_digest`` covers every other field."""

    schema: str
    genesis_digest: str
    edge_id: str
    quarantine_entry_ns: int
    release_ns: int
    revalidation_digest: str
    approver_id: str
    channel: str
    published_at_ns: int
    release_digest: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryContext:
    """The own-history context of one evaluation, known at its horizon: coverage artifacts and release
    authorizations, each in publication order. Never authority on its own."""

    coverages: tuple[GovernedPaperOwnHistoryCoverage, ...]
    releases: tuple[GovernedPaperOwnHistoryRelease, ...]


@dataclass(frozen=True)
class GovernedPaperOwnHistoryTable:
    """Which coverage artifacts and release authorizations may confer authority: ``production`` admits only listed
    HUMAN_GOVERNANCE digests; ``test_only`` admits only TEST_ONLY_SYNTHETIC artifacts. Never across channels."""

    table_id: str
    admitted_channel: str
    admitted_coverage_digests: tuple[str, ...]
    admitted_release_digests: tuple[str, ...]


# No separate human authorization lists any own-history coverage or release for production use.
GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE = GovernedPaperOwnHistoryTable(
    "production", GOVERNED_PAPER_OWN_HISTORY_HUMAN_CHANNEL, (), ()
)
_TABLE = GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE  # tests alone install a test-only table
GOVERNED_PAPER_OWN_HISTORY_EMPTY_CONTEXT = GovernedPaperOwnHistoryContext((), ())


# --- derived artifacts -------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class GovernedPaperOwnHistoryDay:
    """One completed UTC day of the edge's own NAV: exact endpoint NAVs (canonical rational texts, None when beyond the
    representation bound) and each endpoint's knowledge coordinate."""

    day_start_ns: int
    nav_start: str | None
    nav_end: str | None
    start_known_ns: int
    start_known_phase: int
    end_known_ns: int
    end_known_phase: int


@dataclass(frozen=True)
class GovernedPaperOwnHistoryObservation:
    """One submitted order of the population (D4, P-4) with its run-independent identity and resolution."""

    sequence: int
    kind: str
    identity: str
    submitted_ns: int
    submitted_phase: int
    requested: str | None
    terminal: str
    terminal_ns: int | None
    terminal_phase: int | None
    filled: str | None
    window_end_ns: int | None


@dataclass(frozen=True)
class GovernedPaperOwnHistoryTrade:
    """One closed excursion (P-6): closing coordinate, knowledge coordinate and class (WIN, NON_WIN; ZERO is a
    non-win kept distinct for FA-16)."""

    start_ns: int
    close_ns: int
    close_phase: int
    known_ns: int
    known_phase: int
    outcome_class: str


@dataclass(frozen=True)
class GovernedPaperOwnHistorySignal:
    """One H2 evaluation of the decision run (P-1): its action and its exact scalar (None when undefined)."""

    decision_sequence: int
    decision_time_ns: int
    action: str
    defined: bool
    scalar: str | None


@dataclass(frozen=True)
class GovernedPaperOwnHistoryTransition:
    """One state-history event at a coordinate: a state change, an episode start or a quarantine release refusal."""

    time_ns: int
    phase: int
    state: GovernedPaperOwnHistoryState
    episode: bool
    reason: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryCompletion:
    """The first instant one covered reading's window can no longer hold too few own observations (irreversible
    graduation input of the incubation authority); None when it never does inside the horizon."""

    reading_id: str
    completed_ns: int | None


@dataclass(frozen=True)
class GovernedPaperOwnHistoryReading:
    """Every own-history reading at one coordinate (an entry decision, or a UTC-midnight rebalance at its DECISION phase).

    Each status is a ``GovernedPaperOwnHistoryStatus`` value; each decided comparison is True, False or None (not
    decided). The ``*_max_*`` fields are decided only when EHS is undefined solely for insufficient U1 history: the EHS
    under the maximal Sharpe completion (S_sharpe = 1). ``stable_until_*`` (rebalances only) is the first coordinate after
    the reading at which the edge state is not proven unchanged.
    """

    kind: GovernedPaperOwnHistoryReadingKind
    decision_sequence: int | None
    time_ns: int
    phase: int
    target_direction: str
    sharpe_30d_status: str
    sharpe_30d_reason: str
    sharpe_30d_days: int
    sharpe_30d_gt_1_5: bool | None
    sharpe_90d_status: str
    sharpe_90d_reason: str
    decay_alert: GovernedPaperOwnHistoryTriState
    decay_alert_reason: str
    hit_rate_status: str
    hit_rate_reason: str
    hit_rate_trades: int | None
    s_hitrate: str | None
    hit_rate_alert: GovernedPaperOwnHistoryTriState
    hit_rate_alert_reason: str
    drawdown: GovernedPaperOwnHistoryDrawdown
    drawdown_reason: str
    drawdown_value: str | None
    drawdown_breach: bool | None
    stability_status: str
    stability_reason: str
    signal_count: int
    ehs_status: str
    ehs_reason: str
    ehs_ge_0_30: bool | None
    ehs_ge_0_40: bool | None
    ehs_gt_0_50: bool | None
    ehs_ge_0_70: bool | None
    ehs_gt_0_80: bool | None
    ehs_max_le_0_50: bool | None
    ehs_max_lt_0_70: bool | None
    state: GovernedPaperOwnHistoryState
    state_proven: bool
    state_reason: str
    fill_10_status: str
    fill_10_reason: str
    fill_10_value: str | None
    fill_10_lt_0_5: bool | None
    fill_20_status: str
    fill_20_reason: str
    fill_20_value: str | None
    fill_20_class: str
    fill_20_forbids_family_b: bool | None
    boost: GovernedPaperOwnHistoryTriState
    boost_reason: str
    stable_until_ns: int | None
    stable_until_phase: int | None
    reading_digest: str


@dataclass(frozen=True)
class GovernedPaperOwnHistoryEvidence:
    """The own-history evidence of one governed evaluation over ``[G, horizon)``; ``evidence_digest`` covers the rest."""

    schema_version: str
    contract_id: str
    decision_ids: tuple[str, ...]
    genesis_digest: str
    edge_id: str
    instrument: str
    start_ns: int
    horizon_ns: int
    economics_result_digest: str
    governed_outcome_digest: str
    schedule_digest: str
    run_digest: str
    dataset_digest: str
    single_instrument_portfolio: bool
    table_id: str
    coverage_digests: tuple[str, ...]
    release_digests: tuple[str, ...]
    recorded: bool
    days: tuple[GovernedPaperOwnHistoryDay, ...]
    observations: tuple[GovernedPaperOwnHistoryObservation, ...]
    trades: tuple[GovernedPaperOwnHistoryTrade, ...]
    signals: tuple[GovernedPaperOwnHistorySignal, ...]
    nav_path_digest: str
    transitions: tuple[GovernedPaperOwnHistoryTransition, ...]
    readings: tuple[GovernedPaperOwnHistoryReading, ...]
    completions: tuple[GovernedPaperOwnHistoryCompletion, ...]
    evidence_digest: str
    paper_only: bool = True
    execution_authorized: bool = False
    production_source_qualified: bool = False
    strategy_scalar_provenance_qualified: bool = False
    quarantine_release_provenance_proven: bool = False
    venue_health_proven: bool = False
    live_ready: bool = False
    shadow_ready: bool = False
    operational_readiness: bool = False


# --- helpers -----------------------------------------------------------------------------------------------------------


def _reason(code: str) -> str:
    return f"{_PREFIX}:{code}"


def _fail(code: str) -> GovernedPaperOwnHistoryError:
    return GovernedPaperOwnHistoryError(_reason(code))


def _serialize(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        return _payload(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [_serialize(item) for item in value]
    return value


def _payload(artifact: object) -> dict[str, object]:
    return {item.name: _serialize(getattr(artifact, item.name)) for item in fields(artifact)}  # type: ignore[arg-type]


def _is_int(value: object, minimum: int = 0) -> bool:
    return type(value) is int and minimum <= value < 2**63


def _text(value: object) -> bool:
    return type(value) is str and 0 < len(value) <= 256 and value == value.strip()


def _rational(value: Fraction | None) -> str | None:
    return None if value is None else historical_execution_risk_rational_text(value)


def _sign(value: Fraction) -> int:
    return (value > 0) - (value < 0)


Coordinate = tuple[int, int]


# --- exact arithmetic over sums of rational multiples of square roots (the shared numerical contract) ------------------

_Surd = tuple[tuple[Fraction, Fraction], ...]  # sum of c * sqrt(r), r >= 0 rational


def _rational_sqrt(value: Fraction) -> Fraction | None:
    """The exact rational square root of a non-negative rational, or None when it is irrational."""

    numerator, denominator = math.isqrt(value.numerator), math.isqrt(value.denominator)
    if numerator * numerator == value.numerator and denominator * denominator == value.denominator:
        return Fraction(numerator, denominator)
    return None


def _normalize(terms: Sequence[tuple[Fraction, Fraction]]) -> list[tuple[Fraction, Fraction]]:
    """Fold rational roots into one rational term (radicand 1) and equal radicands together; drop zeros."""

    constant = Fraction(0)
    radicals: dict[Fraction, Fraction] = {}
    for coefficient, radicand in terms:
        if radicand < 0:  # pragma: no cover - every radicand built here is non-negative
            raise _fail("surd_radicand_negative")
        if coefficient == 0 or radicand == 0:
            continue
        root = _rational_sqrt(radicand)
        if root is not None:
            constant += coefficient * root
        else:
            radicals[radicand] = radicals.get(radicand, Fraction(0)) + coefficient
    normalized = [(constant, Fraction(1))] if constant else []
    normalized += [(radicals[key], key) for key in sorted(radicals) if radicals[key]]
    return normalized


def _square(terms: Sequence[tuple[Fraction, Fraction]]) -> list[tuple[Fraction, Fraction]]:
    """The terms of ``(sum c_i sqrt(r_i))^2``: each ``c_i^2 r_i`` and each ``2 c_i c_j sqrt(r_i r_j)``."""

    squared: list[tuple[Fraction, Fraction]] = []
    for index, (left, left_radicand) in enumerate(terms):
        squared.append((left * left * left_radicand, Fraction(1)))
        for right, right_radicand in terms[index + 1 :]:
            squared.append((2 * left * right, left_radicand * right_radicand))
    return squared


_MAX_SURD_TERMS = 3  # a rational part and at most two radicals (Sharpe and CV): every reading here respects it


def _surd_sign(terms: Sequence[tuple[Fraction, Fraction]]) -> int:
    """The exact sign of ``sum(c * sqrt(r))`` over at most three normalized terms.

    Split off the first term P and the rest Q; when their signs differ, the larger magnitude decides and it is
    compared on ``P^2 - Q^2``, a sum with fewer irrational radicands. Equality is decided exactly.
    """

    normalized = _normalize(terms)
    if len(normalized) > _MAX_SURD_TERMS:  # pragma: no cover - no reading here builds a fourth term
        raise _fail("surd_too_many_terms")
    if not normalized:
        return 0
    if len(normalized) == 1:
        return _sign(normalized[0][0])
    head, rest = normalized[:1], normalized[1:]
    first, second = _sign(head[0][0]), _surd_sign(rest)
    if second in (0, first):
        return first
    difference = _surd_sign([*_square(head), *((-c, r) for c, r in _square(rest))])
    return first if difference > 0 else second if difference < 0 else 0


def _compare(value: _Surd, threshold: Fraction) -> int:
    """sign(value - threshold), exactly."""

    return _surd_sign([*value, (-threshold, Fraction(1))])


# --- typed reading results (fixed return contracts, blocker CI-CODEQL-665) ----------------------------------------------


_Status = GovernedPaperOwnHistoryStatus


@dataclass(frozen=True)
class _Sharpe:
    status: GovernedPaperOwnHistoryStatus
    reason: str
    days: int
    mean: Fraction | None
    variance: Fraction | None

    def terms(self) -> _Surd:
        """Sharpe = mean x sqrt(365 / variance) (DEFINED only)."""

        return ((self.mean, _ANNUALIZATION_DAYS / self.variance),)  # type: ignore[operator,return-value]


@dataclass(frozen=True)
class _Signal:
    status: GovernedPaperOwnHistoryStatus
    reason: str
    count: int
    mean: Fraction | None
    variance: Fraction | None


@dataclass(frozen=True)
class _Hit:
    status: GovernedPaperOwnHistoryStatus
    reason: str
    trades: int | None
    score: Fraction | None
    rate: Fraction | None


@dataclass(frozen=True)
class _Alert:
    value: GovernedPaperOwnHistoryTriState
    reason: str


@dataclass(frozen=True)
class _Drawdown:
    kind: GovernedPaperOwnHistoryDrawdown
    reason: str
    value: Fraction | None  # exact DD (EXACT) or its proven lower bound (LOWER_BOUND)
    breach: bool | None


@dataclass(frozen=True)
class _Fill:
    status: GovernedPaperOwnHistoryStatus
    reason: str
    completed: int
    value: Fraction | None  # FR_N (DEFINED) or the completed sum (INSUFFICIENT_HISTORY)


@dataclass(frozen=True)
class _Ehs:
    status: GovernedPaperOwnHistoryStatus
    reason: str
    value: _Surd | None  # DEFINED: the exact EHS; INSUFFICIENT_HISTORY: EHS without the Sharpe term (its minimum)
    comparisons: tuple[bool | None, bool | None, bool | None, bool | None, bool | None]
    max_le_half: bool | None
    max_lt_active: bool | None


_UNDECIDED: tuple[None, None, None, None, None] = (None, None, None, None, None)


# --- the causal facts of one re-run ------------------------------------------------------------------------------------


def _knowledge(time_ns: int, phase: int, funding_known_ns: int) -> Coordinate:
    return (time_ns, phase) if funding_known_ns <= time_ns else (funding_known_ns, _FIRST)


@dataclass(frozen=True)
class _Evaluation:
    sequence: int
    time_ns: int
    action: str
    scalar: Fraction | None


class _Facts:  # noqa: PLR0904 - one causal timeline and its readings
    """Every own-history fact of one re-run on one knowledge-time timeline, with the readings at a coordinate."""

    def __init__(  # noqa: PLR0913 - the inputs of one derivation
        self,
        record: HistoricalExecutionOwnHistoryRecord,
        *,
        evaluations: tuple[_Evaluation, ...],
        scalar_semantics: bool,
        single: bool,
        coverages: tuple[GovernedPaperOwnHistoryCoverage, ...],
    ) -> None:
        self.record = record
        self.start = record.start_ns
        self.single = single
        self.scalar_semantics = scalar_semantics
        self.evaluations = evaluations
        self.evaluation_coordinates = [(item.time_ns, _DECISION) for item in evaluations]
        self.coverages = coverages
        # completed UTC days: the engine's UTC-day-boundary valuations, the initial anchor when G is a midnight
        states = record.nav_states
        boundaries = {
            item.time_ns: item for item in states if item.kind is HistoricalExecutionValuationKind.UTC_DAY_BOUNDARY
        }
        initial = states[0] if states and states[0].kind is HistoricalExecutionValuationKind.INITIAL else None
        self.first_day = -(-self.start // _DAY_NS) * _DAY_NS
        days: list[tuple[int, HistoricalExecutionNavState | None, HistoricalExecutionNavState | None]] = []
        day = self.first_day
        while day + _DAY_NS < record.end_ns:
            start_state = initial if day == self.start else boundaries.get(day)
            days.append((day, start_state, boundaries.get(day + _DAY_NS)))
            day += _DAY_NS
        self.days = days
        self.day_ends = [(item[0] + _DAY_NS, _BOUNDARY) for item in days]
        # the valuation path, its running peak and its (monotone) knowledge coordinates
        points = record.nav_points
        self.point_coordinates = [(item.time_ns, item.phase) for item in points]
        self.point_knowledge = [(item.knowledge_ns, item.knowledge_phase) for item in points]
        self.point_navs = [item.nav for item in points]
        running: list[Fraction] = []
        for nav in self.point_navs:
            running.append(nav if not running else max(running[-1], nav))
        self.running_peak = running
        worst: list[Fraction] = []  # the running maximum exact drawdown along the path (complete prefixes only)
        for nav, peak in zip(self.point_navs, running, strict=True):
            drawdown = 1 - nav / peak if peak > 0 else Fraction(1)
            worst.append(drawdown if not worst else max(worst[-1], drawdown))
        self.worst_drawdown = worst
        self.gaps = [(item.start_ns, item.end_ns) for item in record.nav_gaps]
        self.gap_starts = [item[0] for item in self.gaps]
        self.trades = record.closed_trades
        self.trade_coordinates = [(item.close_ns, item.close_phase) for item in record.closed_trades]
        self.submissions = record.submissions
        self.submission_coordinates = [(item.submitted_ns, item.submitted_phase) for item in record.submissions]
        self._sharpe_cache: dict[tuple[int, int], tuple[Fraction, Fraction] | None] = {}

    # -- coverage (E-1): admitted, knowledge-time intervals; reading-specific --

    def covered(self, source: GovernedPaperOwnHistorySource, low: int, high: int, at_ns: int) -> bool:
        """Whether ``[low, high]`` lies inside the union of the admitted coverage of ``source`` known at ``at_ns``."""

        segments = sorted(
            (segment.start_ns, segment.end_ns)
            for item in self.coverages
            if item.source is source and item.published_at_ns <= at_ns
            for segment in item.segments
        )
        reach = low
        for start, end in segments:
            if start > reach:
                break
            reach = max(reach, end)
            if reach > high:
                return True
        return False

    def coverage_known_ns(self, source: GovernedPaperOwnHistorySource, low: int, high: int) -> int | None:
        """The earliest knowledge instant at which ``[low, high]`` is covered, or None."""

        for published in sorted({item.published_at_ns for item in self.coverages if item.source is source}):
            if self.covered(source, low, high, published):
                return published
        return None

    # -- D1: completed UTC days and Sharpe --

    def _day_known(self, index: int, at: Coordinate) -> bool:
        _, start_state, end_state = self.days[index]
        if start_state is None or end_state is None:  # pragma: no cover - the engine values every boundary of the run
            return False
        return (
            _knowledge(start_state.time_ns, start_state.phase, start_state.funding_known_ns) <= at
            and _knowledge(end_state.time_ns, end_state.phase, end_state.funding_known_ns) <= at
        )

    def sharpe(self, window: int, at: Coordinate) -> _Sharpe:
        if not self.single:
            return _Sharpe(_Status.UNPROVEN, "own_edge_exclusive_attribution_unproven", 0, None, None)
        completed = bisect.bisect_right(self.day_ends, at)
        if completed < window:
            if all(self._day_known(index, at) for index in range(completed)):
                return _Sharpe(
                    _Status.INSUFFICIENT_HISTORY, "fewer_completed_utc_days_than_the_window", completed, None, None
                )
            return _Sharpe(_Status.UNPROVEN, "completed_utc_day_not_known_at_the_reading", completed, None, None)
        first = completed - window
        if not all(self._day_known(index, at) for index in range(first, completed)):
            return _Sharpe(_Status.UNPROVEN, "completed_utc_day_not_known_at_the_reading", window, None, None)
        key = (window, completed)
        if key not in self._sharpe_cache:
            returns: list[Fraction] = []
            for index in range(first, completed):
                _, start_state, end_state = self.days[index]
                if start_state.nav <= 0:  # type: ignore[union-attr]
                    returns = []
                    break
                returns.append(end_state.nav / start_state.nav - 1)  # type: ignore[union-attr]
            if not returns:
                self._sharpe_cache[key] = None
            else:
                mean = sum(returns, Fraction(0)) / window
                variance = sum(((item - mean) ** 2 for item in returns), Fraction(0)) / (window - 1)
                self._sharpe_cache[key] = (mean, variance)
        found = self._sharpe_cache[key]
        if found is None:
            return _Sharpe(_Status.UNDEFINED, "valuation_basis_not_positive", window, None, None)
        mean, variance = found
        if variance == 0:
            return _Sharpe(_Status.UNDEFINED, "zero_variance", window, mean, variance)
        return _Sharpe(_Status.DEFINED, "defined", window, mean, variance)

    # -- P-1: the signal --

    def signal(self, at: Coordinate) -> _Signal:
        if not self.scalar_semantics:
            return _Signal(_Status.UNPROVEN, "strategy_scalar_semantics_unproven_e2", 0, None, None)
        time_ns = at[0]
        low = max(self.start, time_ns - _SIGNAL_WINDOW_NS)
        if not self.covered(GovernedPaperOwnHistorySource.FUNDING_PUBLICATIONS, low, time_ns, time_ns):
            return _Signal(_Status.UNPROVEN, "funding_publication_coverage_unproven", 0, None, None)
        end = bisect.bisect_right(self.evaluation_coordinates, at)
        members = [item for item in self.evaluations[:end] if item.time_ns > time_ns - _SIGNAL_WINDOW_NS]
        if any(item.scalar is None for item in members):
            return _Signal(_Status.UNDEFINED, "undefined_scheduled_evaluation_in_the_window", len(members), None, None)
        values = [item.scalar for item in members]
        if len(values) < 2:  # noqa: PLR2004 - P-1: at least two defined scalars
            return _Signal(_Status.UNDEFINED, "fewer_than_two_defined_scalars", len(values), None, None)
        mean = sum(values, Fraction(0)) / len(values)  # type: ignore[arg-type]
        if mean <= 0:
            return _Signal(_Status.UNDEFINED, "non_positive_signed_mean", len(values), mean, None)
        variance = sum(((item - mean) ** 2 for item in values), Fraction(0)) / (len(values) - 1)  # type: ignore[operator]
        return _Signal(_Status.DEFINED, "defined", len(values), mean, variance)

    # -- P-6: the hit rate --

    def _trade_known(self, trade: HistoricalExecutionClosedTrade, at: Coordinate) -> bool:
        return _knowledge(trade.close_ns, trade.close_phase, trade.knowledge_ns) <= at

    def _window_trades(self, at: Coordinate, span: int) -> list[HistoricalExecutionClosedTrade] | None:
        end = bisect.bisect_right(self.trade_coordinates, at)
        members = [item for item in self.trades[:end] if item.close_ns > at[0] - span]
        return None if any(not self._trade_known(item, at) for item in members) else members

    def hit(self, at: Coordinate) -> _Hit:
        members = self._window_trades(at, _HIT_SHORT_NS)
        if members is None:
            return _Hit(_Status.UNPROVEN, "closed_trade_outcome_not_known_at_the_reading", None, None, None)
        wins = sum(1 for item in members if item.realized_net_pnl > 0)
        rate = Fraction(wins, len(members)) if members else None
        if len(members) < _HIT_MIN_SAMPLE:
            return _Hit(_Status.DEFINED, "proven_count_below_10_neutral", len(members), _HIT_NEUTRAL, rate)
        score = min(Fraction(1), max(Fraction(0), (rate - _HIT_FLOOR) / _HIT_SPAN))  # type: ignore[operator]
        return _Hit(_Status.DEFINED, "defined", len(members), score, rate)

    def hit_alert(self, at: Coordinate) -> _Alert:
        if at[0] - _HIT_LONG_NS < self.start:  # RD-14: a complete window lies wholly at or after G
            return _Alert(GovernedPaperOwnHistoryTriState.UNKNOWN, "ninety_day_window_not_wholly_after_genesis")
        short, long = self._window_trades(at, _HIT_SHORT_NS), self._window_trades(at, _HIT_LONG_NS)
        if short is None or long is None:
            return _Alert(GovernedPaperOwnHistoryTriState.UNKNOWN, "closed_trade_outcome_not_known_at_the_reading")
        if not short or not long:
            return _Alert(GovernedPaperOwnHistoryTriState.UNKNOWN, "raw_hit_rate_undefined_no_trade")
        rate_short = Fraction(sum(1 for item in short if item.realized_net_pnl > 0), len(short))
        rate_long = Fraction(sum(1 for item in long if item.realized_net_pnl > 0), len(long))
        if rate_short < rate_long - _HIT_ALERT_MARGIN:
            return _Alert(GovernedPaperOwnHistoryTriState.TRUE, "hr_30d_below_hr_90d_minus_0_10")
        return _Alert(GovernedPaperOwnHistoryTriState.FALSE, "hr_30d_not_below_hr_90d_minus_0_10")

    # -- P-5: the drawdown --

    def in_gap(self, time_ns: int) -> bool:
        index = bisect.bisect_right(self.gap_starts, time_ns) - 1
        return index >= 0 and time_ns < self.gaps[index][1]

    def drawdown(self, at: Coordinate) -> _Drawdown:
        if not self.single:
            return _Drawdown(
                GovernedPaperOwnHistoryDrawdown.UNPROVEN, "own_edge_exclusive_attribution_unproven", None, None
            )
        index = bisect.bisect_right(self.point_coordinates, at) - 1
        if index < 0 or self.in_gap(at[0]):
            return _Drawdown(GovernedPaperOwnHistoryDrawdown.UNPROVEN, "no_fresh_valuation_at_the_reading", None, None)
        if self.point_knowledge[index] > at:  # RD-8: a settlement the NAV holds is not yet published
            return _Drawdown(GovernedPaperOwnHistoryDrawdown.UNPROVEN, "current_valuation_not_yet_known", None, None)
        nav, peak = self.point_navs[index], self.running_peak[index]
        if peak <= 0:
            return _Drawdown(GovernedPaperOwnHistoryDrawdown.UNPROVEN, "peak_not_positive", None, None)
        value = 1 - nav / peak
        complete = not self.gap_starts or self.gap_starts[0] > at[0]
        if complete:
            return _Drawdown(
                GovernedPaperOwnHistoryDrawdown.EXACT,
                "complete_valuation_path_since_genesis",
                value,
                value >= _DRAWDOWN_LIMIT,
            )
        if value >= _DRAWDOWN_LIMIT:  # RD-9: the sampled peak never exceeds the true one
            return _Drawdown(
                GovernedPaperOwnHistoryDrawdown.LOWER_BOUND, "lower_bound_at_or_above_the_limit", value, True
            )
        return _Drawdown(
            GovernedPaperOwnHistoryDrawdown.UNPROVEN, "valuation_path_incomplete_since_genesis", value, None
        )

    def prefix_breach(self, at: Coordinate) -> bool:
        """Whether a known exact drawdown at or above the limit lies in the path before ``at`` (complete paths only)."""

        index = bisect.bisect_left(self.point_coordinates, at) - 1
        return index >= 0 and self.worst_drawdown[index] >= _DRAWDOWN_LIMIT

    # -- D4, D5, P-4: the fill rates --

    def submission_known(self, item: HistoricalExecutionSubmission, at: Coordinate) -> bool:
        if item.terminal is HistoricalExecutionSubmissionTerminal.PENDING or item.terminal_ns is None:
            return False
        if (item.terminal_ns, item.terminal_phase) > at:  # type: ignore[operator]
            return False
        if (
            item.terminal is HistoricalExecutionSubmissionTerminal.UNFILLED_NO_BOOK
        ):  # RD-12: conclusive on coverage only
            return self.covered(
                GovernedPaperOwnHistorySource.ORDER_BOOK,
                item.submitted_ns,
                item.window_end_ns,
                at[0],  # type: ignore[arg-type]
            )
        return True

    def fill(self, window: int, at: Coordinate) -> _Fill:
        members = self.submissions[: bisect.bisect_left(self.submission_coordinates, at)]
        latest = members[-window:]
        if any(not self.submission_known(item, at) for item in latest):
            return _Fill(_Status.UNPROVEN, "unresolved_submitted_order_in_the_window", 0, None)
        total = sum((item.filled / item.requested for item in latest), Fraction(0))  # type: ignore[operator]
        if len(members) < window:
            return _Fill(_Status.INSUFFICIENT_HISTORY, "fewer_submitted_orders_than_the_window", len(members), total)
        return _Fill(_Status.DEFINED, "defined", window, total / window)

    # -- D3: the edge health score --

    def ehs(self, sharpe: _Sharpe, hit: _Hit, drawdown: _Drawdown, signal: _Signal) -> _Ehs:
        parts: list[tuple[Fraction, Fraction]] = []
        undefined: list[tuple[str, GovernedPaperOwnHistoryStatus]] = []
        if hit.status is _Status.DEFINED:
            parts.append((_W_HIT * hit.score, Fraction(1)))  # type: ignore[operator]
        else:
            undefined.append(("s_hitrate", hit.status))
        if drawdown.kind is GovernedPaperOwnHistoryDrawdown.EXACT:
            parts.append((_W_DRAWDOWN * max(Fraction(0), 1 - drawdown.value / _DRAWDOWN_LIMIT), Fraction(1)))  # type: ignore[operator]
        else:
            undefined.append(("s_drawdown", _Status.UNPROVEN))
        if signal.status is _Status.DEFINED:
            mean, variance = signal.mean, signal.variance
            if 4 * mean * mean <= variance:  # type: ignore[operator] - CV = s / mean >= 2
                parts.append((Fraction(0), Fraction(1)))
            else:
                parts += [(_W_STABILITY, Fraction(1)), (-_W_STABILITY / (_CV_SPAN * mean), variance)]  # type: ignore[operator]
        else:
            undefined.append(("s_stability", signal.status))
        rest = tuple(parts)
        if sharpe.status is _Status.DEFINED:
            if sharpe.mean <= 0:  # type: ignore[operator]
                score: _Surd = ((Fraction(0), Fraction(1)),)
            elif _compare(sharpe.terms(), Fraction(_SHARPE_FULL_SCORE)) >= 0:
                score = ((Fraction(1), Fraction(1)),)
            else:
                score = ((sharpe.mean / _SHARPE_FULL_SCORE, _ANNUALIZATION_DAYS / sharpe.variance),)  # type: ignore[operator]
            parts += [(_W_SHARPE * coefficient, radicand) for coefficient, radicand in score]
        else:
            undefined.append(("s_sharpe", sharpe.status))
        if not undefined:
            value = tuple(parts)
            comparisons = (
                _compare(value, _EHS_DISABLE) >= 0,
                _compare(value, _EHS_RECOVERY) >= 0,
                _compare(value, _EHS_VALID_EDGE) > 0,
                _compare(value, _EHS_ACTIVE) >= 0,
                _compare(value, _BOOST_EHS) > 0,
            )
            return _Ehs(_Status.DEFINED, "defined", value, comparisons, None, None)
        names = "_".join(name for name, _ in undefined)
        if undefined == [("s_sharpe", _Status.INSUFFICIENT_HISTORY)]:
            maximum = (*rest, (_W_SHARPE, Fraction(1)))
            return _Ehs(
                _Status.INSUFFICIENT_HISTORY,
                "undefined_only_for_insufficient_u1_history",
                rest,
                _UNDECIDED,
                _compare(maximum, _EHS_VALID_EDGE) <= 0,
                _compare(maximum, _EHS_ACTIVE) < 0,
            )
        # any missing or unproven input makes EHS unproven; otherwise it is complete but mathematically undefined
        status = _Status.UNPROVEN if any(item is _Status.UNPROVEN for _, item in undefined) else _Status.UNDEFINED
        return _Ehs(status, f"undefined_components:{names}", None, _UNDECIDED, None, None)


def _decay(short: _Sharpe, long: _Sharpe) -> _Alert:
    unknown = GovernedPaperOwnHistoryTriState.UNKNOWN
    if short.status is _Status.DEFINED and long.status is _Status.DEFINED:
        terms = (*short.terms(), *((-_DECAY_RATIO * c, r) for c, r in long.terms()))
        if _surd_sign(terms) < 0:
            return _Alert(GovernedPaperOwnHistoryTriState.TRUE, "sharpe_30d_below_half_sharpe_90d")
        return _Alert(GovernedPaperOwnHistoryTriState.FALSE, "sharpe_30d_not_below_half_sharpe_90d")
    statuses = {short.status, long.status}
    if statuses <= {_Status.DEFINED, _Status.INSUFFICIENT_HISTORY}:
        return _Alert(unknown, "undefined_only_for_insufficient_u1_or_u2_history")
    return _Alert(unknown, f"sharpe_undefined:{short.reason}:{long.reason}")


def _boost(short: _Sharpe, ehs: _Ehs, decay: _Alert) -> _Alert:
    """§1.7 BOOST: decided FALSE by any leg proven false; TRUE only when every leg is proven true; else UNKNOWN."""

    sharpe_high = None if short.status is not _Status.DEFINED else _compare(short.terms(), _BOOST_SHARPE) > 0
    ehs_high = ehs.comparisons[4]
    if sharpe_high is False:
        return _Alert(GovernedPaperOwnHistoryTriState.FALSE, "sharpe_30d_not_above_1_5")
    if ehs_high is False:
        return _Alert(GovernedPaperOwnHistoryTriState.FALSE, "ehs_not_above_0_80")
    if decay.value is GovernedPaperOwnHistoryTriState.TRUE:
        return _Alert(GovernedPaperOwnHistoryTriState.FALSE, "decay_alert_active")
    if sharpe_high and ehs_high and decay.value is GovernedPaperOwnHistoryTriState.FALSE:
        return _Alert(GovernedPaperOwnHistoryTriState.TRUE, "sharpe_above_1_5_ehs_above_0_80_no_decay_alert")
    return _Alert(GovernedPaperOwnHistoryTriState.UNKNOWN, "boost_condition_not_decided")


def _fill_class(value: Fraction) -> str:
    """The §1.5 fill-rate leg class of FR_20; at an overlap the more restrictive class (0.70 -> IMPAIRED)."""

    if value > _FILL_OPTIMAL:
        return "OPTIMAL"
    if value > _FILL_IMPAIRED:
        return "DEGRADED"
    if value >= _FILL_FLOOR:
        return "IMPAIRED"
    return "HALTED"


# --- one coordinate's readings -----------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Snapshot:
    """Every reading at one coordinate (the state machine reads it; a reading record renders it)."""

    short: _Sharpe
    long: _Sharpe
    decay: _Alert
    hit: _Hit
    hit_alert: _Alert
    drawdown: _Drawdown
    signal: _Signal
    ehs: _Ehs
    boost: _Alert
    fill_short: _Fill
    fill_long: _Fill


def _snapshot(facts: _Facts, at: Coordinate) -> _Snapshot:
    short, long = facts.sharpe(_SHARPE_SHORT_DAYS, at), facts.sharpe(_SHARPE_LONG_DAYS, at)
    hit, drawdown, signal = facts.hit(at), facts.drawdown(at), facts.signal(at)
    ehs = facts.ehs(short, hit, drawdown, signal)
    decay = _decay(short, long)
    return _Snapshot(
        short=short,
        long=long,
        decay=decay,
        hit=hit,
        hit_alert=facts.hit_alert(at),
        drawdown=drawdown,
        signal=signal,
        ehs=ehs,
        boost=_boost(short, ehs, decay),
        fill_short=facts.fill(_FILL_SHORT, at),
        fill_long=facts.fill(_FILL_LONG, at),
    )


# --- the state machine (P-3), replayed forward over every change coordinate --------------------------------------------


@dataclass(frozen=True)
class _StateAt:
    state: GovernedPaperOwnHistoryState
    proven: bool
    reason: str


@dataclass
class _Replay:
    """The mutable state of one forward replay: the state, its episodes, the quarantine entry, the current recovery
    interval's start and whether the establishment prefix holds an unresolved disable condition (for good)."""

    state: GovernedPaperOwnHistoryState = GovernedPaperOwnHistoryState.STATE_NOT_ESTABLISHED
    episodes: list[int] = field(default_factory=list)
    entry: int | None = None
    recovery: int | None = None
    unresolved: bool = False


class _StateMachine:
    """The forward replay of the PRDV4 edge state machine (P-3) over the coordinates of one horizon."""

    def __init__(  # noqa: PLR0913 - the replay's inputs
        self,
        facts: _Facts,
        *,
        horizon_ns: int,
        releases: tuple[GovernedPaperOwnHistoryRelease, ...],
        genesis_digest: str,
        edge_id: str,
        consumed: frozenset[str],
    ) -> None:
        self.facts = facts
        self.horizon = horizon_ns
        self.releases = releases
        self.genesis_digest = genesis_digest
        self.edge_id = edge_id
        self.consumed = consumed
        self.transitions: list[GovernedPaperOwnHistoryTransition] = []
        self.timeline: list[tuple[Coordinate, _StateAt]] = []  # every evaluated coordinate, in order
        self.timeline_coordinates: list[Coordinate] = []
        self.snapshots: dict[Coordinate, _Snapshot] = {}

    def _coordinates(self, extra: Sequence[Coordinate]) -> list[Coordinate]:
        facts, horizon = self.facts, self.horizon
        found: set[Coordinate] = set(extra)
        found.update(facts.point_coordinates)
        found.update(facts.point_knowledge)
        for start, end in facts.gaps:
            found.update(((start, _FIRST), (end, _FIRST)))
        found.update(facts.day_ends)
        for item in facts.days:
            found.update(((item[0], _BOUNDARY),))
        for item in facts.evaluations:
            found.update(((item.time_ns, _DECISION), (item.time_ns + _SIGNAL_WINDOW_NS, _FIRST)))
        for trade in facts.trades:
            found.update(
                (
                    (trade.close_ns, trade.close_phase),
                    _knowledge(trade.close_ns, trade.close_phase, trade.knowledge_ns),
                    (trade.close_ns + _HIT_SHORT_NS, _FIRST),
                )
            )
        for coverage in facts.coverages:
            found.add((coverage.published_at_ns, _FIRST))
            for segment in coverage.segments:
                found.update(((segment.start_ns, _FIRST), (segment.end_ns, _FIRST)))
                if coverage.source is GovernedPaperOwnHistorySource.FUNDING_PUBLICATIONS:
                    # a window expiration boundary: a coverage gap leaves the 30-day signal window here (FA-4 restart)
                    found.update(
                        ((segment.start_ns + _SIGNAL_WINDOW_NS, _FIRST), (segment.end_ns + _SIGNAL_WINDOW_NS, _FIRST))
                    )
        return sorted(item for item in found if facts.start <= item[0] < horizon)

    def run(self, extra: Sequence[Coordinate]) -> None:
        """Replay every change coordinate in order, one atomic evaluation each (RD-2); a deadline the replay reaches
        (the 48 hours of a recovery, the 14 days of a quarantine) joins the coordinates when it arises."""

        queue = self._coordinates(extra)
        heapq.heapify(queue)
        seen: set[Coordinate] = set()
        replay = _Replay()
        while queue:
            at = heapq.heappop(queue)
            if at in seen or at[0] >= self.horizon:
                continue
            seen.add(at)
            snap = _snapshot(self.facts, at)
            self.snapshots[at] = snap
            reason = self._step(replay, at, snap, queue)
            self.timeline.append((at, self._state_at(replay.state, snap, reason, replay.unresolved)))
        self.timeline_coordinates = [item[0] for item in self.timeline]

    def _transition(self, at: Coordinate, state: GovernedPaperOwnHistoryState, episode: bool, why: str) -> None:
        self.transitions.append(GovernedPaperOwnHistoryTransition(at[0], at[1], state, episode, why))

    def _enter_disabled(self, replay: _Replay, at: Coordinate, cause: str, queue: list[Coordinate]) -> None:
        """One genuine DISABLED transition: a new episode; the second inside ``(t - 30 UTC days, t]`` is QUARANTINE."""

        time_ns = at[0]
        recent = any(item > time_ns - _EPISODE_WINDOW_NS for item in replay.episodes)  # RD-4: t - 30 days is outside
        replay.episodes.append(time_ns)
        replay.recovery = None
        if recent:  # FA-5
            replay.state, replay.entry = GovernedPaperOwnHistoryState.QUARANTINE, time_ns
            heapq.heappush(queue, (time_ns + _QUARANTINE_NS, _FIRST))
            self._transition(at, replay.state, True, f"second_episode_in_30_days:{cause}")
        else:
            replay.state = GovernedPaperOwnHistoryState.DISABLED
            self._transition(at, replay.state, True, cause)

    def _step(self, replay: _Replay, at: Coordinate, snap: _Snapshot, queue: list[Coordinate]) -> str:  # noqa: C901, PLR0912 - one transition table
        ehs = snap.ehs
        breach = snap.drawdown.breach is True
        defined = ehs.status is _Status.DEFINED
        ordinary = GovernedPaperOwnHistoryState.ACTIVE if ehs.comparisons[3] else GovernedPaperOwnHistoryState.WARNING
        state = replay.state
        if state is GovernedPaperOwnHistoryState.STATE_NOT_ESTABLISHED:
            if breach:  # P-3: a proven Family B breach establishes DISABLED even with another component undefined
                self._enter_disabled(replay, at, "proven_drawdown_breach_establishes_disabled", queue)
            elif defined and not replay.unresolved:
                if self.facts.prefix_breach(at):  # the earlier lifecycle proof holds a disable condition never acted on
                    replay.unresolved = True
                    return "prefix_holds_an_unresolved_disable_condition"
                if ehs.comparisons[0] is False:
                    self._enter_disabled(replay, at, "first_defined_ehs_below_0_30", queue)
                else:
                    replay.state = ordinary
                    self._transition(at, ordinary, False, "first_fully_defined_ehs")
        elif state in (GovernedPaperOwnHistoryState.ACTIVE, GovernedPaperOwnHistoryState.WARNING):
            if breach:
                self._enter_disabled(replay, at, "proven_drawdown_breach", queue)
            elif defined and ehs.comparisons[0] is False:
                self._enter_disabled(replay, at, "ehs_below_0_30", queue)
            elif defined and ordinary is not state:
                replay.state = ordinary
                self._transition(at, ordinary, False, "ehs_threshold")
        elif state is GovernedPaperOwnHistoryState.DISABLED:
            if defined and ehs.comparisons[1] and not breach:  # EHS >= 0.40 on a complete, known valuation path
                if replay.recovery is None:
                    replay.recovery = at[0]
                    heapq.heappush(queue, (at[0] + _RECOVERY_NS, _FIRST))
                if at[0] - replay.recovery >= _RECOVERY_NS:  # RD-4: exactly 48 hours suffices; WARNING first (RD-3)
                    replay.state, replay.recovery = GovernedPaperOwnHistoryState.WARNING, None
                    self._transition(at, replay.state, False, "recovery_after_48h_of_proven_continuous_ehs_ge_0_40")
            else:  # FA-4: an unknown interval, EHS below 0.40 or a breach interrupts the proof; a later one restarts it
                replay.recovery = None
        else:  # QUARANTINE: expiry alone never releases (FA-6)
            return self._release_refusal(replay.entry, at[0])  # type: ignore[arg-type]
        return ""

    def _state_at(
        self, state: GovernedPaperOwnHistoryState, snap: _Snapshot, reason: str, unresolved: bool
    ) -> _StateAt:
        if state in (GovernedPaperOwnHistoryState.DISABLED, GovernedPaperOwnHistoryState.QUARANTINE):
            return _StateAt(state, True, reason or f"{state.value.lower()}_by_its_proven_transition")
        if state is GovernedPaperOwnHistoryState.STATE_NOT_ESTABLISHED:
            if unresolved:
                return _StateAt(state, False, "prefix_holds_an_unresolved_disable_condition")
            return _StateAt(state, False, f"state_not_established:{snap.ehs.reason}")
        if snap.ehs.status is _Status.DEFINED:
            return _StateAt(state, True, "established_state_with_a_defined_ehs")
        return _StateAt(state, False, f"established_state_unproven_ehs_undefined:{snap.ehs.reason}")

    def _release_refusal(self, entry: int, time_ns: int) -> str:
        """Why no release of the QUARANTINE entered at ``entry`` holds at ``time_ns`` (R-2 semantics; R-3 decides last).

        Expiry alone never releases (FA-6); every release stays refused because the revalidation's knowledge coordinate
        is unproven (R-3), so this is never empty.
        """

        table = governed_paper_own_history_active_table()
        reasons: list[str] = []
        for item in self.releases:
            if item.published_at_ns > time_ns or item.release_ns > time_ns:
                continue
            if item.genesis_digest != self.genesis_digest or item.edge_id != self.edge_id:
                reasons.append("release_of_another_subject")
            elif item.quarantine_entry_ns != entry:
                reasons.append("release_of_another_quarantine")
            elif item.release_ns < entry + _QUARANTINE_NS:
                reasons.append("release_before_the_14_day_minimum")
            elif item.published_at_ns > item.release_ns:  # pragma: no cover - excluded above at its own coordinate
                reasons.append("release_authority_known_after_the_release")
            elif item.revalidation_digest in self.consumed:
                reasons.append("revalidation_previously_consumed")
            elif not _admits(table, item.channel, item.release_digest, table.admitted_release_digests):
                reasons.append("release_authority_not_admitted")
            else:
                reasons.append("r3_revalidation_knowledge_coordinate_unproven")
        if not reasons:
            return "quarantine_locked_no_fresh_revalidation_and_release_authority"
        return f"quarantine_release_refused:{reasons[-1]}"

    def state_at(self, at: Coordinate) -> _StateAt:
        index = bisect.bisect_right(self.timeline_coordinates, at) - 1
        if index < 0:
            return _StateAt(
                GovernedPaperOwnHistoryState.STATE_NOT_ESTABLISHED, False, "state_not_established:no_reading"
            )
        return self.timeline[index][1]

    def stable_until(self, at: Coordinate) -> Coordinate | None:
        """The first evaluated coordinate after ``at`` at which the state changes or is not proven (None: none inside
        the horizon); ``at`` itself when the state is not proven there."""

        if not self.state_at(at).proven:
            return at
        transitions = {(item.time_ns, item.phase) for item in self.transitions}
        for coordinate, found in self.timeline:
            if coordinate <= at:
                continue
            if coordinate in transitions or not found.proven:
                return coordinate
        return None


# --- table admission and canonical inputs --------------------------------------------------------------------------------


def _admits(table: GovernedPaperOwnHistoryTable, channel: str, digest: str, listed: tuple[str, ...]) -> bool:
    if channel != table.admitted_channel:
        return False
    return table.table_id == "test_only" or digest in listed


def _canonical_table(table: object) -> GovernedPaperOwnHistoryTable:
    if type(table) is not GovernedPaperOwnHistoryTable:
        raise _fail("table_malformed")
    if table.table_id == "production":
        if table.admitted_channel != GOVERNED_PAPER_OWN_HISTORY_HUMAN_CHANNEL:
            raise _fail("table_malformed:production_channel")
    elif table.table_id == "test_only":
        if (
            table.admitted_channel != GOVERNED_PAPER_OWN_HISTORY_TEST_CHANNEL
            or table.admitted_coverage_digests
            or table.admitted_release_digests
        ):
            raise _fail("table_malformed:test_only_lists_nothing")
    else:
        raise _fail("table_malformed:table_id")
    return table


def governed_paper_own_history_active_table() -> GovernedPaperOwnHistoryTable:
    """The active admission table (production unless a test installed its test-only table)."""

    return _canonical_table(_TABLE)


def governed_paper_own_history_coverage_digest(coverage: GovernedPaperOwnHistoryCoverage) -> str:
    return edge_payload_digest(_payload(coverage), "coverage_digest")


def governed_paper_own_history_release_digest(release: GovernedPaperOwnHistoryRelease) -> str:
    return edge_payload_digest(_payload(release), "release_digest")


def _canonical_segments(segments: object) -> None:
    if type(segments) is not tuple or not segments:
        raise _fail("coverage_malformed:segments")
    previous: int | None = None
    for item in segments:
        if type(item) is not GovernedPaperOwnHistoryInterval or not _is_int(item.start_ns) or not _is_int(item.end_ns):
            raise _fail("coverage_malformed:segment")
        if item.end_ns <= item.start_ns or (previous is not None and item.start_ns <= previous):
            raise _fail("coverage_malformed:segments_not_ordered_disjoint")
        previous = item.end_ns


def canonical_governed_paper_own_history_context(
    context: object, *, genesis_digest: str, horizon_ns: int
) -> GovernedPaperOwnHistoryContext:
    """Validate one own-history context exactly: digests recompute, every artifact of this genesis, in publication order
    and published at or before the horizon. A malformed or foreign artifact raises."""

    if type(context) is not GovernedPaperOwnHistoryContext:
        raise _fail("context_malformed")
    if type(context.coverages) is not tuple or type(context.releases) is not tuple:
        raise _fail("context_malformed")
    previous = -1
    for item in context.coverages:
        if (
            type(item) is not GovernedPaperOwnHistoryCoverage
            or item.schema != GOVERNED_PAPER_OWN_HISTORY_COVERAGE_SCHEMA
        ):
            raise _fail("coverage_malformed")
        if (
            type(item.source) is not GovernedPaperOwnHistorySource
            or not _text(item.source_id)
            or not _text(item.channel)
        ):
            raise _fail("coverage_malformed:fields")
        if not _is_int(item.published_at_ns):
            raise _fail("coverage_malformed:published_at_ns")
        _canonical_segments(item.segments)
        if governed_paper_own_history_coverage_digest(item) != item.coverage_digest:
            raise _fail("coverage_digest_mismatch")
        if item.genesis_digest != genesis_digest:
            raise _fail("coverage_of_another_genesis")
        if item.published_at_ns < previous:
            raise _fail("coverages_not_in_publication_order")
        if item.published_at_ns > horizon_ns:
            raise _fail("coverage_published_after_the_horizon")
        previous = item.published_at_ns
    previous = -1
    for item in context.releases:
        if type(item) is not GovernedPaperOwnHistoryRelease or item.schema != GOVERNED_PAPER_OWN_HISTORY_RELEASE_SCHEMA:
            raise _fail("release_malformed")
        if not all(_is_int(value) for value in (item.quarantine_entry_ns, item.release_ns, item.published_at_ns)):
            raise _fail("release_malformed:instants")
        if not edge_is_hex64(item.revalidation_digest) or not _text(item.approver_id) or not _text(item.channel):
            raise _fail("release_malformed:fields")
        if governed_paper_own_history_release_digest(item) != item.release_digest:
            raise _fail("release_digest_mismatch")
        if item.published_at_ns < previous:
            raise _fail("releases_not_in_publication_order")
        if item.published_at_ns > horizon_ns:
            raise _fail("release_published_after_the_horizon")
        previous = item.published_at_ns
    return context


# --- the derivation ----------------------------------------------------------------------------------------------------


def _evaluations(run: HistoricalDecisionRun, dataset: HistoricalPitDataset, lookback: int) -> tuple[_Evaluation, ...]:
    """Every H2 evaluation with its exact scalar reconstructed from verified inputs (P-1): the mean of the N input
    records' final funding rates, each a final record of the run's series visible at the evaluation; None when fewer
    than N were visible. The rendered ``feature_mean`` never decides anything."""

    profile = get_strategy_executable_profile(run.profile_id)
    value_name = profile.required_value_names[0]
    records = {item.record_digest: item for item in dataset.records}
    found: list[_Evaluation] = []
    for decision in run.decisions:
        scalar: Fraction | None = None
        if decision.used_observation_count == lookback and len(decision.input_record_digests) == lookback:
            values: list[Fraction] = []
            for digest in decision.input_record_digests:
                record = records.get(digest)
                if (
                    record is None
                    or record.series_id != run.funding_series_id
                    or record.instrument != run.instrument
                    or record.finalized_at_ns is None
                    or max(record.available_at_ns, record.finalized_at_ns) > decision.decision_time_ns
                ):
                    raise _fail("signal_input_not_a_verified_visible_final_funding_record")
                values.append(Fraction(next(item.value for item in record.values if item.name == value_name)))
            scalar = sum(values, Fraction(0)) / lookback
        found.append(_Evaluation(decision.decision_sequence, decision.decision_time_ns, decision.action, scalar))
    return tuple(found)


def _lookback(run: HistoricalDecisionRun) -> int | None:
    for item in run.parameter_assignment:
        if item.parameter_id == _LOOKBACK_PARAMETER:
            value = Fraction(item.value)
            return int(value) if value.denominator == 1 and value > 0 else None
    return None


def _reading(  # noqa: PLR0913 - one reading's facts
    kind: GovernedPaperOwnHistoryReadingKind,
    decision_sequence: int | None,
    at: Coordinate,
    direction: str,
    snap: _Snapshot,
    state: _StateAt,
    stable: Coordinate | None,
) -> GovernedPaperOwnHistoryReading:
    short, ehs, drawdown = snap.short, snap.ehs, snap.drawdown
    fill_short, fill_long = snap.fill_short, snap.fill_long
    lt_half: bool | None = None
    if fill_short.status is _Status.DEFINED:
        lt_half = fill_short.value < _FILL_FLOOR  # type: ignore[operator]
    elif (
        fill_short.status is _Status.INSUFFICIENT_HISTORY
        and (
            fill_short.value + (_FILL_SHORT - fill_short.completed)  # type: ignore[operator]
        )
        / _FILL_SHORT
        < _FILL_FLOOR
    ):
        lt_half = True  # it fails under every completion of its missing history
    fill_class, forbids = "", None
    if fill_long.status is _Status.DEFINED:
        fill_class = _fill_class(fill_long.value)  # type: ignore[arg-type]
        forbids = fill_long.value <= _FILL_IMPAIRED  # type: ignore[operator]
    elif (
        fill_long.status is _Status.INSUFFICIENT_HISTORY
        and (
            fill_long.value + (_FILL_LONG - fill_long.completed)  # type: ignore[operator]
        )
        / _FILL_LONG
        <= _FILL_IMPAIRED
    ):
        forbids = True  # it fails under every completion of its missing history
    seed = GovernedPaperOwnHistoryReading(
        kind=kind,
        decision_sequence=decision_sequence,
        time_ns=at[0],
        phase=at[1],
        target_direction=direction,
        sharpe_30d_status=short.status.value,
        sharpe_30d_reason=short.reason,
        sharpe_30d_days=short.days,
        sharpe_30d_gt_1_5=None if short.status is not _Status.DEFINED else _compare(short.terms(), _BOOST_SHARPE) > 0,
        sharpe_90d_status=snap.long.status.value,
        sharpe_90d_reason=snap.long.reason,
        decay_alert=snap.decay.value,
        decay_alert_reason=snap.decay.reason,
        hit_rate_status=snap.hit.status.value,
        hit_rate_reason=snap.hit.reason,
        hit_rate_trades=snap.hit.trades,
        s_hitrate=_rational(snap.hit.score),
        hit_rate_alert=snap.hit_alert.value,
        hit_rate_alert_reason=snap.hit_alert.reason,
        drawdown=drawdown.kind,
        drawdown_reason=drawdown.reason,
        drawdown_value=_rational(drawdown.value),
        drawdown_breach=drawdown.breach,
        stability_status=snap.signal.status.value,
        stability_reason=snap.signal.reason,
        signal_count=snap.signal.count,
        ehs_status=ehs.status.value,
        ehs_reason=ehs.reason,
        ehs_ge_0_30=ehs.comparisons[0],
        ehs_ge_0_40=ehs.comparisons[1],
        ehs_gt_0_50=ehs.comparisons[2],
        ehs_ge_0_70=ehs.comparisons[3],
        ehs_gt_0_80=ehs.comparisons[4],
        ehs_max_le_0_50=ehs.max_le_half,
        ehs_max_lt_0_70=ehs.max_lt_active,
        state=state.state,
        state_proven=state.proven,
        state_reason=state.reason,
        fill_10_status=fill_short.status.value,
        fill_10_reason=fill_short.reason,
        fill_10_value=_rational(fill_short.value),
        fill_10_lt_0_5=lt_half,
        fill_20_status=fill_long.status.value,
        fill_20_reason=fill_long.reason,
        fill_20_value=_rational(fill_long.value),
        fill_20_class=fill_class,
        fill_20_forbids_family_b=forbids,
        boost=snap.boost.value,
        boost_reason=snap.boost.reason,
        stable_until_ns=None if stable is None else stable[0],
        stable_until_phase=None if stable is None else stable[1],
        reading_digest="",
    )
    return replace(seed, reading_digest=edge_payload_digest(_payload(seed), "reading_digest"))


def governed_paper_own_history_reading_digest(reading: GovernedPaperOwnHistoryReading) -> str:
    return edge_payload_digest(_payload(reading), "reading_digest")


def _completions(facts: _Facts, horizon_ns: int) -> tuple[GovernedPaperOwnHistoryCompletion, ...]:
    """U1/U2: the instant the 30th/90th completed UTC day completes; U3/U4: the instant of the 10th/20th submission.
    From then on the window can never again hold too few own observations, so its coverage has ended for good."""

    def day(count: int) -> int | None:
        instant = facts.first_day + count * _DAY_NS
        return instant if instant < horizon_ns else None

    def order(count: int) -> int | None:
        return facts.submissions[count - 1].submitted_ns if len(facts.submissions) >= count else None

    return (
        GovernedPaperOwnHistoryCompletion("U1", day(_SHARPE_SHORT_DAYS)),
        GovernedPaperOwnHistoryCompletion("U2", day(_SHARPE_LONG_DAYS)),
        GovernedPaperOwnHistoryCompletion("U3", order(_FILL_SHORT)),
        GovernedPaperOwnHistoryCompletion("U4", order(_FILL_LONG)),
    )


def _path_digest(record: HistoricalExecutionOwnHistoryRecord) -> str:
    return edge_sha256_text(
        edge_canonical_json(
            {
                "points": [
                    [item.time_ns, item.phase, _rational(item.nav), item.knowledge_ns, item.knowledge_phase]
                    for item in record.nav_points
                ],
                "gaps": [[item.start_ns, item.end_ns] for item in record.nav_gaps],
            }
        )
    )


def _days(facts: _Facts) -> tuple[GovernedPaperOwnHistoryDay, ...]:
    rows: list[GovernedPaperOwnHistoryDay] = []
    for day, start_state, end_state in facts.days:
        if start_state is None or end_state is None:  # pragma: no cover - the engine values every boundary of the run
            continue
        start_known = _knowledge(start_state.time_ns, start_state.phase, start_state.funding_known_ns)
        end_known = _knowledge(end_state.time_ns, end_state.phase, end_state.funding_known_ns)
        rows.append(
            GovernedPaperOwnHistoryDay(
                day, _rational(start_state.nav), _rational(end_state.nav), *start_known, *end_known
            )
        )
    return tuple(rows)


def _observations(facts: _Facts) -> tuple[GovernedPaperOwnHistoryObservation, ...]:
    return tuple(
        GovernedPaperOwnHistoryObservation(
            sequence=item.sequence,
            kind=item.kind.value,
            identity=item.identity,
            submitted_ns=item.submitted_ns,
            submitted_phase=item.submitted_phase,
            requested=_rational(item.requested),
            terminal=item.terminal.value,
            terminal_ns=item.terminal_ns,
            terminal_phase=item.terminal_phase,
            filled=_rational(item.filled),
            window_end_ns=item.window_end_ns,
        )
        for item in facts.submissions
    )


def _trades(facts: _Facts) -> tuple[GovernedPaperOwnHistoryTrade, ...]:
    rows: list[GovernedPaperOwnHistoryTrade] = []
    for item in facts.trades:
        known = _knowledge(item.close_ns, item.close_phase, item.knowledge_ns)
        label = "WIN" if item.realized_net_pnl > 0 else "ZERO" if item.realized_net_pnl == 0 else "NON_WIN"
        rows.append(GovernedPaperOwnHistoryTrade(item.start_ns, item.close_ns, item.close_phase, *known, label))
    return tuple(rows)


def _empty_record(start_ns: int, end_ns: int) -> HistoricalExecutionOwnHistoryRecord:
    return HistoricalExecutionOwnHistoryRecord(start_ns, end_ns, Fraction(0), 0, (), (), (), (), ())


@dataclass(frozen=True)
class _Subject:
    """The lineage-edge subject of one derivation: the genesis, the edge, the instrument, whether the paper portfolio is
    exactly the one-edge genesis sleeve (exclusive attribution) and the validation evidence already consumed (RD-7)."""

    genesis_digest: str
    edge_id: str
    instrument: str
    single: bool
    consumed: frozenset[str]


@dataclass(frozen=True)
class _Bindings:
    """The authenticated artifacts one derivation binds by digest."""

    economics_result_digest: str
    governed_outcome_digest: str
    schedule_digest: str
    run_digest: str
    dataset_digest: str


def _assemble(  # noqa: PLR0913 - the derivation's typed inputs
    record: HistoricalExecutionOwnHistoryRecord,
    *,
    recorded: bool,
    evaluations: tuple[_Evaluation, ...],
    semantics: bool,
    subject: _Subject,
    bindings: _Bindings,
    context: GovernedPaperOwnHistoryContext,
    decisions: tuple[tuple[int, int, str], ...],
) -> GovernedPaperOwnHistoryEvidence:
    """The evidence of one engine record (the public derivation's pure core; it never runs or accepts anything else)."""

    start, horizon = record.start_ns, record.end_ns
    genesis_digest, edge_id = subject.genesis_digest, subject.edge_id
    table = governed_paper_own_history_active_table()
    admitted = tuple(
        item
        for item in context.coverages
        if _admits(table, item.channel, item.coverage_digest, table.admitted_coverage_digests)
    )
    facts = _Facts(
        record,
        evaluations=evaluations,
        scalar_semantics=semantics and recorded,
        single=subject.single and recorded,
        coverages=admitted,
    )
    rebalances = tuple(range(facts.first_day, horizon, _DAY_NS))
    reading_coordinates = [*((item[1], _DECISION) for item in decisions), *((item, _DECISION) for item in rebalances)]
    machine = _StateMachine(
        facts,
        horizon_ns=horizon,
        releases=context.releases,
        genesis_digest=genesis_digest,
        edge_id=edge_id,
        consumed=subject.consumed,
    )
    machine.run(reading_coordinates)
    readings = [
        _reading(
            GovernedPaperOwnHistoryReadingKind.ENTRY_DECISION,
            sequence,
            (instant, _DECISION),
            direction,
            machine.snapshots.get((instant, _DECISION)) or _snapshot(facts, (instant, _DECISION)),
            machine.state_at((instant, _DECISION)),
            None,
        )
        for sequence, instant, direction in decisions
    ]
    readings += [
        _reading(
            GovernedPaperOwnHistoryReadingKind.REBALANCE,
            None,
            (instant, _DECISION),
            "",
            machine.snapshots.get((instant, _DECISION)) or _snapshot(facts, (instant, _DECISION)),
            machine.state_at((instant, _DECISION)),
            machine.stable_until((instant, _DECISION)),
        )
        for instant in rebalances
    ]
    readings.sort(key=lambda item: (item.time_ns, item.kind is GovernedPaperOwnHistoryReadingKind.ENTRY_DECISION))
    seed = GovernedPaperOwnHistoryEvidence(
        schema_version=GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA,
        contract_id=GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID,
        decision_ids=GOVERNED_PAPER_OWN_HISTORY_DECISION_IDS,
        genesis_digest=genesis_digest,
        edge_id=edge_id,
        instrument=subject.instrument,
        start_ns=start,
        horizon_ns=horizon,
        economics_result_digest=bindings.economics_result_digest,
        governed_outcome_digest=bindings.governed_outcome_digest,
        schedule_digest=bindings.schedule_digest,
        run_digest=bindings.run_digest,
        dataset_digest=bindings.dataset_digest,
        single_instrument_portfolio=subject.single,
        table_id=table.table_id,
        coverage_digests=tuple(item.coverage_digest for item in context.coverages),
        release_digests=tuple(item.release_digest for item in context.releases),
        recorded=recorded,
        days=_days(facts),
        observations=_observations(facts),
        trades=_trades(facts),
        signals=tuple(
            GovernedPaperOwnHistorySignal(
                item.sequence, item.time_ns, item.action, item.scalar is not None, _rational(item.scalar)
            )
            for item in evaluations
        ),
        nav_path_digest=_path_digest(record),
        transitions=tuple(machine.transitions),
        readings=tuple(readings),
        completions=_completions(facts, horizon),
        evidence_digest="",
    )
    return replace(seed, evidence_digest=edge_payload_digest(_payload(seed), "evidence_digest"))


def derive_governed_paper_own_history_evidence(  # noqa: PLR0913 - one evaluation's authoritative inputs
    *,
    economics: HistoricalExecutionEconomicsResult,
    schedule: HistoricalExecutionAdmissionSchedule,
    run: HistoricalDecisionRun,
    dataset: HistoricalPitDataset,
    genesis_digest: str,
    edge_id: str,
    single_instrument_portfolio: bool,
    genesis_validation_digest: str,
    context: GovernedPaperOwnHistoryContext,
    decisions: tuple[tuple[int, int, str], ...],
    expected_outcome_digest: str | None = None,
) -> GovernedPaperOwnHistoryEvidence:
    """The own-history evidence of one governed evaluation (see the module docstring), derived and never accepted.

    The engine re-proves ``economics`` and re-runs it ONCE under the schedule v10 ``schedule``; every reading comes from
    that re-run, the authenticated run and the dataset it was built from. ``decisions`` are the entry decisions
    ``(sequence, instant, direction)`` to read at their DECISION phase; every UTC midnight of ``[G, horizon)`` is also
    read (the §1.7 rebalances). ``genesis_validation_digest`` is the EF-7 decision the genesis admission consumed (RD-7).
    ``expected_outcome_digest`` binds the re-run to another reader's re-run of the same inputs: a mismatch raises. Pure.
    """

    if type(economics) is not HistoricalExecutionEconomicsResult or type(run) is not HistoricalDecisionRun:
        raise _fail("input_malformed")
    if type(dataset) is not HistoricalPitDataset or type(schedule) is not HistoricalExecutionAdmissionSchedule:
        raise _fail("input_malformed")
    if type(single_instrument_portfolio) is not bool or not edge_is_hex64(genesis_digest) or not _text(edge_id):
        raise _fail("input_malformed:subject")
    if genesis_validation_digest and not edge_is_hex64(genesis_validation_digest):
        raise _fail("input_malformed:genesis_validation_digest")
    if schedule.schema_version != HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION:
        raise _fail("schedule_not_the_own_history_schedule_v10")
    if run.status is not EdgeEvidenceStatus.READY or run.gate_verdict is not EdgeGateVerdict.PASS:
        raise _fail("decision_run_not_ready")
    if (
        economics.run_digest != run.run_digest
        or economics.dataset_digest != dataset.dataset_digest
        or run.dataset_digest != dataset.dataset_digest
        or economics.instrument != run.instrument
    ):
        raise _fail("inputs_not_of_one_governed_evaluation")
    start, horizon = economics.evaluation_start_ns, economics.evaluation_end_ns
    context = canonical_governed_paper_own_history_context(context, genesis_digest=genesis_digest, horizon_ns=horizon)
    if type(decisions) is not tuple or any(
        type(item) is not tuple or len(item) != 3 or not _is_int(item[0]) or not _is_int(item[1])  # noqa: PLR2004
        for item in decisions
    ):
        raise _fail("decisions_malformed")
    try:  # derived, never accepted: the engine re-proves the economics and records its own history
        derivation = simulate_historical_execution_governed_paper_derivation(
            economics, expected_result_digest=economics.result_digest, schedule=schedule
        )
    except HistoricalExecutionEconomicsError as exc:
        raise _fail("own_history_re_run_not_derivable") from exc
    if expected_outcome_digest is not None and derivation.outcome.outcome_digest != expected_outcome_digest:
        raise _fail("own_history_re_run_not_the_evaluations_re_run")
    recorded = derivation.own_history is not None
    record = derivation.own_history if derivation.own_history is not None else _empty_record(start, horizon)
    lookback = _lookback(run)
    registered = get_strategy_executable_profile(PASSIVE_FUNDING_CARRY_V1)
    semantics = (
        lookback is not None
        and run.profile_id == registered.profile_id
        and run.profile_semantics_digest == registered.profile_semantics_digest
    )
    return _assemble(
        record,
        recorded=recorded,
        evaluations=_evaluations(run, dataset, lookback) if semantics else (),  # type: ignore[arg-type]
        semantics=semantics,
        subject=_Subject(
            genesis_digest,
            edge_id,
            run.instrument,
            single_instrument_portfolio,
            frozenset({genesis_validation_digest} - {""}),
        ),
        bindings=_Bindings(
            economics.result_digest,
            derivation.outcome.outcome_digest,
            derivation.outcome.schedule_digest,
            run.run_digest,
            dataset.dataset_digest,
        ),
        context=context,
        decisions=decisions,
    )


def governed_paper_own_history_evidence_to_dict(evidence: GovernedPaperOwnHistoryEvidence) -> dict[str, object]:
    return _payload(evidence)


def governed_paper_own_history_evidence_digest(evidence: GovernedPaperOwnHistoryEvidence) -> str:
    return edge_payload_digest(_payload(evidence), "evidence_digest")


def governed_paper_own_history_reading_of(
    evidence: GovernedPaperOwnHistoryEvidence, *, decision_sequence: int
) -> GovernedPaperOwnHistoryReading:
    """The entry decision's reading; a decision the evidence does not read raises."""

    for item in evidence.readings:
        if (
            item.kind is GovernedPaperOwnHistoryReadingKind.ENTRY_DECISION
            and item.decision_sequence == decision_sequence
        ):
            return item
    raise _fail("decision_not_read_by_the_evidence")


def governed_paper_own_history_rebalances(
    evidence: GovernedPaperOwnHistoryEvidence,
) -> tuple[GovernedPaperOwnHistoryReading, ...]:
    """The UTC-midnight rebalance readings, in time order."""

    return tuple(item for item in evidence.readings if item.kind is GovernedPaperOwnHistoryReadingKind.REBALANCE)


def governed_paper_own_history_completion_instants(evidence: GovernedPaperOwnHistoryEvidence) -> dict[str, int | None]:
    """The U1-U4 completion instants (the incubation authority's per-reading graduation inputs)."""

    return {item.reading_id: item.completed_ns for item in evidence.completions}


def governed_paper_own_history_prefix_digest(evidence: GovernedPaperOwnHistoryEvidence, *, before_ns: int) -> str:
    """The knowledge-stable X1 content of the evidence before ``before_ns``: every fact whose knowledge coordinate is
    strictly before it, with each submitted order's resolution only when known before it (a pending order keeps its
    identity and stays unresolved). A fact known at or after ``before_ns`` cannot change it (FA-2, FA-12)."""

    if type(evidence) is not GovernedPaperOwnHistoryEvidence or not _is_int(before_ns):
        raise _fail("prefix_query_malformed")

    def observation(item: GovernedPaperOwnHistoryObservation) -> dict[str, object]:
        payload = _payload(item)
        if item.terminal_ns is None or item.terminal_ns >= before_ns:
            payload.update(terminal="PENDING", terminal_ns=None, terminal_phase=None, filled=None, window_end_ns=None)
        return payload

    payload = {
        "schema": evidence.schema_version,
        "genesis_digest": evidence.genesis_digest,
        "edge_id": evidence.edge_id,
        "days": [_payload(item) for item in evidence.days if max(item.start_known_ns, item.end_known_ns) < before_ns],
        "observations": [observation(item) for item in evidence.observations if item.submitted_ns < before_ns],
        "trades": [_payload(item) for item in evidence.trades if item.known_ns < before_ns],
        "signals": [_payload(item) for item in evidence.signals if item.decision_time_ns < before_ns],
        "transitions": [_payload(item) for item in evidence.transitions if item.time_ns < before_ns],
        "readings": [
            {
                key: value
                for key, value in _payload(item).items()
                if key not in ("reading_digest", "stable_until_ns", "stable_until_phase")
            }
            for item in evidence.readings
            if item.time_ns < before_ns
        ],
        "completions": [
            _payload(item)
            for item in evidence.completions
            if item.completed_ns is not None and item.completed_ns < before_ns
        ],
    }
    return edge_sha256_text(edge_canonical_json(payload))


__all__ = [
    "GOVERNED_PAPER_OWN_HISTORY_CONTRACT_ID",
    "GOVERNED_PAPER_OWN_HISTORY_COVERAGE_SCHEMA",
    "GOVERNED_PAPER_OWN_HISTORY_DECISION_IDS",
    "GOVERNED_PAPER_OWN_HISTORY_EMPTY_CONTEXT",
    "GOVERNED_PAPER_OWN_HISTORY_EVIDENCE_SCHEMA",
    "GOVERNED_PAPER_OWN_HISTORY_HUMAN_CHANNEL",
    "GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE",
    "GOVERNED_PAPER_OWN_HISTORY_READINGS",
    "GOVERNED_PAPER_OWN_HISTORY_RELEASE_SCHEMA",
    "GOVERNED_PAPER_OWN_HISTORY_TEST_CHANNEL",
    "GovernedPaperOwnHistoryCompletion",
    "GovernedPaperOwnHistoryContext",
    "GovernedPaperOwnHistoryCoverage",
    "GovernedPaperOwnHistoryDay",
    "GovernedPaperOwnHistoryDrawdown",
    "GovernedPaperOwnHistoryError",
    "GovernedPaperOwnHistoryEvidence",
    "GovernedPaperOwnHistoryInterval",
    "GovernedPaperOwnHistoryObservation",
    "GovernedPaperOwnHistoryReading",
    "GovernedPaperOwnHistoryReadingKind",
    "GovernedPaperOwnHistoryRelease",
    "GovernedPaperOwnHistorySignal",
    "GovernedPaperOwnHistorySource",
    "GovernedPaperOwnHistoryState",
    "GovernedPaperOwnHistoryStatus",
    "GovernedPaperOwnHistoryTable",
    "GovernedPaperOwnHistoryTrade",
    "GovernedPaperOwnHistoryTransition",
    "GovernedPaperOwnHistoryTriState",
    "canonical_governed_paper_own_history_context",
    "derive_governed_paper_own_history_evidence",
    "governed_paper_own_history_active_table",
    "governed_paper_own_history_completion_instants",
    "governed_paper_own_history_coverage_digest",
    "governed_paper_own_history_evidence_digest",
    "governed_paper_own_history_evidence_to_dict",
    "governed_paper_own_history_prefix_digest",
    "governed_paper_own_history_reading_digest",
    "governed_paper_own_history_reading_of",
    "governed_paper_own_history_rebalances",
    "governed_paper_own_history_release_digest",
]
