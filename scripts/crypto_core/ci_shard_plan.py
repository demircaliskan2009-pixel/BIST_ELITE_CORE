"""Shared contract of the crypto_core CI pytest shards and the required ``tests`` gate.

The canonical crypto_core suite (``tests/crypto_core``) runs in parallel ``test-shard`` jobs of
``.github/workflows/ci.yml``.  Every shard collects the WHOLE suite and runs only the whole test files that
``assign_files`` gives it (``scripts/crypto_core/ci_shard_evidence.py``).  The required ``tests`` job
(``scripts/crypto_core/ci_attested_gate.py``) recomputes the same plan from the shards' own collections and
accepts only evidence of the current run attempt that covers every collected test exactly once.

This module holds what both sides must agree on: the evidence schema and file names, the exact shard invocation
and environment, the artifact and producer-job names, the accepted outcomes and the deterministic plan.
"""

from __future__ import annotations

from collections.abc import Sequence

SCHEMA = "crypto_core.ci.shard_evidence.v1"
REPORT_FILE = "report.json"
COVERAGE_FILE = "coverage.sqlite"
EVIDENCE_DIR = "ci-shard-evidence"
PLUGIN_MODULE = "scripts.crypto_core.ci_shard_evidence"
SOURCE_DIR = "src/crypto_core"
SUITE_DIR = "tests/crypto_core"
MAX_SHARDS = 16

# The serial gate ran ``python -m pytest -q -W error --cov=src/crypto_core --cov-report=term --cov-fail-under=70
# tests/crypto_core``.  A shard keeps the same test path, verbosity, warning policy and coverage source; it adds
# only the shard plugin, prints no partial coverage table and leaves the 70% floor to the gate, which applies it to
# the exact union of all shards' raw coverage (never to one shard's partial percentage).
SUITE_ARGS = ("-q", "-W", "error", f"--cov={SOURCE_DIR}", "--cov-report=", SUITE_DIR)

# Environment that would change what pytest collects or how coverage is recorded.  A shard records these values
# literally and the gate accepts only this exact snapshot (``None`` means unset).
CANONICAL_ENVIRONMENT = {
    "PYTEST_ADDOPTS": None,
    "PYTEST_PLUGINS": None,
    "PYTEST_DISABLE_PLUGIN_AUTOLOAD": None,
    "PYTHONWARNINGS": "error",
    "COVERAGE_FILE": None,
    "COVERAGE_RCFILE": None,
}

ACCEPTED_OUTCOMES = ("passed", "skipped", "xfailed", "xpassed")

LINT_JOB = "lint"
SHARD_JOB_PREFIX = "pytest shard "


def shard_invocation(index: int, count: int) -> list[str]:
    """The exact pytest arguments of shard ``index`` of ``count`` (``python -m pytest <these>``)."""
    return ["-p", PLUGIN_MODULE, f"--ci-shard={index}/{count}", f"--ci-evidence-dir={EVIDENCE_DIR}", *SUITE_ARGS]


def shard_job_name(index: int, count: int) -> str:
    """The GitHub Actions job name of shard ``index`` (``name: pytest shard ${{ matrix.shard }} of N``)."""
    return f"{SHARD_JOB_PREFIX}{index} of {count}"


def artifact_name(run_id: int, run_attempt: int, index: int, count: int) -> str:
    """The artifact a shard uploads: bound by name to one workflow run and one run attempt."""
    return f"crypto-core-pytest-run-{run_id}-attempt-{run_attempt}-shard-{index}-of-{count}"


