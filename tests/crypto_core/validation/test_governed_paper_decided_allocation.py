"""The decided allocation of an own-history lineage: eligibility, the one proven weight, segments, envelope fit and prefixes
(S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1; the accepted v1 timeline keeps its own module).

SYNTHETIC TEST VALUES ONLY: every decision label, NAV and usage is a hand-made fixture.
"""

from __future__ import annotations

import itertools
from dataclasses import replace
from fractions import Fraction

import pytest

from crypto_core.validation import governed_paper_sizing_chain as sizing
from crypto_core.validation.edge_artifact_core import edge_canonical_json, edge_sha256_text
from crypto_core.validation.governed_paper_allocation_envelope import (
    GOVERNED_PAPER_ALLOCATION_DECIDED_TIMELINE_SCHEMA,
    GOVERNED_PAPER_ALLOCATION_HIDDEN_DISABLE_REASON,
    GOVERNED_PAPER_ALLOCATION_OTHER_SLEEVE_REASON,
    GovernedPaperAllocationDecidedCandidate,
    GovernedPaperAllocationDecision,
    GovernedPaperAllocationEligibility,
    GovernedPaperAllocationError,
    GovernedPaperAllocationStatus,
    GovernedPaperEnvelopeFitStatus,
    derive_governed_paper_decided_allocation,
    derive_governed_paper_decided_allocation_timeline,
    evaluate_governed_paper_envelope_fit,
    governed_paper_allocation_reading_at,
    governed_paper_allocation_timeline_digest,
    governed_paper_allocation_timeline_prefix_digest,
    governed_paper_allocation_timeline_to_dict,
)

F = Fraction
D, E = GovernedPaperAllocationDecision, GovernedPaperAllocationEligibility
DAY = 86_400 * 10**9
G = 19_000 * DAY  # SYNTHETIC genesis on a UTC midnight
OWN, OTHER = "synthetic-own-sleeve", "synthetic-other-sleeve"
TOGETHER = "incubation_needs_the_fill_rate_leg_and_sharpe_30d_open_together"
ACCEPTED_MAIN_SIZING_RULE_DIGEST = "486cd1e40de88e8fad0d84b0776aa3059a5f0b962b2f421e5b7ba382ac97b5f7"  # main ec0d9733


def refused(code: str):  # noqa: ANN201
    return pytest.raises(GovernedPaperAllocationError, match=f"^governed_paper_allocation_envelope:{code}$")


def candidate(  # noqa: ANN201
    activation: D = D.PASS, health: D = D.PASS, *, state_refuses: bool = False, edge_id: str = OWN
):
    return GovernedPaperAllocationDecidedCandidate(edge_id, state_refuses, activation, health, "synthetic_reading")


def alone(*arguments: D, **changes: object) -> tuple:
    """``(eligibility, reason, weight)`` of the only candidate of a portfolio."""

    result = derive_governed_paper_decided_allocation((candidate(*arguments, **changes),))  # type: ignore[arg-type]
    (own,) = result.weights
    return own.eligibility, own.reason, own.weight


# --- one candidate -------------------------------------------------------------------------------------------------------


def test_one_proven_refusal_decides_an_eligibility_whatever_else_is_open() -> None:
    """Every combination of the three legs against the companion's §4.1, written out independently."""

    for state_refuses, activation, health in itertools.product((False, True), D, D):
        if state_refuses or D.FAIL in (activation, health):
            expected = E.NON_MEMBER
        elif (activation, health) == (D.PASS, D.PASS):
            expected = E.MEMBER
        elif (activation, health) == (D.COLD_START_EXCEPTED, D.COLD_START_EXCEPTED):
            expected = E.INCUBATION_MEMBER
        else:
            expected = E.UNKNOWN
        found, _, weight = alone(activation, health, state_refuses=state_refuses)
        assert (found, weight) == (expected, "2/5" if expected is E.MEMBER else None)


def test_the_single_proven_member_has_the_exact_rational_two_fifths_and_boost_cannot_move_it() -> None:
    result = derive_governed_paper_decided_allocation((candidate(),))
    assert (result.status, result.reason, result.member_count) == (
        GovernedPaperAllocationStatus.ALLOCATED,
        "allocated",
        1,
    )
    assert (result.boost, result.residual) == ("IDENTICAL_UNDER_EVERY_VALUE", "3/5")
    assert (result.weights[0].weight, result.weights[0].rendered) == ("2/5", "0.400000000000000000")


