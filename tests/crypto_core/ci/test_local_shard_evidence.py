"""Opt-in local sharded runs: the passive serial trace, the contained orchestrator, the verifier and the wrapper.

The verifier and equivalence controls build synthetic run directories, so each control changes exactly one fact of an
otherwise valid run.  The plugin and orchestrator tests run real pytest processes in a throwaway git project with the
canonical layout and byte copies of the real scripts.  The wrapper tests run ``run_full_tests_logged.ps1`` under
Windows PowerShell against such a project with its own ``.venv``; they need Windows and skip elsewhere.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import shutil
import site
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

import pytest

from scripts.crypto_core import ci_shard_plan as plan
from scripts.crypto_core import local_shard_evidence as local

REPO_ROOT = Path(__file__).resolve().parents[3]
WRAPPER = REPO_ROOT / "scripts" / "crypto_core" / "run_full_tests_logged.ps1"
SCRIPTS = ("ci_shard_plan.py", "ci_shard_evidence.py", "local_shard_evidence.py")
USAGE_ERROR = int(pytest.ExitCode.USAGE_ERROR)
INTERNAL_ERROR = int(pytest.ExitCode.INTERNAL_ERROR)
TREE = "1" * 40
OTHER_TREE = "2" * 40

# --- synthetic runs -----------------------------------------------------------------------------------------------

SYNTHETIC_FILES = {
    "tests/crypto_core/test_a.py": ["test_one", "test_two", "test_three"],
    "tests/crypto_core/test_b.py": ["test_x[0]", "test_x[1]", "test_x[2]"],
    "tests/crypto_core/test_c.py": ["test_skip", "test_xfail", "test_xpass"],
    "tests/crypto_core/test_d.py": ["test_p", "test_q", "test_r"],
}
SYNTHETIC_COLLECTION = [f"{path}::{name}" for path, names in SYNTHETIC_FILES.items() for name in names]
SKIP_NODE = "tests/crypto_core/test_c.py::test_skip"
XFAIL_NODE = "tests/crypto_core/test_c.py::test_xfail"
XPASS_NODE = "tests/crypto_core/test_c.py::test_xpass"
SYNTHETIC_OUTCOMES = {SKIP_NODE: "skipped", XFAIL_NODE: "xfailed", XPASS_NODE: "xpassed"}
PHASES = {
    "passed": [["setup", "passed", False], ["call", "passed", False], ["teardown", "passed", False]],
    "skipped": [["setup", "skipped", False], ["teardown", "passed", False]],
    "xfailed": [["setup", "passed", False], ["call", "skipped", True], ["teardown", "passed", False]],
    "xpassed": [["setup", "passed", False], ["call", "passed", True], ["teardown", "passed", False]],
    "failed": [["setup", "passed", False], ["call", "failed", False], ["teardown", "passed", False]],
}


def result(outcome: str, *, skip_reason: str | None = None, xfail_reason: str | None = None) -> dict:
    if outcome == "skipped" and skip_reason is None:
        skip_reason = "Skipped: synthetic"
    if outcome in ("xfailed", "xpassed") and xfail_reason is None:
        xfail_reason = "synthetic"
    return {
        "outcome": outcome,
        "phases": copy.deepcopy(PHASES[outcome]),
        "skip_reason": skip_reason,
        "xfail_reason": xfail_reason,
        "duration_s": 0.01,
    }


def environment() -> dict[str, str | None]:
    snapshot: dict[str, str | None] = {name: None for name in local.ENVIRONMENT_NAMES}
    snapshot["PYTHONWARNINGS"] = "error"
    return snapshot


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=True, indent=1) + "\n").encode("ascii")


class SyntheticRun:
    """A complete, valid sharded run held in memory; ``write`` lays it out and binds every digest."""

    def __init__(self, base: Path, shards: int = 2, collection: list[str] | None = None, run_id: str = "run_1"):
        self.root = base / "checkout"
        self.run_root = (base / "run").resolve()
        self.shards = shards
        self.run_id = run_id
        self.collection = list(SYNTHETIC_COLLECTION if collection is None else collection)
        now = time.time()
        self.started, self.finished = now - 100.0, now
        self.collect_log = "\n".join(self.collection) + f"\n\n{len(self.collection)} tests collected in 0.12s\n"
        self.traces: dict[int, dict] = {}
        shares = plan.plan_selection(self.collection, shards)
        for index in range(1, shards + 1):
            directory = self.run_root / local.worker_name(index)
            share = shares[index]
            self.traces[index] = {
                "schema": local.TRACE_SCHEMA,
                "mode": "shard",
                "run_id": run_id,
                "shard_index": index,
                "shard_count": shards,
                "report": str(directory / local.REPORT_FILE),
                "root": str(self.root),
                "invocation": local.worker_invocation(index, shards, run_id, directory),
                "interpreter": local.interpreter_identity(),
                "distributions": {"count": 1, "sha256": "0" * 64},
                "environment": environment(),
                "pid": 1000 + index,
                "started_at": self.started + 1.0,
                "finished_at": self.finished - 1.0,
                "tree_start": None,
                "tree_end": None,
                "tree_error": None,
                "collection": list(self.collection),
                "selected": list(share),
                "executed": list(share),
                "results": {nodeid: result(SYNTHETIC_OUTCOMES.get(nodeid, "passed")) for nodeid in share},
                "exitstatus": 0,
                "peak_memory_bytes": None,
            }
        self.receipt = {
            "schema": local.RECEIPT_SCHEMA,
            "run_id": run_id,
            "shards": shards,
            "root": str(self.root),
            "run_root": str(self.run_root),
            "interpreter": local.interpreter_identity(),
            "distributions": {"count": 1, "sha256": "0" * 64},
            "environment": environment(),
            "started_at": self.started,
            "finished_at": self.finished,
            "timeout_seconds": 7200,
            "tree_before": TREE,
            "tree_after": TREE,
            "tree_error": None,
            "outcome": "complete",
            "containment": "synthetic",
            "resources": {},
            "processes": [self._process(0, local.COLLECT_NAME)]
            + [self._process(index, local.worker_name(index)) for index in range(1, shards + 1)],
        }

    def _process(self, index: int, name: str) -> dict:
        directory = self.run_root / name
        invocation = (
            local.collect_invocation(directory)
            if name == local.COLLECT_NAME
            else local.worker_invocation(index, self.shards, self.run_id, directory)
        )
        return {
            "name": name,
            "argv": [sys.executable, "-m", "pytest", *invocation],
            "log": str(directory / local.LOG_FILE),
            "pid": 1000 + index,
            "started_at": self.started + 0.5,
            "ended_at": self.finished - 0.5,
            "returncode": 0,
            "status": "exited",
            "error": None,
            "contained": True,
            "log_sha256": None,
            "report": None if name == local.COLLECT_NAME else str(directory / local.REPORT_FILE),
            "report_sha256": None,
        }

    def process(self, name: str) -> dict:
        return next(entry for entry in self.receipt["processes"] if entry["name"] == name)

    def write(self) -> Path:
        self.run_root.mkdir(parents=True)
        collect = self.run_root / local.COLLECT_NAME
        collect.mkdir()
        (collect / local.LOG_FILE).write_bytes(self.collect_log.encode("ascii"))
        for index, trace in self.traces.items():
            directory = self.run_root / local.worker_name(index)
            directory.mkdir()
            (directory / local.LOG_FILE).write_bytes(f"worker {index} log\n".encode("ascii"))
            (directory / local.REPORT_FILE).write_bytes(dump(trace))
        for entry in self.receipt["processes"]:
            if isinstance(entry, dict) and "log" in entry:
                log = Path(entry["log"])
                if log.is_file() and entry.get("log_sha256", 0) is None:
                    entry["log_sha256"] = sha256(log)
                if entry.get("report") and Path(entry["report"]).is_file() and entry.get("report_sha256", 0) is None:
                    entry["report_sha256"] = sha256(Path(entry["report"]))
        (self.run_root / local.RECEIPT_FILE).write_bytes(dump(self.receipt))
        return self.run_root

    def serial_trace(self, base: Path) -> tuple[Path, dict]:
        report = base / "serial_trace.json"
        trace = {
            **copy.deepcopy(self.traces[1]),
            "mode": "serial",
            "run_id": "serial_1",
            "shard_index": None,
            "shard_count": None,
            "report": str(report),
            "invocation": local.serial_invocation("serial_1", str(report), "C:/cache", "C:/basetemp"),
            "started_at": self.started - 500.0,
            "finished_at": self.started - 10.0,
            "tree_start": TREE,
            "tree_end": TREE,
            "collection": list(self.collection),
            "selected": list(self.collection),
            "executed": list(self.collection),
            "results": {nodeid: result(SYNTHETIC_OUTCOMES.get(nodeid, "passed")) for nodeid in self.collection},
        }
        return report, trace


def current(tree: str = TREE) -> Callable[[Path], tuple[str | None, str | None]]:
    return lambda root: (tree, None)


def verify(run: SyntheticRun, tree: str = TREE) -> dict:
    return local.verify_run(run.write(), current(tree))


def nodes_of(trace: dict, path: str) -> list[str]:
    return [nodeid for nodeid in trace["collection"] if plan.node_file(nodeid) == path]


def without_file(trace: dict, path: str) -> None:
    for key in ("collection", "selected", "executed"):
        trace[key] = [nodeid for nodeid in trace[key] if plan.node_file(nodeid) != path]
    trace["results"] = {nodeid: entry for nodeid, entry in trace["results"].items() if plan.node_file(nodeid) != path}


def move_file_to_worker(run: SyntheticRun, path: str, source: int, target: int) -> None:
    moved = nodes_of(run.traces[source], path)
    for key in ("selected", "executed"):
        run.traces[source][key] = [nodeid for nodeid in run.traces[source][key] if nodeid not in moved]
    for nodeid in moved:
        run.traces[target]["results"][nodeid] = run.traces[source]["results"].pop(nodeid)
    order = run.traces[target]["collection"]
    for key in ("selected", "executed"):
        run.traces[target][key] = sorted(run.traces[target][key] + moved, key=order.index)


def worker_timed_out(run: SyntheticRun) -> None:
    run.receipt["outcome"] = "timed_out"
    run.process("w02").update({"status": "timed_out", "returncode": 1})
    run.traces[2]["executed"] = run.traces[2]["executed"][:1]


def shared_log(run: SyntheticRun) -> None:
    run.process("w02")["log"] = run.process("w01")["log"]


def shared_basetemp(run: SyntheticRun) -> None:
    other = f"--basetemp={run.run_root / 'w01' / 'basetemp'}"
    run.traces[2]["invocation"][-1] = other
    run.process("w02")["argv"][-1] = other


def relaxed_warnings(run: SyntheticRun) -> None:
    for holder in (run.receipt, *run.traces.values()):
        holder["environment"]["PYTHONWARNINGS"] = None


def forged_outcome(run: SyntheticRun) -> None:
    nodeid = run.traces[1]["selected"][0]
    run.traces[1]["results"][nodeid]["phases"] = copy.deepcopy(PHASES["failed"])


def incomplete(run: SyntheticRun) -> None:
    nodeid = run.traces[1]["selected"][0]
    entry = run.traces[1]["results"][nodeid]
    entry["phases"] = entry["phases"][:2]
    entry["outcome"] = "incomplete"


def renamed_node(run: SyntheticRun) -> None:
    collection = run.traces[2]["collection"]
    collection[0] = collection[0] + "_renamed"


# Each control changes one fact of a valid run; the verifier must reject every one of them.
BROKEN_RUNS: dict[str, Callable[[SyntheticRun], None]] = {
    "omission-common-to-all-workers": lambda run: [
        without_file(trace, "tests/crypto_core/test_d.py") for trace in run.traces.values()
    ],
    "duplicate-in-a-collection": lambda run: run.traces[1]["collection"].append(run.traces[1]["collection"][0]),
    "duplicate-execution": lambda run: run.traces[1]["executed"].append(run.traces[1]["executed"][0]),
    "file-in-the-wrong-share": lambda run: move_file_to_worker(run, "tests/crypto_core/test_b.py", 1, 2),
    "executed-out-of-order": lambda run: run.traces[1]["executed"].reverse(),
    "selected-test-never-ran": lambda run: run.traces[2]["executed"].pop(),
    "selected-test-without-result": lambda run: run.traces[2]["results"].pop(run.traces[2]["selected"][-1]),
    "failed-test": lambda run: run.traces[1]["results"].update({run.traces[1]["selected"][0]: result("failed")}),
    "outcome-claim-contradicts-phases": forged_outcome,
    "incomplete-phases": incomplete,
    "result-for-a-test-of-another-share": lambda run: run.traces[1]["results"].update(
        {run.traces[2]["selected"][0]: result("passed")}
    ),
    "worker-collected-another-node": renamed_node,
    "trace-of-another-run": lambda run: run.traces[2].update({"run_id": "run_2"}),
    "trace-of-another-shard-count": lambda run: run.traces[2].update({"shard_count": 3}),
    "trace-of-another-shard": lambda run: run.traces[2].update({"shard_index": 1}),
    "worker-without-fail-fast": lambda run: run.traces[1]["invocation"].remove("-x"),
    "worker-runner-failed": lambda run: run.traces[1].update({"exitstatus": 1}),
    "worker-process-failed": lambda run: run.process("w01").update({"returncode": 1}),
    "worker-exit-missing": lambda run: run.process("w01").update({"returncode": None}),
    "collection-process-failed": lambda run: run.process("collect").update({"returncode": 2}),
    "worker-timed-out": worker_timed_out,
    "run-cancelled": lambda run: run.receipt.update({"outcome": "cancelled"}),
    "worker-in-another-interpreter": lambda run: run.traces[2]["interpreter"].update({"executable": "other"}),
    "worker-with-other-distributions": lambda run: run.traces[2].update({"distributions": {"count": 2}}),
    "worker-in-another-environment": lambda run: run.traces[2]["environment"].update({"PYTHONHASHSEED": "0"}),
    "warnings-not-errors": relaxed_warnings,
    "bytes-changed-during-the-run": lambda run: run.receipt.update({"tree_after": OTHER_TREE}),
    "bytes-not-bound": lambda run: run.receipt.update({"tree_before": None, "tree_error": "git is missing"}),
    "trace-outside-the-run-window": lambda run: run.traces[1].update({"started_at": run.started - 100.0}),
    "workers-share-a-log": shared_log,
    "workers-share-a-basetemp": shared_basetemp,
    "process-listed-twice": lambda run: run.receipt["processes"].append(copy.deepcopy(run.process("w02"))),
    "worker-process-missing": lambda run: run.receipt["processes"].pop(),
    "receipt-of-another-directory": lambda run: run.receipt.update({"run_root": str(run.run_root.parent)}),
    "receipt-of-another-schema": lambda run: run.receipt.update({"schema": "crypto_core.local.sharded_run.v0"}),
    "receipt-with-an-extra-field": lambda run: run.receipt.update({"verdict": "PASS"}),
    "receipt-with-a-wrong-type": lambda run: run.receipt.update({"shards": "2"}),
    "trace-missing-a-field": lambda run: run.traces[1].pop("executed"),
    "trace-with-a-boolean-exit": lambda run: run.traces[1].update({"exitstatus": False}),
    "node-id-that-is-not-a-string": lambda run: run.traces[2]["collection"].insert(0, 7),
    "interpreter-without-executable": lambda run: run.receipt["interpreter"].pop("executable"),
    "collection-count-mismatch": lambda run: setattr(
        run, "collect_log", run.collect_log.replace("12 tests collected", "13 tests collected")
    ),
    "collection-without-summary": lambda run: setattr(run, "collect_log", "\n".join(run.collection) + "\n"),
    "collection-with-an-error": lambda run: setattr(
        run, "collect_log", run.collect_log.replace("12 tests collected in 0.12s", "12 tests collected, 1 error")
    ),
}


@pytest.mark.parametrize("breakage", BROKEN_RUNS.values(), ids=list(BROKEN_RUNS))
def test_the_verifier_rejects_every_broken_run(tmp_path: Path, breakage):
    run = SyntheticRun(tmp_path)
    breakage(run)
    verdict = verify(run)
    assert verdict["decision"] == "FAIL"
    assert verdict["violations"]


def rewrite(path: Path, change: Callable[[bytes], bytes]) -> None:
    path.write_bytes(change(path.read_bytes()))


# Each tampers with a file after the run wrote it, as a forged or stale input would.
TAMPERED_FILES: dict[str, Callable[[Path], None]] = {
    "trace-edited-after-the-run": lambda root: rewrite(root / "w01" / "report.json", lambda data: data + b" "),
    "log-replaced": lambda root: rewrite(root / "w02" / "pytest.log", lambda data: b"forged\n"),
    "collection-log-replaced": lambda root: rewrite(root / "collect" / "pytest.log", lambda data: data + b"\n"),
    "trace-missing": lambda root: (root / "w02" / "report.json").unlink(),
    "trace-not-json": lambda root: (root / "w02" / "report.json").write_bytes(b"{not json"),
    "trace-with-a-duplicate-key": lambda root: rewrite(
        root / "w01" / "report.json", lambda data: data.replace(b'"exitstatus": 0', b'"exitstatus": 1, "exitstatus": 0')
    ),
    "trace-with-nan": lambda root: rewrite(
        root / "w01" / "report.json", lambda data: data.replace(b'"duration_s": 0.01', b'"duration_s": NaN', 1)
    ),
    "trace-not-ascii": lambda root: rewrite(root / "w01" / "report.json", lambda data: data + "\u00e9".encode()),
    "receipt-missing": lambda root: (root / "receipt.json").unlink(),
    "receipt-not-an-object": lambda root: (root / "receipt.json").write_bytes(b"[]\n"),
    "collection-log-missing": lambda root: (root / "collect" / "pytest.log").unlink(),
}


@pytest.mark.parametrize("tamper", TAMPERED_FILES.values(), ids=list(TAMPERED_FILES))
def test_the_verifier_rejects_forged_missing_and_malformed_evidence(tmp_path: Path, tamper):
    run_root = SyntheticRun(tmp_path).write()
    tamper(run_root)
    verdict = local.verify_run(run_root, current())
    assert verdict["decision"] == "FAIL"


def test_a_complete_run_passes_and_reports_its_shape(tmp_path: Path):
    verdict = verify(SyntheticRun(tmp_path))
    assert verdict["violations"] == []
    assert verdict["decision"] == "PASS"
    summary = verdict["summary"]
    assert summary["collected"] == 12 and summary["files"] == 4 and summary["shards"] == 2
    assert summary["selected_per_worker"] == [6, 6]
    assert summary["outcomes"] == {"passed": 9, "skipped": 1, "xfailed": 1, "xpassed": 1}
    assert summary["inner_order_variance"] == []
    assert summary["timing"]["slowest_worker"] in ("w01", "w02")


def test_a_stale_run_fails_once_the_working_state_moved_on(tmp_path: Path):
    verdict = verify(SyntheticRun(tmp_path), tree=OTHER_TREE)
    assert verdict["decision"] == "FAIL"
    assert any("stale" in problem for problem in verdict["sections"]["bytes"])


def test_an_empty_share_fails(tmp_path: Path):
    files = ["tests/crypto_core/test_big.py::test_" + str(index) for index in range(40)]
    run = SyntheticRun(tmp_path, shards=3, collection=[*files, "tests/crypto_core/test_small.py::test_only"])
    assert any(not trace["selected"] for trace in run.traces.values()), "the fixture plan must leave a share empty"
    verdict = verify(run)
    assert verdict["decision"] == "FAIL"
    assert any("empty" in problem for problem in verdict["sections"]["suite"])


def test_inner_file_order_may_differ_between_workers_but_is_reported(tmp_path: Path):
    run = SyntheticRun(tmp_path)
    trace = run.traces[1]
    reordered = list(reversed(nodes_of(trace, "tests/crypto_core/test_b.py")))
    rest = [nodeid for nodeid in trace["collection"] if nodeid not in reordered]
    position = trace["collection"].index(nodes_of(trace, "tests/crypto_core/test_b.py")[0])
    trace["collection"] = rest[:position] + reordered + rest[position:]
    share = [nodeid for nodeid in trace["collection"] if nodeid in trace["results"]]
    trace["selected"], trace["executed"] = list(share), list(share)
    verdict = verify(run)
    assert verdict["decision"] == "PASS", verdict["violations"]
    assert verdict["summary"]["inner_order_variance"] == ["tests/crypto_core/test_b.py"]


def test_a_file_whose_tests_are_not_one_block_is_not_variance(tmp_path: Path):
    run = SyntheticRun(tmp_path)
    collection = run.traces[2]["collection"]
    first_b = collection.index("tests/crypto_core/test_b.py::test_x[0]")
    collection.insert(len(collection), collection.pop(first_b))  # test_b now appears twice in the file order
    verdict = verify(run)
    assert verdict["decision"] == "FAIL"


# --- serial / sharded equivalence ---------------------------------------------------------------------------------


def compare(tmp_path: Path, run: SyntheticRun, change: Callable[[dict], None] | None = None) -> dict:
    report, trace = run.serial_trace(tmp_path)
    if change is not None:
        change(trace)
    report.write_bytes(dump(trace))
    return local.compare_serial(report, run.write(), current())


def test_a_serial_trace_and_a_sharded_run_of_the_same_bytes_are_equivalent(tmp_path: Path):
    equivalence = compare(tmp_path, SyntheticRun(tmp_path))
    assert equivalence["violations"] == []
    assert equivalence["decision"] == "EQUIVALENT"
    assert equivalence["summary"]["nodes_compared"] == 12


def set_result(run: SyntheticRun, nodeid: str, entry: dict) -> None:
    for trace in run.traces.values():
        if nodeid in trace["results"]:
            trace["results"][nodeid] = entry


@pytest.mark.parametrize(
    ("nodeid", "sharded", "fields"),
    [
        (
            "tests/crypto_core/test_a.py::test_one",
            result("skipped", skip_reason="Skipped: order effect"),
            ["outcome", "skip_reason"],
        ),
        (SKIP_NODE, result("skipped", skip_reason="Skipped: another reason"), ["skip_reason"]),
        (XFAIL_NODE, result("xpassed"), ["outcome"]),
        (XPASS_NODE, result("xpassed", xfail_reason="another reason"), ["xfail_reason"]),
    ],
    ids=["pass-became-skip", "skip-reason-changed", "xfail-became-xpass", "xfail-reason-changed"],
)
def test_any_node_level_difference_is_not_equivalent(tmp_path: Path, nodeid: str, sharded: dict, fields: list[str]):
    run = SyntheticRun(tmp_path)
    set_result(run, nodeid, sharded)
    equivalence = compare(tmp_path, run)
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert [(d["nodeid"], d["field"]) for d in equivalence["differences"]] == [(nodeid, field) for field in fields]


def quoting(path: str) -> str:
    """A skip reason quoting a file under ``path`` the way an OSError message does (``repr`` of the path)."""
    return f"Skipped: symbolic links are not available here: {path + '/link.py'!r}"


def test_reasons_differing_only_by_each_runs_own_basetemp_are_equivalent(tmp_path: Path):
    run = SyntheticRun(tmp_path)
    worker = next(index for index, trace in run.traces.items() if SKIP_NODE in trace["results"])
    own = str(run.run_root / local.worker_name(worker) / "basetemp")
    set_result(run, SKIP_NODE, result("skipped", skip_reason=quoting(own)))
    equivalence = compare(
        tmp_path,
        run,
        lambda trace: trace["results"].update({SKIP_NODE: result("skipped", skip_reason=quoting("C:/basetemp"))}),
    )
    assert equivalence["violations"] == []
    assert equivalence["decision"] == "EQUIVALENT"
    assert equivalence["summary"]["reasons_equal_up_to_own_basetemp"] == 1


def test_a_reason_quoting_another_runs_basetemp_still_differs(tmp_path: Path):
    run = SyntheticRun(tmp_path)
    set_result(run, SKIP_NODE, result("skipped", skip_reason=quoting("C:/basetemp")))  # the serial run's path
    equivalence = compare(
        tmp_path,
        run,
        lambda trace: trace["results"].update({SKIP_NODE: result("skipped", skip_reason=quoting("C:/basetemp"))}),
    )
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert [(d["nodeid"], d["field"]) for d in equivalence["differences"]] == [(SKIP_NODE, "skip_reason")]


def test_basetemp_forms_cover_the_given_resolved_and_repr_spellings(tmp_path: Path):
    given = str(tmp_path / "bt")
    forms = local.basetemp_forms(["-x", f"--basetemp={given}"])
    assert given in forms and os.path.realpath(given) in forms
    assert given.replace("\\", "\\\\") in forms
    assert forms == sorted(forms, key=len, reverse=True)
    assert local.neutral(f"under {given!r}", forms) == f"under {'<basetemp>'!r}"
    assert local.neutral(None, forms) is None
    assert local.basetemp_forms(["-x"]) == []


def test_an_omission_the_sharded_run_cannot_see_is_caught_against_the_serial_trace(tmp_path: Path):
    report, trace = SyntheticRun(tmp_path / "full").serial_trace(tmp_path)
    reduced = [nodeid for nodeid in SYNTHETIC_COLLECTION if plan.node_file(nodeid) != "tests/crypto_core/test_d.py"]
    run = SyntheticRun(tmp_path, collection=reduced)
    assert verify(run)["decision"] == "PASS"  # self-consistent: its own collection omits test_d as well
    trace["root"] = str(run.root)
    report.write_bytes(dump(trace))
    equivalence = local.compare_serial(report, run.run_root, current())
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert any(problem.startswith("serial collection") for problem in equivalence["violations"])


SERIAL_BREAKAGES: dict[str, Callable[[dict], None]] = {
    "serial-of-other-bytes": lambda trace: trace.update({"tree_start": OTHER_TREE, "tree_end": OTHER_TREE}),
    "serial-bytes-changed-during-the-run": lambda trace: trace.update({"tree_end": OTHER_TREE}),
    "serial-bytes-not-bound": lambda trace: trace.update({"tree_start": None, "tree_error": "git is missing"}),
    "serial-deselected-a-test": lambda trace: trace["selected"].pop(),
    "serial-skipped-executing-a-test": lambda trace: trace["executed"].pop(),
    "serial-without-fail-fast": lambda trace: trace["invocation"].remove("-x"),
    "serial-failed": lambda trace: trace.update({"exitstatus": 1}),
    "serial-test-failed": lambda trace: trace["results"].update({SKIP_NODE: result("failed")}),
    "serial-in-another-interpreter": lambda trace: trace["interpreter"].update({"version": "other"}),
    "serial-in-another-environment": lambda trace: trace["environment"].update({"PYTHONWARNINGS": "default"}),
    "serial-of-another-checkout": lambda trace: trace.update({"root": "C:/elsewhere"}),
    "serial-trace-is-a-shard": lambda trace: trace.update({"mode": "shard", "shard_index": 1, "shard_count": 2}),
}


@pytest.mark.parametrize("breakage", SERIAL_BREAKAGES.values(), ids=list(SERIAL_BREAKAGES))
def test_an_unusable_serial_trace_is_not_equivalent(tmp_path: Path, breakage):
    equivalence = compare(tmp_path, SyntheticRun(tmp_path), breakage)
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert equivalence["violations"]


def test_a_failing_sharded_run_is_never_equivalent(tmp_path: Path):
    run = SyntheticRun(tmp_path)
    run.receipt["outcome"] = "cancelled"
    equivalence = compare(tmp_path, run)
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert equivalence["sections"]["sharded_run"]


# --- real processes in a throwaway project ------------------------------------------------------------------------

PROJECT_FILES = {
    "pytest.ini": "[pytest]\npythonpath = src .\ntestpaths = tests\naddopts = -q\n",
    ".gitignore": "__pycache__/\n.venv/\n.coverage*\n",
    "tests/crypto_core/test_a_first.py": "def test_one():\n    pass\n\n\ndef test_two():\n    pass\n\n\ndef test_three():\n    pass\n",
    # Parametrized in hash order, like a real suite file: the node order inside the file depends on PYTHONHASHSEED.
    "tests/crypto_core/test_b_hash_ordered.py": (
        "import pytest\n\nSTATES = frozenset({'filled', 'cancelled', 'rejected', 'expired', 'replaced'})\n\n\n"
        "@pytest.mark.parametrize('state', list(STATES))\ndef test_state(state):\n    assert state in STATES\n"
    ),
    "tests/crypto_core/test_c_outcomes.py": (
        "import os\n\nimport pytest\n\n\n"
        "def test_passes():\n    pass\n\n\n"
        "@pytest.mark.skip(reason='fixture skip')\ndef test_skipped():\n    raise AssertionError\n\n\n"
        "@pytest.mark.xfail(reason='fixture xfail', strict=False)\ndef test_xfailed():\n    raise AssertionError\n\n\n"
        "@pytest.mark.xfail(reason='fixture xpass', strict=False)\ndef test_xpassed():\n    pass\n\n\n"
        "def test_toggle():\n    assert os.environ.get('LOCAL_FIXTURE_FAIL') != '1', 'fixture: failure requested'\n"
    ),
    "tests/crypto_core/test_d_last.py": (
        "import os\n\n\ndef test_last():\n    pass\n\n\n"
        "def test_collide():\n    target = os.environ.get('LOCAL_FIXTURE_COLLIDE')\n    if target:\n"
        "        with open(target, 'x'):\n            pass\n"
    ),
}
PROJECT_OUTCOMES = {
    "tests/crypto_core/test_a_first.py": {"test_one": "passed", "test_two": "passed", "test_three": "passed"},
    "tests/crypto_core/test_c_outcomes.py": {
        "test_passes": "passed",
        "test_skipped": "skipped",
        "test_xfailed": "xfailed",
        "test_xpassed": "xpassed",
        "test_toggle": "passed",
    },
    "tests/crypto_core/test_d_last.py": {"test_last": "passed", "test_collide": "passed"},
}
PROJECT_TESTS = 15


def git(root: Path, *args: str) -> str:
    executable = shutil.which("git")
    assert executable is not None, "git is required by the local shard tests"
    completed = subprocess.run(  # noqa: S603 - fixed git argv in a throwaway test project, no shell
        [executable, *args], cwd=root, capture_output=True, encoding="utf-8", errors="replace", check=False
    )
    assert completed.returncode == 0, completed.stderr
    return completed.stdout.strip()


def make_project(root: Path) -> Path:
    for relative, text in PROJECT_FILES.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))
    (root / "scripts" / "crypto_core").mkdir(parents=True)
    for name in SCRIPTS:
        shutil.copyfile(REPO_ROOT / "scripts" / "crypto_core" / name, root / "scripts" / "crypto_core" / name)
    git(root, "init", "-q")
    git(root, "config", "core.autocrlf", "false")
    git(root, "add", "-A")
    git(root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-q", "-m", "x")
    return root.resolve()


def child_environment(**overrides: str | None) -> dict[str, str]:
    """This process's environment without pytest, coverage or import-path settings, with warnings as errors."""
    dropped = ("PYTEST_", "COVERAGE_", "COV_CORE_", "LOCAL_FIXTURE_")
    env = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(dropped) and name not in ("PYTHONPATH", "PYTHONHASHSEED")
    }
    env["PYTHONWARNINGS"] = "error"
    for name, value in overrides.items():
        if value is None:
            env.pop(name, None)
        else:
            env[name] = value
    return env


