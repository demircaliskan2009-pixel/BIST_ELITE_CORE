"""Entry rule set v15 on hand-made observations: every check, SCALE-1 term and system state the own history decides, the facts
it accepts, and its identity beside the accepted rule sets (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1, item C-7).

SYNTHETIC TEST VALUES ONLY. The observations are the accepted white-box ones of the earlier rule sets with a hand-made reading of
the own history on top; the replays that derive such readings are in ``test_governed_paper_own_history_lineage``.
"""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest

from crypto_core.validation import governed_paper_entry_safety as gate
from crypto_core.validation.edge_artifact_core import edge_canonical_json, edge_sha256_text
from crypto_core.validation.governed_paper_allocation_envelope import GovernedPaperEnvelopeFitStatus
from crypto_core.validation.governed_paper_edge_activation import (
    GovernedPaperEdgeActivationLeg,
    GovernedPaperEdgeActivationLegName,
    GovernedPaperEdgeActivationStatus,
)
from crypto_core.validation.governed_paper_edge_state import GovernedPaperEdgeState
from crypto_core.validation.governed_paper_entry_safety import (
    GovernedPaperEntrySafetyError,
    GovernedPaperEntrySafetyOwnHistory,
    GovernedPaperEntrySafetyStatus,
    evaluate_governed_paper_entry_safety,
    governed_paper_entry_safety_a9_multipliers,
    governed_paper_entry_safety_system_state_reading,
)
from crypto_core.validation.governed_paper_incubation_authority import (
    GovernedPaperIncubationCoverage,
    GovernedPaperIncubationStanding,
    governed_paper_incubation_reading_digest,
)
from crypto_core.validation.governed_paper_own_history import (
    GovernedPaperExecutionClass,
    GovernedPaperOwnHistoryCategory,
    GovernedPaperOwnHistoryCheck,
    GovernedPaperOwnHistoryCheckName,
    GovernedPaperOwnHistoryCheckStatus,
    GovernedPaperOwnHistoryQuantity,
    GovernedPaperOwnHistoryReading,
    GovernedPaperOwnHistoryTrigger,
)
from crypto_core.validation.governed_paper_sizing_chain import governed_paper_sizing_reading_digest

try:  # the module objects pytest collects (basename import), so their observations are shared
    import test_governed_paper_entry_safety as est
    import test_governed_paper_incubation_authority as iat
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_governed_paper_entry_safety as est
    from tests.crypto_core.validation import test_governed_paper_incubation_authority as iat

S, Name = GovernedPaperEntrySafetyStatus, GovernedPaperOwnHistoryCheckName
Decided, Leg = GovernedPaperOwnHistoryCheckStatus, GovernedPaperEdgeActivationStatus
Class = GovernedPaperExecutionClass
OWN = ("U1", "U2", "U3", "U4")
EVIDENCE = "9" * 64
MISSING = S.BLOCKED_ON_MISSING_INPUT
OPEN_CLASSES = {  # the covered classes whose missing own history can leave each comparison open
    Name.EDGE_HEALTH_AT_LEAST_0_30: ("U1",),
    Name.EDGE_HEALTH_ABOVE_0_50: ("U1",),
    Name.EDGE_HEALTH_AT_LEAST_0_70: ("U1",),
    Name.EDGE_STATE_ENABLED: ("U1",),
    Name.NO_DECAY_ALERT: ("U1", "U2"),
    Name.BOOST_CONDITION: ("U1", "U2"),
    Name.FILL_RATE_10: ("U3",),
    Name.FILL_RATE_20: ("U4",),
    Name.NO_HIT_RATE_ALERT: (),
}
QUANTITIES = ("edge_health", "fill_rate_10", "fill_rate_20")
ACCEPTED_MAIN_RULE_SET_V14_DIGEST = "ce6acd7f190300534522cc4fe85a7a7e4b9a9ac182c2de921d0e53a55b37c4ff"


