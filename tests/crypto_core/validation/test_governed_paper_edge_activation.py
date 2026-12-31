"""The activation of the own Family B edge: its legs, their composition and the X-H1 basis
(S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1).

SYNTHETIC TEST VALUES ONLY: every reading here is a hand-made fixture of its producer's own type.
"""

from __future__ import annotations

import itertools
from dataclasses import replace

import pytest

from crypto_core.validation import governed_paper_edge_activation as activation
from crypto_core.validation.governed_paper_edge_activation import (
    GOVERNED_PAPER_EXCHANGE_HEALTH_PRODUCTION_BASIS,
    GovernedPaperEdgeActivationError,
    GovernedPaperEdgeActivationLeg,
    GovernedPaperEdgeActivationLegName,
    GovernedPaperEdgeActivationStatus,
    GovernedPaperExchangeHealthBasis,
    compose_governed_paper_edge_activation,
    governed_paper_exchange_health_basis,
    governed_paper_exchange_health_leg,
    governed_paper_fill_rate_activation_leg,
    governed_paper_regime_activation_leg,
)
from crypto_core.validation.governed_paper_own_history import (
    GovernedPaperOwnHistoryCheck,
    GovernedPaperOwnHistoryCheckName,
    GovernedPaperOwnHistoryCheckStatus,
)
from crypto_core.validation.governed_paper_regime_state import (
    GovernedPaperRegimeCheckReading,
    GovernedPaperRegimeStatus,
)

Name, Status = GovernedPaperEdgeActivationLegName, GovernedPaperEdgeActivationStatus
PASS, FAIL, EXCEPTED, BLOCKED = Status.PASS, Status.FAIL, Status.COLD_START_EXCEPTED, Status.BLOCKED
Check, Decided = GovernedPaperOwnHistoryCheck, GovernedPaperOwnHistoryCheckStatus
FILL_RATE = GovernedPaperOwnHistoryCheckName.FILL_RATE_20
TEST_ONLY = GovernedPaperExchangeHealthBasis("test_only", True)
OTHERS = (Name.PRICE_REGIME, Name.MARKET_STATE, Name.EXCHANGE_HEALTH)


def refused(code: str):  # noqa: ANN201
    return pytest.raises(GovernedPaperEdgeActivationError, match=f"^governed_paper_edge_activation:{code}$")


def leg(name: Name, status: Status) -> GovernedPaperEdgeActivationLeg:
    return GovernedPaperEdgeActivationLeg(name, status, f"{name.name.lower()}_{status.name.lower()}")


def test_the_composition_is_exact_for_every_combination_of_legs() -> None:
    """One proven refusal refuses, then one unproven leg blocks, then the excepted fill rate excepts; else it is proven."""

    seen = set()
    for others in itertools.product((PASS, FAIL, BLOCKED), repeat=3):
        for fill_rate in Status:
            legs = tuple(leg(name, status) for name, status in zip((*OTHERS, Name.FILL_RATE), (*others, fill_rate)))
            found = compose_governed_paper_edge_activation(legs)
            statuses = {*others, fill_rate}
            expected = next((item for item in (FAIL, BLOCKED, EXCEPTED) if item in statuses), PASS)
            assert (found.status, found.legs) == (expected, legs)
            if expected is PASS:
                assert found.reason == "every_activation_leg_proven"
            else:  # the first leg of the deciding status is named
                first = next(item for item in legs if item.status is expected)
                assert found.reason == f"{first.name.value}:{first.reason}"
            seen.add(expected)
    assert seen == set(Status)


def test_the_health_and_fill_rate_legs_are_never_left_out_and_only_the_fill_rate_is_ever_excepted() -> None:
    whole = tuple(leg(name, PASS) for name in (*OTHERS, Name.FILL_RATE))
    assert compose_governed_paper_edge_activation(whole[2:]).status is PASS  # the gate reads the regime legs separately
    for legs in (
        whole[:3],  # no fill rate
        (*whole[:2], whole[3]),  # no exchange health
        (*whole, whole[0]),
        (),
        (*whole[:3], object()),
        *((*(item for item in whole if item.name is not name), leg(name, EXCEPTED)) for name in OTHERS),
    ):
        with refused("activation_legs_malformed"):
            compose_governed_paper_edge_activation(legs)


