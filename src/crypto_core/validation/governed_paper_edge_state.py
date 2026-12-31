"""The PRDV4 §1.6 edge state machine as one deterministic replay (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``, item C-4).

Design authority: PRDV4 §1.6; decisions D3, P-2 and P-3 with the readings RD-1 to RD-7 of
``docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md``. Paper-only, exact, deterministic and fail-closed; no
IO, clock, randomness, network or environment. ``governed_paper_own_history`` measures what each coordinate proves about an
edge; this module only turns an ordered series of such observations into states. It measures nothing and approves nothing.

* Coordinates. A coordinate is ``(time_ns, phase)`` in the engine's equal-instant order. Each has one observation and makes
  at most one transition; conditions on time read ``time_ns`` alone. Between two observations nothing the edge's health
  reads has changed, so the earlier one holds until the later one, and a 48-hour deadline between them is evaluated on it.
* Start. ``STATE_NOT_ESTABLISHED`` is an evidence status, never a state. The first proven score establishes ACTIVE or
  WARNING; a proven disable condition (a drawdown breach, or a score below 0.30) establishes DISABLED whatever else is
  missing.
* Unknown observations. An observation whose score or drawdown may have a value nobody knows yet can hide a disable. It
  stays open until that is decided, and a disable found then acts at THAT coordinate, never earlier; the 48 hours of its
  recovery can begin there too, with what that coordinate itself proves. While one is open no state is proven, none is
  established and no recovery ends. Nothing here ever closes one by age.
* Recovery. DISABLED leaves only for WARNING, after 48 hours over which every observation proved a score of at least 0.40
  and no disable condition, each at its own coordinate. A later discovery proves nothing about that interval, an unknown
  observation restarts it, and ACTIVE needs a later coordinate.
* Episodes. Every transition into DISABLED is one, a first established DISABLED included. The second one inside
  ``(t - 30 days, t]`` enters QUARANTINE instead. A release from QUARANTINE is none.
* Quarantine. No score and no lapse of time ends it. A release names the entry it ends, comes at least 14 days after it,
  carries no refusal from its own verification and cites a revalidation no earlier release consumed. It returns the edge to
  DISABLED, where a new 48-hour proof starts.
"""

from __future__ import annotations

import bisect
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from crypto_core.validation.edge_artifact_core import EdgeArtifactError
from crypto_core.validation.historical_execution_economics import HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES
from crypto_core.validation.historical_execution_economics_policy import historical_execution_wire_int_is_valid

_PREFIX = "governed_paper_edge_state"
_HOUR_NS = 3_600 * 1_000_000_000
_DAY_NS = 24 * _HOUR_NS

GOVERNED_PAPER_EDGE_RECOVERY_NS = 48 * _HOUR_NS  # PRDV4 §1.6 hysteresis
GOVERNED_PAPER_EDGE_EPISODE_WINDOW_NS = 30 * _DAY_NS  # PRDV4 §1.6: 2+ DISABLED transitions in 30 days
GOVERNED_PAPER_EDGE_QUARANTINE_NS = 14 * _DAY_NS  # PRDV4 §1.6: locked out for 14 days minimum
_EPISODES_TO_QUARANTINE = 2


class GovernedPaperEdgeStateError(EdgeArtifactError):
    """Malformed observations or releases: no state is represented over them."""


class GovernedPaperEdgeState(str, Enum):
    """The four PRDV4 states, and the evidence status that none is established."""

    STATE_NOT_ESTABLISHED = "STATE_NOT_ESTABLISHED"
    ACTIVE = "ACTIVE"
    WARNING = "WARNING"
    DISABLED = "DISABLED"
    QUARANTINE = "QUARANTINE"


GOVERNED_PAPER_EDGE_REFUSING_STATES = (GovernedPaperEdgeState.DISABLED, GovernedPaperEdgeState.QUARANTINE)


@dataclass(frozen=True)
class GovernedPaperEdgeObservation:
    """What is proven about an edge's health at one coordinate, from what is known there.

    ``breach`` is a proven drawdown at or above the family's limit. The three comparisons are of the exact score and are
    None together while it has no proven value. ``open`` says that a value behind this observation may exist unknown;
    ``settles_ns`` is then the first instant at which it is decided whether it hid a disable condition (None: never, from this
    evidence) and ``hidden_disable`` the answer: with one proven it is decided there, and without any only once every input
    behind it is known.
    """

    time_ns: int
    phase: int
    breach: bool
    below_0_30: bool | None
    at_least_0_40: bool | None
    at_least_0_70: bool | None
    open: bool = False
    settles_ns: int | None = None
    hidden_disable: bool = False


