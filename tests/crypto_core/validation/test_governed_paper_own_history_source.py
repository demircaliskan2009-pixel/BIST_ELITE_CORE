"""What an own-history measurement may rest on: the source, its coverage statements, its growth, the EF-8 receipts of the
lineage and the grounds of a quarantine release (S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1).

SYNTHETIC TEST VALUES ONLY. The EF-7 and EF-8 artifacts are the authentic ones of the accepted synthetic worlds; every source,
approval and release built here is a TEST_ONLY fixture and none is a human decision.
"""

from __future__ import annotations

import contextlib
import functools
from collections.abc import Iterator
from dataclasses import replace

import pytest

from crypto_core.validation import governed_paper_own_history_source as source
from crypto_core.validation.governed_paper_execution_authority import governed_paper_genesis_authority
from crypto_core.validation.governed_paper_own_history_source import (
    GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_APPROVAL_TABLE,
    GovernedPaperEdgeHealthRelease,
    GovernedPaperOwnHistoryApprovalKind,
    GovernedPaperOwnHistoryApprovalTable,
    GovernedPaperOwnHistoryBinding,
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistoryCoverageView,
    GovernedPaperOwnHistorySeries,
    GovernedPaperOwnHistorySourceError,
    build_governed_paper_edge_health_release,
    build_governed_paper_own_history_capture,
    build_governed_paper_own_history_revocation,
    governed_paper_edge_health_release_grounds,
    governed_paper_own_history_binding,
    governed_paper_own_history_canonical_context,
    governed_paper_own_history_coverage,
    governed_paper_own_history_extension,
    governed_paper_own_history_lifecycle_refused_from,
    governed_paper_own_history_lineage,
    governed_paper_own_history_qualification_admission,
    verify_governed_paper_edge_health_release,
    verify_governed_paper_own_history_capture,
    verify_governed_paper_own_history_qualification,
    verify_governed_paper_own_history_revocation,
)
from crypto_core.validation.historical_pit_dataset import HistoricalPitValue, build_historical_pit_record

try:  # the module objects pytest collects (basename import), so the authentic worlds are shared
    import own_history_worlds as worlds
    import test_edge_kill_quarantine_decision as ef8t
    import test_governed_admitted_variant_paper_execution as gpe
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import own_history_worlds as worlds
    from tests.crypto_core.validation import test_edge_kill_quarantine_decision as ef8t
    from tests.crypto_core.validation import test_governed_admitted_variant_paper_execution as gpe

DAY, S0, G = gpe.DAY, gpe.S0, gpe.G
HUMAN, SYNTHETIC = GovernedPaperOwnHistoryApprovalKind.HUMAN_GOVERNANCE, worlds.TEST_ONLY
Series = GovernedPaperOwnHistorySeries
PRODUCTION, TEST_TABLE = GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_APPROVAL_TABLE, worlds.TEST_TABLE
HORIZON = G + 90 * DAY
NOTHING = GovernedPaperOwnHistoryBinding()


@pytest.fixture(autouse=True, scope="module")
def _memoized_verification() -> Iterator[None]:
    """The accepted exact memos of the EF-5 to EF-8 re-proofs, and of the two verifiers this module repeats."""

    with pytest.MonkeyPatch.context() as patch:
        gpe.apply_memos(patch)
        for name in ("verify_edge_kill_quarantine_decision", "verify_edge_paper_admission_decision"):
            patch.setattr(source, name, ef8t._EF8_MEMOS[name])  # noqa: SLF001
        yield


@contextlib.contextmanager
def table(value: object = TEST_TABLE) -> Iterator[None]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(source, "_APPROVAL_TABLE", value)
        yield


def refused(code: str):  # noqa: ANN201
    return pytest.raises(GovernedPaperOwnHistorySourceError, match=f"^governed_paper_own_history_source:{code}$")


@functools.cache
def lineage():  # noqa: ANN201
    inputs, genesis = gpe.world_genesis()
    return governed_paper_own_history_lineage(governed_paper_genesis_authority(genesis, inputs))


