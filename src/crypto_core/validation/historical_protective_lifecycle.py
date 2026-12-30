"""Exact arithmetic of the S1 protective lifecycle (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1), as the engine applies it.

Design authority: ``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md`` sections 3 to 7 with the amendments A1
and A2, and ``docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md`` for the participation caps and the impact pause.
Paper-only and pure: no IO, clock, randomness, float or ``decimal`` context, and no engine, ledger or source is read here.

This module holds three things, and nothing else:

* the numbers of one verified position-management policy v3 as exact rationals (``historical_protective_numbers``), so no
  consumer carries a second copy of them;
* the stop of one evaluation (ST-2 to ST-9): both fixed components, the trailing component and the one-way effective stop;
* the state of one position schedule (RD-2 to RD-8, FC-1 to FC-7, PI-2 to PI-5, EX-10): its anchor, its references, its
  obligations, the closed quantity ``C``, the shared consumption ``F``, and from them the demand, the allowances and the
  splitting gate of each reference.

It decides no coordinate, trigger, book, authority or fill: ``historical_execution_economics`` does, and it is the only
caller that acts on these values. ``governed_paper_protective_lifecycle_ledger`` rebuilds every one of them with
arithmetic of its own and never calls this module, because an executor that agrees with itself proves nothing (VV-4).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction

from crypto_core.validation.edge_artifact_core import EdgeArtifactError
from crypto_core.validation.historical_position_management_policy import (
    HISTORICAL_PROTECTIVE_CLOSURE_KINDS,
    HISTORICAL_PROTECTIVE_INTEGRITY_KINDS,
    HISTORICAL_PROTECTIVE_REDUCTION_KINDS,
    HistoricalPositionManagementPolicy,
    HistoricalProtectiveObligationKind,
    historical_position_management_protective_method,
)

_PREFIX = "historical_protective_lifecycle"
_DAY_NS = 86_400_000_000_000
_GRID = 10**18  # the accepted quantity grid, scale 18
_KIND = HistoricalProtectiveObligationKind
_FULL_CLOSURE = frozenset((*HISTORICAL_PROTECTIVE_INTEGRITY_KINDS, *HISTORICAL_PROTECTIVE_CLOSURE_KINDS))


class HistoricalProtectiveLifecycleError(EdgeArtifactError):
    """An input outside the arithmetic's domain: a caller error, never a market fact."""


def _fail(code: str) -> HistoricalProtectiveLifecycleError:
    return HistoricalProtectiveLifecycleError(f"{_PREFIX}:{code}")


# --- the numbers of one verified policy ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class HistoricalProtectiveNumbers:
    """Every number of one policy v3 the lifecycle reads, exact; ``splitting_construction_proven`` is False while the
    policy names no compliant splitting construction (OD-5)."""

    atr_multiple: Fraction
    initial_stop_fraction: Fraction
    tightening_period_ns: int
    tightening_factor: Fraction
    tightening_milestones: int
    kill_switch_width_level: int
    kill_switch_width_factor: Fraction
    system_state_1_width_factor: Fraction
    system_state_2_width_factor: Fraction
    reduction_fraction: Fraction
    system_state_2_reduction_period_ns: int
    kill_switch_3_deadline_ns: int
    system_state_3_deadline_ns: int
    participation_rate: Fraction
    participation_rate_crisis_or_unknown: Fraction
    market_volume_parent_ratio: Fraction
    impact_pause_ratio: Fraction
    impact_pause_ns: int
    unusable_book_retry_ns: int
    splitting_parent_ratio: Fraction
    splitting_construction_proven: bool


