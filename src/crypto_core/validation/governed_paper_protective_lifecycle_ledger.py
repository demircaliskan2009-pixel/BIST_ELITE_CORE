"""Governed paper protective lifecycle ledger v4 (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1): the independent verifier of a
schedule v11 or v12 re-run.

Design authority: ``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md`` sections 3 to 10 with the amendments A1
and A2, over the accepted companion ``docs/crypto_core/s1_approved_doctrine_adoption_v1.md`` sections 5 and 6 and HD-04.
Paper-only, deterministic, point-in-time and fail-closed. Exact arithmetic, and no IO, clock, randomness or network.

What it does. It walks one evaluation from its authenticated sources (``GovernedPaperProtectiveSources``) and rebuilds the
whole protective lifecycle of every excursion: the stop, the v1 obligations, the position schedule, every exit of the eight
classes at its decision and again at its execution, the fills with their fees and funding, and every deadline. Each record of
the engine must be the one this module expects next, and none may be left over; a difference raises
(``outcome_contradicted``) and no ledger exists over that outcome. Nothing here reaches the engine, and no protective
arithmetic is shared with it: ``historical_protective_lifecycle`` is never imported.

Given. This module does not prove the accepted readings behind the sources (ATR, depth within 5 bps, CTR, ADV, market
volume), the scale-18 grid, or that an entry rule had a reason to refuse an order. Its caller also gives the risk states of the
same re-run: the kill-switch ladder and the system-state readings. They follow from inputs that only the entry gate has, and
that gate reads this ledger, so they are not derived here. Their digests and their binding to the evaluation are checked, and
the evidence names them, so a reader sees which ones were read. That they are the right ones is proven where they are
derived: in the gate, from the same re-run, and in the day seal, which rebuilds that gate.

Authority. The schedule's DEC-1 windows and their digests are claims of the outcome under test, so nothing here acts on them.
The window comes from the proven authority behind the sources, and it is asked twice: at the instant an exit is built, and
again at the instant it would fill. An outcome whose schedule states another window, or states none where one is proven, has
no ledger. The evidence names the authority, the revocations that were read and the window they leave.

Decisions. What the run decided is not taken from the outcome either: the sources carry the run that their proven economics
replay. The order of each decision is rebuilt from the decision, the unit and the position, and an outcome with another
order, one more or one less has no ledger.

Coordinates of one nanosecond, in order: ``FUNDING``, ``BEFORE_FILLS`` (the engine's PROTECTIVE phase), ``FILL`` (at most one
order resolves), ``AFTER_FILLS`` (where a fill resolved or a later proof acts), ``DEADLINES``. A nonurgent child is expected
only where a book becomes visible, where a trigger acts in that very transition, or where a refused or book-rejected child
may recur; it needs demand, a passing strict bound, every participation allowance, a gate that does not apply and no pause.

Position. ``C`` counts every verified close-only fill since the anchor once, and ``F`` the fills of v2 children among them.
Where the outcome does not state exactly one matching transition for a fill, ``POSITION_UNPROVEN`` is recorded: nothing is
anchored again, no child of the excursion is accepted, every test on a later parent quantity is unproven, and v1 exits go on.
A zero position the verified fills do not reach discharges nothing: it contradicts the outcome.

Deadlines. Each one is judged as of its own nanosecond, after that nanosecond's fills and triggers, against its own target:
``D_ss2`` by the half target, every full-closure deadline by the remaining position. It is recorded at the first instant the
walk reaches at or after it (no instant is added for it, so one that the evaluation ends before has no record there), and no
later event changes the record. A miss (``UNFULFILLED_PROTECTIVE_OBLIGATION_V2``) keeps
every cause that is true of it, asked by the class of the obligation that owns the deadline, with the evidence behind each,
and names the first one in ``HISTORICAL_PROTECTIVE_MISS_REASON_ORDER``. ``ENGINE_UNREPRESENTABLE`` has two senses, and the
record says which one holds.

Halt. An integrity trigger also asks to refuse exposure, to cancel every order and to disable every engine. This simulation
represents the first alone: the schedule's halt, which both the engine and this walk apply. ``integrity_halt_duties`` states
that of each duty from the earliest proof on, so a cancellation or a shutdown is recorded as not represented, never as done.

Records. One hash chain per excursion; every identifier is a content identity, never one an engine re-run derives, so a causal
replay over a later archive yields the same prefix (``governed_paper_protective_lifecycle_prefix_digest``). A decision and its
outcome are separate events, and an exit still in flight at the horizon has only the first.

The plan. The walk applies the triggers the schedule declares. ``plan_is_derived`` says whether that plan is the one the named
ladder and readings imply over these sources; a seal requires it. The liquidity state has no authorized producer, so a
declared liquidity window is refused and every participation rate is the lower one.

The evidence proves no venue fill, order, closed position, readiness or production authority.
"""

from __future__ import annotations

import bisect
import heapq
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction

from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    edge_canonical_json,
    edge_payload_digest,
    edge_sha256_text,
)
from crypto_core.validation.governed_paper_kill_switch import GovernedPaperKillSwitchLadder
from crypto_core.validation.governed_paper_protective_ledger import (
    GovernedPaperIntegrityTrigger,
    GovernedPaperProtectiveLedgerContext,
    governed_paper_protective_ledger_schedule_bounds,
)
from crypto_core.validation.governed_paper_protective_plan import (
    GovernedPaperProtectiveBook,
    GovernedPaperProtectiveMark,
    GovernedPaperProtectiveSources,
    derive_governed_paper_protective_plan,
)
from crypto_core.validation.governed_paper_system_state import GovernedPaperSystemStateReading
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_PROTECTIVE_PLAN_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_PROTECTIVE_PLAN_SCHEDULE_SCHEMA_VERSIONS,
    HistoricalExecutionExcursionProtection,
    HistoricalExecutionFill,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionGovernedPaperOutcome,
    HistoricalExecutionIntent,
    HistoricalExecutionIntentAction,
    HistoricalExecutionPositionTransition,
    HistoricalExecutionProofOrder,
    HistoricalExecutionProtectiveObligationStatus,
    HistoricalExecutionProtectiveTrigger,
    HistoricalExecutionProtectiveTriggerKind,
    HistoricalExecutionScheduleEventKind,
    HistoricalExecutionSide,
    HistoricalExecutionSplittingGate,
    HistoricalExecutionStopLevel,
    HistoricalExecutionTradeStatus,
    HistoricalExecutionTransitionKind,
    HistoricalExecutionTriggerProof,
    HistoricalExecutionValuationKind,
    historical_execution_admission_schedule_digest,
    historical_execution_governed_paper_outcome_digest,
)
from crypto_core.validation.historical_execution_economics_policy import (
    HistoricalExecutionEconomicsPolicy,
    historical_execution_quantize_price,
    historical_execution_quantize_quantity,
    historical_execution_render_amount,
    historical_execution_wire_int_is_valid,
)
from crypto_core.validation.historical_ohlc_bar_archive import HistoricalOhlcAtrReading, historical_ohlc_wilder_atr
from crypto_core.validation.historical_position_management_policy import (
    HISTORICAL_PROTECTIVE_CLOSURE_KINDS,
    HISTORICAL_PROTECTIVE_INTEGRITY_KINDS,
    HISTORICAL_PROTECTIVE_MISS_REASON_ORDER,
    HISTORICAL_PROTECTIVE_NONURGENT_KINDS,
    HISTORICAL_PROTECTIVE_REDUCTION_KINDS,
    POSITION_MANAGEMENT_V3_RULE_SET,
    POSITION_MANAGEMENT_V3_RULE_SET_DIGEST,
    HistoricalProtectiveMissReason,
    HistoricalProtectiveObligationKind,
)

GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_CONTRACT_ID = "S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1"
GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_ID = "governed-paper-protective-obligation-ledger.v4"
GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_EVIDENCE_SCHEMA = "governed-paper-protective-ledger-evidence.v3"
GOVERNED_PAPER_UNFULFILLED_PROTECTIVE_OBLIGATION_V2_SCHEMA = "UNFULFILLED_PROTECTIVE_OBLIGATION_V2"

_PREFIX = "governed_paper_protective_lifecycle_ledger"
_KIND = HistoricalProtectiveObligationKind
_REASON = HistoricalProtectiveMissReason
_GATE = HistoricalExecutionSplittingGate
_ORDER = HistoricalExecutionProofOrder
_OUTCOME = HistoricalExecutionFillOutcome
_V1 = HistoricalExecutionProtectiveTriggerKind
_CLAIM = HistoricalExecutionScheduleEventKind
_ACTION = HistoricalExecutionIntentAction
_DIRECTION = {"LONG": 1, "SHORT": -1, "FLAT": 0}  # the sign of the position a decision asks for
_BUY, _SELL = HistoricalExecutionSide.BUY, HistoricalExecutionSide.SELL
_FULL_CLOSURE = (*HISTORICAL_PROTECTIVE_INTEGRITY_KINDS, *HISTORICAL_PROTECTIVE_CLOSURE_KINDS)
# EX-17 and OD-10: what an integrity halt asks for beside the flatten, whether it is represented here, and what holds then.
_HALT_DUTIES = (
    ("REFUSE_EXPOSURE", True, "every_exposure_increase_decided_or_executing_from_the_halt_on_is_refused"),
    (
        "CANCEL_ALL_ORDERS",
        False,
        "no_cancellation_is_simulated_or_claimed_an_order_in_flight_keeps_its_real_outcome_and_increases_no_exposure",
    ),
    ("DISABLE_ALL_ENGINES", False, "no_shutdown_is_simulated_or_claimed_every_later_entry_is_refused"),
)
_UNIT = Fraction(1, 10**18)
_ZERO = Fraction(0)
_BPS = 10_000
_DAY_NS = 86_400_000_000_000
FUNDING, BEFORE, FILL, AFTER, DEADLINES = "FUNDING", "BEFORE_FILLS", "FILL", "AFTER_FILLS", "DEADLINES"

# Every ledger of the outcome, with the field that seals one record of it and the outcome's field that seals the ledger.
_LEDGERS = (
    ("intents", "intent_digest", "intent_ledger_digest"),
    ("fills", "fill_digest", "fill_ledger_digest"),
    ("position_transitions", "transition_digest", "position_transition_ledger_digest"),
    ("fee_cashflows", "fee_digest", "fee_ledger_digest"),
    ("funding_cashflows", "cashflow_digest", "funding_ledger_digest"),
    ("valuations", "valuation_digest", "valuation_ledger_digest"),
    ("trades", "trade_digest", "trade_ledger_digest"),
    ("excursion_protections", "protection_digest", "protection_ledger_digest"),
    ("protective_obligations", "obligation_digest", "obligation_ledger_digest"),
    ("protective_attempts", "attempt_digest", "attempt_ledger_digest"),
    ("protective_children", "child_digest", "child_ledger_digest"),
    ("stop_steps", "step_digest", "stop_step_ledger_digest"),
    ("protective_schedule_events", "event_digest", "protective_schedule_ledger_digest"),
)
# What a fill record states about its book, each None from the first test of the fill model on that the book fails.
_QUOTED = (
    "best_bid_price",
    "best_ask_price",
    "mid_price",
    "spread_bps",
    "half_spread_bps",
    "side_visible_quantity",
    "max_executable_quantity",
    "participation_pct",
    "impact_bps",
    "effective_slippage_bps",
)
# The engine's own words for a refusal or a rejection, by what they say about the attempt.
_BOOK_REJECTIONS = frozenset(
    {"book_invalid", "book_crossed", "spread_exceeds_max", "insufficient_depth", "fill_price_non_positive"}
)
_NO_AUTHORITY = "governed_paper_protective_authority_missing"
_NO_FLATTEN_AUTHORITY = "governed_paper_flatten_authority_missing_at_fill"
_REFUSED = "governed_paper_protective_refused"
_GATE_UNPROVEN = f"{_REFUSED}:CAP_UNPROVEN:splitting_gate"
_GATE_APPLIES = f"{_REFUSED}:ENGINE_UNREPRESENTABLE:splitting_gate"
_ORDER_UNPROVEN = f"{_REFUSED}:CAP_UNPROVEN:reference_order_at_fill"
_BOUND_EXCEEDED = f"{_REFUSED}:DEPTH_CAP_EXCEEDED:request_bound_at_fill"
_BOUND_UNPROVEN = f"{_REFUSED}:CAP_UNPROVEN:request_bound_at_fill"


class GovernedPaperProtectiveLifecycleLedgerError(EdgeArtifactError):
    """Malformed or foreign input, or an outcome this module's own reconstruction contradicts: no ledger exists over it."""


def _fail(code: str) -> GovernedPaperProtectiveLifecycleLedgerError:
    return GovernedPaperProtectiveLifecycleLedgerError(f"{_PREFIX}:{code}")


# --- the records ------------------------------------------------------------------------------------------------------------


class GovernedPaperLifecycleEventKind(str, Enum):
    """The words of companion section 6.3 where it has one; a refused exit is named by what refused it."""

    EXCURSION_OPENED = "EXCURSION_OPENED"
    FUNDING_SETTLED = "FUNDING_SETTLED"
    STOP_STEP = "STOP_STEP"
    V1_TRIGGERED = "V1_TRIGGERED"
    V1_SENT = "V1_SENT"
    V1_FILLED = "V1_FILLED"
    OPENED = "OPENED"
    MERGED = "MERGED"
    COVERED = "COVERED"
    CHILD_SENT = "CHILD_SENT"
    CHILD_FILLED = "CHILD_FILLED"
    DECISION_FILLED = "DECISION_FILLED"
    CAP_UNPROVEN = "CAP_UNPROVEN"
    CAP_BINDING = "CAP_BINDING"
    AUTHORITY_UNPROVEN = "AUTHORITY_UNPROVEN"
    BOOK_UNAVAILABLE = "BOOK_UNAVAILABLE"
    INTEGRITY_UNPROVEN = "INTEGRITY_UNPROVEN"
    ENGINE_UNREPRESENTABLE = "ENGINE_UNREPRESENTABLE"
    PAUSED = "PAUSED"
    REDUCTION_SATISFIED = "REDUCTION_SATISFIED"
    DEADLINE_MET = "DEADLINE_MET"
    DEADLINE_MISSED = "DEADLINE_MISSED"
    POSITION_UNPROVEN = "POSITION_UNPROVEN"
    DISCHARGED = "DISCHARGED"
    EXCURSION_CLOSED = "EXCURSION_CLOSED"


_EVENT = GovernedPaperLifecycleEventKind


class GovernedPaperLifecycleCapStatus(str, Enum):
    """One cap against what a child was needed for, or what was still owed at a deadline."""

    DOES_NOT_APPLY = "DOES_NOT_APPLY"
    UNPROVEN = "UNPROVEN"  # whether it applies, or an operand of it: never read as zero
    ALLOWS_ENOUGH = "ALLOWS_ENOUGH"
    BINDS = "BINDS"


_CAP = GovernedPaperLifecycleCapStatus


@dataclass(frozen=True)
class GovernedPaperLifecycleFill:
    """One verified fill and its economics, recomputed from the authenticated book and the admitted policy (EX-13)."""

    fill_id: str
    side: str
    requested_quantity: str
    filled_quantity: str
    cancelled_quantity: str
    book_record_digest: str
    mid_price: str
    visible_quantity: str
    depth_cap_quantity: str
    slippage_bps: str
    price: str
    fee: str
    realized_gross_pnl: str


@dataclass(frozen=True)
class GovernedPaperLifecycleOpening:
    """The opening inputs of ST-1 and what they fix for the whole excursion."""

    direction: str
    fill: GovernedPaperLifecycleFill
    basis_price: str
    atr_method_id: str
    atr_interval_ns: int
    atr_at_ns: int
    atr_value: str
    atr_window_digest: str
    atr_distance: str
    initial_distance: str
    normal_width: str
    max_hold_deadline_ns: int


@dataclass(frozen=True)
class GovernedPaperLifecycleStop:
    """One effective stop with the components behind it; ``favourable_mark_digest`` is None while H is the opening price."""

    milestone: int
    kill_switch_level: int
    system_state_level: int
    favourable_price: str
    favourable_mark_digest: str | None
    width: str
    initial_stop_price: str
    atr_stop_price: str
    trailing_stop_price: str
    stop_price: str