def qualification(**changes: object):  # noqa: ANN201
    return worlds.qualification_of(lineage(), **{"approval_time_ns": G - 3 * DAY, **changes})


def revocation(at: int, **changes: object):  # noqa: ANN201
    values: dict[str, object] = {
        "revocation_id": f"synthetic-revocation-{at}",
        "qualification_digest": qualification().qualification_digest,
        "effective_from_ns": at,
        "approval_kind": SYNTHETIC,
        "approver_reference": "test-only",
    }
    return build_governed_paper_own_history_revocation(**{**values, **changes})  # type: ignore[arg-type]


def segment(start: int, end: int, known: int | None = None, series: Series = Series.MARK):  # noqa: ANN201
    return governed_paper_own_history_coverage(
        (),
        series=series,
        series_id="mark",
        instrument=gpe.INS,
        start_ns=start,
        end_ns=end,
        known_from_ns=start if known is None else known,
    )


def capture(*segments: object, **changes: object):  # noqa: ANN201
    values: dict[str, object] = {
        "capture_id": "synthetic-capture-1",
        "qualification_digest": qualification().qualification_digest,
        "segments": segments,
    }
    return build_governed_paper_own_history_capture(**{**values, **changes})  # type: ignore[arg-type]


def release(**changes: object) -> GovernedPaperEdgeHealthRelease:
    """A release of a quarantine entered one day before the first out-of-sample window of the revalidation it names."""

    values: dict[str, object] = {
        "release_id": "synthetic-release-1",
        "genesis_digest": lineage().genesis_digest,
        "edge_id": lineage().edge_id,
        "lifecycle_subject_digest": lineage().lifecycle_subject_digest,
        "quarantine_entry_ns": S0 + 366 * DAY,
        "revalidation_decision_digest": ef8t.revalidation().paper_admission_decision_digest,
        "revalidation_known_ns": ef8t.REVALIDATION_HORIZON,
        "release_ns": ef8t.REVALIDATION_HORIZON + 1,
        "approval_kind": SYNTHETIC,
        "approver_reference": "test-only",
        "approval_time_ns": ef8t.REVALIDATION_HORIZON + 1,
    }
    return build_governed_paper_edge_health_release(**{**values, **changes})  # type: ignore[arg-type]


# --- the artifacts -----------------------------------------------------------------------------------------------------


def test_every_artifact_is_its_builders_canonical_form_and_no_permission() -> None:
    longest = "an inner space " + "x" * 241
    made = (
        (
            qualification(revision=longest),
            verify_governed_paper_own_history_qualification,
            "qualification_digest",
        ),
        (revocation(G), verify_governed_paper_own_history_revocation, "revocation_digest"),
        (capture(segment(G, G + DAY)), verify_governed_paper_own_history_capture, "capture_digest"),
        (release(), verify_governed_paper_edge_health_release, "release_digest"),
    )
    for artifact, verify, name in made:
        verdict = verify(artifact)
        assert (verdict.intact, verdict.recomputed_digest) == (True, getattr(artifact, name)), name
        assert getattr(artifact, "production_use_authorized", False) is False
        for forged in (
            replace(artifact, **{name: "0" * 64}),
            replace(artifact, schema_version="governed-paper-own-history-qualification.v2"),
            object(),
            None,
        ):
            assert verify(forged).intact is False, name
    for claimed in (qualification(), release()):  # no permission can be added, resealed or not
        permitted = replace(claimed, production_use_authorized=True)
        name = "release_digest" if type(claimed) is GovernedPaperEdgeHealthRelease else "qualification_digest"
        verify = verify_governed_paper_edge_health_release if name == "release_digest" else made[0][1]
        assert verify(permitted).intact is False
        assert verify(source._sealed(replace(permitted, **{name: ""}), name)).intact is False  # noqa: SLF001


