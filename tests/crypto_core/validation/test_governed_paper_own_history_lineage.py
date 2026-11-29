"""S1_OWN_HISTORY_CAUSAL_UNIFIED_CONSTRUCTION_V2 on world G: seal v14, evidence v14, rule set v13, X1 and the verifier.

World G's genesis has a 30-day bootstrap horizon and one entry decision (day 3), so no 30-day reading completes and no
incubation record can be established in it (``incubation_horizon_exceeds_lineage``): these tests prove the integrated
plumbing (one engine re-run per evaluation, the own-history evidence, the sizing chain v2, the incubation authority v2,
the rule set v13 checks, the seal's X1 binding and the public reconstruction), the production refusal and the byte
identity of every accepted v13 artifact. The long-horizon semantics are proven in ``test_governed_paper_own_history``.
Every artifact here is SYNTHETIC construction evidence, never production own history or readiness.
"""

from __future__ import annotations

import contextlib
import functools
from collections.abc import Iterator
from dataclasses import replace

import pytest

import crypto_core.validation.governed_paper_entry_safety as es
import crypto_core.validation.governed_paper_own_history as oh
from crypto_core.validation.governed_admitted_variant_paper_execution import (
    GovernedPaperExecutionStatus,
    build_governed_paper_day_seal,
    governed_paper_day_seal_to_dict,
)
from crypto_core.validation.governed_paper_entry_safety import (
    GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST,
    GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET,
    GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_DIGEST,
    GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID,
    GovernedPaperEntrySafetyPortfolio,
    GovernedPaperEntrySafetyStatus,
    build_governed_paper_entry_safety_evidence,
    evaluate_governed_paper_entry_safety,
    governed_paper_entry_safety_incubation_basis,
    governed_paper_entry_safety_rule_set,
)
from crypto_core.validation.governed_paper_incubation_authority import (
    GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA,
    GovernedPaperIncubationCoverage,
    GovernedPaperIncubationState,
    governed_paper_incubation_reading_digest,
)
from crypto_core.validation.governed_paper_own_history import (
    GOVERNED_PAPER_OWN_HISTORY_COVERAGE_SCHEMA,
    GOVERNED_PAPER_OWN_HISTORY_EMPTY_CONTEXT,
    GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE,
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistoryCoverage,
    GovernedPaperOwnHistoryInterval,
    GovernedPaperOwnHistorySource,
    GovernedPaperOwnHistoryState,
    GovernedPaperOwnHistoryStatus,
    GovernedPaperOwnHistoryTable,
    governed_paper_own_history_coverage_digest,
    governed_paper_own_history_evidence_digest,
    governed_paper_own_history_prefix_digest,
    governed_paper_own_history_reading_digest,
)
from crypto_core.validation.governed_paper_sizing_chain import GOVERNED_PAPER_SIZING_OWN_HISTORY_EVIDENCE_SCHEMA
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
)

try:  # the module objects pytest collects (basename import), so cached worlds are shared
    import test_governed_admitted_variant_paper_execution as gpe
    import test_governed_paper_entry_safety as est
    import test_governed_paper_incubation_authority_lineage as ilt
    import test_governed_paper_kill_switch as kst
    import test_governed_paper_protective_ledger as plt
    import test_governed_paper_protective_lineage as lineage_tests
    import test_governed_paper_regime_state as rst
    import test_governed_paper_risk_lineage as rlt
    import test_governed_paper_risk_measurement as rmt
    import test_governed_paper_sizing_chain as sct
    from test_governed_paper_kelly_reading import _production_tables_with_exact_memos  # noqa: F401 - autouse memos
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_governed_admitted_variant_paper_execution as gpe
    from tests.crypto_core.validation import test_governed_paper_entry_safety as est
    from tests.crypto_core.validation import test_governed_paper_incubation_authority_lineage as ilt
    from tests.crypto_core.validation import test_governed_paper_kill_switch as kst
    from tests.crypto_core.validation import test_governed_paper_protective_ledger as plt
    from tests.crypto_core.validation import test_governed_paper_protective_lineage as lineage_tests
    from tests.crypto_core.validation import test_governed_paper_regime_state as rst
    from tests.crypto_core.validation import test_governed_paper_risk_lineage as rlt
    from tests.crypto_core.validation import test_governed_paper_risk_measurement as rmt
    from tests.crypto_core.validation import test_governed_paper_sizing_chain as sct
    from tests.crypto_core.validation.test_governed_paper_kelly_reading import (  # noqa: F401 - autouse memos
        _production_tables_with_exact_memos,
    )