@pytest.fixture
def local_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """The orchestrator reads its own environment: make it the canonical local one for the test."""
    for name in list(os.environ):
        if name.startswith(("PYTEST_", "COVERAGE_", "COV_CORE_", "LOCAL_FIXTURE_")) or name in (
            "PYTHONPATH",
            "PYTHONHASHSEED",
        ):
            monkeypatch.delenv(name)
    monkeypatch.setenv("PYTHONWARNINGS", "error")
    monkeypatch.setattr(local, "MIN_FREE_DISK_BYTES", 0)
    monkeypatch.setattr(local, "BASE_FREE_MEMORY_BYTES", 0)
    monkeypatch.setattr(local, "FREE_MEMORY_BYTES_PER_WORKER", 0)


def run_pytest(root: Path, args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - this interpreter running pytest in a throwaway project, no shell
        [sys.executable, "-m", "pytest", *args],
        cwd=root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
        check=False,
    )


def read_json(path: Path) -> dict:
    return json.loads(path.read_bytes().decode("ascii"))


def expected_outcome(nodeid: str) -> str:
    path, name = nodeid.split("::", 1)
    if path == "tests/crypto_core/test_b_hash_ordered.py":
        return "passed"
    return PROJECT_OUTCOMES[path][name]


def serial_run(root: Path, out: Path, env: dict[str, str], name: str = "serial") -> tuple[Path, int]:
    report = out / f"{name}_trace.json"
    args = local.serial_invocation(name, str(report), str(out / f"{name}_cache"), str(out / f"{name}_basetemp"))
    completed = run_pytest(root, args, env)
    return report, completed.returncode