@pytest.mark.parametrize(
    ("build", "changes", "code"),
    [
        (qualification, {"exchange": ""}, "exchange_invalid"),
        (qualification, {"provider": " padded"}, "provider_invalid"),
        (qualification, {"revision": "x" * 257}, "revision_invalid"),
        (qualification, {"instrument": "a\nb"}, "instrument_invalid"),
        (qualification, {"instrument": "a\x1fb"}, "instrument_invalid"),
        (qualification, {"instrument": "a\x7fb"}, "instrument_invalid"),
        (qualification, {"provider": "BIST30 feed"}, "bist_scope_leakage:provider"),
        (release, {"release_id": "live_release"}, "forbidden_scope_token:release_id"),
        (qualification, {"mark_series_id": 1}, "mark_series_id_invalid"),
        (qualification, {"executable_binding_digest": "x"}, "executable_binding_digest_invalid"),
        (qualification, {"approval_kind": "TEST_ONLY_SYNTHETIC"}, "approval_kind_invalid"),
        (qualification, {"approval_time_ns": -1}, "approval_time_ns_invalid"),
        (qualification, {"approval_time_ns": True}, "approval_time_ns_invalid"),
        (functools.partial(revocation, G), {"qualification_digest": None}, "qualification_digest_invalid"),
        (functools.partial(revocation, G), {"effective_from_ns": 1.0}, "effective_from_ns_invalid"),
        (release, {"release_ns": "1"}, "release_ns_invalid"),
        (release, {"quarantine_entry_ns": -1}, "quarantine_entry_ns_invalid"),
        (release, {"revalidation_decision_digest": "A" * 64}, "revalidation_decision_digest_invalid"),
    ],
)
def test_a_malformed_field_builds_nothing(build, changes: dict[str, object], code: str) -> None:
    with refused(code):
        build(**changes)


def test_a_capture_states_disjoint_intervals_in_the_order_they_became_known() -> None:
    first, second = segment(G, G + DAY), segment(G + DAY, G + 2 * DAY)
    assert capture(first, second).segments == (first, second)
    late = segment(G - DAY, G, known=G + 5 * DAY)  # completed after the live ones: it acts from its own knowledge on
    assert capture(first, second, late).segments[-1] is late
    overlapping = segment(G + DAY - 1, G + 2 * DAY)
    for segments, code in (
        ((second, first), "segments_not_in_knowledge_order"),
        ((first, overlapping), "segments_overlap"),
        ((replace(first, end_ns=G),), "segment_empty"),
        ((replace(first, series="MARK"),), "series"),
        (([first],), "segments"),
    ):
        with refused(f"capture_malformed:{code}"):
            capture(*segments)
    with refused("capture_malformed:segments"):
        capture(segments=[first])
    with refused("coverage_series_invalid"):
        segment(G, G + DAY, series="MARK")  # type: ignore[arg-type]
    # intervals of different series do not concern each other
    assert len(capture(first, segment(G, G + DAY, series=Series.FUNDING)).segments) == 2  # noqa: PLR2004


@pytest.mark.parametrize("series", Series, ids=lambda item: item.name)
def test_every_series_is_checked_for_itself_whatever_the_others_state(series: Series) -> None:
    """No member of the enumeration escapes: the same intervals are accepted and refused in each of them."""

    assert source._SERIES == tuple(Series)  # noqa: SLF001
    others = tuple(segment(G, G + 3 * DAY, series=item) for item in Series if item is not series)

    def stated(*intervals: tuple[int, int]) -> tuple:
        own = tuple(
            segment(start, end, known=G + index + 1, series=series) for index, (start, end) in enumerate(intervals)
        )
        return capture(*others, *own).segments[len(others) :]

    adjacent, gap = ((G, G + DAY), (G + DAY, G + 2 * DAY)), ((G, G + DAY), (G + DAY + 1, G + 2 * DAY))
    for intervals in (adjacent, gap, adjacent[::-1], ((G, G + 1),)):  # the last one holds a single nanosecond
        assert [(item.start_ns, item.end_ns) for item in stated(*intervals)] == list(intervals)
    one_shared = ((G, G + DAY), (G + DAY - 1, G + 2 * DAY))
    for intervals in (one_shared, one_shared[::-1], ((G, G + 2 * DAY), (G + DAY, G + DAY + 1)), ((G, G + DAY),) * 2):
        with refused("capture_malformed:segments_overlap"):
            stated(*intervals)
    empty = replace(segment(G, G + DAY, series=series), end_ns=G)
    with refused("capture_malformed:segment_empty"):
        capture(*others, empty)


