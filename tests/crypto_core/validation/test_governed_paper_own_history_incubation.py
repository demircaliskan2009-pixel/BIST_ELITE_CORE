"""The one incubation authority over the lineage's own U1 to U4 history: evidence v3, its standings, graduation and prefixes
(S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1, item C-6; evidence v1 and U5 keep their accepted module).

SYNTHETIC TEST VALUES ONLY: the record, its approval and bases are TEST_ONLY rows of a synthetic lineage; none is a decision.
"""

from __future__ import annotations

import functools
from collections.abc import Iterator
from dataclasses import replace

import pytest

from crypto_core.validation import governed_paper_own_history_source as source
from crypto_core.validation.governed_paper_incubation_authority import (
    GOVERNED_PAPER_INCUBATION_EVIDENCE_SCHEMA,
    GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA,
    GovernedPaperIncubationCoverage,
    GovernedPaperIncubationError,
    GovernedPaperIncubationState,
    build_governed_paper_incubation_evidence,
    build_governed_paper_incubation_reading,
    derive_governed_paper_incubation_authority,
    governed_paper_incubation_evidence_to_dict,
    governed_paper_incubation_fill_permitted,
    governed_paper_incubation_own_history_standings,
    governed_paper_incubation_prefix_digest,
    governed_paper_incubation_reading_digest,
    governed_paper_incubation_record_digest,
    governed_paper_incubation_state_at,
)
from crypto_core.validation.governed_paper_own_history import (
    GovernedPaperOwnHistoryEvidence,
    GovernedPaperOwnHistoryTrigger,
    derive_governed_paper_own_history,
    governed_paper_own_history_evidence_digest,
)
from crypto_core.validation.governed_paper_own_history_source import GovernedPaperOwnHistoryContext

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import own_history_worlds as worlds
    import test_governed_paper_incubation_authority as iat
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import own_history_worlds as worlds
    from tests.crypto_core.validation import test_governed_paper_incubation_authority as iat

DAY, G = worlds.DAY, worlds.G
CLASSES = ("U1", "U2", "U3", "U4", "U5")
OWN = CLASSES[:4]
Cov, St = GovernedPaperIncubationCoverage, GovernedPaperIncubationState
START = G + 1  # the record: published and ACTIVE from one nanosecond after the genesis on
END = START + 91 * DAY
SETTLED = worlds.DECISION_AT  # the final rate of the last window of a day is published 10 s into the next one
LONG = worlds.trading(93, worlds.every_other(0, 138, 2, "0.5", 1))
MONTH = worlds.trading(34, worlds.every_other(0, 50, 2, "0.5", 1))
KEY = iat.lineage(
    genesis_id="genesis-own-history",
    genesis_digest="1" * 64,
    genesis_start_ns=G,
    bootstrap_end_ns=G + iat.H_DAYS * DAY,
    edge_id="variant-own",
)


@pytest.fixture(autouse=True, scope="module")
def _test_only_tables() -> Iterator[None]:
    with iat.table(iat.TEST_TABLE), pytest.MonkeyPatch.context() as patch:
        patch.setattr(source, "_APPROVAL_TABLE", worlds.TEST_TABLE)
        yield


def refused(code: str):  # noqa: ANN201
    return pytest.raises(GovernedPaperIncubationError, match=f"^governed_paper_incubation_authority:{code}$")


def measured(world: worlds.World, context: GovernedPaperOwnHistoryContext, **changes: object):  # noqa: ANN201
    result = worlds.result_of(world)
    return derive_governed_paper_own_history(
        context,
        lineage=worlds.lineage_of(world, **changes),
        lifecycle=(),
        result=result,
        expected_result_digest=result.result_digest,
        outcome=worlds.outcome_of(world),
        dataset=worlds.dataset_and_run(world).dataset,
    )


@functools.cache
def history(world: worlds.World) -> GovernedPaperOwnHistoryEvidence:
    return measured(world, worlds.full_context(world))