def summary_line(output: str) -> str:
    """pytest's final counts without the duration."""
    last = [line for line in output.splitlines() if line.strip()][-1]
    return re.sub(r" in \d+(\.\d+)?s.*$", "", last)


def progress(output: str) -> str:
    return "".join(line.split(" ")[0] for line in output.splitlines() if re.fullmatch(r"[.sxXFE]+ +\[ *\d+%\]", line))


@pytest.mark.parametrize("fail", [False, True], ids=["passing", "failing"])
def test_the_serial_observer_changes_no_outcome_and_traces_every_test(tmp_path: Path, fail: bool):
    root = make_project(tmp_path / "project")
    out = tmp_path / "out"
    out.mkdir()
    env = child_environment(PYTHONHASHSEED="0", LOCAL_FIXTURE_FAIL="1" if fail else None)
    plain = run_pytest(
        root, [*local.SUITE_ARGS, "-o", f"cache_dir={out / 'plain_cache'}", f"--basetemp={out / 'plain_bt'}"], env
    )
    report, code = serial_run(root, out, env)
    assert code == plain.returncode == (1 if fail else 0)
    trace = read_json(report)
    assert trace["mode"] == "serial" and trace["exitstatus"] == code
    assert trace["selected"] == trace["collection"] and len(trace["collection"]) == PROJECT_TESTS
    tree = local.working_tree_id(root, tmp_path)
    assert trace["tree_start"] == trace["tree_end"] == tree
    assert trace["invocation"] == local.serial_invocation(
        "serial", str(report), str(out / "serial_cache"), str(out / "serial_basetemp")
    )
    if fail:
        # -x stops at the first failure exactly as without the observer
        failing = "tests/crypto_core/test_c_outcomes.py::test_toggle"
        assert trace["executed"][-1] == failing
        assert trace["results"][failing]["outcome"] == "failed"
        assert len(trace["executed"]) < PROJECT_TESTS
    else:
        assert trace["executed"] == trace["collection"]
        assert {nodeid: entry["outcome"] for nodeid, entry in trace["results"].items()} == {
            nodeid: expected_outcome(nodeid) for nodeid in trace["collection"]
        }
        skip = trace["results"]["tests/crypto_core/test_c_outcomes.py::test_skipped"]
        assert skip["skip_reason"] == "Skipped: fixture skip"
        assert trace["results"]["tests/crypto_core/test_c_outcomes.py::test_xfailed"]["xfail_reason"] == "fixture xfail"
        assert trace["results"]["tests/crypto_core/test_c_outcomes.py::test_xpassed"]["xfail_reason"] == "fixture xpass"


