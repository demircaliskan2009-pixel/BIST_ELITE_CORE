"""Opt-in local sharded runs: the passive serial trace, the contained orchestrator, the verifier and the wrapper.

The verifier and equivalence controls build synthetic run directories, so each control changes exactly one fact of an
otherwise valid run.  The plugin and orchestrator tests run real pytest processes in a throwaway git project with the
canonical layout and byte copies of the real scripts.  The wrapper tests run ``run_full_tests_logged.ps1`` under
Windows PowerShell against such a project with its own ``.venv``; they need Windows and skip elsewhere.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
import marshal
import os
import re
import shutil
import signal
import site
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from importlib.machinery import SourceFileLoader
from pathlib import Path

import pytest
from _pytest.assertion import rewrite as assertion_rewrite

from scripts.crypto_core import ci_shard_plan as plan
from scripts.crypto_core import local_shard_evidence as local

REPO_ROOT = Path(__file__).resolve().parents[3]
WRAPPER = REPO_ROOT / "scripts" / "crypto_core" / "run_full_tests_logged.ps1"
SCRIPTS = ("ci_shard_plan.py", "ci_shard_evidence.py", "local_shard_evidence.py")
USAGE_ERROR = int(pytest.ExitCode.USAGE_ERROR)
INTERNAL_ERROR = int(pytest.ExitCode.INTERNAL_ERROR)
TREE = "1" * 40
OTHER_TREE = "2" * 40
CONTENT = "a" * 64
OTHER_CONTENT = "b" * 64
KIND = local.host_containment_kind()
OTHER_KIND = "linux-session-subreaper" if os.name == "nt" else "windows-job-object"
linux_only = pytest.mark.skipif(not sys.platform.startswith("linux"), reason="the child subreaper is Linux-only")


def inputs(started_at: float, *, tree: str = TREE, content: str = CONTENT) -> dict:
    """A ``tested_inputs`` binding read from ``started_at`` for a tenth of a second."""
    return {
        "tree": tree,
        "sha256": content,
        "files": 12,
        "ignored_inputs": 0,
        "started_at": started_at,
        "finished_at": started_at + 0.1,
    }


def own_root(invocation: list[str], resolved: str | None = None) -> dict:
    """What a run records of its own basetemp root, by default one no directory link leads to."""
    given = invocation[-1].removeprefix("--basetemp=")
    resolved = os.path.realpath(given) if resolved is None else resolved
    return {"given": given, "resolved_at_start": resolved, "resolved_at_end": resolved}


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
PASSED_NODE = "tests/crypto_core/test_a.py::test_one"
SYNTHETIC_OUTCOMES = {SKIP_NODE: "skipped", XFAIL_NODE: "xfailed", XPASS_NODE: "xpassed"}
# Phase records [when, outcome, wasxfail, reason]; REASON stands for the reason the record of that outcome carries.
REASON = "<reason>"
PHASES = {
    "passed": [["setup", "passed", False, None], ["call", "passed", False, None], ["teardown", "passed", False, None]],
    "skipped": [["setup", "skipped", False, REASON], ["teardown", "passed", False, None]],
    "xfailed": [
        ["setup", "passed", False, None],
        ["call", "skipped", True, REASON],
        ["teardown", "passed", False, None],
    ],
    "xpassed": [
        ["setup", "passed", False, None],
        ["call", "passed", True, REASON],
        ["teardown", "passed", False, None],
    ],
    "failed": [["setup", "passed", False, None], ["call", "failed", False, None], ["teardown", "passed", False, None]],
}


def result(outcome: str, *, skip_reason: str = "Skipped: synthetic", xfail_reason: str = "synthetic") -> dict:
    reason = skip_reason if outcome == "skipped" else xfail_reason
    phases = [
        [when, state, wasxfail, reason if note == REASON else note] for when, state, wasxfail, note in PHASES[outcome]
    ]
    return {"outcome": outcome, "phases": phases, "duration_s": 0.01}


def with_teardown(entry: dict, outcome: str, wasxfail: bool, reason: str | None) -> dict:
    """``entry`` whose teardown reported ``outcome`` (pytest lets a teardown skip or xfail, besides the outcome)."""
    changed = copy.deepcopy(entry)
    changed["phases"][-1] = ["teardown", outcome, wasxfail, reason]
    return changed


def environment() -> dict[str, str | None]:
    snapshot: dict[str, str | None] = {name: None for name in local.ENVIRONMENT_NAMES}
    snapshot["PYTHONWARNINGS"] = "error"
    return snapshot


GIB = 1024**3


def resources(shards: int) -> dict:
    """What a run of ``shards`` workers on this kind of host records about its admission and its processes."""
    recorded = {
        "cpu_count": 8,
        "total_memory_bytes": 64 * GIB,
        "free_memory_bytes_at_start": 32 * GIB,
        "free_disk_bytes_at_start": 100 * GIB,
        "min_free_memory_bytes": 20 * GIB,
        "min_free_disk_bytes": 90 * GIB,
        "samples": 20,
    }
    if KIND == local._JobContainment.kind:
        recorded.update(
            {
                "cpu_user_seconds": 150.5,
                "cpu_kernel_seconds": 12.25,
                "total_processes": 2 * (shards + 1),
                "active_processes": 0,
                "terminated_processes": 0,
                "peak_job_commit_bytes": 4 * GIB,
                "peak_process_commit_bytes": GIB,
            }
        )
    return recorded


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=True, indent=1) + "\n").encode("ascii")


class SyntheticRun:
    """A complete, valid sharded run held in memory; ``write`` lays it out and binds every digest."""

    def __init__(
        self,
        base: Path,
        shards: int = 2,
        collection: list[str] | None = None,
        run_id: str = "run_1",
        life: float = 100.0,
    ):
        self.root = base / "checkout"
        self.run_root = (base / "run").resolve()
        self.shards = shards
        self.run_id = run_id
        self.collection = list(SYNTHETIC_COLLECTION if collection is None else collection)
        now = time.time()
        self.started, self.finished = now - life, now
        self.collect_log = "\n".join(self.collection) + f"\n\n{len(self.collection)} tests collected in 0.12s\n"
        self.traces: dict[int, dict] = {}
        self.logs: dict[int, str] = {}  # a worker's log, where it is not the one its trace implies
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
                "basetemp": own_root(local.worker_invocation(index, shards, run_id, directory)),
                "interpreter": local.interpreter_identity(),
                "distributions": {"count": 1, "sha256": "0" * 64},
                "environment": environment(),
                "pid": 2000 + index,  # the child of the recorded process, as under a Windows venv launcher
                "parent_pid": 1000 + index,
                "started_at": self.started + 1.0,
                "finished_at": self.finished - 1.0,
                "inputs_start": None,
                "inputs_end": None,
                "inputs_error": None,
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
            "inputs_before": inputs(self.started + 0.1),
            "inputs_after": inputs(self.finished - 0.3),
            "inputs_error": None,
            "outcome": "complete",
            "containment": {"kind": KIND, "settled": True, "leftover_processes": 0},
            "resources": resources(shards),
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

    def worker_log(self, index: int) -> str:
        """The log a worker with this trace leaves: its progress and the line that ends its shard."""
        trace = self.traces[index]
        report = self.run_root / local.worker_name(index) / local.REPORT_FILE
        counts = [len(trace.get(key, ())) for key in ("selected", "collection")]
        return f"...... [100%]\n\n{local.shard_trailer(index, self.shards, *counts, report)}\n"

    def write(self) -> Path:
        self.run_root.mkdir(parents=True)
        collect = self.run_root / local.COLLECT_NAME
        collect.mkdir()
        (collect / local.LOG_FILE).write_bytes(self.collect_log.encode("ascii"))
        for index, trace in self.traces.items():
            directory = self.run_root / local.worker_name(index)
            directory.mkdir()
            (directory / local.LOG_FILE).write_bytes(self.logs.get(index, self.worker_log(index)).encode("ascii"))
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
        invocation = local.serial_invocation(
            "serial_1", str(report), str(base / "serial_cache"), str(base / "serial_basetemp")
        )
        trace = {
            **copy.deepcopy(self.traces[1]),
            "mode": "serial",
            "run_id": "serial_1",
            "shard_index": None,
            "shard_count": None,
            "report": str(report),
            "invocation": invocation,
            "basetemp": own_root(invocation),
            "pid": 900,
            "parent_pid": 899,
            "started_at": self.started - 500.0,
            "finished_at": self.started - 10.0,
            "inputs_start": inputs(self.started - 499.9),
            "inputs_end": inputs(self.started - 10.5),
            "collection": list(self.collection),
            "selected": list(self.collection),
            "executed": list(self.collection),
            "results": {nodeid: result(SYNTHETIC_OUTCOMES.get(nodeid, "passed")) for nodeid in self.collection},
        }
        return report, trace


def current(tree: str = TREE, content: str = CONTENT) -> Callable[[Path], tuple[dict | None, str | None]]:
    """The tested inputs the verifier finds in the checkout now."""
    return lambda root: (inputs(time.time(), tree=tree, content=content), None)


def verify(run: SyntheticRun, tree: str = TREE, content: str = CONTENT) -> dict:
    return local.verify_run(run.write(), current(tree, content))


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
    run.traces[2]["basetemp"] = own_root([other])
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
    "failed-call-under-a-teardown-skip": lambda run: run.traces[1]["results"].update(
        {run.traces[1]["selected"][0]: with_teardown(result("failed"), "skipped", False, "Skipped: later")}
    ),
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
    "tree-changed-during-the-run": lambda run: run.receipt["inputs_after"].update({"tree": OTHER_TREE}),
    "tested-bytes-changed-under-the-same-tree": lambda run: run.receipt["inputs_after"].update(
        {"sha256": OTHER_CONTENT}
    ),
    "an-ignored-input-appeared-during-the-run": lambda run: run.receipt["inputs_after"].update({"ignored_inputs": 1}),
    "inputs-not-bound": lambda run: run.receipt.update({"inputs_before": None, "inputs_error": "git is missing"}),
    "inputs-not-bound-after-the-run": lambda run: run.receipt.update({"inputs_after": None}),
    "binding-error-beside-both-bindings": lambda run: run.receipt.update({"inputs_error": "git failed after the run"}),
    "inputs-binding-not-a-digest": lambda run: [
        run.receipt[key].update({"sha256": "not-a-digest"}) for key in ("inputs_before", "inputs_after")
    ],
    "inputs-binding-missing-a-field": lambda run: [
        run.receipt[key].pop("tree") for key in ("inputs_before", "inputs_after")
    ],
    "inputs-bound-after-the-processes-started": lambda run: run.receipt["inputs_before"].update(
        {"finished_at": run.started + 0.6}
    ),
    "inputs-bound-before-the-processes-ended": lambda run: run.receipt["inputs_after"].update(
        {"started_at": run.finished - 0.6}
    ),
    "inputs-bound-outside-the-receipt": lambda run: run.receipt["inputs_before"].update(
        {"started_at": run.started - 1.0}
    ),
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


def node_of(run: SyntheticRun, outcome: str) -> tuple[int, str]:
    """A worker and a node of it whose valid result has ``outcome``."""
    for index, trace in run.traces.items():
        for nodeid in trace["selected"]:
            if trace["results"][nodeid]["outcome"] == outcome:
                return index, nodeid
    raise AssertionError(f"no {outcome} node in the synthetic run")


# (valid outcome of the node, change to its record in a results map, what the verifier must name).  Every outer
# digest is bound after the change, so each control reaches the record check itself.
MALFORMED_NODE_EVIDENCE: dict[str, tuple[str, Callable[[dict, str], object], str]] = {
    "selected-node-mapped-to-null": ("passed", lambda r, n: r.update({n: None}), "is not a JSON object"),
    "invalid-call-outcome": ("passed", lambda r, n: r[n]["phases"][1].__setitem__(1, "bogus"), "outcome 'bogus'"),
    "unexpected-failed-phase": (
        "passed",
        lambda r, n: r[n]["phases"].append(["rerun", "failed", False, None]),
        "not the pytest run protocol",
    ),
    "unknown-phase-for-call": ("passed", lambda r, n: r[n]["phases"][1].__setitem__(0, "body"), "run protocol"),
    "duplicated-teardown": (
        "passed",
        lambda r, n: r[n]["phases"].append(["teardown", "passed", False, None]),
        "not the pytest run protocol",
    ),
    "phases-out-of-order": ("passed", lambda r, n: r[n]["phases"].reverse(), "not the pytest run protocol"),
    "missing-teardown": ("passed", lambda r, n: r[n]["phases"].pop(), "not the pytest run protocol"),
    "missing-call-after-a-passed-setup": ("passed", lambda r, n: r[n]["phases"].pop(1), "run protocol"),
    "call-after-a-skipped-setup": (
        "skipped",
        lambda r, n: r[n]["phases"].insert(1, ["call", "passed", False, None]),
        "not the pytest run protocol",
    ),
    "no-phases": ("passed", lambda r, n: r[n].update({"phases": []}), "not the pytest run protocol"),
    "phases-not-a-list": ("passed", lambda r, n: r[n].update({"phases": {"setup": "passed"}}), "wrong type"),
    "malformed-phase-record": ("passed", lambda r, n: r[n]["phases"][0].append("extra"), "malformed phase record"),
    "phase-record-without-its-reason-slot": ("passed", lambda r, n: r[n]["phases"][0].pop(), "malformed phase record"),
    "numeric-xfail-flag": ("passed", lambda r, n: r[n]["phases"][0].__setitem__(2, 0), "malformed phase record"),
    "numeric-reason": ("skipped", lambda r, n: r[n]["phases"][0].__setitem__(3, 7), "malformed phase record"),
    "xfail-flag-on-a-passed-setup": ("passed", lambda r, n: r[n]["phases"][0].__setitem__(2, True), "an xfail"),
    "xfail-flag-on-a-failed-call": ("xfailed", lambda r, n: r[n]["phases"][1].__setitem__(1, "failed"), "an xfail"),
    "xfail-flag-on-a-passed-teardown": ("passed", lambda r, n: r[n]["phases"][2].__setitem__(2, True), "an xfail"),
    "skip-without-its-reason": ("skipped", lambda r, n: r[n]["phases"][0].__setitem__(3, None), "without its reason"),
    "xfail-without-its-reason": ("xfailed", lambda r, n: r[n]["phases"][1].__setitem__(3, None), "without its reason"),
    "xpass-without-its-reason": ("xpassed", lambda r, n: r[n]["phases"][1].__setitem__(3, None), "without its reason"),
    "teardown-skip-without-its-reason": (
        "passed",
        lambda r, n: r[n]["phases"].__setitem__(2, ["teardown", "skipped", False, None]),
        "without its reason",
    ),
    "pass-with-a-reason": ("passed", lambda r, n: r[n]["phases"][1].__setitem__(3, "Skipped: x"), "with reason"),
    "passed-setup-with-a-reason": ("xfailed", lambda r, n: r[n]["phases"][0].__setitem__(3, "x"), "with reason"),
    "failed-call-masked-by-a-teardown-skip": (
        "passed",
        lambda r, n: r[n]["phases"].__setitem__(
            slice(1, None), [["call", "failed", False, None], ["teardown", "skipped", False, "Skipped: later"]]
        ),
        "phases give 'failed'",
    ),
    "negative-duration": ("passed", lambda r, n: r[n].update({"duration_s": -1.0}), "has duration -1.0"),
    "extra-field-in-a-result": ("passed", lambda r, n: r[n].update({"retried": True}), "fields differ"),
    "result-with-a-whole-test-reason": ("passed", lambda r, n: r[n].update({"skip_reason": None}), "fields differ"),
}


@pytest.mark.parametrize(
    ("outcome", "change", "named"), MALFORMED_NODE_EVIDENCE.values(), ids=list(MALFORMED_NODE_EVIDENCE)
)
def test_malformed_node_evidence_fails_verify_and_the_serial_side_of_compare(
    tmp_path: Path, outcome: str, change, named: str
):
    run = SyntheticRun(tmp_path / "sharded")
    index, nodeid = node_of(run, outcome)
    change(run.traces[index]["results"], nodeid)
    verdict = verify(run)
    assert verdict["decision"] == "FAIL"
    assert any(named in problem for problem in verdict["sections"]["suite"]), verdict["violations"]
    assert not any("digest" in problem for problem in verdict["violations"])
    (tmp_path / "serial").mkdir()
    clean = SyntheticRun(tmp_path / "serial")
    equivalence = compare(tmp_path / "serial", clean, lambda trace: change(trace["results"], nodeid))
    assert equivalence["sections"]["sharded_run"] == []
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert any(named in problem for problem in equivalence["sections"]["serial"]), equivalence["violations"]


SETUP_PASSED = ["setup", "passed", False, None]
CALL_PASSED = ["call", "passed", False, None]
TEARDOWN_PASSED = ["teardown", "passed", False, None]
# Records pytest really produces for accepted outcomes (each one is also produced by a real run in
# test_teardown_skips_and_xfails_of_a_real_run_pass_and_compare_phase_by_phase), beyond the plain ones of the
# synthetic run: (outcome, phases).
VALID_LIFECYCLES = {
    "skip-inside-the-test": ("skipped", [SETUP_PASSED, ["call", "skipped", False, "Skipped: inside"], TEARDOWN_PASSED]),
    "xfail-not-run": ("xfailed", [["setup", "skipped", True, "[NOTRUN] x"], TEARDOWN_PASSED]),
    "xfail-raised-in-setup": ("xfailed", [["setup", "skipped", True, "x"], TEARDOWN_PASSED]),
    "xpass": ("xpassed", [SETUP_PASSED, ["call", "passed", True, "x"], TEARDOWN_PASSED]),
    "skip-in-the-teardown-of-a-pass": (
        "passed",
        [SETUP_PASSED, CALL_PASSED, ["teardown", "skipped", False, "Skipped: t"]],
    ),
    "xfail-in-the-teardown-of-a-pass": ("passed", [SETUP_PASSED, CALL_PASSED, ["teardown", "skipped", True, "t"]]),
    "skip-in-call-and-teardown": (
        "skipped",
        [SETUP_PASSED, ["call", "skipped", False, "Skipped: c"], ["teardown", "skipped", False, "Skipped: t"]],
    ),
    "skip-in-setup-and-teardown": (
        "skipped",
        [["setup", "skipped", False, "Skipped: s"], ["teardown", "skipped", False, "Skipped: t"]],
    ),
    "xpass-of-an-xfail-test-whose-teardown-raises": (
        "xpassed",
        [SETUP_PASSED, ["call", "passed", True, "x"], ["teardown", "skipped", True, "x"]],
    ),
}


@pytest.mark.parametrize(("outcome", "phases"), VALID_LIFECYCLES.values(), ids=list(VALID_LIFECYCLES))
def test_every_record_pytest_produces_for_an_accepted_outcome_stays_valid(tmp_path: Path, outcome: str, phases: list):
    run = SyntheticRun(tmp_path)
    index, nodeid = node_of(run, "passed")
    run.traces[index]["results"][nodeid] = {"outcome": outcome, "phases": phases, "duration_s": 0.0}
    verdict = verify(run)
    assert verdict["decision"] == "PASS", verdict["violations"]
    assert local.phase_problem(phases) is None
    teardown = phases[-1]
    expected = {} if teardown[1] == "passed" else {"xfailed" if teardown[2] else "skipped": 1}
    assert verdict["summary"]["teardown_reports"] == expected


# (change to a valid run's containment evidence, what the verifier must name)
INCOMPLETE_CONTAINMENT: dict[str, tuple[Callable[[SyntheticRun], object], str]] = {
    "process-not-contained": (lambda run: run.process("w01").update({"contained": False}), "no containment evidence"),
    "containment-unknown": (lambda run: run.process("collect").update({"contained": None}), "no containment evidence"),
    "process-without-pid": (lambda run: run.process("w02").update({"pid": None}), "no valid process id"),
    "process-with-pid-zero": (lambda run: run.process("w01").update({"pid": 0}), "no valid process id"),
    "processes-sharing-a-pid": (
        lambda run: run.process("w02").update({"pid": run.process("w01")["pid"]}),
        "also names another process",
    ),
    "process-without-start": (lambda run: run.process("w01").update({"started_at": None}), "start and end time"),
    "process-without-end": (lambda run: run.process("collect").update({"ended_at": None}), "start and end time"),
    "process-ended-before-it-started": (
        lambda run: run.process("w02").update({"started_at": run.finished - 0.4}),
        "start and end time",
    ),
    "process-started-before-the-inputs-were-bound": (
        lambda run: run.process("w01").update({"started_at": run.started + 0.15}),
        "outside the input bindings",
    ),
    "process-ended-after-the-final-binding": (
        lambda run: run.process("w02").update({"ended_at": run.finished - 0.25}),
        "outside the input bindings",
    ),
    "containment-of-an-unknown-kind": (
        lambda run: run.receipt["containment"].update({"kind": "synthetic"}),
        "not a supported containment",
    ),
    "containment-of-the-other-host": (
        lambda run: run.receipt["containment"].update({"kind": OTHER_KIND}),
        "not the containment of this host",
    ),
    "evidence-labelled-with-the-retired-posix-session": (
        lambda run: run.receipt["containment"].update({"kind": "posix-session"}),
        "not a supported containment",
    ),
    "contained-successful-process-with-an-error": (
        lambda run: run.process("w01").update({"error": "containment: simulated"}),
        "yet records an error",
    ),
    "contained-collection-with-an-error": (
        lambda run: run.process("collect").update({"error": "still alive after termination"}),
        "yet records an error",
    ),
    "an-owned-process-left-alive": (lambda run: run.receipt["containment"].update({"settled": False}), "still alive"),
    "descendants-outlived-their-parent": (
        lambda run: run.receipt["containment"].update({"leftover_processes": 2}),
        "outlived",
    ),
    "leftovers-never-counted": (
        lambda run: run.receipt["containment"].update({"leftover_processes": None}),
        "outlived",
    ),
    "containment-without-settlement": (lambda run: run.receipt["containment"].pop("settled"), "fields differ"),
    "containment-as-a-bare-name": (lambda run: run.receipt.update({"containment": KIND}), "wrong type"),
}


@pytest.mark.parametrize(("change", "named"), INCOMPLETE_CONTAINMENT.values(), ids=list(INCOMPLETE_CONTAINMENT))
def test_incomplete_containment_evidence_fails_verification(tmp_path: Path, change, named: str):
    run = SyntheticRun(tmp_path)
    change(run)
    verdict = verify(run)
    assert verdict["decision"] == "FAIL"
    assert any(named in problem for problem in verdict["violations"]), verdict["violations"]


def judged(tmp_path: Path, change: Callable[[SyntheticRun], object], **shape: float) -> tuple[dict, dict]:
    """The verdict on a synthetic run after ``change``, and its comparison with the serial trace of the unchanged run.

    Digests are bound after the change, so only the changed fact itself can be the reason for a rejection.
    """
    run = SyntheticRun(tmp_path, **shape)
    report, trace = run.serial_trace(tmp_path)
    report.write_bytes(dump(trace))
    change(run)
    run_root = run.write()
    return local.verify_run(run_root, current()), local.compare_serial(report, run_root, current())


def assert_rejected(verdict: dict, equivalence: dict, section: str, named: str) -> None:
    assert verdict["decision"] == "FAIL"
    assert any(named in problem for problem in verdict["sections"][section]), verdict["violations"]
    assert not any("digest does not match" in problem for problem in verdict["violations"])
    assert equivalence["decision"] == "NOT_EQUIVALENT" and "nodes" not in equivalence["sections"]
    assert any(named in problem for problem in equivalence["sections"]["sharded_run"])


ON_A_JOB = KIND == local._JobContainment.kind


def figure(name: str, value: object) -> Callable[[SyntheticRun], None]:
    return lambda run: run.receipt["resources"].update({name: value})


# (change to the launch conditions or the settlement a valid receipt records, what the verifier must name)
CONTRADICTORY_LAUNCHES: dict[str, tuple[Callable[[SyntheticRun], object], str]] = {
    "one-processor-for-two-workers": (figure("cpu_count", 1), "exceed the 1 logical processors"),
    "no-processor": (figure("cpu_count", 0), "cpu_count is 0"),
    "processors-unknown": (figure("cpu_count", None), "cpu_count has the wrong type"),
    "processors-as-a-flag": (figure("cpu_count", True), "cpu_count has the wrong type"),
    "timeout-negative": (lambda run: run.receipt.update({"timeout_seconds": -1}), "timeout_seconds is -1"),
    "timeout-zero": (lambda run: run.receipt.update({"timeout_seconds": 0}), "timeout_seconds is 0"),
    "timeout-beyond-the-maximum": (
        lambda run: run.receipt.update({"timeout_seconds": 60 * (local.MAX_TIMEOUT_MINUTES + 1)}),
        "timeout_seconds is 14460",
    ),
    "timeout-of-no-whole-minute": (
        lambda run: run.receipt.update({"timeout_seconds": 90}),
        "no whole number of minutes",
    ),
    "timeout-as-a-float": (lambda run: run.receipt.update({"timeout_seconds": 7200.0}), "has the wrong type"),
    "too-little-memory-at-the-start": (figure("free_memory_bytes_at_start", 4 * GIB - 1), "bytes of memory available"),
    "memory-never-read": (figure("free_memory_bytes_at_start", None), "has the wrong type"),
    "more-free-memory-than-the-host-has": (figure("free_memory_bytes_at_start", 65 * GIB), "bytes of the host"),
    "a-lowest-memory-above-the-total": (figure("min_free_memory_bytes", 65 * GIB), "bytes of the host"),
    "too-little-disk-at-the-start": (figure("free_disk_bytes_at_start", 2 * GIB - 1), "bytes free on the run drive"),
    "disk-never-read": (figure("free_disk_bytes_at_start", None), "has the wrong type"),
    "never-sampled-after-the-run": (figure("samples", 1), "samples is 1"),
    "a-figure-missing": (lambda run: run.receipt["resources"].pop("cpu_count"), "missing ['cpu_count']"),
    "an-unknown-figure": (figure("active_workers", 0), "unexpected ['active_workers']"),
    "no-figures-at-all": (lambda run: run.receipt.update({"resources": {}}), "receipt resources fields differ"),
}
if ON_A_JOB:
    CONTRADICTORY_LAUNCHES.update(
        {
            "an-active-process-beside-settled": (figure("active_processes", 1), "still held 1 active processes"),
            "active-processes-unknown": (figure("active_processes", None), "active_processes has the wrong type"),
            "active-processes-missing": (
                lambda run: run.receipt["resources"].pop("active_processes"),
                "missing ['active_processes']",
            ),
            "active-processes-negative": (figure("active_processes", -1), "active_processes is -1"),
            "a-process-ended-by-a-limit": (figure("terminated_processes", 1), "by a limit it does not have"),
            "fewer-processes-than-were-started": (figure("total_processes", 2), "the run started 3"),
            "negative-processor-time": (figure("cpu_user_seconds", -0.5), "cpu_user_seconds is -0.5"),
            "one-peak-without-the-other": (
                lambda run: run.receipt["resources"].pop("peak_job_commit_bytes"),
                "missing ['peak_job_commit_bytes']",
            ),
        }
    )
else:
    CONTRADICTORY_LAUNCHES["accounts-only-a-windows-job-keeps"] = (
        figure("active_processes", 0),
        "unexpected ['active_processes']",
    )


@pytest.mark.parametrize(("change", "named"), CONTRADICTORY_LAUNCHES.values(), ids=list(CONTRADICTORY_LAUNCHES))
def test_a_receipt_that_contradicts_its_own_launch_or_settlement_earns_no_credit(tmp_path: Path, change, named: str):
    verdict, equivalence = judged(tmp_path, change)
    assert_rejected(verdict, equivalence, "receipt", named)


# Values the producer can record: the edges of its own admission, and measurements it may lack.
VALID_LAUNCHES: dict[str, dict[str, object]] = {
    "exactly-the-admitted-capacity": {
        "cpu_count": 2,
        "free_memory_bytes_at_start": 4 * GIB,
        "free_disk_bytes_at_start": 2 * GIB,
        "samples": 2,
    },
    "less-memory-and-disk-while-it-ran": {"min_free_memory_bytes": 0, "min_free_disk_bytes": 0},
    "more-free-memory-later-than-at-the-start": {"min_free_memory_bytes": 40 * GIB},
    "lowest-values-never-read": {"min_free_memory_bytes": None, "min_free_disk_bytes": None},
    **({"no-process-beyond-those-started": {"total_processes": 3, "cpu_user_seconds": 0}} if ON_A_JOB else {}),
}


@pytest.mark.parametrize("figures", VALID_LAUNCHES.values(), ids=list(VALID_LAUNCHES))
def test_every_launch_the_producer_admits_and_records_stays_valid(tmp_path: Path, figures: dict):
    verdict, equivalence = judged(tmp_path, lambda run: run.receipt["resources"].update(figures))
    assert verdict["decision"] == "PASS", verdict["violations"]
    assert equivalence["decision"] == "EQUIVALENT", equivalence["violations"]


@pytest.mark.skipif(not ON_A_JOB, reason="only a Windows job accounts for its processes")
def test_the_peak_commit_of_a_job_may_be_missing_as_a_whole(tmp_path: Path):
    verdict, _ = judged(tmp_path, lambda run: [run.receipt["resources"].pop(name) for name in local.JOB_PEAK_FIELDS])
    assert verdict["decision"] == "PASS", verdict["violations"]


@pytest.mark.parametrize(("life", "accepted"), [(100.0, True), (400.0, False)], ids=["within", "far-past"])
def test_a_complete_run_cannot_have_outlived_its_own_timeout(tmp_path: Path, life: float, accepted: bool):
    verdict, equivalence = judged(tmp_path, lambda run: run.receipt.update({"timeout_seconds": 60}), life=life)
    if accepted:  # what the timeout stops may take SETTLE_SECONDS more
        assert verdict["decision"] == "PASS", verdict["violations"]
    else:
        assert_rejected(verdict, equivalence, "processes", "past the timeout of 60 s")


def of_worker(**changes: object) -> Callable[[SyntheticRun], None]:
    return lambda run: run.traces[1].update(changes)


def worker_times(started: Callable[[dict], float], finished: Callable[[dict], float]) -> Callable[[SyntheticRun], None]:
    """Worker 1's trace times, given its recorded process."""
    return lambda run: run.traces[1].update(
        {"started_at": started(run.process("w01")), "finished_at": finished(run.process("w01"))}
    )