@functools.cache
def record_context(covered: tuple[str, ...] = CLASSES, start: int = START):  # noqa: ANN201
    record = iat.record(
        start,
        covered,
        genesis_id=KEY.genesis_id,
        genesis_digest=KEY.genesis_digest,
        genesis_start_ns=G,
        edge_id=KEY.edge_id,
    )
    digest = governed_paper_incubation_record_digest(record)
    return iat.context(
        (iat.approval(0, record, start),), iat.all_bases(start, start + 91 * DAY, published=start, digest=digest)
    )


def authority(own: GovernedPaperOwnHistoryEvidence | None, covered: tuple[str, ...] = CLASSES, **options: object):  # noqa: ANN201
    horizon = options.pop("horizon", None) or (LONG.end_ns if own is None else own.horizon_ns)
    return derive_governed_paper_incubation_authority(
        record_context(covered),
        lineage=KEY,
        horizon_ns=horizon,  # type: ignore[arg-type]
        own_history=own,
        **options,  # type: ignore[arg-type]
    )


def standings(own: GovernedPaperOwnHistoryEvidence, sequence: int, covered: tuple[str, ...] = CLASSES) -> tuple:
    """How U1 to U4 stand at decision ``sequence``, each as ``(coverage, reason)``."""

    found, reading = authority(own, covered), own.reading_of(sequence)
    state, _ = governed_paper_incubation_state_at(found, reading.time_ns, attempts_before=())
    return tuple(
        (item.coverage, item.reason) for item in governed_paper_incubation_own_history_standings(found, state, reading)
    )


# --- graduation -----------------------------------------------------------------------------------------------------------


KNOWN = ((G + 3 * DAY, "WIN"), (G + 4 * DAY, "LOSS"))


def test_a_record_over_all_five_classes_graduates_when_the_last_own_history_is_complete() -> None:
    own = history(LONG)
    found = authority(own, known_trades=KNOWN)
    ends = {item.covered_class: item.completion_ns for item in found.own_history_completions}
    assert ends == {name: own.completed_from(name) for name in OWN}
    # 30 and 90 completed days, each known once the settlement of its last midnight is published
    assert (ends["U1"], ends["U2"]) == (G + 30 * DAY + SETTLED, G + 90 * DAY + SETTLED)
    assert (found.schema, found.own_history_evidence_digest) == (
        GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA,
        own.evidence_digest,
    )
    assert (found.graduation_ns, found.final_state) == (ends["U2"], St.GRADUATED)
    assert (found.base_segments[0].start_ns, found.base_segments[-1].end_ns) == (START, ends["U2"])
    before, at = ends["U2"] - 1, ends["U2"]
    assert governed_paper_incubation_state_at(found, before, attempts_before=())[0] is St.ACTIVE
    assert governed_paper_incubation_state_at(found, at, attempts_before=())[0] is St.GRADUATED
    assert governed_paper_incubation_fill_permitted(found, before) is True
    assert governed_paper_incubation_fill_permitted(found, at) is False
    # every selected class has to end: by day 34 U2 has not, and without a known loss U5 never does; the bound stays the end
    for held in (authority(history(MONTH), known_trades=KNOWN), authority(own, known_trades=KNOWN[:1])):
        assert (held.graduation_ns, held.final_state, held.final_ns) == (None, St.EXPIRED_HOLD, END)


def test_only_the_selected_classes_end_a_record() -> None:
    own = history(LONG)
    ends = {name: own.completed_from(name) for name in OWN}
    for covered, last in ((("U3",), "U3"), (("U3", "U4"), "U4"), (("U1", "U3", "U4"), "U1")):
        found = authority(own, covered)
        assert (found.graduation_ns, found.final_state) == (ends[last], St.GRADUATED), covered
    # without the own-history evidence no U1 to U4 history is ever proven complete (evidence v1, as accepted)
    legacy = authority(None, ("U3",))
    assert (legacy.schema, legacy.graduation_ns, legacy.final_state) == (
        GOVERNED_PAPER_INCUBATION_EVIDENCE_SCHEMA,
        None,
        St.EXPIRED_HOLD,
    )
    assert (legacy.own_history_evidence_digest, legacy.own_history_completions) == ("", ())