def reading(
    statuses: dict[GovernedPaperOwnHistoryCheckName, GovernedPaperOwnHistoryCheckStatus],
    state: GovernedPaperEdgeState = GovernedPaperEdgeState.ACTIVE,
) -> GovernedPaperOwnHistoryReading:
    """A hand-made reading of decision 7: every comparison passes but the ones ``statuses`` names. The last-20 fill rate has
    a class where it is decided."""

    checks = []
    for name in Name:
        status = statuses.get(name, Decided.PASS)
        classes = OPEN_CLASSES[name] if status is Decided.INSUFFICIENT else ()
        rated = {Decided.PASS: Class.DEGRADED, Decided.FAIL: Class.HALTED} if name is Name.FILL_RATE_20 else {}
        reason = f"synthetic_{status.value.lower()}"
        checks.append(GovernedPaperOwnHistoryCheck(name, status, classes, reason, rated.get(status)))
    category = GovernedPaperOwnHistoryCategory.DEFINED
    return GovernedPaperOwnHistoryReading(
        trigger=GovernedPaperOwnHistoryTrigger.DECISION,
        decision_sequence=7,
        time_ns=est.T,
        phase="DECISION",
        effective_from_ns=est.T,
        state=state,
        state_proven=True,
        quantities=tuple(GovernedPaperOwnHistoryQuantity(name, category, 30, "0.1", "0.2", "") for name in QUANTITIES),
        checks=tuple(checks),
    )


def leg(name: GovernedPaperEdgeActivationLegName, status: Leg) -> GovernedPaperEdgeActivationLeg:
    return GovernedPaperEdgeActivationLeg(name, status, f"synthetic_{status.value.lower()}")


def v15(  # noqa: ANN201
    *,
    active: bool = True,
    excepted: tuple[str, ...] = OWN,
    state: GovernedPaperEdgeState = GovernedPaperEdgeState.ACTIVE,
    market: Leg = Leg.PASS,
    health: Leg = Leg.PASS,
    changes: dict[str, object] | None = None,
    **statuses: GovernedPaperOwnHistoryCheckStatus,
):
    """A SYNTHETIC rule set v15 observation of decision 7 whose incubation record is ACTIVE and excepts ``excepted``."""

    observation = iat.v12(active)
    facts = observation.incubation
    cover = GovernedPaperIncubationCoverage
    standings = tuple(
        GovernedPaperIncubationStanding(
            name, cover.COLD_START_EXCEPTED if name in excepted else cover.ORDINARY, "synthetic"
        )
        for name in OWN
    )
    seed = replace(facts.reading, own_history=standings, reading_digest="")
    known = replace(seed, reading_digest=governed_paper_incubation_reading_digest(seed))
    own = GovernedPaperEntrySafetyOwnHistory(
        reading({Name[name]: status for name, status in statuses.items()}, state),
        leg(GovernedPaperEdgeActivationLegName.MARKET_STATE, market),
        leg(GovernedPaperEdgeActivationLegName.EXCHANGE_HEALTH, health),
        EVIDENCE,
    )
    return replace(
        observation,
        **{
            "protective_lifecycle": True,
            "incubation": replace(facts, reading=known),
            "own_history": own,
            **(changes or {}),
        },
    )


def outcome(observation: object, check_id: str) -> tuple:
    found = est.check_of(evaluate_governed_paper_entry_safety(observation), check_id)  # type: ignore[arg-type]
    return found.status, found.observed, found.reason.split(":", 2)[-1]


# --- the checks ----------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("check_id", "name", "observed"),
    [
        ("NT-E01", "EDGE_HEALTH_AT_LEAST_0_30", "0.1..0.2"),
        ("NT-E02", "EDGE_STATE_ENABLED", "ACTIVE"),
        ("NT-E04", "EDGE_HEALTH_ABOVE_0_50", "0.1..0.2"),
        ("NT-X02", "FILL_RATE_10", "0.1..0.2"),
    ],
)
def test_each_check_is_its_own_decided_comparison(check_id: str, name: str, observed: str) -> None:
    """A proven FAIL is never lifted, an exception needs an ACTIVE record that covers every open class, and the bounds shown
    decide nothing."""

    open_ = {name: Decided.INSUFFICIENT}
    classes = OPEN_CLASSES[Name[name]]
    others = tuple(item for item in OWN if item not in classes)
    for observation, expected, reason in (
        (v15(), S.PASS, "synthetic_pass"),
        (v15(**{name: Decided.FAIL}), S.FAIL, "synthetic_fail"),
        (v15(**{name: Decided.BLOCKED}), MISSING, "synthetic_blocked"),
        (v15(**open_), S.COLD_START_EXCEPTED, "synthetic_insufficient"),
        (v15(**open_, active=False), MISSING, "synthetic_insufficient"),
        (v15(**open_, excepted=others), MISSING, "synthetic_insufficient"),
        (v15(**{name: Decided.FAIL}, active=False), S.FAIL, "synthetic_fail"),
    ):
        assert outcome(observation, check_id) == (expected, observed, reason), (check_id, expected)
    found = est.check_of(evaluate_governed_paper_entry_safety(v15()), check_id)
    assert found.evidence_record_digests == (EVIDENCE,)