def test_an_incubation_member_has_no_weight_and_needs_both_legs_open_together() -> None:
    excepted = D.COLD_START_EXCEPTED
    result = derive_governed_paper_decided_allocation((candidate(excepted, excepted),))
    assert (result.status, result.member_count, result.residual, result.weights[0].weight) == (
        GovernedPaperAllocationStatus.NO_ALLOCATION,
        0,
        None,
        None,
    )
    assert result.reason == "incubation_member_has_a_separate_exposure_envelope_and_no_weight"
    # once one of the two histories is complete the other alone no longer makes an incubation member
    assert alone(D.PASS, excepted) == alone(excepted, D.PASS) == (E.UNKNOWN, TOGETHER, None)
    two = derive_governed_paper_decided_allocation(
        (candidate(excepted, excepted), candidate(D.FAIL, D.PASS, edge_id=OTHER))
    )
    assert [(item.eligibility, item.reason) for item in two.weights] == [
        (E.UNKNOWN, "incubation_needs_exactly_one_candidate"),
        (E.NON_MEMBER, "activation_proven_fail"),
    ]


# --- a portfolio of several sleeves -----------------------------------------------------------------------------------------


def test_an_unknown_candidate_blocks_every_membership_but_never_a_proven_non_member() -> None:
    unknown = candidate(D.UNKNOWN, D.UNKNOWN, edge_id=OTHER)
    blocked = derive_governed_paper_decided_allocation((candidate(), unknown))
    assert (blocked.status, blocked.reason, blocked.member_count) == (
        GovernedPaperAllocationStatus.BLOCKED,
        f"eligibility_unknown:{OTHER}",
        None,
    )
    assert [(item.eligibility, item.weight) for item in blocked.weights] == [(E.UNKNOWN, None)] * 2
    refused_ = derive_governed_paper_decided_allocation((candidate(state_refuses=True), unknown))
    assert refused_.weights[0].eligibility is E.NON_MEMBER


def test_two_proven_members_stay_blocked_until_their_irrational_weights_are_decided() -> None:
    """Gate R-1: no rounding stands in for the projected weights of two or more members."""

    for count in (2, 3, 6):
        result = derive_governed_paper_decided_allocation(
            tuple(candidate(edge_id=f"synthetic-{index}") for index in range(count))
        )
        assert (result.status, result.reason, result.member_count, result.residual) == (
            GovernedPaperAllocationStatus.BLOCKED,
            "projected_weights_of_two_or_more_members_pending_r_1",
            count,
            None,
        )
        assert all((item.eligibility, item.weight) == (E.MEMBER, None) for item in result.weights)
    # a proven non-member beside one member leaves that member alone with its exact weight
    single = derive_governed_paper_decided_allocation((candidate(), candidate(health=D.FAIL, edge_id=OTHER)))
    assert [item.weight for item in single.weights] == ["2/5", None]


@pytest.mark.parametrize(
    ("candidates", "code"),
    [
        ([candidate()], "candidates_malformed"),
        ((object(),), "candidates_malformed"),
        ((candidate(), object()), "candidates_malformed"),
        ((candidate(), candidate()), "candidate_edge_id_duplicated"),
        ((replace(candidate(), state_refuses=0),), "candidate_malformed:decision"),
        ((replace(candidate(), activation="PASS"),), "candidate_malformed:decision"),
        ((replace(candidate(), health=True),), "candidate_malformed:decision"),
    ],
)
def test_malformed_candidates_are_refused(candidates: object, code: str) -> None:
    with refused(code):
        derive_governed_paper_decided_allocation(candidates)  # type: ignore[arg-type]


# --- the timeline ------------------------------------------------------------------------------------------------------------


def timeline(rebalances: list, spans: list | None = None, **changes: object):  # noqa: ANN201
    values: dict[str, object] = {
        "genesis_digest": "a" * 64,
        "candidate_edge_ids": (OWN,),
        "own_edge_id": OWN,
        "start_ns": G,
        "horizon_ns": G + 5 * DAY,
        "own_history_evidence_digest": "b" * 64,
        "regime_evidence_digest": "c" * 64,
        "exchange_health_basis_id": "test_only",
        "rebalances": rebalances,
        "proven_spans": [(G, True)] if spans is None else spans,
    }
    return derive_governed_paper_decided_allocation_timeline(**{**values, **changes})  # type: ignore[arg-type]


