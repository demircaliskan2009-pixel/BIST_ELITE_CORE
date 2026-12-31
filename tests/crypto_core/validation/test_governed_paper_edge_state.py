"""The PRDV4 §1.6 edge state machine as one replay (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1, item C-4).

Every score and release here is SYNTHETIC and TEST_ONLY. Instants are hours from a synthetic genesis; the cases follow the
acceptance table "State machine and quarantine (P-3)" of
``docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md``.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from crypto_core.validation import governed_paper_edge_state as machine
from crypto_core.validation.governed_paper_edge_state import (
    GovernedPaperEdgeObservation,
    GovernedPaperEdgeRelease,
    GovernedPaperEdgeState,
    GovernedPaperEdgeStateError,
    replay_governed_paper_edge_states,
)
from crypto_core.validation.historical_execution_economics import HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES

F = Fraction
HOUR = 3_600 * 1_000_000_000
DAY = 24 * HOUR
G = 19_000 * DAY
FAR = G + 400 * DAY
FILL = HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES.index("FILL")
ACTIVE, WARNING = GovernedPaperEdgeState.ACTIVE, GovernedPaperEdgeState.WARNING
DISABLED, QUARANTINE = GovernedPaperEdgeState.DISABLED, GovernedPaperEdgeState.QUARANTINE
NOT_ESTABLISHED = GovernedPaperEdgeState.STATE_NOT_ESTABLISHED
LATER = "disable_condition_known_later"


def seen(at: int, score: object = None, *, phase: int = 0, breach: bool = False) -> GovernedPaperEdgeObservation:
    """What a proven score (None: proven to have none) or a proven breach shows ``at`` ns after genesis."""

    if score is None:
        return GovernedPaperEdgeObservation(G + at, phase, breach, None, None, None)
    value = F(score)  # type: ignore[arg-type]
    return GovernedPaperEdgeObservation(G + at, phase, breach, value < F(3, 10), value >= F(2, 5), value >= F(7, 10))


def unknown(
    at: int, settles: int | None = None, *, hidden: bool = False, phase: int = 0
) -> GovernedPaperEdgeObservation:
    return GovernedPaperEdgeObservation(
        G + at, phase, False, None, None, None, True, None if settles is None else G + settles, hidden
    )


def release(at: int, entry: int, *, name: str = "r-1", evidence: tuple[str, ...] = ("a",), refusal: str = ""):  # noqa: ANN201
    return GovernedPaperEdgeRelease(name, G + entry, G + at, evidence, refusal)


def replayed(*items: GovernedPaperEdgeObservation, releases: tuple = (), horizon: int = FAR):  # noqa: ANN201
    return replay_governed_paper_edge_states(items, releases, horizon_ns=horizon)


def moves(history: object) -> list[tuple]:
    """``(at, phase, state, cause, episode)`` of every transition, in offsets from genesis."""

    return [(item.time_ns - G, item.phase, item.state, item.cause, item.episode) for item in history.transitions]  # type: ignore[attr-defined]


@pytest.mark.parametrize(
    ("score", "state", "episode"),
    [
        ("0.70", ACTIVE, None),
        (F(7, 10) - F(1, 10**40), WARNING, None),
        ("0.30", WARNING, None),
        (F(3, 10) - F(1, 10**40), DISABLED, 1),
    ],
)
def test_the_first_proven_score_establishes_the_state_of_its_side_of_each_threshold(
    score: object, state: GovernedPaperEdgeState, episode: int | None
) -> None:
    history = replayed(seen(0), seen(HOUR, score))
    assert [item[:3] + item[4:] for item in moves(history)] == [(HOUR, 0, state, episode)]
    assert history.transitions[0].previous is NOT_ESTABLISHED
    assert history.at(G + HOUR - 1, FILL).state is NOT_ESTABLISHED
    assert history.at(G + HOUR, 0).state is state


def test_without_a_proven_score_no_state_is_established_and_a_breach_alone_establishes_disabled() -> None:
    quiet = replayed(seen(0), seen(DAY))
    assert not quiet.transitions
    assert [(item.state, item.open_observations) for item in quiet.statuses] == [(NOT_ESTABLISHED, 0)]
    breached = replayed(seen(0), seen(DAY, breach=True))
    assert moves(breached) == [(DAY, 0, DISABLED, "drawdown_at_or_above_the_family_limit", 1)]


def test_an_unknown_prefix_keeps_the_state_unestablished_until_it_is_decided() -> None:
    never = replayed(unknown(0), seen(HOUR, "0.9"), seen(DAY, "0.9"))
    assert not never.transitions
    assert never.at(G + DAY, 0).open_observations == 1
    decided = replayed(unknown(0, DAY), seen(HOUR, "0.9"), seen(DAY, "0.9"))
    assert moves(decided) == [(DAY, 0, ACTIVE, "edge_health_at_or_above_0_70", None)]
    assert decided.at(G + DAY - 1, 0) == decided.statuses[0]
    hidden = replayed(unknown(0, DAY, hidden=True), seen(HOUR, "0.9"), seen(DAY, "0.9"), seen(DAY + 1, "0.9"))
    assert moves(hidden)[:2] == [
        (DAY, 0, DISABLED, LATER, 1),  # the first state is the one the prefix hid
        (3 * DAY, 0, WARNING, "recovered_after_48_hours_at_or_above_0_40", None),
    ]


def test_a_disable_learned_later_acts_at_its_knowledge_and_never_earlier() -> None:
    history = replayed(
        seen(0, "0.5"), unknown(HOUR, 5 * HOUR, hidden=True), seen(2 * HOUR, "0.5"), seen(5 * HOUR, "0.5")
    )
    assert moves(history) == [
        (0, 0, WARNING, "edge_health_below_0_70", None),
        (5 * HOUR, 0, DISABLED, LATER, 1),
        # everything is known again from that coordinate on, so what it proves itself begins the 48 hours
        (53 * HOUR, 0, WARNING, "recovered_after_48_hours_at_or_above_0_40", None),
    ]
    between = history.at(G + 5 * HOUR - 1, FILL)
    assert (between.state, between.open_observations) == (WARNING, 1)  # no state is proven meanwhile
    assert history.at(G + HOUR - 1, FILL).open_observations == 0  # and nothing before the gap is rewritten
    low = replayed(
        unknown(HOUR, 5 * HOUR, hidden=True), seen(5 * HOUR, "0.39"), seen(6 * HOUR, "0.40"), horizon=G + 55 * HOUR
    )
    assert [item[:3] for item in moves(low)] == [(5 * HOUR, 0, DISABLED), (54 * HOUR, 0, WARNING)]


def test_recovery_needs_48_hours_and_acts_at_their_exact_end_between_two_observations() -> None:
    disabled = (seen(0, "0.29"), seen(HOUR, "0.40"))
    due = HOUR + 48 * HOUR
    assert moves(replayed(*disabled, horizon=G + due))[1:] == []  # the horizon is exclusive
    recovered = replayed(*disabled, seen(60 * HOUR, "0.9"), horizon=G + 61 * HOUR)
    assert moves(recovered)[1:] == [
        (due, 0, WARNING, "recovered_after_48_hours_at_or_above_0_40", None),
        (60 * HOUR, 0, ACTIVE, "edge_health_at_or_above_0_70", None),
    ]


def test_an_observation_one_ns_before_the_deadline_does_not_recover_and_the_deadline_itself_does() -> None:
    early = replayed(seen(0, "0.8", phase=1), seen(HOUR, "0.1"), seen(2 * HOUR, "0.8"), seen(50 * HOUR - 1, "0.1"))
    assert [item[2] for item in moves(early)] == [ACTIVE, DISABLED]
    exact = replayed(
        seen(HOUR, "0.1"), seen(2 * HOUR, "0.8"), seen(50 * HOUR, "0.8", phase=0), seen(50 * HOUR, "0.8", phase=2)
    )
    # one transition per coordinate: DISABLED never becomes ACTIVE directly, and the next coordinate may be the same instant
    assert moves(exact)[1:] == [
        (50 * HOUR, 0, WARNING, "recovered_after_48_hours_at_or_above_0_40", None),
        (50 * HOUR, 2, ACTIVE, "edge_health_at_or_above_0_70", None),
    ]


@pytest.mark.parametrize("interruption", ["low", "undefined", "unknown", "below", "breach"])
def test_every_interruption_restarts_the_48_hours(interruption: str) -> None:
    broken = {
        "low": seen(30 * HOUR, "0.39"),
        "undefined": seen(30 * HOUR),
        "unknown": unknown(30 * HOUR, 31 * HOUR),
        "below": seen(30 * HOUR, "0.29"),
        "breach": seen(30 * HOUR, breach=True),
    }[interruption]
    history = replayed(seen(0, "0.2"), seen(HOUR, "0.6"), broken, seen(31 * HOUR, "0.6"), horizon=G + 90 * HOUR)
    assert [item[:3] for item in moves(history)] == [(0, 0, DISABLED), (79 * HOUR, 0, WARNING)]
    assert max(item[4] or 0 for item in moves(history)) == 1  # and one episode stays one


def test_sparse_or_never_decided_observations_prove_no_continuity() -> None:
    history = replayed(seen(0, "0.5"), unknown(HOUR), seen(2 * HOUR, "0.2"), seen(3 * HOUR, "0.9"))
    assert [item[2] for item in moves(history)] == [WARNING, DISABLED]  # the open one blocks every later recovery
    assert history.at(G + 300 * DAY, 0).open_observations == 1


@pytest.mark.parametrize(("offset", "state"), [(-1, QUARANTINE), (0, DISABLED), (1, DISABLED)])
def test_a_second_episode_counts_only_inside_the_half_open_30_days(offset: int, state: GovernedPaperEdgeState) -> None:
    second = 30 * DAY + offset
    history = replayed(seen(0, "0.2"), seen(HOUR, "0.5"), seen(second, "0.2"))
    assert [item[2] for item in moves(history)] == [DISABLED, WARNING, state]
    assert history.transitions[-1].episode == 2


def quarantined(*later: GovernedPaperEdgeObservation, releases: tuple = (), horizon: int = FAR):  # noqa: ANN201
    """An edge whose second episode enters QUARANTINE ten days after genesis."""

    return replayed(
        seen(0, "0.2"), seen(HOUR, "0.5"), seen(10 * DAY, "0.2"), *later, releases=releases, horizon=horizon
    )


def test_neither_a_score_nor_the_lapse_of_14_days_ends_a_quarantine() -> None:
    history = quarantined(seen(11 * DAY, "0.95"), seen(200 * DAY, "0.95"))
    assert [item[2] for item in moves(history)] == [DISABLED, WARNING, QUARANTINE]
    assert history.at(FAR - 1, FILL).state is QUARANTINE


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"at": 24 * DAY - 1}, "before_the_14_day_minimum"),
        ({"entry": 0}, "names_another_quarantine"),
        ({"refusal": "revalidation_already_consumed"}, "revalidation_already_consumed"),
    ],
)
def test_a_release_without_its_grounds_is_refused_and_leaves_the_quarantine(change: dict, reason: str) -> None:
    facts = {"at": 24 * DAY, "entry": 10 * DAY, **change}
    history = quarantined(seen(facts["at"], "0.95"), releases=(release(**facts),))
    assert [(item.granted, item.reason) for item in history.releases] == [(False, reason)]
    assert history.at(FAR - 1, FILL).state is QUARANTINE


def test_a_release_at_exactly_14_days_returns_to_disabled_and_needs_a_new_48_hour_proof() -> None:
    at = 24 * DAY
    history = quarantined(seen(11 * DAY, "0.95"), seen(at, "0.95"), releases=(release(at, 10 * DAY),))
    assert [(item.granted, item.reason) for item in history.releases] == [(True, "")]
    assert moves(history)[-2:] == [
        (at, 0, DISABLED, "quarantine_released", None),  # no episode
        (at + 48 * HOUR, 0, WARNING, "recovered_after_48_hours_at_or_above_0_40", None),
    ]


def test_a_release_spends_its_revalidation_once_and_an_earlier_episode_still_counts() -> None:
    first, second = 24 * DAY, 24 * DAY + 3 * DAY + 14 * DAY
    history = quarantined(
        seen(first, "0.95"),
        seen(27 * DAY, "0.2"),  # the third episode; the second one, 17 days earlier, is still inside the 30 days
        seen(second, "0.95"),
        seen(second + DAY, "0.95"),
        releases=(
            release(first, 10 * DAY),
            release(second, 27 * DAY, name="r-2", evidence=("b", "a")),
            release(second + DAY, 27 * DAY, name="r-3", evidence=("c",)),
        ),
    )
    assert [item.reason for item in history.releases] == ["", "revalidation_consumed_by_an_earlier_release", ""]
    assert [item[2] for item in moves(history)][3:6] == [DISABLED, WARNING, QUARANTINE]
    assert history.transitions[5].episode == 3


def test_a_release_where_no_quarantine_is_in_force_changes_nothing() -> None:
    history = replayed(seen(0, "0.2"), seen(DAY, "0.35"), releases=(release(DAY, 0),))
    assert [item.reason for item in history.releases] == ["no_quarantine_in_force"]
    assert [item[2] for item in moves(history)] == [DISABLED]
    # one from before the first observation is answered by that observation, and by none where nothing was observed
    early = replayed(seen(DAY, "0.2"), releases=(release(HOUR, 0),))
    assert [(item.release_ns - G, item.reason) for item in early.releases] == [(HOUR, "no_quarantine_in_force")]
    assert not replayed(releases=(release(HOUR, 0),)).releases


def test_two_releases_of_one_instant_are_answered_in_their_order_and_only_the_first_one_counts() -> None:
    at = 24 * DAY
    both = (release(at, 10 * DAY), release(at, 10 * DAY, name="r-2", evidence=("b",)))
    history = quarantined(seen(at, "0.95"), releases=both)
    assert [(item.release_id, item.reason) for item in history.releases] == [
        ("r-1", ""),
        ("r-2", "no_quarantine_in_force"),
    ]


def test_a_shorter_horizon_is_the_exact_prefix_of_a_longer_one() -> None:
    items = (
        seen(0, "0.5"),
        unknown(HOUR, 30 * HOUR, hidden=True),
        seen(2 * HOUR, "0.75"),
        seen(30 * HOUR, "0.45"),
        seen(100 * HOUR, "0.2"),
        seen(20 * DAY, "0.9"),
    )
    releases = (release(20 * DAY, 100 * HOUR),)
    whole = replayed(*items, releases=releases)
    for hours in range(1, 24 * 24):
        horizon = G + hours * HOUR
        part = replayed(*(item for item in items if item.time_ns < horizon), releases=releases, horizon=horizon)
        assert part.transitions == tuple(item for item in whole.transitions if item.time_ns < horizon)
        assert part.releases == tuple(item for item in whole.releases if item.release_ns < horizon)
        assert part.statuses == tuple(item for item in whole.statuses if item.time_ns < horizon)


@pytest.mark.parametrize(
    ("items", "releases", "reason"),
    [
        ((seen(1, "0.5"), seen(1, "0.5")), (), "observations_not_strictly_increasing"),
        ((seen(2, "0.5", phase=1), seen(2, "0.5")), (), "observations_not_strictly_increasing"),
        ((unknown(1, 2),), (), "no_observation_where_the_knowledge_changes"),
        ((seen(1, "0.5"),), (release(2, 1),), "no_observation_where_the_knowledge_changes"),
        ((seen(1, "0.5", phase=1),), (release(1, 0),), "no_observation_where_the_knowledge_changes"),
        ((seen(1, "0.5"), seen(3)), (release(3, 1), release(2, 1)), "releases_not_ordered"),
        ((replace(seen(1, "0.5"), at_least_0_70=True, below_0_30=True),), (), "observation_comparisons_inconsistent"),
        ((replace(seen(1, "0.5"), below_0_30=None),), (), "observation_comparisons_inconsistent"),
        ((replace(seen(1, "0.2"), below_0_30=1),), (), "observation_comparisons_inconsistent"),
        ((replace(seen(1, "0.5"), open=True),), (), "observation_open_although_it_proves_a_reading"),
        ((replace(seen(1), settles_ns=G + 2),), (), "observation_settled_twice"),
        ((unknown(1, 1),), (), "observation_settles_before_it_is_open"),
        ((replace(unknown(1), hidden_disable=True),), (), "observation_malformed"),
        ((replace(seen(1), phase=len(HISTORICAL_EXECUTION_EQUAL_INSTANT_PHASES)),), (), "observation_phase_invalid"),
        ((replace(seen(1), phase=True),), (), "observation_phase_invalid"),
        ((replace(seen(1), time_ns=float(G)),), (), "observation_time_ns_invalid"),
        ((replace(seen(1), breach=1),), (), "observation_malformed"),
        ((seen(1),), (replace(release(1, 0), revalidation_ids=("",)),), "release_malformed"),
        ((seen(1),), (replace(release(1, 0), revalidation_ids=("a", 1)),), "release_malformed"),
        ((object(),), (), "observation_malformed"),
    ],
)
def test_malformed_or_incomplete_input_is_refused(items: tuple, releases: tuple, reason: str) -> None:
    with pytest.raises(GovernedPaperEdgeStateError, match=reason):
        replayed(*items, releases=releases)


def test_an_observation_at_the_horizon_is_refused_and_the_bounds_are_the_prdv4_ones() -> None:
    with pytest.raises(GovernedPaperEdgeStateError, match="observation_at_or_after_the_horizon"):
        replayed(seen(HOUR, "0.5"), horizon=G + HOUR)
    assert machine.GOVERNED_PAPER_EDGE_RECOVERY_NS == 48 * HOUR
    assert machine.GOVERNED_PAPER_EDGE_EPISODE_WINDOW_NS == 30 * DAY
    assert machine.GOVERNED_PAPER_EDGE_QUARANTINE_NS == 14 * DAY
    assert machine.GOVERNED_PAPER_EDGE_REFUSING_STATES == (DISABLED, QUARANTINE)
    # nothing observed: nothing established, and nothing open either
    assert replayed().at(G, 0) == machine.GovernedPaperEdgeStatus(G, 0, NOT_ESTABLISHED, 0)