@dataclass(frozen=True)
class GovernedPaperEdgeRelease:
    """One quarantine release after its own verification; ``refusal`` names what that verification found wrong ("": nothing).

    ``revalidation_ids`` are the identities of the validation evidence it consumes when it is granted.
    """

    release_id: str
    quarantine_entry_ns: int
    release_ns: int
    revalidation_ids: tuple[str, ...]
    refusal: str


@dataclass(frozen=True)
class GovernedPaperEdgeTransition:
    """One transition at its coordinate. ``episode`` numbers the DISABLED episodes of the lineage from 1."""

    time_ns: int
    phase: int
    previous: GovernedPaperEdgeState
    state: GovernedPaperEdgeState
    cause: str
    episode: int | None


@dataclass(frozen=True)
class GovernedPaperEdgeReleaseResult:
    """What became of one release at its coordinate: granted, or the reason it was refused."""

    release_id: str
    release_ns: int
    granted: bool
    reason: str


@dataclass(frozen=True)
class GovernedPaperEdgeStatus:
    """The state in force from ``(time_ns, phase)`` on. It is proven only while ``open_observations`` is 0; DISABLED and
    QUARANTINE refuse either way, because an open observation can only add to what they rest on."""

    time_ns: int
    phase: int
    state: GovernedPaperEdgeState
    open_observations: int


@dataclass(frozen=True)
class GovernedPaperEdgeStateHistory:
    """Every transition, release result and change of status of one replay, in coordinate order."""

    transitions: tuple[GovernedPaperEdgeTransition, ...]
    releases: tuple[GovernedPaperEdgeReleaseResult, ...]
    statuses: tuple[GovernedPaperEdgeStatus, ...]

    def at(self, time_ns: int, phase: int) -> GovernedPaperEdgeStatus:
        """The status in force at one coordinate, that coordinate's own transition included."""

        index = bisect.bisect_right(self.statuses, (time_ns, phase), key=lambda item: (item.time_ns, item.phase)) - 1
        if index < 0:
            return GovernedPaperEdgeStatus(time_ns, phase, GovernedPaperEdgeState.STATE_NOT_ESTABLISHED, 0)
        return self.statuses[index]


def _fail(code: str) -> GovernedPaperEdgeStateError:
    return GovernedPaperEdgeStateError(f"{_PREFIX}:{code}")


def _instant(value: object, name: str) -> int:
    if not historical_execution_wire_int_is_valid(value, minimum=0):
        raise _fail(f"{name}_invalid")
    return value  # type: ignore[return-value]


def _canonical_observation(item: object) -> GovernedPaperEdgeObservation:
    if type(item) is not GovernedPaperEdgeObservation:
        raise _fail("observation_malformed")
    _instant(item.time_ns, "observation_time_ns")
    if type(item.phase) is not int or not 0 <= item.phase < len(HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES):
        raise _fail("observation_phase_invalid")
    comparisons = (item.below_0_30, item.at_least_0_40, item.at_least_0_70)
    if any(type(value) is not bool for value in (item.breach, item.open, item.hidden_disable)):
        raise _fail("observation_malformed")
    if comparisons != (None, None, None):
        # the order of the thresholds leaves four answers a score can give
        if any(type(value) is not bool for value in comparisons) or comparisons not in (
            (True, False, False),
            (False, False, False),
            (False, True, False),
            (False, True, True),
        ):
            raise _fail("observation_comparisons_inconsistent")
    if item.settles_ns is not None and _instant(item.settles_ns, "observation_settles_ns") <= item.time_ns:
        raise _fail("observation_settles_before_it_is_open")
    if not item.open and (item.settles_ns is not None or item.hidden_disable):
        raise _fail("observation_settled_twice")
    if item.hidden_disable and item.settles_ns is None:
        raise _fail("observation_malformed")
    if item.open and (item.breach or comparisons != (None, None, None)):
        raise _fail("observation_open_although_it_proves_a_reading")
    return item


def _canonical_release(item: object) -> GovernedPaperEdgeRelease:
    if (
        type(item) is not GovernedPaperEdgeRelease
        or type(item.release_id) is not str
        or type(item.refusal) is not str
        or type(item.revalidation_ids) is not tuple
        or any(type(name) is not str or not name for name in item.revalidation_ids)
    ):
        raise _fail("release_malformed")
    _instant(item.quarantine_entry_ns, "quarantine_entry_ns")
    _instant(item.release_ns, "release_ns")
    return item


