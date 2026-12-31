"""The activation ``A_e`` of the own Family B edge at one instant (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``, item C-7).

Design authority: PRDV4 §1.5 (row B of the activation matrix, its hard rules and its execution conditions), the companion
``docs/crypto_core/s1_approved_doctrine_adoption_v1.md`` §3.3, §3.4 and §4.1, and decision D5 of
``docs/crypto_core/s1_own_history_measurement_doctrine_adoption_v1.md``. Paper-only, pure and fail-closed.

Four legs, each decided by its own producer and only composed here:

* the price regime and the volatility, liquidity, spread and modelled-latency columns, from the regime evidence;
* the fill rate of the last 20 orders, from the own-history evidence: DEGRADED or better needs more than 0.70. The leg names
  the exact class of a defined rate (decision D5), which is this leg's alone: OPTIMAL here is no OPTIMAL execution condition,
  because that also needs the exchange's latency and API health. This leg alone can owe a cold-start exception, and only
  while the incubation record excepts its class U4 at that instant;
* the measured latency and API health of the exchange (X-H1). No source of either is qualified, a simulated fill proves
  neither, and no exception covers them, so the production basis leaves this leg unproven and ``A_e`` is never PASS there.
  Only a test installs the ``test_only`` basis, and every timeline built on it names that basis.

One proven refusal refuses the activation whatever else is unknown; otherwise one unproven leg leaves it BLOCKED.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import dataclass
from enum import Enum

from crypto_core.validation.edge_artifact_core import EdgeArtifactError
from crypto_core.validation.governed_paper_own_history import (
    GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED,
    GovernedPaperExecutionClass,
    GovernedPaperOwnHistoryCheck,
    GovernedPaperOwnHistoryCheckName,
    GovernedPaperOwnHistoryCheckStatus,
)
from crypto_core.validation.governed_paper_regime_state import (
    GovernedPaperRegimeCheckReading,
    GovernedPaperRegimeStatus,
)

_PREFIX = "governed_paper_edge_activation"


class GovernedPaperEdgeActivationError(EdgeArtifactError):
    """Malformed input: no activation is represented over it."""


class GovernedPaperEdgeActivationStatus(str, Enum):
    PASS = "PASS"  # noqa: S105 - an activation status, not a credential
    FAIL = "FAIL"
    COLD_START_EXCEPTED = "COLD_START_EXCEPTED"
    BLOCKED = "BLOCKED"


class GovernedPaperEdgeActivationLegName(str, Enum):
    PRICE_REGIME = "price_regime"
    MARKET_STATE = "volatility_liquidity_spread_and_modelled_latency"
    EXCHANGE_HEALTH = "exchange_latency_and_api_health"
    FILL_RATE = "last_20_orders_fill_rate"


@dataclass(frozen=True)
class GovernedPaperEdgeActivationLeg:
    """One leg. ``execution_class`` belongs to the fill rate alone, and only to a defined one: a PASS always has an admitted
    class, a FAIL a refused one or none, and an unproven or excepted leg none."""

    name: GovernedPaperEdgeActivationLegName
    status: GovernedPaperEdgeActivationStatus
    reason: str
    execution_class: GovernedPaperExecutionClass | None = None


@dataclass(frozen=True)
class GovernedPaperEdgeActivation:
    """The composed status, the reason of the leg that decides it, and the legs."""

    status: GovernedPaperEdgeActivationStatus
    reason: str
    legs: tuple[GovernedPaperEdgeActivationLeg, ...]

    def fill_rate_class(self) -> GovernedPaperExecutionClass | None:
        """The class of the fill-rate leg, whatever the other legs leave the activation at."""

        return next(item.execution_class for item in self.legs if item.name is _FILL_RATE)


@dataclass(frozen=True)
class GovernedPaperExchangeHealthBasis:
    """What the X-H1 leg rests on: ``production`` proves nothing, ``test_only`` is a labelled synthetic statement."""

    basis_id: str
    proven: bool


GOVERNED_PAPER_EXCHANGE_HEALTH_PRODUCTION_BASIS = GovernedPaperExchangeHealthBasis("production", False)
_BASIS = GOVERNED_PAPER_EXCHANGE_HEALTH_PRODUCTION_BASIS  # tests alone install the test-only basis


def _fail(code: str) -> GovernedPaperEdgeActivationError:
    return GovernedPaperEdgeActivationError(f"{_PREFIX}:{code}")


def governed_paper_exchange_health_basis() -> GovernedPaperExchangeHealthBasis:
    """The active basis of the X-H1 leg; only the test-only one can ever state it proven."""

    basis = _BASIS
    if type(basis) is not GovernedPaperExchangeHealthBasis or (basis.basis_id, basis.proven) not in (
        ("production", False),
        ("test_only", True),
    ):
        raise _fail("exchange_health_basis_malformed")
    return basis


_PASS = GovernedPaperEdgeActivationStatus.PASS
_FAIL = GovernedPaperEdgeActivationStatus.FAIL
_EXCEPTED = GovernedPaperEdgeActivationStatus.COLD_START_EXCEPTED
_BLOCKED = GovernedPaperEdgeActivationStatus.BLOCKED
_FILL_RATE = GovernedPaperEdgeActivationLegName.FILL_RATE
_REGIME_STATUS = {
    GovernedPaperRegimeStatus.PASS: _PASS,
    GovernedPaperRegimeStatus.FAIL: _FAIL,
    GovernedPaperRegimeStatus.BLOCKED: _BLOCKED,
}


def governed_paper_regime_activation_leg(
    name: GovernedPaperEdgeActivationLegName, reading: GovernedPaperRegimeCheckReading
) -> GovernedPaperEdgeActivationLeg:
    """One leg the regime evidence proves (``governed_paper_regime_activation_legs``)."""

    if (
        name not in (GovernedPaperEdgeActivationLegName.PRICE_REGIME, GovernedPaperEdgeActivationLegName.MARKET_STATE)
        or type(reading) is not GovernedPaperRegimeCheckReading
        or type(reading.status) is not GovernedPaperRegimeStatus
    ):
        raise _fail("regime_leg_malformed")
    return GovernedPaperEdgeActivationLeg(name, _REGIME_STATUS[reading.status], reading.reason)


def governed_paper_exchange_health_leg() -> GovernedPaperEdgeActivationLeg:
    """The X-H1 leg on the active basis."""

    basis = governed_paper_exchange_health_basis()
    name = GovernedPaperEdgeActivationLegName.EXCHANGE_HEALTH
    if basis.proven:
        return GovernedPaperEdgeActivationLeg(name, _PASS, f"exchange_health_stated_by_the_{basis.basis_id}_basis")
    return GovernedPaperEdgeActivationLeg(name, _BLOCKED, "exchange_latency_and_api_health_unproven_x_h1")


def governed_paper_fill_rate_activation_leg(
    check: GovernedPaperOwnHistoryCheck, excepted_classes: Collection[str]
) -> GovernedPaperEdgeActivationLeg:
    """The fill-rate leg: the own-history check above 0.70, excepted only while every class it is open for is."""

    if (
        type(check) is not GovernedPaperOwnHistoryCheck
        or check.name is not GovernedPaperOwnHistoryCheckName.FILL_RATE_20
        or type(check.status) is not GovernedPaperOwnHistoryCheckStatus
        or not check.execution_class_fits()
    ):
        raise _fail("fill_rate_check_malformed")
    status = {
        GovernedPaperOwnHistoryCheckStatus.PASS: _PASS,
        GovernedPaperOwnHistoryCheckStatus.FAIL: _FAIL,
    }.get(check.status, _BLOCKED)
    if check.excepted_by(excepted_classes):
        status = _EXCEPTED
    return GovernedPaperEdgeActivationLeg(_FILL_RATE, status, check.reason, check.execution_class)


def _class_fits(leg: GovernedPaperEdgeActivationLeg) -> bool:
    found = leg.execution_class
    if found is None:
        return leg.name is not _FILL_RATE or leg.status is not _PASS
    return (
        type(found) is GovernedPaperExecutionClass
        and leg.name is _FILL_RATE
        and leg.status is (_PASS if found in GOVERNED_PAPER_EXECUTION_CLASSES_ADMITTED else _FAIL)
    )


def compose_governed_paper_edge_activation(
    legs: Sequence[GovernedPaperEdgeActivationLeg],
) -> GovernedPaperEdgeActivation:
    """The activation over distinct legs, the fill rate among them: FAIL dominates, then BLOCKED, then an exception."""

    found = tuple(legs)
    names = [item.name for item in found if type(item) is GovernedPaperEdgeActivationLeg]
    if (
        len(names) != len(found)
        or len(set(names)) != len(names)
        or GovernedPaperEdgeActivationLegName.EXCHANGE_HEALTH not in names
        or _FILL_RATE not in names
        or any(item.status is _EXCEPTED and item.name is not _FILL_RATE for item in found)
        or not all(_class_fits(item) for item in found)
    ):
        raise _fail("activation_legs_malformed")
    for status in (_FAIL, _BLOCKED, _EXCEPTED):
        deciding = next((item for item in found if item.status is status), None)
        if deciding is not None:
            return GovernedPaperEdgeActivation(status, f"{deciding.name.value}:{deciding.reason}", found)
    return GovernedPaperEdgeActivation(_PASS, "every_activation_leg_proven", found)


__all__ = [
    "GOVERNED_PAPER_EXCHANGE_HEALTH_PRODUCTION_BASIS",
    "GovernedPaperEdgeActivation",
    "GovernedPaperEdgeActivationError",
    "GovernedPaperEdgeActivationLeg",
    "GovernedPaperEdgeActivationLegName",
    "GovernedPaperEdgeActivationStatus",
    "GovernedPaperExchangeHealthBasis",
    "compose_governed_paper_edge_activation",
    "governed_paper_exchange_health_basis",
    "governed_paper_exchange_health_leg",
    "governed_paper_fill_rate_activation_leg",
    "governed_paper_regime_activation_leg",
]