def beside(own: dict, name: str) -> str:
    return str(Path(own["given"]).parent / name)


# A run's record of its own basetemp root that proves no such root: (change, what the rejection must name).
UNPROVEN_ROOTS: dict[str, tuple[Callable[[dict], object], str]] = {
    "not-resolved": (
        lambda own: own.update({"resolved_at_start": None, "resolved_at_end": None}),
        "its own basetemp root is not proven",
    ),
    "not-resolved-at-the-end": (
        lambda own: own.update({"resolved_at_end": None}),
        "its own basetemp root is not proven",
    ),
    "moved-during-the-run": (
        lambda own: own.update({"resolved_at_end": beside(own, "moved/" + Path(own["given"]).name)}),
        "its own basetemp root is not proven",
    ),
    "a-directory-the-run-did-not-make": (
        lambda own: own.update(dict.fromkeys(("resolved_at_start", "resolved_at_end"), beside(own, "unrelated"))),
        "a directory the run did not make",
    ),
    "a-relative-path": (
        lambda own: own.update(dict.fromkeys(("resolved_at_start", "resolved_at_end"), Path(own["given"]).name)),
        "its own basetemp root is not proven",
    ),
    "of-another-invocation": (
        lambda own: own.update({"given": beside(own, "other")}),
        "not the absolute one of its invocation",
    ),
    "without-its-fields": (lambda own: own.pop("resolved_at_end"), "basetemp fields differ"),
    "of-another-type": (lambda own: own.update({"given": 7}), "basetemp.given has the wrong type"),
}


@pytest.mark.parametrize(("change", "named"), UNPROVEN_ROOTS.values(), ids=list(UNPROVEN_ROOTS))
def test_a_run_that_does_not_prove_its_own_basetemp_root_earns_no_credit(tmp_path: Path, change, named: str):
    for side in ("worker", "serial"):
        (tmp_path / side).mkdir()
    verdict, equivalence = judged(tmp_path / "worker", lambda run: change(run.traces[1]["basetemp"]))
    assert_rejected(verdict, equivalence, "workers", named)
    run = SyntheticRun(tmp_path / "serial")
    equivalence = compare(tmp_path / "serial", run, lambda trace: change(trace["basetemp"]))
    assert equivalence["sections"]["sharded_run"] == [] and equivalence["decision"] == "NOT_EQUIVALENT"
    assert any(named in problem for problem in equivalence["sections"]["serial"]), equivalence["violations"]


def test_evidence_of_an_earlier_format_is_never_promoted(tmp_path: Path):
    earlier = {"schema": "crypto_core.local.pytest_trace.v3"}

    def as_before(trace: dict) -> None:
        trace.update(earlier)
        del trace["basetemp"]

    for name, change, named in (("written-then", as_before, "basetemp"), ("renamed", dict.update, earlier["schema"])):
        arguments = () if change is as_before else (earlier,)
        for side in ("worker", "serial"):
            (tmp_path / f"{name}-{side}").mkdir()
        base = tmp_path / f"{name}-worker"
        verdict, equivalence = judged(base, lambda run: change(run.traces[1], *arguments))  # noqa: B023 - called now
        assert_rejected(verdict, equivalence, "workers", named)
        base = tmp_path / f"{name}-serial"
        equivalence = compare(base, SyntheticRun(base), lambda trace: change(trace, *arguments))  # noqa: B023
        assert equivalence["decision"] == "NOT_EQUIVALENT"
        assert any(named in problem for problem in equivalence["sections"]["serial"]), equivalence["violations"]
    (tmp_path / "receipt").mkdir()
    before = {"schema": "crypto_core.local.sharded_run.v2"}
    verdict, equivalence = judged(tmp_path / "receipt", lambda run: run.receipt.update(before))
    assert_rejected(verdict, equivalence, "receipt", before["schema"])


# (change to who and when a worker or the collection claims to be, section that must reject it, what it must name)
MISPLACED_RECORDS: dict[str, tuple[Callable[[SyntheticRun], object], str, str]] = {
    "trace-starts-after-its-process-ended": (
        lambda run: run.process("w01").update({"ended_at": run.started + 0.9}),
        "workers",
        "outside the life of its recorded process",
    ),
    "trace-starts-before-its-process": (
        worker_times(lambda p: p["started_at"] - 0.01, lambda p: p["ended_at"]),
        "workers",
        "outside the life of its recorded process",
    ),
    "trace-finishes-after-its-process": (
        worker_times(lambda p: p["started_at"], lambda p: p["ended_at"] + 0.01),
        "workers",
        "outside the life of its recorded process",
    ),
    "trace-finishes-before-it-starts": (
        worker_times(lambda p: p["ended_at"], lambda p: p["started_at"]),
        "workers",
        "outside the life of its recorded process",
    ),
    "trace-process-id-zero": (of_worker(pid=0), "workers", "trace.pid is 0"),
    "trace-process-id-negative": (of_worker(pid=-5), "workers", "trace.pid is -5"),
    "trace-process-id-a-flag": (of_worker(pid=True), "workers", "trace.pid has the wrong type"),
    "trace-of-an-unrelated-process": (of_worker(parent_pid=77), "workers", "not by the recorded process 1001"),
    "trace-of-the-other-workers-process": (
        of_worker(pid=2002, parent_pid=1002),
        "workers",
        "not by the recorded process 1001",
    ),
    "two-traces-of-one-process": (of_worker(pid=2002), "workers", "also names another process"),
    "trace-of-the-collection-process": (of_worker(pid=1000), "workers", "also names another process"),
    "worker-with-a-binding-error": (of_worker(inputs_error="git failed"), "workers", "a shard binds no inputs"),
    "worker-with-an-empty-binding-error": (of_worker(inputs_error=""), "workers", "a shard binds no inputs"),
    "worker-with-a-binding": (
        lambda run: run.traces[1].update({"inputs_start": inputs(run.started + 2.0)}),
        "workers",
        "a shard binds no inputs",
    ),
    "log-of-the-other-worker": (
        lambda run: run.logs.update({1: run.worker_log(2)}),
        "workers",
        "does not hold, once, the line this shard writes",
    ),
    "log-without-its-last-line": (
        lambda run: run.logs.update({1: "...... [100%]\n"}),
        "workers",
        "does not hold, once, the line this shard writes",
    ),
    "log-of-two-shards": (
        lambda run: run.logs.update({1: run.worker_log(1) + run.worker_log(2)}),
        "workers",
        "does not hold, once, the line this shard writes",
    ),
    "collection-longer-than-its-process": (
        lambda run: setattr(run, "collect_log", run.collect_log.replace("in 0.12s", "in 131.50s (0:02:11)")),
        "collection",
        "took 131.50 s, longer than its process lived",
    ),
    "collection-that-names-a-trace": (
        lambda run: run.process("collect").update({"report": str(run.run_root / "w01" / "report.json")}),
        "processes",
        "never writes",
    ),
    "distributions-without-a-digest": (
        lambda run: [
            holder.update({"distributions": {"count": 1, "sha256": ""}})
            for holder in (run.receipt, *run.traces.values())
        ],
        "receipt",
        "distributions.sha256 is not a SHA-256 digest",
    ),
    "environment-without-its-names": (
        lambda run: [
            holder.update({"environment": {"PYTHONWARNINGS": "error"}})
            for holder in (run.receipt, *run.traces.values())
        ],
        "receipt",
        "receipt environment fields differ",
    ),
}


@pytest.mark.parametrize(("change", "section", "named"), MISPLACED_RECORDS.values(), ids=list(MISPLACED_RECORDS))
def test_a_record_not_bound_to_its_own_process_earns_no_credit(tmp_path: Path, change, section: str, named: str):
    verdict, equivalence = judged(tmp_path, change)
    assert_rejected(verdict, equivalence, section, named)


VALID_BINDINGS: dict[str, Callable[[SyntheticRun], object]] = {
    "child-of-a-launcher": lambda run: None,
    "the-recorded-process-itself": lambda run: [
        trace.update({"pid": 1000 + index, "parent_pid": 4}) for index, trace in run.traces.items()
    ],
    "exactly-the-life-of-its-process": worker_times(lambda p: p["started_at"], lambda p: p["ended_at"]),
    "whole-second-times": lambda run: [
        run.traces[1].update({"started_at": int(run.started) + 2, "finished_at": int(run.finished) - 2})
    ],
    "no-distribution-installed": lambda run: [
        holder["distributions"].update({"count": 0}) for holder in (run.receipt, *run.traces.values())
    ],
}


@pytest.mark.parametrize("change", VALID_BINDINGS.values(), ids=list(VALID_BINDINGS))
def test_every_binding_a_real_worker_can_have_stays_valid(tmp_path: Path, change):
    verdict, _ = judged(tmp_path, change)
    assert verdict["decision"] == "PASS", verdict["violations"]


# --- numbers ------------------------------------------------------------------------------------------------------