def test_without_the_own_history_every_check_is_the_accepted_one() -> None:
    plain = replace(iat.v12(True), protective_lifecycle=True)
    found = {item.check_id: item for item in evaluate_governed_paper_entry_safety(plain).checks}
    assert [
        (name, found[name].status, found[name].reason.split(":")[-1]) for name in ("NT-E01", "NT-E02", "NT-X02")
    ] == [
        ("NT-E01", MISSING, "edge_health_score_not_produced"),
        ("NT-E02", MISSING, "prdv4_edge_state_machine_not_produced"),
        ("NT-X02", MISSING, "exchange_order_fill_rate_not_observable_on_the_paper_path"),
    ]
    # the readings change exactly the checks that name a missing producer of the own history
    read = {item.check_id: item for item in evaluate_governed_paper_entry_safety(v15()).checks}
    assert list(read) == list(found)
    moved = {
        name for name in found if (read[name].status, read[name].reason) != (found[name].status, found[name].reason)
    }
    assert moved == {"NT-E01", "NT-E02", "NT-E04", "NT-X02", "FB-ACTIVATION", "SCALE-1"}


def test_no_valid_edge_is_proven_only_over_the_whole_portfolio() -> None:
    """PRDV4 §1.21 NT-E04: the score of a second sleeve is unknown, so only a score above 0.50 decides then."""

    several = {"changes": {"single_instrument_portfolio": False}}
    another = "edge_health_score_of_another_sleeve_not_produced"
    for status, expected, reason in (
        (Decided.PASS, S.PASS, "synthetic_pass"),
        (Decided.FAIL, MISSING, another),
        (Decided.INSUFFICIENT, MISSING, another),  # an exception for the own sleeve says nothing of the other one
        (Decided.BLOCKED, MISSING, "synthetic_blocked"),
    ):
        assert outcome(v15(**several, EDGE_HEALTH_ABOVE_0_50=status), "NT-E04")[::2] == (expected, reason)  # type: ignore[arg-type]
    # the own sleeve's low score still refuses its own entry
    assert outcome(v15(**several, EDGE_HEALTH_AT_LEAST_0_30=Decided.FAIL), "NT-E01")[0] is S.FAIL  # type: ignore[arg-type]


def test_an_ef8_refusal_stands_before_every_state_of_the_own_history() -> None:
    invalidated = {"changes": {"lifecycle_invalidated": True}}
    refused = (S.FAIL, "EF8_DISABLED_OR_QUARANTINE", "edge_lifecycle_disabled_at_or_before_the_decision")
    for status in Decided:
        assert outcome(v15(**invalidated, EDGE_STATE_ENABLED=status), "NT-E02") == refused  # type: ignore[arg-type]
    for state in (GovernedPaperEdgeState.DISABLED, GovernedPaperEdgeState.QUARANTINE):
        assert outcome(v15(state=state, EDGE_STATE_ENABLED=Decided.FAIL), "NT-E02")[:2] == (S.FAIL, state.value)