def historical_protective_numbers(policy: HistoricalPositionManagementPolicy) -> HistoricalProtectiveNumbers | None:
    """The numbers of ``policy`` when it is a policy v3, else None. The caller has verified the policy."""

    method = historical_position_management_protective_method(policy)
    if method is None:
        return None
    return HistoricalProtectiveNumbers(
        atr_multiple=Fraction(policy.stop_atr_multiple),
        initial_stop_fraction=Fraction(policy.initial_stop_fraction),
        tightening_period_ns=policy.stop_tightening_period_ns,
        tightening_factor=Fraction(policy.stop_tightening_factor),
        tightening_milestones=method.tightening_milestones,
        kill_switch_width_level=method.kill_switch_width_level,
        kill_switch_width_factor=Fraction(method.kill_switch_width_factor),
        system_state_1_width_factor=Fraction(method.system_state_1_width_factor),
        system_state_2_width_factor=Fraction(method.system_state_2_width_factor),
        reduction_fraction=Fraction(method.reduction_fraction),
        system_state_2_reduction_period_ns=method.system_state_2_reduction_period_ns,
        kill_switch_3_deadline_ns=method.kill_switch_3_deadline_ns,
        system_state_3_deadline_ns=method.system_state_3_deadline_ns,
        participation_rate=Fraction(method.participation_rate),
        participation_rate_crisis_or_unknown=Fraction(method.participation_rate_crisis_or_unknown),
        market_volume_parent_ratio=Fraction(method.market_volume_parent_ratio),
        impact_pause_ratio=Fraction(method.impact_pause_ratio),
        impact_pause_ns=method.impact_pause_ns,
        unusable_book_retry_ns=method.unusable_book_retry_ns,
        splitting_parent_ratio=Fraction(method.splitting_parent_ratio),
        splitting_construction_proven=method.compliant_splitting_construction != "",
    )


# --- the stop -----------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class HistoricalProtectiveStopLevels:
    """One evaluation of the stop: the milestone, the width in force and the three components beside the one-way stop."""

    milestone: int
    width: Fraction
    initial_stop: Fraction
    atr_stop: Fraction
    trailing_stop: Fraction
    effective_stop: Fraction


def historical_protective_opening_stop(
    numbers: HistoricalProtectiveNumbers, *, sign: int, basis: Fraction, atr: Fraction
) -> Fraction:
    """ST-8's first ``S_prev``: the opening price less (LONG) or plus (SHORT) the normal width ``W0``."""

    return basis - sign * min(numbers.atr_multiple * atr, numbers.initial_stop_fraction * basis)