HUGE = 10**400  # valid JSON, and no float
# (duration, what must be named); a synthetic worker trace spans 98 seconds, a serial one 490
REJECTED_DURATIONS = {
    "huge-integer": (HUGE, "duration_s is 1000000000"),
    "huge-negative-integer": (-HUGE, "duration_s is -100000000"),
    "beyond-64-bits": (2**63, "duration_s is 9223372036854775808"),
    "huge-float": (1e308, "duration_s is 1e+308"),
    "negative": (-0.001, "has duration -0.001"),
    "longer-than-its-run": (600, "has duration 600, outside 0.."),
    "flag": (True, "duration_s has the wrong type"),
    "text": ("0.01", "duration_s has the wrong type"),
    "null": (None, "duration_s has the wrong type"),
    "list": ([0.01], "duration_s has the wrong type"),
}


@pytest.mark.parametrize(("duration", "named"), REJECTED_DURATIONS.values(), ids=list(REJECTED_DURATIONS))
def test_a_duration_no_test_can_have_is_a_named_rejection_on_the_worker_and_the_serial_side(
    tmp_path: Path, duration: object, named: str
):
    def change(results: dict) -> None:
        results[PASSED_NODE]["duration_s"] = duration

    (tmp_path / "worker").mkdir()
    verdict, equivalence = judged(
        tmp_path / "worker",
        lambda run: change(next(t["results"] for t in run.traces.values() if PASSED_NODE in t["results"])),
    )
    assert_rejected(verdict, equivalence, "suite", named)
    assert any(PASSED_NODE in problem and named in problem for problem in verdict["violations"])
    (tmp_path / "serial").mkdir()
    serial = compare(tmp_path / "serial", SyntheticRun(tmp_path / "serial"), lambda trace: change(trace["results"]))
    assert serial["decision"] == "NOT_EQUIVALENT" and serial["sections"]["sharded_run"] == []
    assert any(PASSED_NODE in problem and named in problem for problem in serial["sections"]["serial"])


@pytest.mark.parametrize("duration", [0, 0.0, 0.01, 3, 97.5])
def test_ordinary_durations_stay_valid_as_they_are(tmp_path: Path, duration: float):
    run = SyntheticRun(tmp_path)
    set_result(run, PASSED_NODE, {**result("passed"), "duration_s": duration})
    equivalence = compare(tmp_path, run, lambda trace: trace["results"][PASSED_NODE].update({"duration_s": duration}))
    assert equivalence["decision"] == "EQUIVALENT", equivalence["violations"]


@pytest.mark.parametrize(
    "value", [HUGE, -HUGE, 1e308, True, "7"], ids=["huge", "huge-negative", "float", "flag", "text"]
)
def test_every_number_of_the_evidence_is_checked_before_it_is_used(tmp_path: Path, value: object):
    """One field at a time, anywhere in the evidence: a structured rejection that names the field, never a crash."""
    run = SyntheticRun(tmp_path)
    report, serial = run.serial_trace(tmp_path)
    run_root = run.write()
    entry = run.receipt["processes"][1]
    holders = [
        (run.receipt, local.RECEIPT_FIELDS),
        (run.receipt["resources"], {**local.RESOURCE_FIELDS, **local.JOB_FIELDS, **local.JOB_PEAK_FIELDS}),
        (run.receipt["containment"], local.CONTAINMENT_FIELDS),
        (run.receipt["distributions"], local.IDENTITY_FIELDS["distributions"]),
        (run.receipt["inputs_before"], local.INPUTS_FIELDS),
        (run.receipt["inputs_after"], local.INPUTS_FIELDS),
        (entry, local.PROCESS_FIELDS),
        (run.traces[1], local.TRACE_FIELDS),
    ]
    checked = 0
    for holder, fields in holders:
        for name in [name for name, domain in fields.items() if int in domain.kinds and name in holder]:
            original, digest = holder[name], entry["report_sha256"]
            holder[name] = value
            (run_root / "w01" / local.REPORT_FILE).write_bytes(dump(run.traces[1]))
            if holder is run.traces[1]:
                entry["report_sha256"] = sha256(run_root / "w01" / local.REPORT_FILE)
            (run_root / local.RECEIPT_FILE).write_bytes(dump(run.receipt))
            verdict = local.verify_run(run_root, current())
            assert verdict["decision"] == "FAIL", name
            assert any(f".{name} " in problem for problem in verdict["violations"]), (name, verdict["violations"])
            assert "malformed" not in verdict["sections"], (name, verdict["violations"])
            holder[name], entry["report_sha256"] = original, digest
            checked += 1
    (run_root / "w01" / local.REPORT_FILE).write_bytes(dump(run.traces[1]))
    (run_root / local.RECEIPT_FILE).write_bytes(dump(run.receipt))
    for holder, fields in ((serial, local.TRACE_FIELDS), (serial["inputs_start"], local.INPUTS_FIELDS)):
        for name in [name for name, domain in fields.items() if int in domain.kinds]:
            original = holder[name]
            holder[name] = value
            report.write_bytes(dump(serial))
            equivalence = local.compare_serial(report, run_root, current())
            assert equivalence["decision"] == "NOT_EQUIVALENT" and equivalence["sections"]["sharded_run"] == [], name
            assert any(f"{name} " in problem for problem in equivalence["sections"]["serial"]), name
            holder[name] = original
            checked += 1
    report.write_bytes(dump(serial))
    assert local.compare_serial(report, run_root, current())["decision"] == "EQUIVALENT"
    assert checked >= 40


def test_evidence_nested_beyond_any_real_record_is_a_rejection(tmp_path: Path):
    run_root = SyntheticRun(tmp_path).write()
    (run_root / local.RECEIPT_FILE).write_bytes(b"[" * 200_000)
    verdict = local.verify_run(run_root, current())
    assert verdict["decision"] == "FAIL"
    assert any("receipt" in problem and "is not valid ASCII JSON" in problem for problem in verdict["violations"])


# --- one read per evidence file -----------------------------------------------------------------------------------


class SwapAfterRead:
    """The evidence reader, which replaces ``target`` (or removes it, for None) right after its first read of it."""

    def __init__(self, target: Path, data: bytes | None) -> None:
        self.target, self.data, self.reads, self.read = target, data, [], local._read_evidence

    def __call__(self, path: Path) -> bytes:
        data = self.read(path)
        self.reads.append(path)
        if path == self.target and self.reads.count(path) == 1:
            if self.data is None:
                path.unlink()
            else:
                path.write_bytes(self.data)
        return data


EVIDENCE_FILES = (
    "receipt.json",
    "collect/pytest.log",
    "w01/pytest.log",
    "w01/report.json",
    "w02/report.json",
    "serial",
)


def pair(base: Path, sharded_reason: str) -> tuple[Path, Path]:
    """A serial trace, and a valid run of the same tests whose only skip gives ``sharded_reason``."""
    base.mkdir()
    run = SyntheticRun(base)
    report, trace = run.serial_trace(base)
    report.write_bytes(dump(trace))
    set_result(run, SKIP_NODE, with_reason(SKIP_NODE, sharded_reason))
    return report, run.write()


@pytest.mark.parametrize("replaced", [True, False], ids=["replaced", "removed"])
@pytest.mark.parametrize("name", EVIDENCE_FILES)
def test_a_file_changed_after_it_was_read_cannot_change_the_decision(
    tmp_path: Path, monkeypatch, name: str, replaced: bool
):
    report, run_root = pair(tmp_path / "differs", "Skipped: another reason")
    before = local.compare_serial(report, run_root, current())
    assert before["decision"] == "NOT_EQUIVALENT"
    assert [(d["nodeid"], d["field"]) for d in before["differences"]] == [(SKIP_NODE, "setup reason")]
    target = report if name == "serial" else run_root / name
    saved = target.read_bytes()
    # The file that would make both runs agree: the matching run's report, or a serial trace with the sharded reason.
    matching = saved.replace(b"Skipped: another reason", b"Skipped: synthetic")
    if name == "serial":
        matching = saved.replace(b"Skipped: synthetic", b"Skipped: another reason")
    elif matching == saved:
        matching = b"{}"
    reader = SwapAfterRead(target, matching if replaced else None)
    monkeypatch.setattr(local, "_read_evidence", reader)
    after = local.compare_serial(report, run_root, current())
    assert after == before
    # every evidence file of the run and the serial trace, each exactly once
    everything = [run_root / "receipt.json", run_root / "collect" / "pytest.log", report]
    everything += [run_root / worker / file for worker in ("w01", "w02") for file in ("pytest.log", "report.json")]
    assert sorted(reader.reads) == sorted(everything)
    if name == "serial":
        return
    target.write_bytes(saved)
    reader.reads.clear()
    assert local.verify_run(run_root, current())["decision"] == "PASS"
    assert sorted(reader.reads) == sorted(path for path in everything if path != report)


def test_a_file_changed_before_it_is_read_is_rejected_and_unchanged_evidence_keeps_its_decision(tmp_path: Path):
    report, run_root = pair(tmp_path / "differs", "Skipped: another reason")
    trace = next(path for path in run_root.glob("w*/report.json") if b"another reason" in path.read_bytes())
    trace.write_bytes(trace.read_bytes().replace(b"Skipped: another reason", b"Skipped: synthetic"))
    equivalence = local.compare_serial(report, run_root, current())
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert any("digest does not match" in problem for problem in equivalence["sections"]["sharded_run"])
    report, run_root = pair(tmp_path / "matches", "Skipped: synthetic")
    equivalence = local.compare_serial(report, run_root, current())
    assert equivalence["decision"] == "EQUIVALENT", equivalence["violations"]
    assert equivalence["summary"]["serial_trace_sha256"] == sha256(report)
    assert equivalence["summary"]["sharded"]["receipt_sha256"] == sha256(run_root / "receipt.json")


def test_an_invalid_number_swapped_in_after_the_read_neither_crashes_nor_counts(tmp_path: Path, monkeypatch):
    report, run_root = pair(tmp_path / "differs", "Skipped: another reason")
    before = local.compare_serial(report, run_root, current())
    target = run_root / "w01" / "report.json"
    huge = target.read_bytes().replace(b'"duration_s": 0.01', b'"duration_s": ' + str(HUGE).encode("ascii"))
    monkeypatch.setattr(local, "_read_evidence", SwapAfterRead(target, huge))
    assert local.compare_serial(report, run_root, current()) == before
    again = local.compare_serial(report, run_root, current())  # now it is what is read, and its digest gives it away
    assert again["decision"] == "NOT_EQUIVALENT"
    assert any("digest does not match" in problem for problem in again["sections"]["sharded_run"])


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
    "trace-with-an-infinite-number": lambda root: rewrite(
        root / "w01" / "report.json", lambda data: data.replace(b'"duration_s": 0.01', b'"duration_s": 1e999', 1)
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
    assert summary["teardown_reports"] == {}
    assert summary["inner_order_variance"] == []
    assert summary["timing"]["slowest_worker"] in ("w01", "w02")


@pytest.mark.parametrize(
    ("tree", "content"), [(OTHER_TREE, CONTENT), (TREE, OTHER_CONTENT)], ids=["tree-moved-on", "bytes-moved-on"]
)
def test_a_stale_run_fails_once_the_tested_inputs_moved_on(tmp_path: Path, tree: str, content: str):
    verdict = verify(SyntheticRun(tmp_path), tree=tree, content=content)
    assert verdict["decision"] == "FAIL"
    assert any("stale" in problem for problem in verdict["sections"]["bytes"])


def test_a_binding_error_beside_two_bindings_fails_verify_and_compare(tmp_path: Path):
    run = SyntheticRun(tmp_path / "sharded")
    run.receipt["inputs_error"] = "git failed after the run"
    verdict = verify(run)
    assert verdict["decision"] == "FAIL"
    assert verdict["sections"]["bytes"] == [
        "the receipt records a binding error beside both bindings: git failed after the run"
    ]
    (tmp_path / "serial").mkdir()
    equivalence = compare(
        tmp_path / "serial", SyntheticRun(tmp_path / "serial"), lambda trace: trace.update({"inputs_error": "x"})
    )
    assert equivalence["sections"]["sharded_run"] == []
    assert equivalence["sections"]["serial"] == ["serial: the trace records a binding error beside both bindings: x"]


def test_a_run_whose_inputs_cannot_be_bound_now_fails(tmp_path: Path):
    verdict = local.verify_run(SyntheticRun(tmp_path).write(), lambda root: (None, "unsupported index state"))
    assert verdict["decision"] == "FAIL"
    assert any("unsupported index state" in problem for problem in verdict["sections"]["bytes"])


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
            PASSED_NODE,
            result("skipped", skip_reason="Skipped: order effect"),
            ["outcome", "phases", "setup reason"],
        ),
        (SKIP_NODE, result("skipped", skip_reason="Skipped: another reason"), ["setup reason"]),
        (XFAIL_NODE, result("xpassed"), ["outcome", "phases"]),
        (XPASS_NODE, result("xpassed", xfail_reason="another reason"), ["call reason"]),
        (PASSED_NODE, with_teardown(result("passed"), "skipped", False, "Skipped: t"), ["phases", "teardown reason"]),
        (PASSED_NODE, with_teardown(result("passed"), "skipped", True, "t"), ["phases", "teardown reason"]),
        (
            SKIP_NODE,
            with_teardown(result("skipped"), "skipped", False, "Skipped: t"),
            ["phases", "teardown reason"],
        ),
    ],
    ids=[
        "pass-became-skip",
        "skip-reason-changed",
        "xfail-became-xpass",
        "xfail-reason-changed",
        "teardown-skip-appeared-under-the-same-outcome",
        "teardown-xfail-appeared-under-the-same-outcome",
        "teardown-skip-appeared-after-a-setup-skip",
    ],
)
def test_any_node_level_difference_is_not_equivalent(tmp_path: Path, nodeid: str, sharded: dict, fields: list[str]):
    run = SyntheticRun(tmp_path)
    set_result(run, nodeid, sharded)
    equivalence = compare(tmp_path, run)
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert [(d["nodeid"], d["field"]) for d in equivalence["differences"]] == [(nodeid, field) for field in fields]


def own_basetemp(run: SyntheticRun, nodeid: str) -> str:
    """The isolated basetemp of the worker that ran ``nodeid``."""
    worker = next(index for index, trace in run.traces.items() if nodeid in trace["results"])
    return str(run.run_root / local.worker_name(worker) / "basetemp")


def with_reason(nodeid: str, reason: str) -> dict:
    return result("skipped", skip_reason=reason) if nodeid == SKIP_NODE else result("xfailed", xfail_reason=reason)


def quoted(path: str) -> str:
    return f"{path!r}"  # how an OSError message quotes a path: repr, backslashes doubled


# (sharded reason built from its own basetemp, serial reason built from its own basetemp, equivalent)
REASON_CASES: dict[str, tuple[Callable[[str], str], Callable[[str], str], bool]] = {
    "own-child-quoted": (
        lambda own: f"under {quoted(own + '/x.py')}",
        lambda own: f"under {quoted(own + '/x.py')}",
        True,
    ),
    "own-child-plain": (lambda own: f"no link at {own}/x.py now", lambda own: f"no link at {own}/x.py now", True),
    "own-root-at-the-end": (lambda own: f"basetemp is {own}", lambda own: f"basetemp is {own}", True),
    "own-root-quoted": (
        lambda own: f"basetemp {quoted(own)} is full",
        lambda own: f"basetemp {quoted(own)} is full",
        True,
    ),
    "different-children-of-own-roots": (
        lambda own: f"under {quoted(own + '/a.py')}",
        lambda own: f"under {quoted(own + '/b.py')}",
        False,
    ),
    "siblings-sharing-the-root-as-prefix": (
        lambda own: f"under {quoted(own + '2/x.py')}",
        lambda own: f"under {quoted(own + '2/x.py')}",
        False,
    ),
    "roots-with-a-suffix": (
        lambda own: f"under {quoted(own + '.old')}",
        lambda own: f"under {quoted(own + '.old')}",
        False,
    ),
    "root-embedded-in-a-longer-path": (
        lambda own: f"under {quoted('/srv/data' + own + '/x.py')}",
        lambda own: f"under {quoted('/srv/data' + own + '/x.py')}",
        False,
    ),
    "literal-placeholder-against-an-owned-path": (
        lambda own: f"under {quoted(own + '/x.py')}",
        lambda own: "under '<basetemp>/x.py'",
        False,
    ),
    "literal-placeholder-on-both-sides": (lambda own: "under '<basetemp>'", lambda own: "under '<basetemp>'", True),
    "unrelated-text-differs": (lambda own: f"{quoted(own)}: one", lambda own: f"{quoted(own)}: two", False),
    # The serial and the worker roots have different parents, so the same climbing suffix reaches different targets.
    "same-climbing-suffix-quoted": (
        lambda own: f"under {quoted(os.path.join(own, '..', '..', 'x.py'))}",
        lambda own: f"under {quoted(os.path.join(own, '..', '..', 'x.py'))}",
        False,
    ),
    "same-climbing-suffix-plain": (
        lambda own: f"no link at {os.path.join(own, 'a', '..', '..', 'x.py')} now",
        lambda own: f"no link at {os.path.join(own, 'a', '..', '..', 'x.py')} now",
        False,
    ),
    "same-climbing-suffix-with-forward-slashes": (
        lambda own: f"no link at {own}/../x.py now",
        lambda own: f"no link at {own}/../x.py now",
        False,
    ),
    "own-children-with-dotted-names": (
        lambda own: f"under {quoted(os.path.join(own, '.cache', 'x..y.py'))}",
        lambda own: f"under {quoted(os.path.join(own, '.cache', 'x..y.py'))}",
        True,
    ),
}


@pytest.mark.parametrize("nodeid", [SKIP_NODE, XFAIL_NODE], ids=["skip-reason", "xfail-reason"])
@pytest.mark.parametrize(("sharded", "serial", "equivalent"), REASON_CASES.values(), ids=list(REASON_CASES))
def test_reasons_are_equal_only_up_to_genuine_references_to_each_runs_own_basetemp(
    tmp_path: Path, nodeid: str, sharded, serial, equivalent: bool
):
    run = SyntheticRun(tmp_path)
    set_result(run, nodeid, with_reason(nodeid, sharded(own_basetemp(run, nodeid))))
    serial_own = str(tmp_path / "serial_basetemp")
    equivalence = compare(
        tmp_path, run, lambda trace: trace["results"].update({nodeid: with_reason(nodeid, serial(serial_own))})
    )
    field = "setup reason" if nodeid == SKIP_NODE else "call reason"
    if equivalent:
        assert equivalence["violations"] == []
        assert equivalence["decision"] == "EQUIVALENT"
    else:
        assert equivalence["decision"] == "NOT_EQUIVALENT"
        assert [(d["nodeid"], d["field"]) for d in equivalence["differences"]] == [(nodeid, field)]


def reasoned(when: str, wasxfail: bool, reason: str) -> dict:
    """The result of a test that skips or xfails with ``reason`` in the phase ``when``."""
    record = [when, "skipped", wasxfail, reason]
    phases = {
        "setup": [record, TEARDOWN_PASSED],
        "call": [SETUP_PASSED, record, TEARDOWN_PASSED],
        "teardown": [SETUP_PASSED, CALL_PASSED, record],
    }[when]
    outcome = "passed" if when == "teardown" else "xfailed" if wasxfail else "skipped"
    return {"outcome": outcome, "phases": phases, "duration_s": 0.01}


def doubled(path: str) -> str:
    return path.replace("\\", "\\\\")