class _Machine:
    """The replay's own state; every method acts at one coordinate."""

    def __init__(self, releases: Sequence[GovernedPaperEdgeRelease]) -> None:
        self.state = GovernedPaperEdgeState.STATE_NOT_ESTABLISHED
        self.releases = list(releases)
        self.last_at = (-1, 0)
        self.episodes: list[int] = []
        self.quarantined_ns = -1
        self.proof_from_ns: int | None = None  # the start of the running 48-hour proof
        self.never_settled = 0
        self.unsettled: list[tuple[int, bool]] = []  # (settles, whether a disable shows then) of the open observations
        self.consumed: set[str] = set()
        self.transitions: list[GovernedPaperEdgeTransition] = []
        self.results: list[GovernedPaperEdgeReleaseResult] = []
        self.statuses: list[GovernedPaperEdgeStatus] = []

    @property
    def open_count(self) -> int:
        return self.never_settled + len(self.unsettled)

    def _move(self, at: tuple[int, int], state: GovernedPaperEdgeState, cause: str, episode: int | None = None) -> None:
        self.transitions.append(GovernedPaperEdgeTransition(*at, self.state, state, cause, episode))
        self.state = state

    def _disable(self, at: tuple[int, int], cause: str) -> None:
        self.proof_from_ns = None
        if self.state in GOVERNED_PAPER_EDGE_REFUSING_STATES:
            return  # the same episode goes on
        self.episodes.append(at[0])
        recent = [item for item in self.episodes if item > at[0] - GOVERNED_PAPER_EDGE_EPISODE_WINDOW_NS]
        if len(recent) >= _EPISODES_TO_QUARANTINE:
            self.quarantined_ns = at[0]
            self._move(at, GovernedPaperEdgeState.QUARANTINE, cause, len(self.episodes))
        else:
            self._move(at, GovernedPaperEdgeState.DISABLED, cause, len(self.episodes))

    def _release(self, at: tuple[int, int]) -> None:
        """Every release due at this coordinate."""

        while self.releases and self.releases[0].release_ns <= at[0]:
            item = self.releases.pop(0)
            reason = item.refusal
            if not reason and self.state is not GovernedPaperEdgeState.QUARANTINE:
                reason = "no_quarantine_in_force"
            if not reason and item.quarantine_entry_ns != self.quarantined_ns:
                reason = "names_another_quarantine"
            if not reason and item.release_ns < self.quarantined_ns + GOVERNED_PAPER_EDGE_QUARANTINE_NS:
                reason = "before_the_14_day_minimum"
            if not reason and self.consumed.intersection(item.revalidation_ids):
                reason = "revalidation_consumed_by_an_earlier_release"
            self.results.append(GovernedPaperEdgeReleaseResult(item.release_id, item.release_ns, not reason, reason))
            if not reason:
                self.consumed.update(item.revalidation_ids)
                self.proof_from_ns = None
                self._move(at, GovernedPaperEdgeState.DISABLED, "quarantine_released")

    def _settle(self, now_ns: int) -> bool:
        """Close what is known by now; whether that shows a disable."""

        due = [item for item in self.unsettled if item[0] <= now_ns]
        self.unsettled = [item for item in self.unsettled if item[0] > now_ns]
        return any(hidden for _, hidden in due)

    def _recover(self, at: tuple[int, int], item: GovernedPaperEdgeObservation) -> None:
        if item.at_least_0_40 is not True or item.open:
            self.proof_from_ns = None
            return
        if self.proof_from_ns is None:
            self.proof_from_ns = at[0]
        if at[0] - self.proof_from_ns >= GOVERNED_PAPER_EDGE_RECOVERY_NS and not self.open_count:
            self.proof_from_ns = None
            self._move(at, GovernedPaperEdgeState.WARNING, "recovered_after_48_hours_at_or_above_0_40")

    def evaluate(self, at: tuple[int, int], item: GovernedPaperEdgeObservation) -> None:
        """One atomic evaluation: what settled, a release, then what this coordinate itself proves."""

        self.last_at = at
        found = self._settle(at[0])
        refusing = self.state in GOVERNED_PAPER_EDGE_REFUSING_STATES
        self._release(at)
        if item.breach:
            self._disable(at, "drawdown_at_or_above_the_family_limit")
        elif item.below_0_30:
            self._disable(at, "edge_health_below_0_30")
        else:
            if found and not refusing:  # it lies behind this coordinate, whose own proof can already begin the recovery
                self._disable(at, "disable_condition_known_later")
            if self.state is GovernedPaperEdgeState.DISABLED:
                self._recover(at, item)
            elif self.state is not GovernedPaperEdgeState.QUARANTINE and item.at_least_0_70 is not None:
                target = GovernedPaperEdgeState.ACTIVE if item.at_least_0_70 else GovernedPaperEdgeState.WARNING
                established = self.state is not GovernedPaperEdgeState.STATE_NOT_ESTABLISHED
                if target is not self.state and (established or not self.open_count):
                    self._move(
                        at, target, "edge_health_at_or_above_0_70" if item.at_least_0_70 else "edge_health_below_0_70"
                    )
        status = GovernedPaperEdgeStatus(*at, self.state, self.open_count)
        if not self.statuses or (status.state, status.open_observations) != (
            self.statuses[-1].state,
            self.statuses[-1].open_observations,
        ):
            self.statuses.append(status)

    def observe(self, item: GovernedPaperEdgeObservation) -> None:
        # While the edge is disabled nothing can hide a further episode, so only the interrupted proof matters then.
        if item.open and self.state not in GOVERNED_PAPER_EDGE_REFUSING_STATES:
            if item.settles_ns is None:
                self.never_settled += 1
            else:
                self.unsettled.append((item.settles_ns, item.hidden_disable))
        self.evaluate((item.time_ns, item.phase), item)

    def deadline(self) -> tuple[int, int] | None:
        """The coordinate at which the running proof reaches 48 hours, the first phase of that instant, while it is still
        ahead. Once it has passed with an observation open, only a later observation can end the recovery."""

        if self.state is not GovernedPaperEdgeState.DISABLED or self.proof_from_ns is None:
            return None
        due = (self.proof_from_ns + GOVERNED_PAPER_EDGE_RECOVERY_NS, 0)
        return due if due > self.last_at else None