def test_a_coverage_statement_counts_final_records_by_their_visibility() -> None:
    def record(sequence: int, event: int, visible: int, final: int | None, series: str = "mark"):  # noqa: ANN202
        return build_historical_pit_record(
            series_id=series,
            data_requirement_key="mark_price",
            instrument=gpe.INS,
            sequence_id=sequence,
            event_time_ns=event,
            available_at_ns=visible,
            finalized_at_ns=final,
            revision_vintage_id=None,
            values=(HistoricalPitValue("mark_price", worlds.d(40)),),
        )

    inside = [record(1, G - 5, G, G), record(2, G, G + 1, G + DAY - 1)]
    outside = [
        record(3, G, G - 1, G - 1),  # visible before the start
        record(4, G, G + 1, G + DAY),  # final only at the end, which the interval excludes
        record(5, G, G + 1, None),  # never final
        record(6, G, G + 1, G + 1, "another"),
    ]

    def stated(records: list) -> tuple[int, str]:
        found = governed_paper_own_history_coverage(
            records,
            series=Series.MARK,
            series_id="mark",
            instrument=gpe.INS,
            start_ns=G,
            end_ns=G + DAY,
            known_from_ns=G,
        )
        return found.record_count, found.records_digest

    assert stated([*inside, *outside]) == stated(inside[::-1]) and stated(inside)[0] == 2  # noqa: PLR2004
    assert stated(inside[:1])[1] != stated(inside)[1]


# --- the approval table ------------------------------------------------------------------------------------------------


def test_production_admits_no_artifact_and_the_test_table_only_synthetic_ones() -> None:
    human = qualification(approval_kind=HUMAN)
    admission = governed_paper_own_history_qualification_admission
    assert admission(qualification()) == "synthetic_qualification_refused_on_the_production_table"
    assert admission(human) == "qualification_not_authorized_for_production_use"
    with table():
        assert admission(qualification()) == ""
        assert admission(human) == "only_test_only_synthetic_qualifications_on_the_test_only_table"
    listed = replace(PRODUCTION, admitted_qualification_digests=(human.qualification_digest,))
    with table(listed):  # what a separate human authorization would state: that one digest and nothing else
        assert admission(human) == ""
        assert admission(qualification(approval_kind=HUMAN, revision="2")).startswith("qualification_not_authorized")
    assert PRODUCTION.admitted_qualification_digests == PRODUCTION.admitted_release_digests == ()


@pytest.mark.parametrize(
    "forged",
    [
        replace(PRODUCTION, admitted_kind=SYNTHETIC),
        replace(TEST_TABLE, admitted_kind=HUMAN),
        replace(TEST_TABLE, admitted_qualification_digests=("0" * 64,)),
        replace(TEST_TABLE, admitted_release_digests=("0" * 64,)),
        replace(PRODUCTION, admitted_release_digests=("x",)),
        replace(PRODUCTION, admitted_qualification_digests=["0" * 64]),
        replace(PRODUCTION, table_id="another"),
        GovernedPaperOwnHistoryApprovalTable("test_only", HUMAN, (), ()),
        object(),
    ],
)
def test_a_malformed_table_admits_nothing(forged: object) -> None:
    with table(forged), refused("approval_table_malformed"):
        governed_paper_own_history_qualification_admission(qualification())


# --- the context ---------------------------------------------------------------------------------------------------------


def canonical(context: object, horizon_ns: int = HORIZON) -> GovernedPaperOwnHistoryContext:
    return governed_paper_own_history_canonical_context(context, lineage=lineage(), horizon_ns=horizon_ns)


def context(**changes: object) -> GovernedPaperOwnHistoryContext:
    values: dict[str, object] = {"qualification": qualification(), "capture": capture(segment(G, G + DAY))}
    return GovernedPaperOwnHistoryContext(**{**values, **changes})  # type: ignore[arg-type]