def test_the_activation_composes_the_market_state_the_fill_rate_and_the_exchange_health() -> None:
    open_ = {"FILL_RATE_20": Decided.INSUFFICIENT}
    for observation, expected in (
        (v15(), S.PASS),
        (v15(**open_), S.COLD_START_EXCEPTED),
        (v15(**open_, excepted=("U1", "U2", "U3")), MISSING),
        (v15(**open_, active=False), MISSING),
        (v15(**open_, health=Leg.BLOCKED), MISSING),  # the production basis of X-H1
        (v15(**open_, market=Leg.BLOCKED), MISSING),
        (v15(**open_, market=Leg.FAIL), S.FAIL),
        (v15(FILL_RATE_20=Decided.FAIL, health=Leg.BLOCKED), S.FAIL),
        (v15(FILL_RATE_20=Decided.BLOCKED), MISSING),
    ):
        assert outcome(observation, "FB-ACTIVATION")[0] is expected
    found = est.check_of(evaluate_governed_paper_entry_safety(v15()), "FB-ACTIVATION")
    assert found.observed.count("=PASS") == 3 and found.evidence_record_digests[-1] == EVIDENCE  # noqa: PLR2004


def test_the_activation_shows_the_class_of_the_fill_rate_and_of_nothing_else() -> None:
    """The class stands behind the fill leg alone, also where another leg decides: an OPTIMAL fill rate beside an unproven
    exchange health is no OPTIMAL execution condition."""

    def observed(status: GovernedPaperOwnHistoryCheckStatus, found: object, **changes: Leg) -> tuple:
        good = v15(FILL_RATE_20=status, **changes)  # type: ignore[arg-type]
        facts = good.own_history
        checks = tuple(
            replace(item, execution_class=found) if item.name is Name.FILL_RATE_20 else item
            for item in facts.reading.checks
        )
        given = replace(good, own_history=replace(facts, reading=replace(facts.reading, checks=checks)))
        return outcome(given, "FB-ACTIVATION")[:2]

    legs = GovernedPaperEdgeActivationLegName
    shown = f"{legs.MARKET_STATE.value}={{}};{legs.FILL_RATE.value}={{}};{legs.EXCHANGE_HEALTH.value}={{}}"
    for status, found, health, expected in (
        (Decided.PASS, Class.OPTIMAL, Leg.PASS, (S.PASS, shown.format("PASS", "PASS:OPTIMAL", "PASS"))),
        (Decided.PASS, Class.DEGRADED, Leg.PASS, (S.PASS, shown.format("PASS", "PASS:DEGRADED", "PASS"))),
        (Decided.PASS, Class.OPTIMAL, Leg.BLOCKED, (MISSING, shown.format("PASS", "PASS:OPTIMAL", "BLOCKED"))),
        (Decided.FAIL, Class.IMPAIRED, Leg.PASS, (S.FAIL, shown.format("PASS", "FAIL:IMPAIRED", "PASS"))),
        (Decided.FAIL, Class.HALTED, Leg.PASS, (S.FAIL, shown.format("PASS", "FAIL:HALTED", "PASS"))),
        (Decided.FAIL, None, Leg.PASS, (S.FAIL, shown.format("PASS", "FAIL", "PASS"))),
        (
            Decided.INSUFFICIENT,
            None,
            Leg.PASS,
            (S.COLD_START_EXCEPTED, shown.format("PASS", "COLD_START_EXCEPTED", "PASS")),
        ),
    ):
        assert observed(status, found, health=health) == expected


# --- SCALE-1 and the system state ------------------------------------------------------------------------------------------------


def test_scale_1_reads_two_multipliers_from_the_own_history_and_a_proven_reduction_refuses() -> None:
    def terms(observation: object) -> dict[str, tuple]:
        return {name: rest for name, *rest in governed_paper_entry_safety_a9_multipliers(observation)}  # type: ignore[arg-type]

    accepted = terms(replace(iat.v12(True), protective_lifecycle=True))
    own_terms = {"edge_health_alpha_1_6", "de_weight_1_7"}
    assert {name for name, value in terms(v15()).items() if value != accepted[name]} == own_terms  # nothing else moves
    for name, term, below, accepted_reason in (
        (
            "EDGE_HEALTH_AT_LEAST_0_70",
            "edge_health_alpha_1_6",
            "edge_health_score_below_0_70",
            "edge_health_score_not_produced",
        ),
        ("NO_DECAY_ALERT", "de_weight_1_7", "decay_alert_de_weight", "decay_alert_not_produced"),
    ):
        assert accepted[term] == ["UNPROVEN", accepted_reason]
        for observation, expected in (
            (v15(), ["PROVEN_ONE", "synthetic_pass"]),
            (v15(**{name: Decided.FAIL}), ["PROVEN_BELOW_ONE", below]),
            (v15(**{name: Decided.INSUFFICIENT}), ["COLD_START_EXCEPTED", "synthetic_insufficient"]),
            (v15(**{name: Decided.INSUFFICIENT}, active=False), ["UNPROVEN", "synthetic_insufficient"]),
            (v15(**{name: Decided.BLOCKED}), ["UNPROVEN", "synthetic_blocked"]),
        ):
            assert terms(observation)[term] == expected
        status, _, reason = outcome(v15(**{name: Decided.FAIL}), "SCALE-1")
        assert (status, reason) == (S.FAIL, f"{below}_reduces_the_allocation")  # refused, never resized
    # DECAY_ALERT needs both ratios: one covered class alone does not except it
    half = v15(NO_DECAY_ALERT=Decided.INSUFFICIENT, excepted=("U1", "U3", "U4"))
    assert terms(half)["de_weight_1_7"] == ["UNPROVEN", "synthetic_insufficient"]