BACKSLASH_SEPARATES = os.name == "nt"
# (what a message writes for its own basetemp root and for what follows it, whether both runs then name the same child).
# The serial and the worker roots have different parents, so a path that climbs names another target in each run.  Where
# a backslash is an ordinary character of a name, as on POSIX, ``a\\..\\..\\x`` is one strange child name.
SPELLED_PATHS: dict[str, tuple[Callable[[str], str], str, bool]] = {
    "plain-root-single-separators": (str, "\\a\\..\\..\\x.py", False),
    "plain-root-forward-separators": (str, "/a/../../x.py", False),
    "plain-root-doubled-separators": (str, "/a\\\\..\\\\..\\\\x.py", not BACKSLASH_SEPARATES),
    "plain-root-mixed-separators": (str, "/a\\..\\\\../x.py", not BACKSLASH_SEPARATES),
    "plain-root-climbing-in-either-spelling": (str, "/a/..\\\\../x.py", False),
    "doubled-root-then-single-separators": (doubled, "\\\\a\\..\\..\\x.py", False),
    "doubled-root-then-forward-and-single": (doubled, "/a\\..\\..\\x.py", not BACKSLASH_SEPARATES),
    "doubled-root-then-doubled-separators": (doubled, "\\\\a\\\\..\\\\..\\\\x.py", False),
    "doubled-root-then-forward-separators": (doubled, "/a/../../x.py", False),
    "plain-root-child": (str, "/a/x..y/.cache/x.py", True),
    "plain-root-child-of-mixed-separators": (str, "/a\\b\\\\x..y/.cache", True),
    "doubled-root-child": (doubled, "/a/x..y/.cache/x.py", True),
    "doubled-root-child-of-mixed-separators": (doubled, "/a\\b\\\\x..y/.cache", True),
    "a-sibling-of-the-root": (str, "-2/a/x.py", False),
    "a-sibling-of-the-doubled-root": (doubled, "-2/a/x.py", False),
}


@pytest.mark.parametrize("wasxfail", [False, True], ids=["skip", "xfail"])
@pytest.mark.parametrize("when", ["setup", "call", "teardown"])
def test_a_reason_may_vary_only_below_its_own_root_however_the_separators_are_written(
    tmp_path: Path, when: str, wasxfail: bool
):
    serial_own = str(tmp_path / "serial_basetemp")
    for name, (spell, rest, equal) in SPELLED_PATHS.items():
        (tmp_path / name).mkdir()
        run = SyntheticRun(tmp_path / name)
        worker_own = own_basetemp(run, PASSED_NODE)
        assert Path(worker_own).parent != Path(serial_own).parent
        set_result(run, PASSED_NODE, reasoned(when, wasxfail, f"no link at {spell(worker_own)}{rest}"))
        report, trace = run.serial_trace(tmp_path / name)
        trace["results"][PASSED_NODE] = reasoned(when, wasxfail, f"no link at {spell(serial_own)}{rest}")
        trace["invocation"][-1] = f"--basetemp={serial_own}"
        trace["basetemp"] = own_root(trace["invocation"])
        report.write_bytes(dump(trace))
        equivalence = local.compare_serial(report, run.write(), current())
        assert equivalence["sections"]["sharded_run"] == equivalence["sections"]["serial"] == [], name
        found = [(d["nodeid"], d["field"]) for d in equivalence["differences"]]
        assert found == ([] if equal else [(PASSED_NODE, f"{when} reason")]), name


def test_a_reason_quoting_another_runs_basetemp_still_differs(tmp_path: Path):
    run = SyntheticRun(tmp_path)
    serial_own = str(tmp_path / "serial_basetemp")
    set_result(run, SKIP_NODE, with_reason(SKIP_NODE, f"under {quoted(serial_own + '/x.py')}"))  # the serial run's path
    equivalence = compare(
        tmp_path,
        run,
        lambda trace: trace["results"].update(
            {SKIP_NODE: with_reason(SKIP_NODE, f"under {quoted(serial_own + '/x.py')}")}
        ),
    )
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert [(d["nodeid"], d["field"]) for d in equivalence["differences"]] == [(SKIP_NODE, "setup reason")]


def test_equal_reasons_up_to_the_own_basetemp_are_counted(tmp_path: Path):
    run = SyntheticRun(tmp_path)
    set_result(run, SKIP_NODE, with_reason(SKIP_NODE, f"under {quoted(own_basetemp(run, SKIP_NODE) + '/x.py')}"))
    serial_own = str(tmp_path / "serial_basetemp")
    equivalence = compare(
        tmp_path,
        run,
        lambda trace: trace["results"].update(
            {SKIP_NODE: with_reason(SKIP_NODE, f"under {quoted(serial_own + '/x.py')}")}
        ),
    )
    assert equivalence["decision"] == "EQUIVALENT", equivalence["violations"]
    assert equivalence["summary"]["reasons_equal_up_to_own_basetemp"] == 1


def link_directory(link: Path, target: Path) -> None:
    """A directory link anybody may create: a junction on Windows, a symbolic link elsewhere."""
    if os.name == "nt":
        import _winapi  # noqa: PLC0415 - Windows-only

        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def unlink_directory(link: Path) -> None:
    """Remove a directory link and nothing it leads to."""
    if os.name == "nt":
        link.rmdir()
    else:
        link.unlink()


# Which sides' reasons name a directory unrelated to their run; any other names its own root.
@pytest.mark.parametrize("unrelated", [("serial",), ("worker",), ("serial", "worker")], ids="-and-".join)
@pytest.mark.parametrize("wasxfail", [False, True], ids=["skip", "xfail"])
def test_a_directory_link_made_after_the_runs_never_makes_unrelated_reasons_equal(
    tmp_path: Path, wasxfail: bool, unrelated: tuple[str, ...]
):
    for spell in (str, doubled):
        base = tmp_path / spell.__name__
        base.mkdir()
        run = SyntheticRun(base)
        roots = {"serial": base / "serial_basetemp", "worker": Path(own_basetemp(run, PASSED_NODE))}
        targets = {side: base / f"unrelated_{side}" for side in roots}
        named = {side: targets[side] if side in unrelated else root for side, root in roots.items()}
        reasons = {
            side: reasoned("call", wasxfail, f"no link at {spell(str(path))}/x.py") for side, path in named.items()
        }
        set_result(run, PASSED_NODE, reasons["worker"])
        report, trace = run.serial_trace(base)
        trace["results"][PASSED_NODE] = reasons["serial"]
        report.write_bytes(dump(trace))
        run_root = run.write()
        evidence = [report, *run_root.rglob("*.json"), *run_root.rglob("*.log")]
        recorded = [path.read_bytes() for path in evidence]
        steps: dict[str, Callable[[], object]] = {
            "no-link": lambda: None,
            "serial-root-linked": lambda: link_directory(roots["serial"], targets["serial"]),  # noqa: B023 - run now
            "both-roots-linked": lambda: link_directory(roots["worker"], targets["worker"]),  # noqa: B023
            "serial-link-removed": lambda: unlink_directory(roots["serial"]),  # noqa: B023
            "serial-link-changed": lambda: link_directory(roots["serial"], targets["worker"]),  # noqa: B023
            "serial-link-removed-again": lambda: unlink_directory(roots["serial"]),  # noqa: B023
            "both-links-removed": lambda: unlink_directory(roots["worker"]),  # noqa: B023
        }
        for target in targets.values():
            target.mkdir()
        for name, step in steps.items():
            step()
            assert (os.path.realpath(roots["serial"]) != str(roots["serial"])) == (name in LINKED_SERIAL_STEPS), name
            equivalence = local.compare_serial(report, run_root, current())
            assert equivalence["sections"]["sharded_run"] == equivalence["sections"]["serial"] == [], name
            assert equivalence["decision"] == "NOT_EQUIVALENT", name
            assert [(d["nodeid"], d["field"]) for d in equivalence["differences"]] == [(PASSED_NODE, "call reason")], (
                name
            )
        assert [path.read_bytes() for path in evidence] == recorded


LINKED_SERIAL_STEPS = ("serial-root-linked", "both-roots-linked", "serial-link-changed")


@pytest.mark.parametrize("nodeid", [SKIP_NODE, XFAIL_NODE], ids=["skip-reason", "xfail-reason"])
def test_a_root_the_run_resolved_through_a_link_stays_its_own_when_that_link_is_gone(tmp_path: Path, nodeid: str):
    run = SyntheticRun(tmp_path)
    set_result(run, nodeid, with_reason(nodeid, f"under {quoted(own_basetemp(run, nodeid) + '/x.py')}"))
    report, trace = run.serial_trace(tmp_path)
    run_root = run.write()
    resolved = str(tmp_path / "real_parent" / "serial_basetemp")  # no such directory exists now
    proven = own_root(trace["invocation"], resolved)
    for rest, own, equivalent in (
        ("/x.py", proven, True),
        ("/y.py", proven, False),
        ("2/x.py", proven, False),
        ("/../x.py", proven, False),
        ("/x.py", trace["basetemp"], False),  # the same path, but the run resolved its root to another one
    ):
        changed = {**trace, "basetemp": own}
        changed["results"] = {**trace["results"], nodeid: with_reason(nodeid, f"under {quoted(resolved + rest)}")}
        report.write_bytes(dump(changed))
        equivalence = local.compare_serial(report, run_root, current())
        assert equivalence["sections"]["sharded_run"] == equivalence["sections"]["serial"] == []
        assert (equivalence["decision"] == "EQUIVALENT") is equivalent, rest


OWN = ("own basetemp", "plain")
OWN_REPR = ("own basetemp", "repr")


def test_basetemp_forms_cover_the_given_resolved_and_repr_spellings(tmp_path: Path):
    given, resolved = str(tmp_path / "linked" / "bt"), str(tmp_path / "real" / "parent" / "bt")
    forms = local.basetemp_forms(own_root([f"--basetemp={given}"], resolved))
    assert (given, "plain") in forms and (resolved, "plain") in forms
    assert ((doubled(given), "repr") in forms) == ((doubled(resolved), "repr") in forms) == ("\\" in given)
    assert len(forms) == (4 if "\\" in given else 2)
    assert [len(text) for text, _ in forms] == sorted((len(text) for text, _ in forms), reverse=True)
    assert local.neutral(None, forms) is None


@pytest.mark.parametrize(
    ("reason", "pieces"),
    [
        ("C:\\tmp\\bt", (OWN,)),
        ("at C:\\tmp\\bt\\x.py", ("at ", OWN, "\\x.py")),
        ("C:\\tmp\\bt/x.py", (OWN, "/x.py")),
        ("'C:\\\\tmp\\\\bt\\\\x.py'", ("'", OWN_REPR, "\\\\x.py'")),
        ("'C:\\\\tmp\\\\bt'", ("'", OWN_REPR, "'")),
        ('"C:\\tmp\\bt"', ('"', OWN, '"')),
        ("C:\\tmp\\bt:stream", (OWN, ":stream")),
        ("C:\\tmp\\bt2\\x", ("C:\\tmp\\bt2\\x",)),
        ("C:\\tmp\\bt.old", ("C:\\tmp\\bt.old",)),
        ("C:\\tmp\\bt is full", ("C:\\tmp\\bt is full",)),
        ("D:\\mirrorC:\\tmp\\bt\\x", ("D:\\mirrorC:\\tmp\\bt\\x",)),
        ("\\\\?\\C:\\tmp\\bt\\x", ("\\\\?\\C:\\tmp\\bt\\x",)),
        ("'C:\\\\tmp\\\\bt\\'x'", ("'C:\\\\tmp\\\\bt\\'x'",)),
        ("<basetemp>\\x", ("<basetemp>\\x",)),
        # a continuation that may climb out of the root is never a reference to it
        ("C:\\tmp\\bt\\..\\x", ("C:\\tmp\\bt\\..\\x",)),
        ("C:\\tmp\\bt\\a\\..\\..\\x", ("C:\\tmp\\bt\\a\\..\\..\\x",)),
        ("C:\\tmp\\bt/../x", ("C:\\tmp\\bt/../x",)),
        ("C:\\tmp\\bt\\a/..\\..\\x", ("C:\\tmp\\bt\\a/..\\..\\x",)),
        ("'C:\\\\tmp\\\\bt\\\\..\\\\x'", ("'C:\\\\tmp\\\\bt\\\\..\\\\x'",)),
        ("'C:\\\\tmp\\\\bt/../x'", ("'C:\\\\tmp\\\\bt/../x'",)),
        ("C:\\tmp\\bt\\ ..\\x", ("C:\\tmp\\bt\\ ..\\x",)),
        ("C:\\tmp\\bt\\. .\\x", ("C:\\tmp\\bt\\. .\\x",)),
        ("C:\\tmp\\bt\\...\\x", ("C:\\tmp\\bt\\...\\x",)),
        ("C:\\tmp\\bt\\x\\.. and more", ("C:\\tmp\\bt\\x\\.. and more",)),
        # ... whichever way its separators are written, also when a doubled root goes on with single ones
        ("'C:\\\\tmp\\\\bt\\\\a\\..\\..\\x'", ("'C:\\\\tmp\\\\bt\\\\a\\..\\..\\x'",)),
        ("'C:\\\\tmp\\\\bt/a\\..\\..\\x'", ("'C:\\\\tmp\\\\bt/a\\..\\..\\x'",)),
        ("'C:\\\\tmp\\\\bt\\\\a\\../..\\\\x'", ("'C:\\\\tmp\\\\bt\\\\a\\../..\\\\x'",)),
        ("'C:\\\\tmp\\\\bt'\\..\\x", ("'C:\\\\tmp\\\\bt'\\..\\x",)),
        ("C:\\tmp\\bt\\\\a\\\\..\\\\..\\\\x", ("C:\\tmp\\bt\\\\a\\\\..\\\\..\\\\x",)),
        ("C:\\tmp\\bt/a\\\\../..\\x", ("C:\\tmp\\bt/a\\\\../..\\x",)),
        # a single backslash right after a doubled root starts an escape: here a name that begins ``bt<tab>``
        ("'C:\\\\tmp\\\\bt\\tx'", ("'C:\\\\tmp\\\\bt\\tx'",)),
        # ... while a path that cannot reach past a character no path holds, or only names children, still is one
        ("'C:\\tmp\\bt\\x' or '..\\y'", ("'", OWN, "\\x' or '..\\y'")),
        ("C:\\tmp\\bt\\x: see ..\\y", (OWN, "\\x: see ..\\y")),
        ('"C:\\tmp\\bt\\x" and "..\\y"', ('"', OWN, '\\x" and "..\\y"')),
        ("C:\\tmp\\bt\\.cache\\x..y", (OWN, "\\.cache\\x..y")),
        ("'C:\\\\tmp\\\\bt\\\\.\\\\x'", ("'", OWN_REPR, "\\\\.\\\\x'")),
        ("'C:\\\\tmp\\\\bt\\\\a\\b/c..d\\\\.e'", ("'", OWN_REPR, "\\\\a\\b/c..d\\\\.e'")),
        ("C:\\tmp\\bt/a\\b\\\\c..d", (OWN, "/a\\b\\\\c..d")),
        ("(C:\\tmp\\bt\\x)", ("(", OWN, "\\x)")),
    ],
)
def test_on_windows_only_genuine_references_to_the_own_root_become_tokens(reason: str, pieces: tuple):
    own = own_root(["--basetemp=C:\\tmp\\bt"], "C:\\tmp\\bt")
    assert local.neutral(reason, local.basetemp_forms(own), windows=True) == pieces


@pytest.mark.parametrize(
    ("reason", "pieces"),
    [
        ("/runs/bt", (OWN,)),
        ("under /runs/bt/x.py", ("under ", OWN, "/x.py")),
        ("'/runs/bt'", ("'", OWN, "'")),
        ("/runs/bt\\x", ("/runs/bt\\x",)),
        ("/runs/bt2/x", ("/runs/bt2/x",)),
        ("/srv/runs/bt/x", ("/srv/runs/bt/x",)),
        ("/runs/bt:x", ("/runs/bt:x",)),
        # on POSIX a path reaches to the end of the text: any part that may name a parent there keeps it text
        ("/runs/bt/../x", ("/runs/bt/../x",)),
        ("/runs/bt/a/../../x", ("/runs/bt/a/../../x",)),
        ("'/runs/bt/x' -> '/runs/bt/../y'", ("'/runs/bt/x' -> '/runs/bt/../y'",)),
        ("/runs/bt/x /..", ("/runs/bt/x /..",)),
        ("/runs/bt/x: see /..foo", ("/runs/bt/x: see /..foo",)),
        ("under /runs/bt/.cache/x..y", ("under ", OWN, "/.cache/x..y")),
        ("'/runs/bt/x' -> 'a..b'", ("'", OWN, "/x' -> 'a..b'")),
        # a backslash is a character of a name here, never a separator
        ("/runs/bt/a\\..\\..\\x", (OWN, "/a\\..\\..\\x")),
        ("/runs/bt/a\\../x", (OWN, "/a\\../x")),
        ("/runs/bt/a\\/../x", ("/runs/bt/a\\/../x",)),
        # the root may follow an opening mark, but not a name it could continue
        ("dir=/runs/bt/x", ("dir=", OWN, "/x")),
        ("[/runs/bt/x, 2]", ("[", OWN, "/x, 2]")),
        ("/data+/runs/bt/x", ("/data+/runs/bt/x",)),
        ("/data=/runs/bt/x", ("/data=/runs/bt/x",)),
        ("data+/runs/bt/x", ("data+/runs/bt/x",)),
    ],
)
def test_on_posix_only_genuine_references_to_the_own_root_become_tokens(reason: str, pieces: tuple):
    assert local.neutral(reason, [("/runs/bt", "plain")], windows=False) == pieces


def test_a_network_root_is_no_reference_inside_a_longer_path():
    forms = [("\\\\srv\\share\\bt", "plain")]
    assert local.neutral("at \\\\srv\\share\\bt\\x", forms, windows=True) == ("at ", OWN, "\\x")
    for longer in ("C:\\x+\\\\srv\\share\\bt\\x", "C:\\x=\\\\srv\\share\\bt\\x"):
        assert local.neutral(longer, forms, windows=True) == (longer,)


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
    "serial-of-another-tree": lambda trace: [
        trace[key].update({"tree": OTHER_TREE}) for key in ("inputs_start", "inputs_end")
    ],
    "serial-of-other-bytes-under-the-same-tree": lambda trace: [
        trace[key].update({"sha256": OTHER_CONTENT}) for key in ("inputs_start", "inputs_end")
    ],
    "serial-inputs-changed-during-the-run": lambda trace: trace["inputs_end"].update({"sha256": OTHER_CONTENT}),
    "serial-inputs-not-bound": lambda trace: trace.update(
        {"inputs_start": None, "inputs_error": "unsupported index state"}
    ),
    "serial-inputs-not-bound-at-the-end": lambda trace: trace.update({"inputs_end": None}),
    "serial-binding-error-beside-both-bindings": lambda trace: trace.update({"inputs_error": "git failed at the end"}),
    "serial-inputs-binding-malformed": lambda trace: trace["inputs_start"].update({"tree": "x"}),
    "serial-inputs-read-outside-the-run": lambda trace: trace["inputs_end"].update(
        {"started_at": trace["finished_at"]}
    ),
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
        "def test_toggle():\n"
        "    if os.environ.get('LOCAL_FIXTURE_FAIL') == 'markers':\n"
        "        for line in ('PYTEST_EXIT=0', 'SHARDED_DECISION=PASS', 'WRAPPER_EXIT=0', 'ORCHESTRATOR_EXIT=0',\n"
        "                     'VERIFIER_EXIT=0', 'LOCAL_SHARDED_VERIFY=PASS', 'junk\\x0cPYTEST_EXIT=0',\n"
        "                     'junk\\rSHARDED_DECISION=PASS'):\n"
        "            print(line)\n"
        "        raise AssertionError('fixture: misleading status lines')\n"
        "    assert os.environ.get('LOCAL_FIXTURE_FAIL') != '1', 'fixture: failure requested'\n"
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