DAY = gpe.DAY
V10 = HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION
V13_SEAL, V14_SEAL = "governed-paper-day-seal.v13", "governed-paper-day-seal.v14"
V14_EVIDENCE = "governed-paper-execution-evidence.v14"
V14_FIELDS = (
    "own_history_coverage_digests",
    "own_history_release_digests",
    "own_history_evidence_digest",
    "own_history_prefix_digest_open",
    "own_history_prefix_digest_close",
    "own_history_pending_submission_count",
)
TEST_TABLE = GovernedPaperOwnHistoryTable("test_only", "TEST_ONLY_SYNTHETIC", (), ())
EMPTY = GOVERNED_PAPER_OWN_HISTORY_EMPTY_CONTEXT
# Accepted main ab98f38e (tree 5a316558), captured on that exact tree before any change of this contract: world G's
# incubation lineage (seal v13) days 0-3 and its lineage evidence v13, in the "empty" and "b1" scenarios of
# ``test_governed_paper_incubation_authority_lineage``. FA-19: every accepted artifact stays byte-identical.
ACCEPTED_MAIN_SEAL_V13_DIGESTS = {
    "empty": (
        "967ba19266a48f82da167c6f5322bd05e4152c85cd639ab6986e3206b78a6f77",
        "4d903b18c0d4415928334c6f2d4e948e1bc7683e50a0d28b6138b43a0fcb87c3",
        "eb97a2121cae91a8945735a9646d7426b09f6cffc6ff3bf47f73aa4389e31ead",
        "2c6cb12922c7fdb54d4cc8d78737173c76f7f8e972138f9ebce815c440f5c1a5",
    ),
    "b1": (
        "967ba19266a48f82da167c6f5322bd05e4152c85cd639ab6986e3206b78a6f77",
        "4d903b18c0d4415928334c6f2d4e948e1bc7683e50a0d28b6138b43a0fcb87c3",
        "eb97a2121cae91a8945735a9646d7426b09f6cffc6ff3bf47f73aa4389e31ead",
        "7128e3405b52fda3c10af463701a8ca267b963449a8394d5c84d9286b2371c4c",
    ),
}
ACCEPTED_MAIN_LINEAGE_EVIDENCE_V13_DIGESTS = {
    "empty": "84e26960f9bfee428e35812ef457718eaa5698c6330c03eb2e4e2c919594365a",
    "b1": "7a308e2038d00f6c2fc0fc003a46d11561a3fa81503ef4dabefbc21a85f0dfe4",
}
ACCEPTED_MAIN_SCHEDULE_V9_DIGESTS = (
    "32f59567aba4a83bc0af0b98bb1506260de11247e67dc63c17bcf9936c32722d",
    "1ec0a567d68e8418cd2d2ff4a4487a6f40869c9c78cd482b62ae4e28c1a04496",
    "5ddcbe58645cc03435d0ecfc98b979231f7520b64f711f744884bbb911da6f6a",
    "b629c3eb81e9f5d6e3d3553a530713d189045a147ce1f11dbcd97f9dea0f43c4",
)


@contextlib.contextmanager
def own_history_table(value: GovernedPaperOwnHistoryTable = TEST_TABLE) -> Iterator[None]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(oh, "_TABLE", value)
        yield


@contextlib.contextmanager
def tables(own: GovernedPaperOwnHistoryTable = TEST_TABLE) -> Iterator[None]:
    with rlt.tables(rmt.TEST_ONLY_TABLE), ilt.incubation_table(), own_history_table(own):  # type: ignore[arg-type]
        yield


