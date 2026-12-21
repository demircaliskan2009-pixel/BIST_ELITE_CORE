"""``.github/workflows/ci.yml`` keeps the required checks, their evidence boundary and CodeQL exactly as intended.

The required contexts are ``tests`` (the attested gate), ``codeql`` (this workflow's CodeQL job) and the
repository's ``CodeQL`` code-scanning check.  A change that weakens one of them, or lets the shard invocation,
artifact names or producer job names drift from ``scripts/crypto_core/ci_shard_plan.py``, fails here, and so does any
change to what the weekly slow suite executes.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from scripts.crypto_core import ci_attested_gate as gate
from scripts.crypto_core import ci_shard_plan as plan

WORKFLOW = Path(__file__).resolve().parents[3] / ".github" / "workflows" / "ci.yml"
MATRIX_SHARD = "${{ matrix.shard }}"
SHARD_COUNT = 9  # the matrix size, job names, invocation, artifact names and the gate's --shards all agree on it
JOB_ENV = {"PYTHONPATH": "${{ github.workspace }}/src", "PYTHONWARNINGS": "error", "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
INSTALL = (
    "set -euo pipefail\n"
    "python -m pip install --upgrade pip\n"
    "if [ -f requirements-dev.txt ]; then\n"
    "  python -m pip install -r requirements-dev.txt\n"
    "elif [ -f requirements.txt ]; then\n"
    "  python -m pip install -r requirements.txt pytest\n"
    "else\n"
    "  python -m pip install pytest\n"
    "fi\n"
    "python -m pip install pytest-cov ruff\n"
)
SETUP_PYTHON = {
    "python-version": "3.11",
    "cache": "pip",
    "cache-dependency-path": "requirements.txt\nrequirements-dev.txt\npyproject.toml\n",
}
EVIDENCE_PATH = "${{ runner.temp }}/ci-shard-evidence"
# The weekly slow suite, pinned whole: every key that could change what it runs, where, with which settings or whether
# it runs at all is part of this structure, so an added, removed or altered key, step or step order fails the contract.
SLOW_SUITE_JOB = {
    "name": "slow-tests",
    "if": "github.event_name == 'schedule'",
    "runs-on": "ubuntu-latest",
    "timeout-minutes": 60,
    "env": JOB_ENV,
    "steps": [
        {"name": "Checkout", "uses": "actions/checkout@v4"},
        {"name": "Setup Python", "uses": "actions/setup-python@v5", "with": SETUP_PYTHON},
        {"name": "Install dependencies", "run": INSTALL},
        # The explicit tests/crypto_core root is load-bearing: without it pytest.ini's `testpaths = tests` collects
        # the legacy suites, whose collection errors abort the scheduled run before any crypto_core test executes.
        {
            "name": "Run full suite including slow tests",
            "run": (
                "set -euo pipefail\n"
                "python -m pytest -q --runslow --cov=src/crypto_core --cov-report=term --cov-fail-under=70"
                " tests/crypto_core\n"
            ),
        },
    ],
}


def load_workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_bytes().decode("utf-8"))


@pytest.fixture(scope="module")
def workflow() -> dict:
    return load_workflow()


def steps_by_name(job: dict) -> dict[str, dict]:
    steps = {step["name"]: step for step in job["steps"]}
    assert len(steps) == len(job["steps"]), "step names must be unique"
    return steps


def assert_standard_setup(job: dict) -> None:
    steps = steps_by_name(job)
    assert steps["Checkout"] == {"name": "Checkout", "uses": "actions/checkout@v4"}
    assert steps["Setup Python"] == {"name": "Setup Python", "uses": "actions/setup-python@v5", "with": SETUP_PYTHON}
    assert steps["Install dependencies"] == {"name": "Install dependencies", "run": INSTALL}
    assert job["env"] == JOB_ENV
    assert job["runs-on"] == "ubuntu-latest"


def assert_scheduled_slow_suite(workflow: dict) -> None:
    # Nothing at workflow level for the job to inherit (no env, defaults or concurrency); PyYAML reads `on` as True.
    assert set(workflow) == {"name", True, "permissions", "jobs"}
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow[True].get("schedule") == [{"cron": "0 2 * * 0"}]
    assert workflow["jobs"]["slow-tests"] == SLOW_SUITE_JOB


def test_triggers_jobs_and_workflow_permissions(workflow: dict):
    triggers = workflow.get("on", workflow.get(True))  # YAML 1.1 reads the bare key `on` as True
    assert triggers == {
        "push": {"branches": ["main"]},
        "pull_request": {"branches": ["main"]},
        "schedule": [{"cron": "0 2 * * 0"}],
    }
    assert workflow["permissions"] == {"contents": "read"}
    assert set(workflow["jobs"]) == {"lint", "test-shard", "tests", "slow-tests", "codeql"}
    for name, job in workflow["jobs"].items():
        assert "continue-on-error" not in job, name
        assert all("continue-on-error" not in step for step in job["steps"]), name


def test_the_required_tests_check_is_an_always_running_attested_gate(workflow: dict):
    tests = workflow["jobs"]["tests"]
    assert tests["name"] == "tests"
    assert tests["needs"] == ["lint", "test-shard"]
    assert tests["if"] == "${{ always() }}", "a skipped required job would report success"
    assert tests["permissions"] == {"actions": "read", "contents": "read"}
    assert_standard_setup(tests)
    steps = steps_by_name(tests)
    assert list(steps) == [
        "Checkout",
        "Setup Python",
        "Install dependencies",
        "Download shard evidence of this run attempt",
        "Verify attested shard evidence and the coverage floor",
    ]
    assert all("if" not in step for step in tests["steps"]), "every gate step runs only after the previous succeeded"
    download = steps["Download shard evidence of this run attempt"]
    assert download["uses"] == "actions/download-artifact@v4"
    assert download["with"] == {
        "pattern": "crypto-core-pytest-run-${{ github.run_id }}-attempt-${{ github.run_attempt }}-shard-*",
        "path": EVIDENCE_PATH,
    }
    verify = steps["Verify attested shard evidence and the coverage floor"]
    assert verify["env"] == {
        gate.NEEDS_ENV: "${{ toJSON(needs) }}",
        gate.RUN_HEAD_ENV: "${{ github.event.pull_request.head.sha || github.sha }}",
        gate.CREDENTIAL_ENV: "${{ github.token }}",
    }
    assert verify["run"] == (
        "set -euo pipefail\npython -m scripts.crypto_core.ci_attested_gate "
        f'--evidence-dir "{EVIDENCE_PATH}" --shards {SHARD_COUNT} --fail-under 70\n'
    )


def test_every_shard_runs_the_canonical_invocation_and_uploads_attempt_bound_evidence(workflow: dict):
    shard = workflow["jobs"]["test-shard"]
    assert shard["name"] == plan.shard_job_name(MATRIX_SHARD, SHARD_COUNT)  # the producer identity the gate attests
    assert shard["strategy"] == {"fail-fast": False, "matrix": {"shard": list(range(1, SHARD_COUNT + 1))}}
    assert shard["timeout-minutes"] == 120
    assert "if" not in shard and "needs" not in shard
    assert_standard_setup(shard)
    steps = steps_by_name(shard)
    assert list(steps) == [
        "Checkout",
        "Setup Python",
        "Install dependencies",
        "Run pytest shard with coverage",
        "Upload shard evidence of this run attempt",
    ]
    invocation = " ".join(plan.shard_invocation(MATRIX_SHARD, SHARD_COUNT))
    assert steps["Run pytest shard with coverage"]["run"] == f"set -euo pipefail\npython -m pytest {invocation}\n"
    upload = steps["Upload shard evidence of this run attempt"]
    assert "if" not in upload, "evidence is uploaded only after the pytest step succeeded"
    assert upload["uses"] == "actions/upload-artifact@v4"
    assert upload["with"] == {
        "name": plan.artifact_name("${{ github.run_id }}", "${{ github.run_attempt }}", MATRIX_SHARD, SHARD_COUNT),
        "path": f"{plan.EVIDENCE_DIR}/",
        "if-no-files-found": "error",
        "retention-days": 30,
    }


def test_lint_keeps_both_ruff_gates_on_the_crypto_core_scope(workflow: dict):
    lint = workflow["jobs"]["lint"]
    assert lint["name"] == plan.LINT_JOB
    assert_standard_setup(lint)
    steps = steps_by_name(lint)
    assert list(steps) == ["Checkout", "Setup Python", "Install dependencies", "Ruff lint", "Ruff format check"]
    scope = "src/crypto_core tests/crypto_core scripts/crypto_core"
    assert steps["Ruff lint"]["run"] == f"ruff check {scope} --output-format=github"
    assert steps["Ruff format check"]["run"] == f"ruff format --check {scope}"


def test_codeql_runs_in_parallel_with_its_configuration_unchanged(workflow: dict):
    codeql = workflow["jobs"]["codeql"]
    assert "needs" not in codeql and "if" not in codeql, "CodeQL needs no pytest output and is never skipped"
    assert codeql["name"] == "codeql"
    assert codeql["runs-on"] == "ubuntu-latest"
    assert codeql["timeout-minutes"] == 30
    assert codeql["permissions"] == {"actions": "read", "contents": "read", "security-events": "write"}
    assert codeql["steps"] == [
        {"name": "Checkout", "uses": "actions/checkout@v4"},
        {
            "name": "Initialize CodeQL",
            "uses": "github/codeql-action/init@v4",
            "with": {"languages": "python", "build-mode": "none", "queries": "security-and-quality"},
        },
        {
            "name": "Perform CodeQL Analysis",
            "uses": "github/codeql-action/analyze@v4",
            "with": {"category": "/language:python"},
        },
    ]


def test_the_weekly_slow_suite_is_unchanged(workflow: dict):
    assert_scheduled_slow_suite(workflow)
    assert_scheduled_slow_suite(yaml.safe_load(yaml.safe_dump(workflow, sort_keys=False)))  # the probes' round trip


NOT_SLOW = "-m 'not slow'"


def command(old: str, new: str):
    return lambda wf, job, step: step.update({"run": step["run"].replace(old, new)})


# Each probe weakens one execution-affecting setting of the weekly suite: its command, its pytest step, its ordered
# steps, its job, or what it inherits from the workflow and its schedule.
WEAKENED_SLOW_SUITES = {
    "original-unscoped-collection": command(" tests/crypto_core\n", "\n"),
    "legacy-collection-root": command(" tests/crypto_core\n", " tests\n"),
    "runslow-removed": command(" --runslow", ""),
    "slow-marker-deselected": command(" -q", f" -q {NOT_SLOW}"),
    "coverage-floor-lowered": command("--cov-fail-under=70", "--cov-fail-under=60"),
    "coverage-source-widened": command("--cov=src/crypto_core", "--cov=src"),
    "coverage-report-dropped": command("--cov-report=term", "--cov-report="),
    "warnings-ignored-in-command": command(" -q", " -q -W ignore"),
    "failure-suppressed": command("tests/crypto_core\n", "tests/crypto_core || true\n"),
    "pytest-step-false-condition": lambda wf, job, step: step.update({"if": "${{ false }}"}),
    "pytest-step-slow-excluding-addopts": lambda wf, job, step: step.update({"env": {"PYTEST_ADDOPTS": NOT_SLOW}}),
    "pytest-step-warnings-ignored": lambda wf, job, step: step.update({"env": {"PYTHONWARNINGS": "ignore"}}),
    "pytest-step-working-directory": lambda wf, job, step: step.update({"working-directory": "src"}),
    "pytest-step-shell": lambda wf, job, step: step.update({"shell": "bash {0}"}),
    "pytest-step-timeout": lambda wf, job, step: step.update({"timeout-minutes": 1}),
    "pytest-step-continue-on-error": lambda wf, job, step: step.update({"continue-on-error": True}),
    "failing-step-before-pytest": lambda wf, job, step: job["steps"].insert(3, {"name": "Fail", "run": "exit 1"}),
    "install-step-removed": lambda wf, job, step: job["steps"].pop(2),
    "setup-steps-reordered": lambda wf, job, step: job["steps"].insert(1, job["steps"].pop(2)),
    "python-version-changed": lambda wf, job, step: job["steps"][1]["with"].update({"python-version": "3.12"}),
    "install-command-altered": lambda wf, job, step: job["steps"][2].update(
        {"run": INSTALL + "python -m pip install pytest-randomly\n"}
    ),
    "checkout-of-another-ref": lambda wf, job, step: job["steps"][0].update({"with": {"ref": "stable"}}),
    "job-condition-never-true": lambda wf, job, step: job.update({"if": "false"}),
    "job-dependency-added": lambda wf, job, step: job.update({"needs": ["lint"]}),
    "job-permissions-broadened": lambda wf, job, step: job.update({"permissions": "write-all"}),
    "job-runner-changed": lambda wf, job, step: job.update({"runs-on": "windows-latest"}),
    "job-timeout-shortened": lambda wf, job, step: job.update({"timeout-minutes": 5}),
    "job-continue-on-error": lambda wf, job, step: job.update({"continue-on-error": True}),
    "job-working-directory-default": lambda wf, job, step: job.update(
        {"defaults": {"run": {"working-directory": "src"}}}
    ),
    "job-shell-default": lambda wf, job, step: job.update({"defaults": {"run": {"shell": "bash {0}"}}}),
    "job-slow-excluding-addopts": lambda wf, job, step: job["env"].update({"PYTEST_ADDOPTS": NOT_SLOW}),
    "job-warnings-ignored": lambda wf, job, step: job["env"].update({"PYTHONWARNINGS": "ignore"}),
    "workflow-slow-excluding-addopts": lambda wf, job, step: wf.update({"env": {"PYTEST_ADDOPTS": NOT_SLOW}}),
    "workflow-working-directory-default": lambda wf, job, step: wf.update(
        {"defaults": {"run": {"working-directory": "src"}}}
    ),
    "workflow-concurrency-cancels": lambda wf, job, step: wf.update(
        {"concurrency": {"group": "ci", "cancel-in-progress": True}}
    ),
    "workflow-permissions-broadened": lambda wf, job, step: wf.update({"permissions": "write-all"}),
    "schedule-trigger-removed": lambda wf, job, step: wf[True].pop("schedule"),
    "schedule-never-fires": lambda wf, job, step: wf[True].update({"schedule": [{"cron": "0 2 31 2 *"}]}),
}


@pytest.mark.parametrize("weaken", WEAKENED_SLOW_SUITES.values(), ids=list(WEAKENED_SLOW_SUITES))
def test_the_weekly_slow_suite_contract_rejects_every_weakened_variant(weaken):
    probe = load_workflow()  # an independent parse of the real workflow per probe
    slow = probe["jobs"]["slow-tests"]
    weaken(probe, slow, slow["steps"][-1])
    weakened = yaml.safe_load(yaml.safe_dump(probe, sort_keys=False))  # read back through the YAML parser
    assert weakened != load_workflow(), "the probe must change the parsed workflow"
    with pytest.raises(AssertionError):
        assert_scheduled_slow_suite(weakened)