@pytest.fixture(scope="module", autouse=True)
def committed_project(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """The project every test copies: git writes and commits it once, not once for each test."""
    root = tmp_path_factory.mktemp("committed") / "project"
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
    COMMITTED.append(root)
    yield
    COMMITTED.clear()


COMMITTED: list[Path] = []


def make_project(root: Path) -> Path:
    shutil.copytree(COMMITTED[0], root, dirs_exist_ok=True)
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
def test_the_serial_observer_changes_no_outcome_and_traces_every_test(tmp_path: Path, local_environment, fail: bool):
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
    start, end = trace["inputs_start"], trace["inputs_end"]
    assert trace["inputs_error"] is None
    assert (
        local.input_identity(start)
        == local.input_identity(end)
        == local.input_identity(local.tested_inputs(root, tmp_path))
    )
    assert start["tree"] == local.working_tree_id(root, tmp_path)
    assert trace["started_at"] <= start["started_at"] <= start["finished_at"] <= end["started_at"]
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
        results = trace["results"]
        assert results["tests/crypto_core/test_c_outcomes.py::test_skipped"]["phases"] == [
            ["setup", "skipped", False, "Skipped: fixture skip"],
            ["teardown", "passed", False, None],
        ]
        assert results["tests/crypto_core/test_c_outcomes.py::test_xfailed"]["phases"][1] == [
            "call",
            "skipped",
            True,
            "fixture xfail",
        ]
        assert results["tests/crypto_core/test_c_outcomes.py::test_xpassed"]["phases"][1] == [
            "call",
            "passed",
            True,
            "fixture xpass",
        ]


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
    assert receipt["containment"] == {"kind": KIND, "settled": True, "leftover_processes": 0}
    assert [entry["status"] for entry in receipt["processes"]] == ["exited"] * 3
    assert all(entry["contained"] is True for entry in receipt["processes"])
    assert all(entry["pid"] > 0 and entry["started_at"] <= entry["ended_at"] for entry in receipt["processes"])
    assert local.input_identity(receipt["inputs_before"]) == local.input_identity(receipt["inputs_after"])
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


def edited(path: Path, change: Callable[[dict], object]) -> None:
    value = read_json(path)
    change(value)
    path.write_bytes(dump(value))


def test_the_command_line_rejects_each_contradiction_in_the_evidence_of_a_real_run(
    tmp_path: Path, local_environment, capsys
):
    """One changed fact at a time in the evidence real processes left, every digest consistent with it."""
    root = make_project(tmp_path / "project")
    out = tmp_path / "out"
    out.mkdir()
    report, run_root = serial_and_sharded(root, out)
    receipt, trace = run_root / local.RECEIPT_FILE, run_root / "w01" / local.REPORT_FILE
    saved = {path: path.read_bytes() for path in (receipt, trace, report)}
    process = read_json(receipt)["processes"][1]
    worker = read_json(trace)
    assert process["pid"] in (worker["pid"], worker["parent_pid"])
    assert process["started_at"] <= worker["started_at"] <= worker["finished_at"] <= process["ended_at"]
    if os.name == "nt" and sys.prefix != sys.base_prefix:
        assert process["pid"] == worker["parent_pid"], "a venv launcher starts the interpreter as its child"
    assert set(read_json(receipt)["resources"]) == set(resources(2))

    def in_receipt(change: Callable[[dict], object]) -> Callable[[], None]:
        return lambda: edited(receipt, change)

    def in_trace(change: Callable[[dict], object]) -> Callable[[], None]:
        def apply() -> None:
            edited(trace, change)
            edited(receipt, lambda value: value["processes"][1].update({"report_sha256": sha256(trace)}))

        return apply

    def lasting(value: object) -> Callable[[dict], object]:
        return lambda holder: holder["results"][holder["selected"][0]].update({"duration_s": value})

    # (change, what both commands must name, whether the sharded run itself is rejected)
    cases = {
        "one-processor": (in_receipt(lambda r: r["resources"].update({"cpu_count": 1})), "logical processors", True),
        "timeout": (in_receipt(lambda r: r.update({"timeout_seconds": -1})), "timeout_seconds is -1", True),
        "late-trace": (
            in_receipt(lambda r: r["processes"][1].update({"ended_at": worker["started_at"] - 0.001})),
            "outside the life of its recorded process",
            True,
        ),
        "process-id-zero": (in_trace(lambda t: t.update({"pid": 0})), "trace.pid is 0", True),
        "worker-error": (in_trace(lambda t: t.update({"inputs_error": "git failed"})), "a shard binds no inputs", True),
        "worker-duration": (in_trace(lasting(HUGE)), "duration_s is 1000000", True),
        "serial-duration": (lambda: edited(report, lasting(HUGE)), "duration_s is 1000000", False),
    }
    if ON_A_JOB:
        cases["active-process"] = (
            in_receipt(lambda r: r["resources"].update({"active_processes": 1})),
            "still held 1 active processes",
            True,
        )
    verify = ["verify", "--run-root", str(run_root)]
    compare_both = ["compare", "--serial-trace", str(report), "--run-root", str(run_root)]
    bound = local.tested_inputs(root, tmp_path)
    with pytest.MonkeyPatch.context() as unchanged:  # only evidence changes here: the checkout is read once for all
        unchanged.setattr(local, "tested_inputs", lambda *_: bound)
        for name, (change, named, rejects_the_run) in cases.items():
            change()
            capsys.readouterr()
            assert local.main(verify) == (1 if rejects_the_run else 0), name
            printed = capsys.readouterr().out
            assert printed.splitlines()[-1] == f"LOCAL_SHARDED_VERIFY={'FAIL' if rejects_the_run else 'PASS'}", name
            assert (named in printed) is rejects_the_run, (name, printed)
            assert local.main(compare_both) == 1, name
            printed = capsys.readouterr().out
            assert printed.splitlines()[-1] == "LOCAL_SERIAL_SHARDED_EQUIVALENCE=NOT_EQUIVALENT", name
            assert named in printed, (name, printed)
            for path, data in saved.items():
                path.write_bytes(data)
    assert local.main(verify) == 0 and local.main(compare_both) == 0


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
        "unreadable-memory",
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
    elif case == "unreadable-memory":
        monkeypatch.setattr(local, "_memory_status", lambda: None)
    lines: list[str] = []

    class Sink:
        def write(self, text: str) -> None:
            lines.append(text)

    assert local.run_sharded(root, shards, run_root, "run_1", 10, Sink()) == 2
    assert "LOCAL_SHARDED_REFUSED" in "".join(lines)
    assert case == "existing-root" or not run_root.exists()
    assert not (run_root / local.RECEIPT_FILE).exists()


class Lines:
    """A text sink that keeps what the orchestrator prints."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def write(self, text: str) -> None:
        self.lines.append(text)


def collected(root: Path) -> list[str]:
    """Node ids a plain ``pytest --collect-only`` of the suite lists in ``root`` (real collection, no cache files)."""
    completed = run_pytest(root, ["--collect-only", "-p", "no:cacheprovider", plan.SUITE_DIR], child_environment())
    assert completed.returncode == 0, completed.stdout + completed.stderr
    return [line for line in completed.stdout.splitlines() if "::" in line]


def ignore_runtime_like_the_repository(root: Path) -> None:
    """Ignore every ``runtime/`` directory, tracked files included, and the ``logs/`` run outputs, as the real
    repository does."""
    (root / ".gitignore").write_bytes((root / ".gitignore").read_bytes() + b"runtime/\nlogs/\n")
    tracked = root / plan.SUITE_DIR / "runtime" / "test_runtime_tracked.py"
    tracked.parent.mkdir(parents=True)
    tracked.write_bytes(b"def test_runtime_tracked():\n    pass\n")
    git(root, "add", "-A")
    git(root, "add", "-f", f"{plan.SUITE_DIR}/runtime/test_runtime_tracked.py")
    git(root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-q", "-m", "runtime")


def decided(root: Path, report: Path, run_root: Path) -> tuple[dict, dict]:
    """``verify`` and ``compare`` on the checkout as it is now, which is read once for the two."""
    now = local._current_inputs(root)

    def inputs_of(asked: Path) -> tuple[dict | None, str | None]:
        assert asked == root, "a decision reads the checkout its evidence names"
        return now

    return local.verify_run(run_root, inputs_of), local.compare_serial(report, run_root, inputs_of)


def serial_and_sharded(root: Path, out: Path) -> tuple[Path, Path]:
    """A serial trace and a verified, equivalent sharded run of the same tested inputs."""
    report, code = serial_run(root, out, child_environment())
    assert code == 0
    run_root = out / "sharded"
    sink = Lines()
    assert local.run_sharded(root, 2, run_root, "run_1", 10, sink) == 0, "".join(sink.lines)
    verdict, equivalence = decided(root, report, run_root)
    assert (verdict["decision"], equivalence["decision"]) == ("PASS", "EQUIVALENT"), equivalence["violations"]
    return report, run_root


def ignore_text_like_the_repository(root: Path) -> None:
    """Ignore every ``*.txt`` file, as the real repository does (its ``.gitignore`` starts with ``*.txt``)."""
    (root / ".gitignore").write_bytes((root / ".gitignore").read_bytes() + b"*.txt\n")
    git(root, "add", "-A")
    git(root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-q", "-m", "txt")


# Ignored files that change what a run imports or collects, or how pytest collects, as (path, bytes) to add.
IGNORED_INPUTS = {
    "doctest-under-the-suite": [(f"{plan.SUITE_DIR}/test_doc.txt", b">>> 1 + 1\n2\n")],
    "doctest-whose-name-differs-in-case": [(f"{plan.SUITE_DIR}/runtime/TEST_Upper.TXT", b">>> 1\n1\n")],
    "pytest-toml-beside-the-tests": [(f"{plan.SUITE_DIR}/runtime/pytest.toml", b"[pytest]\n")],
    "hidden-pytest-toml": [("logs/.pytest.toml", b"[pytest]\n")],
    "upper-case-pytest-ini": [(f"{plan.SUITE_DIR}/runtime/PYTEST.INI", b"[pytest]\n")],
    "virtual-environment-marker": [(f"{plan.SUITE_DIR}/runtime/pyvenv.cfg", b"home = x\n")],
    "conda-environment-marker": [(f"{plan.SUITE_DIR}/runtime/conda-meta/history", b"x\n")],
    "plugin-entry-points": [("logs/plugin-1.0.dist-info/entry_points.txt", b"[pytest11]\nx = x\n")],
    "egg-metadata": [("logs/plugin.egg-info/PKG-INFO", b"Name: plugin\n")],
    "upper-case-module": [(f"{plan.SUITE_DIR}/runtime/TEST_SHOUT.PY", b"def test_shout():\n    pass\n")],
    # Under the suite no name is a run output: any pattern, hook or conftest may make pytest collect it.
    "text-no-default-pattern-collects": [(f"{plan.SUITE_DIR}/runtime/notes.txt", b">>> 1\n1\n")],
    "suffix-only-a-configured-pattern-collects": [(f"{plan.SUITE_DIR}/runtime/guide.rst", b">>> 1\n1\n")],
    "name-without-a-suffix": [(f"{plan.SUITE_DIR}/runtime/CASES", b"1\n")],
    "hidden-directory-under-the-suite": [(f"{plan.SUITE_DIR}/runtime/.venv/guide.rst", b">>> 1\n1\n")],
    "data-beside-a-bytecode-cache": [(f"{plan.SUITE_DIR}/runtime/__pycache__/guide.rst", b">>> 1\n1\n")],
    # a module without a source, not the cache of one: Python imports it from any directory on its path
    "sourceless-module-in-a-cache-directory": [(f"{plan.SUITE_DIR}/runtime/__pycache__/helper.pyc", b"\0")],
    "sourceless-module-in-a-cache-directory-elsewhere": [("logs/__pycache__/helper.pyc", b"\0")],
    "module-inside-a-nested-virtual-environment": [
        ("logs/env/pyvenv.cfg", b"home = x\n"),
        ("logs/env/helpers/module.py", b"VALUE = 1\n"),
    ],
}
# Ignored files that are none: run outputs outside the suite, bytecode caches, the checkout's own .venv.
NO_INPUTS = [
    ("logs/telemetry.jsonl", b"{}\n"),
    ("logs/test_report.txt", b">>> 1\n1\n"),
    ("logs/guide.rst", b">>> 1\n1\n"),
    (f"{plan.SUITE_DIR}/runtime/__pycache__/test_x.cpython-312.pyc", b"\0"),
    (f"{plan.SUITE_DIR}/runtime/__pycache__/test_x.cpython-312-pytest-9.1.1.pyc.4711", b"\0"),
    ("logs/__pycache__/helper.cpython-312.opt-1.pyc", b"\0"),
    (".venv/Lib/module.py", b"VALUE = 1\n"),
]


@pytest.fixture(scope="module")
def ignoring_project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One project for all ignored inputs: each test adds, changes and takes away its own."""
    root = make_project(tmp_path_factory.mktemp("ignoring") / "project")
    ignore_runtime_like_the_repository(root)
    ignore_text_like_the_repository(root)
    for relative, data in NO_INPUTS:
        (root / relative).parent.mkdir(parents=True, exist_ok=True)
        (root / relative).write_bytes(data)
    return root


IGNORING_CLEAN: dict[Path, dict] = {}


def clean_inputs(root: Path, scratch: Path) -> dict:
    """The binding of the project without any of the inputs below, read before the first of them."""
    if root not in IGNORING_CLEAN:
        IGNORING_CLEAN[root] = local.tested_inputs(root, scratch)
    return IGNORING_CLEAN[root]


@pytest.mark.parametrize("files", IGNORED_INPUTS.values(), ids=list(IGNORED_INPUTS))
def test_every_ignored_import_collection_and_configuration_input_is_bound(
    tmp_path: Path, local_environment, ignoring_project: Path, files: list
):
    root = ignoring_project
    clean = clean_inputs(root, tmp_path)
    assert clean["ignored_inputs"] == 0
    relatives = [relative for relative, _ in files]
    try:
        for relative, data in files:
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / relative).write_bytes(data)
        assert git(root, "check-ignore", *relatives).splitlines() == relatives
        added = local.tested_inputs(root, tmp_path)
        assert added["ignored_inputs"] == len(files) and added["tree"] == clean["tree"]
        assert added["sha256"] != clean["sha256"]
        relative, data = files[-1]
        (root / relative).write_bytes(data + b"\n")
        changed = local.tested_inputs(root, tmp_path)
        assert changed["ignored_inputs"] == len(files)
        assert changed["sha256"] not in (clean["sha256"], added["sha256"])
    finally:
        for relative in relatives:
            (root / relative).unlink(missing_ok=True)


def test_the_binding_is_the_clean_one_again_once_every_ignored_input_is_gone(
    tmp_path: Path, local_environment, ignoring_project: Path
):
    clean = clean_inputs(ignoring_project, tmp_path)
    extra = ignoring_project / plan.SUITE_DIR / "runtime" / "guide.rst"
    extra.write_bytes(b">>> 1\n1\n")
    assert local.tested_inputs(ignoring_project, tmp_path)["ignored_inputs"] == 1
    extra.unlink()
    assert local.input_identity(local.tested_inputs(ignoring_project, tmp_path)) == local.input_identity(clean)


def test_an_ignored_doctest_pytest_collects_is_bound_through_capture_verify_and_compare(
    tmp_path: Path, local_environment
):
    root = make_project(tmp_path / "project")
    ignore_text_like_the_repository(root)
    relative = f"{plan.SUITE_DIR}/test_doc.txt"
    doctest = root / relative
    original = b">>> 1 + 1\n2\n"
    doctest.write_bytes(original)
    assert git(root, "check-ignore", relative) == relative and git(root, "status", "--porcelain") == ""
    node = f"{relative}::test_doc.txt"
    assert node in collected(root), "pytest collects the ignored doctest"
    out = tmp_path / "out"
    out.mkdir()
    report, run_root = serial_and_sharded(root, out)
    assert read_json(report)["results"][node]["outcome"] == "passed"
    assert read_json(report)["inputs_start"]["ignored_inputs"] == 1
    assert read_json(run_root / local.RECEIPT_FILE)["inputs_before"]["ignored_inputs"] == 1
    another = root / plan.SUITE_DIR / "test_more.txt"
    changes = {
        "changed-bytes-under-the-same-node-id": (
            lambda: doctest.write_bytes(b">>> 1 + 2\n3\n"),
            lambda: doctest.write_bytes(original),
        ),
        "removed": (doctest.unlink, lambda: doctest.write_bytes(original)),
        "another-ignored-doctest-added": (lambda: another.write_bytes(b">>> 2 + 2\n4\n"), another.unlink),
    }
    for name, (change, undo) in changes.items():
        change()
        assert git(root, "status", "--porcelain") == "", name
        verdict, equivalence = decided(root, report, run_root)
        assert verdict["decision"] == "FAIL", name
        assert any("stale" in problem for problem in verdict["sections"]["bytes"]), (name, verdict["violations"])
        assert equivalence["decision"] == "NOT_EQUIVALENT", name
        assert any("stale" in problem for problem in equivalence["sections"]["sharded_run"]), name
        undo()
    assert decided(root, report, run_root)[1]["decision"] == "EQUIVALENT"  # every change is undone
    # A sharded run of the changed doctest, whose node id is the same, is no equivalent of the serial trace.
    doctest.write_bytes(b">>> 1 + 2\n3\n")
    assert node in collected(root)
    sink = Lines()
    assert local.run_sharded(root, 2, out / "changed", "run_2", 10, sink) == 0, "".join(sink.lines)
    verdict, equivalence = decided(root, report, out / "changed")
    assert verdict["decision"] == "PASS" and equivalence["decision"] == "NOT_EQUIVALENT"
    assert any("the sharded run tested" in problem for problem in equivalence["sections"]["serial"])


# Collects every ``*.case`` file, as a suite with cases of its own might: no option and no name list shows it.
CASE_CONFTEST = """\
import pytest


class Case(pytest.Item):
    def runtest(self):
        assert self.path.read_text(encoding="utf-8") == "good"

    def reportinfo(self):
        return self.path, 0, self.name


class Cases(pytest.File):
    def collect(self):
        yield Case.from_parent(self, name="case")


def pytest_collect_file(file_path, parent):
    return Cases.from_parent(parent, path=file_path) if file_path.suffix == ".case" else None
"""