def coverage(
    source: GovernedPaperOwnHistorySource, published: int, end_day: int = 30
) -> GovernedPaperOwnHistoryCoverage:
    """A SYNTHETIC qualified-coverage artifact of world G's genesis over ``[G, G + end_day)``."""

    key = ilt.world_key()
    seed = GovernedPaperOwnHistoryCoverage(
        GOVERNED_PAPER_OWN_HISTORY_COVERAGE_SCHEMA,
        key.genesis_digest,
        source,
        "synthetic-source",
        "TEST_ONLY_SYNTHETIC",
        published,
        (GovernedPaperOwnHistoryInterval(key.genesis_start_ns, key.genesis_start_ns + end_day * DAY),),
        "",
    )
    return replace(seed, coverage_digest=governed_paper_own_history_coverage_digest(seed))


@functools.cache
def covered_context() -> GovernedPaperOwnHistoryContext:
    start = ilt.world_key().genesis_start_ns
    return GovernedPaperOwnHistoryContext(
        (
            coverage(GovernedPaperOwnHistorySource.FUNDING_PUBLICATIONS, start),
            coverage(GovernedPaperOwnHistorySource.ORDER_BOOK, start),
        ),
        (),
    )


def own_history_day(days: tuple, context: object, table: GovernedPaperOwnHistoryTable = TEST_TABLE):  # noqa: ANN201
    cycle_inputs, cycle, seal_inputs = rlt.risk_inputs(days, rlt.risk_context(len(days)))
    protection = replace(seal_inputs.protection, kelly=True, incubation=ilt.EMPTY, own_history=context)
    seal_inputs = replace(seal_inputs, protection=protection)
    with tables(table):
        seal = build_governed_paper_day_seal(seal_inputs)
    return gpe.Day(cycle_inputs, cycle, seal_inputs, seal)


@functools.cache
def own_history_days(count: int, scenario: str = "empty") -> tuple:
    """World G's first ``count`` days of the own-history lineage (seal v14). ``empty``: no coverage ever. ``covered``:
    funding and order-book coverage published at G. ``production``: ``covered`` under the PRODUCTION own-history table."""

    if count == 0:
        return ()
    days = own_history_days(count - 1, scenario)
    context = EMPTY if scenario == "empty" else covered_context()
    table = GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE if scenario == "production" else TEST_TABLE
    return (*days, own_history_day(days, context, table))


def verified(item: object, table: GovernedPaperOwnHistoryTable = TEST_TABLE):  # noqa: ANN201
    with own_history_table(table):
        return ilt.verified(item)


def lineage_evidence(days: tuple, table: GovernedPaperOwnHistoryTable = TEST_TABLE) -> tuple:
    with own_history_table(table):
        return ilt.lineage_evidence(days)


def gate(item: object, day: int, context: object, table: GovernedPaperOwnHistoryTable = TEST_TABLE):  # noqa: ANN201
    """Day ``day``'s rule set v13 evaluation of ``item``, rebuilt independently through the public builders."""

    authority, run, _ = est.run_and_evidence(item)
    economics_result = lineage_tests.protected_replay(item)[0]
    with tables(table):
        return build_governed_paper_entry_safety_evidence(
            authority=authority,
            run=run,
            dataset=item.seal_inputs.dataset,  # type: ignore[attr-defined]
            invalidated_from_ns=None,
            protection=est.seal_protection(item),
            portfolio=GovernedPaperEntrySafetyPortfolio(economics_result, item.seal.schedule),  # type: ignore[attr-defined]
            market_data=True,
            kill_switch=True,
            regime=rst.regime_context(day),
            system_safety=True,
            sizing=sct.NO_SOURCE,
            protective_ledger=plt.NO_PROOFS,
            risk=rlt.risk_context(day),
            kelly=True,
            incubation=ilt.EMPTY,
            own_history=context,  # type: ignore[arg-type]
        )


