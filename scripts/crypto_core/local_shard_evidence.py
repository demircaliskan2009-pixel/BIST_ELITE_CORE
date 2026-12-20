"""Opt-in sharded local runs of the canonical crypto_core suite, and the passive trace of the serial run.

``scripts/crypto_core/run_full_tests_logged.ps1`` is the only production caller (section 12 of
``docs/crypto_core/agent_workflow.md``).  The serial run stays the default and the authoritative local proof
(``PYTEST_EXIT``); nothing here produces a ``PYTEST_EXIT`` or hosted CI evidence.

* Serial (no ``-Shards``): the wrapper's ``python -m pytest -x -q -W error tests/crypto_core`` loads this module as a
  passive observer (``--local-observe``).  The observer deselects nothing and changes no outcome, warning or exit
  status.  At session end it writes a trace of the collection, the execution order, every phase report, each skip
  and xfail reason and the exit status, bound to the tested inputs at session start and end (``tested_inputs``: the
  git tree of the working state, untracked files included, and the ignored files Python could import or pytest could
  collect), the interpreter, its installed distributions, the environment and the invocation.
* Sharded (``-Shards N``): ``run`` starts, in isolated per-run and per-worker directories, one plugin-free
  ``--collect-only`` of the whole suite and N workers that each run the serial invocation plus ``--local-shard=K/N``
  (the whole-file share of ``ci_shard_plan.assign_files``).  It owns every process before that process runs,
  contains and joins them all, bounds the run in time and resources and writes a receipt with every process exit.
  ``verify`` then re-derives the decision from the receipt, the independent collection and the worker traces alone.
* ``compare``: the node-by-node equivalence of a serial trace and a verified sharded run of the same bytes; the
  evidence that qualifies a sharded profile (section 12).
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import re
import shutil
import signal
import site
import stat
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import IO

import pytest

from scripts.crypto_core import ci_shard_plan as plan
from scripts.crypto_core.ci_shard_evidence import classify

TRACE_SCHEMA = "crypto_core.local.pytest_trace.v1"
RECEIPT_SCHEMA = "crypto_core.local.sharded_run.v1"
VERDICT_SCHEMA = "crypto_core.local.sharded_verdict.v1"
EQUIVALENCE_SCHEMA = "crypto_core.local.serial_sharded_equivalence.v1"
PLUGIN_MODULE = "scripts.crypto_core.local_shard_evidence"

# The serial wrapper's pytest selection and policy.  Every local worker runs exactly these, plus its share.
SUITE_ARGS = ("-x", "-q", "-W", "error", plan.SUITE_DIR)
# The independent collection loads no plugin of this module.  Only pytest.ini's ``-q`` applies, so pytest prints one
# node id per line, then a blank line and the ``N tests collected`` summary.
COLLECT_ARGS = ("--collect-only", "-W", "error", plan.SUITE_DIR)

MIN_SHARDS = 2
MAX_SHARDS = 8
DEFAULT_TIMEOUT_MINUTES = 120
MAX_TIMEOUT_MINUTES = 240
MIN_FREE_DISK_BYTES = 2 * 1024**3
BASE_FREE_MEMORY_BYTES = 2 * 1024**3
FREE_MEMORY_BYTES_PER_WORKER = 1024**3
POLL_SECONDS = 0.5
SAMPLE_SECONDS = 5.0
SETTLE_SECONDS = 60.0
CLOCK_TOLERANCE_SECONDS = 2.0

RECEIPT_FILE = "receipt.json"
REPORT_FILE = "report.json"
LOG_FILE = "pytest.log"
COLLECT_NAME = "collect"

# Environment that can change what pytest collects, how warnings are treated or how the interpreter behaves.
ENVIRONMENT_NAMES = (
    *plan.CANONICAL_ENVIRONMENT,
    "PYTHONHASHSEED",
    "PYTHONPATH",
    "PYTHONSAFEPATH",
    "PYTHONDONTWRITEBYTECODE",
    "PYTHONUTF8",
    "PYTHONIOENCODING",
)
# What every local run must see: the wrapper's warning policy and no injected pytest options or plugins.
LOCAL_ENVIRONMENT = {
    "PYTEST_ADDOPTS": None,
    "PYTEST_PLUGINS": None,
    "PYTEST_DISABLE_PLUGIN_AUTOLOAD": None,
    "PYTHONWARNINGS": "error",
}

# Ignored files that are still inputs of a run: what Python could import (a sourceless ``.pyc`` outside
# ``__pycache__`` included) and what pytest could collect or read its configuration from.  Other ignored files are
# data the suite writes, such as logs and telemetry, and stay outside the binding.
IGNORED_INPUT_SUFFIXES = (".py", ".pyw", ".pyc", ".pyo", ".pyd", ".so", ".pth")
IGNORED_INPUT_NAMES = ("pytest.ini", ".pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg")
# Never walked for ignored inputs: git's own directory, the bytecode caches every run rewrites and, wherever it sits,
# a virtual environment (a directory with ``pyvenv.cfg``), whose packages are bound as installed distributions.
UNWALKED_DIRECTORIES = (".git", "__pycache__", ".venv")
# Make git look at every file itself: no filesystem monitor, untracked cache or stat shortcut may stand in for it.
_GIT_CONFIG = ("-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", "-c", "core.ignoreStat=false")

_RUN_ID = re.compile(r"[A-Za-z0-9_]{1,96}")
_SHARD_SPEC = re.compile(r"([1-9])/([1-9])")
_SHARD_COUNT = re.compile(f"[{MIN_SHARDS}-{MAX_SHARDS}]")
_TREE = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_COLLECTED = re.compile(r"(\d+) tests? collected in \d+(?:\.\d+)?s(?: \([^)]*\))?")
_DUPLICATE = "#duplicate"
_PLUGIN_NAME = "crypto_core_local_trace"


def worker_name(index: int) -> str:
    return f"w{index:02d}"


def worker_invocation(index: int, count: int, run_id: str, directory: Path) -> list[str]:
    """The pytest arguments of local shard ``index`` of ``count`` (``python -m pytest <these>``)."""
    return [
        "-p",
        PLUGIN_MODULE,
        f"--local-shard={index}/{count}",
        f"--local-run-id={run_id}",
        f"--local-report={directory / REPORT_FILE}",
        *SUITE_ARGS,
        "-o",
        f"cache_dir={directory / 'cache'}",
        f"--basetemp={directory / 'basetemp'}",
    ]


def collect_invocation(directory: Path) -> list[str]:
    """The pytest arguments of the independent, plugin-free collection of the whole suite."""
    return [*COLLECT_ARGS, "-o", f"cache_dir={directory / 'cache'}", f"--basetemp={directory / 'basetemp'}"]


def serial_invocation(run_id: str, report: str, cache: str, basetemp: str) -> list[str]:
    """The pytest arguments of the wrapper's serial run with its passive observer."""
    return [
        "-p",
        PLUGIN_MODULE,
        "--local-observe",
        f"--local-run-id={run_id}",
        f"--local-report={report}",
        *SUITE_ARGS,
        "-o",
        f"cache_dir={cache}",
        f"--basetemp={basetemp}",
    ]


# --- identities --------------------------------------------------------------------------------------------------


def interpreter_identity() -> dict[str, str]:
    return {
        "executable": sys.executable,
        "version": sys.version,
        "implementation": platform.python_implementation(),
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
    }


def distributions_identity() -> dict[str, object]:
    """Name and version of every distribution installed in this interpreter's site-packages, as one digest."""
    found = set()
    for distribution in importlib.metadata.distributions(path=site.getsitepackages()):
        name = re.sub(r"[-_.]+", "-", str(distribution.metadata["Name"])).lower()
        found.add(f"{name}=={distribution.version}")
    listing = "\n".join(sorted(found))
    return {"count": len(found), "sha256": hashlib.sha256(listing.encode("utf-8")).hexdigest()}


def environment_snapshot(environ: Mapping[str, str] | None = None) -> dict[str, str | None]:
    source = os.environ if environ is None else environ
    return {name: source.get(name) for name in ENVIRONMENT_NAMES}


def _git_executable() -> str:
    executable = shutil.which("git")
    if executable is None:
        raise RuntimeError("git is required to bind a local run to the tested bytes")
    return executable