# Pytest wall time per test file, in milliseconds: the mean of two accepted ``main`` runs of this workflow's three
# ``test-shard`` jobs (Python 3.11, coverage on), run 49593879631 on f11c5eb (jobs 152718439548, 152718438972 and
# 152718439382) and run 50386757897 on c1763a0 (jobs 155453792656, 155453792890 and 155453792462).  Each timestamped
# ``-q`` progress line's interval since the previous line is split equally over the tests it marks; a shard's first
# interval is counted from the start of its pytest step, less that run's shortest first interval as the bound of its
# collection.  The marks were checked against every shard report's outcomes in selected order.  Each file's sum is
# averaged over the two runs exactly and rounded half to even to whole milliseconds.  Files under one second are not
# listed and weigh ``DEFAULT_MS_PER_TEST`` per collected test, which is also how a new file enters the plan.  A file
# that opened a shard in those runs also carries that shard's cold builds of memoised fixtures shared across files,
# and the files under a shard's first interval share it equally, so they read heavier than when run warm.  Weights
# only place the cuts between shards: whatever they say, every collected file is assigned to exactly one shard.
DEFAULT_MS_PER_TEST = 5
FILE_WEIGHT_MS = {
    "tests/crypto_core/audit/test_paper_sleeve_risk_budget_decision_journal_adapter.py": 1_247,
    "tests/crypto_core/ci/test_ci_attested_gate.py": 6_157,
    "tests/crypto_core/ci/test_ci_shard_evidence.py": 5_094,
    "tests/crypto_core/ci/test_ci_workflow_contract.py": 2_512,
    "tests/crypto_core/service/test_phase10e.py": 15_458,
    "tests/crypto_core/service/test_phase11a.py": 1_174,
    "tests/crypto_core/service/test_phase20a.py": 1_238,
    "tests/crypto_core/service/test_phase20b.py": 1_459,
    "tests/crypto_core/service/test_phase20c.py": 2_133,
    "tests/crypto_core/service/test_phase20d.py": 1_122,
    "tests/crypto_core/service/test_phase20e.py": 1_122,
    "tests/crypto_core/service/test_phase20g.py": 1_052,
    "tests/crypto_core/service/test_phase20i.py": 1_120,
    "tests/crypto_core/service/test_phase20j.py": 1_461,
    "tests/crypto_core/service/test_phase8a.py": 3_044,
    "tests/crypto_core/service/test_phase8b.py": 2_649,
    "tests/crypto_core/service/test_phase8c.py": 1_094,
    "tests/crypto_core/temporal/test_temporal_scheduler.py": 2_490,
    "tests/crypto_core/test_phase11b_ext_regime_propagation.py": 27_180,
    "tests/crypto_core/validation/test_authenticated_pit_ingress.py": 118_101,
    "tests/crypto_core/validation/test_authenticated_pit_ingress_oracle.py": 200_041,
    "tests/crypto_core/validation/test_backtest_admission.py": 2_183,
    "tests/crypto_core/validation/test_deterministic_paper_replay_harness.py": 1_131,
    "tests/crypto_core/validation/test_edge_idea_intake_evidence.py": 72_353,
    "tests/crypto_core/validation/test_edge_kill_quarantine_decision.py": 881_700,
    "tests/crypto_core/validation/test_edge_leakage_bias_evidence.py": 61_107,
    "tests/crypto_core/validation/test_edge_paper_admission_decision.py": 53_275,
    "tests/crypto_core/validation/test_edge_pre_paper_validation_evidence.py": 149_693,
    "tests/crypto_core/validation/test_edge_pre_paper_validation_policy.py": 14_251,
    "tests/crypto_core/validation/test_edge_source_packet_evidence.py": 1_434,
    "tests/crypto_core/validation/test_edge_strategy_spec_admission.py": 4_687,
    "tests/crypto_core/validation/test_edge_trial_count_chain.py": 3_392,
    "tests/crypto_core/validation/test_edge_walk_forward_oos_evidence.py": 353_091,
    "tests/crypto_core/validation/test_governed_admitted_variant_paper_execution.py": 239_932,
    "tests/crypto_core/validation/test_governed_paper_allocation_envelope.py": 233_986,
    "tests/crypto_core/validation/test_governed_paper_entry_safety.py": 374_211,
    "tests/crypto_core/validation/test_governed_paper_execution_authority.py": 399_175,
    "tests/crypto_core/validation/test_governed_paper_incubation_authority.py": 206_493,
    "tests/crypto_core/validation/test_governed_paper_incubation_authority_lineage.py": 65_975,
    "tests/crypto_core/validation/test_governed_paper_kelly_reading.py": 171_070,
    "tests/crypto_core/validation/test_governed_paper_kill_switch.py": 65_404,
    "tests/crypto_core/validation/test_governed_paper_protective_authority.py": 30_563,
    "tests/crypto_core/validation/test_governed_paper_protective_ledger.py": 58_335,
    "tests/crypto_core/validation/test_governed_paper_protective_lineage.py": 70_235,
    "tests/crypto_core/validation/test_governed_paper_regime_state.py": 343_654,
    "tests/crypto_core/validation/test_governed_paper_risk_lineage.py": 49_885,
    "tests/crypto_core/validation/test_governed_paper_risk_measurement.py": 57_101,
    "tests/crypto_core/validation/test_governed_paper_sizing_chain.py": 21_900,
    "tests/crypto_core/validation/test_governed_paper_system_safety.py": 31_971,
    "tests/crypto_core/validation/test_governed_paper_typed_identity.py": 7_585,
    "tests/crypto_core/validation/test_historical_decision_run.py": 23_466,
    "tests/crypto_core/validation/test_historical_execution_economics.py": 140_581,
    "tests/crypto_core/validation/test_historical_execution_economics_policy.py": 56_644,
    "tests/crypto_core/validation/test_historical_execution_protective_lifecycle.py": 134_822,
    "tests/crypto_core/validation/test_historical_execution_stress.py": 46_682,
    "tests/crypto_core/validation/test_historical_ohlc_bar_archive.py": 3_848,
    "tests/crypto_core/validation/test_historical_pit_dataset.py": 3_323,
    "tests/crypto_core/validation/test_historical_walk_forward_metric_policy.py": 9_268,
    "tests/crypto_core/validation/test_historical_walk_forward_metrics.py": 60_553,
    "tests/crypto_core/validation/test_leakage_bias_repaint.py": 1_282,
    "tests/crypto_core/validation/test_machine_time_drand_quicknet_chain_profile.py": 15_287,
    "tests/crypto_core/validation/test_machine_time_drand_quicknet_verifier_profile.py": 38_312,
    "tests/crypto_core/validation/test_machine_time_policy.py": 2_483,
    "tests/crypto_core/validation/test_machine_time_source_registry.py": 4_292,
    "tests/crypto_core/validation/test_machine_time_source_trust_snapshot.py": 5_177,
    "tests/crypto_core/validation/test_mt4_blst_dependency_admission_evidence.py": 3_921,
    "tests/crypto_core/validation/test_mt4_s3c_static_worker_qualification.py": 7_962,
    "tests/crypto_core/validation/test_mt4_s3c_trusted_attestation.py": 3_859,
    "tests/crypto_core/validation/test_paper_admission_ledger_bridge.py": 1_311,
    "tests/crypto_core/validation/test_paper_allocator_intent_draft.py": 1_646,
    "tests/crypto_core/validation/test_paper_deterministic_time_window_adapter.py": 1_432,
    "tests/crypto_core/validation/test_paper_pnl_report.py": 53_674,
    "tests/crypto_core/validation/test_paper_portfolio_allocation_decision.py": 263_605,
    "tests/crypto_core/validation/test_paper_portfolio_governance_decision.py": 16_156,
    "tests/crypto_core/validation/test_paper_portfolio_performance_path_policy.py": 1_830,
    "tests/crypto_core/validation/test_paper_sleeve_admission_review_readiness.py": 1_857,
    "tests/crypto_core/validation/test_paper_sleeve_correlation_evidence.py": 14_325,
    "tests/crypto_core/validation/test_paper_sleeve_daily_valuation_evidence.py": 4_271,
    "tests/crypto_core/validation/test_paper_sleeve_drawdown_evidence.py": 6_170,
    "tests/crypto_core/validation/test_paper_sleeve_equity_basis_policy.py": 1_141,
    "tests/crypto_core/validation/test_paper_sleeve_performance_evidence.py": 3_404,
    "tests/crypto_core/validation/test_paper_sleeve_promotion_demotion_decision.py": 38_849,
    "tests/crypto_core/validation/test_paper_stage4_comparison_evidence_v2.py": 1_338,
    "tests/crypto_core/validation/test_paper_stage4_completion_decision.py": 1_210,
    "tests/crypto_core/validation/test_paper_stage4_completion_decision_v2.py": 1_192,
    "tests/crypto_core/validation/test_paper_vs_backtest_comparator_bridge.py": 1_340,
    "tests/crypto_core/validation/test_paper_vs_backtest_methodology_v2.py": 2_723,
    "tests/crypto_core/validation/test_regime_conditioned_performance_evidence.py": 13_889,
    "tests/crypto_core/validation/test_regime_feature_policy.py": 1_201,
    "tests/crypto_core/validation/test_regime_feature_series_evidence.py": 9_082,
    "tests/crypto_core/validation/test_regime_filter_admission_decision.py": 8_358,
    "tests/crypto_core/validation/test_regime_label_evidence.py": 7_419,
    "tests/crypto_core/validation/test_regime_stability_evidence.py": 5_841,
    "tests/crypto_core/validation/test_replay_evidence_manifest.py": 1_543,
    "tests/crypto_core/validation/test_roughtime_v19_attested_operational_day_digest_binding.py": 62_199,
    "tests/crypto_core/validation/test_roughtime_v19_certificate_verification.py": 6_517,
    "tests/crypto_core/validation/test_roughtime_v19_kernel.py": 1_241,
    "tests/crypto_core/validation/test_roughtime_v19_request_in_signed_response.py": 64_461,
    "tests/crypto_core/validation/test_roughtime_v19_signed_response_verification.py": 6_697,
    "tests/crypto_core/validation/test_secondary_metrics_policy.py": 1_467,
    "tests/crypto_core/validation/test_strategy_executable_binding.py": 3_516,
    "tests/crypto_core/validation/test_strategy_executable_profiles.py": 1_396,
}