MIDNIGHT, TRANSITION = "UTC_MIDNIGHT", "STATE_TRANSITION"
EXCEPTED = candidate(D.COLD_START_EXCEPTED, D.COLD_START_EXCEPTED)
STORY = [
    (G, MIDNIGHT, EXCEPTED),
    (G + DAY, MIDNIGHT, candidate()),
    (G + 2 * DAY, MIDNIGHT, candidate()),
    (G + 2 * DAY + 7, TRANSITION, candidate(state_refuses=True)),
    (G + 3 * DAY, MIDNIGHT, candidate(state_refuses=True)),
]
SPANS = [(G, True), (G + DAY + 5, False), (G + DAY + 9, True), (G + 3 * DAY + 1, False)]


def test_a_decision_and_a_fill_read_the_segment_that_contains_their_instant() -> None:
    found = timeline(STORY, SPANS)
    assert found.schema_version == GOVERNED_PAPER_ALLOCATION_DECIDED_TIMELINE_SCHEMA
    hidden = GOVERNED_PAPER_ALLOCATION_HIDDEN_DISABLE_REASON
    member, allocates_zero = (E.MEMBER, "2/5", "proven_member"), (E.NON_MEMBER, None, "edge_state_allocates_zero")
    assert [
        (item.start_ns - G, item.end_ns - G, item.rebalance_ns - G, item.eligibility, item.weight, item.reason)
        for item in found.segments
    ] == [
        (0, DAY, 0, E.INCUBATION_MEMBER, None, "fill_rate_leg_and_sharpe_30d_cold_start_excepted"),
        (DAY, DAY + 5, DAY, *member),
        (DAY + 5, DAY + 9, DAY, E.UNKNOWN, None, hidden),  # an unknown observation may hide a disable there
        (DAY + 9, 2 * DAY, DAY, *member),
        (2 * DAY, 2 * DAY + 7, 2 * DAY, *member),
        (2 * DAY + 7, 3 * DAY, 2 * DAY + 7, *allocates_zero),
        (3 * DAY, 5 * DAY, 3 * DAY, *allocates_zero),  # a hidden disable cannot end a proven non-membership
    ]
    # the segments partition the timeline, and one nanosecond decides which one is read
    assert [item.end_ns for item in found.segments[:-1]] == [item.start_ns for item in found.segments[1:]]
    for at, eligibility in (
        (G, E.INCUBATION_MEMBER),
        (G + DAY - 1, E.INCUBATION_MEMBER),
        (G + DAY, E.MEMBER),
        (G + DAY + 4, E.MEMBER),
        (G + DAY + 5, E.UNKNOWN),
        (G + DAY + 9, E.MEMBER),
        (G + 2 * DAY + 6, E.MEMBER),
        (G + 2 * DAY + 7, E.NON_MEMBER),
        (G + 5 * DAY - 1, E.NON_MEMBER),
    ):
        reading = governed_paper_allocation_reading_at(found, edge_id=OWN, time_ns=at)
        assert (reading.eligibility, reading.time_ns) == (eligibility, at)
    for at in (G - 1, G + 5 * DAY):
        with refused("time_ns_outside_the_timeline"):
            governed_paper_allocation_reading_at(found, edge_id=OWN, time_ns=at)
    for malformed in (-1, True, float(G)):
        with refused("time_ns_invalid"):
            governed_paper_allocation_reading_at(found, edge_id=OWN, time_ns=malformed)  # type: ignore[arg-type]
    with refused("timeline_or_edge_malformed"):
        governed_paper_allocation_reading_at(found, edge_id=OTHER, time_ns=G)


def test_a_span_that_starts_at_a_rebalance_acts_with_it_and_leaves_no_empty_segment() -> None:
    found = timeline(STORY, [(G, True), (G + DAY, False), (G + 2 * DAY, True)])
    assert [(item.start_ns - G, item.end_ns - G, item.eligibility) for item in found.segments] == [
        (0, DAY, E.INCUBATION_MEMBER),
        (DAY, 2 * DAY, E.UNKNOWN),
        (2 * DAY, 2 * DAY + 7, E.MEMBER),
        (2 * DAY + 7, 3 * DAY, E.NON_MEMBER),
        (3 * DAY, 5 * DAY, E.NON_MEMBER),
    ]