def test_the_serial_observer_output_matches_the_plain_run(tmp_path: Path):
    root = make_project(tmp_path / "project")
    out = tmp_path / "out"
    out.mkdir()
    env = child_environment(PYTHONHASHSEED="0")
    plain = run_pytest(
        root, [*local.SUITE_ARGS, "-o", f"cache_dir={out / 'plain_cache'}", f"--basetemp={out / 'plain_bt'}"], env
    )
    report = out / "trace.json"
    observed = run_pytest(
        root, local.serial_invocation("serial", str(report), str(out / "cache"), str(out / "bt")), env
    )
    assert observed.returncode == plain.returncode == 0
    assert progress(observed.stdout) == progress(plain.stdout) != ""
    assert summary_line(observed.stdout) == summary_line(plain.stdout)


def test_a_trace_that_cannot_be_written_never_changes_the_serial_exit_but_fails_a_shard(tmp_path: Path):
    root = make_project(tmp_path / "project")
    out = tmp_path / "out"
    out.mkdir()
    serial_report = out / "serial.json"
    env = child_environment(LOCAL_FIXTURE_COLLIDE=str(serial_report))
    serial = run_pytest(
        root, local.serial_invocation("serial", str(serial_report), str(out / "c1"), str(out / "b1")), env
    )
    assert serial.returncode == 0
    assert "crypto_core local trace NOT written" in serial.stdout
    shard_dir = out / "w02"
    shard_dir.mkdir()
    env = child_environment(LOCAL_FIXTURE_COLLIDE=str(shard_dir / local.REPORT_FILE))
    shard = run_pytest(root, local.worker_invocation(2, 2, "run_1", shard_dir), env)
    assert shard.returncode == INTERNAL_ERROR, shard.stdout