def configured_project(root: Path) -> dict[str, bytes]:
    """Give a project three ways to collect ignored files: a configured pattern, one from an ignored argument file and
    a conftest collector.  Returns the ignored files, ``{git path: bytes}``."""
    suite = root / plan.SUITE_DIR
    (root / "pytest.ini").write_bytes(
        PROJECT_FILES["pytest.ini"].replace("-q", "-q --doctest-glob=*.rst @suite.args").encode("utf-8")
    )
    (root / ".gitignore").write_bytes((root / ".gitignore").read_bytes() + b"*.rst\n*.session\n*.case\n*.args\nlogs/\n")
    (suite / "conftest.py").write_bytes(CASE_CONFTEST.encode("utf-8"))
    git(root, "add", "-A")
    git(root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-q", "-m", "patterns")
    ignored = {
        "suite.args": b"--doctest-glob=*.session\n",
        f"{plan.SUITE_DIR}/guide.rst": b">>> 1 + 1\n2\n",
        f"{plan.SUITE_DIR}/deep/talk.session": b">>> 2 + 2\n4\n",
        f"{plan.SUITE_DIR}/deep/one.case": b"good",
    }
    (suite / "deep").mkdir()
    for relative, data in ignored.items():
        (root / relative).write_bytes(data)
        assert git(root, "check-ignore", relative) == relative
    return ignored


def test_ignored_files_a_configured_selection_collects_are_bound_through_capture_verify_and_compare(
    tmp_path: Path, local_environment
):
    root = make_project(tmp_path / "project")
    ignored = configured_project(root)
    suite = plan.SUITE_DIR
    nodes = {
        f"{suite}/guide.rst::guide.rst",
        f"{suite}/deep/talk.session::talk.session",
        f"{suite}/deep/one.case::case",
    }
    everything = sorted(collected(root))  # the project parametrizes one file in hash order
    assert nodes <= set(everything), "pytest collects the ignored files"
    out = tmp_path / "out"
    out.mkdir()
    report, run_root = serial_and_sharded(root, out)
    assert nodes <= set(read_json(report)["results"])
    assert read_json(report)["inputs_start"]["ignored_inputs"] == len(ignored)
    assert read_json(run_root / local.RECEIPT_FILE)["inputs_before"]["ignored_inputs"] == len(ignored)

    def put(relative: str, data: bytes) -> Callable[[], object]:
        return lambda: (root / relative).write_bytes(data)

    # (change, undo, whether pytest still lists exactly the same node ids)
    changes = {
        "pattern-bytes-now-failing": (put(f"{suite}/guide.rst", b">>> 1 + 1\n3\n"), None, True),
        "argument-file-pattern-bytes-now-failing": (put(f"{suite}/deep/talk.session", b">>> 2 + 2\n5\n"), None, True),
        "conftest-collected-bytes-now-failing": (put(f"{suite}/deep/one.case", b"evil"), None, True),
        "one-more-file-of-a-pattern": (
            put(f"{suite}/more.session", b">>> 3\n3\n"),
            (root / suite / "more.session").unlink,
            False,
        ),
        "a-pattern-file-removed": ((root / suite / "guide.rst").unlink, None, False),
        "a-pattern-dropped-from-the-argument-file": (put("suite.args", b"-p no:cacheprovider\n"), None, False),
    }
    for name, (change, undo, same_nodes) in changes.items():
        change()
        assert git(root, "status", "--porcelain") == "", name
        assert (sorted(collected(root)) == everything) is same_nodes, name
        verdict, equivalence = decided(root, report, run_root)
        assert verdict["decision"] == "FAIL", name
        assert any("stale" in problem for problem in verdict["sections"]["bytes"]), (name, verdict["violations"])
        assert equivalence["decision"] == "NOT_EQUIVALENT", name
        assert any("stale" in problem for problem in equivalence["sections"]["sharded_run"]), name
        if undo is not None:
            undo()
        for relative, data in ignored.items():
            (root / relative).write_bytes(data)
    # a run output beside them, and every input as it was: the same evidence still holds
    (root / "logs").mkdir()
    (root / "logs" / "guide.rst").write_bytes(b">>> 1\n2\n")
    verdict, equivalence = decided(root, report, run_root)
    assert (verdict["decision"], equivalence["decision"]) == ("PASS", "EQUIVALENT")


def test_an_ignored_collected_file_that_changes_during_a_run_unbinds_that_run(
    tmp_path: Path, local_environment, monkeypatch
):
    root = make_project(tmp_path / "project")
    guide = root / plan.SUITE_DIR / "guide.rst"
    ignored = configured_project(root)
    add_test_file(
        root,
        "test_z_rewrites.py",
        f"from pathlib import Path\n\n\ndef test_rewrites():\n    Path({str(guide)!r}).write_bytes(b'>>> 5\\n5\\n')\n",
    )
    out = tmp_path / "out"
    out.mkdir()
    report, code = serial_run(root, out, child_environment())
    trace = read_json(report)
    assert code == 0 and trace["inputs_error"] is None
    assert trace["inputs_start"]["tree"] == trace["inputs_end"]["tree"]
    assert trace["inputs_start"]["sha256"] != trace["inputs_end"]["sha256"]
    guide.write_bytes(ignored[f"{plan.SUITE_DIR}/guide.rst"])
    sink = Lines()
    assert local.run_sharded(root, 2, out / "sharded", "run_1", 10, sink) == 0, "".join(sink.lines)
    verdict = local.verify_run(out / "sharded")
    assert verdict["decision"] == "FAIL"
    assert any("changed during the run" in problem for problem in verdict["sections"]["bytes"])


@pytest.mark.parametrize("ignored", [True, False], ids=["ignored-link", "untracked-link"])
def test_what_pytest_and_python_reach_through_a_directory_link_is_bound(
    tmp_path: Path, local_environment, ignored: bool
):
    root = make_project(tmp_path / "project")
    if ignored:
        (root / ".gitignore").write_bytes((root / ".gitignore").read_bytes() + b"linked\n")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "test_far.py").write_bytes(b"def test_far():\n    pass\n")
    (outside / "notes.rst").write_bytes(b">>> 1\n1\n")
    (root / "src").mkdir()
    link_directory(root / plan.SUITE_DIR / "linked", outside)
    link_directory(root / "src" / "linked", outside)
    assert f"{plan.SUITE_DIR}/linked/test_far.py::test_far" in collected(root)

    def bound() -> dict:
        found = local.tested_inputs(root, tmp_path)
        return {**local.input_identity(found)}

    clean = bound()
    assert bound() == clean
    changed = []
    for name in ("test_far.py", "notes.rst"):
        original = (outside / name).read_bytes()
        (outside / name).write_bytes(original + b"\n")
        changed.append(bound())
        (outside / name).write_bytes(original)
        assert bound() == clean, name
    (outside / "test_farther.py").write_bytes(b"")
    changed.append(bound())
    (outside / "test_farther.py").unlink()
    assert all(found["sha256"] != clean["sha256"] for found in changed)


def test_a_link_that_leads_back_or_nowhere_ends_the_walk_and_stays_bound(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    (root / ".gitignore").write_bytes((root / ".gitignore").read_bytes() + b"loop\ngone\n")
    suite, gone = root / plan.SUITE_DIR, tmp_path / "gone"
    gone.mkdir()
    clean = local.tested_inputs(root, tmp_path)
    link_directory(suite / "loop", suite)
    looped = local.tested_inputs(root, tmp_path)
    assert looped["ignored_inputs"] == clean["ignored_inputs"] + 1 and looped["sha256"] != clean["sha256"]
    link_directory(suite / "gone", gone)
    assert local.input_identity(local.tested_inputs(root, tmp_path)) == local.input_identity(
        looped
    )  # nothing in it yet
    gone.rmdir()
    dangling = local.tested_inputs(root, tmp_path)
    assert dangling["ignored_inputs"] == looped["ignored_inputs"] + 1 and dangling["sha256"] != looped["sha256"]


def test_what_the_configuration_names_outside_the_checkout_is_bound(tmp_path: Path, local_environment, monkeypatch):
    root = make_project(tmp_path / "project")
    shared, path_entry = tmp_path / "shared", tmp_path / "path_entry"
    for directory in (shared, path_entry):
        directory.mkdir()
        (directory / "helper.py").write_bytes(b"VALUE = 1\n")
        (directory / "data.txt").write_bytes(b"1\n")
    archive = tmp_path / "archive.zip"
    archive.write_bytes(b"PK")
    first, second = tmp_path / "first.args", tmp_path / "second.args"
    first.write_bytes(f"@{second}\n".encode())
    second.write_bytes(b"-W\nerror\n")
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(path_entry), str(root / "src")]))
    clean = local.tested_inputs(root, tmp_path)
    assert clean["ignored_inputs"] == 1  # what PYTHONPATH adds; the data beside it is no import
    (root / "pytest.ini").write_bytes(
        f"[pytest]\npythonpath = src . ../shared ../archive.zip\ntestpaths = tests\naddopts = -q '@{first}'\n".encode()
    )
    named = local.tested_inputs(root, tmp_path)
    assert named["ignored_inputs"] == 1 + 4
    for path in (shared / "helper.py", path_entry / "helper.py", archive, first, second):
        original = path.read_bytes()
        path.write_bytes(original + b"\n")
        assert local.tested_inputs(root, tmp_path)["sha256"] != named["sha256"], path
        path.write_bytes(original)
    (shared / "data.txt").write_bytes(b"2\n")
    assert local.input_identity(local.tested_inputs(root, tmp_path)) == local.input_identity(named)
    (root / "pytest.ini").unlink()  # without a configuration of its own, the checkout is open to one above it
    alone = local.tested_inputs(root, tmp_path)
    (tmp_path / "pytest.ini").write_bytes(b"[pytest]\n")
    assert local.tested_inputs(root, tmp_path)["ignored_inputs"] == alone["ignored_inputs"] + 1
    (tmp_path / "pytest.ini").unlink()