def test_another_sleeve_of_the_portfolio_is_unknown_and_blocks_the_own_membership() -> None:
    found = timeline(STORY, candidate_edge_ids=(OTHER, OWN))
    for rebalance in found.rebalances:
        other = rebalance.candidates[0]
        assert (other.edge_id, other.reading_reason) == (OTHER, GOVERNED_PAPER_ALLOCATION_OTHER_SLEEVE_REASON)
        assert (other.activation, other.health, other.state_refuses) == (D.UNKNOWN, D.UNKNOWN, False)
    assert [item.eligibility for item in found.segments] == [*[E.UNKNOWN] * 3, *[E.NON_MEMBER] * 2]
    assert found.segments[0].reason == "incubation_needs_exactly_one_candidate"


def test_the_digest_covers_every_field_and_a_shorter_timeline_is_the_exact_prefix() -> None:
    whole = timeline(STORY, SPANS)
    assert governed_paper_allocation_timeline_digest(whole) == whole.timeline_digest
    assert governed_paper_allocation_timeline_to_dict(whole)["timeline_digest"] == whole.timeline_digest
    assert (whole.paper_only, whole.capital_allocated, whole.production_use_authorized) == (True, False, False)
    for changes in (
        {"own_history_evidence_digest": "d" * 64},
        {"regime_evidence_digest": "d" * 64},
        {"exchange_health_basis_id": "production"},
        {"rebalances": STORY[:4]},
    ):
        found = timeline(**{"rebalances": STORY, "spans": SPANS, **changes})  # type: ignore[arg-type]
        assert found.timeline_digest != whole.timeline_digest
    prefix = governed_paper_allocation_timeline_prefix_digest
    for end in (G + DAY, G + DAY + 7, G + 2 * DAY + 7, G + 2 * DAY + 8, G + 3 * DAY):
        shorter = timeline(
            [item for item in STORY if item[0] < end],
            [item for item in SPANS if item[0] < end],
            horizon_ns=end,
            own_history_evidence_digest="e" * 64,  # the evidence of a shorter replay is another artifact
        )
        for before in (G, G + 1, end - 1, end):
            assert prefix(shorter, before_ns=before) == prefix(whole, before_ns=before)
    # a rewritten past and another basis are other prefixes; what comes later is not part of one
    rewritten = [(G, MIDNIGHT, candidate()), *STORY[1:]]
    later = [*STORY[:3], (G + 2 * DAY + 8, TRANSITION, candidate(state_refuses=True))]
    at = G + 2 * DAY + 7
    assert prefix(timeline(later, SPANS), before_ns=at) == prefix(whole, before_ns=at)
    assert prefix(timeline(later, SPANS), before_ns=at + 1) != prefix(whole, before_ns=at + 1)
    assert prefix(timeline(rewritten, SPANS), before_ns=at) != prefix(whole, before_ns=at)
    assert prefix(timeline(STORY, SPANS, exchange_health_basis_id="production"), before_ns=at) != prefix(
        whole, before_ns=at
    )
    for before in (G - 1, G + 5 * DAY + 1, True, "1"):
        with refused("timeline_prefix_malformed"):
            prefix(whole, before_ns=before)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("changes", "code"),
    [
        ({"rebalances": []}, "rebalances_not_ordered_from_the_start"),
        ({"rebalances": STORY[1:]}, "rebalances_not_ordered_from_the_start"),
        ({"rebalances": [STORY[0], STORY[0]]}, "rebalances_not_ordered_from_the_start"),
        ({"rebalances": [STORY[0], (float(G + DAY), *STORY[1][1:])]}, "rebalances_not_ordered_from_the_start"),
        ({"rebalances": [STORY[0], STORY[2], STORY[1]]}, "rebalances_not_ordered_from_the_start"),
        ({"rebalances": [STORY[0], (G + 5 * DAY, MIDNIGHT, candidate())]}, "rebalances_not_ordered_from_the_start"),
        ({"proven_spans": []}, "proven_spans_not_ordered_from_the_start"),
        ({"proven_spans": [(G + 1, True)]}, "proven_spans_not_ordered_from_the_start"),
        ({"proven_spans": [(G, 1)]}, "proven_spans_malformed"),
        ({"proven_spans": [(G, True), (G + 1, 1)]}, "proven_spans_malformed"),
        ({"rebalances": [(G, MIDNIGHT, candidate(edge_id=OTHER))]}, "rebalance_not_of_the_own_edge"),
        ({"candidate_edge_ids": (OTHER,)}, "candidate_edge_ids_malformed"),
        ({"own_history_evidence_digest": ""}, "identity_digest_invalid"),
        ({"regime_evidence_digest": "x" * 64}, "identity_digest_invalid"),
        ({"horizon_ns": True}, "horizon_ns_invalid"),
    ],
)
def test_a_malformed_timeline_input_is_refused(changes: dict[str, object], code: str) -> None:
    with refused(code):
        timeline(**{"rebalances": STORY, "spans": SPANS, **changes})  # type: ignore[arg-type]