# --- the lineage ------------------------------------------------------------------------------------------------------


def test_the_accepted_v13_lineage_stays_byte_identical() -> None:  # FA-19
    for scenario in ("empty", "b1"):
        days = ilt.incubation_days(4, scenario)
        assert tuple(item.seal.seal_digest for item in days) == ACCEPTED_MAIN_SEAL_V13_DIGESTS[scenario]
        evidence, verification = ilt.lineage_evidence(days)
        assert evidence.evidence_digest == ACCEPTED_MAIN_LINEAGE_EVIDENCE_V13_DIGESTS[scenario] and verification.intact
    assert tuple(item.seal.schedule_digest for item in ilt.incubation_days(4)) == ACCEPTED_MAIN_SCHEDULE_V9_DIGESTS
    assert (
        GOVERNED_PAPER_ENTRY_SAFETY_INCUBATION_RULE_SET_DIGEST
        != GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_DIGEST
    )
    assert (
        GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET["rule_set_id"]
        == GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID
    )
    with pytest.raises(es.GovernedPaperEntrySafetyError, match="own_history_rule_set_needs_the_incubation_rule_set$"):
        governed_paper_entry_safety_rule_set(own_history=True)


def test_world_g_own_history_lineage_seals_v14_binds_the_evidence_and_refuses_every_entry() -> None:
    days, legacy = own_history_days(4), ilt.incubation_days(4)
    for day, (item, old) in enumerate(zip(days, legacy, strict=True)):
        seal = item.seal
        assert (seal.schema_version, seal.status, seal.reason_codes) == (V14_SEAL, gpe.SEALED, ())
        assert seal.entry_safety_rule_set_digest == GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_DIGEST
        assert seal.schedule == replace(old.seal.schedule, schema_version=V10)  # exactly the v9 fields
        assert (seal.own_history_coverage_digests, seal.own_history_release_digests) == ((), ())
        assert seal.sealed_history_digest == old.seal.sealed_history_digest  # the same economics, recorded only
        if day:
            assert seal.own_history_prefix_digest_open == days[day - 1].seal.own_history_prefix_digest_close  # X1
        verification = verified(item)
        assert (verification.intact, verification.reason_codes) == (True, ())
        assert all(not entry.entry_permitted for entry in seal.entry_safety_decisions)
    (entry,) = days[3].seal.entry_safety_decisions
    assert (entry.entry_permitted, entry.first_failure_check_id) == (False, "NT-D01")
    checks = {item.check_id: item for item in entry.checks}
    assert checks["NT-E01"].status is GovernedPaperEntrySafetyStatus.BLOCKED_ON_MISSING_INPUT
    assert "s_stability" in checks["NT-E01"].reason  # no coverage: the signal and so EHS are unproven
    assert checks["NT-X02"].status is GovernedPaperEntrySafetyStatus.BLOCKED_ON_MISSING_INPUT
    payload = governed_paper_day_seal_to_dict(days[1].seal)
    assert set(payload) - set(V14_FIELDS) == set(governed_paper_day_seal_to_dict(legacy[1].seal))
    evidence, verification = lineage_evidence(days)
    assert (evidence.schema_version, evidence.status) == (V14_EVIDENCE, GovernedPaperExecutionStatus.READY)
    assert (verification.intact, verification.reason_codes) == (True, ())