def test_a_canonical_context_holds_authentic_artifacts_of_one_lineage_known_by_the_horizon() -> None:
    whole = context(
        revocations=(revocation(G + DAY), revocation(G + DAY, revocation_id="another")),
        releases=(release(), release(release_id="synthetic-release-2")),
        revalidations=(ef8t.revalidation(),),
    )
    for item in (GovernedPaperOwnHistoryContext(), context(), context(capture=None), whole):
        assert canonical(item) is item


FOREIGN = {
    "context_malformed": lambda: None,
    "context_malformed:revocations": lambda: context(revocations=[]),
    "context_malformed:releases": lambda: context(releases=None),
    "context_malformed:revalidations": lambda: context(revalidations=(object(),)),
    "context_malformed:capture_or_revocation_without_a_qualification": lambda: context(qualification=None),
    "qualification_not_authentic": lambda: context(qualification=replace(qualification(), exchange="another")),
    "qualification_of_another_lineage": lambda: context(qualification=qualification(instrument="ANOTHER")),
    "revocation_not_authentic": lambda: context(revocations=(replace(revocation(G), effective_from_ns=G + 1),)),
    "revocation_foreign": lambda: context(revocations=(revocation(G, qualification_digest="0" * 64),)),
    "revocations_not_ordered": lambda: context(revocations=(revocation(G + 1), revocation(G))),
    "capture_not_authentic": lambda: context(capture=replace(capture(), capture_id="another")),
    "capture_foreign": lambda: context(capture=capture(qualification_digest="0" * 64)),
    "release_not_authentic": lambda: context(releases=(replace(release(), release_id="x"),)),
    "release_of_another_subject": lambda: context(
        releases=(release(genesis_digest="0" * 64),), revalidations=(ef8t.revalidation(),)
    ),
    "releases_not_strictly_ordered": lambda: context(
        releases=(release(), release()), revalidations=(ef8t.revalidation(),)
    ),
    "revalidations_not_the_ones_the_releases_name": lambda: context(revalidations=(ef8t.revalidation(),)),
}


@pytest.mark.parametrize("code", FOREIGN)
def test_a_foreign_reordered_or_malformed_context_is_refused(code: str) -> None:
    with refused(code):
        canonical(FOREIGN[code]())


def test_a_context_refuses_another_edges_release_and_a_missing_or_repeated_revalidation() -> None:
    for changes in ({"edge_id": "another"}, {"lifecycle_subject_digest": "0" * 64}):
        with refused("release_of_another_subject"):
            canonical(context(releases=(release(**changes),), revalidations=(ef8t.revalidation(),)))
    for given in ((), (ef8t.revalidation(), ef8t.revalidation()), (ef8t.admission(),)):
        with refused("revalidations_not_the_ones_the_releases_name"):
            canonical(context(releases=(release(),), revalidations=given))


def test_nothing_from_after_the_horizon_enters_a_context() -> None:
    edge = G + DAY
    for item in (  # each holds one thing alone that is known, or ends, exactly there
        context(qualification=qualification(approval_time_ns=edge), capture=None),
        context(revocations=(revocation(edge),), capture=None),
        context(capture=capture(segment(G, edge))),
        context(capture=capture(segment(G - 2 * DAY, G - DAY), segment(G - DAY, G, known=edge))),
        context(releases=(release(approval_time_ns=edge),), revalidations=(ef8t.revalidation(),), capture=None),
    ):
        assert canonical(item, edge) is item
        with refused("context_carries_an_artifact_from_after_the_horizon"):
            canonical(item, edge - 1)


# --- growth from day to day ----------------------------------------------------------------------------------------------