@pytest.mark.parametrize("record_active", [True, False])
def test_an_incubation_envelope_is_excepted_only_while_its_record_is_active(record_active: bool) -> None:
    """The record can end between a rebalance and a decision that reads it, for example with its last attempt."""

    observation = v15(active=record_active)
    sized = replace(
        observation.sizing,
        reading=replace(observation.sizing.reading, envelope_status=GovernedPaperEnvelopeFitStatus.COLD_START_EXCEPTED),
    )
    found = gate._envelope_fit(replace(observation, sizing=sized))  # noqa: SLF001
    assert found.status is (S.COLD_START_EXCEPTED if record_active else MISSING)


def test_the_system_state_counts_a_proven_fill_rate_failure_and_nothing_an_exception_leaves_open() -> None:
    def severity(observation: object) -> object:
        found = governed_paper_entry_safety_system_state_reading(observation)  # type: ignore[arg-type]
        return next(item for item in found.signals if item.signal_id == "S5")

    proven, open_, passed = (
        severity(v15(FILL_RATE_10=status)) for status in (Decided.FAIL, Decided.INSUFFICIENT, Decided.PASS)
    )
    accepted = severity(replace(iat.v12(True), protective_lifecycle=True))
    assert open_ == accepted and open_ != proven
    assert proven.lower_bound != passed.lower_bound == open_.lower_bound  # type: ignore[attr-defined]


# --- the facts it accepts ----------------------------------------------------------------------------------------------------------