def test_a_completion_after_the_bound_cannot_graduate_an_expired_record() -> None:
    """The capture of day 60 becomes known only after the record ended: the ninety days are complete too late."""

    late = G + 92 * DAY
    segments = tuple(
        (series, start, end, late if start == G + 60 * DAY else known)
        for series, start, end, known in worlds.daily_segments(LONG)
    )
    own = measured(LONG, worlds.context_of(LONG, segments))
    found = authority(own, known_trades=KNOWN)
    ends = {item.covered_class: item.completion_ns for item in found.own_history_completions}
    assert ends["U1"] == G + 30 * DAY + SETTLED and ends["U2"] == late > END
    assert (found.graduation_ns, found.final_state, found.final_ns) == (None, St.EXPIRED_HOLD, END)


# --- per-reading standing -------------------------------------------------------------------------------------------------


def excepted(reason: str) -> tuple:
    return Cov.COLD_START_EXCEPTED, reason


def ended(name: str) -> tuple:
    return Cov.COVERAGE_ENDED, f"{name}_own_history_complete"


def test_each_reading_leaves_the_exception_alone_and_for_good() -> None:
    own = history(MONTH)
    ends = {name: own.completed_from(name) for name in OWN}
    assert ends["U3"] < ends["U4"] < ends["U1"] and ends["U2"] is None
    young = excepted("u1_fewer_than_30_completed_utc_days"), excepted("u2_fewer_than_90_completed_utc_days")
    ten, twenty = excepted("u3_fewer_than_10_completed_orders"), excepted("u4_fewer_than_20_completed_orders")
    seen = []
    for reading in own.readings:
        if reading.trigger is not GovernedPaperOwnHistoryTrigger.DECISION or reading.time_ns < START:
            continue
        at = reading.time_ns
        expected = (
            young[0] if at < ends["U1"] else ended("u1"),
            young[1],
            ten if at < ends["U3"] else ended("u3"),
            twenty if at < ends["U4"] else ended("u4"),
        )
        assert standings(own, reading.decision_sequence) == expected, at
        seen.append(tuple(item[0] for item in expected))
    x, e = Cov.COLD_START_EXCEPTED, Cov.COVERAGE_ENDED
    assert list(dict.fromkeys(seen)) == [(x, x, x, x), (x, x, e, x), (x, x, e, e), (e, x, e, e)]


def test_a_class_is_covered_only_under_an_active_record_that_selects_it() -> None:
    own = history(MONTH)
    found = authority(own)
    reading = own.reading_of(3)
    for state in St:
        rows = governed_paper_incubation_own_history_standings(found, state, reading)
        if state is St.ACTIVE:
            assert {item.coverage for item in rows} == {Cov.COLD_START_EXCEPTED}
        else:
            assert {(item.coverage, item.reason) for item in rows} == {
                (Cov.NOT_COVERED, f"incubation_{state.value.lower()}")
            }
    selected = standings(own, 3, ("U3", "U5"))
    assert [item[0] for item in selected] == [
        Cov.NOT_COVERED,
        Cov.NOT_COVERED,
        Cov.COLD_START_EXCEPTED,
        Cov.NOT_COVERED,
    ]
    assert selected[0][1] == "u1_not_selected_by_the_record"