def test_the_public_builders_reconstruct_the_sealed_own_history_evidence() -> None:  # C-7 verifier equivalence
    days = own_history_days(4, "covered")
    item = days[3]
    found = gate(item, 3, covered_context())
    assert found.rule_set_id == GOVERNED_PAPER_ENTRY_SAFETY_OWN_HISTORY_RULE_SET_ID
    assert found.evidence_digest == item.seal.entry_safety_evidence_digest
    own = found.own_history_evidence
    assert own is not None and own.evidence_digest == item.seal.own_history_evidence_digest
    assert governed_paper_own_history_evidence_digest(own) == own.evidence_digest
    for before, sealed in (
        (gpe.instant(3), item.seal.own_history_prefix_digest_open),
        (gpe.instant(4), item.seal.own_history_prefix_digest_close),
    ):
        assert governed_paper_own_history_prefix_digest(own, before_ns=before) == sealed
    assert found.sizing_evidence.schema_version == GOVERNED_PAPER_SIZING_OWN_HISTORY_EVIDENCE_SCHEMA  # type: ignore[union-attr]
    assert found.incubation_evidence.schema_version == GOVERNED_PAPER_INCUBATION_OWN_HISTORY_EVIDENCE_SCHEMA  # type: ignore[union-attr]
    (reading,) = [item for item in own.readings if item.decision_sequence is not None]
    assert governed_paper_own_history_reading_digest(reading) == reading.reading_digest
    assert (reading.sharpe_30d_status, reading.state) == (
        GovernedPaperOwnHistoryStatus.INSUFFICIENT_HISTORY.value,
        GovernedPaperOwnHistoryState.STATE_NOT_ESTABLISHED,  # never a default ACTIVE or WARNING
    )
    assert own.governed_outcome_digest == item.seal.governed_outcome_digest  # the same one engine re-run
    assert verified(item).intact is True
    evidence, verification = lineage_evidence(days)
    assert (evidence.schema_version, verification.intact) == (V14_EVIDENCE, True)


def test_the_production_table_admits_no_coverage_so_coverage_dependent_readings_stay_blocked() -> None:
    covered, production = own_history_days(4, "covered"), own_history_days(4, "production")
    test_reading = gate(covered[3], 3, covered_context()).own_history_evidence.readings  # type: ignore[union-attr]
    production_reading = gate(production[3], 3, covered_context(), GOVERNED_PAPER_OWN_HISTORY_PRODUCTION_TABLE)
    found = production_reading.own_history_evidence  # type: ignore[union-attr]
    assert found.table_id == "production" and found.evidence_digest == production[3].seal.own_history_evidence_digest
    assert {item.stability_status for item in found.readings} == {GovernedPaperOwnHistoryStatus.UNPROVEN.value}
    assert {item.stability_reason for item in found.readings} == {"funding_publication_coverage_unproven"}
    assert {item.stability_reason for item in test_reading} != {"funding_publication_coverage_unproven"}
    assert all(not entry.entry_permitted for entry in production[3].seal.entry_safety_decisions)


def test_a_coverage_artifact_is_append_only_inside_its_day_and_the_lineage_never_switches() -> None:
    days = own_history_days(4, "covered")
    start = ilt.world_key().genesis_start_ns
    backdated = GovernedPaperOwnHistoryContext(
        (*covered_context().coverages, coverage(GovernedPaperOwnHistorySource.ORDER_BOOK, gpe.instant(2) - 1, 31)), ()
    )
    future = GovernedPaperOwnHistoryContext(
        (*covered_context().coverages, coverage(GovernedPaperOwnHistorySource.ORDER_BOOK, gpe.instant(4) + 1, 31)), ()
    )
    rewritten = GovernedPaperOwnHistoryContext((coverage(GovernedPaperOwnHistorySource.ORDER_BOOK, start),), ())
    for item, changes, reason in (
        (days[2], {"own_history": backdated}, "own_history_artifact_backdated_before_the_day"),
        (days[3], {"own_history": future}, "own_history_context_not_canonical"),
        (days[2], {"own_history": rewritten}, "own_history_coverage_rewritten"),
        (days[3], {"own_history": None}, "own_history_lineage_switched"),
        (ilt.incubation_days(2)[1], {"own_history": EMPTY}, "own_history_lineage_switched"),
        (days[0], {"incubation": None}, "own_history_needs_the_incubation_lineage"),
        (days[1], {"own_history": object()}, "protection_inputs_malformed:own_history"),
    ):
        with tables(), gpe.refused(reason):
            build_governed_paper_day_seal(kst.switched(item, **changes))
    with pytest.raises(ValueError, match="legacy_schema_carries_an_extension_field:own_history_coverage_digests$"):
        gpe.reseal_seal(days[1].seal, schema_version=V13_SEAL)