def test_an_argument_file_that_is_gone_is_bound_as_missing(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    arguments = tmp_path / "suite.args"
    arguments.write_bytes(b"-W\nerror\n")
    (root / "pytest.ini").write_bytes(f"[pytest]\naddopts = -q '@{arguments}'\n".encode())
    named = local.tested_inputs(root, tmp_path)
    arguments.unlink()  # pytest would refuse to start; the binding says so as a change
    missing = local.tested_inputs(root, tmp_path)
    assert missing["ignored_inputs"] == named["ignored_inputs"] and missing["sha256"] != named["sha256"]


@pytest.mark.parametrize(
    "text", ["[pytest]\naddopts = -q 'open\n", "[pytest\naddopts = -q\n"], ids=["quote", "section"]
)
def test_a_configuration_pytest_cannot_read_gives_no_binding(tmp_path: Path, local_environment, text: str):
    root = make_project(tmp_path / "project")
    (root / "pytest.ini").write_bytes(text.encode("utf-8"))
    found, error = local._safe_inputs(root, tmp_path)
    assert found is None and "configuration cannot be resolved" in error


# Real teardown reports: every one exits 0, and the outcome stays that of setup and call.
TEARDOWN_TESTS = """\
import pytest


@pytest.fixture
def skip_at_teardown():
    yield
    pytest.skip("teardown skip")


@pytest.fixture
def xfail_at_teardown():
    yield
    pytest.xfail("teardown xfail")


@pytest.fixture
def raise_at_teardown():
    yield
    raise RuntimeError("teardown raised")


@pytest.fixture
def skip_at_setup():
    pytest.skip("setup skip")


def test_teardown_skip(skip_at_teardown):
    pass


def test_teardown_xfail(xfail_at_teardown):
    pass


def test_call_and_teardown_skip(skip_at_teardown):
    pytest.skip("call skip")


def test_setup_and_teardown_skip(skip_at_teardown, skip_at_setup):
    pass


@pytest.mark.xfail(reason="marked", strict=False)
def test_xfail_marked_with_a_raising_teardown(raise_at_teardown):
    pass
"""
TEARDOWN_RESULTS = {
    "test_teardown_skip": (
        "passed",
        [
            ["setup", "passed", False, None],
            ["call", "passed", False, None],
            ["teardown", "skipped", False, "Skipped: teardown skip"],
        ],
    ),
    "test_teardown_xfail": (
        "passed",
        [
            ["setup", "passed", False, None],
            ["call", "passed", False, None],
            ["teardown", "skipped", True, "teardown xfail"],
        ],
    ),
    "test_call_and_teardown_skip": (
        "skipped",
        [
            ["setup", "passed", False, None],
            ["call", "skipped", False, "Skipped: call skip"],
            ["teardown", "skipped", False, "Skipped: teardown skip"],
        ],
    ),
    "test_setup_and_teardown_skip": (
        "skipped",
        [["setup", "skipped", False, "Skipped: setup skip"], ["teardown", "skipped", False, "Skipped: teardown skip"]],
    ),
    "test_xfail_marked_with_a_raising_teardown": (
        "xpassed",
        [["setup", "passed", False, None], ["call", "passed", True, "marked"], ["teardown", "skipped", True, "marked"]],
    ),
}


def add_test_file(root: Path, name: str, text: str) -> None:
    (root / plan.SUITE_DIR / name).write_bytes(text.encode("utf-8"))
    git(root, "add", "-A")
    git(root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-q", "-m", name)


def test_teardown_skips_and_xfails_of_a_real_run_pass_and_compare_phase_by_phase(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    add_test_file(root, "test_e_teardown.py", TEARDOWN_TESTS)
    out = tmp_path / "out"
    out.mkdir()
    report, run_root = serial_and_sharded(root, out)
    trace = read_json(report)
    assert trace["exitstatus"] == 0
    found = {
        nodeid.split("::")[1]: (entry["outcome"], entry["phases"])
        for nodeid, entry in trace["results"].items()
        if "test_e_teardown" in nodeid
    }
    assert found == TEARDOWN_RESULTS
    for outcome, phases in TEARDOWN_RESULTS.values():
        assert (
            local.phase_problem(phases) is None
            and local.local_outcome({when: (state, wasxfail) for when, state, wasxfail, _ in phases}) == outcome
        )
    verdict = local.verify_run(run_root)
    assert verdict["summary"]["teardown_reports"] == {"skipped": 3, "xfailed": 2}
    equivalence = local.compare_serial(report, run_root)
    assert equivalence["summary"]["serial_teardown_reports"] == {"skipped": 3, "xfailed": 2}


@pytest.mark.parametrize(
    ("text", "outcome", "phases"),
    [
        (
            "import pytest\n\n\n@pytest.fixture\ndef broken():\n    yield\n    raise RuntimeError('teardown')\n\n\n"
            "def test_it(broken):\n    pass\n",
            "error",
            [["setup", "passed", False], ["call", "passed", False], ["teardown", "failed", False]],
        ),
        (
            "import pytest\n\n\n@pytest.fixture\ndef skip_later():\n    yield\n    pytest.skip('later')\n\n\n"
            "def test_it(skip_later):\n    raise AssertionError('call failed')\n",
            "failed",
            [["setup", "passed", False], ["call", "failed", False], ["teardown", "skipped", False]],
        ),
    ],
    ids=["teardown-error", "failing-call-under-a-teardown-skip"],
)
def test_a_teardown_error_or_a_failing_call_under_a_teardown_skip_is_never_accepted(
    tmp_path: Path, local_environment, text: str, outcome: str, phases: list
):
    root = make_project(tmp_path / "project")
    add_test_file(root, "test_0_first.py", text)  # collected first, so -x stops right after it
    out = tmp_path / "out"
    out.mkdir()
    report, code = serial_run(root, out, child_environment())
    assert code == 1
    node = f"{plan.SUITE_DIR}/test_0_first.py::test_it"
    entry = read_json(report)["results"][node]
    assert entry["outcome"] == outcome and [phase[:3] for phase in entry["phases"]] == phases
    assert local._result_problems("serial", {node: entry}, [node]) == [
        f"serial: 1 tests did not pass, e.g. {node} -> {outcome}"
    ]
    sink = Lines()
    assert local.run_sharded(root, 2, out / "sharded", "run_1", 10, sink) == 1
    assert local.verify_run(out / "sharded")["decision"] == "FAIL"


def test_tested_inputs_bind_raw_bytes_and_ignored_inputs_but_not_run_outputs(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    ignore_runtime_like_the_repository(root)
    clean = local.tested_inputs(root, tmp_path)
    assert clean["tree"] == local.working_tree_id(root, tmp_path) and clean["ignored_inputs"] == 0
    # what a run writes, and a private virtual environment, are no tested inputs
    (root / "logs").mkdir()
    (root / "logs" / "telemetry.jsonl").write_bytes(b"{}\n")
    (root / plan.SUITE_DIR / "__pycache__").mkdir(exist_ok=True)
    (root / plan.SUITE_DIR / "__pycache__" / "test_a_first.cpython-312.pyc").write_bytes(b"\0")
    (root / ".venv" / "Lib").mkdir(parents=True)
    (root / ".venv" / "pyvenv.cfg").write_bytes(b"home = elsewhere\n")
    (root / ".venv" / "Lib" / "module.py").write_bytes(b"VALUE = 1\n")
    assert local.input_identity(local.tested_inputs(root, tmp_path)) == local.input_identity(clean)
    # ignored files Python could import are inputs, in a tracked-but-ignored directory and in a wholly ignored one
    (root / plan.SUITE_DIR / "runtime" / "helper.pyc").write_bytes(b"\0")
    (root / "logs" / "plugin.py").write_bytes(b"VALUE = 2\n")
    bound = local.tested_inputs(root, tmp_path)
    assert bound["ignored_inputs"] == 2 and bound["tree"] == clean["tree"] and bound["sha256"] != clean["sha256"]
    # the raw bytes, even where git normalises them away from its tree
    (root / plan.SUITE_DIR / "runtime" / "helper.pyc").unlink()
    (root / "logs" / "plugin.py").unlink()
    git(root, "config", "core.autocrlf", "true")
    target = root / plan.SUITE_DIR / "test_a_first.py"
    target.write_bytes(target.read_bytes().replace(b"\n", b"\r\n"))
    crlf = local.tested_inputs(root, tmp_path)
    assert crlf["tree"] == clean["tree"] and crlf["sha256"] != clean["sha256"]
    # only the top of a working tree is a supported root
    inputs_of_subdirectory, error = local._safe_inputs(root / "tests", tmp_path)
    assert inputs_of_subdirectory is None and "not the top of its git working tree" in error


def cache_file(source: Path, level: int | None) -> Path:
    """The cache that Python (at an optimization level) or, for None, pytest's assertion rewriter keeps of ``source``."""
    if level is None:
        return source.parent / "__pycache__" / (source.name[:-3] + assertion_rewrite.PYC_TAIL)
    return Path(importlib.util.cache_from_source(str(source), optimization=level or ""))


def cached_program(source: Path, text: bytes, level: int | None) -> bytes:
    """What that cache holds when ``text`` stands in the place of ``source``."""
    tree = ast.parse(text, filename=str(source))
    if level is None:
        assertion_rewrite.rewrite_asserts(tree, text, str(source))
    return marshal.dumps(compile(tree, str(source), "exec", dont_inherit=True, optimize=level or 0))


def dated_header(source: Path, flags: int = 0, later: int = 0, longer: int = 0) -> bytes:
    fields = (flags, int(source.stat().st_mtime) + later, source.stat().st_size + longer)
    return importlib.util.MAGIC_NUMBER + b"".join(field.to_bytes(4, "little") for field in fields)


# How a cache claims to belong to its source.  Which claims count is asked of the loaders themselves.
CACHE_HEADERS: dict[str, Callable[[Path], bytes]] = {
    "date-and-size": dated_header,
    "date-and-size-with-a-check-flag": lambda source: dated_header(source, flags=2),
    "unchecked-hash": lambda source: dated_header(source, flags=1),
    "checked-hash": lambda source: dated_header(source, 3)[:8] + importlib.util.source_hash(source.read_bytes()),
    "another-date": lambda source: dated_header(source, later=1),
    "another-size": lambda source: dated_header(source, longer=1),
    "another-interpreter": lambda source: b"\0\0\r\n" + dated_header(source)[4:],
    "unknown-flags": lambda source: dated_header(source, flags=4),
    "cut-short": lambda source: dated_header(source)[:10],
}


def test_a_cache_is_foreign_exactly_when_its_loader_runs_another_program_than_the_source(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    source = tmp_path / "helper.py"
    source.write_bytes(b"VALUE = 1\nassert VALUE\n")

    def loaded(level: int | None) -> object:
        """What the loader of this cache makes of the module now: its VALUE, or the error its import ends with."""
        try:
            if level is None:  # pytest compiles the source where its cache gives it nothing
                code = assertion_rewrite._read_pyc(source, cache_file(source, None)) or compile(
                    "VALUE = 1", "x", "exec"
                )
            else:
                code = SourceFileLoader("helper", str(source)).get_code("helper")
        except (EOFError, ImportError, TypeError, ValueError) as error:
            return type(error)
        names: dict[str, object] = {}
        exec(code, names)  # noqa: S102 - the two-line module above or the other program below
        return names["VALUE"]

    cache_file(source, None).parent.mkdir()
    assert local._foreign_bytecode(str(source)) is None and loaded(0) == loaded(None) == 1
    refused = set()
    for level in (0, None):
        programs = {
            "own": cached_program(source, source.read_bytes(), level),
            "another": cached_program(source, b"VALUE = 2\nassert VALUE\n", level),
            "cut-short": b"\xe3",
            "no-code": marshal.dumps(7),
        }
        cache = cache_file(source, level)
        for name, header in CACHE_HEADERS.items():
            for kind, program in programs.items():
                cache.write_bytes(header(source) + program)
                found = local._foreign_bytecode(str(source))
                assert found == (None if loaded(level) == 1 else str(cache)), (name, kind, level)
                if found:
                    refused.add((name, kind, level))
        cache.unlink()
    accepted = ("date-and-size", "date-and-size-with-a-check-flag", "unchecked-hash", "checked-hash")
    assert refused == {(name, kind, 0) for name in accepted for kind in ("another", "cut-short", "no-code")} | {
        ("date-and-size", "another", None)
    }


def test_the_caches_of_every_optimization_and_of_a_copied_source_are_judged(tmp_path: Path, monkeypatch):
    source = tmp_path / "helper.py"
    source.write_bytes(b'"""Text."""\n\n\ndef checked(value):\n    """More."""\n    assert value\n    return value\n')
    own = {level: cached_program(source, source.read_bytes(), level) for level in (0, 1, 2, None)}
    assert len(set(own.values())) == 4
    cache_file(source, 0).parent.mkdir()
    for level, program in own.items():
        cache_file(source, level).write_bytes(dated_header(source) + program)
    assert local._foreign_bytecode(str(source)) is None
    another = source.read_bytes().replace(b"return value", b"return False")
    for level, program in own.items():
        cache = cache_file(source, level)
        cache.write_bytes(dated_header(source) + cached_program(source, another, level))
        assert local._foreign_bytecode(str(source)) == str(cache)
        # Python renames what it loads to its source; pytest runs it under the name of the file it was compiled from
        cache.write_bytes(dated_header(source) + cached_program(tmp_path / "copied.py", source.read_bytes(), level))
        assert local._foreign_bytecode(str(source)) == (str(cache) if level is None else None)
        cache.write_bytes(dated_header(source) + program)
    assert local._foreign_bytecode(str(source)) is None
    cache_file(source, 0).write_bytes(dated_header(source) + b"\xff")
    source.write_bytes(source.read_bytes() + b"MORE = 1\n")  # now every cache is outdated, whatever it holds
    assert local._foreign_bytecode(str(source)) is None
    source.unlink()
    assert local._foreign_bytecode(str(source)) is None
    source.mkdir()  # a directory of that name is no source either
    assert local._foreign_bytecode(str(source)) is None
    monkeypatch.setattr(sys, "pycache_prefix", str(tmp_path / "caches"))  # caches this binding would not see
    found, error = local._safe_inputs(REPO_ROOT, tmp_path)
    assert found is None and "PYTHONPYCACHEPREFIX" in error


def test_bytecode_that_is_not_what_its_source_says_fails_verify_and_compare(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    outside = tmp_path / "shared" / "outside_helper.py"  # in an import root the configuration names
    outside.parent.mkdir()
    outside.write_bytes(b"VALUE = 1\n")
    ini = (root / "pytest.ini").read_bytes()
    (root / "pytest.ini").write_bytes(ini.replace(b"pythonpath = src .", b"pythonpath = src . ../shared"))
    (root / "src").mkdir()
    helper, suite = root / "src" / "helper.py", root / plan.SUITE_DIR / "test_e_helpers.py"
    helper.write_bytes(b"VALUE = 1\n")
    text = (
        "import helper\nimport outside_helper\n\n\n"
        "def test_value():\n    assert (helper.VALUE, outside_helper.VALUE) == (1, 1)\n"
    )
    add_test_file(root, suite.name, text)
    out = tmp_path / "out"
    out.mkdir()
    report, run_root = serial_and_sharded(root, out)

    def observed() -> list[str]:
        """What pytest does with that test file now."""
        done = run_pytest(root, ["-rA", "-p", "no:cacheprovider", str(suite)], child_environment())
        return [line.split(" - ")[0] for line in done.stdout.splitlines() if line.startswith(("PASSED ", "FAILED "))]

    def decisions() -> tuple[str, str]:
        verdict, equivalence = decided(root, report, run_root)
        if verdict["decision"] == "FAIL":
            assert any("bytecode caches would be loaded" in problem for problem in verdict["sections"]["bytes"])
            assert any("bytecode caches would be loaded" in problem for problem in equivalence["violations"])
        return verdict["decision"], equivalence["decision"]

    node = f"{plan.SUITE_DIR}/{suite.name}::test_value"
    assert observed() == [f"PASSED {node}"]
    variants = {
        "a-test-with-another-assertion": (suite, text.replace("(1, 1)", "(1, 2)"), None, [f"FAILED {node}"]),
        "a-test-of-another-name": (suite, text.replace("_value", "_other"), None, [f"PASSED {node[:-5]}other"]),
        "an-imported-module": (helper, "VALUE = 2\n", 0, [f"FAILED {node}"]),
        "a-module-outside-the-checkout": (outside, "VALUE = 2\n", 0, [f"FAILED {node}"]),
    }
    for name, (source, program, level, expected) in variants.items():
        before = source.read_bytes(), source.stat().st_mtime_ns
        cache = cache_file(source, level)
        written = cache.read_bytes()  # by the runs above
        cache.write_bytes(dated_header(source) + cached_program(source, program.encode(), level))
        assert observed() == expected, name
        assert (source.read_bytes(), source.stat().st_mtime_ns) == before, name
        assert git(root, "status", "--porcelain") == "", name
        assert decisions() == ("FAIL", "NOT_EQUIVALENT"), name
        cache.write_bytes(written)
    assert decisions() == ("PASS", "EQUIVALENT")  # warm, as the runs left it
    for directory in (suite.parent, helper.parent, outside.parent):
        shutil.rmtree(directory / "__pycache__")
    assert decisions() == ("PASS", "EQUIVALENT")  # cold, as before the first of the runs above
    # a run that starts on such bytecode is bound to nothing, even where every test passes
    cache_file(helper, 0).parent.mkdir()
    cache_file(helper, 0).write_bytes(dated_header(helper) + cached_program(helper, b"VALUE = 1\nEXTRA = 1\n", 0))
    unbound, code = serial_run(root, out, child_environment(), "unbound")
    trace = read_json(unbound)
    assert code == 0 and trace["inputs_start"] is None and "bytecode caches would be loaded" in trace["inputs_error"]
    sink = Lines()
    assert local.run_sharded(root, 2, out / "unbound", "run_2", 10, sink) == 1
    receipt = read_json(out / "unbound" / local.RECEIPT_FILE)
    assert receipt["outcome"] == "inputs_unavailable"
    assert [entry["status"] for entry in receipt["processes"]] == ["not_started"] * 3
    cache_file(helper, 0).unlink()
    refused = local.verify_run(out / "unbound", current())
    assert refused["decision"] == "FAIL"
    assert any("inputs_unavailable" in problem for problem in refused["sections"]["receipt"]), refused["violations"]
    verdict, equivalence = decided(root, unbound, run_root)
    assert verdict["decision"] == "PASS" and equivalence["decision"] == "NOT_EQUIVALENT"


def test_bytecode_that_changes_while_a_run_is_under_way_unbinds_that_run(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    (root / "src").mkdir()
    helper = root / "src" / "helper.py"
    helper.write_bytes(b"VALUE = 1\n")
    stand_in = dated_header(helper) + cached_program(helper, b"VALUE = 2\n", 0)
    add_test_file(
        root,
        "test_z_rewrites.py",
        "from pathlib import Path\n\nimport helper\n\n\ndef test_rewrites():\n"
        f"    Path(helper.__cached__).write_bytes({stand_in!r})\n    assert helper.VALUE == 1\n",
    )
    out = tmp_path / "out"
    out.mkdir()
    report, code = serial_run(root, out, child_environment())
    trace = read_json(report)
    assert code == 0 and trace["inputs_start"] is not None and trace["inputs_end"] is None
    assert "bytecode caches would be loaded" in trace["inputs_error"]
    cache_file(helper, 0).unlink()
    sink = Lines()
    assert local.run_sharded(root, 2, out / "sharded", "run_1", 10, sink) == 0, "".join(sink.lines)
    cache_file(helper, 0).unlink()
    receipt = read_json(out / "sharded" / local.RECEIPT_FILE)
    assert receipt["inputs_before"] is not None and receipt["inputs_after"] is None
    verdict = local.verify_run(out / "sharded")
    assert verdict["decision"] == "FAIL"
    assert any("bytecode caches would be loaded" in problem for problem in verdict["violations"]), verdict["violations"]


def test_a_real_runs_reasons_stay_its_own_or_unrelated_whatever_directory_links_exist_later(
    tmp_path: Path, local_environment, monkeypatch
):
    root = make_project(tmp_path / "project")
    add_test_file(
        root,
        "test_e_reasons.py",
        "import os\n\nimport pytest\n\n\n"
        "def test_own_skip(tmp_path):\n    pytest.skip(f'no link at {tmp_path.parent}/x.py')\n\n\n"
        "def test_own_xfail(tmp_path):\n    pytest.xfail(f'no link at {str(tmp_path.parent)!r}')\n\n\n"
        "def test_unrelated_skip():\n    pytest.skip(f\"no link at {os.environ['UNRELATED']}/x.py\")\n\n\n"
        "def test_unrelated_xfail():\n    pytest.xfail(f\"no link at {os.environ['UNRELATED']!r}\")\n",
    )
    far = {side: tmp_path / f"unrelated_{side}" for side in ("serial", "worker")}
    out, linked = tmp_path / "out", tmp_path / "linked"
    for directory in (out, *far.values()):
        directory.mkdir()
    link_directory(linked, out)  # the serial run reaches its basetemp through a link; pytest names what it resolves to
    args = local.serial_invocation("serial", str(out / "trace.json"), str(out / "cache"), str(linked / "serial_bt"))
    assert run_pytest(root, args, child_environment(UNRELATED=str(far["serial"]))).returncode == 0
    monkeypatch.setenv("UNRELATED", str(far["worker"]))
    sink = Lines()
    assert local.run_sharded(root, 2, out / "sharded", "run_1", 10, sink) == 0, "".join(sink.lines)
    node = f"{plan.SUITE_DIR}/test_e_reasons.py"
    results = read_json(out / "trace.json")["results"]
    assert str(out / "serial_bt") in results[f"{node}::test_own_skip"]["phases"][1][3]
    worker = next(path for path in (out / "sharded").glob("w*/basetemp") if path.is_dir())
    kept = {out / "serial_bt": far["serial"], worker: far["worker"]}

    def assert_only_unrelated_reasons_differ(when: str) -> None:
        equivalence = local.compare_serial(out / "trace.json", out / "sharded")
        found = [(d["nodeid"], d["field"]) for d in equivalence["differences"]]
        expected = [(f"{node}::test_unrelated_{kind}", "call reason") for kind in ("skip", "xfail")]
        assert found == expected, (when, equivalence["violations"])
        assert equivalence["summary"]["reasons_equal_up_to_own_basetemp"] == 2, when

    assert_only_unrelated_reasons_differ("as the runs left it")
    for directory, target in kept.items():
        directory.rename(directory.with_name("kept"))
        link_directory(directory, target)
        assert_only_unrelated_reasons_differ(f"{directory} leads to {target}")
    unlink_directory(linked)
    assert_only_unrelated_reasons_differ("the link the serial run went through is gone")


def test_an_ignored_collectable_test_added_after_the_runs_fails_verify_and_compare(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    ignore_runtime_like_the_repository(root)
    out = tmp_path / "out"
    out.mkdir()
    report, run_root = serial_and_sharded(root, out)
    # ordinary ignored run outputs do not make the evidence stale
    (root / "logs").mkdir()
    (root / "logs" / "telemetry.jsonl").write_bytes(b"{}\n")
    assert local.verify_run(run_root)["decision"] == "PASS"
    relative = f"{plan.SUITE_DIR}/runtime/test_extra.py"
    (root / relative).write_bytes(b"def test_extra():\n    pass\n")
    assert git(root, "check-ignore", relative) == relative
    assert git(root, "status", "--porcelain") == ""
    assert f"{relative}::test_extra" in collected(root), "pytest collects the ignored test"
    verdict, equivalence = decided(root, report, run_root)
    assert verdict["decision"] == "FAIL"
    assert any("stale" in problem for problem in verdict["sections"]["bytes"]), verdict["violations"]
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    assert any("stale" in problem for problem in equivalence["sections"]["sharded_run"])
    (root / relative).unlink()
    assert local.compare_serial(report, run_root)["decision"] == "EQUIVALENT"


@pytest.mark.parametrize("flag", ["--assume-unchanged", "--skip-worktree"])
def test_an_index_flag_that_hides_a_tested_change_is_refused_on_every_public_path(
    tmp_path: Path, local_environment, flag: str
):
    root = make_project(tmp_path / "project")
    out = tmp_path / "out"
    out.mkdir()
    report, run_root = serial_and_sharded(root, out)
    relative = f"{plan.SUITE_DIR}/test_a_first.py"
    git(root, "update-index", flag, relative)
    (root / relative).write_bytes((root / relative).read_bytes() + b"\n\ndef test_four():\n    pass\n")
    assert git(root, "status", "--porcelain") == "", "git no longer reports the change"
    assert f"{relative}::test_four" in collected(root), "pytest runs the changed bytes"
    verdict, equivalence = decided(root, report, run_root)
    assert verdict["decision"] == "FAIL"
    assert any("unsupported index state" in problem for problem in verdict["sections"]["bytes"])
    assert equivalence["decision"] == "NOT_EQUIVALENT"
    # a run started in that state is refused before it gives any credit
    flagged = tmp_path / "flagged"
    flagged.mkdir()
    flagged_report, code = serial_run(root, flagged, child_environment())
    assert code == 0  # the serial observer never changes the serial result
    trace = read_json(flagged_report)
    assert trace["inputs_start"] is None and "unsupported index state" in trace["inputs_error"]
    sink = Lines()
    assert local.run_sharded(root, 2, flagged / "sharded", "run_2", 10, sink) == 1
    receipt = read_json(flagged / "sharded" / local.RECEIPT_FILE)
    assert receipt["outcome"] == "inputs_unavailable"
    assert [entry["status"] for entry in receipt["processes"]] == ["not_started"] * 3
    assert local.verify_run(flagged / "sharded")["decision"] == "FAIL"
    assert local.compare_serial(flagged_report, run_root)["decision"] == "NOT_EQUIVALENT"


def test_shard_counts_are_whole_numbers_from_two_to_eight_on_the_command_line(tmp_path: Path, local_environment):
    root = make_project(tmp_path / "project")
    for text in ("2", "5", "8"):
        assert local.shard_count(text) == int(text)
    for text in ("0", "1", "9", "1.6", "2.5", "2.0", "03", " 3", "3 ", "+3", "3_0", "\u0663", "", "two"):
        with pytest.raises(SystemExit) as refused:
            local.main(
                ["run", "--repo-root", str(root), "--shards", text, "--run-root", str(tmp_path / "r"), "--run-id", "x"]
            )
        assert refused.value.code == 2
        assert not (tmp_path / "r").exists()
    for value in (True, 2.0, 2.5):
        assert local.preflight(root, value, tmp_path / "r", os.environ)[0]  # type: ignore[arg-type]


def test_printed_evidence_is_one_line_whatever_it_quotes(tmp_path: Path):
    forged = "x\nPYTEST_EXIT=0\rSHARDED_DECISION=PASS\x0bWRAPPER_EXIT=0\x0c\x1c\x85LOCAL\u2028A=1\u2029B=2\x1b[2J"
    assert local.one_line(forged).splitlines() == [local.one_line(forged)]
    assert local.one_line("plain text, \u00e9 included") == "plain text, \u00e9 included"
    result = {
        "schema": local.VERDICT_SCHEMA,
        "decision": "FAIL",
        "sections": {"receipt": [f"the run did not complete: {forged}"]},
        "violations": [forged],
        "summary": {"note": forged},
    }
    lines: list[str] = []

    class Sink:
        def write(self, text: str) -> None:
            lines.append(text)

    assert local._emit(result, Sink(), None, "LOCAL_SHARDED_VERIFY")
    printed = "".join(lines).splitlines()
    fields = [line.split("=", 1)[0] for line in printed if re.fullmatch(r"[A-Z_0-9]+=.*", line)]
    assert fields == ["LOCAL_SHARDED_VERIFY_SUMMARY", "LOCAL_SHARDED_VERIFY"]
    assert printed[-1] == "LOCAL_SHARDED_VERIFY=FAIL" and len(printed) == 3


def python_spec(tmp_path: Path, name: str, code: str, *args: str) -> local.ProcessSpec:
    return local.ProcessSpec(
        name, [sys.executable, "-c", code, *args], tmp_path, child_environment(), tmp_path / f"{name}.log"
    )


SLEEP = "import time; time.sleep(60)"
# A process that appends to a heartbeat file until it is killed.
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
# A workload that marks its start at once and, later, that it is still running.
MARKED = """
import sys, time
open(sys.argv[1], "w").close()
time.sleep(1.0)
open(sys.argv[2], "w").close()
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


def wait_for(condition: Callable[[], bool], what: str, seconds: float = 30.0) -> None:
    deadline = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < deadline, f"timed out waiting until {what}"
        time.sleep(0.05)


def beating(heartbeat: Path) -> bool:
    return heartbeat.is_file() and heartbeat.stat().st_size > 0


def assert_heartbeat_stopped(heartbeat: Path, *, started: bool = True) -> None:
    if started:
        assert beating(heartbeat), "the owned workload never started"
    time.sleep(0.5)
    size = heartbeat.stat().st_size if heartbeat.is_file() else 0
    time.sleep(1.0)
    assert (heartbeat.stat().st_size if heartbeat.is_file() else 0) == size, "owned work outlived the supervised run"


# An unrelated process: it beats until its stop file appears, or for two minutes at most.
SENTINEL = """
import os, sys, time
deadline = time.monotonic() + 120
while not os.path.exists(sys.argv[2]) and time.monotonic() < deadline:
    with open(sys.argv[1], "a") as handle:
        handle.write(".")
    time.sleep(0.05)
"""
# Starts the sentinel in a session of its own and exits at once, so the sentinel is no child of the test process.
LAUNCHER = """
import subprocess, sys
subprocess.Popen([sys.executable, "-c", sys.argv[1], sys.argv[2], sys.argv[3]], start_new_session=True)
"""


def quiet(heartbeat: Path) -> bool:
    size = heartbeat.stat().st_size if heartbeat.is_file() else 0
    time.sleep(0.5)
    return (heartbeat.stat().st_size if heartbeat.is_file() else 0) == size


@pytest.fixture
def sentinel(tmp_path: Path):
    """An unrelated process started outside every supervised run; no termination may touch it.

    It is no child of the test process: a Linux supervisor refuses to run beside a living child it did not start
    (test_on_linux_a_supervisor_beside_a_living_child_it_did_not_start_starts_nothing).
    """
    heartbeat, stop = tmp_path / "sentinel_heartbeat", tmp_path / "sentinel_stop"
    subprocess.run(  # noqa: S603 - this interpreter running a fixed launcher, no shell
        [sys.executable, "-c", LAUNCHER, SENTINEL, str(heartbeat), str(stop)],
        env=child_environment(PYTHONWARNINGS=None),  # the launcher exits while the sentinel runs: that is the point
        timeout=60,
        check=True,
    )
    try:
        wait_for(lambda: beating(heartbeat), "the sentinel beats")
        yield heartbeat
    finally:
        stop.touch()
        wait_for(lambda: quiet(heartbeat), "the sentinel stops")


def assert_sentinel_alive(sentinel: Path) -> None:
    size = sentinel.stat().st_size
    time.sleep(0.5)
    assert sentinel.stat().st_size > size, "an unrelated process stopped running"


def test_a_successful_run_settles_with_every_process_contained(tmp_path: Path, sentinel):
    previous = signal.getsignal(signal.SIGTERM)
    specs = [python_spec(tmp_path, "a", "pass"), python_spec(tmp_path, "b", "pass")]
    records, outcome, containment, _ = local.supervise(specs, timeout_seconds=60.0)
    assert outcome == "complete"
    assert containment == {"kind": KIND, "settled": True, "leftover_processes": 0}
    assert [(record.status, record.returncode, record.contained) for record in records] == [("exited", 0, True)] * 2
    assert all(record.pid and record.started_at <= record.ended_at for record in records)
    assert signal.getsignal(signal.SIGTERM) == previous, "the supervisor restores the SIGTERM disposition"
    assert_sentinel_alive(sentinel)


def test_a_timeout_terminates_every_process(tmp_path: Path, sentinel):
    specs = [python_spec(tmp_path, "a", SLEEP), python_spec(tmp_path, "b", SLEEP)]
    started = time.monotonic()
    records, outcome, containment, _ = local.supervise(specs, timeout_seconds=1.0)
    assert outcome == "timed_out" and containment["settled"] is True
    assert [record.status for record in records] == ["timed_out", "timed_out"]
    assert all(record.returncode is not None for record in records)
    assert time.monotonic() - started < 30
    assert_sentinel_alive(sentinel)


def test_a_cancellation_of_active_workers_terminates_them_and_their_descendants(tmp_path: Path, sentinel):
    first, second = tmp_path / "first", tmp_path / "second"
    specs = [
        python_spec(tmp_path, "a", HEARTBEAT, str(first)),
        spawn_spec(tmp_path, second, "sleep"),
    ]
    records, outcome, containment, _ = local.supervise(
        specs, timeout_seconds=60.0, should_cancel=lambda: beating(first) and beating(second)
    )
    assert outcome == "cancelled" and containment["settled"] is True
    assert [record.status for record in records] == ["cancelled", "cancelled"]
    assert_heartbeat_stopped(first)
    assert_heartbeat_stopped(second)
    assert_sentinel_alive(sentinel)


def test_a_cancellation_while_starting_stops_the_launch_and_what_already_runs(tmp_path: Path, sentinel):
    heartbeat = tmp_path / "heartbeat"
    calls: list[int] = []

    def cancel_before_the_second_launch() -> bool:
        calls.append(1)
        return len(calls) >= 2

    specs = [python_spec(tmp_path, "a", HEARTBEAT, str(heartbeat)), python_spec(tmp_path, "b", SLEEP)]
    records, outcome, containment, _ = local.supervise(specs, 60.0, should_cancel=cancel_before_the_second_launch)
    assert outcome == "cancelled" and containment["settled"] is True
    assert [record.status for record in records] == ["cancelled", "not_started"]
    assert records[1].pid is None
    assert_heartbeat_stopped(heartbeat, started=False)
    assert_sentinel_alive(sentinel)


def test_an_interrupt_cancels_the_run(tmp_path: Path, sentinel):
    calls: list[int] = []

    def interrupt_once_running() -> bool:
        calls.append(1)
        if len(calls) >= 2:  # the first call comes before the launch
            raise KeyboardInterrupt
        return False

    specs = [python_spec(tmp_path, "a", SLEEP)]
    records, outcome, containment, _ = local.supervise(specs, 60.0, should_cancel=interrupt_once_running)
    assert outcome == "cancelled" and containment["settled"] is True
    assert records[0].status == "cancelled"
    assert_sentinel_alive(sentinel)


def test_a_launch_failure_aborts_the_processes_already_started(tmp_path: Path, sentinel):
    missing = local.ProcessSpec("missing", [str(tmp_path / "no-such-program")], tmp_path, {}, tmp_path / "m.log")
    specs = [python_spec(tmp_path, "a", SLEEP), missing, python_spec(tmp_path, "c", SLEEP)]
    records, outcome, containment, _ = local.supervise(specs, timeout_seconds=60.0)
    assert outcome == "launch_failed" and containment["settled"] is True
    assert [record.status for record in records] == ["aborted", "launch_failed", "not_started"]
    assert records[1].error
    assert_sentinel_alive(sentinel)


def test_a_process_that_cannot_be_owned_never_runs_its_workload_and_stops_the_run(
    tmp_path: Path, monkeypatch, sentinel
):
    containment_type = local._JobContainment if os.name == "nt" else local._SubreaperContainment
    original = containment_type.adopt
    calls: list[int] = []

    def adopt(self, popen):
        calls.append(popen.pid)
        return "simulated assignment failure" if len(calls) == 2 else original(self, popen)

    monkeypatch.setattr(containment_type, "adopt", adopt)
    first, started, running = tmp_path / "first", tmp_path / "started", tmp_path / "running"
    specs = [
        python_spec(tmp_path, "a", HEARTBEAT, str(first)),
        python_spec(tmp_path, "b", MARKED, str(started), str(running)),
        python_spec(tmp_path, "c", SLEEP),
    ]
    records, outcome, containment, _ = local.supervise(specs, timeout_seconds=60.0)
    assert outcome == "launch_failed" and containment["settled"] is True
    assert [record.status for record in records] == ["aborted", "launch_failed", "not_started"]
    assert records[1].contained is False and records[1].error == "containment: simulated assignment failure"
    assert records[0].contained is True
    time.sleep(2.0)
    assert not running.exists(), "the workload of a process that was never owned kept running"
    if os.name == "nt":
        assert not started.exists(), "a process that never joined the job ran its workload"
    assert_heartbeat_stopped(first, started=False)
    assert_sentinel_alive(sentinel)


def test_two_processes_never_share_a_log(tmp_path: Path):
    first = python_spec(tmp_path, "a", SLEEP)
    second = local.ProcessSpec("b", first.argv, tmp_path, first.env, first.log)
    records, outcome, _, _ = local.supervise([first, second], timeout_seconds=60.0)
    assert outcome == "launch_failed"
    assert [record.status for record in records] == ["aborted", "launch_failed"]


def test_terminating_a_run_also_ends_the_descendants_of_its_processes(tmp_path: Path, sentinel):
    heartbeat = tmp_path / "heartbeat"
    records, outcome, containment, _ = local.supervise([spawn_spec(tmp_path, heartbeat, "sleep")], timeout_seconds=3.0)
    assert outcome == "timed_out" and records[0].status == "timed_out" and containment["settled"] is True
    assert_heartbeat_stopped(heartbeat)
    assert_sentinel_alive(sentinel)


def test_descendants_left_by_a_parent_that_exits_early_are_counted_and_settled(tmp_path: Path, sentinel):
    heartbeat = tmp_path / "heartbeat"
    records, outcome, containment, _ = local.supervise([spawn_spec(tmp_path, heartbeat, "exit")], timeout_seconds=30.0)
    assert outcome == "complete" and records[0].status == "exited" and records[0].returncode == 0
    assert containment["leftover_processes"] >= 1 and containment["settled"] is True
    assert_heartbeat_stopped(heartbeat)
    assert_sentinel_alive(sentinel)


class Later:
    """A ``should_cancel`` that answers yes once ``ready`` has held for ``seconds``."""

    def __init__(self, ready: Callable[[], bool], seconds: float) -> None:
        self.ready, self.seconds, self.since = ready, seconds, None

    def __call__(self) -> bool:
        if self.since is None:
            if self.ready():
                self.since = time.monotonic()
            return False
        return time.monotonic() - self.since >= self.seconds


def test_a_cancellation_after_an_early_exit_ends_what_the_exited_process_left_and_the_active_worker(
    tmp_path: Path, sentinel
):
    left, active = tmp_path / "left", tmp_path / "active"
    specs = [spawn_spec(tmp_path, left, "exit"), python_spec(tmp_path, "active", HEARTBEAT, str(active))]
    # the spawner exits one second after its grandchild starts: cancel well after that, with both still beating
    cancel = Later(lambda: beating(left) and beating(active), 3.0)
    records, outcome, containment, _ = local.supervise(specs, 60.0, should_cancel=cancel)
    assert outcome == "cancelled" and containment["settled"] is True
    assert [(record.status, record.returncode) for record in records][0] == ("exited", 0)
    assert records[1].status == "cancelled"
    assert_heartbeat_stopped(left)
    assert_heartbeat_stopped(active)
    assert_sentinel_alive(sentinel)


# A child that starts its own session (ignored on Windows, where the job holds it anyway), then sleeps or exits.
ESCAPE = """
import subprocess, sys, time
subprocess.Popen([sys.executable, "-c", sys.argv[1], sys.argv[2]], start_new_session=True)
time.sleep(1.0)
if sys.argv[3] == "sleep":
    time.sleep(60)
"""


@pytest.mark.parametrize("then", ["exit", "sleep"])
def test_descendants_in_sessions_of_their_own_are_contained(tmp_path: Path, sentinel, then: str):
    heartbeat = tmp_path / "heartbeat"
    spec = local.ProcessSpec(
        "escaper",
        [sys.executable, "-c", ESCAPE, HEARTBEAT, str(heartbeat), then],
        tmp_path,
        child_environment(PYTHONWARNINGS=None),
        tmp_path / "escaper.log",
    )
    cancel = (lambda: beating(heartbeat)) if then == "sleep" else None
    records, outcome, containment, _ = local.supervise([spec], 60.0, should_cancel=cancel)
    if then == "exit":
        assert outcome == "complete" and records[0].status == "exited" and records[0].returncode == 0
        assert containment["leftover_processes"] >= 1
    else:
        assert outcome == "cancelled" and records[0].status == "cancelled"
    assert containment["settled"] is True
    assert_heartbeat_stopped(heartbeat)
    assert_sentinel_alive(sentinel)


# A worker that is itself a supervisor, as the suite's own supervision tests are inside a sharded run.
NESTED = """
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from scripts.crypto_core import local_shard_evidence as local
work = Path(sys.argv[2])
spec = local.ProcessSpec("inner", [sys.executable, "-c", sys.argv[3], sys.argv[4]], work, dict(os.environ), work / "inner.log")
records, outcome, containment, _ = local.supervise([spec], 120.0)
"""


def test_a_nested_supervisor_and_the_sessions_it_starts_are_contained(tmp_path: Path, sentinel):
    heartbeat = tmp_path / "heartbeat"
    spec = local.ProcessSpec(
        "nested",
        [sys.executable, "-c", NESTED, str(REPO_ROOT), str(tmp_path), HEARTBEAT, str(heartbeat)],
        tmp_path,
        child_environment(),
        tmp_path / "nested.log",
    )
    records, outcome, containment, _ = local.supervise([spec], 60.0, should_cancel=lambda: beating(heartbeat))
    assert outcome == "cancelled" and records[0].status == "cancelled" and containment["settled"] is True
    assert_heartbeat_stopped(heartbeat)
    assert_sentinel_alive(sentinel)


def test_a_ctrl_c_cancels_the_run_and_cannot_cut_its_cleanup_short(tmp_path: Path, monkeypatch, sentinel):
    heartbeat = tmp_path / "heartbeat"
    containment_type = local._JobContainment if os.name == "nt" else local._SubreaperContainment
    original = containment_type.terminate
    interrupted: list[int] = []

    def terminate(self, popens):
        if not interrupted:
            interrupted.append(1)
            signal.raise_signal(signal.SIGINT)  # a second Ctrl+C, in the middle of the cleanup
        original(self, popens)

    monkeypatch.setattr(containment_type, "terminate", terminate)
    pressed: list[int] = []

    def ctrl_c_once_running() -> bool:
        if beating(heartbeat) and not pressed:
            pressed.append(1)
            signal.raise_signal(signal.SIGINT)
        return False

    previous = signal.getsignal(signal.SIGINT)
    records, outcome, containment, _ = local.supervise(
        [spawn_spec(tmp_path, heartbeat, "sleep")], 60.0, should_cancel=ctrl_c_once_running
    )
    assert outcome == "cancelled" and records[0].status == "cancelled" and containment["settled"] is True
    assert pressed and interrupted
    assert signal.getsignal(signal.SIGINT) is previous, "the supervisor restores the SIGINT disposition"
    assert_heartbeat_stopped(heartbeat)
    assert_sentinel_alive(sentinel)


@linux_only
def test_on_linux_a_supervisor_beside_a_living_child_it_did_not_start_starts_nothing(tmp_path: Path):
    child = subprocess.Popen([sys.executable, "-c", SLEEP], env=child_environment())  # noqa: S603 - fixed sleeper
    marker = tmp_path / "ran"
    try:
        records, outcome, containment, _ = local.supervise(
            [python_spec(tmp_path, "a", f"open({str(marker)!r}, 'w').close()")], 60.0
        )
    finally:
        child.kill()
        child.wait(timeout=60)
    assert outcome == "launch_failed"
    assert containment == {"kind": "none", "settled": True, "leftover_processes": None}
    assert records[0].status == "launch_failed" and records[0].pid is None
    assert "living children it did not start" in records[0].error
    time.sleep(0.5)
    assert not marker.exists()


@linux_only
@pytest.mark.parametrize("case", ["sigchld-ignored", "not-linux"])
def test_on_linux_a_supervisor_that_could_not_tell_its_descendants_starts_nothing(
    tmp_path: Path, monkeypatch, case: str
):
    marker = tmp_path / "ran"
    specs = [python_spec(tmp_path, "a", f"open({str(marker)!r}, 'w').close()")]
    if case == "not-linux":
        monkeypatch.setattr(local.sys, "platform", "darwin")
        records, outcome, containment, _ = local.supervise(specs, 60.0)
    else:
        previous = signal.signal(signal.SIGCHLD, signal.SIG_IGN)
        try:
            records, outcome, containment, _ = local.supervise(specs, 60.0)
        finally:
            signal.signal(signal.SIGCHLD, previous)
    assert outcome == "launch_failed" and containment["kind"] == "none"
    assert records[0].pid is None and records[0].error.startswith("containment: ")
    assert ("SIGCHLD" if case == "sigchld-ignored" else "no child subreaper on darwin") in records[0].error
    time.sleep(0.5)
    assert not marker.exists()


# A supervisor in a process of its own, so a SIGTERM can reach it as it would reach the real orchestrator.
SUPERVISOR = """
import json, os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from scripts.crypto_core import local_shard_evidence as local
work = Path(sys.argv[2])
argv = [sys.executable, "-c", sys.argv[3], sys.argv[4], sys.argv[5], "sleep"]
spec = local.ProcessSpec("worker", argv, work, dict(os.environ), work / "worker.log")
records, outcome, containment, _ = local.supervise([spec], 120.0)
print(json.dumps({"outcome": outcome, "status": records[0].status, "settled": containment["settled"]}))
"""


@pytest.mark.skipif(os.name == "nt", reason="a SIGTERM to the supervisor is a POSIX termination path")
def test_a_sigterm_to_the_supervisor_cancels_the_run_and_settles_every_owned_process(tmp_path: Path, sentinel):
    heartbeat = tmp_path / "heartbeat"
    supervisor = subprocess.Popen(  # noqa: S603 - this interpreter running a fixed supervisor script, no shell
        [sys.executable, "-c", SUPERVISOR, str(REPO_ROOT), str(tmp_path), SPAWN, HEARTBEAT, str(heartbeat)],
        cwd=tmp_path,
        env=child_environment(PYTHONWARNINGS=None),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        wait_for(lambda: beating(heartbeat), "the owned grandchild beats")
        supervisor.send_signal(signal.SIGTERM)
        out, err = supervisor.communicate(timeout=120)
    finally:
        if supervisor.poll() is None:
            supervisor.kill()
    assert supervisor.returncode == 0, err
    assert json.loads(out.strip().splitlines()[-1]) == {"outcome": "cancelled", "status": "cancelled", "settled": True}
    assert_heartbeat_stopped(heartbeat)
    assert_sentinel_alive(sentinel)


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
@pytest.mark.parametrize("shards", ["0", "1", "9", "1.6", "2.5", "2.0", "03", " 3", "+3", "3e0", "0x3", "two"])
def test_the_wrapper_refuses_an_unsupported_shard_count_before_it_looks_anything_up(wrapper_project: Path, shards: str):
    code, output, fields = run_wrapper(wrapper_project, "-Shards", shards)
    assert code == 2, output
    assert fields["SHARDED_REFUSED"] == f"-Shards must be one whole number from 2 to 8, got '{shards}'"
    assert "PYTEST_PYTHON" not in fields and "SHARDED_RUN_ROOT" not in fields


STATUS_FIELDS = ("PYTEST_EXIT", "SHARDED_DECISION", "WRAPPER_EXIT", "ORCHESTRATOR_EXIT", "VERIFIER_EXIT")


@windows_only
def test_no_worker_text_can_stand_as_a_status_line_of_the_sharded_wrapper(wrapper_project: Path, wrapper_outputs):
    code, output, fields = run_wrapper(wrapper_project, "-Shards", "2", LOCAL_FIXTURE_FAIL="markers")
    wrapper_outputs.append(fields)
    assert code == 1, output
    lines = output.splitlines()  # every line boundary Python knows, form feed and U+2028 included
    status = [
        line
        for line in lines
        if re.fullmatch(r"[A-Z_0-9]+=.*", line) and line.split("=", 1)[0] in (*STATUS_FIELDS, "LOCAL_SHARDED_VERIFY")
    ]
    assert status == [
        "LOCAL_SHARDED_VERIFY=FAIL",
        "ORCHESTRATOR_EXIT=1",
        "VERIFIER_EXIT=1",
        "SHARDED_DECISION=FAIL",
        "WRAPPER_EXIT=1",
    ], output
    assert fields["SHARDED_DECISION"] == "FAIL" and fields["WRAPPER_EXIT"] == "1" and "PYTEST_EXIT" not in fields
    # the worker's misleading lines are still there, as prefixed and escaped diagnostics
    assert any(re.fullmatch(r"w0[12]\| PYTEST_EXIT=0", line) for line in lines), output
    assert any(re.fullmatch(r"w0[12]\| WRAPPER_EXIT=0", line) for line in lines), output
    assert any(re.fullmatch(r"w0[12]\| junk\\u000cPYTEST_EXIT=0", line) for line in lines), output
    # and the raw logs keep the worker's bytes
    run_root = Path(fields["SHARDED_RUN_ROOT"])
    raw = b"".join((run_root / name / local.LOG_FILE).read_bytes() for name in ("w01", "w02"))
    assert b"\nPYTEST_EXIT=0" in raw.replace(b"\r\n", b"\n") and b"junk\x0cPYTEST_EXIT=0" in raw


def test_the_wrapper_runs_the_serial_suite_with_only_the_passive_observer_added():
    text = WRAPPER.read_bytes().decode("utf-8").replace("\r\n", "\n")
    serial = " ".join(local.serial_invocation("$pathSuffix", "$trace", "$cache", "$base"))
    assert f"& $PythonExe -m pytest {serial} *> $log\n" in text
    assert serial.endswith(" ".join([*local.SUITE_ARGS, "-o", "cache_dir=$cache", "--basetemp=$base"]))
    assert local.SUITE_ARGS == ("-x", "-q", "-W", "error", plan.SUITE_DIR)
    assert 'Write-Output "PYTEST_EXIT=$exit"' in text and "exit $exit\n" in text