def _git_output(root: Path, args: Sequence[str], env: Mapping[str, str]) -> str:
    completed = subprocess.run(  # noqa: S603 - fixed git argv, no shell, no caller-supplied executable
        [_git_executable(), *_GIT_CONFIG, *args],
        cwd=root,
        env=dict(env),
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        error = completed.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {error[:300]}")
    return completed.stdout.decode("utf-8")  # strict: an undecodable path is no binding


def _run_git(root: Path, args: Sequence[str], env: Mapping[str, str]) -> str:
    return _git_output(root, args, env).strip()


def _git_paths(root: Path, args: Sequence[str], env: Mapping[str, str]) -> list[str]:
    """The NUL-separated entries a ``git ls-files -z`` listing prints."""
    return [entry for entry in _git_output(root, args, env).split("\0") if entry]


def _git_environment() -> dict[str, str]:
    return {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}


def working_tree_id(root: Path, scratch: Path) -> str:
    """The git tree id of the working state of ``root``: exactly what ``git add -A`` would stage.

    Computed in a throwaway copy of the index under ``scratch``; the real index, every ref and the working files stay
    untouched (git only adds unreferenced objects to its object store).
    """
    env = _git_environment()
    index = Path(_run_git(root, ["rev-parse", "--git-path", "index"], env))
    if not index.is_absolute():
        index = root / index
    temporary = scratch / f".tree-{uuid.uuid4().hex}.index"
    env["GIT_INDEX_FILE"] = str(temporary)
    try:
        if index.is_file():
            shutil.copyfile(index, temporary)
        _run_git(root, ["add", "-A"], env)
        tree = _run_git(root, ["write-tree"], env)
    finally:
        for leftover in (temporary, temporary.with_name(temporary.name + ".lock")):
            with contextlib.suppress(FileNotFoundError):
                leftover.unlink()
    if _TREE.fullmatch(tree) is None:
        raise RuntimeError(f"git write-tree returned {tree!r}")
    return tree


def _is_ignored_input(relative: str) -> bool:
    parts = relative.split("/")
    name = parts[-1]
    return not any(part in UNWALKED_DIRECTORIES for part in parts[:-1]) and (
        name.endswith(IGNORED_INPUT_SUFFIXES) or name in IGNORED_INPUT_NAMES
    )


def _is_link(path: str) -> bool:
    return os.path.islink(path) or bool(getattr(os.path, "isjunction", lambda _: False)(path))


def _raise(error: OSError) -> None:
    raise error


def _ignored_inputs(root: Path, env: Mapping[str, str]) -> list[str]:
    """Ignored, untracked files that are inputs (``IGNORED_INPUT_SUFFIXES``/``IGNORED_INPUT_NAMES``), as git paths.

    git lists an ignored directory as one entry; such a directory is walked, except the directories in
    ``UNWALKED_DIRECTORIES``, virtual environments and links.  An unreadable directory is an error, never a gap.
    """
    found = []
    for entry in _git_paths(
        root, ["ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"], env
    ):
        if not entry.endswith("/"):
            if _is_ignored_input(entry):
                found.append(entry)
            continue
        top = entry.rstrip("/")
        if any(part in UNWALKED_DIRECTORIES for part in top.split("/")) or (root / top / "pyvenv.cfg").exists():
            continue
        if _is_link(str(root / top)):
            continue
        for current, directories, files in os.walk(root / top, onerror=_raise):
            directories[:] = sorted(
                name
                for name in directories
                if name not in UNWALKED_DIRECTORIES
                and not _is_link(os.path.join(current, name))
                and not os.path.exists(os.path.join(current, name, "pyvenv.cfg"))
            )
            relative = Path(current).relative_to(root).as_posix()
            found.extend(f"{relative}/{name}" for name in sorted(files) if _is_ignored_input(f"{relative}/{name}"))
    return found


def _content_digest(root: Path, relative: str) -> str:
    """The digest of the raw bytes of a working file (of its target text for a link), or ``missing``."""
    path = root / relative
    try:
        mode = os.lstat(path).st_mode
    except FileNotFoundError:
        return "missing"
    if stat.S_ISLNK(mode):
        return "link:" + hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
    if not stat.S_ISREG(mode):
        raise RuntimeError(f"unsupported working entry {relative!r} (a submodule or special file)")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tested_inputs(root: Path, scratch: Path) -> dict[str, object]:
    """What a run of ``root`` tests, kept apart from the git identity of the same state.

    ``tree`` is the git tree of the working state (``working_tree_id``).  ``sha256`` digests the raw bytes of every
    tracked file, every untracked file git would stage and every ignored input (``_ignored_inputs``), path by path, so
    it binds what pytest actually imports even where git normalises or hides content.  The git state is refused when an
    index flag can hide a change (assume-unchanged, skip-worktree), an entry is unmerged or ``root`` is not the top of
    its working tree.  ``started_at``/``finished_at`` bracket the reading.
    """
    started_at = time.time()
    env = _git_environment()
    top = _run_git(root, ["rev-parse", "--show-toplevel"], env)
    if os.path.normcase(os.path.realpath(top)) != os.path.normcase(os.path.realpath(root)):
        raise RuntimeError(f"{root} is not the top of its git working tree ({top})")
    tracked = []
    flagged = []
    for entry in _git_paths(root, ["ls-files", "-z", "-v"], env):
        tag, _, relative = entry.partition(" ")
        if tag != "H" or not relative:
            flagged.append(entry)
        tracked.append(relative)
    if flagged:
        raise RuntimeError(
            f"unsupported index state: {len(flagged)} entries are flagged assume-unchanged, skip-worktree or "
            f"unmerged, e.g. {flagged[0]!r}"
        )
    untracked = _git_paths(root, ["ls-files", "-z", "--others", "--exclude-standard"], env)
    ignored = _ignored_inputs(root, env)
    tree = working_tree_id(root, scratch)
    manifest = sorted(
        f"{kind}\t{relative}\t{_content_digest(root, relative)}"
        for kind, paths in (("tracked", tracked), ("untracked", untracked), ("ignored", ignored))
        for relative in paths
    )
    return {
        "tree": tree,
        "sha256": hashlib.sha256("\n".join(manifest).encode("utf-8", "surrogateescape")).hexdigest(),
        "files": len(manifest),
        "ignored_inputs": len(ignored),
        "started_at": started_at,
        "finished_at": time.time(),
    }


def _safe_inputs(root: Path, scratch: Path) -> tuple[dict[str, object] | None, str | None]:
    try:
        return tested_inputs(root, scratch), None
    except (OSError, RuntimeError, UnicodeError) as error:
        return None, str(error)[:300]


INPUT_IDENTITY = ("tree", "sha256", "files", "ignored_inputs")


def input_identity(inputs: Mapping[str, object]) -> dict[str, object]:
    """The part of a ``tested_inputs`` binding that names the bytes (not when they were read)."""
    return {name: inputs[name] for name in INPUT_IDENTITY}


def _peak_memory_bytes() -> int | None:
    """This process's peak working set (Windows) or maximum resident set (Linux), if the platform reports it."""
    try:
        if os.name == "nt":
            import ctypes  # noqa: PLC0415 - Windows-only

            class Counters(ctypes.Structure):
                _fields_ = [
                    ("cb", ctypes.c_uint32),
                    ("PageFaultCount", ctypes.c_uint32),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            kernel32 = ctypes.WinDLL("kernel32")
            kernel32.GetCurrentProcess.restype = ctypes.c_void_p
            kernel32.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
            counters = Counters()
            counters.cb = ctypes.sizeof(counters)
            if kernel32.K32GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
                return int(counters.PeakWorkingSetSize)
            return None
        import resource  # noqa: PLC0415 - POSIX-only

        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    except (OSError, AttributeError, ValueError):
        return None


def _memory_status() -> tuple[int, int] | None:
    """``(available, total)`` physical memory in bytes, if the platform reports it."""
    try:
        if os.name == "nt":
            import ctypes  # noqa: PLC0415 - Windows-only

            class Status(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_uint32),
                    ("dwMemoryLoad", ctypes.c_uint32),
                    ("ullTotalPhys", ctypes.c_uint64),
                    ("ullAvailPhys", ctypes.c_uint64),
                    ("ullTotalPageFile", ctypes.c_uint64),
                    ("ullAvailPageFile", ctypes.c_uint64),
                    ("ullTotalVirtual", ctypes.c_uint64),
                    ("ullAvailVirtual", ctypes.c_uint64),
                    ("ullAvailExtendedVirtual", ctypes.c_uint64),
                ]

            status = Status()
            status.dwLength = ctypes.sizeof(status)
            if ctypes.WinDLL("kernel32").GlobalMemoryStatusEx(ctypes.byref(status)):
                return int(status.ullAvailPhys), int(status.ullTotalPhys)
            return None
        page = os.sysconf("SC_PAGE_SIZE")
        return os.sysconf("SC_AVPHYS_PAGES") * page, os.sysconf("SC_PHYS_PAGES") * page
    except (OSError, AttributeError, ValueError):
        return None


# --- the pytest plugin: passive serial observer and local shard ---------------------------------------------------


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("crypto_core local trace")
    group.addoption("--local-shard", default=None, metavar="K/N", help="run local shard K of N (whole test files)")
    group.addoption("--local-observe", action="store_true", default=False, help="observe the serial run passively")
    group.addoption("--local-run-id", default=None, metavar="ID", help="identity of the local run")
    group.addoption("--local-report", default=None, metavar="FILE", help="new file for the trace")


def pytest_configure(config: pytest.Config) -> None:
    config.pluginmanager.register(LocalTrace.from_config(config), _PLUGIN_NAME)


class LocalTrace:
    """Records the collection, execution order and every phase report; a shard also keeps only its share."""

    def __init__(
        self, *, mode: str, run_id: str, index: int | None, count: int | None, report: Path, root: Path
    ) -> None:
        self.mode = mode
        self.run_id = run_id
        self.index = index
        self.count = count
        self.report = report
        self.root = root
        self.started_at = time.time()
        self.invocation: list[str] = []
        self.collection: list[str] = []
        self.selected: list[str] = []
        self.executed: list[str] = []
        self.phases: dict[str, dict[str, tuple[str, bool]]] = {}
        self.details: dict[str, dict[str, object]] = {}
        self.inputs_start: dict[str, object] | None = None
        self.inputs_end: dict[str, object] | None = None
        self.inputs_error: str | None = None

    @classmethod
    def from_config(cls, config: pytest.Config) -> LocalTrace:
        spec = config.getoption("--local-shard")
        observe = bool(config.getoption("--local-observe"))
        run_id = config.getoption("--local-run-id")
        report = config.getoption("--local-report")
        if (spec is None) == (not observe):
            raise pytest.UsageError(
                "crypto_core local trace: give exactly one of --local-shard=K/N and --local-observe"
            )
        if run_id is None or _RUN_ID.fullmatch(run_id) is None:
            raise pytest.UsageError("crypto_core local trace: --local-run-id must be 1-96 letters, digits or _")
        if report is None or not Path(report).is_absolute():
            raise pytest.UsageError("crypto_core local trace: --local-report must be an absolute file path")
        report_path = Path(report)
        if report_path.exists() or report_path.is_symlink():
            raise pytest.UsageError(f"crypto_core local trace: {report_path} already exists")
        if not report_path.parent.is_dir():
            raise pytest.UsageError(f"crypto_core local trace: the directory of {report_path} does not exist")
        index = count = None
        if spec is not None:
            match = _SHARD_SPEC.fullmatch(spec)
            if match is None or not (
                1 <= int(match.group(1)) <= int(match.group(2)) and MIN_SHARDS <= int(match.group(2)) <= MAX_SHARDS
            ):
                raise pytest.UsageError(
                    f"crypto_core local trace: --local-shard must be K/N with 1 <= K <= N and "
                    f"{MIN_SHARDS} <= N <= {MAX_SHARDS}, got {spec!r}"
                )
            index, count = int(match.group(1)), int(match.group(2))
        trace = cls(
            mode="shard" if spec is not None else "serial",
            run_id=run_id,
            index=index,
            count=count,
            report=report_path,
            root=Path(config.invocation_params.dir).resolve(),
        )
        trace.invocation = list(config.invocation_params.args)
        if trace.mode == "serial":
            trace.inputs_start, trace.inputs_error = _safe_inputs(trace.root, report_path.parent)
        return trace

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, session: pytest.Session, config: pytest.Config, items: list) -> None:
        # trylast: record the collection exactly as every other plugin and conftest left it.
        self.collection = [item.nodeid for item in items]
        if self.mode == "shard" and items:
            assignment = plan.assign_files(plan.files_in_order(self.collection), self.count)
            keep = [item for item in items if assignment[plan.node_file(item.nodeid)] == self.index]
            drop = [item for item in items if assignment[plan.node_file(item.nodeid)] != self.index]
            if drop:
                config.hook.pytest_deselected(items=drop)
            items[:] = keep
        self.selected = [item.nodeid for item in items]

    def pytest_runtest_logstart(self, nodeid: str, location: tuple) -> None:
        self.executed.append(nodeid)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        phases = self.phases.setdefault(report.nodeid, {})
        key = report.when if report.when not in phases else report.when + _DUPLICATE
        phases[key] = (report.outcome, hasattr(report, "wasxfail"))
        detail = self.details.setdefault(report.nodeid, {"skip_reason": None, "xfail_reason": None, "duration": 0.0})
        detail["duration"] = float(detail["duration"]) + float(report.duration)
        if report.skipped and isinstance(report.longrepr, tuple) and len(report.longrepr) == 3:
            detail["skip_reason"] = str(report.longrepr[2])
        if hasattr(report, "wasxfail"):
            detail["xfail_reason"] = str(report.wasxfail)

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self, session: pytest.Session, exitstatus: int) -> None:
        reporter = session.config.pluginmanager.get_plugin("terminalreporter")
        if self.mode == "serial":
            self.inputs_end, error = _safe_inputs(self.root, self.report.parent)
            self.inputs_error = self.inputs_error or error
        try:
            self._write(int(exitstatus))
        except Exception as error:  # the serial observer must never turn into a pytest internal error
            if reporter is not None:
                reporter.write_line("")  # end pytest's last progress line first
                reporter.write_line(f"crypto_core local trace NOT written: {error}", red=True)
            if self.mode == "shard":
                session.exitstatus = pytest.ExitCode.INTERNAL_ERROR
            return
        if self.mode == "shard" and reporter is not None:
            reporter.write_line("")  # end pytest's last progress line first
            reporter.write_line(
                f"crypto_core local shard {self.index}/{self.count}: {len(self.selected)} of {len(self.collection)} "
                f"collected tests selected; trace written to {self.report}"
            )

    def _write(self, exitstatus: int) -> None:
        results = {}
        for nodeid, phases in self.phases.items():
            detail = self.details[nodeid]
            results[nodeid] = {
                "outcome": classify(phases),
                "phases": [[key, outcome, wasxfail] for key, (outcome, wasxfail) in phases.items()],
                "skip_reason": detail["skip_reason"],
                "xfail_reason": detail["xfail_reason"],
                "duration_s": round(float(detail["duration"]), 6),
            }
        trace = {
            "schema": TRACE_SCHEMA,
            "mode": self.mode,
            "run_id": self.run_id,
            "shard_index": self.index,
            "shard_count": self.count,
            "report": str(self.report),
            "root": str(self.root),
            "invocation": self.invocation,
            "interpreter": interpreter_identity(),
            "distributions": distributions_identity(),
            "environment": environment_snapshot(),
            "pid": os.getpid(),
            "started_at": self.started_at,
            "finished_at": time.time(),
            "inputs_start": self.inputs_start,
            "inputs_end": self.inputs_end,
            "inputs_error": self.inputs_error,
            "collection": self.collection,
            "selected": self.selected,
            "executed": self.executed,
            "results": results,
            "exitstatus": exitstatus,
            "peak_memory_bytes": _peak_memory_bytes(),
        }
        text = json.dumps(trace, ensure_ascii=True, separators=(",", ":")) + "\n"
        with self.report.open("xb") as handle:
            handle.write(text.encode("ascii"))