def test_a_missing_or_disputed_history_is_ordinary_and_never_excepted() -> None:
    """The capture of the genesis day never arrives: nothing over it is proven, so nothing of it is "insufficient"."""

    segments = tuple(item for item in worlds.daily_segments(MONTH) if item[1] != G)
    own = measured(MONTH, worlds.context_of(MONTH, segments))
    for sequence in (3, 20, 60):
        rows = standings(own, sequence)
        assert rows[:2] == (
            (Cov.ORDINARY, "u1_ordinary:missing_or_unproven_history"),
            (Cov.ORDINARY, "u2_ordinary:missing_or_unproven_history"),
        )
    # a source revoked at an instant proves nothing from there on, not even that a history is too short
    at = worlds.decision_ns(6)
    context = worlds.full_context(MONTH)
    revoked = replace(
        context,
        revocations=(
            source.build_governed_paper_own_history_revocation(
                revocation_id="synthetic-revocation-1",
                qualification_digest=context.qualification.qualification_digest,  # type: ignore[union-attr]
                effective_from_ns=at,
                approval_kind=worlds.TEST_ONLY,
                approver_reference="test-only",
            ),
        ),
    )
    own = measured(MONTH, revoked)
    assert {item[0] for item in standings(own, 5)} == {Cov.COLD_START_EXCEPTED}
    assert {item[0] for item in standings(own, 6)} == {Cov.ORDINARY}


# --- evidence v3 ------------------------------------------------------------------------------------------------------------


def evidence(  # noqa: ANN201
    own: GovernedPaperOwnHistoryEvidence | None,
    sequences: tuple[int, ...],
    attempts: tuple[int, ...] = (),
    **changes: object,
):
    horizon = MONTH.end_ns if own is None else own.horizon_ns
    found = authority(own, horizon=horizon)
    readings = tuple(
        build_governed_paper_incubation_reading(
            found,
            kelly=iat.kelly_at(worlds.decision_ns(sequence), sequence),
            attempts_before=tuple(worlds.decision_ns(item) for item in attempts if item < sequence),
            own_history=own,
        )
        for sequence in sequences
    )
    values: dict[str, object] = {
        "lineage": KEY,
        "horizon_ns": horizon,
        "known_trades": (),
        "readings": readings,
        "attempts": tuple((item, worlds.decision_ns(item)) for item in attempts),
        "own_history": own,
    }
    return build_governed_paper_incubation_evidence(record_context(), **{**values, **changes})  # type: ignore[arg-type]


def test_the_evidence_names_the_own_history_it_read_and_v1_never_carries_it() -> None:
    own = history(MONTH)
    found = evidence(own, (1, 2, 3), attempts=(1, 2))
    assert found.schema_version == GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA
    assert found.authority.own_history_evidence_digest == own.evidence_digest
    assert [[item.covered_class for item in reading.own_history] for reading in found.readings] == [list(OWN)] * 3
    legacy = evidence(None, (1, 2, 3), attempts=(1, 2))
    assert legacy.schema_version == GOVERNED_PAPER_INCUBATION_EVIDENCE_SCHEMA
    for item, names in ((found, {"own_history_evidence_digest", "own_history_completions"}), (legacy, set())):
        payload = governed_paper_incubation_evidence_to_dict(item)
        assert {key for key in payload["authority"] if key.startswith("own_history")} == names  # type: ignore[attr-defined]
        assert all(("own_history" in reading) is bool(names) for reading in payload["readings"])  # type: ignore[attr-defined]
    # the attempt ledger, its bound and its states are the same with and without the own history
    assert (found.authority.attempt_instants, found.authority.exhaustion_ns) == (
        legacy.authority.attempt_instants,
        legacy.authority.exhaustion_ns,
    )


def test_attempts_and_orders_are_separate_populations() -> None:
    """Twenty-one admitted entries exhaust the record; the more numerous orders of the same span never count as attempts."""

    own = history(MONTH)
    assert len([item for item in own.orders if item.submitted_at_ns < worlds.decision_ns(40)]) > 21  # noqa: PLR2004
    entries = tuple(range(0, 42, 2))
    exhausted = evidence(own, entries, attempts=entries)
    assert exhausted.authority.exhaustion_ns == worlds.decision_ns(entries[-1])
    assert evidence(own, entries, attempts=entries[:-1]).authority.exhaustion_ns is None