# --- the envelope fit of an incubation member -------------------------------------------------------------------------------


def test_an_incubation_member_fits_up_to_exactly_eight_percent_of_the_nav_and_is_excepted_never_passed() -> None:
    fit = GovernedPaperEnvelopeFitStatus
    nav = F(10_000)

    def status(usage: Fraction | None, *, exact: bool = True, eligibility: E = E.INCUBATION_MEMBER, weight=None):  # noqa: ANN001, ANN202
        found = evaluate_governed_paper_envelope_fit(
            eligibility=eligibility, weight=weight, nav=nav, usage_lower=usage, usage_exact=exact
        )
        return found.status

    unit = F(1, 10**18)
    assert status(F(0)) is status(F(800)) is fit.COLD_START_EXCEPTED
    assert status(F(800) + unit) is status(F(800) + unit, exact=False) is fit.FAIL
    assert status(F(800), exact=False) is status(None, exact=False) is fit.BLOCKED
    # the same usage inside the 0.40 of a member needs the membership, and 0.08 is never a share of 0.40
    assert status(F(801), eligibility=E.MEMBER, weight=F(2, 5)) is status(
        F(4_000), eligibility=E.MEMBER, weight=F(2, 5)
    )
    assert status(F(4_000), eligibility=E.MEMBER, weight=F(2, 5)) is fit.PASS
    assert status(F(4_000) + unit, eligibility=E.MEMBER, weight=F(2, 5)) is fit.FAIL


# --- the rule that reads it ----------------------------------------------------------------------------------------------


def test_every_proven_segment_is_one_exposure_window_and_an_unproven_one_is_none() -> None:
    found = timeline(STORY, SPANS)
    windows = sizing.governed_paper_sizing_exposure_envelopes(found, edge_id=OWN)
    assert [(item.window_start_ns - G, item.window_end_ns - G, item.max_exposure_fraction) for item in windows] == [
        (0, DAY, "2/25"),
        (DAY, DAY + 5, "2/5"),
        (DAY + 9, 2 * DAY, "2/5"),
        (2 * DAY, 2 * DAY + 7, "2/5"),
        (2 * DAY + 7, 3 * DAY, "0"),
        (3 * DAY, 5 * DAY, "0"),
    ]
    malformed = "^governed_paper_sizing_chain:timeline_or_edge_malformed$"
    for given, edge_id in ((found, OTHER), (object(), OWN)):
        with pytest.raises(sizing.GovernedPaperSizingError, match=malformed):
            sizing.governed_paper_sizing_exposure_envelopes(given, edge_id=edge_id)  # type: ignore[arg-type]


def test_the_sizing_rule_v3_is_the_accepted_rule_on_the_decided_timeline() -> None:
    """The rule of accepted main keeps its bytes; the new one names what it changed and what stays open."""

    rule, accepted = sizing.GOVERNED_PAPER_SIZING_OWN_HISTORY_RULE, sizing.GOVERNED_PAPER_SIZING_RULE
    assert sizing.GOVERNED_PAPER_SIZING_RULE_DIGEST == ACCEPTED_MAIN_SIZING_RULE_DIGEST
    assert sizing.GOVERNED_PAPER_SIZING_OWN_HISTORY_RULE_DIGEST == edge_sha256_text(edge_canonical_json(rule))
    assert sizing.governed_paper_sizing_own_history_rule() == rule
    assert {name for name in accepted if rule[name] != accepted[name]} == {
        "rule_id",
        "pending_items",
        "allocation_timeline_schema",
        "allocation_reading",
        "envelope_fit",
        "fill_envelopes",
        "incubation",
        "admission",
    }
    assert set(rule) - set(accepted) == {
        "own_history_contract_id",
        "own_history_authorities",
        "allocation_rebalances",
        "membership",
        "incubation_member",
        "incubation_envelope",
    }
    assert rule["pending_items"] == ["HD-07", "X-H1", "X-M1-C", "R-1_two_or_more_members"]
    assert (rule["allocation_timeline_schema"], rule["incubation_envelope"]) == (
        GOVERNED_PAPER_ALLOCATION_DECIDED_TIMELINE_SCHEMA,
        "2/25",
    )