# --- process supervision ------------------------------------------------------------------------------------------


@dataclass
class ProcessSpec:
    name: str
    argv: list[str]
    cwd: Path
    env: dict[str, str]
    log: Path


@dataclass
class ProcessRecord:
    """One supervised process.  ``status``: exited, timed_out, cancelled, aborted, launch_failed, not_started or
    unsettled (still alive after termination)."""

    name: str
    argv: list[str]
    log: str
    pid: int | None = None
    started_at: float | None = None
    ended_at: float | None = None
    returncode: int | None = None
    status: str = "not_started"
    error: str | None = None
    contained: bool | None = None


class _SessionContainment:
    """POSIX: every process leads its own session, set up before its program runs, so its whole process group is owned.

    ``start_new_session`` makes the child call ``setsid`` before ``exec``; ``Popen`` returns only after the ``exec``,
    and fails if ``setsid`` failed.  ``adopt`` then proves the child leads its own group.  A descendant that leaves the
    group by starting its own session is outside this containment.
    """

    kind = "posix-session"

    def popen_kwargs(self) -> dict[str, object]:
        return {"start_new_session": True}

    def adopt(self, popen: subprocess.Popen) -> str | None:
        try:
            group = os.getpgid(popen.pid)  # type: ignore[attr-defined]
        except OSError as error:
            return f"getpgid({popen.pid}) failed: {error}"
        return None if group == popen.pid else f"process {popen.pid} is in process group {group}, not its own"

    def release(self, popen: subprocess.Popen) -> str | None:
        return None  # already running inside its own session

    @staticmethod
    def _group_alive(popen: subprocess.Popen) -> bool:
        try:
            os.killpg(popen.pid, 0)  # type: ignore[attr-defined]
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True

    def terminate(self, popens: Sequence[subprocess.Popen]) -> None:
        # A group id stays reserved while its leader is unreaped or the group has a member; only then is it signalled,
        # so a reused process id can never be hit.
        for popen in popens:
            if popen.returncode is None or self._group_alive(popen):
                with contextlib.suppress(ProcessLookupError, PermissionError):
                    os.killpg(popen.pid, signal.SIGKILL)  # type: ignore[attr-defined]
            if popen.returncode is None:
                with contextlib.suppress(OSError):
                    popen.kill()

    def remaining(self, popens: Sequence[subprocess.Popen]) -> int | None:
        """How many owned process groups still have a member (a zombie awaiting its reaper included)."""
        return sum(1 for popen in popens if self._group_alive(popen))

    def accounting(self) -> dict[str, object]:
        return {}

    def close(self, popens: Sequence[subprocess.Popen]) -> None:
        self.terminate(popens)  # last resort: nothing owned outlives the supervisor's return


class _JobContainment:
    """Windows: every process starts suspended, joins one job object and only then runs.

    The job kills all its members when it is terminated or its last handle closes, so a member's descendants (a venv
    interpreter is a redirector that starts the base interpreter as its child) stay inside it, and killing this
    supervisor kills every process it started.  A process that cannot join is killed before it ever runs.
    """

    kind = "windows-job-object"
    _KILL_ON_JOB_CLOSE = 0x2000
    _EXTENDED_LIMITS = 9
    _BASIC_ACCOUNTING = 1
    _CREATE_SUSPENDED = 0x00000004
    _SNAPSHOT_THREADS = 0x00000004
    _THREAD_SUSPEND_RESUME = 0x0002

    def __init__(self) -> None:
        import ctypes  # noqa: PLC0415 - Windows-only

        self._ctypes = ctypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle, dword, boolean = ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int
        k32.CreateJobObjectW.restype = handle
        k32.CreateJobObjectW.argtypes = [handle, ctypes.c_wchar_p]
        k32.SetInformationJobObject.argtypes = [handle, ctypes.c_int, handle, dword]
        k32.QueryInformationJobObject.argtypes = [handle, ctypes.c_int, handle, dword, handle]
        k32.AssignProcessToJobObject.argtypes = [handle, handle]
        k32.TerminateJobObject.argtypes = [handle, ctypes.c_uint]
        k32.OpenProcess.restype = handle
        k32.OpenProcess.argtypes = [dword, boolean, dword]
        k32.IsProcessInJob.argtypes = [handle, handle, ctypes.POINTER(boolean)]
        k32.CreateToolhelp32Snapshot.restype = handle
        k32.CreateToolhelp32Snapshot.argtypes = [dword, dword]
        k32.Thread32First.argtypes = [handle, handle]
        k32.Thread32Next.argtypes = [handle, handle]
        k32.OpenThread.restype = handle
        k32.OpenThread.argtypes = [dword, boolean, dword]
        k32.ResumeThread.restype = dword
        k32.ResumeThread.argtypes = [handle]
        k32.CloseHandle.argtypes = [handle]
        self._k32 = k32

        class Basic(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", dword),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", dword),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", dword),
                ("SchedulingClass", dword),
            ]

        class Extended(ctypes.Structure):
            _fields_ = [
                ("BasicLimitInformation", Basic),
                ("IoInfo", ctypes.c_uint64 * 6),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t),
            ]

        class Accounting(ctypes.Structure):
            _fields_ = [
                ("TotalUserTime", ctypes.c_int64),
                ("TotalKernelTime", ctypes.c_int64),
                ("ThisPeriodTotalUserTime", ctypes.c_int64),
                ("ThisPeriodTotalKernelTime", ctypes.c_int64),
                ("TotalPageFaultCount", dword),
                ("TotalProcesses", dword),
                ("ActiveProcesses", dword),
                ("TotalTerminatedProcesses", dword),
            ]

        class ThreadEntry(ctypes.Structure):
            _fields_ = [
                ("dwSize", dword),
                ("cntUsage", dword),
                ("th32ThreadID", dword),
                ("th32OwnerProcessID", dword),
                ("tpBasePri", ctypes.c_int32),
                ("tpDeltaPri", ctypes.c_int32),
                ("dwFlags", dword),
            ]

        self._extended_type, self._accounting_type, self._thread_type = Extended, Accounting, ThreadEntry
        self._job = k32.CreateJobObjectW(None, None)
        if not self._job:
            raise OSError(ctypes.get_last_error(), "CreateJobObjectW failed")
        limits = Extended()
        limits.BasicLimitInformation.LimitFlags = self._KILL_ON_JOB_CLOSE
        if not k32.SetInformationJobObject(
            self._job, self._EXTENDED_LIMITS, ctypes.byref(limits), ctypes.sizeof(limits)
        ):
            error = ctypes.get_last_error()
            k32.CloseHandle(self._job)
            raise OSError(error, "SetInformationJobObject failed")

    def popen_kwargs(self) -> dict[str, object]:
        return {"creationflags": self._CREATE_SUSPENDED}

    def adopt(self, popen: subprocess.Popen) -> str | None:
        ctypes, k32 = self._ctypes, self._k32
        process = k32.OpenProcess(0x0100 | 0x0001 | 0x1000, False, popen.pid)  # SET_QUOTA | TERMINATE | QUERY_LIMITED
        if not process:
            return f"OpenProcess({popen.pid}) failed: error {ctypes.get_last_error()}"
        try:
            if not k32.AssignProcessToJobObject(self._job, process):
                return f"AssignProcessToJobObject({popen.pid}) failed: error {ctypes.get_last_error()}"
            member = ctypes.c_int(0)
            if not (k32.IsProcessInJob(process, self._job, ctypes.byref(member)) and member.value):
                return f"process {popen.pid} is not a member of the job after its assignment"
            return None
        finally:
            k32.CloseHandle(process)

    def release(self, popen: subprocess.Popen) -> str | None:
        """Resume the threads of a suspended, adopted process (a new process has exactly its main thread)."""
        ctypes, k32 = self._ctypes, self._k32
        snapshot = k32.CreateToolhelp32Snapshot(self._SNAPSHOT_THREADS, 0)
        if not snapshot or snapshot == ctypes.c_void_p(-1).value:
            return f"CreateToolhelp32Snapshot failed: error {ctypes.get_last_error()}"
        resumed, failures = 0, []
        try:
            entry = self._thread_type()
            entry.dwSize = ctypes.sizeof(entry)
            more = k32.Thread32First(snapshot, ctypes.byref(entry))
            while more:
                if entry.th32OwnerProcessID == popen.pid:
                    thread = k32.OpenThread(self._THREAD_SUSPEND_RESUME, False, entry.th32ThreadID)
                    if not thread:
                        failures.append(f"OpenThread({entry.th32ThreadID}) error {ctypes.get_last_error()}")
                    else:
                        try:
                            if k32.ResumeThread(thread) == 0xFFFFFFFF:
                                failures.append(f"ResumeThread({entry.th32ThreadID}) error {ctypes.get_last_error()}")
                            else:
                                resumed += 1
                        finally:
                            k32.CloseHandle(thread)
                entry.dwSize = ctypes.sizeof(entry)
                more = k32.Thread32Next(snapshot, ctypes.byref(entry))
        finally:
            k32.CloseHandle(snapshot)
        if failures:
            return "; ".join(failures)[:300]
        return None if resumed else f"no thread of process {popen.pid} to resume"

    def terminate(self, popens: Sequence[subprocess.Popen]) -> None:
        self._k32.TerminateJobObject(self._job, 1)
        for popen in popens:  # a process that never joined the job
            with contextlib.suppress(OSError):
                popen.kill()

    def _usage(self) -> object | None:
        ctypes, k32 = self._ctypes, self._k32
        usage = self._accounting_type()
        if k32.QueryInformationJobObject(
            self._job, self._BASIC_ACCOUNTING, ctypes.byref(usage), ctypes.sizeof(usage), None
        ):
            return usage
        return None

    def remaining(self, popens: Sequence[subprocess.Popen]) -> int | None:
        """How many processes of the job are still alive (``None`` if the job cannot be queried)."""
        usage = self._usage()
        return None if usage is None else int(usage.ActiveProcesses)

    def accounting(self) -> dict[str, object]:
        ctypes, k32 = self._ctypes, self._k32
        usage, limits = self._usage(), self._extended_type()
        result: dict[str, object] = {}
        if usage is not None:
            result.update(
                {
                    "cpu_user_seconds": usage.TotalUserTime / 1e7,
                    "cpu_kernel_seconds": usage.TotalKernelTime / 1e7,
                    "total_processes": int(usage.TotalProcesses),
                    "active_processes": int(usage.ActiveProcesses),
                    "terminated_processes": int(usage.TotalTerminatedProcesses),
                }
            )
        if k32.QueryInformationJobObject(
            self._job, self._EXTENDED_LIMITS, ctypes.byref(limits), ctypes.sizeof(limits), None
        ):
            result.update(
                {
                    "peak_job_commit_bytes": int(limits.PeakJobMemoryUsed),
                    "peak_process_commit_bytes": int(limits.PeakProcessMemoryUsed),
                }
            )
        return result

    def close(self, popens: Sequence[subprocess.Popen]) -> None:
        self._k32.CloseHandle(self._job)  # kills any process still in the job