@pytest.mark.parametrize(
    "options",
    [
        ["--local-observe", "--local-shard=1/2"],
        [],
        ["--local-shard=0/2"],
        ["--local-shard=3/2"],
        ["--local-shard=1/1"],
        ["--local-shard=1/9"],
        ["--local-shard=1/2", "--local-run-id=run-1"],
        ["--local-shard=1/2", "--local-report=relative.json"],
        ["--local-shard=1/2", "--local-report=EXISTING"],
        ["--local-shard=1/2", "--local-report=NODIR"],
    ],
    ids=[
        "both-modes",
        "no-mode",
        "shard-zero",
        "shard-beyond-count",
        "one-shard",
        "too-many-shards",
        "malformed-run-id",
        "relative-report",
        "existing-report",
        "report-directory-missing",
    ],
)
def test_the_plugin_refuses_ambiguous_or_unsafe_options(tmp_path: Path, options: list[str]):
    root = make_project(tmp_path / "project")
    existing = tmp_path / "existing.json"
    existing.write_bytes(b"{}")
    paths = {"EXISTING": str(existing), "NODIR": str(tmp_path / "missing" / "report.json")}
    resolved = []
    for option in options:
        name, _, value = option.partition("=")
        resolved.append(f"{name}={paths.get(value, value)}" if value else option)
    defaults = {"--local-run-id": "--local-run-id=run_1", "--local-report": f"--local-report={tmp_path / 'r.json'}"}
    for name, default in defaults.items():
        if not any(option.startswith(name + "=") for option in resolved):
            resolved.append(default)
    completed = run_pytest(root, ["-p", local.PLUGIN_MODULE, *resolved, *local.SUITE_ARGS], child_environment())
    assert completed.returncode == USAGE_ERROR, completed.stdout + completed.stderr
    assert not (tmp_path / "r.json").exists()