@dataclass(frozen=True)
class GovernedPaperLifecycleV1Trigger:
    """One STOP or MAX_HOLD trigger of the excursion's one v1 obligation, which the first of them creates."""

    obligation_id: str
    trigger: str
    trigger_time_ns: int
    mark_record_digest: str | None
    mark_price: str | None
    stop_price: str | None
    stop_milestone: int | None


@dataclass(frozen=True)
class GovernedPaperLifecycleReference:
    """One reference of PI-2: its parent quantity and frozen ADV, and the exact answers of the two tests on them (EX-10).

    There are two parent quantities where the proof that started it has no order against a fill of its nanosecond. Neither
    is proven to be the one, so both tests are unproven whatever each quantity would answer. No compliant splitting
    construction is proven, so a gate that applies blocks.
    """

    started_ns: int
    coordinate: str
    parent_quantities: tuple[str, ...]
    quantity_semantics_id: str
    adv: str | None
    adv_reason: str
    adv_reading_digest: str
    splitting_gate: HistoricalExecutionSplittingGate
    market_volume_test: HistoricalExecutionSplittingGate
    compliant_splitting_proven: bool = False


@dataclass(frozen=True)
class GovernedPaperLifecycleCap:
    """One cap on a nonurgent child: a participation cap of one reference (P_A, P_B), or the strict request bound.

    ``allowed`` is the most it leaves, exact, once the shared consumption is taken off; None while it does not apply or is
    unproven. ``evidence`` names its operands.
    """

    cap: str
    reference_started_ns: int | None
    status: GovernedPaperLifecycleCapStatus
    allowed: str | None
    evidence: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class GovernedPaperLifecycleRequestTest:
    """Limits (a) and (b) of EX-9 at one instant against one book: the depth within 5 bps, the CTR reading, the exact bound.

    ``most`` is the largest quantity on the grid proven to pass. ``status`` is the companion's answer for the request asked
    about, "" at a deadline, where no request is: PASS strictly below a proven bound, FAIL at or above a bound that a
    complete depth proves, BLOCKED while an operand leaves both open. Without a CTR the bound is unknown, but it is never
    more than 2% of the depth, so a request from there on fails all the same.
    """

    time_ns: int
    book_record_digest: str | None
    depth: str | None
    depth_exact: bool
    depth_reason: str
    cancel_count: int | None
    trade_count: int | None
    alpha: str | None
    ctr_reason: str
    ctr_qualification_digest: str
    bound: str | None
    most: str | None
    status: str


@dataclass(frozen=True)
class GovernedPaperLifecycleObligation:
    """One trigger of the position schedule: it opened the schedule, joined it, or was covered (FC-2) and opened nothing.

    The targets are the exact ones right after it. ``counted_fill_ids`` are the fills behind ``C`` by then, and an exit in
    flight is named beside them because it closed nothing yet. An anchor quantity, or a closure target, is None where it
    rests on the position at an integrity proof that has no order against a fill of its nanosecond. The demand is proven
    there all the same: such a proof asks for the whole remaining position.
    """

    obligation_id: str
    kind: HistoricalProtectiveObligationKind
    trigger_proof_digest: str
    proven_at_ns: int
    proof_order: HistoricalExecutionProofOrder
    deadline_ns: int | None
    schedule_id: str
    anchor_ns: int | None
    anchor_quantity: str | None
    anchor_digest: str
    covering_obligation_ids: tuple[str, ...]
    reference: GovernedPaperLifecycleReference | None
    closure_deadline_before_ns: int | None
    closure_deadline_after_ns: int | None
    reduction_target: str
    closure_target: str | None
    demand: str
    counted_fill_ids: tuple[str, ...]
    in_flight_exit_id: str
    in_flight_requested_quantity: str
    protective_authority_digest: str


@dataclass(frozen=True)
class GovernedPaperLifecycleExit:
    """One close-only exit at its own instant (EX-4), of any of the eight classes; ``refused`` is "" once it is in flight.

    ``references`` are the splitting gates its admission depends on (v2 only). ``caps`` and ``request_test`` bound a
    nonurgent child alone; a STOP, a MAX_HOLD and the integrity class ask for the whole position.
    """

    exit_id: str
    exit_class: str
    obligation_id: str
    side: str
    position_quantity: str
    demanded_quantity: str
    requested_quantity: str
    earliest_execution_ns: int
    protective_authority_digest: str
    refused: str
    trigger_proof_digest: str = ""
    flatten_authority_digest: str = ""
    decision_book_record_digest: str | None = None
    decision_mid_price: str | None = None
    references: tuple[GovernedPaperLifecycleReference, ...] = ()
    caps: tuple[GovernedPaperLifecycleCap, ...] = ()
    request_test: GovernedPaperLifecycleRequestTest | None = None


@dataclass(frozen=True)
class GovernedPaperLifecycleExitResult:
    """The outcome of one exit at its execution, with every admission test there, also those behind the first refusal.

    Admission, model and fill are facts of their own. ``modelled`` says that the outcome is the fill model's: it filled the
    request, in part or whole, or rejected the book. An admission refused it otherwise, and then the model cancelled nothing,
    so ``cancelled_quantity`` is zero and the request stays demanded. ``book_rejection`` is what the model has against that
    book, also where a refusal came first ("" for nothing). ``unordered_proof_digests`` are proofs of this nanosecond that
    would start a reference and have no order against it.
    """

    exit_id: str
    exit_class: str
    obligation_id: str
    outcome: HistoricalExecutionFillOutcome
    reason: str
    modelled: bool
    cancelled_quantity: str
    book_rejection: str
    book_record_digest: str
    protective_authority_digest: str
    flatten_authority_digest: str
    references: tuple[GovernedPaperLifecycleReference, ...]
    unordered_proof_digests: tuple[str, ...]
    request_test: GovernedPaperLifecycleRequestTest | None
    fill: GovernedPaperLifecycleFill | None


@dataclass(frozen=True)
class GovernedPaperLifecycleCountedFill:
    """One verified close-only fill since the anchor, as ``C`` counts it; ``shared`` when it also counts in ``F``. A fill that
    has no order against the proof that anchored the schedule is not proven to follow it and is not counted."""

    fill_id: str
    time_ns: int
    quantity: str
    shared: bool


@dataclass(frozen=True)
class GovernedPaperLifecycleOpenObligation:
    """One integrity obligation open beside the one whose deadline passed, with the coordinate where it opened."""

    obligation_id: str
    kind: HistoricalProtectiveObligationKind
    opened_ns: int
    coordinate: str


@dataclass(frozen=True)
class GovernedPaperUnfulfilledObligation:
    """``UNFULFILLED_PROTECTIVE_OBLIGATION_V2``: one missed deadline, as of that deadline.

    ``owed_quantity`` is what was still owed then: half of the anchor quantity less ``C`` for SS2_REDUCE, the remaining
    position for a full closure. ``remaining_exposure`` is the position at ``evaluated_at_ns``. ``causes`` are all true
    ones in the order that names ``reason``. ``unrepresentable_because`` tells the two senses of ENGINE_UNREPRESENTABLE
    apart: ``splitting_gate_applies`` or ``no_fill_at_the_deadline_instant`` ("" when the word is not among the causes).
    """

    schema_version: str
    obligation_id: str
    kind: HistoricalProtectiveObligationKind
    deadline_ns: int
    evaluated_at_ns: int
    owed_quantity: str
    remaining_exposure: str
    closed_quantity: str
    consumed_quantity: str
    counted_fills: tuple[GovernedPaperLifecycleCountedFill, ...]
    open_integrity_obligations: tuple[GovernedPaperLifecycleOpenObligation, ...]
    references: tuple[GovernedPaperLifecycleReference, ...]
    caps: tuple[GovernedPaperLifecycleCap, ...]
    request_test: GovernedPaperLifecycleRequestTest | None
    v1_obligation_id: str
    protective_authority_digest: str
    flatten_authority_digest: str
    book_rejected_exit_id: str
    impact_pause_fill_id: str
    impact_pause_until_ns: int | None
    causes: tuple[HistoricalProtectiveMissReason, ...]
    unrepresentable_because: str
    reason: HistoricalProtectiveMissReason


@dataclass(frozen=True)
class GovernedPaperLifecycleFunding:
    """One funding settlement on the position held at its liability, before that nanosecond's fills."""

    funding_record_digest: str
    funding_rate: str
    mark_record_digest: str
    mark_price: str
    position_quantity: str
    cashflow: str


@dataclass(frozen=True)
class GovernedPaperLifecycleClosing:
    """The verified zero position and the excursion's exact totals, rendered once."""

    closing_fill_id: str
    closed_quantity: str
    realized_gross_pnl: str
    fees: str
    funding: str
    realized_net_pnl: str


@dataclass(frozen=True)
class GovernedPaperLifecycleNote:
    """A fact about one record: a pause and its end (None: no end is known), a satisfied or met target, a discharge, or why
    the position is unproven."""

    reference: str
    reason: str
    until_ns: int | None = None


GovernedPaperLifecycleContent = (
    GovernedPaperLifecycleOpening
    | GovernedPaperLifecycleFunding
    | GovernedPaperLifecycleStop
    | GovernedPaperLifecycleV1Trigger
    | GovernedPaperLifecycleObligation
    | GovernedPaperLifecycleExit
    | GovernedPaperLifecycleExitResult
    | GovernedPaperLifecycleFill
    | GovernedPaperUnfulfilledObligation
    | GovernedPaperLifecycleNote
    | GovernedPaperLifecycleClosing
)


@dataclass(frozen=True)
class GovernedPaperLifecycleEvent:
    """One append-only event of an excursion, chained to its predecessor (the position id for the first one).

    ``closed_quantity``, ``consumed_quantity`` and ``remaining_quantity`` are ``C``, ``F`` and the position after it.
    """

    sequence: int
    kind: GovernedPaperLifecycleEventKind
    time_ns: int
    coordinate: str
    closed_quantity: str
    consumed_quantity: str
    remaining_quantity: str
    content: GovernedPaperLifecycleContent
    previous_event_digest: str
    event_digest: str


@dataclass(frozen=True)
class GovernedPaperLifecycleHaltDuty:
    """One duty of an integrity halt (EX-17). Where it is not ``represented``, nothing here performs or proves it, and
    ``holds`` says what stands in its place."""

    duty: str
    represented: bool
    holds: str


@dataclass(frozen=True)
class GovernedPaperLifecycleExcursion:
    """One excursion from its opening fill to verified zero (``closed_ns`` None while it is open at the horizon)."""

    position_id: str
    direction: str
    opened_ns: int
    closed_ns: int | None
    schedule_id: str
    position_proven: bool
    events: tuple[GovernedPaperLifecycleEvent, ...]
    head_event_digest: str


@dataclass(frozen=True)
class GovernedPaperProtectiveLifecycleEvidence:
    """The ledger of one governed evaluation over ``[start_ns, horizon_ns)``; ``evidence_digest`` covers the rest."""

    schema_version: str
    contract_id: str
    rule_id: str
    rule_digest: str
    instrument: str
    genesis_digest: str
    start_ns: int
    horizon_ns: int
    governed_outcome_digest: str
    kill_switch_ladder_digest: str
    system_state_reading_digests: tuple[str, ...]
    position_management_policy_digest: str
    book_source_digest: str
    ctr_source_digests: tuple[str, ...]
    market_volume_source_digests: tuple[str, ...]
    protective_authority_digest: str | None  # None where no DEC-1 authority was proven
    protective_revocation_digests: tuple[str, ...]
    protective_window: tuple[int, int] | None  # [start, end) of what that authority authorizes, None for nothing
    integrity_triggers: tuple[GovernedPaperIntegrityTrigger, ...]
    integrity_halt_from_ns: int | None
    integrity_halt_duties: tuple[GovernedPaperLifecycleHaltDuty, ...]  # none without a halt
    book_threatened_from_ns: int | None
    plan_is_derived: bool
    excursions: tuple[GovernedPaperLifecycleExcursion, ...]
    open_obligation_count: int  # of the position schedules; an outstanding STOP or MAX_HOLD is the outcome's own record
    evidence_digest: str
    paper_only: bool = True
    liquidity_state_proven: bool = False
    compliant_splitting_proven: bool = False
    production_authority_granted: bool = False
    venue_orders_created: bool = False
    venue_fill_truth_proven: bool = False
    entry_authorized: bool = False


GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    ("paper_only", True),
    ("liquidity_state_proven", False),
    ("compliant_splitting_proven", False),
    ("production_authority_granted", False),
    ("venue_orders_created", False),
    ("venue_fill_truth_proven", False),
    ("entry_authorized", False),
)


# --- helpers ----------------------------------------------------------------------------------------------------------------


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


def _render(value: Fraction) -> str:
    rendered = historical_execution_render_amount(value)
    if rendered is None:
        raise _fail("value_unrepresentable")
    return rendered


def _on_grid(value: Fraction) -> Fraction:
    """EX-7: truncated toward zero on the accepted quantity grid."""

    quantized = historical_execution_quantize_quantity(value)
    if quantized is None:
        raise _fail("value_unrepresentable")
    return quantized[0]


def _strictly_below(bound: Fraction) -> Fraction:
    """The largest non-negative grid quantity strictly below ``bound``; zero when no positive one is."""

    most = _on_grid(bound)
    return max(_ZERO, most - _UNIT if most == bound else most)


def _agree(claimed: object, what: str, **expected: object) -> None:
    """Every named field of the engine's record is the value rebuilt here."""

    for name, value in expected.items():
        if getattr(claimed, name) != value:
            raise _fail(f"outcome_contradicted:{what}:{name}")


class _Claims:
    """One ledger of the outcome in its own order: each record must be the one expected next, and none may be left."""

    def __init__(self, records: Iterable[object], what: str) -> None:
        self.records, self.what, self.used = tuple(records), what, 0

    def next(self) -> object | None:
        return self.records[self.used] if self.used < len(self.records) else None

    def take(self) -> object:
        record = self.next()
        if record is None:
            raise _fail(f"outcome_contradicted:{self.what}:missing")
        self.used += 1
        return record

    def finish(self) -> None:
        if self.used != len(self.records):
            raise _fail(f"outcome_contradicted:{self.what}:unexpected")


def governed_paper_protective_lifecycle_ledger_rule() -> dict[str, object]:
    """The rule this ledger applies, digest-bound by every evidence.

    The method statements are the position-management rule set v3's own, so the policy artifact and its verifier cannot state
    two different ones.
    """

    stated = ("coordinates", "stop", "reduction", "full_closure", "participation", "request", "splitting_gate")
    return {
        "rule_id": GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_ID,
        "contract_id": GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_CONTRACT_ID,
        "approved_doctrine": "s1_unified_protective_doctrine_adoption_v2 with amendments A1 and A2",
        "position_management_rule_set_digest": POSITION_MANAGEMENT_V3_RULE_SET_DIGEST,
        **{name: POSITION_MANAGEMENT_V3_RULE_SET[name] for name in stated},
        "missed_deadline": POSITION_MANAGEMENT_V3_RULE_SET["missed_deadline"],
        "reconstruction": {
            "inputs": "authenticated_sources_visible_at_each_instant_and_the_refusals_of_the_entry_rules",
            "decisions": "those_of_the_run_that_the_proven_economics_replay_each_order_is_rebuilt_from_its_decision_the_unit_"
            "and_the_position",
            "risk_states": "the_ladder_and_the_system_state_readings_of_the_same_re_run_given_by_the_caller_and_named_by_the_"
            "evidence",
            "protective_authority": "the_proven_dec1_authority_and_revocations_of_the_sources_asked_at_each_exit_and_at_each_"
            "fill_a_schedule_that_states_another_window_has_no_ledger",
            "engine_records": "each_one_equals_the_expected_next_one_and_none_is_left_over",
            "arithmetic": "own_arithmetic_none_shared_with_the_engine",
            "contradiction": "no_ledger_exists_over_the_outcome",
            "position": "anchor_less_closed_differs_from_the_stated_position_position_unproven_no_child_no_new_anchor",
        },
        "coordinates_of_one_nanosecond": [FUNDING, BEFORE, FILL, AFTER, DEADLINES],
        "nonurgent_coordinates": [
            "a_book_becomes_visible",
            "a_trigger_acts_in_that_transition",
            "a_refused_or_book_rejected_child_may_recur",
        ],
        "liquidity_state": "no_authorized_producer_the_lower_rate_applies",
        "plan": "derived_from_the_ladder_and_readings_of_the_same_re_run_or_marked_as_not_derived",
        "integrity_halt": {
            "from": "the_earliest_proven_integrity_trigger",
            "duties": [{"duty": duty, "represented": done, "holds": holds} for duty, done, holds in _HALT_DUTIES],
        },
    }


GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE = governed_paper_protective_lifecycle_ledger_rule()
GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_DIGEST = edge_sha256_text(
    edge_canonical_json(GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE)
)


# --- the fill model, recomputed -----------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Quote:
    """What the accepted fill model does with one request against one book: a rejection reason, or the fill. ``stated`` holds
    the market facts of ``_QUOTED`` as the engine's record of it must state them."""

    reason: str
    stated: dict[str, str | None]
    mid: Fraction = _ZERO
    visible: Fraction = _ZERO
    most: Fraction = _ZERO
    slippage_bps: Fraction = _ZERO
    filled: Fraction = _ZERO
    price: Fraction = _ZERO
    fee: Fraction = _ZERO


def _quote(
    policy: HistoricalExecutionEconomicsPolicy,
    book: GovernedPaperProtectiveBook,
    side: HistoricalExecutionSide,
    requested: Fraction,
) -> _Quote:
    """EX-13 from the authenticated book and the admitted policy, in this module's own arithmetic."""

    stated: dict[str, str | None] = dict.fromkeys(_QUOTED)

    def state(**amounts: Fraction) -> None:
        stated.update({name: _render(amount) for name, amount in amounts.items()})

    if min(book.bid, book.ask) <= 0 or min(book.bid_quantity, book.ask_quantity) < 0:
        return _Quote("book_invalid", stated)
    state(best_bid_price=book.bid, best_ask_price=book.ask)
    if book.ask <= book.bid:
        return _Quote("book_crossed", stated)
    mid = (book.ask + book.bid) / 2
    half_spread_bps = (book.ask - mid) * _BPS / mid
    state(mid_price=mid, spread_bps=2 * half_spread_bps, half_spread_bps=half_spread_bps)
    if 2 * half_spread_bps > Fraction(policy.max_spread_bps):
        return _Quote("spread_exceeds_max", stated)
    visible = book.ask_quantity if side is _BUY else book.bid_quantity
    state(side_visible_quantity=visible)
    if visible == 0:
        return _Quote("insufficient_depth", stated)
    most = _on_grid(Fraction(policy.visible_depth_cap_fraction) * visible)
    state(max_executable_quantity=most)
    filled = _on_grid(min(requested, most))
    if filled <= 0:
        return _Quote("insufficient_depth", stated)
    participation = filled * 100 / visible
    impact_bps = Fraction(policy.impact_coefficient_bps_per_participation_pct) * participation
    slippage_bps = max(Fraction(policy.slippage_floor_bps), half_spread_bps + impact_bps)
    state(participation_pct=participation, impact_bps=impact_bps, effective_slippage_bps=slippage_bps)
    adverse = 1 if side is _BUY else -1
    quantized = historical_execution_quantize_price(mid + adverse * mid * slippage_bps / _BPS)
    if quantized is None:
        raise _fail("value_unrepresentable")
    price = quantized[0]
    if price <= 0:
        return _Quote("fill_price_non_positive", stated)
    fee = filled * price * Fraction(policy.taker_fee_bps) / _BPS
    return _Quote("", stated, mid, visible, most, slippage_bps, filled, price, fee)


def _executed(quote: _Quote, requested: Fraction) -> tuple[HistoricalExecutionFillOutcome, str]:
    if quote.filled == requested:
        return _OUTCOME.FILLED, "filled"
    return _OUTCOME.PARTIALLY_FILLED, "visible_depth_cap_partial_remainder_cancelled"


# --- the state of the walk ------------------------------------------------------------------------------------------------------


@dataclass
class _Reference:
    """One PI-2 reference in exact form, beside the record that shows it."""

    started: int
    parents: tuple[Fraction, ...]
    adv: Fraction | None
    record: GovernedPaperLifecycleReference


@dataclass
class _Open:
    """One open obligation of the schedule."""

    kind: HistoricalProtectiveObligationKind
    identity: str
    claimed_identity: str
    proof: str
    opened: int
    coordinate: str
    deadline: int | None


@dataclass
class _V1Obligation:
    """The excursion's one v1 obligation: its triggers, its attempts, and the instant its next attempt may be sent."""

    identity: str
    claimed_identity: str
    exit_class: str
    created: int
    triggers: list[HistoricalExecutionProtectiveTrigger]
    claimed_attempts: list[str] = field(default_factory=list)
    resume: int | None = None


@dataclass(frozen=True)
class _Order:
    """One order of the run, with the engine's one record of its outcome and that record's place in its ledger."""

    claimed: HistoricalExecutionFill
    place: int
    digest: str  # of the decision intent, the v1 attempt or the v2 child
    decision: str  # the digest of its decision, or the engine's id of the obligation it serves
    side: HistoricalExecutionSide
    requested: Fraction


@dataclass(frozen=True)
class _Flight:
    """The one order in flight, and the book that resolves it (None: no eligible one before the horizon)."""

    order: _Order
    book: GovernedPaperProtectiveBook | None
    intent: HistoricalExecutionIntent | None = None  # of a decision
    exit: GovernedPaperLifecycleExit | None = None  # of a protective exit
    kind: HistoricalProtectiveObligationKind | None = None  # the v2 obligation it serves
    decision_mid: Fraction | None = None


class _Excursion:
    """One excursion's own state and its event chain (internal; every record it emits is frozen)."""

    def __init__(  # noqa: PLR0913 - what the opening fill fixes
        self,
        *,
        position_id: str,
        claimed: HistoricalExecutionExcursionProtection,
        intent_id: str,
        fill_digest: str,
        sign: int,
        opened: int,
        quantity: Fraction,
        basis: Fraction,
        reading: HistoricalOhlcAtrReading,
        next_mark: int,
    ) -> None:
        self.position_id, self.intent_id, self.fill_digest = position_id, intent_id, fill_digest
        self.claimed = claimed  # the engine's own record of it, whose ids its other records name
        self.sign, self.opened, self.basis, self.reading = sign, opened, basis, reading
        self.quantity = quantity  # rebuilt from the verified fills
        self.stated = quantity  # the position the outcome's own transitions state
        self.proven, self.doubt = True, ""  # what first unproved the position, until its event is written
        self.history: list[list[object]] = []
        self.favourable, self.favourable_mark, self.next_mark = basis, None, next_mark  # type: ignore[var-annotated]
        self.stop = _ZERO
        self.shown: tuple[tuple[int, Fraction, Fraction], Fraction] | None = None
        self.steps = 0
        self.v1: _V1Obligation | None = None
        self.schedule_id = self.claimed_schedule_id = self.anchor_digest = ""
        self.claimed_events = 0
        self.anchor: int | None = None
        self.anchor_quantity = self.closed = self.consumed = _ZERO
        self.closure_start: tuple[int, Fraction, Fraction] | None = None  # t_full, C_full, Q_full
        # False where a fill of the nanosecond has no order against the proof that anchored, or started the closure.
        self.anchor_settled = self.closure_settled = True
        self.references: list[_Reference] = []
        self.obligations: dict[HistoricalProtectiveObligationKind, _Open] = {}
        self.counted: list[GovernedPaperLifecycleCountedFill] = []
        self.satisfied: set[HistoricalProtectiveObligationKind] = set()
        self.judged: dict[HistoricalProtectiveObligationKind, GovernedPaperUnfulfilledObligation | None] = {}
        self.recorded: set[HistoricalProtectiveObligationKind] = set()
        self.child_resume: int | None = None
        self.child_after = -1
        self.refused_remainder: Fraction | None = None
        self.book_rejected_exit = ""  # the latest resolved child when a book rejected it
        self.realized = self.fees = self.funding = _ZERO
        self.claimed_exit_fills: list[str] = []
        self.claimed_fees: list[str] = []
        self.claimed_funding: list[str] = []
        self.events: list[GovernedPaperLifecycleEvent] = []

    @property
    def closing_side(self) -> HistoricalExecutionSide:
        return _SELL if self.sign > 0 else _BUY

    @property
    def remaining(self) -> Fraction:
        """The position; the larger of the two answers where they disagree."""

        return max(self.quantity, self.stated)

    @property
    def position(self) -> Fraction:
        """The signed position the outcome states."""

        return self.sign * self.stated

    def is_open(self, kinds: Iterable[HistoricalProtectiveObligationKind]) -> bool:
        return any(kind in self.obligations for kind in kinds)

    def append(
        self,
        kind: GovernedPaperLifecycleEventKind,
        time_ns: int,
        coordinate: str,
        content: GovernedPaperLifecycleContent,
    ) -> None:
        seed = GovernedPaperLifecycleEvent(
            sequence=len(self.events),
            kind=kind,
            time_ns=time_ns,
            coordinate=coordinate,
            closed_quantity=_render(self.closed),
            consumed_quantity=_render(self.consumed),
            remaining_quantity=_render(self.remaining),
            content=content,
            previous_event_digest=self.events[-1].event_digest if self.events else self.position_id,
            event_digest="",
        )
        self.events.append(replace(seed, event_digest=edge_payload_digest(_to_payload(seed), "event_digest")))


# --- the walk -------------------------------------------------------------------------------------------------------------------