CONTAINMENT_KINDS = (_JobContainment.kind, _SessionContainment.kind)


def _containment() -> _JobContainment | _SessionContainment:
    return _JobContainment() if os.name == "nt" else _SessionContainment()


class _Sampler:
    """Lowest available memory and free disk seen while the processes run."""

    def __init__(self, disk_root: Path) -> None:
        self.disk_root = disk_root
        self.min_free_memory: int | None = None
        self.min_free_disk: int | None = None
        self.samples = 0
        self._next = 0.0

    def sample(self) -> None:
        memory = _memory_status()
        if memory is not None:
            self.min_free_memory = memory[0] if self.min_free_memory is None else min(self.min_free_memory, memory[0])
        with contextlib.suppress(OSError):
            free = shutil.disk_usage(self.disk_root).free
            self.min_free_disk = free if self.min_free_disk is None else min(self.min_free_disk, free)
        self.samples += 1

    def maybe_sample(self) -> None:
        now = time.monotonic()
        if now >= self._next:
            self.sample()
            self._next = now + SAMPLE_SECONDS


@contextlib.contextmanager
def _termination_requests(requests: list[int]):
    """While supervising, a SIGTERM to this process requests cancellation instead of killing only the supervisor.

    Signal handlers can only be set in the main thread; elsewhere the default disposition stays.
    """
    if threading.current_thread() is not threading.main_thread() or not hasattr(signal, "SIGTERM"):
        yield
        return
    previous = signal.signal(signal.SIGTERM, lambda signum, frame: requests.append(signum))
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, signal.SIG_DFL if previous is None else previous)


def _settle(containment: _JobContainment | _SessionContainment, owned: Sequence[subprocess.Popen]) -> bool:
    """Wait until no owned process remains; False if one is still alive after ``SETTLE_SECONDS`` or cannot be told."""
    deadline = time.monotonic() + SETTLE_SECONDS
    while True:
        alive = containment.remaining(owned)
        if alive == 0:
            return True
        if alive is None or time.monotonic() >= deadline:
            return False
        time.sleep(0.05)


def supervise(
    specs: Sequence[ProcessSpec],
    timeout_seconds: float,
    sampler: _Sampler | None = None,
    should_cancel: Callable[[], bool] | None = None,
) -> tuple[list[ProcessRecord], str, dict[str, object], dict[str, object]]:
    """Start every spec, contain and join them all: ``(records, outcome, containment, accounting)``.

    Each process is owned before its program runs (``popen_kwargs``/``adopt``/``release``); a process that cannot be
    owned is killed and fails the launch.  Outcome ``complete`` means every process ran to its own exit (whatever its
    code).  A launch failure, the timeout or a cancellation (``KeyboardInterrupt``, SIGTERM or ``should_cancel``, also
    while processes are still being started) terminates every owned process and its contained descendants, and is the
    outcome.  ``containment`` names the kind, the owned processes still alive after every supervised process had
    exited on its own (``leftover_processes``, a complete run only) and whether nothing owned remained at the end
    (``settled``).  Nothing is retried.
    """
    records = [ProcessRecord(name=spec.name, argv=list(spec.argv), log=str(spec.log)) for spec in specs]
    containment = _containment()
    running: dict[int, tuple[subprocess.Popen, IO[bytes]]] = {}
    finished: list[subprocess.Popen] = []
    owned: list[subprocess.Popen] = []
    outcome = "complete"
    refused: int | None = None
    requests: list[int] = []
    leftover: int | None = None
    settled = False
    accounting: dict[str, object] = {}

    def cancelled() -> bool:
        return bool(requests) or (should_cancel is not None and bool(should_cancel()))

    def finish(index: int, status: str, code: int | None) -> None:
        popen, handle = running.pop(index)
        handle.close()
        finished.append(popen)
        records[index].status = status
        records[index].returncode = code
        records[index].ended_at = time.time()

    with _termination_requests(requests):
        try:
            try:
                for index, spec in enumerate(specs):
                    if cancelled():
                        outcome = "cancelled"
                        break
                    record = records[index]
                    try:
                        handle = spec.log.open("xb")
                    except OSError as error:
                        record.status, record.error, outcome = "launch_failed", f"log: {error}", "launch_failed"
                        break
                    launched_at = time.time()
                    try:
                        popen = subprocess.Popen(  # noqa: S603 - this interpreter, fixed pytest argv, no shell
                            spec.argv,
                            cwd=spec.cwd,
                            env=spec.env,
                            stdin=subprocess.DEVNULL,
                            stdout=handle,
                            stderr=subprocess.STDOUT,
                            **containment.popen_kwargs(),
                        )
                    except OSError as error:
                        handle.close()
                        record.status, record.error, outcome = "launch_failed", str(error)[:300], "launch_failed"
                        break
                    running[index] = (popen, handle)
                    record.pid, record.started_at, record.status = popen.pid, launched_at, "running"
                    error = containment.adopt(popen)
                    if error is None:
                        owned.append(popen)
                        error = containment.release(popen)
                    record.contained = error is None
                    if error is not None:
                        record.error = f"containment: {error}"[:300]
                        outcome, refused = "launch_failed", index
                        break
                deadline = time.monotonic() + timeout_seconds
                while running and outcome == "complete":
                    for index, (popen, _) in list(running.items()):
                        code = popen.poll()
                        if code is not None:
                            finish(index, "exited", code)
                    if not running:
                        break
                    if cancelled():
                        outcome = "cancelled"
                    elif time.monotonic() >= deadline:
                        outcome = "timed_out"
                    else:
                        if sampler is not None:
                            sampler.maybe_sample()
                        time.sleep(POLL_SECONDS)
            except KeyboardInterrupt:
                outcome = "cancelled"
            if running:
                status = {"timed_out": "timed_out", "launch_failed": "aborted"}.get(outcome, "cancelled")
                containment.terminate([popen for popen, _ in running.values()])
                for index, (popen, _) in list(running.items()):
                    try:
                        code = popen.wait(timeout=SETTLE_SECONDS)
                    except subprocess.TimeoutExpired:
                        records[index].error = "still alive after termination"
                        finish(index, "unsettled", None)
                    else:
                        finish(index, "launch_failed" if index == refused else status, code)
            if outcome == "complete":
                leftover = containment.remaining(owned)
                if leftover:
                    containment.terminate(owned)
            settled = _settle(containment, owned)
            if sampler is not None:
                sampler.sample()
            accounting = containment.accounting()
        finally:
            containment.close(owned)
    state = {"kind": containment.kind, "settled": settled, "leftover_processes": leftover}
    return records, outcome, state, accounting


# --- the sharded run ----------------------------------------------------------------------------------------------