def test_evidence_of_another_lineage_horizon_or_seal_is_refused() -> None:
    own = history(MONTH)
    for forged in (replace(own, edge_id="another"), replace(own, evidence_digest="0" * 64), object()):
        with refused("own_history_evidence_not_authentic"):
            authority(forged, horizon=MONTH.end_ns)  # type: ignore[arg-type]
    with refused("own_history_evidence_not_of_the_lineage"):
        authority(own, horizon=MONTH.end_ns - 1)
    for changes in ({"genesis_digest": "7" * 64}, {"edge_id": "another"}):  # authentic, but of another lineage
        seed = replace(own, evidence_digest="", **changes)  # type: ignore[arg-type]
        resealed = replace(seed, evidence_digest=governed_paper_own_history_evidence_digest(seed))
        with refused("own_history_evidence_not_of_the_lineage"):
            authority(resealed)


def test_a_reading_is_the_authoritys_own_decision_of_the_same_evidence() -> None:
    own, longer = history(MONTH), history(LONG)
    found = authority(own)
    kelly = iat.kelly_at(worlds.decision_ns(3), 3)
    for given, other in ((found, None), (found, longer), (authority(None, horizon=MONTH.end_ns), own)):
        with refused("own_history_evidence_not_the_authoritys"):
            build_governed_paper_incubation_reading(given, kelly=kelly, attempts_before=(), own_history=other)
    with refused("own_history_reading_not_of_the_decision"):
        build_governed_paper_incubation_reading(
            found, kelly=iat.kelly_at(worlds.decision_ns(3), 4), attempts_before=(), own_history=own
        )
    # a reading resealed with a standing the evidence does not show is refused by the rebuild
    good = build_governed_paper_incubation_reading(found, kelly=kelly, attempts_before=(), own_history=own)
    claimed = tuple(replace(item, coverage=Cov.COVERAGE_ENDED) for item in good.own_history)
    seed = replace(good, own_history=claimed, reading_digest="")
    resealed = replace(seed, reading_digest=governed_paper_incubation_reading_digest(seed))
    with refused("reading_not_the_authoritys"):
        evidence(own, (), readings=(resealed,))
    with refused("own_history_standing_query_malformed"):
        governed_paper_incubation_own_history_standings(
            authority(None, horizon=MONTH.end_ns), St.ACTIVE, own.reading_of(3)
        )


def test_a_shorter_evidence_is_the_exact_prefix_of_a_longer_one() -> None:
    """A completion joins the prefix only once it is past; nothing before a coordinate is rewritten by a longer lineage."""

    long = evidence(history(LONG), (1, 2, 3), attempts=(1, 2))
    short = evidence(history(MONTH), (1, 2, 3), attempts=(1, 2))
    completion = G + 30 * DAY + SETTLED
    for before in (G, G + 5 * DAY, completion, completion + 1, MONTH.end_ns):
        assert governed_paper_incubation_prefix_digest(
            short, before_ns=before
        ) == governed_paper_incubation_prefix_digest(long, before_ns=before), before
    segments = tuple(
        (series, start, end, G + 32 * DAY if start == G + 29 * DAY else known)
        for series, start, end, known in worlds.daily_segments(MONTH)
    )
    delayed = evidence(measured(MONTH, worlds.context_of(MONTH, segments)), (1, 2, 3), attempts=(1, 2))
    # the later completion is not in the prefix up to the earlier one, and changes it one nanosecond after
    prefix = governed_paper_incubation_prefix_digest
    assert prefix(delayed, before_ns=completion) == prefix(short, before_ns=completion)
    assert prefix(delayed, before_ns=completion + 1) != prefix(short, before_ns=completion + 1)