def historical_protective_stop_levels(  # noqa: PLR0913 - the inputs of ST-2 to ST-9
    numbers: HistoricalProtectiveNumbers,
    *,
    sign: int,
    basis: Fraction,
    atr: Fraction,
    elapsed_ns: int,
    favourable: Fraction,
    previous: Fraction,
    kill_switch_level: int,
    system_state_level: int,
) -> HistoricalProtectiveStopLevels:
    """The stop ``elapsed_ns`` after the opening, from the favourable reference H, the last effective stop and the proven
    lower bounds of the two risk states (0: none proven, which contributes no factor and proves no health)."""

    if sign not in (1, -1) or elapsed_ns < 0:
        raise _fail("stop_inputs_invalid")
    atr_distance = numbers.atr_multiple * atr
    initial_distance = numbers.initial_stop_fraction * basis
    normal = min(atr_distance, initial_distance)
    milestone = min(numbers.tightening_milestones, elapsed_ns // numbers.tightening_period_ns)
    decayed = atr_distance * numbers.tightening_factor**milestone
    widths = [initial_distance, decayed]
    if kill_switch_level >= numbers.kill_switch_width_level:
        widths.append(normal * numbers.kill_switch_width_factor)
    if system_state_level >= 2:  # noqa: PLR2004 - SS-2, and every state above it, has the SS-2 factor (ST-6)
        widths.append(normal * numbers.system_state_2_width_factor)
    elif system_state_level == 1:
        widths.append(normal * numbers.system_state_1_width_factor)
    width = min(widths)
    initial_stop = basis - sign * initial_distance
    atr_stop = basis - sign * decayed
    trailing_stop = favourable - sign * width
    nearest = max if sign > 0 else min
    return HistoricalProtectiveStopLevels(
        milestone=milestone,
        width=width,
        initial_stop=initial_stop,
        atr_stop=atr_stop,
        trailing_stop=trailing_stop,
        effective_stop=nearest(previous, initial_stop, atr_stop, trailing_stop),
    )


# --- one position schedule ------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class HistoricalProtectiveReference:
    """One PI-2 reference: its instant, its parent quantity and the ADV frozen there (None while unproven).

    ``parents`` holds one quantity. It holds two only when the proof that started the reference carries no order against a
    fill of its own nanosecond: the position before and after that fill. Which of them counts is then unproven, and so is
    every test on it, also one that both of them would answer alike (FC-3, EX-10, CO-5).
    """

    start_ns: int
    parents: tuple[Fraction, ...]
    adv: Fraction | None

    def exceeds(self, ratio: Fraction) -> bool | None:
        """Whether the parent quantity is strictly above ``ratio x ADV``; None when either of the two is unproven."""

        if self.adv is None or len(self.parents) != 1:
            return None
        return self.parents[0] > ratio * self.adv


class HistoricalProtectiveScheduleState:
    """The one schedule of one position from its first obligation to verified zero (FC-1)."""

    def __init__(
        self,
        numbers: HistoricalProtectiveNumbers,
        *,
        anchor_ns: int,
        quantity: Fraction,
        reference: tuple[Fraction, ...],
    ) -> None:
        if quantity <= 0 or not reference:
            raise _fail("anchor_quantity_not_positive")
        self.numbers = numbers
        self.anchor_ns = anchor_ns
        self.anchor_quantity = quantity
        self._parents = reference
        self.shared: HistoricalProtectiveReference | None = None
        self.full: HistoricalProtectiveReference | None = None
        self.full_ns: int | None = None
        self.closed_at_full = Fraction(0)
        self.quantity_at_full = Fraction(0)
        self.closed = Fraction(0)  # C(t): every verified close-only fill since the anchor
        self.consumed = Fraction(0)  # F(t): the v2 child fills among them
        self.opened: dict[HistoricalProtectiveObligationKind, int] = {}

    # -- obligations --

    def requires_full_closure(self) -> bool:
        return any(kind in _FULL_CLOSURE for kind in self.opened)

    def starts_a_reference(self, kind: HistoricalProtectiveObligationKind) -> bool:
        """Whether an obligation of ``kind`` opened now would start a reference: the first one, or the first full closure
        on a schedule a reduction opened (FC-3)."""

        return not self.opened or (kind in _FULL_CLOSURE and not self.requires_full_closure())

    def add(
        self,
        kind: HistoricalProtectiveObligationKind,
        *,
        time_ns: int,
        adv: Fraction | None,
        parents: tuple[Fraction, ...] | None = None,
    ) -> None:
        """Open one obligation of a kind the schedule does not hold yet; ``adv`` is the reading at ``time_ns``."""

        if kind in self.opened:
            raise _fail("obligation_kind_already_open")
        first = not self.opened
        joins = not first and self.starts_a_reference(kind)
        if first:
            self.shared = HistoricalProtectiveReference(self.anchor_ns, self._parents, adv)
        self.opened[kind] = time_ns
        if first and kind in _FULL_CLOSURE:
            self.full_ns, self.quantity_at_full = time_ns, self.anchor_quantity
        elif joins:
            self.full_ns, self.closed_at_full, self.quantity_at_full = time_ns, self.closed, self.remaining
            self.full = HistoricalProtectiveReference(time_ns, parents or (self.remaining,), adv)

    @property
    def references(self) -> tuple[HistoricalProtectiveReference, ...]:
        """The references that have started. Two that coincide give the same answers, so one of them decides (PI-5)."""

        return tuple(item for item in (self.shared, self.full) if item is not None)

    @property
    def remaining(self) -> Fraction:
        return self.anchor_quantity - self.closed

    def record_fill(self, quantity: Fraction, *, child: bool) -> None:
        """One verified close-only fill, once; ``child`` when a v2 child filled it (PI-4)."""

        if quantity <= 0 or quantity > self.remaining:
            raise _fail("fill_outside_the_remaining_position")
        self.closed += quantity
        if child:
            self.consumed += quantity

    # -- demand --

    def deadline(self, kind: HistoricalProtectiveObligationKind) -> int | None:
        """The obligation's own deadline; None for ``KS2_REDUCE``, which has none, and for a kind not open."""

        opened = self.opened.get(kind)
        if opened is None or kind is _KIND.KS2_REDUCE:
            return None
        spans = {
            _KIND.KS3_CLOSE: self.numbers.kill_switch_3_deadline_ns,
            _KIND.SS3_CLOSE: self.numbers.system_state_3_deadline_ns,
            _KIND.SS2_REDUCE: self.numbers.system_state_2_reduction_period_ns,
        }
        return opened + spans.get(kind, 0)

    def full_deadline(self) -> int | None:
        """FC-4: the earliest deadline among the open KS-3 and SS-3 closures. ``D_ss2`` never enters it."""

        deadlines = [self.deadline(kind) for kind in HISTORICAL_PROTECTIVE_CLOSURE_KINDS if kind in self.opened]
        return min(deadlines) if deadlines else None  # type: ignore[type-var]

    def reduction_target(self, time_ns: int) -> Fraction:
        """RD-8: the larger target of the open reductions, never their sum."""

        half = self.numbers.reduction_fraction * self.anchor_quantity
        target = Fraction(0)
        if _KIND.KS2_REDUCE in self.opened:
            target = half
        started = self.opened.get(_KIND.SS2_REDUCE)
        if started is not None:
            elapsed = Fraction(time_ns - started, self.numbers.system_state_2_reduction_period_ns)
            target = max(target, half * min(Fraction(1), max(Fraction(0), elapsed)))
        return target

    def closure_target(self, time_ns: int) -> Fraction:
        """FC-5, and HC-11c where full closure opened the schedule; zero without a KS-3 or SS-3 closure."""

        deadline = self.full_deadline()
        if deadline is None or self.full_ns is None:
            return Fraction(0)
        if deadline <= self.full_ns:
            return self.anchor_quantity
        elapsed = Fraction(time_ns - self.full_ns, deadline - self.full_ns)
        return self.closed_at_full + self.quantity_at_full * min(Fraction(1), max(Fraction(0), elapsed))

    def demand(self, time_ns: int) -> Fraction:
        """FC-6: the larger target less what is closed; the whole remainder while the integrity class is open (FC-8)."""

        if any(kind in self.opened for kind in HISTORICAL_PROTECTIVE_INTEGRITY_KINDS):
            return self.remaining
        return max(Fraction(0), max(self.reduction_target(time_ns), self.closure_target(time_ns)) - self.closed)

    # -- caps and the splitting gate --

    def splitting_gates(self) -> tuple[bool | None, ...]:
        """EX-10 per started reference: True where the gate blocks, None where that is unproven."""

        if self.numbers.splitting_construction_proven:
            return tuple(False for _ in self.references)
        return tuple(item.exceeds(self.numbers.splitting_parent_ratio) for item in self.references)

    def allowances(self, time_ns: int, *, rate: Fraction) -> tuple[Fraction, ...] | None:
        """``R_j`` of every participation cap that applies, or None when one of them, or whether it applies, is unproven.

        P-A applies to every reference while a KS-3 closure is open. P-B applies where the parent exceeds its share of the
        ADV; such a parent also exceeds the splitting ratio, so this construction derives no child behind it and reads no
        market volume here: an applicable P-B leaves the allowance unproven.
        """

        found: list[Fraction] = []
        for item in self.references:
            if item.adv is None or item.exceeds(self.numbers.market_volume_parent_ratio) is not False:
                return None
            if _KIND.KS3_CLOSE in self.opened:
                cap = rate * item.adv * Fraction(time_ns - item.start_ns, _DAY_NS)
                found.append(max(Fraction(0), cap - self.consumed))
        return tuple(found)

    def serving(self) -> HistoricalProtectiveObligationKind | None:
        """The strongest open obligation, in CO-4's order: the one the next attempt serves."""

        for kind in HistoricalProtectiveObligationKind:
            if kind in self.opened:
                return kind
        return None

    def reductions(self) -> tuple[HistoricalProtectiveObligationKind, ...]:
        return tuple(kind for kind in HISTORICAL_PROTECTIVE_REDUCTION_KINDS if kind in self.opened)


# --- one request ----------------------------------------------------------------------------------------------------------


def historical_protective_request(bounds: Iterable[Fraction], *, strictly_below: Fraction) -> Fraction:
    """EX-7: the largest grid quantity at most every one of ``bounds`` and strictly below ``strictly_below``; zero when no
    positive quantity on the grid is. Truncation never moves a request up, and the strict bound stays strict."""

    units = [(bound.numerator * _GRID) // bound.denominator for bound in bounds]
    scaled = strictly_below * _GRID
    units.append(-((-scaled.numerator) // scaled.denominator) - 1)
    return Fraction(max(0, min(units)), _GRID)


def historical_protective_impact(price: Fraction, decision_mid: Fraction) -> Fraction:
    """PI-7: ``|fill price - decision mid| / decision mid`` of one fill, exact; the mid is positive."""

    if decision_mid <= 0:
        raise _fail("decision_mid_not_positive")
    return abs(price - decision_mid) / decision_mid


__all__ = [
    "HistoricalProtectiveLifecycleError",
    "HistoricalProtectiveNumbers",
    "HistoricalProtectiveReference",
    "HistoricalProtectiveScheduleState",
    "HistoricalProtectiveStopLevels",
    "historical_protective_impact",
    "historical_protective_numbers",
    "historical_protective_opening_stop",
    "historical_protective_request",
    "historical_protective_stop_levels",
]