def _sha256_file(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def preflight(root: Path, shards: int, run_root: Path, environ: Mapping[str, str]) -> list[str]:
    """Reasons not to start a sharded run at all."""
    problems = []
    if type(shards) is not int or not MIN_SHARDS <= shards <= MAX_SHARDS:
        return [f"shards must be a whole number within {MIN_SHARDS}..{MAX_SHARDS}, got {shards!r}"]
    cpus = os.cpu_count() or 1
    if shards > cpus:
        problems.append(f"{shards} shards exceed the {cpus} logical processors of this host")
    for name, required in LOCAL_ENVIRONMENT.items():
        if environ.get(name) != required:
            problems.append(f"environment {name} is {environ.get(name)!r}, the local run requires {required!r}")
    if not (root / plan.SUITE_DIR).is_dir():
        problems.append(f"{root} has no {plan.SUITE_DIR}")
    if run_root.exists() or run_root.is_symlink():
        problems.append(f"run directory {run_root} already exists")
    elif not run_root.parent.is_dir():
        problems.append(f"the parent of the run directory {run_root} does not exist")
    else:
        free_disk = shutil.disk_usage(run_root.parent).free
        if free_disk < MIN_FREE_DISK_BYTES:
            problems.append(f"{free_disk} bytes free on the run drive, below {MIN_FREE_DISK_BYTES}")
    memory = _memory_status()
    needed = BASE_FREE_MEMORY_BYTES + shards * FREE_MEMORY_BYTES_PER_WORKER
    if memory is not None and memory[0] < needed:
        problems.append(f"{memory[0]} bytes of memory available, below the {needed} that {shards} workers need")
    return problems


def run_sharded(root: Path, shards: int, run_root: Path, run_id: str, timeout_minutes: int, out: IO[str]) -> int:
    """Run the whole suite in ``shards`` contained local workers plus one independent collection; write the receipt."""
    root = root.resolve()
    if _RUN_ID.fullmatch(run_id) is None:
        out.write(f"LOCAL_SHARDED_REFUSED: run id {run_id!r} must be 1-96 letters, digits or _\n")
        return 2
    if type(timeout_minutes) is not int or not 1 <= timeout_minutes <= MAX_TIMEOUT_MINUTES:
        out.write(f"LOCAL_SHARDED_REFUSED: timeout must be within 1..{MAX_TIMEOUT_MINUTES} minutes\n")
        return 2
    problems = preflight(root, shards, run_root, os.environ)
    if problems:
        for problem in problems:
            out.write(f"LOCAL_SHARDED_REFUSED: {one_line(problem)}\n")
        return 2
    run_root.mkdir()
    run_root = run_root.resolve()
    started_at = time.time()
    memory = _memory_status()
    sampler = _Sampler(run_root)
    sampler.sample()
    specs: list[ProcessSpec] = []
    for name, argv in [
        (COLLECT_NAME, collect_invocation(run_root / COLLECT_NAME)),
        *[
            (worker_name(index), worker_invocation(index, shards, run_id, run_root / worker_name(index)))
            for index in range(1, shards + 1)
        ],
    ]:
        directory = run_root / name
        (directory / "tmp").mkdir(parents=True)
        env = dict(os.environ)
        for variable in ("TMP", "TEMP", "TMPDIR"):
            env[variable] = str(directory / "tmp")
        specs.append(ProcessSpec(name, [sys.executable, "-m", "pytest", *argv], root, env, directory / LOG_FILE))
    # The bindings bracket every process: read before the first starts and after the last has settled.
    inputs_before, inputs_error = _safe_inputs(root, run_root)
    inputs_after = None
    if inputs_before is None:
        records = [ProcessRecord(name=spec.name, argv=spec.argv, log=str(spec.log)) for spec in specs]
        outcome, containment, accounting = (
            "inputs_unavailable",
            {"kind": "none", "settled": True, "leftover_processes": None},
            {},
        )
    else:
        records, outcome, containment, accounting = supervise(specs, timeout_minutes * 60.0, sampler)
        inputs_after, error = _safe_inputs(root, run_root)
        inputs_error = inputs_error or error
    finished_at = time.time()
    processes = []
    for spec, record in zip(specs, records):
        entry = asdict(record)
        entry["log_sha256"] = _sha256_file(spec.log)
        report = spec.log.parent / REPORT_FILE
        entry["report"] = str(report) if spec.name != COLLECT_NAME else None
        entry["report_sha256"] = _sha256_file(report) if spec.name != COLLECT_NAME else None
        processes.append(entry)
    receipt = {
        "schema": RECEIPT_SCHEMA,
        "run_id": run_id,
        "shards": shards,
        "root": str(root),
        "run_root": str(run_root),
        "interpreter": interpreter_identity(),
        "distributions": distributions_identity(),
        "environment": environment_snapshot(),
        "started_at": started_at,
        "finished_at": finished_at,
        "timeout_seconds": timeout_minutes * 60,
        "inputs_before": inputs_before,
        "inputs_after": inputs_after,
        "inputs_error": inputs_error,
        "outcome": outcome,
        "containment": containment,
        "resources": {
            "cpu_count": os.cpu_count(),
            "total_memory_bytes": memory[1] if memory else None,
            "free_memory_bytes_at_start": memory[0] if memory else None,
            "min_free_memory_bytes": sampler.min_free_memory,
            "min_free_disk_bytes": sampler.min_free_disk,
            "samples": sampler.samples,
            **accounting,
        },
        "processes": processes,
    }
    with (run_root / RECEIPT_FILE).open("xb") as handle:
        handle.write((json.dumps(receipt, ensure_ascii=True, indent=1) + "\n").encode("ascii"))
    out.write(
        f"LOCAL_SHARDED_RUN={run_id} shards={shards} containment={containment['kind']} "
        f"settled={containment['settled']} leftover_processes={containment['leftover_processes']}\n"
    )
    passed = outcome == "complete" and containment["settled"] is True and containment["leftover_processes"] == 0
    for spec, entry in zip(specs, processes):
        elapsed = (entry["ended_at"] - entry["started_at"]) if entry["ended_at"] and entry["started_at"] else None
        timing = f" elapsed={elapsed:.1f}s" if elapsed is not None else ""
        if spec.name == COLLECT_NAME:
            out.write(f"COLLECT_PROCESS_EXIT={entry['returncode']} status={entry['status']}{timing}\n")
        else:
            runner = _runner_exit(Path(entry["report"]))
            label = spec.name[1:]
            out.write(
                f"SHARD_{label}_PROCESS_EXIT={entry['returncode']} SHARD_{label}_RUNNER_EXIT={runner} "
                f"status={entry['status']}{timing}\n"
            )
            passed = passed and runner == "0"
        passed = passed and entry["status"] == "exited" and entry["returncode"] == 0 and entry["contained"] is True
    out.write(
        f"ORCHESTRATION={'COMPLETE' if outcome == 'complete' else outcome.upper()} elapsed={finished_at - started_at:.1f}s\n"
    )
    return 0 if passed else 1


def _runner_exit(report: Path) -> str:
    """The exit status pytest recorded in a worker's trace, or ``MISSING``/``UNREADABLE``."""
    if not report.is_file():
        return "MISSING"
    try:
        value = _loads(report.read_bytes().decode("ascii")).get("exitstatus")
    except (OSError, ValueError, AttributeError):
        return "UNREADABLE"
    return str(value) if type(value) is int else "UNREADABLE"


# --- strict reading -----------------------------------------------------------------------------------------------


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(name: str) -> object:
    raise ValueError(f"non-finite JSON number {name}")


def _finite_float(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise ValueError(f"non-finite JSON number {text}")
    return value


def _loads(text: str) -> object:
    return json.loads(
        text, object_pairs_hook=_unique_object, parse_constant=_reject_constant, parse_float=_finite_float
    )


def _is(value: object, kinds: tuple[type, ...]) -> bool:
    if isinstance(value, bool) and bool not in kinds:
        return False
    return isinstance(value, kinds)


_NUMBER = (int, float)
_OPTIONAL_STR = (str, type(None))
_OPTIONAL_INT = (int, type(None))
_OPTIONAL_DICT = (dict, type(None))
TRACE_FIELDS: dict[str, tuple[type, ...]] = {
    "schema": (str,),
    "mode": (str,),
    "run_id": (str,),
    "shard_index": _OPTIONAL_INT,
    "shard_count": _OPTIONAL_INT,
    "report": (str,),
    "root": (str,),
    "invocation": (list,),
    "interpreter": (dict,),
    "distributions": (dict,),
    "environment": (dict,),
    "pid": (int,),
    "started_at": _NUMBER,
    "finished_at": _NUMBER,
    "inputs_start": _OPTIONAL_DICT,
    "inputs_end": _OPTIONAL_DICT,
    "inputs_error": _OPTIONAL_STR,
    "collection": (list,),
    "selected": (list,),
    "executed": (list,),
    "results": (dict,),
    "exitstatus": (int,),
    "peak_memory_bytes": _OPTIONAL_INT,
}
RECEIPT_FIELDS: dict[str, tuple[type, ...]] = {
    "schema": (str,),
    "run_id": (str,),
    "shards": (int,),
    "root": (str,),
    "run_root": (str,),
    "interpreter": (dict,),
    "distributions": (dict,),
    "environment": (dict,),
    "started_at": _NUMBER,
    "finished_at": _NUMBER,
    "timeout_seconds": (int,),
    "inputs_before": _OPTIONAL_DICT,
    "inputs_after": _OPTIONAL_DICT,
    "inputs_error": _OPTIONAL_STR,
    "outcome": (str,),
    "containment": (dict,),
    "resources": (dict,),
    "processes": (list,),
}
PROCESS_FIELDS: dict[str, tuple[type, ...]] = {
    "name": (str,),
    "argv": (list,),
    "log": (str,),
    "pid": _OPTIONAL_INT,
    "started_at": (int, float, type(None)),
    "ended_at": (int, float, type(None)),
    "returncode": _OPTIONAL_INT,
    "status": (str,),
    "error": _OPTIONAL_STR,
    "contained": (bool, type(None)),
    "log_sha256": _OPTIONAL_STR,
    "report": _OPTIONAL_STR,
    "report_sha256": _OPTIONAL_STR,
}
RESULT_FIELDS: dict[str, tuple[type, ...]] = {
    "outcome": (str,),
    "phases": (list,),
    "skip_reason": _OPTIONAL_STR,
    "xfail_reason": _OPTIONAL_STR,
    "duration_s": _NUMBER,
}
INPUTS_FIELDS: dict[str, tuple[type, ...]] = {
    "tree": (str,),
    "sha256": (str,),
    "files": (int,),
    "ignored_inputs": (int,),
    "started_at": _NUMBER,
    "finished_at": _NUMBER,
}
CONTAINMENT_FIELDS: dict[str, tuple[type, ...]] = {
    "kind": (str,),
    "settled": (bool,),
    "leftover_processes": _OPTIONAL_INT,
}


def _shape_problems(label: str, value: object, fields: Mapping[str, tuple[type, ...]]) -> list[str]:
    if not isinstance(value, dict):
        return [f"{label} is not a JSON object"]
    if set(value) != set(fields):
        return [
            f"{label} fields differ: missing {sorted(set(fields) - set(value))}, unexpected {sorted(set(value) - set(fields))}"
        ]
    return [f"{label}.{name} has the wrong type" for name, kinds in fields.items() if not _is(value[name], kinds)]


def _read_json(path: Path, label: str) -> tuple[object | None, list[str]]:
    try:
        return _loads(path.read_bytes().decode("ascii")), []
    except FileNotFoundError:
        return None, [f"{label} {path} is missing"]
    except (OSError, ValueError) as error:
        return None, [f"{label} {path} is not valid ASCII JSON ({type(error).__name__}: {str(error)[:120]})"]


def _same_path(left: str, right: str) -> bool:
    return os.path.normcase(os.path.abspath(left)) == os.path.normcase(os.path.abspath(right))


def parse_collection_log(data: bytes) -> tuple[list[str] | None, list[str]]:
    """Node ids of a plugin-free ``pytest --collect-only`` at verbosity -1: ids, a blank line, the summary."""
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        return None, ["the independent collection log is not ASCII"]
    lines = text.splitlines()
    if "" not in lines:
        return None, ["the independent collection log has no blank line before its summary"]
    blank = lines.index("")
    nodes, tail = lines[:blank], [line for line in lines[blank + 1 :] if line]
    problems = []
    if len(tail) != 1 or (summary := _COLLECTED.fullmatch(tail[0])) is None:
        return None, [f"the independent collection log does not end with one summary line: {tail[-3:]!r}"]
    malformed = [
        node for node in nodes if "::" not in node or node != node.strip() or not node.startswith(plan.SUITE_DIR + "/")
    ]
    if malformed:
        problems.append(
            f"the independent collection lists {len(malformed)} lines that are no node ids, e.g. {malformed[0]!r}"
        )
    if int(summary.group(1)) != len(nodes):
        problems.append(f"the independent collection lists {len(nodes)} node ids but reports {summary.group(1)}")
    return (None if problems else nodes), problems


def _file_groups(nodeids: Sequence[str]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {}
    for nodeid in nodeids:
        groups.setdefault(plan.node_file(nodeid), []).append(nodeid)
    return groups


def split_files(nodeids: Sequence[str]) -> list[str]:
    """Test files whose tests do not form one contiguous block, as pytest always collects them."""
    blocks = [
        plan.node_file(nodeid)
        for position, nodeid in enumerate(nodeids)
        if position == 0 or plan.node_file(nodeids[position - 1]) != plan.node_file(nodeid)
    ]
    return sorted(path for path, count in Counter(blocks).items() if count > 1)


def collection_differences(
    label: str, collection: Sequence[str], expected: Sequence[str]
) -> tuple[list[str], list[str]]:
    """``(problems, files_with_another_inner_order)``: the same files in the same order with the same node sets.

    Node order inside a file may legitimately differ between processes (parametrization over a hash-ordered set), so
    it is reported, never a failure.  Nothing is sorted away: a repeated node id, or a file whose tests are not one
    contiguous block, fails.
    """
    if len(set(collection)) != len(collection):
        repeated = next(nodeid for nodeid, count in Counter(collection).items() if count > 1)
        return [f"{label} lists node id {repeated!r} more than once"], []
    split = split_files(collection)
    if split:
        return [f"{label} interleaves the tests of {split[0]} with another file's"], []
    got, want = _file_groups(collection), _file_groups(expected)
    if list(got) != list(want):
        missing, extra = len(set(want) - set(got)), len(set(got) - set(want))
        return [
            f"{label} collected other test files or another file order ({missing} files missing, {extra} extra)"
        ], []
    problems, varied = [], []
    for path, nodes in want.items():
        if set(got[path]) != set(nodes):
            missing, extra = sorted(set(nodes) - set(got[path])), sorted(set(got[path]) - set(nodes))
            problems.append(
                f"{label} collected other tests in {path} ({len(missing)} missing, {len(extra)} extra, "
                f"e.g. {(missing or extra)[0]!r})"
            )
        elif got[path] != nodes:
            varied.append(path)
    return problems, varied


PHASE_OUTCOMES = ("passed", "failed", "skipped")
# Which reasons a test with each accepted outcome carries: (skip reason, xfail reason).  A skip's report always
# holds pytest's (path, line, reason) triple; an xfail or xpass always sets ``wasxfail`` and never that triple.
REASONS_OF_OUTCOME = {
    "passed": (False, False),
    "skipped": (True, False),
    "xfailed": (False, True),
    "xpassed": (False, True),
}


def phase_problem(phases: object) -> str | None:
    """Why ``phases`` cannot be the reports of one test's pytest run protocol, or None if it can.

    Each record is ``[when, outcome, wasxfail]``.  pytest reports setup, then call only when setup passed, then
    teardown, each once and in that order (``runtestprotocol``); every outcome is passed, failed or skipped, and
    ``wasxfail`` marks only a skip (an xfail, in any phase) or a passed call (an xpass).
    """
    if not isinstance(phases, list):
        return "phases are not a list"
    for item in phases:
        if not (
            isinstance(item, list)
            and len(item) == 3
            and _is(item[0], (str,))
            and _is(item[1], (str,))
            and _is(item[2], (bool,))
        ):
            return f"malformed phase record {item!r}"
        if item[1] not in PHASE_OUTCOMES:
            return f"phase {item[0]!r} has outcome {item[1]!r}"
    names = [item[0] for item in phases]
    setup_passed = bool(phases) and phases[0][0] == "setup" and phases[0][1] == "passed"
    lifecycle = ["setup", "call", "teardown"] if setup_passed else ["setup", "teardown"]
    if names != lifecycle:
        return f"phases {names} are not the pytest run protocol {lifecycle}"
    for when, outcome, wasxfail in phases:
        if wasxfail and not (outcome == "skipped" or (when == "call" and outcome == "passed")):
            return f"phase {when!r} is {outcome} and cannot carry an xfail"
    return None


def _result_problems(label: str, results: Mapping[str, object], expected: Sequence[str]) -> list[str]:
    """Every expected node, and no other, has exactly one complete, consistent result with an accepted outcome.

    Every record is validated before it is classified, so a record ``classify`` would read past (an unknown phase,
    an unknown outcome, a missing or extra phase) never counts.
    """
    problems = []
    if set(results) != set(expected):
        problems.append(
            f"{label} has results for {len(set(results) & set(expected))} of {len(expected)} expected tests and "
            f"{len(set(results) - set(expected))} others"
        )
    rejected = []
    for nodeid in expected:
        if nodeid not in results:
            continue
        entry = results[nodeid]
        shape = _shape_problems(f"{label} result {nodeid}", entry, RESULT_FIELDS)
        if shape:
            problems.extend(shape[:1])
            continue
        broken = phase_problem(entry["phases"])
        if broken is not None:
            problems.append(f"{label} result {nodeid}: {broken}")
            continue
        if not (math.isfinite(entry["duration_s"]) and entry["duration_s"] >= 0):
            problems.append(f"{label} result {nodeid} has duration {entry['duration_s']!r}")
            continue
        outcome = classify({when: (state, wasxfail) for when, state, wasxfail in entry["phases"]})
        if outcome != entry["outcome"]:
            problems.append(f"{label} result {nodeid} claims {entry['outcome']!r} but its phases give {outcome!r}")
        elif outcome not in plan.ACCEPTED_OUTCOMES:
            rejected.append((nodeid, outcome))
        elif REASONS_OF_OUTCOME[outcome] != (entry["skip_reason"] is not None, entry["xfail_reason"] is not None):
            problems.append(
                f"{label} result {nodeid} is {outcome} with skip reason {entry['skip_reason']!r} and xfail reason "
                f"{entry['xfail_reason']!r}"
            )
    if rejected:
        problems.append(f"{label}: {len(rejected)} tests did not pass, e.g. {rejected[0][0]} -> {rejected[0][1]}")
    return problems


def _inputs_problems(label: str, inputs: object) -> list[str]:
    """A ``tested_inputs`` binding of the right shape: git tree and content digest, counts, an ordered reading."""
    shape = _shape_problems(label, inputs, INPUTS_FIELDS)
    if shape:
        return shape
    problems = []
    if _TREE.fullmatch(inputs["tree"]) is None:
        problems.append(f"{label}.tree is not a git tree id")
    if _SHA256.fullmatch(inputs["sha256"]) is None:
        problems.append(f"{label}.sha256 is not a SHA-256 digest")
    if inputs["files"] < 0 or not 0 <= inputs["ignored_inputs"] <= inputs["files"]:
        problems.append(f"{label} counts are inconsistent")
    if not inputs["started_at"] <= inputs["finished_at"]:
        problems.append(f"{label} was read backwards in time")
    return problems


def _describe(inputs: Mapping[str, object]) -> str:
    return f"tree {inputs['tree']}, inputs {inputs['sha256'][:16]}"


# --- verification -------------------------------------------------------------------------------------------------


InputsOf = Callable[[Path], tuple[dict | None, str | None]]


def _current_inputs(root: Path) -> tuple[dict[str, object] | None, str | None]:
    with tempfile.TemporaryDirectory(prefix="crypto-core-inputs-") as scratch:
        return _safe_inputs(root, Path(scratch))


# Evidence that passes the shape checks can still be malformed inside (a non-string node id, a missing nested key);
# reading it then fails, and a failed read is a failed decision, never a crash.
_MALFORMED = (KeyError, TypeError, IndexError, AttributeError, ValueError)


def verify_run(run_root: Path, inputs_of: InputsOf = _current_inputs) -> dict:
    """Re-derive a sharded run's decision from its receipt, independent collection and worker traces alone."""
    try:
        return _verify_run(run_root, inputs_of)
    except _MALFORMED as error:
        return _verdict({"malformed": [f"malformed evidence: {type(error).__name__}: {error}"]}, {})


def _verify_run(run_root: Path, inputs_of: InputsOf) -> dict:
    sections: dict[str, list[str]] = {}
    summary: dict[str, object] = {"run_root": str(run_root)}
    run_root = run_root.resolve()
    receipt, problems = _read_json(run_root / RECEIPT_FILE, "receipt")
    if receipt is not None:
        problems += _shape_problems("receipt", receipt, RECEIPT_FIELDS)
    sections["receipt"] = problems
    if problems:
        return _verdict(sections, summary)
    shards = receipt["shards"]
    before, after = receipt["inputs_before"], receipt["inputs_after"]
    summary.update(
        {
            "run_id": receipt["run_id"],
            "shards": shards,
            "tree": before.get("tree") if isinstance(before, dict) else None,
            "inputs_sha256": before.get("sha256") if isinstance(before, dict) else None,
        }
    )
    problems += [
        message
        for condition, message in (
            (receipt["schema"] == RECEIPT_SCHEMA, f"receipt schema is {receipt['schema']!r}"),
            (_RUN_ID.fullmatch(receipt["run_id"]) is not None, "receipt run id is malformed"),
            (MIN_SHARDS <= shards <= MAX_SHARDS, f"receipt shards {shards} outside {MIN_SHARDS}..{MAX_SHARDS}"),
            (
                _same_path(receipt["run_root"], str(run_root)),
                f"receipt names run directory {receipt['run_root']}, not {run_root}",
            ),
            (receipt["outcome"] == "complete", f"the run did not complete: {receipt['outcome']}"),
            (receipt["started_at"] <= receipt["finished_at"], "receipt finished before it started"),
        )
        if not condition
    ]
    for name, required in LOCAL_ENVIRONMENT.items():
        if receipt["environment"].get(name) != required:
            problems.append(f"receipt environment {name} is {receipt['environment'].get(name)!r}, not {required!r}")
    containment = receipt["containment"]
    shape = _shape_problems("receipt containment", containment, CONTAINMENT_FIELDS)
    problems += shape
    if not shape:
        if containment["kind"] not in CONTAINMENT_KINDS:
            problems.append(f"receipt containment {containment['kind']!r} is not a supported containment")
        if containment["settled"] is not True:
            problems.append("an owned process was still alive, or could not be told dead, when the run ended")
        if containment["leftover_processes"] != 0:
            problems.append(
                f"owned processes outlived the processes that started them: {containment['leftover_processes']!r}"
            )
    sections["receipt"] = problems
    # tested inputs: bound before the first process and after the last, unchanged, and still the current state
    input_problems = []
    bracket: tuple[float, float] | None = None
    if before is None or after is None:
        input_problems.append(
            f"the run is not bound to its tested inputs: {receipt['inputs_error'] or 'no binding recorded'}"
        )
    else:
        input_problems += _inputs_problems("receipt inputs_before", before)
        input_problems += _inputs_problems("receipt inputs_after", after)
    if not input_problems:
        if input_identity(before) != input_identity(after):
            input_problems.append(
                f"the tested inputs changed during the run ({_describe(before)} -> {_describe(after)})"
            )
        elif not (
            receipt["started_at"] <= before["started_at"]
            and before["finished_at"] <= after["started_at"]
            and after["finished_at"] <= receipt["finished_at"]
        ):
            input_problems.append("the input bindings do not bracket the run")
        else:
            bracket = (before["finished_at"], after["started_at"])
            current, error = inputs_of(Path(receipt["root"]))
            if current is None or input_identity(current) != input_identity(before):
                now = _describe(current) if current is not None else error
                input_problems.append(f"stale: the run tested {_describe(before)}, the working state is now {now}")
    sections["bytes"] = input_problems
    # processes and their exits
    expected_names = [COLLECT_NAME] + [worker_name(index) for index in range(1, shards + 1)]
    process_problems: list[str] = []
    processes: dict[str, dict] = {}
    for index, entry in enumerate(receipt["processes"]):
        shape = _shape_problems(f"process {index}", entry, PROCESS_FIELDS)
        if shape:
            process_problems.extend(shape)
            continue
        if entry["name"] in processes:
            process_problems.append(f"process {entry['name']} is listed twice")
        processes[entry["name"]] = entry
    if list(processes) != expected_names and not process_problems:
        process_problems.append(f"receipt processes {list(processes)} are not {expected_names}")
    pids = Counter(entry["pid"] for entry in processes.values())
    window = bracket or (receipt["started_at"], receipt["finished_at"])
    for name in expected_names:
        entry = processes.get(name)
        if entry is None:
            continue
        directory = run_root / name
        if not _same_path(entry["log"], str(directory / LOG_FILE)):
            process_problems.append(f"{name}: log {entry['log']} is outside its own directory")
        if entry["status"] != "exited" or entry["returncode"] != 0:
            process_problems.append(f"{name}: status {entry['status']}, process exit {entry['returncode']}")
        if entry["contained"] is not True:
            process_problems.append(f"{name}: no containment evidence ({entry['error'] or 'contained is not true'})")
        if entry["pid"] is None or entry["pid"] <= 0:
            process_problems.append(f"{name}: no valid process id ({entry['pid']!r})")
        elif pids[entry["pid"]] > 1:
            process_problems.append(f"{name}: process id {entry['pid']} also names another process of the run")
        started, ended = entry["started_at"], entry["ended_at"]
        if started is None or ended is None or started > ended:
            process_problems.append(f"{name}: no consistent start and end time ({started!r}, {ended!r})")
        elif not window[0] <= started <= ended <= window[1]:
            process_problems.append(f"{name}: ran outside the input bindings of the run")
        if entry["log_sha256"] is None or _sha256_file(directory / LOG_FILE) != entry["log_sha256"]:
            process_problems.append(f"{name}: log digest does not match the receipt")
        argv = entry["argv"]
        index = expected_names.index(name)
        wanted = (
            collect_invocation(directory)
            if name == COLLECT_NAME
            else worker_invocation(index, shards, receipt["run_id"], directory)
        )
        if argv[1:] != ["-m", "pytest", *wanted] or not _same_path(str(argv[0]), receipt["interpreter"]["executable"]):
            process_problems.append(f"{name}: argv is not the canonical invocation")
        if name != COLLECT_NAME and (
            entry["report"] is None
            or not _same_path(entry["report"], str(directory / REPORT_FILE))
            or entry["report_sha256"] is None
            or _sha256_file(directory / REPORT_FILE) != entry["report_sha256"]
        ):
            process_problems.append(f"{name}: trace missing or its digest does not match the receipt")
    sections["processes"] = process_problems
    # the independent collection
    expected: list[str] | None = None
    try:
        expected, problems = parse_collection_log((run_root / COLLECT_NAME / LOG_FILE).read_bytes())
    except OSError as error:
        problems = [f"the independent collection log is unreadable ({error})"]
    if expected is not None and not expected:
        problems.append("the independent collection is empty")
    if expected is not None and len(set(expected)) != len(expected):
        problems.append("the independent collection lists a node id twice")
    if expected is not None and split_files(expected):
        problems.append(f"the independent collection interleaves the tests of {split_files(expected)[0]}")
    sections["collection"] = problems
    if expected is None or problems:
        return _verdict(sections, summary)
    files = plan.files_in_order(expected)
    summary.update({"collected": len(expected), "files": len(files)})
    # worker traces
    assignment = plan.assign_files(files, shards)
    worker_problems: list[str] = []
    traces: dict[int, dict] = {}
    for index in range(1, shards + 1):
        name = worker_name(index)
        trace, problems = _read_json(run_root / name / REPORT_FILE, f"{name} trace")
        if trace is not None:
            problems += _shape_problems(f"{name} trace", trace, TRACE_FIELDS)
        if problems:
            worker_problems.extend(problems)
            continue
        directory = run_root / name
        checks = (
            (trace["schema"] == TRACE_SCHEMA, f"schema {trace['schema']!r}"),
            (trace["mode"] == "shard", f"mode {trace['mode']!r}"),
            (trace["run_id"] == receipt["run_id"], f"run id {trace['run_id']!r} belongs to another run"),
            (
                (trace["shard_index"], trace["shard_count"]) == (index, shards),
                f"shard {trace['shard_index']}/{trace['shard_count']}",
            ),
            (_same_path(trace["report"], str(directory / REPORT_FILE)), "trace names another file"),
            (_same_path(trace["root"], receipt["root"]), f"root {trace['root']}"),
            (
                trace["invocation"] == worker_invocation(index, shards, receipt["run_id"], directory),
                "not the canonical worker invocation",
            ),
            (trace["interpreter"] == receipt["interpreter"], "another interpreter"),
            (trace["distributions"] == receipt["distributions"], "other installed distributions"),
            (trace["environment"] == receipt["environment"], "another environment"),
            (trace["exitstatus"] == 0, f"pytest exit status {trace['exitstatus']}"),
            (
                receipt["started_at"] - CLOCK_TOLERANCE_SECONDS
                <= trace["started_at"]
                <= trace["finished_at"]
                <= receipt["finished_at"] + CLOCK_TOLERANCE_SECONDS,
                "trace times fall outside the run",
            ),
        )
        worker_problems += [f"{name}: {message}" for ok, message in checks if not ok]
        traces[index] = trace
    sections["workers"] = worker_problems
    if worker_problems:
        return _verdict(sections, summary)
    # collection, plan shares, execution and outcomes
    suite_problems: list[str] = []
    varied: set[str] = set()
    covered: set[str] = set()
    sizes = []
    tally: Counter = Counter()
    for index, trace in traces.items():
        name = worker_name(index)
        problems, inner = collection_differences(f"{name} collection", trace["collection"], expected)
        suite_problems += problems
        varied.update(inner)
        if problems:
            continue
        share = [nodeid for nodeid in trace["collection"] if assignment[plan.node_file(nodeid)] == index]
        if trace["selected"] != share:
            suite_problems.append(f"{name}: the selection is not its whole-file plan share in its own collection order")
        if not share:
            suite_problems.append(f"{name}: its plan share is empty")
        if trace["executed"] != trace["selected"]:
            suite_problems.append(f"{name}: the executed sequence is not exactly its selection, once each, in order")
        if covered & set(share):
            suite_problems.append(f"{name}: its share overlaps another worker's")
        covered |= set(share)
        suite_problems += _result_problems(name, trace["results"], trace["selected"])
        sizes.append(len(trace["selected"]))
        tally.update(entry.get("outcome") for entry in trace["results"].values() if isinstance(entry, dict))
    if not suite_problems and covered != set(expected):
        suite_problems.append(f"the workers ran {len(covered & set(expected))} of {len(expected)} collected tests")
    sections["suite"] = suite_problems
    summary.update(
        {"selected_per_worker": sizes, "outcomes": dict(sorted(tally.items())), "inner_order_variance": sorted(varied)}
    )
    summary["timing"] = _timing(receipt)
    summary["resources"] = receipt["resources"]
    summary["containment"] = receipt["containment"]
    return _verdict(sections, summary)


def _timing(receipt: Mapping[str, object]) -> dict[str, object]:
    durations = {}
    for entry in receipt["processes"]:
        if isinstance(entry, dict) and _is(entry.get("started_at"), _NUMBER) and _is(entry.get("ended_at"), _NUMBER):
            durations[entry["name"]] = round(entry["ended_at"] - entry["started_at"], 3)
    workers = {name: value for name, value in durations.items() if name != COLLECT_NAME}
    slowest = max(workers, key=workers.get) if workers else None
    return {
        "elapsed_s": round(receipt["finished_at"] - receipt["started_at"], 3),
        "collect_s": durations.get(COLLECT_NAME),
        "worker_s": workers,
        "slowest_worker": slowest,
        "slowest_worker_s": workers.get(slowest) if slowest else None,
        "sum_worker_s": round(sum(workers.values()), 3),
    }


def _verdict(sections: Mapping[str, list[str]], summary: Mapping[str, object]) -> dict:
    violations = [problem for problems in sections.values() for problem in problems]
    return {
        "schema": VERDICT_SCHEMA,
        "decision": "FAIL" if violations else "PASS",
        "sections": dict(sections),
        "violations": violations,
        "summary": dict(summary),
    }


# --- serial / sharded equivalence ---------------------------------------------------------------------------------


def compare_serial(serial_trace: Path, run_root: Path, inputs_of: InputsOf = _current_inputs) -> dict:
    """Node-by-node equivalence of a serial trace and a verified sharded run of the same tested inputs."""
    try:
        return _compare_serial(serial_trace, run_root, inputs_of)
    except _MALFORMED as error:
        return _equivalence({"malformed": [f"malformed evidence: {type(error).__name__}: {error}"]}, {}, [])


def _serial_binding_problems(trace: Mapping[str, object], receipt: Mapping[str, object]) -> list[str]:
    """The serial run read the same tested inputs at its start and end as the sharded run, around its own run."""
    start, end = trace["inputs_start"], trace["inputs_end"]
    if start is None or end is None:
        return [f"serial: not bound to its tested inputs: {trace['inputs_error'] or 'no binding recorded'}"]
    problems = [
        f"serial: {problem}"
        for problem in _inputs_problems("inputs_start", start) + _inputs_problems("inputs_end", end)
    ]
    if problems:
        return problems
    if input_identity(start) != input_identity(end):
        return [f"serial: the tested inputs changed during the run ({_describe(start)} -> {_describe(end)})"]
    if input_identity(start) != input_identity(receipt["inputs_before"]):
        return [f"serial: tested {_describe(start)}, the sharded run tested {_describe(receipt['inputs_before'])}"]
    if not (
        trace["started_at"] <= start["started_at"]
        and start["finished_at"] <= end["started_at"]
        and end["finished_at"] <= trace["finished_at"]
    ):
        return ["serial: the input bindings do not bracket the serial run"]
    return []


def _compare_serial(serial_trace: Path, run_root: Path, inputs_of: InputsOf) -> dict:
    verdict = verify_run(run_root, inputs_of)
    sections: dict[str, list[str]] = {"sharded_run": [f"sharded run: {problem}" for problem in verdict["violations"]]}
    summary: dict[str, object] = {"sharded": verdict["summary"]}
    trace, problems = _read_json(serial_trace, "serial trace")
    if trace is not None:
        problems += _shape_problems("serial trace", trace, TRACE_FIELDS)
    sections["serial"] = problems
    if problems or verdict["decision"] != "PASS":
        return _equivalence(sections, summary, [])
    run_root = run_root.resolve()
    receipt = _loads((run_root / RECEIPT_FILE).read_bytes().decode("ascii"))
    invocation = trace["invocation"]
    shaped = (
        len(invocation) >= 3
        and invocation[-3] == "-o"
        and invocation[-2].startswith("cache_dir=")
        and invocation[-1].startswith("--basetemp=")
    )
    canonical = shaped and invocation == serial_invocation(
        trace["run_id"], trace["report"], invocation[-2][len("cache_dir=") :], invocation[-1][len("--basetemp=") :]
    )
    checks = (
        (trace["schema"] == TRACE_SCHEMA, f"schema {trace['schema']!r}"),
        (
            trace["mode"] == "serial" and trace["shard_index"] is None and trace["shard_count"] is None,
            "not a serial trace",
        ),
        (_same_path(trace["report"], str(serial_trace)), "the trace names another file"),
        (canonical, "not the canonical serial invocation"),
        (trace["exitstatus"] == 0, f"serial pytest exit status {trace['exitstatus']}"),
        (_same_path(trace["root"], receipt["root"]), "another checkout"),
        (trace["interpreter"] == receipt["interpreter"], "another interpreter"),
        (trace["distributions"] == receipt["distributions"], "other installed distributions"),
        (trace["environment"] == receipt["environment"], "another environment"),
        (trace["selected"] == trace["collection"], "the serial run deselected tests"),
        (
            trace["executed"] == trace["collection"],
            "the serial run did not execute its collection exactly once, in order",
        ),
    )
    problems += [f"serial: {message}" for ok, message in checks if not ok]
    problems += _serial_binding_problems(trace, receipt)
    expected, _ = parse_collection_log((run_root / COLLECT_NAME / LOG_FILE).read_bytes())
    collection_problems, varied = collection_differences("serial collection", trace["collection"], expected or [])
    problems += collection_problems
    problems += _result_problems("serial", trace["results"], trace["collection"])
    sections["serial"] = problems
    if problems:
        return _equivalence(sections, summary, [])
    sharded: dict[str, dict] = {}
    sharded_basetemp: dict[str, list[tuple[str, str]]] = {}
    for index in range(1, receipt["shards"] + 1):
        worker = _loads((run_root / worker_name(index) / REPORT_FILE).read_bytes().decode("ascii"))
        sharded.update(worker["results"])
        forms = basetemp_forms(worker["invocation"])
        sharded_basetemp.update(dict.fromkeys(worker["results"], forms))
    serial_basetemp = basetemp_forms(trace["invocation"])
    differences = []
    neutralised = 0
    for nodeid in trace["collection"]:
        left, right = trace["results"][nodeid], sharded[nodeid]
        for key in ("outcome", "skip_reason", "xfail_reason"):
            if key == "outcome":
                same = left[key] == right[key]
            else:
                same = neutral(left[key], serial_basetemp) == neutral(right[key], sharded_basetemp[nodeid])
                neutralised += same and left[key] != right[key]
            if not same:
                differences.append({"nodeid": nodeid, "field": key, "serial": left[key], "sharded": right[key]})
    sections["nodes"] = [
        f"{d['nodeid']}: {d['field']} serial {d['serial']!r} != sharded {d['sharded']!r}" for d in differences
    ]
    summary.update(
        {
            "serial_outcomes": dict(sorted(Counter(r["outcome"] for r in trace["results"].values()).items())),
            "sharded_outcomes": dict(sorted(Counter(sharded[n]["outcome"] for n in trace["collection"]).items())),
            "nodes_compared": len(trace["collection"]),
            "reasons_equal_up_to_own_basetemp": neutralised,
            "serial_inner_order_variance": varied,
            "serial_elapsed_s": round(trace["finished_at"] - trace["started_at"], 3),
            "serial_peak_memory_bytes": trace["peak_memory_bytes"],
        }
    )
    return _equivalence(sections, summary, differences)


def basetemp_forms(invocation: Sequence[str]) -> list[tuple[str, str]]:
    """How a run's own ``--basetemp`` root can be spelled inside a message, longest first.

    ``(text, "plain")`` for the path as given and resolved; ``(text, "repr")`` for each of those that has backslashes,
    as ``repr`` writes it (backslashes doubled), the spelling an ``OSError`` message uses.
    """
    given = [argument[len("--basetemp=") :] for argument in invocation if argument.startswith("--basetemp=")]
    plain = {form for path in given if path for form in (path, os.path.realpath(path))}
    forms = {(form, "plain") for form in plain} | {
        (form.replace("\\", "\\\\"), "repr") for form in plain if "\\" in form
    }
    return sorted(forms, key=lambda form: (-len(form[0]), form))


# A character before a path that could still belong to a longer path or name: the root is not referenced there.
_PATH_BEFORE = frozenset("._-~$/\\")
# Characters no Windows file name may contain; on POSIX only NUL (and the separator) cannot.
_WINDOWS_FORBIDDEN = frozenset('<>:"|?*')
_QUOTES = frozenset("'\"")


def _owned_reference(text: str, start: int, end: int, spelling: str, windows: bool) -> bool:
    """Whether ``text[start:end]``, a spelling of a run's own basetemp root, names that root itself or a path under it.

    The match must start a path (not continue a longer one on its left) and end the root's last name: at the end of
    the text, at a separator (``\\\\`` in a ``repr``), at a character no file name can contain, or at the quote that
    closes a quote opened right before it.  Anything else (a sibling ``<root>2``, an embedded ``x<root>``, a
    ``<root>.old``) is ordinary text and still has to be equal.
    """
    before = text[start - 1] if start else ""
    if before and (before.isalnum() or before in _PATH_BEFORE):
        return False
    if end == len(text):
        return True
    after = text[end]
    if after == "/" or (before in _QUOTES and after == before):
        return True
    if spelling == "repr":
        return text.startswith("\\\\", end)
    if windows:
        return after == "\\" or after in _WINDOWS_FORBIDDEN or ord(after) < 32
    return after == "\0"


def neutral(
    reason: str | None, forms: Sequence[tuple[str, str]], windows: bool | None = None
) -> tuple[object, ...] | None:
    """A skip or xfail reason as text pieces, each genuine reference to the run's own basetemp root a token.

    Every run gets its own basetemp by design, so a reason that names its own root, or a path under it, differs from
    another run's only there.  The token, ``("own basetemp", spelling)``, is no string, so literal text such as
    ``<basetemp>`` never equals it; the rest of a path under the root stays text and has to be equal, and so does
    every other difference, another run's path and a sibling of the root included.
    """
    if reason is None:
        return None
    windows = os.name == "nt" if windows is None else windows
    pieces: list[object] = []
    text_from = position = 0
    while position < len(reason):
        for form, spelling in forms:
            end = position + len(form)
            if (
                form
                and reason.startswith(form, position)
                and _owned_reference(reason, position, end, spelling, windows)
            ):
                if text_from < position:
                    pieces.append(reason[text_from:position])
                pieces.append(("own basetemp", spelling))
                position = text_from = end
                break
        else:
            position += 1
    if text_from < len(reason):
        pieces.append(reason[text_from:])
    return tuple(pieces)


def _equivalence(sections: Mapping[str, list[str]], summary: Mapping[str, object], differences: list) -> dict:
    violations = [problem for problems in sections.values() for problem in problems]
    return {
        "schema": EQUIVALENCE_SCHEMA,
        "decision": "EQUIVALENT" if not violations else "NOT_EQUIVALENT",
        "sections": dict(sections),
        "violations": violations,
        "differences": differences,
        "summary": dict(summary),
    }


# --- command line -------------------------------------------------------------------------------------------------


def one_line(text: str) -> str:
    """``text`` as one printable line: every character that could end a line (``\\n``, ``\\r``, ``\\x85``,
    ``\\u2028`` ...) or drive a terminal is written as its escape, so evidence text can never start a line of its own."""
    if text.isprintable():
        return text
    return "".join(character if character.isprintable() else ascii(character)[1:-1] for character in text)


def _emit(result: dict, out: IO[str], destination: Path | None, prefix: str) -> bool:
    """Print the sections, summary and decision; write the full result to ``destination``.  False if not written.

    Problems quote untrusted evidence, so each section line is made one line (``one_line``); the summary is ASCII JSON.
    """
    for section, problems in result["sections"].items():
        state = "FAIL" if problems else "ok"
        detail = "; ".join(problems[:3]) if problems else ""
        more = f" (+{len(problems) - 3} more)" if len(problems) > 3 else ""
        out.write(one_line(f"[{section}] {state}{': ' + detail + more if detail else ''}") + "\n")
    out.write(f"{prefix}_SUMMARY={json.dumps(result['summary'], ensure_ascii=True, sort_keys=True)}\n")
    written = True
    if destination is not None:
        try:
            with destination.open("xb") as handle:
                handle.write((json.dumps(result, ensure_ascii=True, indent=1) + "\n").encode("ascii"))
        except OSError as error:
            out.write(one_line(f"{prefix}_FILE_NOT_WRITTEN={destination}: {error}") + "\n")
            written = False
    out.write(f"{prefix}={result['decision']}\n")
    return written


def shard_count(text: str) -> int:
    """The shard count of the command line: exactly one of the digits 2..8, as the wrapper accepts it."""
    if _SHARD_COUNT.fullmatch(text) is None:
        raise argparse.ArgumentTypeError(f"must be a whole number from {MIN_SHARDS} to {MAX_SHARDS}, got {text!r}")
    return int(text)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="local_shard_evidence", description="Opt-in sharded local crypto_core runs.")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run the suite in contained local shards and write the receipt")
    run.add_argument("--repo-root", type=Path, required=True)
    run.add_argument("--shards", type=shard_count, required=True, help=f"{MIN_SHARDS}..{MAX_SHARDS}")
    run.add_argument("--run-root", type=Path, required=True, help="new directory for this run's evidence")
    run.add_argument("--run-id", required=True)
    run.add_argument("--timeout-minutes", type=int, default=DEFAULT_TIMEOUT_MINUTES)
    verify = commands.add_parser("verify", help="re-derive a sharded run's decision from its evidence")
    verify.add_argument("--run-root", type=Path, required=True)
    verify.add_argument("--out", type=Path, default=None, help="new file for the full verdict")
    compare = commands.add_parser("compare", help="node-by-node equivalence of a serial trace and a sharded run")
    compare.add_argument("--serial-trace", type=Path, required=True)
    compare.add_argument("--run-root", type=Path, required=True)
    compare.add_argument("--out", type=Path, default=None, help="new file for the full comparison")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    out = sys.stdout
    destination = getattr(args, "out", None)
    if destination is not None and (destination.exists() or destination.is_symlink()):
        parser.error(f"--out {destination} already exists")
    if args.command == "run":
        code = run_sharded(args.repo_root, args.shards, args.run_root, args.run_id, args.timeout_minutes, out)
    elif args.command == "verify":
        result = verify_run(args.run_root)
        written = _emit(result, out, destination, "LOCAL_SHARDED_VERIFY")
        code = 0 if result["decision"] == "PASS" and written else 1
    else:
        result = compare_serial(args.serial_trace, args.run_root)
        written = _emit(result, out, destination, "LOCAL_SERIAL_SHARDED_EQUIVALENCE")
        code = 0 if result["decision"] == "EQUIVALENT" and written else 1
    out.flush()
    return code


if __name__ == "__main__":
    sys.exit(main())