def test_a_source_grows_only_by_what_became_known_from_the_day_on() -> None:
    earlier = context(revocations=(revocation(G + 1),))
    bound = governed_paper_own_history_binding(earlier)
    assert (bound.capture_segment_count, bound.revocation_digests) == (1, (revocation(G + 1).revocation_digest,))
    start, first = G + DAY, segment(G, G + DAY)

    def verdict(**changes: object) -> str:
        later = replace(earlier, **changes)
        return governed_paper_own_history_extension(bound, later, start_ns=start)

    grown = capture(first, segment(start, start + DAY))
    named = {"releases": (release(release_ns=start, approval_time_ns=start),), "revalidations": (ef8t.revalidation(),)}
    assert verdict() == verdict(capture=grown) == ""
    assert verdict(revocations=(*earlier.revocations, revocation(start))) == ""
    assert verdict(**named) == ""
    # one nanosecond before the day it was already known, so the day before should have bound it
    before = "backfilled_before_the_day"
    assert verdict(capture=capture(first, segment(G - DAY, G, known=start - 1))) == before
    assert verdict(revocations=(*earlier.revocations, revocation(start - 1))) == before
    assert verdict(releases=(release(release_ns=start, approval_time_ns=start - 1),)) == before
    assert verdict(releases=(release(release_ns=start - 1, approval_time_ns=start),)) == before
    # what was bound can be neither changed, dropped nor reordered
    rewritten = (
        {"revocations": ()},
        {"revocations": (revocation(start), *earlier.revocations)},
        {"capture": None},
        {"capture": capture()},
        {"capture": capture(replace(first, record_count=1), segment(start, start + DAY))},
        {"capture": capture(first, capture_id="another")},
        {"qualification": qualification(revision="2")},
        {"qualification": None, "capture": None, "revocations": ()},
    )
    assert [verdict(**changes) for changes in rewritten] == ["rewritten"] * len(rewritten)


def test_a_source_may_join_later_but_only_on_the_day_it_was_approved() -> None:
    start = G + DAY
    late = qualification(approval_time_ns=start)
    joined = GovernedPaperOwnHistoryContext(
        qualification=late, capture=capture(segment(start, start + DAY), qualification_digest=late.qualification_digest)
    )
    assert governed_paper_own_history_binding(GovernedPaperOwnHistoryContext()) == NOTHING
    alone = replace(joined, capture=None)
    for later in (alone, joined):
        assert governed_paper_own_history_extension(NOTHING, later, start_ns=start) == ""
        assert governed_paper_own_history_extension(NOTHING, later, start_ns=start + 1) == "backfilled_before_the_day"
    assert governed_paper_own_history_extension(NOTHING, GovernedPaperOwnHistoryContext(), start_ns=start) == ""
    bound = governed_paper_own_history_binding(alone)
    assert (
        governed_paper_own_history_extension(bound, joined, start_ns=start) == ""
    )  # a first capture joins the same way


# --- the EF-8 receipts of the lineage -----------------------------------------------------------------------------------------


def refused_from(*receipts: object, horizon_ns: int = HORIZON) -> int | None:
    return governed_paper_own_history_lifecycle_refused_from(receipts, lineage=lineage(), horizon_ns=horizon_ns)  # type: ignore[arg-type]


def test_the_receipts_are_one_chain_from_the_lineages_own_genesis_receipt() -> None:
    genesis, disabled, quarantined = ef8t.genesis(), ef8t.disabled(), ef8t.quarantined()
    assert lineage().lifecycle_genesis_digest == genesis.kill_quarantine_decision_digest
    assert refused_from() is None and refused_from(genesis) is None
    assert refused_from(genesis, disabled) == disabled.effective_at_ns == ef8t.T_KILL
    assert refused_from(genesis, disabled, quarantined) == disabled.effective_at_ns
    chain = "lifecycle_receipts_not_one_chain_from_the_genesis"
    for receipts in (
        (disabled,),
        (disabled, genesis),
        (genesis, quarantined),
        (genesis, genesis),
        (genesis, disabled, disabled),
        (ef8t.second_genesis(),),
        (genesis, ef8t.disabled(), ef8t.forked_disable()),
    ):
        with refused(chain):
            refused_from(*receipts)
    for forged in (
        replace(disabled, effective_at_ns=disabled.effective_at_ns + 1),
        ef8t._reseal(disabled, effective_at_ns=disabled.effective_at_ns + 1),  # noqa: SLF001
    ):
        with refused("lifecycle_receipt_not_authentic"):
            refused_from(genesis, forged)
    with refused("lifecycle_malformed"):
        refused_from(genesis, object())