def node_file(nodeid: str) -> str:
    """The test file of a pytest node id (``path/to/test_x.py::Class::test[param]`` -> ``path/to/test_x.py``)."""
    return nodeid.split("::", 1)[0]


def files_in_order(nodeids: Sequence[str]) -> list[tuple[str, int]]:
    """``(test file, collected test count)`` in order of each file's first appearance."""
    counts: dict[str, int] = {}
    for nodeid in nodeids:
        path = node_file(nodeid)
        counts[path] = counts.get(path, 0) + 1
    return list(counts.items())


def file_weight(path: str, tests: int) -> int:
    """Measured weight of a test file in milliseconds, or the per-test default for an unlisted file."""
    measured = FILE_WEIGHT_MS.get(path)
    if measured is not None:
        return measured
    return max(1, tests * DEFAULT_MS_PER_TEST)


def assign_files(files: Sequence[tuple[str, int]], count: int) -> dict[str, int]:
    """Assign every test file, whole, to one shard ``1..count``; shards are contiguous runs in collection order.

    A file goes to the shard whose equal share of the total weight contains the midpoint of the file's own weight
    interval.  Midpoints strictly increase along the order, so shard numbers never decrease, and integer
    arithmetic makes the plan identical in every process that sees the same files in the same order.
    """
    if not 1 <= count <= MAX_SHARDS:
        raise ValueError(f"shard count must be within 1..{MAX_SHARDS}, got {count}")
    if not files:
        raise ValueError("cannot plan shards for an empty collection")
    paths = [path for path, _ in files]
    if len(set(paths)) != len(paths):
        raise ValueError("a test file appears twice in the plan input")
    weights = [file_weight(path, tests) for path, tests in files]
    total = sum(weights)
    assignment: dict[str, int] = {}
    start = 0
    for path, weight in zip(paths, weights):
        assignment[path] = min(count, (2 * start + weight) * count // (2 * total) + 1)
        start += weight
    return assignment


def plan_selection(nodeids: Sequence[str], count: int) -> dict[int, list[str]]:
    """Node ids of each shard ``1..count``, in collection order, for one complete collection."""
    assignment = assign_files(files_in_order(nodeids), count)
    selection: dict[int, list[str]] = {index: [] for index in range(1, count + 1)}
    for nodeid in nodeids:
        selection[assignment[node_file(nodeid)]].append(nodeid)
    return selection