def test_only_the_exact_facts_of_this_decision_are_evaluated() -> None:
    good = v15()
    facts, incubation = good.own_history, good.incubation
    other = replace(facts.market_state, name=GovernedPaperEdgeActivationLegName.EXCHANGE_HEALTH)

    def read(**changes: object) -> dict[str, object]:
        return {"own_history": replace(facts, reading=replace(facts.reading, **changes))}

    def classed(name: GovernedPaperOwnHistoryCheckName, found: object) -> dict[str, object]:
        """The same reading with another class stated for one comparison."""

        checks = facts.reading.checks
        return read(
            checks=tuple(replace(item, execution_class=found) if item.name is name else item for item in checks)
        )

    of_market = replace(facts.market_state, execution_class=Class.OPTIMAL)
    of_health = replace(facts.exchange_health, execution_class=Class.OPTIMAL)
    seed = replace(good.sizing.reading, exposure_limit="2/5", reading_digest="")
    limited = replace(good.sizing, reading=replace(seed, reading_digest=governed_paper_sizing_reading_digest(seed)))
    plain = replace(iat.v12(True), protective_lifecycle=True)

    mismatch, malformed = "own_history_facts_and_standings_mismatch", "own_history_reading"
    for changes, reason in (
        ({"own_history": None}, mismatch),
        ({"incubation": iat.v12(True).incubation}, mismatch),
        ({"incubation": None}, "protective_lifecycle_without_the_incubation_facts"),
        ({"own_history": object()}, "own_history"),
        ({"own_history": SimpleNamespace(**vars(facts))}, "own_history"),
        ({"own_history": replace(facts, evidence_digest="x")}, "own_history"),
        ({"own_history": replace(facts, reading=object())}, malformed),
        (read(decision_sequence=8), malformed),
        (read(time_ns=est.T - 1), malformed),
        (read(effective_from_ns=est.T + 1), malformed),
        (read(trigger=GovernedPaperOwnHistoryTrigger.UTC_MIDNIGHT), malformed),
        (read(checks=facts.reading.checks[1:]), malformed),
        (read(checks=facts.reading.checks[::-1]), malformed),
        (read(checks=(replace(facts.reading.checks[0], status="PASS"), *facts.reading.checks[1:])), malformed),
        ({"own_history": replace(facts, market_state=other)}, "own_history_activation_leg"),
        ({"own_history": replace(facts, exchange_health=True)}, "own_history_activation_leg"),
        ({"own_history": replace(facts, market_state=of_market)}, "own_history_activation_leg"),
        ({"own_history": replace(facts, exchange_health=of_health)}, "own_history_activation_leg"),
        (classed(Name.FILL_RATE_20, None), malformed),
        (classed(Name.FILL_RATE_20, Class.IMPAIRED), malformed),
        (classed(Name.FILL_RATE_20, "DEGRADED"), malformed),
        (classed(Name.FILL_RATE_10, Class.OPTIMAL), malformed),
        (classed(Name.NO_DECAY_ALERT, Class.OPTIMAL), malformed),
        ({"protective_lifecycle": False}, "own_history_without_the_protective_lifecycle"),
    ):
        expected = f"^{est.code(f'observation_malformed:{reason}')}$"
        with pytest.raises(GovernedPaperEntrySafetyError, match=expected):
            evaluate_governed_paper_entry_safety(replace(good, **changes))  # type: ignore[arg-type]
    assert incubation is not None and evaluate_governed_paper_entry_safety(good).entry_permitted is False
    # no rule set before v15 has an exposure limit beside the weight
    with pytest.raises(GovernedPaperEntrySafetyError, match=f"^{est.code('observation_malformed:sizing_reading')}$"):
        evaluate_governed_paper_entry_safety(replace(plain, sizing=limited))
    assert evaluate_governed_paper_entry_safety(replace(good, sizing=limited)).decision_sequence == 7  # noqa: PLR2004


# --- the identity of rule set v15 -----------------------------------------------------------------------------------------------------


def test_rule_set_v15_is_v14_read_on_the_own_history_and_v14_keeps_its_bytes() -> None:
    rules = gate.GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET
    accepted = gate.GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET
    assert gate.GOVERNED_PAPER_ENTRY_SAFETY_PROTECTIVE_LIFECYCLE_RULE_SET_DIGEST == ACCEPTED_MAIN_RULE_SET_V14_DIGEST
    assert (rules["rule_set_id"], gate.GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_DIGEST) == (
        "governed-paper-entry-safety.v15",
        edge_sha256_text(edge_canonical_json(rules)),
    )
    assert rules["contract_id"] == "S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1"
    assert set(rules) == {*accepted, "own_history_rule"}
    moved = {name for name in accepted if rules[name] != accepted[name]}
    assert moved == {
        "rule_set_id",
        "contract_id",
        "regime_rule",
        "sizing_chain_rule",
        "incubation_rule",
        "protective_lifecycle_rule",
    }
    assert rules["checks"] == accepted["checks"]  # the same checks in the same order
    # what stays refused is stated, and no earlier statement of an unproducible reading survives
    stated = rules["own_history_rule"]
    assert stated["unproven"] == ["X-H1", "R-1_two_or_more_members", "R-2", "R-3", "E-2"]  # type: ignore[index]
    assert {"fill_rate_class", "drawdown"} <= set(stated)  # type: ignore[call-overload]
    assert "halved_unless_decay_alert_is_proven_absent" in rules["sizing_chain_rule"]["ENVELOPE-FIT"]  # type: ignore[index]
    assert "covered_never_excepted" in accepted["incubation_rule"]  # type: ignore[operator]
    assert "covered_never_excepted" not in rules["incubation_rule"]  # type: ignore[operator]
    with pytest.raises(
        GovernedPaperEntrySafetyError, match="own_history_rule_set_needs_the_protective_lifecycle_rule_set$"
    ):
        gate.governed_paper_entry_safety_rule_set(own_history=True)