def test_a_seal_never_promotes_a_forged_own_history_fact() -> None:
    item = own_history_days(4, "covered")[3]
    for changes in (
        {"own_history_evidence_digest": "0" * 64},
        {"own_history_prefix_digest_open": "0" * 64},
        {"own_history_prefix_digest_close": "0" * 64},
        {"own_history_pending_submission_count": 1},
        {"own_history_coverage_digests": ()},
        {"schedule": replace(item.seal.schedule, schema_version=V10, incubation_kelly_covered=True)},
    ):
        forged = gpe.reseal_seal(item.seal, **changes)
        verification = verified(replace(item, seal=forged))
        assert verification.intact is False, changes


def test_a_proven_fail_dominates_every_cold_start_exception() -> None:  # FA-18
    item = own_history_days(4, "covered")[3]
    captured: list[object] = []
    original = es.evaluate_governed_paper_entry_safety

    def capture(observation: object):  # noqa: ANN202
        captured.append(observation)
        return original(observation)  # type: ignore[arg-type]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(es, "evaluate_governed_paper_entry_safety", capture)
        gate(item, 3, covered_context())
    observation = captured[-1]
    incubation = observation.incubation  # type: ignore[attr-defined]
    active = replace(incubation.reading, state=GovernedPaperIncubationState.ACTIVE, reading_digest="")
    active = replace(active, reading_digest=governed_paper_incubation_reading_digest(active))
    facts = observation.own_history  # type: ignore[attr-defined]
    reading = replace(
        facts.reading,
        ehs_status=GovernedPaperOwnHistoryStatus.INSUFFICIENT_HISTORY.value,
        fill_10_status=GovernedPaperOwnHistoryStatus.DEFINED.value,
        fill_10_value="2/5",
        fill_10_lt_0_5=True,  # a proven NT-X02 failure
        reading_digest="",
    )
    reading = replace(reading, reading_digest=governed_paper_own_history_reading_digest(reading))
    coverage_ = tuple(
        (name, GovernedPaperIncubationCoverage.COLD_START_EXCEPTED if name == "U1" else value)
        for name, value in facts.coverage
    )
    forged = replace(
        observation,
        incubation=replace(incubation, reading=active),
        own_history=replace(facts, reading=reading, coverage=coverage_),
    )
    decision = evaluate_governed_paper_entry_safety(forged)  # type: ignore[arg-type]
    statuses = {check.check_id: check.status for check in decision.checks}
    assert statuses["NT-E01"] is GovernedPaperEntrySafetyStatus.COLD_START_EXCEPTED
    assert statuses["NT-X02"] is GovernedPaperEntrySafetyStatus.FAIL
    assert decision.entry_permitted is False and not governed_paper_entry_safety_incubation_basis(decision)

    def nt_e02(state: GovernedPaperOwnHistoryState, *, invalidated: bool) -> GovernedPaperEntrySafetyStatus:
        changed = replace(facts.reading, state=state, state_proven=True, reading_digest="")
        changed = replace(changed, reading_digest=governed_paper_own_history_reading_digest(changed))
        variant = replace(observation, lifecycle_invalidated=invalidated, own_history=replace(facts, reading=changed))
        found = evaluate_governed_paper_entry_safety(variant)  # type: ignore[arg-type]
        return next(check.status for check in found.checks if check.check_id == "NT-E02")

    fail = GovernedPaperEntrySafetyStatus.FAIL
    assert nt_e02(GovernedPaperOwnHistoryState.QUARANTINE, invalidated=False) is fail  # RD-6: locked out
    assert nt_e02(GovernedPaperOwnHistoryState.DISABLED, invalidated=False) is fail
    assert nt_e02(GovernedPaperOwnHistoryState.ACTIVE, invalidated=False) is GovernedPaperEntrySafetyStatus.PASS
    assert nt_e02(GovernedPaperOwnHistoryState.ACTIVE, invalidated=True) is fail  # FA-7: EHS never overrides EF-8