def test_exchange_health_is_unproven_in_production_and_stated_only_by_a_test(monkeypatch: pytest.MonkeyPatch) -> None:
    assert governed_paper_exchange_health_basis() is GOVERNED_PAPER_EXCHANGE_HEALTH_PRODUCTION_BASIS
    leg_ = governed_paper_exchange_health_leg()
    assert (leg_.name, leg_.status, leg_.reason) == (
        Name.EXCHANGE_HEALTH,
        BLOCKED,
        "exchange_latency_and_api_health_unproven_x_h1",
    )
    # with every other leg proven, production still never activates the edge (gate E-1)
    legs = (*(leg(name, PASS) for name in OTHERS[:2]), leg_, leg(Name.FILL_RATE, PASS))
    assert compose_governed_paper_edge_activation(legs).status is BLOCKED
    monkeypatch.setattr(activation, "_BASIS", TEST_ONLY)
    stated = governed_paper_exchange_health_leg()
    assert (stated.status, stated.reason) == (PASS, "exchange_health_stated_by_the_test_only_basis")
    for forged in (
        GovernedPaperExchangeHealthBasis("production", True),
        GovernedPaperExchangeHealthBasis("test_only", False),
        GovernedPaperExchangeHealthBasis("another", True),
        ("production", False),
        None,
    ):
        monkeypatch.setattr(activation, "_BASIS", forged)
        with refused("exchange_health_basis_malformed"):
            governed_paper_exchange_health_leg()


def test_the_fill_rate_leg_is_excepted_only_while_every_open_class_is() -> None:
    def status(check: Check, excepted: tuple[str, ...] = ()) -> Status:
        found = governed_paper_fill_rate_activation_leg(check, excepted)
        assert (found.name, found.reason) == (Name.FILL_RATE, check.reason)
        return found.status

    open_ = Check(FILL_RATE, Decided.INSUFFICIENT, ("U4",), "fewer_than_20_completed_orders")
    assert status(open_) is status(open_, ("U1", "U2", "U3", "U5")) is BLOCKED
    assert status(open_, ("U4",)) is EXCEPTED
    for decided, expected in ((Decided.PASS, PASS), (Decided.FAIL, FAIL), (Decided.BLOCKED, BLOCKED)):
        check = Check(FILL_RATE, decided, (), "fill_rate_defined")
        # an exception never lifts a proven refusal, a missing or a disputed history
        assert status(check) is status(check, ("U4",)) is expected
    for forged in (
        Check(GovernedPaperOwnHistoryCheckName.FILL_RATE_10, Decided.PASS, (), "fill_rate_defined"),
        Check(FILL_RATE, "PASS", (), "fill_rate_defined"),  # type: ignore[arg-type]
        True,
        None,
    ):
        with refused("fill_rate_check_malformed"):
            governed_paper_fill_rate_activation_leg(forged, ("U4",))  # type: ignore[arg-type]


def test_the_regime_legs_carry_their_producers_status_and_reason() -> None:
    reading = GovernedPaperRegimeCheckReading("FB-ACTIVATION", GovernedPaperRegimeStatus.PASS, "MED/DEEP", "allowed")
    for name in OTHERS[:2]:
        for given, expected in zip(GovernedPaperRegimeStatus, (PASS, FAIL, BLOCKED)):
            found = governed_paper_regime_activation_leg(name, replace(reading, status=given))
            assert (found.name, found.status, found.reason) == (name, expected, "allowed")
    for name, forged in (
        (Name.EXCHANGE_HEALTH, reading),
        (Name.FILL_RATE, reading),
        (Name.PRICE_REGIME, replace(reading, status="PASS")),
        (Name.PRICE_REGIME, None),
    ):
        with refused("regime_leg_malformed"):
            governed_paper_regime_activation_leg(name, forged)  # type: ignore[arg-type]