class _Walk:
    """One pass over an evaluation, nanosecond by nanosecond (internal)."""

    def __init__(
        self, sources: GovernedPaperProtectiveSources, outcome: HistoricalExecutionGovernedPaperOutcome
    ) -> None:
        self.sources, self.outcome = sources, outcome
        self.horizon = sources.horizon_ns
        policy, management, method = sources.policy, sources.management_policy, sources.method
        self.latency, self.staleness = policy.latency_ns, policy.max_mark_staleness_ns
        self.atr_multiple = Fraction(management.stop_atr_multiple)
        self.initial_fraction = Fraction(management.initial_stop_fraction)
        self.tightening = Fraction(management.stop_tightening_factor)
        self.tightening_ns = management.stop_tightening_period_ns
        self.max_hold_ns = management.max_hold_ns
        self.half = Fraction(method.reduction_fraction)
        self.rate = Fraction(method.participation_rate_crisis_or_unknown)
        self.split_ratio = Fraction(method.splitting_parent_ratio)
        self.volume_ratio = Fraction(method.market_volume_parent_ratio)
        self.depth_fraction = Fraction(method.request_depth_fraction)
        self.method = method
        self.spans = {  # from its trigger to the deadline of each kind; KS2_REDUCE has none (RD-3)
            _KIND.KS4_FLATTEN: 0,
            _KIND.SS4_FLATTEN: 0,
            _KIND.KS3_CLOSE: method.kill_switch_3_deadline_ns,
            _KIND.SS3_CLOSE: method.system_state_3_deadline_ns,
            _KIND.SS2_REDUCE: method.system_state_2_reduction_period_ns,
        }
        schedule = outcome.schedule
        plan = schedule.protective_plan
        if plan is None:  # pragma: no cover - a schedule v11 carries its plan
            raise _fail("outcome_needs_the_schedule_v11_re_run")
        self.authorities = tuple(  # the proven ones, never the schedule's
            (item.window_start_ns, item.window_end_ns, item.authority_digest) for item in sources.protective_windows
        )
        self.flatten = tuple(
            (item.window_start_ns, item.window_end_ns, item.authority_digest) for item in schedule.flatten_windows
        )
        self.triggers = plan.triggers
        self.trigger_times = [item.time_ns for item in plan.triggers]
        self.states = plan.state_steps
        self.state_times = [(item.time_ns, item.order is not _ORDER.BEFORE_FILLS) for item in plan.state_steps]
        self.late_instants = {item.time_ns for item in plan.triggers if item.order is not _ORDER.BEFORE_FILLS} | {
            time_ns for time_ns, follows in self.state_times if follows
        }
        self.decision_instants = [item.decision_time_ns for item in sources.decisions]
        self.orders = {item.intent_id: (place, item) for place, item in enumerate(outcome.fills)}
        if len(self.orders) != len(outcome.fills):
            raise _fail("outcome_contradicted:order:duplicate")
        self.agreed_orders = 0
        self.ledgers: list[_Claims] = []
        self.intents = self._claims(outcome.intents, "intent")
        self.transitions = self._claims(outcome.position_transitions, "transition")
        self.fee_cashflows = self._claims(outcome.fee_cashflows, "fee")
        self.funding = self._claims(outcome.funding_cashflows, "funding")
        self.valuations = self._claims(outcome.valuations, "valuation")
        self.trades = self._claims(outcome.trades, "trade")
        self.protections = self._claims(outcome.excursion_protections, "protection")
        self.v1_obligations = self._claims(outcome.protective_obligations, "v1_obligation")
        self.attempts = self._claims(outcome.protective_attempts, "attempt")
        self.children = self._claims(outcome.protective_children, "child")
        self.steps = self._claims(outcome.stop_steps, "stop_step")
        self.schedule_events = self._claims(outcome.protective_schedule_events, "schedule_event")
        self.identities: set[str] = set()  # the engine's own ids seen so far
        self.pending_intent: HistoricalExecutionIntent | None = None
        self.halt = schedule.exposure_halt_from_ns
        self.realized = self.fees = self.funded = _ZERO  # over every excursion
        self.settlements = {item.liability_ns: item for item in sources.settlements}
        self.books, self.book_times = sources.books, sources.book_instants
        self.mark_index = 0
        self.mark: GovernedPaperProtectiveMark | None = None  # the latest visible one by event time, then sequence
        self.flight: _Flight | None = None
        self.waiting_until = -1  # a decision intent without an eligible book holds its place until here
        self.pause: tuple[str, int | None] | None = None  # the latest impact pause: its fill, and its end if known
        self.child_count = 0
        self.excursion: _Excursion | None = None
        self.closed: list[GovernedPaperLifecycleExcursion] = []
        self.now = sources.start_ns
        instants = {
            *self.decision_instants,
            *self.book_times,
            *(item.visible_ns for item in sources.marks),
            *self.trigger_times,
            *(time_ns for time_ns, _ in self.state_times),
            *(start for start, _, _ in (*self.authorities, *self.flatten)),
            *self.settlements,
            *range((sources.start_ns // _DAY_NS + 1) * _DAY_NS, self.horizon, _DAY_NS),
        }
        self.instants = [item for item in instants if sources.start_ns <= item < self.horizon]
        self.known = set(self.instants)
        heapq.heapify(self.instants)

    def _claims(self, records: Iterable[object], what: str) -> _Claims:
        self.ledgers.append(_Claims(records, what))
        return self.ledgers[-1]

    def run(self) -> tuple[GovernedPaperLifecycleExcursion, ...]:
        start = self.sources.start_ns
        self._value(HistoricalExecutionValuationKind.INITIAL, start)
        while self.instants:
            self.now = heapq.heappop(self.instants)
            self._nanosecond(self.now)
            if self.now % _DAY_NS == 0 and self.now != start:
                self._value(HistoricalExecutionValuationKind.UTC_DAY_BOUNDARY, self.now)
        self._end()
        for claims in self.ledgers:
            claims.finish()
        if self.agreed_orders != len(self.orders):
            raise _fail("outcome_contradicted:order:unexpected")
        return tuple(self.closed)

    def _wake(self, time_ns: int) -> None:
        if self.now < time_ns < self.horizon and time_ns not in self.known:
            self.known.add(time_ns)
            heapq.heappush(self.instants, time_ns)

    def _see_marks(self, now: int) -> None:
        marks = self.sources.marks
        while self.mark_index < len(marks) and marks[self.mark_index].visible_ns <= now:
            mark, best = marks[self.mark_index], self.mark
            self.mark_index += 1
            if best is None or (mark.event_time_ns, mark.sequence_id) > (best.event_time_ns, best.sequence_id):
                self.mark = mark

    def _nanosecond(self, now: int) -> None:
        self._see_marks(now)
        excursion = self.excursion
        if excursion is not None:
            self._judge_before(excursion, now)
            self._settle(excursion, now)
            self._transition(excursion, now, BEFORE)
        self._decide(now)
        flight = self.flight
        resolves = flight is not None and flight.book is not None and flight.book.visible_ns == now
        closing = self._resolve(now) if resolves else None
        excursion = self.excursion
        if excursion is None:
            return
        if resolves or now in self.late_instants:
            self._transition(excursion, now, AFTER)
        self._record_deadlines(excursion, now)
        if excursion.stated == 0:
            if excursion.quantity != 0 or not excursion.proven:
                raise _fail("outcome_contradicted:position:zero_not_verified")
            self._finish(excursion, now, closing)

    # -- readings --

    def _covering(self, windows: tuple[tuple[int, int, str], ...], time_ns: int) -> str:
        """The authority of the window that covers ``time_ns``, or "" when none does."""

        return next((digest for start, end, digest in windows if start <= time_ns < end), "")

    def _next_start(self, time_ns: int, *, both: bool) -> int | None:
        """The next instant a refused exit may recur: a DEC-1 window starts, and for ``both`` the flatten window with it
        covers that instant (EX-16)."""

        starts = {start for start, _, _ in (*self.authorities, *(self.flatten if both else ())) if start > time_ns}
        for start in sorted(starts):
            if not both or (self._covering(self.authorities, start) and self._covering(self.flatten, start)):
                return start if start < self.horizon else None
        return None

    def _fresh_mark(self, now: int) -> GovernedPaperProtectiveMark | None:
        mark = self.mark
        return None if mark is None or now - mark.event_time_ns > self.staleness or mark.price <= 0 else mark

    def _levels(self, now: int, coordinate: str) -> tuple[int, int]:
        """The proven lower bounds acting at one transition: those of a step at that very coordinate, or what the latest
        one left proven."""

        at = (now, coordinate == AFTER)
        index = bisect.bisect_right(self.state_times, at) - 1
        if index < 0:
            return 0, 0
        step = self.states[index]
        if self.state_times[index] == at:
            return step.kill_switch_acting, step.system_state_acting
        return step.kill_switch_after, step.system_state_after

    def _busy(self, now: int) -> bool:
        return self.flight is not None or now < self.waiting_until

    def _eligible_book(
        self, sent: int, boundary: int, expiry: int | None
    ) -> tuple[GovernedPaperProtectiveBook | None, str]:
        """EX-11: the first book observed after ``sent`` that is visible no earlier than the admitted latency allows."""

        for index in range(bisect.bisect_left(self.book_times, sent + self.latency), len(self.books)):
            book = self.books[index]
            if book.event_time_ns <= sent:
                continue
            if expiry is not None and book.visible_ns - sent > expiry:
                return None, "execution_delay_expired"
            return (None, "execution_window_closed") if book.visible_ns >= boundary else (book, "")
        return None, "no_eligible_book_observation"

    def _value(self, kind: HistoricalExecutionValuationKind, now: int, trigger: str | None = None) -> dict[str, object]:
        """The engine's valuation of one instant: the position at its latest fresh mark and the exact equity identity.
        Where the position is unproven the engine speaks of its own, which nothing verifies."""

        excursion, mark = self.excursion, None
        realized, fees, funded = self.realized, self.fees, self.funded
        position = unrealized = _ZERO
        if excursion is not None:
            realized, fees, funded = realized + excursion.realized, fees + excursion.fees, funded + excursion.funding
            position = excursion.position
        if excursion is not None and position != 0:
            mark = self._fresh_mark(now)
            if mark is None:
                raise _fail("outcome_contradicted:valuation:not_computable")
            unrealized = position * (mark.price - excursion.basis)
        state: dict[str, object] = {
            "position_quantity": _render(position),
            "average_entry_price": None if excursion is None or position == 0 else _render(excursion.basis),
            "cumulative_realized_gross_pnl": _render(realized),
            "cumulative_fees": _render(fees),
            "cumulative_funding": _render(funded),
            "unrealized_pnl": _render(unrealized),
            "equity": _render(Fraction(self.sources.policy.initial_equity) + realized - fees + funded + unrealized),
        }
        sequence = self.valuations.used
        claimed = self.valuations.take()
        if excursion is None or excursion.proven:
            _agree(
                claimed,
                "valuation",
                valuation_sequence=sequence,
                valuation_kind=kind,
                time_ns=now,
                trigger_digest=trigger,
                mark_record_digest=None if mark is None else mark.record_digest,
                mark_price=None if mark is None else _render(mark.price),
                **state,
            )
        return state

    def _request_test(
        self,
        now: int,
        book: GovernedPaperProtectiveBook | None,
        side: HistoricalExecutionSide,
        requested: Fraction | None,
    ) -> GovernedPaperLifecycleRequestTest:
        """Limits (a) and (b) of EX-9 at ``now`` against ``book``, from the accepted depth and CTR readings."""

        depth = None if book is None else self.sources.visible_depth(now, book, side)
        ctr = self.sources.ctr_reading(now)
        visible = None if depth is None or depth.depth is None else Fraction(depth.depth)
        exact = depth is not None and depth.exact
        bound = None
        if visible is not None:
            if ctr.available and ctr.alpha is not None:
                bound = self.depth_fraction * Fraction(ctr.alpha) * visible
            elif exact and visible == 0:
                bound = _ZERO  # two percent of nothing, whatever the CTR is
        status = ""
        if requested is not None:
            status = "BLOCKED"
            if bound is not None and requested < bound:
                status = "PASS"
            elif visible is not None and exact:
                # The depth is complete, so a proven bound is the bound itself. An unproven CTR can only lower it from here.
                highest = self.depth_fraction * visible if bound is None else bound
                status = "FAIL" if requested >= highest else "BLOCKED"
        return GovernedPaperLifecycleRequestTest(
            time_ns=now,
            book_record_digest=None if book is None else book.record_digest,
            depth=None if visible is None else str(visible),
            depth_exact=exact,
            depth_reason="no_order_book_visible" if depth is None else depth.reason,
            cancel_count=ctr.cancel_count,
            trade_count=ctr.trade_count,
            alpha=ctr.alpha,
            ctr_reason=ctr.reason,
            ctr_qualification_digest=self.sources.ctr_digests[0] if self.sources.ctr_digests else "",
            bound=None if bound is None else str(bound),
            most=None if bound is None else _render(_strictly_below(bound)),
            status=status,
        )

    def _above(self, parents: tuple[Fraction, ...], adv: Fraction | None, ratio: Fraction) -> _GATE:
        """One strict 1/100 or 1/20 test of EX-10 on a reference's own pair. Two possible parents are no proven one."""

        if adv is None or len(parents) != 1:
            return _GATE.UNPROVEN
        return _GATE.APPLIES if parents[0] > adv * ratio else _GATE.DOES_NOT_APPLY

    def _participation(self, excursion: _Excursion, now: int, needed: Fraction) -> list[GovernedPaperLifecycleCap]:
        """P-A and P-B of every started reference at ``now`` against the one shared consumption (PI-2 to PI-6)."""

        found = []
        for reference in excursion.references:
            started, adv = reference.started, reference.adv
            status, allowed = _CAP.DOES_NOT_APPLY, None
            evidence = [("rate", str(self.rate)), ("consumed", str(excursion.consumed))]
            if _KIND.KS3_CLOSE in excursion.obligations:
                status = _CAP.UNPROVEN
                if adv is not None:
                    accrued = self.rate * adv * (now - started) / _DAY_NS
                    evidence.append(("accrued", str(accrued)))
                    status, allowed = self._against(accrued - excursion.consumed, needed)
            found.append(GovernedPaperLifecycleCap("P_A", started, status, allowed, tuple(evidence)))
            status, allowed = _CAP.DOES_NOT_APPLY, None
            evidence = [("rate", str(self.rate)), ("consumed", str(excursion.consumed))]
            if reference.record.market_volume_test is _GATE.UNPROVEN:
                status = _CAP.UNPROVEN
            elif reference.record.market_volume_test is _GATE.APPLIES:
                volume = self.sources.market_volume(started, now)
                evidence += [("market_volume", volume.quantity or ""), ("market_volume_reason", volume.reason)]
                evidence.append(("market_volume_reading_digest", volume.reading_digest))
                status = _CAP.UNPROVEN
                if volume.available and volume.quantity is not None:
                    accrued = self.rate * Fraction(volume.quantity)
                    evidence.append(("accrued", str(accrued)))
                    status, allowed = self._against(accrued - excursion.consumed, needed)
            found.append(GovernedPaperLifecycleCap("P_B", started, status, allowed, tuple(evidence)))
        return found

    def _against(self, left: Fraction, needed: Fraction) -> tuple[GovernedPaperLifecycleCapStatus, str]:
        most = max(_ZERO, left)
        return (_CAP.BINDS if most < needed else _CAP.ALLOWS_ENOUGH), str(most)

    def _size_cap(self, test: GovernedPaperLifecycleRequestTest, needed: Fraction) -> GovernedPaperLifecycleCap:
        """The strict request bound as a cap on a nonurgent child: the largest request that passes it.

        A depth that is only a lower bound proves what it already allows, and nothing about more.
        """

        status, allowed = _CAP.UNPROVEN, None
        if test.most is not None and (test.depth_exact or Fraction(test.most) >= needed):
            status, allowed = self._against(Fraction(test.most), needed)
        return GovernedPaperLifecycleCap("REQUEST_BOUND", None, status, allowed, ())

    # -- the entry side: which orders the run decided --

    def _new(self, identity: str | None, what: str) -> str:
        """One of the engine's own ids at its first use; the links between its records hang on them."""

        if not identity or identity in self.identities:
            raise _fail(f"outcome_contradicted:{what}:identity")
        self.identities.add(identity)
        return identity

    def _order(
        self, order_id: str, digest: str, decision: str, side: HistoricalExecutionSide, requested: Fraction
    ) -> _Order:
        place, claimed = self.orders.get(self._new(order_id, "order"), (0, None))
        if claimed is None:
            raise _fail("outcome_contradicted:order:missing")
        return _Order(claimed, place, digest, decision, side, requested)

    def _agree_order(
        self,
        order: _Order,
        outcome: HistoricalExecutionFillOutcome,
        reason: str,
        book: GovernedPaperProtectiveBook | None = None,
        quote: _Quote | None = None,
        *,
        modelled: bool = True,
    ) -> None:
        """The engine's complete record of one outcome, in the order the outcomes fall. Without a book the order was refused
        at its own instant or met none; a rejection fills nothing and costs nothing. A protective order that is not
        ``modelled`` was refused by an admission or is still pending: nothing of its request was cancelled (EX-6, EX-14)."""

        if order.place != self.agreed_orders:
            raise _fail("outcome_contradicted:order:out_of_sequence")
        self.agreed_orders += 1
        executed = quote is not None and outcome is not _OUTCOME.REJECTED
        filled = quote.filled if quote is not None and executed else _ZERO
        cancelled = order.requested - filled if modelled else _ZERO
        _agree(
            order.claimed,
            "fill",
            intent_digest=order.digest,
            decision_digest=order.decision,
            outcome=outcome,
            reason=reason,
            side=order.side,
            requested_quantity=_render(order.requested),
            filled_quantity=_render(filled),
            cancelled_quantity=_render(cancelled),
            fill_ratio=_render(filled / order.requested),
            book_record_digest=None if book is None else book.record_digest,
            book_event_time_ns=None if book is None else book.event_time_ns,
            execution_time_ns=None if book is None else book.visible_ns,
            fill_price=_render(quote.price) if quote is not None and executed else None,
            fill_notional=_render(quote.price * filled) if quote is not None and executed else None,
            **(dict.fromkeys(_QUOTED) if quote is None else quote.stated),
        )

    def _decide(self, now: int) -> None:
        """The run's decision at this instant: its order takes the position to the target, and a reversal only closes. Where
        the position is there already, no order exists."""

        index = bisect.bisect_right(self.decision_instants, now)
        if not index or self.decision_instants[index - 1] != now:
            return
        decision = self.sources.decisions[index - 1]
        position = _ZERO if self.excursion is None else self.excursion.position
        target = _DIRECTION[decision.resulting_direction] * self.sources.unit_quantity
        reversal = position * target < 0
        delta = -position if reversal else target - position
        if delta == 0:
            return
        side, action = (_BUY, _ACTION.BUY) if delta > 0 else (_SELL, _ACTION.SELL)
        if position != 0 and position + delta == 0:
            action = _closing_action(position)
        intent: HistoricalExecutionIntent = self.intents.take()  # type: ignore[assignment]
        _agree(
            intent,
            "intent",
            decision_sequence=decision.decision_sequence,
            decision_digest=decision.decision_digest,
            decision_time_ns=now,
            resulting_direction=decision.resulting_direction,
            target_quantity=_render(target),
            actual_quantity=_render(position),
            delta_quantity=_render(delta),
            requested_quantity=_render(abs(delta)),
            action=action,
            side=side,
            close_only_clamped=reversal,
            earliest_execution_time_ns=now + self.latency,
        )
        order = self._order(intent.intent_id, intent.intent_digest, decision.decision_digest, side, abs(delta))
        if order.claimed.outcome is _OUTCOME.REJECTED and order.claimed.execution_time_ns is None:
            self._agree_order(
                order, _OUTCOME.REJECTED, order.claimed.reason
            )  # by an admission rule, at its own instant
            return
        if self.flight is not None:
            raise _fail("outcome_contradicted:order:two_in_flight")
        boundary = self.decision_instants[index] if index < len(self.decision_instants) else self.horizon
        expiry = self.sources.policy.max_execution_delay_ns
        book, reason = self._eligible_book(now, boundary, expiry)
        if book is None:
            self._agree_order(order, _OUTCOME.UNFILLED, reason)
            if index == len(self.decision_instants) and reason != "execution_delay_expired":
                self.pending_intent = intent  # only the evaluation's end left it unfilled
            self.waiting_until = min(now + expiry, boundary)
            self._wake(self.waiting_until)
            return
        self.flight = _Flight(order, book, intent=intent)
        self._wake(book.visible_ns)

    # -- one order resolves --

    def _resolve(self, now: int) -> GovernedPaperLifecycleFill | None:
        """The outcome of the order in flight; the fill when it executed."""

        flight = self.flight
        if flight is None or flight.book is None:  # pragma: no cover - asked only where an order resolves
            return None
        self.flight = None
        order, book, excursion = flight.order, flight.book, self.excursion
        quote = _quote(self.sources.policy, book, order.side, order.requested)
        if flight.exit is not None:
            return self._resolve_exit(flight, flight.exit, book, quote, now)
        claimed = order.claimed
        if quote.reason or claimed.outcome is _OUTCOME.REJECTED:
            refused = claimed.reason if claimed.reason not in _BOOK_REJECTIONS else ""  # by an admission rule
            self._agree_order(order, _OUTCOME.REJECTED, quote.reason or refused, book, quote)
            return None
        self._agree_order(order, *_executed(quote, order.requested), book, quote)
        if excursion is None:
            self._open(flight, book, quote, now)
            return None
        if order.side is not excursion.closing_side:
            raise _fail("outcome_contradicted:decision:exposure_increased")
        fill = self._apply(excursion, order, book, quote, now, shared=False)
        excursion.append(_EVENT.DECISION_FILLED, now, FILL, fill)
        self._after_a_fill(excursion, now, fill)
        return fill

    def _fill_content(
        self, order: _Order, book: GovernedPaperProtectiveBook, quote: _Quote, now: int, gross: Fraction
    ) -> GovernedPaperLifecycleFill:
        filled, price, side = _render(quote.filled), _render(quote.price), order.side.value
        return GovernedPaperLifecycleFill(
            fill_id=_digest("protective_ledger_fill", now, book.record_digest, side, filled, price),
            side=side,
            requested_quantity=_render(order.requested),
            filled_quantity=filled,
            cancelled_quantity=_render(order.requested - quote.filled),
            book_record_digest=book.record_digest,
            mid_price=_render(quote.mid),
            visible_quantity=_render(quote.visible),
            depth_cap_quantity=_render(quote.most),
            slippage_bps=_render(quote.slippage_bps),
            price=price,
            fee=_render(quote.fee),
            realized_gross_pnl=_render(gross),
        )

    def _transitions(self, fill_digest: str) -> list[HistoricalExecutionPositionTransition]:
        """Every transition the outcome states next for one fill; exactly one belongs there."""

        found = []
        while True:
            claimed = self.transitions.next()
            if type(claimed) is not HistoricalExecutionPositionTransition or claimed.fill_digest != fill_digest:
                return found
            self.transitions.take()
            found.append(claimed)

    def _agree_fee(self, claimed: HistoricalExecutionFill, quote: _Quote, now: int) -> str:
        fee = self.fee_cashflows.take()
        _agree(
            fee,
            "fee",
            fill_digest=claimed.fill_digest,
            time_ns=now,
            taker_fee_bps=self.sources.policy.taker_fee_bps,
            fill_notional=claimed.fill_notional,
            fee_amount=_render(quote.fee),
        )
        return fee.fee_digest  # type: ignore[attr-defined]

    def _open(self, flight: _Flight, book: GovernedPaperProtectiveBook, quote: _Quote, now: int) -> None:
        """The opening fill: it fixes B, t_open and the ATR of its decision, and starts the excursion (ST-1)."""

        claimed, intent = flight.order.claimed, flight.intent
        if intent is None or (self.halt is not None and self.halt <= now):
            raise _fail("outcome_contradicted:decision:exposure_increased")
        sign = 1 if flight.order.side is _BUY else -1
        delta = _render(sign * quote.filled)
        management = self.sources.management_policy
        reading = historical_ohlc_wilder_atr(
            self.sources.ohlc_archive,
            interval_ns=management.atr_interval_ns,
            at_ns=intent.decision_time_ns,
            max_bar_age_ns=management.atr_max_bar_age_ns,
        )
        if not reading.available or reading.value is None or reading.window_digest is None:
            raise _fail("outcome_contradicted:decision:opened_without_an_atr")
        claims = self._transitions(claimed.fill_digest)
        if len(claims) != 1:
            raise _fail("outcome_contradicted:transition:opening")
        _agree(
            claims[0],
            "transition",
            transition_kind=HistoricalExecutionTransitionKind.OPEN,
            time_ns=now,
            prior_quantity=_render(_ZERO),
            prior_average_entry_price=None,
            delta_quantity=delta,
            post_quantity=delta,
            post_average_entry_price=_render(quote.price),
            closed_quantity=_render(_ZERO),
            realized_gross_pnl=_render(_ZERO),
        )
        protection: HistoricalExecutionExcursionProtection = self.protections.take()  # type: ignore[assignment]
        self._new(protection.protection_id, "protection")
        self._new(protection.trade_id, "trade")
        excursion = _Excursion(
            position_id=_digest(
                "protective_ledger_position", self.sources.genesis_digest, now, book.record_digest, delta
            ),
            claimed=protection,
            intent_id=intent.intent_id,
            fill_digest=claimed.fill_digest,
            sign=sign,
            opened=now,
            quantity=quote.filled,
            basis=quote.price,
            reading=reading,
            next_mark=self.mark_index,  # a mark visible by now was observed no later than the opening
        )
        excursion.history.append([now, HistoricalExecutionTransitionKind.OPEN.value, delta, delta])
        excursion.fees = quote.fee
        excursion.claimed_fees.append(self._agree_fee(claimed, quote, now))
        atr_distance = self.atr_multiple * reading.value
        initial_distance = self.initial_fraction * quote.price
        width = min(atr_distance, initial_distance)
        excursion.stop = quote.price - sign * width
        self.excursion = excursion
        self._value(HistoricalExecutionValuationKind.FILL, now, claimed.fill_digest)
        for milestone in range(1, self.method.tightening_milestones + 1):
            self._wake(now + milestone * self.tightening_ns)
        self._wake(now + self.max_hold_ns)
        content = GovernedPaperLifecycleOpening(
            direction="LONG" if sign > 0 else "SHORT",
            fill=self._fill_content(flight.order, book, quote, now, _ZERO),
            basis_price=_render(quote.price),
            atr_method_id=reading.method_id,
            atr_interval_ns=reading.interval_ns,
            atr_at_ns=reading.at_ns,
            atr_value=_render(reading.value),
            atr_window_digest=reading.window_digest,
            atr_distance=_render(atr_distance),
            initial_distance=_render(initial_distance),
            normal_width=_render(width),
            max_hold_deadline_ns=now + self.max_hold_ns,
        )
        excursion.append(_EVENT.EXCURSION_OPENED, now, FILL, content)

    def _apply(  # noqa: PLR0913 - one executed close-only order
        self,
        excursion: _Excursion,
        order: _Order,
        book: GovernedPaperProtectiveBook,
        quote: _Quote,
        now: int,
        *,
        shared: bool,
    ) -> GovernedPaperLifecycleFill:
        """One verified close-only fill: the position and the excursion's economics, and C and F once a schedule is open."""

        claimed, filled = order.claimed, quote.filled
        gross = excursion.sign * (quote.price - excursion.basis) * filled
        fill = self._fill_content(order, book, quote, now, gross)
        claims = self._transitions(claimed.fill_digest)
        before, left = excursion.stated, excursion.stated - filled
        delta = _render(-excursion.sign * filled)
        kind = HistoricalExecutionTransitionKind.CLOSE if left == 0 else HistoricalExecutionTransitionKind.REDUCE
        path = (_render(excursion.sign * before), delta, _render(excursion.sign * left))
        stated = [(item.prior_quantity, item.delta_quantity, item.post_quantity) for item in claims]
        if stated == [path]:
            _agree(
                claims[0],
                "transition",
                transition_kind=kind,
                time_ns=now,
                prior_average_entry_price=_render(excursion.basis),
                post_average_entry_price=None if left == 0 else _render(excursion.basis),
                closed_quantity=_render(filled),
                realized_gross_pnl=_render(gross),
            )
            excursion.stated = left
        else:
            if excursion.proven:
                excursion.doubt = f"the_fill_leaves_{path[2]}_the_outcome_states_{[item[2] for item in stated]}"
            excursion.proven = False
            excursion.stated = abs(Fraction(claims[-1].post_quantity)) if claims else before
        excursion.quantity -= filled
        excursion.realized += gross
        excursion.fees += quote.fee
        excursion.claimed_exit_fills.append(claimed.fill_digest)
        excursion.claimed_fees.append(self._agree_fee(claimed, quote, now))
        excursion.history.append([now, kind.value, delta, _render(excursion.sign * excursion.quantity)])
        self._value(HistoricalExecutionValuationKind.FILL, now, claimed.fill_digest)
        if excursion.anchor is not None:
            excursion.closed += filled
            excursion.consumed += filled if shared else _ZERO
            excursion.counted.append(GovernedPaperLifecycleCountedFill(fill.fill_id, now, fill.filled_quantity, shared))
        return fill

    def _after_a_fill(self, excursion: _Excursion, now: int, fill: GovernedPaperLifecycleFill) -> None:
        if excursion.doubt:
            excursion.append(
                _EVENT.POSITION_UNPROVEN, now, FILL, GovernedPaperLifecycleNote(fill.fill_id, excursion.doubt)
            )
            excursion.doubt = ""
        self._satisfied(excursion, now, FILL)

    def _satisfied(self, excursion: _Excursion, now: int, coordinate: str) -> None:
        """OB-1: every open reduction whose final target the verified fills have reached. It discharges nothing. A reduction
        is only ever open on an anchor whose order is proven: under an integrity proof every one is covered."""

        if not excursion.proven or excursion.closed < self.half * excursion.anchor_quantity:
            return
        for kind in HISTORICAL_PROTECTIVE_REDUCTION_KINDS:
            obligation = excursion.obligations.get(kind)
            if obligation is not None and kind not in excursion.satisfied:
                excursion.satisfied.add(kind)
                note = GovernedPaperLifecycleNote(obligation.identity, "half_of_the_anchor_quantity_is_closed")
                excursion.append(_EVENT.REDUCTION_SATISFIED, now, coordinate, note)

    def _settle(self, excursion: _Excursion, now: int) -> None:
        settlement = self.settlements.get(now)
        if settlement is None:
            return
        mark = self._fresh_mark(now)
        if mark is None or settlement.visible_ns is None:
            raise _fail("outcome_contradicted:funding:not_computable")
        position = excursion.position
        cashflow = -position * mark.price * settlement.rate
        content = GovernedPaperLifecycleFunding(
            funding_record_digest=settlement.record_digest,
            funding_rate=_render(settlement.rate),
            mark_record_digest=mark.record_digest,
            mark_price=_render(mark.price),
            position_quantity=_render(position),
            cashflow=_render(cashflow),
        )
        claimed = self.funding.take()
        _agree(
            claimed,
            "funding",
            funding_record_digest=content.funding_record_digest,
            funding_series_id=self.sources.economics.funding_series_id,
            funding_sequence_id=settlement.sequence_id,
            funding_event_time_ns=now - self.sources.policy.funding_interval_ns,
            liability_time_ns=now,
            funding_rate=content.funding_rate,
            position_quantity=content.position_quantity,
            mark_record_digest=content.mark_record_digest,
            mark_price=content.mark_price,
            funding_notional=_render(abs(position) * mark.price),
            cashflow_amount=content.cashflow,
        )
        excursion.funding += cashflow
        excursion.claimed_funding.append(claimed.cashflow_digest)  # type: ignore[attr-defined]
        self._value(HistoricalExecutionValuationKind.FUNDING_SETTLEMENT, now, excursion.claimed_funding[-1])
        excursion.append(_EVENT.FUNDING_SETTLED, now, FUNDING, content)

    # -- one protective transition --

    def _transition(self, excursion: _Excursion, now: int, coordinate: str) -> None:
        """CO-4: the v1 rules, then the new triggers, then at most one v2 child."""

        if excursion.stated == 0:
            return
        self._v1_rules(excursion, now, coordinate)
        for trigger in self._acting(excursion, now, coordinate):
            self._trigger(excursion, trigger, now, coordinate)
        if excursion.v1 is not None or not excursion.obligations or not excursion.proven:
            return
        if excursion.is_open(HISTORICAL_PROTECTIVE_INTEGRITY_KINDS):
            self._integrity_child(excursion, now, coordinate)
        else:
            self._nonurgent_child(excursion, now, coordinate)

    def _stop(self, excursion: _Excursion, now: int, coordinate: str) -> int:
        """ST-2 to ST-10 at one evaluation; returns the milestone. The effective stop is one-way."""

        sign, basis, marks = excursion.sign, excursion.basis, self.sources.marks
        while excursion.next_mark < len(marks) and marks[excursion.next_mark].visible_ns <= now:
            mark = marks[excursion.next_mark]
            excursion.next_mark += 1
            fresh = excursion.opened < mark.event_time_ns and now - mark.event_time_ns <= self.staleness
            if fresh and mark.price > 0 and sign * mark.price > sign * excursion.favourable:
                excursion.favourable, excursion.favourable_mark = mark.price, mark.record_digest
        milestone = min(self.method.tightening_milestones, (now - excursion.opened) // self.tightening_ns)
        atr_distance = self.atr_multiple * excursion.reading.value  # type: ignore[operator]
        initial = self.initial_fraction * basis
        decayed = atr_distance * self.tightening**milestone
        kill_switch, system_state = self._levels(now, coordinate)
        factors = [Fraction(1)]
        if kill_switch >= self.method.kill_switch_width_level:
            factors.append(Fraction(self.method.kill_switch_width_factor))
        if system_state == 1:
            factors.append(Fraction(self.method.system_state_1_width_factor))
        elif system_state > 1:
            factors.append(Fraction(self.method.system_state_2_width_factor))
        width = min(decayed, *(min(atr_distance, initial) * factor for factor in factors))
        levels = [basis - sign * initial, basis - sign * decayed, excursion.favourable - sign * width]
        excursion.stop = sign * max(sign * item for item in (excursion.stop, *levels))
        moved = (milestone, excursion.favourable, excursion.stop)
        if excursion.shown is None or excursion.shown[0] != moved or width < excursion.shown[1]:
            excursion.shown = (moved, width)
            content = GovernedPaperLifecycleStop(
                milestone=milestone,
                kill_switch_level=kill_switch,
                system_state_level=system_state,
                favourable_price=_render(excursion.favourable),
                favourable_mark_digest=excursion.favourable_mark,
                width=_render(width),
                initial_stop_price=_render(levels[0]),
                atr_stop_price=_render(levels[1]),
                trailing_stop_price=_render(levels[2]),
                stop_price=_render(excursion.stop),
            )
            _agree(
                self.steps.take(),
                "stop_step",
                protection_id=excursion.claimed.protection_id,
                step_sequence=excursion.steps,
                time_ns=now,
                transition=coordinate,
                stop_width=content.width,
                **{item.name: getattr(content, item.name) for item in fields(content) if item.name != "width"},
            )
            excursion.steps += 1
            excursion.append(_EVENT.STOP_STEP, now, coordinate, content)
        return milestone

    def _v1_rules(self, excursion: _Excursion, now: int, coordinate: str) -> None:
        """MAX_HOLD and STOP, then at most one attempt of their one obligation for the whole position."""

        found: list[HistoricalExecutionProtectiveTrigger] = []
        obligation = excursion.v1
        due = excursion.opened + self.max_hold_ns
        if now >= due and (
            obligation is None or all(item.trigger_kind is not _V1.MAX_HOLD for item in obligation.triggers)
        ):
            found.append(HistoricalExecutionProtectiveTrigger(_V1.MAX_HOLD, due, None, None, None, None))
        if obligation is None:
            milestone = self._stop(excursion, now, coordinate)
            mark = self._fresh_mark(now)
            if mark is not None and excursion.sign * (mark.price - excursion.stop) <= 0:
                price, stop = _render(mark.price), _render(excursion.stop)
                found.append(
                    HistoricalExecutionProtectiveTrigger(_V1.STOP, now, mark.record_digest, price, stop, milestone)
                )
        for trigger in found:
            if excursion.v1 is None:
                created, name = trigger.trigger_time_ns, trigger.trigger_kind.name
                identity = _digest("protective_ledger_v1_obligation", excursion.position_id, name, created)
                claimed = self._new(excursion.claimed.obligation_id, "v1_obligation")
                excursion.v1 = _V1Obligation(identity, claimed, name, created, [], resume=created)
            excursion.v1.triggers.append(trigger)
            content = GovernedPaperLifecycleV1Trigger(
                obligation_id=excursion.v1.identity,
                trigger=trigger.trigger_kind.name,
                trigger_time_ns=trigger.trigger_time_ns,
                mark_record_digest=trigger.mark_record_digest,
                mark_price=trigger.mark_price,
                stop_price=trigger.stop_price,
                stop_milestone=trigger.stop_milestone,
            )
            excursion.append(_EVENT.V1_TRIGGERED, now, coordinate, content)
        obligation = excursion.v1
        if (
            obligation is not None
            and obligation.resume is not None
            and obligation.resume <= now
            and not self._busy(now)
        ):
            self._v1_attempt(excursion, obligation, now, coordinate)

    def _v1_attempt(self, excursion: _Excursion, obligation: _V1Obligation, now: int, coordinate: str) -> None:
        whole, side = excursion.stated, excursion.closing_side
        claimed = self.attempts.take()
        text, position = _render(whole), _render(excursion.position)
        _agree(
            claimed,
            "attempt",
            obligation_id=obligation.claimed_identity,
            attempt_sequence=len(obligation.claimed_attempts),
            attempt_time_ns=now,
            position_quantity=position,
            requested_quantity=text,
            action=_closing_action(excursion.position),
            side=side,
            earliest_execution_time_ns=now + self.latency,
        )
        order = self._order(
            claimed.attempt_id,  # type: ignore[attr-defined]
            claimed.attempt_digest,  # type: ignore[attr-defined]
            obligation.claimed_identity,
            side,
            whole,
        )
        obligation.claimed_attempts.append(order.claimed.intent_id)
        obligation.resume = None
        authority = self._covering(self.authorities, now)
        content = GovernedPaperLifecycleExit(
            exit_id=self._exit_id(excursion, obligation.identity, now, coordinate, text),
            exit_class=obligation.exit_class,
            obligation_id=obligation.identity,
            side=side.value,
            position_quantity=position,
            demanded_quantity=str(whole),
            requested_quantity=text,
            earliest_execution_ns=now + self.latency,
            protective_authority_digest=authority,
            refused="" if authority else _NO_AUTHORITY,
        )
        if content.refused:
            self._agree_order(order, _OUTCOME.REJECTED, content.refused, modelled=False)
            obligation.resume = self._next_start(now, both=False)
            excursion.append(_EVENT.AUTHORITY_UNPROVEN, now, coordinate, content)
            return
        excursion.append(_EVENT.V1_SENT, now, coordinate, content)
        self._send(order, content, now)

    def _exit_id(self, excursion: _Excursion, obligation_id: str, now: int, coordinate: str, requested: str) -> str:
        return _digest("protective_ledger_exit", excursion.position_id, obligation_id, now, coordinate, requested)

    def _send(
        self,
        order: _Order,
        content: GovernedPaperLifecycleExit,
        now: int,
        kind: HistoricalProtectiveObligationKind | None = None,
        mid: Fraction | None = None,
    ) -> None:
        """The exit takes the one in-flight place; without an eligible book before the horizon it stays there (EX-14)."""

        book, reason = self._eligible_book(now, self.horizon, None)
        self.flight = _Flight(order, book, exit=content, kind=kind, decision_mid=mid)
        if book is None:
            self._agree_order(order, _OUTCOME.UNFILLED, reason, modelled=False)
        else:
            self._wake(book.visible_ns)

    # -- the position schedule --

    def _acting(self, excursion: _Excursion, now: int, coordinate: str) -> list[HistoricalExecutionTriggerProof]:
        """The proofs one transition processes, in CO-4's order. At the opening they include every earlier one whose level
        is still proven."""

        early = _ORDER.BEFORE_FILLS
        low, high = bisect.bisect_left(self.trigger_times, now), bisect.bisect_right(self.trigger_times, now)
        found = [item for item in self.triggers[low:high] if (item.order is early) is (coordinate == BEFORE)]
        if coordinate == AFTER and excursion.opened == now:
            earlier = [item for item in self.triggers[:high] if item.time_ns < now or item.order is early]
            found += [item for item in earlier if item.held_until_ns is None or now < item.held_until_ns]
        order = {kind: index for index, kind in enumerate(_KIND)}
        return sorted(found, key=lambda item: (order[item.trigger_kind], item.proof_digest))

    def _closure_deadline(self, excursion: _Excursion) -> int | None:
        """FC-4: the earliest deadline among the open KS-3 and SS-3 closures."""

        found = [
            excursion.obligations[kind].deadline
            for kind in HISTORICAL_PROTECTIVE_CLOSURE_KINDS
            if kind in excursion.obligations
        ]
        return min(found) if found else None  # type: ignore[type-var]

    def _targets(self, excursion: _Excursion, now: int) -> tuple[Fraction, Fraction, Fraction]:
        """TARGET_R, TARGET_F and DEMAND at ``now`` (RD-3 to RD-8, FC-5, FC-6, FC-8). Where the start of the closure is not
        settled the integrity class is open, so its TARGET_F reaches no demand and the record leaves it out."""

        whole, half = excursion.anchor_quantity, self.half * excursion.anchor_quantity
        reduction = half if _KIND.KS2_REDUCE in excursion.obligations else _ZERO
        paced = excursion.obligations.get(_KIND.SS2_REDUCE)
        if paced is not None:
            share = Fraction(now - paced.opened, self.method.system_state_2_reduction_period_ns)
            reduction = max(reduction, half * min(share, Fraction(1)))
        closure, deadline = _ZERO, self._closure_deadline(excursion)
        if deadline is not None and excursion.closure_start is not None:
            started, closed, left = excursion.closure_start
            closure = whole
            if deadline > started:
                closure = closed + left * min(Fraction(now - started, deadline - started), Fraction(1))
        if excursion.is_open(HISTORICAL_PROTECTIVE_INTEGRITY_KINDS):
            return reduction, closure, whole - excursion.closed
        return reduction, closure, max(_ZERO, max(reduction, closure) - excursion.closed)

    def _trigger(
        self, excursion: _Excursion, trigger: HistoricalExecutionTriggerProof, now: int, coordinate: str
    ) -> None:
        """One proven trigger: a repeat of an open kind adds nothing (RD-5); a reduction where a v1 obligation or full
        closure already requires everything is covered (FC-2); every other one opens the schedule or joins it."""

        kind = trigger.trigger_kind
        if kind in excursion.obligations:
            return
        covering: list[_Open | _V1Obligation] = []
        if kind in HISTORICAL_PROTECTIVE_REDUCTION_KINDS:
            covering += [] if excursion.v1 is None else [excursion.v1]
            covering += [excursion.obligations[name] for name in _FULL_CLOSURE if name in excursion.obligations]
        before, joins = self._closure_deadline(excursion), excursion.anchor is not None
        claimed = self.schedule_events.take()
        facts: dict[str, object] = {
            "obligation_kind": kind,
            "trigger_proof_digest": trigger.proof_digest,
            "covering_obligation_ids": tuple(item.claimed_identity for item in covering),
        }
        identity, obligation, reference = "", None, None
        if not covering:
            identity = _digest(
                "protective_ledger_obligation",
                self.sources.genesis_digest,
                excursion.position_id,
                kind.value,
                trigger.proof_digest,
                now,
            )
            if not joins:
                self._anchor(excursion, trigger, identity, now)
                excursion.claimed_schedule_id = self._new(claimed.schedule_id, "schedule")  # type: ignore[attr-defined]
            if not excursion.obligations or (kind in _FULL_CLOSURE and not excursion.is_open(_FULL_CLOSURE)):
                reference = self._reference(excursion, trigger, now, coordinate)
                excursion.references.append(reference)
                facts.update(
                    reference_quantities=reference.record.parent_quantities,
                    reference_adv=reference.record.adv,
                    reference_adv_reading_digest=reference.record.adv_reading_digest,
                    splitting_gate=reference.record.splitting_gate,
                )
            if kind in _FULL_CLOSURE and excursion.closure_start is None:
                excursion.closure_start = (now, excursion.closed, excursion.anchor_quantity - excursion.closed)
                excursion.closure_settled = len(self._parents(excursion, trigger, now)) == 1
            obligation = _Open(
                kind=kind,
                identity=identity,
                claimed_identity=self._new(claimed.obligation_id, "schedule_obligation"),  # type: ignore[attr-defined]
                proof=trigger.proof_digest,
                opened=now,
                coordinate=coordinate,
                deadline=None if kind not in self.spans else now + self.spans[kind],
            )
            excursion.obligations[kind] = obligation
            facts.update(obligation_id=obligation.claimed_identity, deadline_ns=obligation.deadline)
        event = _CLAIM.COVERED if covering else _CLAIM.JOINED if joins else _CLAIM.OPENED
        self._agree_event(excursion, claimed, event, now, coordinate, facts)
        reduction, closure, demand = self._targets(excursion, now)
        flight = self.flight.exit if self.flight is not None else None
        content = GovernedPaperLifecycleObligation(
            obligation_id=identity,
            kind=kind,
            trigger_proof_digest=trigger.proof_digest,
            proven_at_ns=trigger.time_ns,
            proof_order=trigger.order,
            deadline_ns=None if obligation is None else obligation.deadline,
            schedule_id=excursion.schedule_id,
            anchor_ns=excursion.anchor,
            anchor_quantity=_render(excursion.anchor_quantity) if excursion.anchor_settled else None,
            anchor_digest=excursion.anchor_digest,
            covering_obligation_ids=tuple(item.identity for item in covering),
            reference=None if reference is None else reference.record,
            closure_deadline_before_ns=before,
            closure_deadline_after_ns=self._closure_deadline(excursion),
            reduction_target=str(reduction),
            closure_target=str(closure) if excursion.closure_settled else None,
            demand=str(demand),
            counted_fill_ids=tuple(item.fill_id for item in excursion.counted),
            in_flight_exit_id="" if flight is None else flight.exit_id,
            in_flight_requested_quantity="" if flight is None else flight.requested_quantity,
            protective_authority_digest=self._covering(self.authorities, now),
        )
        excursion.append(
            _EVENT.COVERED if covering else _EVENT.MERGED if joins else _EVENT.OPENED, now, coordinate, content
        )
        if not covering:
            self._satisfied(excursion, now, coordinate)

    def _anchor(
        self, excursion: _Excursion, trigger: HistoricalExecutionTriggerProof, obligation_id: str, now: int
    ) -> None:
        """RD-2: the instant of the first obligation and the position after every fill that precedes it, for good.

        Where a fill of that nanosecond has no order against the proof, the quantity is unproven and the anchor binds both.
        ``C`` then counts the fills proven to follow it, and the whole remaining position is demanded either way.
        """

        excursion.anchor, excursion.anchor_quantity = now, excursion.quantity
        quantities = self._parents(excursion, trigger, now)
        excursion.anchor_settled = len(quantities) == 1
        proof = _digest("protective_ledger_position_proof", excursion.position_id, excursion.history)
        excursion.schedule_id = _digest(
            "protective_ledger_schedule", self.sources.genesis_digest, excursion.position_id, obligation_id
        )
        excursion.anchor_digest = _digest(
            "protective_ledger_anchor",
            excursion.schedule_id,
            now,
            [_render(item) for item in quantities],
            trigger.proof_digest,
            proof,
        )

    def _parents(
        self, excursion: _Excursion, trigger: HistoricalExecutionTriggerProof, now: int
    ) -> tuple[Fraction, ...]:
        """The position a trigger starts from: after every fill that precedes it, or, where the proof has no order against a
        fill of its nanosecond, the one before that fill and the one after it."""

        after, latest = excursion.anchor_quantity - excursion.closed, excursion.history[-1]
        if trigger.order is _ORDER.UNPROVEN and trigger.time_ns == now == latest[0] and now != excursion.opened:
            return after - excursion.sign * Fraction(str(latest[2])), after
        return (after,)

    def _reference(
        self, excursion: _Excursion, trigger: HistoricalExecutionTriggerProof, now: int, coordinate: str
    ) -> _Reference:
        """PI-2: the parent quantity and the ADV frozen at this start, and both tests on them, for the reference's life.

        An unproven position proves no parent quantity, and two possible ones prove none either, so neither test is proven.
        """

        parents = self._parents(excursion, trigger, now)
        reading = self.sources.adv(now)
        adv = Fraction(reading.adv) if reading.available and reading.adv is not None else None
        tested = adv if excursion.proven else None
        record = GovernedPaperLifecycleReference(
            started_ns=now,
            coordinate=coordinate,
            parent_quantities=tuple(_render(item) for item in parents),
            quantity_semantics_id=self.sources.policy.quantity_semantics_id,
            adv=None if adv is None else str(adv),
            adv_reason=reading.reason,
            adv_reading_digest=reading.reading_digest,
            splitting_gate=self._above(parents, tested, self.split_ratio),
            market_volume_test=self._above(parents, tested, self.volume_ratio),
        )
        return _Reference(now, parents, adv, record)

    def _agree_event(  # noqa: PLR0913 - one schedule event of the engine
        self,
        excursion: _Excursion,
        claimed: object,
        kind: HistoricalExecutionScheduleEventKind,
        now: int,
        coordinate: str,
        facts: dict[str, object],
    ) -> None:
        """One schedule event of the engine: ``facts`` is what its trigger brings, and it states nothing else."""

        expected = {
            "obligation_kind": None,
            "obligation_id": "",
            "trigger_proof_digest": "",
            "deadline_ns": None,
            "covering_obligation_ids": (),
            "reference_quantities": (),
            "reference_adv": None,
            "reference_adv_reading_digest": "",
            "splitting_gate": None,
            **facts,
        }
        if not excursion.proven:  # the engine speaks of its own position there, which nothing verifies
            for name in ("reference_quantities", "splitting_gate"):
                del expected[name]
        _agree(
            claimed,
            "schedule_event",
            protection_id=excursion.claimed.protection_id,
            event_sequence=excursion.claimed_events,
            event_kind=kind,
            schedule_id=excursion.claimed_schedule_id,
            time_ns=now,
            transition=coordinate,
            closed_quantity=_render(excursion.closed),
            consumed_quantity=_render(excursion.consumed),
            remaining_quantity=_render(excursion.stated),
            **expected,
        )
        excursion.claimed_events += 1

    # -- v2 children --

    def _gate_refusal(self, excursion: _Excursion) -> str:
        gates = [item.record.splitting_gate for item in excursion.references]
        if _GATE.UNPROVEN in gates:
            return _GATE_UNPROVEN
        return _GATE_APPLIES if _GATE.APPLIES in gates else ""

    def _records(self, excursion: _Excursion) -> tuple[GovernedPaperLifecycleReference, ...]:
        return tuple(item.record for item in excursion.references)

    def _integrity_child(self, excursion: _Excursion, now: int, coordinate: str) -> None:
        """The whole remainder, on an independently authenticated book only; the gate decides its admission (EX-6, EX-10)."""

        if (
            not self._covering(self.flatten, now)
            or self._busy(now)
            or (excursion.child_resume is not None and now < excursion.child_resume)
        ):
            return
        refusal, whole = self._gate_refusal(excursion), excursion.quantity
        if refusal and excursion.refused_remainder == whole:
            return  # the gate's answer never changes, so one refusal per remainder says everything
        self._child(excursion, now, coordinate, requested=whole, demand=whole, refusal=refusal)

    def _nonurgent_child(self, excursion: _Excursion, now: int, coordinate: str) -> None:
        """EX-6 and EX-7: the least of the demand, the remainder, every participation allowance and the strict bound.

        None is derived in the transition before an integrity proof of the same nanosecond: which of the two came first is
        unproven, and only one attempt may be in flight (CO-4, CO-5).
        """

        if (
            self._busy(now)
            or now <= excursion.child_after
            or (excursion.child_resume is not None and now < excursion.child_resume)
            or self._paused(now)
            or self._gate_refusal(excursion)
            or (coordinate == BEFORE and self._unordered(excursion, now))
            or not self._supports_a_child(excursion, now, coordinate)
        ):
            return
        _, _, demand = self._targets(excursion, now)
        book = self.sources.decision_book(now)
        if demand <= 0 or book is None or not 0 < book.bid < book.ask:
            return
        caps = self._participation(excursion, now, demand)
        test = self._request_test(now, book, excursion.closing_side, None)
        if test.most is None or any(item.status is _CAP.UNPROVEN for item in caps):
            return
        limits = [demand, excursion.quantity, *(Fraction(item.allowed) for item in caps if item.allowed is not None)]
        requested = min(_on_grid(min(limits)), Fraction(test.most))
        if requested > 0:
            caps.append(self._size_cap(test, demand))
            self._child(excursion, now, coordinate, requested=requested, demand=demand, caps=tuple(caps))

    def _supports_a_child(self, excursion: _Excursion, now: int, coordinate: str) -> bool:
        """CO-6: the coordinates where a nonurgent child can be derived (module docstring)."""

        index = bisect.bisect_left(self.book_times, now)
        if now == excursion.child_resume or (index < len(self.book_times) and self.book_times[index] == now):
            return True
        low, high = bisect.bisect_left(self.trigger_times, now), bisect.bisect_right(self.trigger_times, now)
        early = coordinate == BEFORE
        return any((item.order is _ORDER.BEFORE_FILLS) is early for item in self.triggers[low:high])

    def _paused(self, now: int) -> bool:
        return self.pause is not None and (self.pause[1] is None or now < self.pause[1])

    def _child(  # noqa: PLR0913 - what one child binds
        self,
        excursion: _Excursion,
        now: int,
        coordinate: str,
        *,
        requested: Fraction,
        demand: Fraction,
        refusal: str = "",
        caps: tuple[GovernedPaperLifecycleCap, ...] = (),
    ) -> None:
        kind = next(item for item in _KIND if item in excursion.obligations)  # the strongest one, in CO-4's order
        obligation, side = excursion.obligations[kind], excursion.closing_side
        nonurgent = kind in HISTORICAL_PROTECTIVE_NONURGENT_KINDS
        book = self.sources.decision_book(now)
        if book is not None and not 0 < book.bid < book.ask:
            book = None
        mid = None if book is None else (book.bid + book.ask) / 2
        authority = self._covering(self.authorities, now)
        text = _render(requested)
        claimed = self.children.take()
        _agree(
            claimed,
            "child",
            protection_id=excursion.claimed.protection_id,
            schedule_id=excursion.claimed_schedule_id,
            obligation_id=obligation.claimed_identity,
            obligation_kind=kind,
            child_sequence=self.child_count,
            attempt_time_ns=now,
            transition=coordinate,
            position_quantity=_render(excursion.position),
            demanded_quantity=str(demand),
            requested_quantity=text,
            action=_closing_action(excursion.position),
            side=side,
            earliest_execution_time_ns=now + self.latency,
            protective_authority_digest=authority,
            decision_book_record_digest=None if book is None else book.record_digest,
            decision_mid_price=None if mid is None else _render(mid),
        )
        self.child_count += 1
        excursion.child_resume = None
        refused = refusal if authority else _NO_AUTHORITY  # without authority nothing else is asked
        content = GovernedPaperLifecycleExit(
            exit_id=self._exit_id(excursion, obligation.identity, now, coordinate, text),
            exit_class=kind.value,
            obligation_id=obligation.identity,
            trigger_proof_digest=obligation.proof,
            side=side.value,
            position_quantity=_render(excursion.position),
            demanded_quantity=str(demand),
            requested_quantity=text,
            earliest_execution_ns=now + self.latency,
            protective_authority_digest=authority,
            flatten_authority_digest="" if nonurgent else self._covering(self.flatten, now),
            decision_book_record_digest=None if book is None else book.record_digest,
            decision_mid_price=None if mid is None else _render(mid),
            references=self._records(excursion),
            caps=caps,
            request_test=self._request_test(now, book, side, requested) if nonurgent else None,
            refused=refused,
        )
        order = self._order(
            claimed.child_id,  # type: ignore[attr-defined]
            claimed.child_digest,  # type: ignore[attr-defined]
            obligation.claimed_identity,
            side,
            requested,
        )
        if not refused:
            excursion.append(_EVENT.CHILD_SENT, now, coordinate, content)
            self._send(order, content, now, kind, mid)
            return
        self._agree_order(order, _OUTCOME.REJECTED, refused, modelled=False)
        excursion.book_rejected_exit = ""
        excursion.append(_refusal_kind(refused), now, coordinate, content)
        if authority:
            excursion.refused_remainder = excursion.quantity
        else:
            self._resume_child(excursion, now, both=not nonurgent)

    def _resume_child(self, excursion: _Excursion, now: int, *, both: bool) -> None:
        """EX-16: after an authority refusal a child recurs only where the authority its class needs is established again."""

        start = self._next_start(now, both=both)
        excursion.child_resume = self.horizon if start is None else start

    def _resolve_exit(
        self,
        flight: _Flight,
        content: GovernedPaperLifecycleExit,
        book: GovernedPaperProtectiveBook,
        quote: _Quote,
        now: int,
    ) -> GovernedPaperLifecycleFill | None:
        """The execution admission and outcome of one exit: every test is asked and kept, the first refusal names it.

        Every admission that needs no quote comes before the fill model, so what it refuses never reaches the model and is
        neither filled, charged nor cancelled (EX-6). The strict request bound is read off the book and follows the model's own
        tests of that book.
        """

        order, kind, excursion = flight.order, flight.kind, self.excursion
        if excursion is None:  # pragma: no cover - an exit exists only within an excursion
            raise _fail("outcome_contradicted:exit:without_an_excursion")
        nonurgent = kind in HISTORICAL_PROTECTIVE_NONURGENT_KINDS
        integrity = kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS
        authority = self._covering(self.authorities, now)
        flatten = self._covering(self.flatten, now) if integrity else ""
        refusals = [] if authority else [f"{_NO_AUTHORITY}_at_fill"]
        if integrity and not flatten:
            refusals.append(_NO_FLATTEN_AUTHORITY)
        gate = "" if kind is None else self._gate_refusal(excursion)
        if gate:
            refusals.append(f"{gate}_at_fill")
        unordered: tuple[str, ...] = ()
        test, bound = None, ""
        if nonurgent:
            unordered = self._starts_unordered(excursion, now)
            if unordered:
                refusals.append(_ORDER_UNPROVEN)
            test = self._request_test(now, book, order.side, order.requested)
            bound = {"PASS": "", "FAIL": _BOUND_EXCEEDED, "BLOCKED": _BOUND_UNPROVEN}[test.status]
        refused = refusals[0] if refusals else quote.reason or bound
        modelled = not refusals and (bool(quote.reason) or not bound)
        outcome, reason = (_OUTCOME.REJECTED, refused) if refused else _executed(quote, order.requested)
        self._agree_order(order, outcome, reason, book, None if refusals else quote, modelled=modelled)
        fill = None if refused else self._apply(excursion, order, book, quote, now, shared=kind is not None)
        cancelled = order.requested - (_ZERO if refused else quote.filled) if modelled else _ZERO
        result = GovernedPaperLifecycleExitResult(
            exit_id=content.exit_id,
            exit_class=content.exit_class,
            obligation_id=content.obligation_id,
            outcome=outcome,
            reason=reason,
            modelled=modelled,
            cancelled_quantity=_render(cancelled),
            book_rejection=quote.reason,
            book_record_digest=book.record_digest,
            protective_authority_digest=authority,
            flatten_authority_digest=flatten,
            references=() if kind is None else self._records(excursion),
            unordered_proof_digests=unordered,
            request_test=test,
            fill=fill,
        )
        name = _EVENT.V1_FILLED if kind is None else _EVENT.CHILD_FILLED
        excursion.append(_refusal_kind(refused) if refused else name, now, FILL, result)
        if fill is not None:
            if nonurgent:
                self._measure_impact(excursion, flight, quote.price, now, fill)
            self._after_a_fill(excursion, now, fill)
        if kind is not None:
            excursion.book_rejected_exit = content.exit_id if quote.reason else ""
        self._next_attempt(excursion, kind, refused, now)
        return fill

    def _unordered(self, excursion: _Excursion, now: int) -> tuple[str, ...]:
        """The proofs of this nanosecond that open an obligation and have no order against its other events (CO-5)."""

        low, high = bisect.bisect_left(self.trigger_times, now), bisect.bisect_right(self.trigger_times, now)
        return tuple(
            item.proof_digest
            for item in self.triggers[low:high]
            if item.order is _ORDER.UNPROVEN and item.trigger_kind not in excursion.obligations
        )

    def _starts_unordered(self, excursion: _Excursion, now: int) -> tuple[str, ...]:
        """Those of them that would start a reference: its gate may or may not bind an exit that executes here."""

        return () if excursion.is_open(_FULL_CLOSURE) else self._unordered(excursion, now)

    def _next_attempt(
        self, excursion: _Excursion, kind: HistoricalProtectiveObligationKind | None, reason: str, now: int
    ) -> None:
        """EX-16: from where the next exit of its kind may follow."""

        no_authority = reason in (f"{_NO_AUTHORITY}_at_fill", _NO_FLATTEN_AUTHORITY)
        if kind is None:
            if excursion.v1 is not None:
                excursion.v1.resume = self._next_start(now, both=False) if no_authority else now
            return
        if no_authority:
            self._resume_child(excursion, now, both=kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS)
        elif reason in _BOOK_REJECTIONS:
            excursion.child_resume = now + self.method.unusable_book_retry_ns
            self._wake(excursion.child_resume)
        elif reason:
            excursion.child_after = now
            if kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS:
                excursion.refused_remainder = excursion.quantity

    def _measure_impact(  # noqa: PLR0913 - one nonurgent child fill
        self, excursion: _Excursion, flight: _Flight, price: Fraction, now: int, fill: GovernedPaperLifecycleFill
    ) -> None:
        """PI-7: strictly above the ratio pauses every further nonurgent child for the period; without the decision book's
        mid the impact is unknown and the pause has no end."""

        mid = flight.decision_mid
        if mid is None:  # no derived child reaches this: a nonurgent one is decided on a usable book
            self.pause = (fill.fill_id, None)
        elif abs(price - mid) > Fraction(self.method.impact_pause_ratio) * mid:
            self.pause = (fill.fill_id, now + self.method.impact_pause_ns)
        else:
            return
        reason = f"impact_{abs(price - mid) / mid}" if mid is not None else "decision_mid_unproven"
        excursion.append(_EVENT.PAUSED, now, FILL, GovernedPaperLifecycleNote(fill.fill_id, reason, self.pause[1]))

    # -- deadlines --

    def _judge_before(self, excursion: _Excursion, now: int) -> None:
        """Every deadline strictly before ``now``: nothing happened since, so the state is the one of that deadline."""

        for kind, obligation in excursion.obligations.items():
            if obligation.deadline is not None and obligation.deadline < now and kind not in excursion.judged:
                excursion.judged[kind] = self._judge(excursion, obligation, obligation.deadline)

    def _record_deadlines(self, excursion: _Excursion, now: int) -> None:
        """The deadlines this nanosecond reaches, after its fills and triggers; each is recorded once and for good."""

        for kind, obligation in excursion.obligations.items():
            if obligation.deadline is None or obligation.deadline > now or kind in excursion.recorded:
                continue
            if kind not in excursion.judged:
                excursion.judged[kind] = self._judge(excursion, obligation, now)
            excursion.recorded.add(kind)
            missed = excursion.judged[kind]
            if missed is not None:
                missed = replace(missed, evaluated_at_ns=now, remaining_exposure=_render(excursion.remaining))
                excursion.append(_EVENT.DEADLINE_MISSED, now, DEADLINES, missed)
            elif kind is _KIND.SS2_REDUCE:
                note = GovernedPaperLifecycleNote(obligation.identity, "half_of_the_anchor_quantity_closed_in_time")
                excursion.append(_EVENT.DEADLINE_MET, now, DEADLINES, note)

    def _judge(self, excursion: _Excursion, obligation: _Open, at: int) -> GovernedPaperUnfulfilledObligation | None:
        """OB-2 as of ``at``: None when the deadline is met, else the miss with every cause that is true of it (EX-10)."""

        kind = obligation.kind
        integrity = kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS
        owed = excursion.remaining
        if kind is _KIND.SS2_REDUCE:
            owed = max(_ZERO, self.half * excursion.anchor_quantity - excursion.closed)
        if owed == 0 and excursion.proven:
            return None
        gates = [item.record.splitting_gate for item in excursion.references]
        unproven, caps, test = _GATE.UNPROVEN in gates, [], None
        flatten = self._covering(self.flatten, at) if integrity else ""
        causes = set()
        if integrity:
            if not flatten:
                causes.add(_REASON.INTEGRITY_UNPROVEN)
        else:
            test = self._request_test(at, self.sources.decision_book(at), excursion.closing_side, None)
            caps = [*self._participation(excursion, at, owed), self._size_cap(test, owed)]
            unproven = unproven or any(item.status is _CAP.UNPROVEN for item in caps)
            if any(item.status is _CAP.BINDS for item in caps):
                causes.add(_REASON.CAP_BINDING)
            if self._paused(at):
                causes.add(_REASON.IMPACT_PAUSE)
        if unproven:
            causes.add(_REASON.CAP_UNPROVEN)
        if not excursion.proven:
            causes.add(_REASON.POSITION_UNPROVEN)
        if excursion.v1 is not None:
            causes.add(_REASON.V1_PRECEDENCE)
        authority = self._covering(self.authorities, at)
        if not authority:
            causes.add(_REASON.AUTHORITY_UNPROVEN)
        in_flight = self.flight is not None and self.flight.exit is not None
        rejected = "" if in_flight else excursion.book_rejected_exit
        if rejected:
            causes.add(_REASON.BOOK_UNAVAILABLE)
        because = "splitting_gate_applies" if _GATE.APPLIES in gates else ""
        if not causes and not because:
            because = "no_fill_at_the_deadline_instant"  # its accepted sense: what is left when nothing else is proven
        if because:
            causes.add(_REASON.ENGINE_UNREPRESENTABLE)
        ordered = tuple(sorted(causes, key=lambda item: _reason_rank(item, integrity=integrity)))
        paused = self.pause if not integrity and self._paused(at) else None
        return GovernedPaperUnfulfilledObligation(
            schema_version=GOVERNED_PAPER_UNFULFILLED_PROTECTIVE_OBLIGATION_V2_SCHEMA,
            obligation_id=obligation.identity,
            kind=kind,
            deadline_ns=at,
            evaluated_at_ns=at,
            owed_quantity=str(owed),
            remaining_exposure=_render(excursion.remaining),
            closed_quantity=_render(excursion.closed),
            consumed_quantity=_render(excursion.consumed),
            counted_fills=tuple(excursion.counted),
            open_integrity_obligations=tuple(
                GovernedPaperLifecycleOpenObligation(item.identity, item.kind, item.opened, item.coordinate)
                for item in (excursion.obligations.get(name) for name in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS)
                if item is not None
            ),
            references=self._records(excursion),
            caps=tuple(caps),
            request_test=test,
            v1_obligation_id="" if excursion.v1 is None else excursion.v1.identity,
            protective_authority_digest=authority,
            flatten_authority_digest=flatten,
            book_rejected_exit_id=rejected,
            impact_pause_fill_id="" if paused is None else paused[0],
            impact_pause_until_ns=None if paused is None else paused[1],
            causes=ordered,
            unrepresentable_because=because,
            reason=ordered[0],
        )

    # -- the end of an excursion --

    def _finish(
        self,
        excursion: _Excursion,
        closed: int | None,
        closing: GovernedPaperLifecycleFill | None,
        unrealized: object = None,
    ) -> None:
        """Verified zero, or the horizon: the engine's closing records of the excursion, and this ledger's."""

        self._agree_protection(excursion, closed)
        if closed is not None and closing is not None:
            if excursion.anchor is not None:
                event = self.schedule_events.take()
                self._agree_event(excursion, event, _CLAIM.DISCHARGED, closed, FILL, {})
            open_records = [] if excursion.v1 is None else [excursion.v1.identity]
            open_records += [] if excursion.anchor is None else [excursion.schedule_id]
            for identity in open_records:
                note = GovernedPaperLifecycleNote(identity, "verified_position_zero")
                excursion.append(_EVENT.DISCHARGED, closed, DEADLINES, note)
            content = GovernedPaperLifecycleClosing(
                closing_fill_id=closing.fill_id,
                closed_quantity=_render(excursion.closed),
                realized_gross_pnl=_render(excursion.realized),
                fees=_render(excursion.fees),
                funding=_render(excursion.funding),
                realized_net_pnl=_render(excursion.realized - excursion.fees + excursion.funding),
            )
            excursion.append(_EVENT.EXCURSION_CLOSED, closed, DEADLINES, content)
        self._agree_trade(excursion, closed, unrealized)
        self.realized += excursion.realized
        self.fees += excursion.fees
        self.funded += excursion.funding
        self.closed.append(
            GovernedPaperLifecycleExcursion(
                position_id=excursion.position_id,
                direction="LONG" if excursion.sign > 0 else "SHORT",
                opened_ns=excursion.opened,
                closed_ns=closed,
                schedule_id=excursion.schedule_id,
                position_proven=excursion.proven,
                events=tuple(excursion.events),
                head_event_digest=excursion.events[-1].event_digest,
            )
        )
        self.excursion = None

    def _agree_trade(self, excursion: _Excursion, closed: int | None, unrealized: object) -> None:
        status, ending = HistoricalExecutionTradeStatus, self.valuations.records[-1]
        _agree(
            self.trades.take(),
            "trade",
            trade_id=excursion.claimed.trade_id,
            status=status.OPEN if closed is None else status.CLOSED,
            direction="LONG" if excursion.sign > 0 else "SHORT",
            start_time_ns=excursion.opened,
            end_time_ns=closed,
            entry_fill_digests=(excursion.fill_digest,),
            exit_fill_digests=tuple(excursion.claimed_exit_fills),
            fee_digests=tuple(excursion.claimed_fees),
            funding_cashflow_digests=tuple(excursion.claimed_funding),
            realized_gross_pnl=_render(excursion.realized),
            total_fees=_render(excursion.fees),
            total_funding=_render(excursion.funding),
            realized_net_pnl=_render(excursion.realized - excursion.fees + excursion.funding),
            unrealized_pnl=unrealized,
            terminal_valuation_digest=ending.valuation_digest if closed is None else None,  # type: ignore[attr-defined]
        )

    def _agree_protection(self, excursion: _Excursion, closed: int | None) -> None:
        """The engine's own record of the excursion's fixed stops and of its v1 obligation."""

        claimed, reading, sign, basis = excursion.claimed, excursion.reading, excursion.sign, excursion.basis
        atr_distance, initial = self.atr_multiple * reading.value, self.initial_fraction * basis  # type: ignore[operator]
        levels = []
        for milestone in range(self.method.tightening_milestones + 1):
            distance = min(atr_distance * self.tightening**milestone, initial)
            starts = excursion.opened + milestone * self.tightening_ns
            price = basis - sign * distance
            levels.append(HistoricalExecutionStopLevel(milestone, starts, _render(distance), _render(price)))
        last_fill = excursion.claimed_exit_fills[-1] if closed is not None else None
        obligation = excursion.v1
        _agree(
            claimed,
            "protection",
            opening_intent_id=excursion.intent_id,
            opening_fill_digest=excursion.fill_digest,
            direction="LONG" if sign > 0 else "SHORT",
            opened_at_ns=excursion.opened,
            basis_price=_render(basis),
            atr_method_id=reading.method_id,
            atr_interval_ns=reading.interval_ns,
            atr_at_ns=reading.at_ns,
            atr_value=_render(reading.value),  # type: ignore[arg-type]
            atr_run_bar_count=reading.run_bar_count,
            atr_latest_bar_close_ns=reading.latest_bar_close_ns,
            atr_window_digest=reading.window_digest,
            stop_atr_multiple=_render(self.atr_multiple),
            stop_tightening_method_id=self.sources.management_policy.stop_tightening_method_id,
            stop_levels=tuple(levels),
            max_hold_deadline_ns=excursion.opened + self.max_hold_ns,
            closed_at_ns=closed,
            closing_fill_digest=last_fill,
            obligation_id=None if obligation is None else obligation.claimed_identity,
        )
        if obligation is None:
            return
        done = HistoricalExecutionProtectiveObligationStatus
        _agree(
            self.v1_obligations.take(),
            "v1_obligation",
            protection_id=claimed.protection_id,
            obligation_id=obligation.claimed_identity,
            status=done.OUTSTANDING if closed is None else done.DISCHARGED,
            triggers=tuple(obligation.triggers),
            created_at_ns=obligation.created,
            attempt_ids=tuple(obligation.claimed_attempts),
            discharged_at_ns=closed,
            discharging_fill_digest=last_fill,
            outstanding_quantity=_render(excursion.position),
            breach_duration_ns=(self.horizon if closed is None else closed) - obligation.created,
        )

    def _end(self) -> None:
        """The horizon. An exit still in flight is pending there: it proves no rejection, cancellation or fill (EX-14)."""

        self._see_marks(self.horizon)
        excursion, flight, outcome = self.excursion, self.flight, self.outcome
        state = self._value(HistoricalExecutionValuationKind.EVALUATION_END, self.horizon)
        open_trade = None if excursion is None else excursion.claimed.trade_id
        if excursion is not None:
            self._finish(excursion, None, None, state["unrealized_pnl"])
        if outcome.terminal_state is None:
            raise _fail("outcome_contradicted:terminal:missing")
        ending: str = self.valuations.records[-1].valuation_digest  # type: ignore[attr-defined]
        _agree(outcome.terminal_state, "terminal", open_trade_id=open_trade, end_valuation_digest=ending, **state)
        attempt = child = None
        if flight is not None and flight.exit is not None:
            if flight.kind is None:
                attempt = self.attempts.records[-1]
            else:
                child = self.children.records[-1]
        intent = self.pending_intent
        _agree(
            outcome,
            "outcome",
            pending_decision_sequence=None if intent is None else intent.decision_sequence,
            pending_intent_digest=None if intent is None else intent.intent_digest,
            pending_protective_attempt_time_ns=None if attempt is None else attempt.attempt_time_ns,  # type: ignore[attr-defined]
            pending_protective_attempt_digest=None if attempt is None else attempt.attempt_digest,  # type: ignore[attr-defined]
            pending_protective_child_time_ns=None if child is None else child.attempt_time_ns,  # type: ignore[attr-defined]
            pending_protective_child_digest=None if child is None else child.child_digest,  # type: ignore[attr-defined]
            governance_rejected_fill_digests=tuple(
                item.fill_digest
                for item in outcome.fills
                if item.outcome is _OUTCOME.REJECTED and item.reason.startswith("governed_paper_")
            ),
            reason_codes=(),
        )


def _closing_action(position: Fraction) -> HistoricalExecutionIntentAction:
    return _ACTION.CLOSE_LONG if position > 0 else _ACTION.CLOSE_SHORT


def _refusal_kind(reason: str) -> GovernedPaperLifecycleEventKind:
    """The word a refused or rejected exit is recorded under."""

    if reason in _BOOK_REJECTIONS:
        return _EVENT.BOOK_UNAVAILABLE
    if reason.startswith(_NO_AUTHORITY):
        return _EVENT.AUTHORITY_UNPROVEN
    if reason == _NO_FLATTEN_AUTHORITY:
        return _EVENT.INTEGRITY_UNPROVEN
    if reason == _BOUND_EXCEEDED:
        return _EVENT.CAP_BINDING
    return _EVENT.ENGINE_UNREPRESENTABLE if reason.startswith(_GATE_APPLIES) else _EVENT.CAP_UNPROVEN


def _reason_rank(reason: HistoricalProtectiveMissReason, *, integrity: bool) -> int:
    """The place of one cause in the complete order, which depends on the class of the obligation that owns the deadline."""

    named = (reason.value, f"{reason.value}_{'integrity' if integrity else 'nonurgent'}")
    return next(index for index, item in enumerate(HISTORICAL_PROTECTIVE_MISS_REASON_ORDER) if item in named)


# --- the derivation -------------------------------------------------------------------------------------------------------------


def derive_governed_paper_protective_lifecycle_ledger(
    sources: GovernedPaperProtectiveSources,
    *,
    outcome: HistoricalExecutionGovernedPaperOutcome,
    ladder: GovernedPaperKillSwitchLadder,
    system_states: Sequence[GovernedPaperSystemStateReading],
) -> GovernedPaperProtectiveLifecycleEvidence:
    """The ledger of one governed evaluation (module docstring). Pure.

    ``outcome`` is that evaluation's one engine re-run under a schedule v11 or v12 (outcome v6), and ``ladder`` and
    ``system_states`` are the kill-switch ladder and the system-state readings of the same re-run. The schedule's DEC-1
    windows must be exactly those of the proven authority, its halt and flatten windows exactly those the integrity proofs
    imply. Malformed or foreign input, and an outcome this reconstruction contradicts, raise
    ``GovernedPaperProtectiveLifecycleLedgerError``; a ladder or a reading that is not authentic, or not of this evaluation,
    raises ``GovernedPaperProtectivePlanError``.
    """

    if type(sources) is not GovernedPaperProtectiveSources:
        raise _fail("sources_malformed")
    if type(outcome) is not HistoricalExecutionGovernedPaperOutcome or outcome.simulated is not True:
        raise _fail("outcome_malformed")
    if (
        outcome.schema_version != HISTORICAL_EXECUTION_PROTECTIVE_PLAN_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION
        or outcome.schedule.schema_version not in HISTORICAL_EXECUTION_PROTECTIVE_PLAN_SCHEDULE_SCHEMA_VERSIONS
    ):
        raise _fail("outcome_needs_the_schedule_v11_re_run")
    if historical_execution_governed_paper_outcome_digest(outcome) != outcome.outcome_digest:
        raise _fail("outcome_digest_mismatch")
    for ledger, seal, whole in _LEDGERS:
        payloads = [_to_payload(item) for item in getattr(outcome, ledger)]
        if any(edge_payload_digest(item, seal) != item[seal] for item in payloads):
            raise _fail(f"outcome_contradicted:{ledger}:{seal}")
        if edge_sha256_text(edge_canonical_json(payloads)) != getattr(outcome, whole):
            raise _fail(f"outcome_contradicted:outcome:{whole}")
    if any(getattr(outcome, item.name) is not item.default for item in fields(outcome) if type(item.default) is bool):
        raise _fail("outcome_malformed")  # its non-claim flags
    if (
        outcome.baseline_result_digest != sources.economics.result_digest
        or outcome.baseline_result_id != sources.economics.result_id
        or outcome.run_digest != sources.economics.run_digest
        or outcome.dataset_digest != sources.dataset_digest
        or outcome.economics_policy_digest != sources.policy.policy_digest
        or outcome.instrument != sources.instrument
        or (outcome.evaluation_start_ns, outcome.evaluation_end_ns) != (sources.start_ns, sources.horizon_ns)
        or outcome.schedule_digest != historical_execution_admission_schedule_digest(outcome.schedule)
    ):
        raise _fail("outcome_not_of_the_sources")
    if type(ladder) is not GovernedPaperKillSwitchLadder or ladder.governed_outcome_digest != outcome.outcome_digest:
        raise _fail("ladder_not_of_this_re_run")
    readings = tuple(system_states)
    if outcome.schedule.protective_windows != sources.protective_windows:
        raise _fail("schedule_protective_windows_not_of_the_proven_authority")
    context = GovernedPaperProtectiveLedgerContext(sources.integrity_proofs)
    halt, windows = governed_paper_protective_ledger_schedule_bounds(
        context, book_source_digest=sources.book_source_digest, horizon_ns=sources.horizon_ns
    )
    if (outcome.schedule.exposure_halt_from_ns, outcome.schedule.flatten_windows) != (halt, windows):
        raise _fail("schedule_protective_ledger_bounds_not_derived")
    plan = outcome.schedule.protective_plan
    if plan is None or plan.liquidity_windows:
        raise _fail("liquidity_state_has_no_authorized_producer")
    if any(
        item.order is _ORDER.UNPROVEN and item.trigger_kind not in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS
        for item in plan.triggers
    ):
        raise _fail("only_an_integrity_proof_comes_without_an_order")
    if sources.method.compliant_splitting_construction:
        raise _fail("splitting_construction_never_proven")
    derived = derive_governed_paper_protective_plan(sources, ladder=ladder, system_states=readings)
    excursions = _Walk(sources, outcome).run()
    authorized = [(item.window_start_ns, item.window_end_ns) for item in sources.protective_windows]
    seed = GovernedPaperProtectiveLifecycleEvidence(
        schema_version=GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_EVIDENCE_SCHEMA,
        contract_id=GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_CONTRACT_ID,
        rule_id=GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_ID,
        rule_digest=GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_DIGEST,
        instrument=sources.instrument,
        genesis_digest=sources.genesis_digest,
        start_ns=sources.start_ns,
        horizon_ns=sources.horizon_ns,
        governed_outcome_digest=outcome.outcome_digest,
        kill_switch_ladder_digest=ladder.ladder_digest,
        system_state_reading_digests=tuple(item.reading_digest for item in readings),
        position_management_policy_digest=sources.management_policy.policy_digest,
        book_source_digest=sources.book_source_digest,
        ctr_source_digests=sources.ctr_digests,
        market_volume_source_digests=sources.volume_digests,
        protective_authority_digest=sources.protective_authority_digest,
        protective_revocation_digests=sources.protective_revocation_digests,
        protective_window=authorized[0] if authorized else None,
        integrity_triggers=tuple(
            GovernedPaperIntegrityTrigger(
                trigger_time_ns=proof.trigger_time_ns,
                trigger_kind=proof.trigger_kind,
                proof_digest=proof.proof_digest,
                book_threatened=not proof.threat_scope_complete
                or sources.book_source_digest in proof.threat_scope_digests,
            )
            for proof in sources.integrity_proofs
        ),
        integrity_halt_from_ns=halt,
        integrity_halt_duties=()
        if halt is None
        else tuple(GovernedPaperLifecycleHaltDuty(*item) for item in _HALT_DUTIES),
        book_threatened_from_ns=sources.book_threatened_from,
        plan_is_derived=derived == plan,
        excursions=excursions,
        open_obligation_count=sum(len(_opened(item)) for item in excursions if item.closed_ns is None),
        evidence_digest="",
    )
    return replace(seed, evidence_digest=edge_payload_digest(_to_payload(seed), "evidence_digest"))


# --- reading a ledger -------------------------------------------------------------------------------------------------------------


def _opened(excursion: GovernedPaperLifecycleExcursion) -> list[tuple[int, str]]:
    """``(instant, id)`` of every obligation the excursion's schedule opened, in order."""

    return [
        (event.time_ns, event.content.obligation_id)  # type: ignore[union-attr]
        for event in excursion.events
        if event.kind in (_EVENT.OPENED, _EVENT.MERGED)
    ]


def governed_paper_protective_lifecycle_open_at(
    evidence: GovernedPaperProtectiveLifecycleEvidence, time_ns: int
) -> tuple[str, ...]:
    """The schedule obligations open at ``time_ns``, its own triggers included (companion 6.6 step 5 reads them). While any
    is, no exposure may increase (OB-4)."""

    return tuple(
        identity
        for excursion in evidence.excursions
        if excursion.closed_ns is None or time_ns < excursion.closed_ns
        for opened, identity in _opened(excursion)
        if opened <= time_ns
    )


def governed_paper_protective_lifecycle_halted_at(
    evidence: GovernedPaperProtectiveLifecycleEvidence, time_ns: int
) -> bool:
    """Whether a proven integrity trigger halts every exposure increase at ``time_ns``."""

    halt = evidence.integrity_halt_from_ns
    return halt is not None and halt <= time_ns


def governed_paper_protective_lifecycle_prefix_digest(
    evidence: GovernedPaperProtectiveLifecycleEvidence, *, before_ns: int
) -> str:
    """The digest of the ledger strictly before the nanosecond ``before_ns``: the integrity triggers and, for every
    excursion opened by then, its events so far. The chain makes the last of them stand for all."""

    if type(evidence) is not GovernedPaperProtectiveLifecycleEvidence:
        raise _fail("evidence_malformed")
    if not historical_execution_wire_int_is_valid(before_ns, minimum=0):
        raise _fail("before_ns_malformed")
    excursions = []
    for excursion in evidence.excursions:
        events = [item for item in excursion.events if item.time_ns < before_ns]
        if events:
            excursions.append([excursion.position_id, len(events), events[-1].event_digest])
    return edge_sha256_text(
        edge_canonical_json(
            {
                "rule_digest": evidence.rule_digest,
                "genesis_digest": evidence.genesis_digest,
                "start_ns": evidence.start_ns,
                "integrity_triggers": [
                    _to_payload(item) for item in evidence.integrity_triggers if item.trigger_time_ns < before_ns
                ],
                "excursions": excursions,
            }
        )
    )


def governed_paper_protective_lifecycle_evidence_to_dict(
    evidence: GovernedPaperProtectiveLifecycleEvidence,
) -> dict[str, object]:
    return _to_payload(evidence)


def governed_paper_protective_lifecycle_evidence_digest(evidence: GovernedPaperProtectiveLifecycleEvidence) -> str:
    """Recompute the evidence digest, excluding only ``evidence_digest``."""

    return edge_payload_digest(_to_payload(evidence), "evidence_digest")


def governed_paper_protective_lifecycle_event_chain_intact(excursion: GovernedPaperLifecycleExcursion) -> bool:
    """Whether every event of ``excursion`` recomputes its digest and chains to its predecessor (the position first)."""

    previous = excursion.position_id
    for index, item in enumerate(excursion.events):
        if item.sequence != index or item.previous_event_digest != previous:
            return False
        if edge_payload_digest(_to_payload(item), "event_digest") != item.event_digest:
            return False
        previous = item.event_digest
    return excursion.head_event_digest == previous


__all__ = [
    "GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_CONTRACT_ID",
    "GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_EVIDENCE_SCHEMA",
    "GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE",
    "GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_DIGEST",
    "GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_LEDGER_RULE_ID",
    "GOVERNED_PAPER_PROTECTIVE_LIFECYCLE_NON_CLAIM_FLAGS",
    "GOVERNED_PAPER_UNFULFILLED_PROTECTIVE_OBLIGATION_V2_SCHEMA",
    "GovernedPaperLifecycleCap",
    "GovernedPaperLifecycleCapStatus",
    "GovernedPaperLifecycleClosing",
    "GovernedPaperLifecycleCountedFill",
    "GovernedPaperLifecycleEvent",
    "GovernedPaperLifecycleEventKind",
    "GovernedPaperLifecycleExcursion",
    "GovernedPaperLifecycleExit",
    "GovernedPaperLifecycleExitResult",
    "GovernedPaperLifecycleFill",
    "GovernedPaperLifecycleFunding",
    "GovernedPaperLifecycleHaltDuty",
    "GovernedPaperLifecycleNote",
    "GovernedPaperLifecycleObligation",
    "GovernedPaperLifecycleOpenObligation",
    "GovernedPaperLifecycleOpening",
    "GovernedPaperLifecycleReference",
    "GovernedPaperLifecycleRequestTest",
    "GovernedPaperLifecycleStop",
    "GovernedPaperLifecycleV1Trigger",
    "GovernedPaperProtectiveLifecycleEvidence",
    "GovernedPaperProtectiveLifecycleLedgerError",
    "GovernedPaperUnfulfilledObligation",
    "derive_governed_paper_protective_lifecycle_ledger",
    "governed_paper_protective_lifecycle_event_chain_intact",
    "governed_paper_protective_lifecycle_evidence_digest",
    "governed_paper_protective_lifecycle_evidence_to_dict",
    "governed_paper_protective_lifecycle_halted_at",
    "governed_paper_protective_lifecycle_ledger_rule",
    "governed_paper_protective_lifecycle_open_at",
    "governed_paper_protective_lifecycle_prefix_digest",
]