def replay_governed_paper_edge_states(
    observations: Sequence[GovernedPaperEdgeObservation],
    releases: Sequence[GovernedPaperEdgeRelease] = (),
    *,
    horizon_ns: int,
) -> GovernedPaperEdgeStateHistory:
    """The state history of one edge over ``[first observation, horizon_ns)`` (module docstring).

    ``observations`` hold one entry per coordinate, strictly increasing, at every coordinate where anything the edge's
    health reads changes; ``releases`` come in release order. Every instant at which an open observation settles and every
    release instant needs an observation of its own in the first phase: what is known changes there. Pure.
    """

    _instant(horizon_ns, "horizon_ns")
    items = [_canonical_observation(item) for item in observations]
    keys = [(item.time_ns, item.phase) for item in items]
    if any(later <= earlier for earlier, later in zip(keys, keys[1:], strict=False)):
        raise _fail("observations_not_strictly_increasing")
    if keys and keys[-1][0] >= horizon_ns:
        raise _fail("observation_at_or_after_the_horizon")
    found = [_canonical_release(item) for item in releases]
    if any(later.release_ns < earlier.release_ns for earlier, later in zip(found, found[1:], strict=False)):
        raise _fail("releases_not_ordered")
    present = set(keys)
    needed = {item.settles_ns for item in items if item.settles_ns is not None}
    needed.update(item.release_ns for item in found if keys and item.release_ns >= keys[0][0])
    if any(instant < horizon_ns and (instant, 0) not in present for instant in needed):
        raise _fail("no_observation_where_the_knowledge_changes")
    machine = _Machine([item for item in found if item.release_ns < horizon_ns])
    last: GovernedPaperEdgeObservation | None = None

    def pass_deadline(before: tuple[int, int]) -> None:
        # the last observation still holds at the deadline, or it would not be the last one before it
        due = machine.deadline()
        if last is not None and due is not None and due < before:
            machine.evaluate(due, last)

    for item, key in zip(items, keys, strict=True):
        pass_deadline(key)
        machine.observe(item)
        last = item
    pass_deadline((horizon_ns, 0))
    return GovernedPaperEdgeStateHistory(tuple(machine.transitions), tuple(machine.results), tuple(machine.statuses))


__all__ = [
    "GOVERNED_PAPER_EDGE_EPISODE_WINDOW_NS",
    "GOVERNED_PAPER_EDGE_QUARANTINE_NS",
    "GOVERNED_PAPER_EDGE_RECOVERY_NS",
    "GOVERNED_PAPER_EDGE_REFUSING_STATES",
    "GovernedPaperEdgeObservation",
    "GovernedPaperEdgeRelease",
    "GovernedPaperEdgeReleaseResult",
    "GovernedPaperEdgeState",
    "GovernedPaperEdgeStateError",
    "GovernedPaperEdgeStateHistory",
    "GovernedPaperEdgeStatus",
    "GovernedPaperEdgeTransition",
    "replay_governed_paper_edge_states",
]