def test_a_receipt_of_another_subject_or_from_after_the_horizon_is_refused() -> None:
    genesis, disabled = ef8t.genesis(), ef8t.disabled()
    assert refused_from(genesis, disabled, horizon_ns=ef8t.T_KILL) == ef8t.T_KILL
    with refused("lifecycle_receipt_from_after_the_horizon"):
        refused_from(genesis, disabled, horizon_ns=ef8t.T_KILL - 1)
    for changes in ({"sleeve_id": "another"}, {"lifecycle_subject_digest": "0" * 64}):
        with refused("lifecycle_receipt_of_another_subject"):
            governed_paper_own_history_lifecycle_refused_from(
                (genesis,), lineage=replace(lineage(), **changes), horizon_ns=HORIZON
            )


# --- the coverage view -----------------------------------------------------------------------------------------------------


def test_coverage_is_known_from_the_latest_statement_it_needs() -> None:
    view = GovernedPaperOwnHistoryCoverageView(
        (segment(100, 200, known=100), segment(200, 300, known=500), segment(400, 500, known=400)), 50, 1_000
    )
    assert view.proven_from(100, 199) == 199  # live: known as it runs
    assert view.proven_from(150, 200) == 500  # its last instant lies in the interval completed later
    assert view.proven_from(99, 150) is view.proven_from(250, 300) is view.proven_from(300, 450) is None
    assert view.proven_from(400, 499) == 499 and view.proven_from(400, 500) is None  # past the last statement
    assert GovernedPaperOwnHistoryCoverageView((), 50, None).proven_from(100, 100) is None
    assert (view.usable_from(10), view.usable_from(999), view.usable_from(1_000)) == (50, 999, None)
    unadmitted = GovernedPaperOwnHistoryCoverageView((segment(100, 200, known=100),), None, None)
    assert unadmitted.proven_from(100, 150) is unadmitted.usable_from(100) is None
    revoked = GovernedPaperOwnHistoryCoverageView((segment(100, 200, known=100),), 50, 150)
    assert (revoked.proven_from(100, 149), revoked.proven_from(100, 150)) == (149, None)


# --- the grounds of a release ----------------------------------------------------------------------------------------------


def grounds(item: GovernedPaperEdgeHealthRelease, lifecycle: tuple | None = None, **changes: object):  # noqa: ANN201
    given = GovernedPaperOwnHistoryContext(releases=(item,), revalidations=(ef8t.revalidation(),))
    chain = (ef8t.genesis(),) if lifecycle is None else lifecycle
    return governed_paper_edge_health_release_grounds(
        item, replace(given, **changes), lineage=lineage(), lifecycle=chain
    )


def test_a_fresh_passing_revalidation_of_the_same_subject_grounds_a_release() -> None:
    decision = ef8t.revalidation()
    evidence = (decision.paper_admission_decision_digest, decision.predecessor_digest)
    assert grounds(release()) == ((), "synthetic_release_refused_on_the_production_table")
    assert grounds(release(approval_kind=HUMAN)) == ((), "release_not_authorized_for_production_use")
    with table():
        assert grounds(release()) == (evidence, "")
        assert grounds(release(), revalidations=(ef8t.admission(), decision)) == (evidence, "")  # the one it names
        assert grounds(release(approval_kind=HUMAN))[1] == "only_test_only_synthetic_releases_on_the_test_only_table"