def test_a_sharded_run_of_a_project_passes_and_equals_its_serial_run(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    out = tmp_path / "out"
    out.mkdir()
    report, code = serial_run(root, out, child_environment())
    assert code == 0
    run_root = out / "sharded"
    lines: list[str] = []

    class Sink:
        def write(self, text: str) -> None:
            lines.append(text)

    assert local.run_sharded(root, 2, run_root, "run_1", 10, Sink()) == 0, "".join(lines)
    printed = "".join(lines)
    assert "SHARD_01_PROCESS_EXIT=0 SHARD_01_RUNNER_EXIT=0" in printed
    assert "SHARD_02_PROCESS_EXIT=0 SHARD_02_RUNNER_EXIT=0" in printed
    assert "COLLECT_PROCESS_EXIT=0" in printed and "ORCHESTRATION=COMPLETE" in printed
    receipt = read_json(run_root / local.RECEIPT_FILE)
    assert receipt["containment"] == ("windows-job-object" if os.name == "nt" else "posix-session")
    assert [entry["status"] for entry in receipt["processes"]] == ["exited"] * 3
    assert all(entry["contained"] for entry in receipt["processes"])
    verdict = local.verify_run(run_root)
    assert verdict["decision"] == "PASS", verdict["violations"]
    assert verdict["summary"]["collected"] == PROJECT_TESTS
    lines = [line for line in (run_root / "w01" / local.LOG_FILE).read_bytes().decode("ascii").splitlines() if line]
    assert lines[-1].startswith("crypto_core local shard 1/2: ")  # the trailer is a line of its own
    assert re.fullmatch(r"[.sxXFE]+ +\[ *\d+%\]", lines[-2])
    equivalence = local.compare_serial(report, run_root)
    assert equivalence["decision"] == "EQUIVALENT", equivalence["violations"]
    # the evidence is fresh only while the tested bytes are current
    (root / "tests" / "crypto_core" / "test_a_first.py").write_bytes(b"def test_one():\n    pass\n")
    assert local.verify_run(run_root)["decision"] == "FAIL"


def test_a_failing_shard_fails_the_run_and_its_verification(tmp_path: Path, local_environment, monkeypatch):
    root = make_project(tmp_path / "project")
    monkeypatch.setenv("LOCAL_FIXTURE_FAIL", "1")
    run_root = tmp_path / "sharded"
    lines: list[str] = []

    class Sink:
        def write(self, text: str) -> None:
            lines.append(text)

    assert local.run_sharded(root, 2, run_root, "run_1", 10, Sink()) == 1
    assert "SHARD_02_PROCESS_EXIT=1 SHARD_02_RUNNER_EXIT=1" in "".join(lines)
    verdict = local.verify_run(run_root)
    assert verdict["decision"] == "FAIL"
    assert any("w02" in problem for problem in verdict["violations"])


def test_the_command_line_verifies_a_run_and_writes_its_verdict(tmp_path: Path, local_environment, capsys):
    root = make_project(tmp_path / "project")
    run_root = tmp_path / "sharded"

    class Sink:
        def write(self, text: str) -> None:
            pass

    assert local.run_sharded(root, 2, run_root, "run_1", 10, Sink()) == 0
    verdict_file = tmp_path / "verdict.json"
    assert local.main(["verify", "--run-root", str(run_root), "--out", str(verdict_file)]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "LOCAL_SHARDED_VERIFY=PASS"
    assert read_json(verdict_file)["decision"] == "PASS"
    with pytest.raises(SystemExit):
        local.main(["verify", "--run-root", str(run_root), "--out", str(verdict_file)])  # never overwritten


@pytest.mark.parametrize(
    "case",
    [
        "one-shard",
        "too-many-shards",
        "beyond-processors",
        "warnings-not-errors",
        "injected-addopts",
        "existing-root",
        "missing-parent",
        "low-disk",
        "low-memory",
    ],
)
def test_the_orchestrator_refuses_to_start_an_unsafe_run(tmp_path: Path, local_environment, monkeypatch, case: str):
    root = make_project(tmp_path / "project")
    run_root = tmp_path / "sharded"
    shards = {"one-shard": 1, "too-many-shards": 9}.get(case, 2)
    if case == "beyond-processors":
        monkeypatch.setattr(local.os, "cpu_count", lambda: 1)
    elif case == "warnings-not-errors":
        monkeypatch.delenv("PYTHONWARNINGS")
    elif case == "injected-addopts":
        monkeypatch.setenv("PYTEST_ADDOPTS", "-p no:warnings")
    elif case == "existing-root":
        run_root.mkdir()
    elif case == "missing-parent":
        run_root = tmp_path / "missing" / "sharded"
    elif case == "low-disk":
        monkeypatch.setattr(local, "MIN_FREE_DISK_BYTES", 1 << 62)
    elif case == "low-memory":
        monkeypatch.setattr(local, "_memory_status", lambda: (1, 2))
        monkeypatch.setattr(local, "BASE_FREE_MEMORY_BYTES", 2)
    lines: list[str] = []

    class Sink:
        def write(self, text: str) -> None:
            lines.append(text)

    assert local.run_sharded(root, shards, run_root, "run_1", 10, Sink()) == 2
    assert "LOCAL_SHARDED_REFUSED" in "".join(lines)
    assert case == "existing-root" or not run_root.exists()
    assert not (run_root / local.RECEIPT_FILE).exists()


def python_spec(tmp_path: Path, name: str, code: str) -> local.ProcessSpec:
    return local.ProcessSpec(
        name, [sys.executable, "-c", code], tmp_path, child_environment(), tmp_path / f"{name}.log"
    )


SLEEP = "import time; time.sleep(60)"
# A grandchild that appends to a heartbeat file until it is killed.
HEARTBEAT = """
import sys, time
while True:
    with open(sys.argv[1], "a") as handle:
        handle.write(".")
    time.sleep(0.05)
"""
# A child that starts the grandchild, lets it beat, then sleeps or exits at once.
SPAWN = """
import subprocess, sys, time
subprocess.Popen([sys.executable, "-c", sys.argv[1], sys.argv[2]])
time.sleep(1.0)
if sys.argv[3] == "sleep":
    time.sleep(60)
"""


def spawn_spec(tmp_path: Path, heartbeat: Path, then: str) -> local.ProcessSpec:
    # The child exits while its grandchild still runs; that is the point, so its warning about it stays a warning.
    return local.ProcessSpec(
        "spawner",
        [sys.executable, "-c", SPAWN, HEARTBEAT, str(heartbeat), then],
        tmp_path,
        child_environment(PYTHONWARNINGS=None),
        tmp_path / "spawner.log",
    )


def assert_heartbeat_stopped(heartbeat: Path) -> None:
    assert heartbeat.is_file() and heartbeat.stat().st_size > 0, "the grandchild never started"
    time.sleep(0.5)
    size = heartbeat.stat().st_size
    time.sleep(1.0)
    assert heartbeat.stat().st_size == size, "a descendant outlived the supervised run"


def test_a_timeout_terminates_every_process(tmp_path: Path):
    specs = [python_spec(tmp_path, "a", SLEEP), python_spec(tmp_path, "b", SLEEP)]
    started = time.monotonic()
    records, outcome, _, _ = local.supervise(specs, timeout_seconds=1.0)
    assert outcome == "timed_out"
    assert [record.status for record in records] == ["timed_out", "timed_out"]
    assert all(record.returncode is not None for record in records)
    assert time.monotonic() - started < 30


def test_a_cancellation_terminates_every_process(tmp_path: Path):
    specs = [python_spec(tmp_path, "a", SLEEP), python_spec(tmp_path, "b", SLEEP)]
    records, outcome, _, _ = local.supervise(specs, timeout_seconds=60.0, should_cancel=lambda: True)
    assert outcome == "cancelled"
    assert [record.status for record in records] == ["cancelled", "cancelled"]


def test_an_interrupt_cancels_the_run(tmp_path: Path):
    def interrupt() -> bool:
        raise KeyboardInterrupt

    records, outcome, _, _ = local.supervise([python_spec(tmp_path, "a", SLEEP)], 60.0, should_cancel=interrupt)
    assert outcome == "cancelled"
    assert records[0].status == "cancelled"


def test_a_launch_failure_aborts_the_processes_already_started(tmp_path: Path):
    missing = local.ProcessSpec("missing", [str(tmp_path / "no-such-program")], tmp_path, {}, tmp_path / "m.log")
    specs = [python_spec(tmp_path, "a", SLEEP), missing, python_spec(tmp_path, "c", SLEEP)]
    records, outcome, _, _ = local.supervise(specs, timeout_seconds=60.0)
    assert outcome == "launch_failed"
    assert [record.status for record in records] == ["aborted", "launch_failed", "not_started"]
    assert records[1].error


def test_two_processes_never_share_a_log(tmp_path: Path):
    first = python_spec(tmp_path, "a", SLEEP)
    second = local.ProcessSpec("b", first.argv, tmp_path, first.env, first.log)
    records, outcome, _, _ = local.supervise([first, second], timeout_seconds=60.0)
    assert outcome == "launch_failed"
    assert [record.status for record in records] == ["aborted", "launch_failed"]


def test_terminating_a_run_also_ends_the_descendants_of_its_processes(tmp_path: Path):
    heartbeat = tmp_path / "heartbeat"
    records, outcome, _, _ = local.supervise([spawn_spec(tmp_path, heartbeat, "sleep")], timeout_seconds=3.0)
    assert outcome == "timed_out" and records[0].status == "timed_out"
    assert_heartbeat_stopped(heartbeat)


def test_descendants_left_by_a_finished_process_are_settled(tmp_path: Path):
    heartbeat = tmp_path / "heartbeat"
    records, outcome, _, _ = local.supervise([spawn_spec(tmp_path, heartbeat, "exit")], timeout_seconds=30.0)
    assert outcome == "complete" and records[0].status == "exited" and records[0].returncode == 0
    assert_heartbeat_stopped(heartbeat)


# --- the official wrapper under Windows PowerShell 5.1 ------------------------------------------------------------

windows_only = pytest.mark.skipif(
    os.name != "nt" or shutil.which("powershell") is None,
    reason="the run_full_tests_logged.ps1 integration needs Windows PowerShell",
)


@pytest.fixture(scope="module")
def wrapper_project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A throwaway project with its own .venv whose interpreter sees this interpreter's installed packages."""
    root = make_project(tmp_path_factory.mktemp("wrapper") / "project")
    created = subprocess.run(  # noqa: S603 - this interpreter creating a venv in a throwaway project, no shell
        [sys.executable, "-m", "venv", "--without-pip", str(root / ".venv")],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        check=False,
        env=child_environment(),
    )
    assert created.returncode == 0, created.stdout + created.stderr
    packages = [path for path in site.getsitepackages() if Path(path).name == "site-packages"]
    (root / ".venv" / "Lib" / "site-packages" / "crypto_core_fixture.pth").write_text(
        "\n".join(packages) + "\n", encoding="utf-8"
    )
    return root


def run_wrapper(root: Path, *args: str, **env: str | None) -> tuple[int, str, dict[str, str]]:
    powershell = shutil.which("powershell")
    assert powershell is not None
    completed = subprocess.run(  # noqa: S603 - Windows PowerShell running the repository wrapper, no shell
        [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(WRAPPER), "-RepoRoot", str(root), *args],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,
        check=False,
        env=child_environment(PYTHONWARNINGS=None, **env),
    )
    fields = dict(line.split("=", 1) for line in completed.stdout.splitlines() if re.fullmatch(r"[A-Z_0-9]+=.*", line))
    return completed.returncode, completed.stdout + completed.stderr, fields


@pytest.fixture
def wrapper_outputs():
    """Remove the C:\\tmp outputs each wrapper run announced."""
    announced: list[dict[str, str]] = []
    yield announced
    for fields in announced:
        for name in ("PYTEST_CACHE", "PYTEST_BASETEMP", "SHARDED_RUN_ROOT"):
            if name in fields:
                shutil.rmtree(fields[name], ignore_errors=True)
        for name in ("PYTEST_LOG", "PYTEST_TRACE"):
            if name in fields:
                Path(fields[name]).unlink(missing_ok=True)


@windows_only
def test_the_wrapper_keeps_its_serial_default_and_its_sharded_mode_matches_it(wrapper_project: Path, wrapper_outputs):
    code, output, serial = run_wrapper(wrapper_project)
    wrapper_outputs.append(serial)
    assert code == 0, output
    assert serial["PYTEST_EXIT"] == "0" and serial["PYTEST_TRACE_STATUS"] == "WRITTEN"
    assert serial["PYTEST_PYTHON"] == str(wrapper_project / ".venv" / "Scripts" / "python.exe")
    assert "SHARDED_DECISION" not in serial
    trace = read_json(Path(serial["PYTEST_TRACE"]))
    assert trace["mode"] == "serial" and trace["exitstatus"] == 0 and len(trace["executed"]) == PROJECT_TESTS
    code, output, sharded = run_wrapper(wrapper_project, "-Shards", "2")
    wrapper_outputs.append(sharded)
    assert code == 0, output
    assert sharded["ORCHESTRATOR_EXIT"] == "0" and sharded["VERIFIER_EXIT"] == "0"
    assert sharded["SHARDED_DECISION"] == "PASS" and sharded["WRAPPER_EXIT"] == "0"
    assert sharded["LOCAL_SHARDED_VERIFY"] == "PASS"
    assert "PYTEST_EXIT" not in sharded, "a sharded run never reports a single pytest exit"
    assert "SHARD_01_PROCESS_EXIT=0 SHARD_01_RUNNER_EXIT=0" in output
    run_root = Path(sharded["SHARDED_RUN_ROOT"])
    assert read_json(run_root / "verdict.json")["decision"] == "PASS"
    equivalence = local.compare_serial(Path(serial["PYTEST_TRACE"]), run_root)
    assert equivalence["decision"] == "EQUIVALENT", equivalence["violations"]


@windows_only
def test_the_wrapper_propagates_failures_in_both_modes(wrapper_project: Path, wrapper_outputs):
    code, output, serial = run_wrapper(wrapper_project, LOCAL_FIXTURE_FAIL="1")
    wrapper_outputs.append(serial)
    assert code == 1, output
    assert serial["PYTEST_EXIT"] == "1"
    code, output, sharded = run_wrapper(wrapper_project, "-Shards", "2", LOCAL_FIXTURE_FAIL="1")
    wrapper_outputs.append(sharded)
    assert code == 1, output
    assert sharded["ORCHESTRATOR_EXIT"] == "1" and sharded["VERIFIER_EXIT"] == "1"
    assert sharded["SHARDED_DECISION"] == "FAIL" and sharded["WRAPPER_EXIT"] == "1"
    assert "PYTEST_EXIT" not in sharded


@windows_only
@pytest.mark.parametrize("shards", ["0", "1", "9"])
def test_the_wrapper_refuses_an_unsupported_shard_count(wrapper_project: Path, shards: str):
    code, output, fields = run_wrapper(wrapper_project, "-Shards", shards)
    assert code == 2, output
    assert "SHARDED_REFUSED" in fields
    assert "PYTEST_PYTHON" not in fields and "SHARDED_RUN_ROOT" not in fields


def test_the_wrapper_runs_the_serial_suite_with_only_the_passive_observer_added():
    text = WRAPPER.read_bytes().decode("utf-8").replace("\r\n", "\n")
    serial = " ".join(local.serial_invocation("$pathSuffix", "$trace", "$cache", "$base"))
    assert f"& $PythonExe -m pytest {serial} *> $log\n" in text
    assert serial.endswith(" ".join([*local.SUITE_ARGS, "-o", "cache_dir=$cache", "--basetemp=$base"]))
    assert local.SUITE_ARGS == ("-x", "-q", "-W", "error", plan.SUITE_DIR)
    assert 'Write-Output "PYTEST_EXIT=$exit"' in text and "exit $exit\n" in text