# Each change alone, one nanosecond or one artifact away from the grounded release.
ADJACENT = {
    "release_authority_known_after_the_release": lambda: grounds(
        release(approval_time_ns=ef8t.REVALIDATION_HORIZON + 2)
    ),
    "revalidation_not_supplied": lambda: grounds(release(), revalidations=()),
    "lifecycle_genesis_not_supplied": lambda: grounds(release(), lifecycle=()),
    "revalidation_evidence_not_after_the_disable": lambda: grounds(release(quarantine_entry_ns=S0 + 367 * DAY)),
    "revalidation_known_before_its_own_evidence_ended": lambda: grounds(
        release(revalidation_known_ns=ef8t.REVALIDATION_HORIZON - 1)
    ),
    "revalidation_not_known_before_the_release": lambda: grounds(
        release(release_ns=ef8t.REVALIDATION_HORIZON + 1, revalidation_known_ns=ef8t.REVALIDATION_HORIZON + 1)
    ),
    "release_authorized_before_its_revalidation_was_known": lambda: grounds(
        release(approval_time_ns=ef8t.REVALIDATION_HORIZON)
    ),
}


@pytest.mark.parametrize("reason", ADJACENT)
def test_a_release_without_one_of_its_grounds_is_refused(reason: str) -> None:
    with table():
        assert ADJACENT[reason]()[1] == reason


def test_the_genesis_admission_and_an_advancing_readmission_consume_their_evidence() -> None:
    admission = ef8t.admission()
    genuine = release(revalidation_decision_digest=admission.paper_admission_decision_digest, quarantine_entry_ns=0)
    with table():
        found = grounds(genuine, revalidations=(admission,))
        assert found[1] == "revalidation_already_consumed"  # the genesis admission is no fresh evidence
        readmitted = ef8t.readmitted()
        chain = (ef8t.genesis(), ef8t.disabled(), ef8t.quarantined(), readmitted)
        at = readmitted.effective_at_ns
        # EF-8's own readmission consumes the same revalidation from its own instant on, that instant included
        assert grounds(release(release_ns=at, approval_time_ns=at), chain)[1] == "revalidation_already_consumed"
        assert grounds(release(release_ns=at - 1, approval_time_ns=at - 1), chain)[1] == ""


def test_a_revalidation_that_is_forged_fails_or_is_another_subjects_grounds_nothing() -> None:
    decision = ef8t.revalidation()
    with table():
        forged = replace(decision, correlation_id="another")
        assert grounds(release(), revalidations=(forged,))[1] == "revalidation_not_authentic"
        draft = ef8t.revalidation_draft()  # authentic, but never governed: it does not pass
        claimed = ef8t.ef7t._reseal(  # noqa: SLF001 - and resealed with the verdict it never got, it is a forgery
            draft, gate_verdict=decision.gate_verdict, advances=True
        )
        for item, reason in ((draft, "revalidation_does_not_pass"), (claimed, "revalidation_not_authentic")):
            named = release(revalidation_decision_digest=item.paper_admission_decision_digest)
            assert grounds(named, revalidations=(item,))[1] == reason
        given = GovernedPaperOwnHistoryContext(releases=(release(),), revalidations=(decision,))
        for changes in (
            {"executable_binding_digest": "0" * 64},
            {"profile_semantics_digest": "0" * 64},
            {"parameter_assignment_digest": "0" * 64},
            {"edge_id": "another"},
            {"lifecycle_subject_digest": "0" * 64},
        ):
            found = governed_paper_edge_health_release_grounds(
                release(), given, lineage=replace(lineage(), **changes), lifecycle=(ef8t.genesis(),)
            )
            assert found == ((), "revalidation_of_another_subject"), changes
        for name in (*source._SUBJECT_FIELDS, "sealed_kill_criteria_digest"):  # noqa: SLF001 - nor with one field of its own
            foreign = replace(ef8t.genesis(), **{name: "0" * 64})
            assert grounds(release(), (foreign,)) == ((), "revalidation_of_another_subject"), name


def test_a_lineage_comes_from_a_verified_genesis_authority_alone() -> None:
    inputs, genesis = gpe.world_genesis()
    found = lineage()
    assert (found.genesis_digest, found.genesis_start_ns, found.edge_id) == (
        genesis.genesis_digest,
        G,
        genesis.admitted_variant_id,
    )
    assert found.initial_equity == inputs.economics_policy.initial_equity
    for forged in (genesis, inputs, None):
        with refused("genesis_authority_malformed"):
            governed_paper_own_history_lineage(forged)  # type: ignore[arg-type]
