"""Opt-in sharded local runs of the canonical crypto_core suite, and the passive trace of the serial run.

``scripts/crypto_core/run_full_tests_logged.ps1`` is the only production caller (section 12 of
``docs/crypto_core/agent_workflow.md``).  The serial run stays the default and the authoritative local proof
(``PYTEST_EXIT``); nothing here produces a ``PYTEST_EXIT`` or hosted CI evidence.

* Serial (no ``-Shards``): the wrapper's ``python -m pytest -x -q -W error tests/crypto_core`` loads this module as a
  passive observer (``--local-observe``).  The observer deselects nothing and changes no outcome, warning or exit
  status.  At session end it writes a trace of the collection, the execution order, every phase report, each skip
  and xfail reason and the exit status, bound to the tested inputs at session start and end (``tested_inputs``: the
  git tree of the working state, untracked files included, and what a run reads although git does not show it), the
  interpreter, its installed distributions, the environment, the invocation and the basetemp root as it resolved then.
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
import ast
import contextlib
import errno
import hashlib
import importlib.metadata
import importlib.util
import json
import marshal
import math
import os
import platform
import re
import shlex
import shutil
import signal
import site
import stat
import subprocess
import sys
import tempfile
import threading
import time
import types
import uuid
import warnings
from collections import Counter
from collections.abc import Callable, Collection, Iterator, Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import IO

import pytest

from scripts.crypto_core import ci_shard_plan as plan

# A trace before v4 names no resolved basetemp root, and a binding before v4 and v3 says nothing about bytecode caches.
TRACE_SCHEMA = "crypto_core.local.pytest_trace.v4"
RECEIPT_SCHEMA = "crypto_core.local.sharded_run.v3"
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

# What a run reads although git does not show it (``_hidden_inputs``), matched without regard to case, as Windows
# imports and collects it:
# * under the suite directory, every file: what pytest collects there is open to its configuration
#   (``--doctest-glob``, ``norecursedirs``, any conftest collector), so no list of names is complete;
# * elsewhere in the checkout, what Python could import: modules, a ``.pyc`` without a source included, and package
#   metadata (any file in a ``*.dist-info`` or ``*.egg-info`` directory), where ``importlib.metadata`` and pytest's
#   plugin autoloading look; and what decides how pytest collects: every configuration file name it looks for and the
#   markers of a virtual environment (``pyvenv.cfg``, ``conda-meta/history``);
# * wherever they lie, the files pytest's configuration names (``_configured_inputs``).
# Other ignored files are data the suite writes, such as logs and telemetry, and stay outside the binding.  So do the
# bytecode caches of sources, which every run rewrites: they are no input while they hold what their source says, and
# ``tested_inputs`` gives no binding when one that would be loaded does not (``_foreign_bytecode``).
IMPORTABLE_SUFFIXES = (".py", ".pyw", ".pyc", ".pyo", ".pyd", ".so", ".pth")
CONFIGURATION_NAMES = (
    "pytest.toml",
    ".pytest.toml",
    "pytest.ini",
    ".pytest.ini",
    "pyproject.toml",
    "tox.ini",
    "setup.cfg",
    "pyvenv.cfg",
)
_METADATA_DIRECTORIES = (".dist-info", ".egg-info")
# Never searched outside the suite directory: git's own directory and the checkout's virtual environment, whose
# packages are bound as installed distributions.
UNWALKED_DIRECTORIES = (".git", ".venv")
# The cache of a source, ``<module>.<tag>.pyc``, also while it is written, with a number after it.  A ``.pyc`` without
# a tag is no cache but a module without a source, in ``__pycache__`` too.
_BYTECODE_CACHE = re.compile(r"(?:.*/)?__pycache__/[^/]+\.[^/]+\.py[co](?:\.\d+)?", re.DOTALL)
SOURCE_SUFFIXES = (".py", ".pyw")
# Make git look at every file itself: no filesystem monitor, untracked cache or stat shortcut may stand in for it.
_GIT_CONFIG = ("-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", "-c", "core.ignoreStat=false")

_RUN_ID = re.compile(r"[A-Za-z0-9_]{1,96}")
_SHARD_SPEC = re.compile(r"([1-9])/([1-9])")
_SHARD_COUNT = re.compile(f"[{MIN_SHARDS}-{MAX_SHARDS}]")
_TREE = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_COLLECTED = re.compile(r"(\d+) tests? collected in (\d+(?:\.\d+)?)s(?: \([^)]*\))?")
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


def _is_link(path: str) -> bool:
    return os.path.islink(path) or bool(getattr(os.path, "isjunction", lambda _: False)(path))


def _canonical(path: str) -> str:
    return os.path.normcase(os.path.realpath(path))


def _within(path: str, directory: str) -> bool:
    return path == directory or path.startswith(os.path.join(directory, ""))


def _in_suite(relative: str) -> bool:
    return relative.lower().startswith(plan.SUITE_DIR.lower() + "/")


def _is_bytecode_cache(relative: str) -> bool:
    return _BYTECODE_CACHE.fullmatch(relative) is not None


def _is_input_name(relative: str) -> bool:
    """Whether Python could import a file at this path, or pytest read it as configuration (``IMPORTABLE_SUFFIXES``)."""
    parts = relative.lower().split("/")
    return (
        parts[-1].endswith(IMPORTABLE_SUFFIXES)
        or parts[-1] in CONFIGURATION_NAMES
        or parts[-2:] == ["conda-meta", "history"]
        or any(part.endswith(_METADATA_DIRECTORIES) for part in parts)
    )


def _files_below(directory: str, skipped: Collection[str], followed: tuple[str, ...] = ()) -> Iterator[str]:
    """Every file below ``directory``, reached as pytest and Python reach it, through directory links too.

    Directories named in ``skipped`` are left out.  A link back to a directory the walk came through (``followed``: the
    places it followed a link from) is a cycle and comes back as an entry of its own, like a broken link.  An
    unreadable directory is an error, never a gap.
    """
    with os.scandir(directory) as entries:
        found = sorted(entries, key=lambda entry: entry.name)
    for entry in found:
        through = followed
        if entry.is_symlink() or getattr(entry, "is_junction", lambda: False)():
            here, target = _canonical(directory), _canonical(entry.path)
            through = (*followed, here)
            below = os.path.isdir(entry.path) and not any(_within(place, target) for place in through)
        else:
            below = entry.is_dir(follow_symlinks=False)
        if not below:
            yield entry.path
        elif entry.name not in skipped:
            yield from _files_below(entry.path, skipped, through)


def _configured_inputs(root: Path) -> Iterator[str]:
    """Files pytest's configuration names, wherever they lie: the configuration file it uses, the argument files its
    ``addopts`` read (``@file``, one argument per line, relative to the checkout every run starts in) and the
    importable files of an import root (``pythonpath``, ``PYTHONPATH``) the checkout does not cover.

    pytest's own reader finds and parses the configuration, as it does for a run of the suite; nothing is imported,
    collected or run.  A configuration it cannot resolve gives no binding.
    """
    try:
        from _pytest.config.findpaths import determine_setup  # noqa: PLC0415 - private: absent, there is no binding

        _, inipath, settings, _ = determine_setup(
            inifile=None,
            override_ini=None,
            args=[str(root / plan.SUITE_DIR)],
            rootdir_cmd_arg=None,
            invocation_dir=root,
        )
        words = {}
        for name in ("addopts", "pythonpath"):
            value = getattr(settings.get(name), "value", settings.get(name))
            words[name] = shlex.split(value) if isinstance(value, str) else [str(item) for item in value or ()]
    except (ImportError, TypeError, ValueError, pytest.UsageError, pytest.fail.Exception) as error:
        raise RuntimeError(f"pytest's configuration cannot be resolved: {error}") from error
    if inipath is not None:
        yield str(inipath)
    read: set[str] = set()
    arguments = words["addopts"]
    while arguments:
        argument = arguments.pop()
        path = os.path.normpath(os.path.join(root, argument[1:]))
        if not argument.startswith("@") or path in read:
            continue
        read.add(path)
        yield path
        with contextlib.suppress(FileNotFoundError):  # bound as missing: pytest refuses to start without it
            arguments += Path(path).read_bytes().decode("utf-8", "surrogateescape").splitlines()
    start = root if inipath is None else inipath.parent
    entries = [os.path.join(start, word) for word in words["pythonpath"]]
    entries += [os.path.join(root, word) for word in os.environ.get("PYTHONPATH", "").split(os.pathsep) if word]
    checkout = _canonical(str(root))
    for entry in map(os.path.normpath, entries):
        place = _canonical(entry)
        inside = os.path.relpath(place, checkout).split(os.sep) if _within(place, checkout) else None
        if os.path.isfile(entry):
            yield entry  # an archive Python imports from
        elif os.path.isdir(entry) and (inside is None or any(part in UNWALKED_DIRECTORIES for part in inside)):
            for path in _files_below(entry, UNWALKED_DIRECTORIES):
                if _is_input_name(os.path.relpath(path, entry).replace(os.sep, "/")) and not _is_bytecode_cache(
                    path.replace(os.sep, "/")
                ):
                    yield path


def _hidden_inputs(root: Path, env: Mapping[str, str], listed: Collection[str]) -> dict[str, str]:
    """What a run reads although git lists none of it (see ``IMPORTABLE_SUFFIXES``), as ``{name: path}``.

    ``listed`` holds the tracked and untracked git paths.  A name is the path relative to the checkout, or the whole
    path of a file outside it.  git lists an ignored directory, and any link, as one entry: outside the suite
    directory such an entry is searched for input names, except in ``UNWALKED_DIRECTORIES``.  A nested virtual
    environment is searched like any other directory: its modules stay importable from the checkout.
    """
    base = os.path.join(root, "")

    def name(path: str) -> str:
        return path[len(base) :].replace(os.sep, "/") if path.startswith(base) else path

    found = {name(path): path for path in _files_below(os.path.join(root, *plan.SUITE_DIR.split("/")), ())}
    ignored = _git_paths(root, ["ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"], env)
    for entry in (*listed, *ignored):
        relative = entry.rstrip("/")
        path = os.path.join(root, *relative.split("/"))
        if _in_suite(relative) or any(part in UNWALKED_DIRECTORIES for part in relative.split("/")):
            continue
        if entry.endswith("/") or (_is_link(path) and os.path.isdir(path)):
            for below in _files_below(path, UNWALKED_DIRECTORIES):
                if _is_input_name(name(below)):
                    found[name(below)] = below
        elif _is_input_name(relative):
            found[relative] = path
    found = {relative: path for relative, path in found.items() if not _is_bytecode_cache(relative)}
    for path in _configured_inputs(root):
        found[name(path)] = path
    return {relative: path for relative, path in found.items() if relative not in listed}


def _content_digest(path: str) -> str:
    """The digest of the raw bytes of a working file, ``missing``, or for a link its target text and what it reaches."""
    try:
        mode = os.lstat(path).st_mode
    except FileNotFoundError:
        return "missing"
    link = ""
    if _is_link(path):
        link = "link:" + hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest() + ":"
        try:
            mode = os.stat(path).st_mode
        except OSError as error:
            if error.errno not in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
                raise
            return link + "missing"
        if stat.S_ISDIR(mode):
            return link + "directory"  # its files are inputs of their own (``_files_below``)
    if stat.S_ISDIR(mode):
        raise RuntimeError(f"unsupported working entry {path!r} (a submodule or a nested repository)")
    if not stat.S_ISREG(mode):
        return link + f"special {stat.S_IFMT(mode)}"  # pytest and Python read only regular files
    return link + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _cached_program(cache: str, status: os.stat_result, rewritten: bool) -> bytes | None:
    """The marshalled program of a bytecode cache that a loader may run instead of compiling its source, else None.

    Loaders look at the header alone: this interpreter's magic number, then the modification time and size of the
    source.  Python's own caches may carry a hash of the source instead (PEP 552); the cache itself or an interpreter
    option can leave it unchecked, so each of those counts.  A cache no loader accepts is compiled anew.
    """
    try:
        data = Path(cache).read_bytes()
    except (FileNotFoundError, NotADirectoryError):
        return None
    flags = int.from_bytes(data[4:8], "little")
    if len(data) < 16 or data[:4] != importlib.util.MAGIC_NUMBER or flags > (0 if rewritten else 3):
        return None
    dated = b"".join((field & 0xFFFFFFFF).to_bytes(4, "little") for field in (int(status.st_mtime), status.st_size))
    return data[16:] if flags & 1 or data[8:16] == dated else None


# Whether a cached program is its source's, by the digests of both and the way it was compiled: a pure function of the
# bytes, kept because a run asks it twice for the same thousands of files.
_COMPARED_PROGRAMS: dict[tuple[bytes, bytes, int | None], bool] = {}


def _is_program_of(program: bytes, path: str, source: bytes, level: int | None) -> bool:
    """Whether ``program``, read from a cache its loader accepts, is what ``source`` compiles to now.

    ``level`` is the optimization of Python's own cache; None stands for pytest's, compiled with rewritten assertions.
    (With pytest's experimental ``enable_assertion_pass_hook`` its caches hold more than that and are refused.)
    """
    try:
        code = marshal.loads(program)  # noqa: S302 - a local file the run itself loads this way
    except (EOFError, TypeError, ValueError):
        return level is None  # pytest compiles the source then, while Python fails the import
    if not isinstance(code, types.CodeType):
        return level is None
    key = (hashlib.sha256(source).digest(), hashlib.sha256(program).digest(), level)
    try:
        # Python renames a loaded program to its source; pytest runs it under the name it was compiled with.
        if level is None and code.co_filename != path and _canonical(code.co_filename) != _canonical(path):
            return False
        if key not in _COMPARED_PROGRAMS:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")  # compiling may warn; that is for the run to report, not for a check
                if level is None:
                    from _pytest.assertion.rewrite import rewrite_asserts  # noqa: PLC0415 - as in _foreign_bytecode

                    tree = ast.parse(source, filename=code.co_filename)
                    rewrite_asserts(tree, source, code.co_filename)
                    expected = compile(tree, code.co_filename, "exec", dont_inherit=True)
                else:
                    expected = compile(source, code.co_filename, "exec", dont_inherit=True, optimize=level)
            # Version 2 of the format has no back references, which differ between equal programs.
            _COMPARED_PROGRAMS[key] = marshal.dumps(code, 2) == marshal.dumps(expected, 2)
    except (SyntaxError, ValueError):
        return False  # a source that does not compile, or a program nothing can be proven of
    return _COMPARED_PROGRAMS[key]


def _foreign_bytecode(path: str) -> str | None:
    """The bytecode cache a run would load instead of the source ``path`` although it holds another program, if any.

    Asked of the very files Python (each optimization) and pytest's assertion rewriter look for beside that source, so
    it holds for every process of a run, whatever starts it.  A missing, outdated or equal cache makes no difference
    to what runs: ordinary cache writes never change a binding.
    """
    if not os.path.isfile(path):
        return None  # nothing loads the cache of a source that is gone
    try:
        from _pytest.assertion.rewrite import PYC_TAIL  # noqa: PLC0415 - private: absent, there is no binding

        status = os.stat(path)
        directory, name = os.path.split(path)
        caches: list[tuple[str, int | None]] = [
            (importlib.util.cache_from_source(path, optimization=level or ""), level) for level in (0, 1, 2)
        ]
        caches.append((os.path.join(directory, "__pycache__", name[:-3] + PYC_TAIL), None))
    except (ImportError, NotImplementedError) as error:
        raise RuntimeError(f"the bytecode caches of a run cannot be named: {error}") from error
    source: bytes | None = None
    for cache, level in caches:
        if not os.path.lexists(cache):
            continue
        program = _cached_program(cache, status, rewritten=level is None)
        if program is None:
            continue
        source = Path(path).read_bytes() if source is None else source
        if not _is_program_of(program, path, source, level):
            return cache
    return None


def tested_inputs(root: Path, scratch: Path) -> dict[str, object]:
    """What a run of ``root`` tests, kept apart from the git identity of the same state.

    ``tree`` is the git tree of the working state (``working_tree_id``).  ``sha256`` digests the raw bytes of every
    tracked file, every untracked file git would stage and every input git does not show (``_hidden_inputs``, counted
    in ``ignored_inputs``), path by path, so it binds what pytest actually configures itself with, collects and
    imports, even where git normalises or hides content.  The git state is refused when an index flag can hide a change
    (assume-unchanged, skip-worktree), an entry is unmerged or ``root`` is not the top of its working tree.  So is a
    bytecode cache that a run would load although it is not what its source says (``_foreign_bytecode``), and a cache
    directory outside the checkout (``PYTHONPYCACHEPREFIX``): the bytes named here would not be the ones that run.
    ``started_at``/``finished_at`` bracket the reading.
    """
    started_at = time.time()
    if sys.pycache_prefix is not None:
        raise RuntimeError(f"unsupported bytecode cache directory {sys.pycache_prefix!r} (PYTHONPYCACHEPREFIX)")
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
    hidden = _hidden_inputs(root, env, {*tracked, *untracked})
    tree = working_tree_id(root, scratch)
    named = [
        *(("tracked", relative, os.path.join(root, relative)) for relative in tracked),
        *(("untracked", relative, os.path.join(root, relative)) for relative in untracked),
        *(("hidden", relative, path) for relative, path in hidden.items()),
    ]
    manifest = sorted(f"{kind}\0{relative}\0{_content_digest(path)}\0" for kind, relative, path in named)
    sources = (path for _, _, path in named if path.lower().endswith(SOURCE_SUFFIXES))
    foreign = [cache for cache in map(_foreign_bytecode, sources) if cache is not None]
    if foreign:
        raise RuntimeError(
            f"{len(foreign)} bytecode caches would be loaded although they do not hold what their source says, e.g. "
            f"{foreign[0]!r}"
        )
    return {
        "tree": tree,
        "sha256": hashlib.sha256("".join(manifest).encode("utf-8", "surrogateescape")).hexdigest(),
        "files": len(manifest),
        "ignored_inputs": len(hidden),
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


def _basetemp_argument(invocation: Sequence[str]) -> str | None:
    given = [argument[len("--basetemp=") :] for argument in invocation if argument.startswith("--basetemp=")]
    return given[-1] if given else None


def _resolved_basetemp(invocation: Sequence[str]) -> str | None:
    """Where this run's own ``--basetemp`` root lies now, as pytest resolves it for ``tmp_path``."""
    given = _basetemp_argument(invocation)
    return os.path.realpath(given) if given else None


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


# --- one test's phase reports and outcome -------------------------------------------------------------------------


def phase_reason(report: pytest.TestReport) -> str | None:
    """The reason pytest gives for one phase report: the xfail reason of an xfail or xpass (``wasxfail``), else the
    reason of a skip (the last item of the ``(path, line, reason)`` triple every skip carries), else none."""
    if hasattr(report, "wasxfail"):
        return str(report.wasxfail)
    if report.skipped and isinstance(report.longrepr, tuple) and len(report.longrepr) == 3:
        return str(report.longrepr[2])
    return None


def local_outcome(phases: Mapping[str, Sequence[object]]) -> str:
    """The outcome of one test from its phase reports, ``{when: (outcome, wasxfail, ...)}``, as pytest counts it.

    The outcome is that of setup and, when setup passed, of call.  pytest also lets a teardown skip or xfail: it
    reports that besides the outcome and still exits 0, so the phase records keep it (with its reason) and it never
    replaces a failed, skipped or passed call.  A failed setup or teardown is an error, a missing phase incomplete and
    a repeated one an error.  The hosted ``ci_shard_evidence.classify`` stays as it is; this is the local reading.
    """
    if any(key.endswith(_DUPLICATE) for key in phases):
        return "error"
    setup, call, teardown = phases.get("setup"), phases.get("call"), phases.get("teardown")
    if setup is None or teardown is None:
        return "incomplete"
    if setup[0] == "failed" or teardown[0] == "failed":
        return "error"
    if setup[0] == "skipped":
        return "xfailed" if setup[1] else "skipped"
    if call is None:
        return "incomplete"
    if call[0] == "failed":
        return "failed"
    if call[0] == "skipped":
        return "xfailed" if call[1] else "skipped"
    return "xpassed" if call[1] else "passed"


# --- the pytest plugin: passive serial observer and local shard ---------------------------------------------------


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("crypto_core local trace")
    group.addoption("--local-shard", default=None, metavar="K/N", help="run local shard K of N (whole test files)")
    group.addoption("--local-observe", action="store_true", default=False, help="observe the serial run passively")
    group.addoption("--local-run-id", default=None, metavar="ID", help="identity of the local run")
    group.addoption("--local-report", default=None, metavar="FILE", help="new file for the trace")


def pytest_configure(config: pytest.Config) -> None:
    config.pluginmanager.register(LocalTrace.from_config(config), _PLUGIN_NAME)


_TRAILER = "crypto_core local shard "


def shard_trailer(index: int, count: int, selected: int, collected: int, report: Path) -> str:
    """The line a shard ends its log with once its trace is written.  It is ASCII whatever the path holds."""
    path = str(report).encode("ascii", "backslashreplace").decode("ascii")
    return f"{_TRAILER}{index}/{count}: {selected} of {collected} collected tests selected; trace written to {path}"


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
        self.parent_pid = os.getppid()  # a venv interpreter on Windows is a child of the launcher that was started
        self.invocation: list[str] = []
        self.collection: list[str] = []
        self.selected: list[str] = []
        self.executed: list[str] = []
        self.phases: dict[str, dict[str, tuple[str, bool, str | None]]] = {}
        self.durations: dict[str, float] = {}
        self.inputs_start: dict[str, object] | None = None
        self.inputs_end: dict[str, object] | None = None
        self.inputs_error: str | None = None
        self.basetemp_start: str | None = None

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
        trace.basetemp_start = _resolved_basetemp(trace.invocation)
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
        phases[key] = (report.outcome, hasattr(report, "wasxfail"), phase_reason(report))
        self.durations[report.nodeid] = self.durations.get(report.nodeid, 0.0) + float(report.duration)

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
                shard_trailer(self.index, self.count, len(self.selected), len(self.collection), self.report)
            )

    def _write(self, exitstatus: int) -> None:
        results = {}
        for nodeid, phases in self.phases.items():
            results[nodeid] = {
                "outcome": local_outcome(phases),
                "phases": [[key, outcome, wasxfail, reason] for key, (outcome, wasxfail, reason) in phases.items()],
                "duration_s": round(self.durations[nodeid], 6),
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
            # Its own root as this run reaches it: only the run can tell, a later reader finds the links of its own time.
            "basetemp": {
                "given": _basetemp_argument(self.invocation),
                "resolved_at_start": self.basetemp_start,
                "resolved_at_end": _resolved_basetemp(self.invocation),
            },
            "interpreter": interpreter_identity(),
            "distributions": distributions_identity(),
            "environment": environment_snapshot(),
            "pid": os.getpid(),
            "parent_pid": self.parent_pid,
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


class _SubreaperContainment:
    """Linux: every process leads its own session, and this supervisor is the child subreaper of all it starts.

    ``start_new_session`` makes the child call ``setsid`` before ``exec``; ``Popen`` returns only after the ``exec``,
    and fails if ``setsid`` failed; ``adopt`` then proves the child leads its own group.  A descendant can still leave
    that group (a nested supervisor starts sessions of its own), but not this supervisor's subtree:
    ``PR_SET_CHILD_SUBREAPER``, set before the first launch, makes every orphaned descendant a child of this process
    instead of init's.  So while this process supervises, every living descendant of a process it started lies, parent
    by parent, below a supervised process ``Popen`` has not reaped or below a child of this process.

    Signals only go where a process id cannot have been reused: to the group of an owned process ``Popen`` has not
    reaped, and to a child of this process that it has not reaped itself.  To tell its own descendants from anybody
    else's, this process must be the parent of nothing living that it did not start: a living child found at the start
    is refused, as is an ignored ``SIGCHLD`` (the kernel would reap behind it).  Children that had already exited are
    left alone, known by process id and start time.  Other platforms are refused: no unprivileged primitive there
    contains a descendant that starts its own session.
    """

    kind = "linux-session-subreaper"
    _SET_CHILD_SUBREAPER = 36
    _GET_CHILD_SUBREAPER = 37

    def __init__(self) -> None:
        if not sys.platform.startswith("linux"):
            raise OSError(f"no child subreaper on {sys.platform}: a descendant in a session of its own would escape")
        if signal.getsignal(signal.SIGCHLD) == signal.SIG_IGN:
            raise OSError("SIGCHLD is ignored, so the kernel would reap children behind the supervisor")
        import ctypes  # noqa: PLC0415 - Linux-only

        prctl = ctypes.CDLL(None, use_errno=True).prctl
        prctl.restype = ctypes.c_int
        prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]
        self._prctl = prctl
        self._launched: list[subprocess.Popen] = []
        self._owned: list[subprocess.Popen] = []
        self._existing: dict[int, int] = {}
        living = []
        for pid in self._children():
            found = self._stat(pid)
            if found is not None:
                self._existing[pid] = found[2]
                if found[0] != "Z":
                    living.append(pid)
        if living:
            raise OSError(
                f"this process already has living children it did not start ({sorted(living)[:5]}), whose orphans "
                f"could not be told from its own"
            )
        flag = ctypes.c_int(0)
        if prctl(self._GET_CHILD_SUBREAPER, ctypes.addressof(flag), 0, 0, 0) != 0:
            raise OSError(ctypes.get_errno(), "prctl(PR_GET_CHILD_SUBREAPER) failed")
        self._previous = flag.value
        if prctl(self._SET_CHILD_SUBREAPER, 1, 0, 0, 0) != 0:
            raise OSError(ctypes.get_errno(), "prctl(PR_SET_CHILD_SUBREAPER) failed")

    @staticmethod
    def _children() -> list[int]:
        """Every child of this process: ``/proc/self/task/<tid>/children`` lists each thread's (a kernel that does not
        provide them fails here, before anything starts)."""
        found: list[int] = []
        main = str(os.getpid())
        for task in sorted(os.listdir("/proc/self/task")):
            try:
                with open(f"/proc/self/task/{task}/children", encoding="ascii") as handle:
                    found.extend(int(pid) for pid in handle.read().split())
            except FileNotFoundError:
                if task == main:
                    raise
        return found

    @staticmethod
    def _stat(pid: int) -> tuple[str, int, int] | None:
        """``(state, process group, start time)`` of a process, or None once it is gone."""
        try:
            with open(f"/proc/{pid}/stat", "rb") as handle:
                data = handle.read()
        except (FileNotFoundError, ProcessLookupError):
            return None
        fields = data[data.rindex(b")") + 2 :].split()
        return fields[0].decode("ascii"), int(fields[2]), int(fields[19])

    def _orphans(self) -> list[tuple[int, str, int]]:
        """``(pid, state, process group)`` of each child this process did not launch and did not already have: an
        orphaned descendant of what it launched.  Read after every reap of a launched process, never before one."""
        unreaped = {popen.pid for popen in self._launched if popen.returncode is None}
        found = []
        for pid in self._children():
            if pid in unreaped:
                continue
            stat = self._stat(pid)
            if stat is not None and self._existing.get(pid) != stat[2]:
                found.append((pid, stat[0], stat[1]))
        return found

    def popen_kwargs(self) -> dict[str, object]:
        return {"start_new_session": True}

    def adopt(self, popen: subprocess.Popen) -> str | None:
        self._launched.append(popen)
        try:
            group = os.getpgid(popen.pid)  # type: ignore[attr-defined]
        except OSError as error:
            return f"getpgid({popen.pid}) failed: {error}"
        if group != popen.pid:
            return f"process {popen.pid} is in process group {group}, not its own"
        self._owned.append(popen)
        return None

    def release(self, popen: subprocess.Popen) -> str | None:
        return None  # already running inside its own session

    def terminate(self, popens: Sequence[subprocess.Popen]) -> None:
        for popen in popens:
            if popen.returncode is None:
                if any(popen is owned for owned in self._owned):
                    # Its group id stays reserved while Popen has not reaped it.
                    with contextlib.suppress(ProcessLookupError, PermissionError):
                        os.killpg(popen.pid, signal.SIGKILL)  # type: ignore[attr-defined]
                with contextlib.suppress(OSError):
                    popen.kill()
        for pid, state, group in self._orphans():
            if state != "Z":
                with contextlib.suppress(ProcessLookupError, PermissionError):
                    if group == pid:  # it leads its group: the group id stays reserved while it is unreaped
                        os.killpg(pid, signal.SIGKILL)  # type: ignore[attr-defined]
                    else:
                        os.kill(pid, signal.SIGKILL)

    def remaining(self, popens: Sequence[subprocess.Popen]) -> int | None:
        """Launched processes still running plus orphaned descendants still running; exited orphans are reaped here.

        Every living descendant lies below one of them, so zero means nothing this supervisor started lives on.
        """
        alive = sum(1 for popen in popens if popen.poll() is None)
        for pid, state, _ in self._orphans():
            if state == "Z":
                with contextlib.suppress(ChildProcessError):
                    os.waitpid(pid, os.WNOHANG)
            else:
                alive += 1
        return alive

    def accounting(self) -> dict[str, object]:
        return {}

    def close(self, popens: Sequence[subprocess.Popen], settled: bool) -> None:
        try:
            if not settled:
                self.terminate(popens)  # a last attempt; the run already reports that it did not settle
        finally:
            self._prctl(self._SET_CHILD_SUBREAPER, self._previous, 0, 0, 0)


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
        self._owned: list[subprocess.Popen] = []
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
            self._owned.append(popen)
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

    def _unowned(self, popens: Sequence[subprocess.Popen]) -> list[subprocess.Popen]:
        return [popen for popen in popens if not any(popen is owned for owned in self._owned)]

    def terminate(self, popens: Sequence[subprocess.Popen]) -> None:
        self._k32.TerminateJobObject(self._job, 1)  # every member, the descendants of exited ones included
        for popen in self._unowned(popens):  # a process that never joined the job (by its handle: no reused id)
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
        """How many processes of the job, and launched processes that never joined it, are still alive (``None`` if
        the job cannot be queried)."""
        usage = self._usage()
        if usage is None:
            return None
        return int(usage.ActiveProcesses) + sum(1 for popen in self._unowned(popens) if popen.poll() is None)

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

    def close(self, popens: Sequence[subprocess.Popen], settled: bool) -> None:
        self._k32.CloseHandle(self._job)  # kills any process still in the job


CONTAINMENT_KINDS = (_JobContainment.kind, _SubreaperContainment.kind)


def host_containment_kind() -> str | None:
    """The containment ``supervise`` uses on this host, or None where it has none (and refuses to start anything)."""
    if os.name == "nt":
        return _JobContainment.kind
    return _SubreaperContainment.kind if sys.platform.startswith("linux") else None


def _containment() -> _JobContainment | _SubreaperContainment:
    return _JobContainment() if os.name == "nt" else _SubreaperContainment()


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
    """While supervising, SIGINT (Ctrl+C) and SIGTERM to this process request cancellation instead of interrupting it.

    A request is only recorded: the launch loop and the polling act on it, and the termination and settlement that
    follow can never be cut short by a further one.  Signal handlers can only be set in the main thread; elsewhere the
    dispositions stay.
    """
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    previous = {
        number: signal.signal(number, lambda signum, frame: requests.append(signum))
        for number in (signal.SIGINT, signal.SIGTERM)
    }
    try:
        yield
    finally:
        for number, handler in previous.items():
            signal.signal(number, signal.SIG_DFL if handler is None else handler)


def _settle(containment: _JobContainment | _SubreaperContainment, launched: Sequence[subprocess.Popen]) -> bool:
    """Terminate until nothing owned remains: True once a check after the last termination finds nothing alive; False
    if something still lives after ``SETTLE_SECONDS`` or cannot be told."""
    deadline = time.monotonic() + SETTLE_SECONDS
    while True:
        alive = containment.remaining(launched)
        if alive == 0:
            return True
        if alive is None or time.monotonic() >= deadline:
            return False
        containment.terminate(launched)
        time.sleep(0.05)


def supervise(
    specs: Sequence[ProcessSpec],
    timeout_seconds: float,
    sampler: _Sampler | None = None,
    should_cancel: Callable[[], bool] | None = None,
) -> tuple[list[ProcessRecord], str, dict[str, object], dict[str, object]]:
    """Start every spec, contain and join them all: ``(records, outcome, containment, accounting)``.

    Each process is owned before its program runs (``popen_kwargs``/``adopt``/``release``); a process that cannot be
    owned is killed and fails the launch, and a host whose containment cannot be set up starts nothing.  Outcome
    ``complete`` means every process ran to its own exit (whatever its code).  A launch failure, the timeout or a
    cancellation (SIGINT, SIGTERM, ``KeyboardInterrupt`` or ``should_cancel``, also while processes are still being
    started) terminates every owned process with its contained descendants, those of processes that already exited
    included, and is the outcome.  ``containment`` names the kind, the owned processes still alive after every
    supervised process had exited on its own (``leftover_processes``, a complete run only) and whether a check after
    the last termination found nothing owned alive (``settled``).  Nothing is retried.
    """
    records = [ProcessRecord(name=spec.name, argv=list(spec.argv), log=str(spec.log)) for spec in specs]
    try:
        containment = _containment()
    except OSError as error:
        if records:
            records[0].status, records[0].error = "launch_failed", f"containment: {error}"[:300]
        return records, "launch_failed", {"kind": "none", "settled": True, "leftover_processes": None}, {}
    running: dict[int, tuple[subprocess.Popen, IO[bytes]]] = {}
    launched: list[subprocess.Popen] = []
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
                    launched.append(popen)
                    running[index] = (popen, handle)
                    record.pid, record.started_at, record.status = popen.pid, launched_at, "running"
                    error = containment.adopt(popen)
                    if error is None:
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
            if outcome == "complete":
                leftover = containment.remaining(launched)
            else:
                # Everything owned, also the group members and descendants of processes that already exited.
                containment.terminate(launched)
                status = {"timed_out": "timed_out", "launch_failed": "aborted"}.get(outcome, "cancelled")
                for index, (popen, _) in list(running.items()):
                    try:
                        code = popen.wait(timeout=SETTLE_SECONDS)
                    except subprocess.TimeoutExpired:
                        records[index].error = "still alive after termination"
                        finish(index, "unsettled", None)
                    else:
                        finish(index, "launch_failed" if index == refused else status, code)
            settled = _settle(containment, launched)
            if sampler is not None:
                sampler.sample()
            accounting = containment.accounting()
        finally:
            containment.close(launched, settled)
    state = {"kind": containment.kind, "settled": settled, "leftover_processes": leftover}
    return records, outcome, state, accounting


# --- the sharded run ----------------------------------------------------------------------------------------------


def _read_evidence(path: Path) -> bytes:
    """The one read of an evidence file.  Its digest, its checks and every later use come from the bytes it returns."""
    return path.read_bytes()


def _evidence(path: Path) -> bytes | None:
    try:
        return _read_evidence(path)
    except OSError:
        return None


def _digest(data: bytes | None) -> str | None:
    return None if data is None else hashlib.sha256(data).hexdigest()


def host_capacity(directory: Path) -> dict[str, object]:
    """What the host offers a run whose files go to ``directory``: the figures its admission is decided on."""
    memory = _memory_status()
    return {
        "cpu_count": os.cpu_count() or 1,
        "total_memory_bytes": memory[1] if memory else None,
        "free_memory_bytes_at_start": memory[0] if memory else None,
        "free_disk_bytes_at_start": shutil.disk_usage(directory).free,
    }


def capacity_problems(shards: int, capacity: Mapping[str, object]) -> list[str]:
    """Why ``shards`` workers must not start on a host of this capacity: asked before a run starts, and again of the
    capacity its receipt records."""
    problems = []
    cpus, disk = capacity["cpu_count"], capacity["free_disk_bytes_at_start"]
    memory = capacity["free_memory_bytes_at_start"]
    needed = BASE_FREE_MEMORY_BYTES + shards * FREE_MEMORY_BYTES_PER_WORKER
    if shards > cpus:
        problems.append(f"{shards} shards exceed the {cpus} logical processors of this host")
    if disk < MIN_FREE_DISK_BYTES:
        problems.append(f"{disk} bytes free on the run drive, below {MIN_FREE_DISK_BYTES}")
    if memory is None:
        problems.append("the available memory of this host cannot be read")
    elif memory < needed:
        problems.append(f"{memory} bytes of memory available, below the {needed} that {shards} workers need")
    return problems


def preflight(
    root: Path, shards: int, run_root: Path, environ: Mapping[str, str]
) -> tuple[list[str], dict[str, object]]:
    """``(reasons not to start a sharded run at all, the host capacity they were decided on)``."""
    if type(shards) is not int or not MIN_SHARDS <= shards <= MAX_SHARDS:
        return [f"shards must be a whole number within {MIN_SHARDS}..{MAX_SHARDS}, got {shards!r}"], {}
    problems = []
    for name, required in LOCAL_ENVIRONMENT.items():
        if environ.get(name) != required:
            problems.append(f"environment {name} is {environ.get(name)!r}, the local run requires {required!r}")
    if not (root / plan.SUITE_DIR).is_dir():
        problems.append(f"{root} has no {plan.SUITE_DIR}")
    if run_root.exists() or run_root.is_symlink():
        problems.append(f"run directory {run_root} already exists")
    if not run_root.parent.is_dir():
        return [*problems, f"the parent of the run directory {run_root} does not exist"], {}
    capacity = host_capacity(run_root.parent)
    return problems + capacity_problems(shards, capacity), capacity


def run_sharded(root: Path, shards: int, run_root: Path, run_id: str, timeout_minutes: int, out: IO[str]) -> int:
    """Run the whole suite in ``shards`` contained local workers plus one independent collection; write the receipt."""
    root = root.resolve()
    if _RUN_ID.fullmatch(run_id) is None:
        out.write(f"LOCAL_SHARDED_REFUSED: run id {run_id!r} must be 1-96 letters, digits or _\n")
        return 2
    if type(timeout_minutes) is not int or not 1 <= timeout_minutes <= MAX_TIMEOUT_MINUTES:
        out.write(f"LOCAL_SHARDED_REFUSED: timeout must be within 1..{MAX_TIMEOUT_MINUTES} minutes\n")
        return 2
    problems, capacity = preflight(root, shards, run_root, os.environ)
    if problems:
        for problem in problems:
            out.write(f"LOCAL_SHARDED_REFUSED: {one_line(problem)}\n")
        return 2
    run_root.mkdir()
    run_root = run_root.resolve()
    started_at = time.time()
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
    runners: dict[str, str] = {}
    for spec, record in zip(specs, records):
        entry = asdict(record)
        entry["log_sha256"] = _digest(_evidence(spec.log))
        entry["report"] = entry["report_sha256"] = None
        if spec.name != COLLECT_NAME:
            report = spec.log.parent / REPORT_FILE
            trace = _evidence(report)
            entry["report"], entry["report_sha256"] = str(report), _digest(trace)
            runners[spec.name] = _runner_exit(trace)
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
            **capacity,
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
            runner = runners[spec.name]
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


def _runner_exit(trace: bytes | None) -> str:
    """The exit status pytest recorded in a worker's trace, or ``MISSING``/``UNREADABLE``."""
    if trace is None:
        return "MISSING"
    try:
        value = _loads(trace.decode("ascii")).get("exitstatus")
    except (ValueError, AttributeError, RecursionError):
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


def _brief(value: object) -> str:
    text = repr(value)
    return text if len(text) <= 60 else f"{text[:40]}... ({len(text)} characters)"


@dataclass(frozen=True)
class _Domain:
    """What one field may hold: its JSON types, for a list the type of its entries, for a number its range.

    A number is compared as it is and never converted, so a huge integer is out of range here instead of an
    ``OverflowError`` where it would be used.  Every number of the evidence fits 64 bits.
    """

    kinds: tuple[type, ...]
    low: float = -(2**63)
    high: float = 2**63 - 1
    entries: type | None = None

    def problem(self, value: object) -> str | None:
        if not _is(value, self.kinds):
            return "has the wrong type"
        if self.entries is not None and not all(_is(entry, (self.entries,)) for entry in value):
            return "has an entry of the wrong type"
        if _is(value, _NUMBER) and not self.low <= value <= self.high:
            return f"is {_brief(value)}, outside {self.low}..{self.high}"
        return None

    def or_null(self) -> _Domain:
        return _Domain((*self.kinds, type(None)), self.low, self.high, self.entries)


_NUMBER = (int, float)
_TEXT = _Domain((str,))
_TEXTS = _Domain((list,), entries=str)
_FLAG = _Domain((bool,))
_LIST = _Domain((list,))
_OBJECT = _Domain((dict,))
_WHOLE = _Domain((int,))
_COUNT = _Domain((int,), 0)
_PROCESS_ID = _Domain((int,), 0, 2**32 - 1)
_TIME = _Domain(_NUMBER, 0, 253402300799)  # an epoch time up to the end of the year 9999
_SECONDS = _Domain(_NUMBER, 0)
TRACE_FIELDS: dict[str, _Domain] = {
    "schema": _TEXT,
    "mode": _TEXT,
    "run_id": _TEXT,
    "shard_index": _WHOLE.or_null(),
    "shard_count": _WHOLE.or_null(),
    "report": _TEXT,
    "root": _TEXT,
    "invocation": _TEXTS,
    "basetemp": _OBJECT,
    "interpreter": _OBJECT,
    "distributions": _OBJECT,
    "environment": _OBJECT,
    "pid": _Domain((int,), 1, _PROCESS_ID.high),
    "parent_pid": _PROCESS_ID,
    "started_at": _TIME,
    "finished_at": _TIME,
    "inputs_start": _OBJECT.or_null(),
    "inputs_end": _OBJECT.or_null(),
    "inputs_error": _TEXT.or_null(),
    "collection": _TEXTS,
    "selected": _TEXTS,
    "executed": _TEXTS,
    "results": _OBJECT,
    "exitstatus": _WHOLE,
    "peak_memory_bytes": _COUNT.or_null(),
}
RECEIPT_FIELDS: dict[str, _Domain] = {
    "schema": _TEXT,
    "run_id": _TEXT,
    "shards": _Domain((int,), MIN_SHARDS, MAX_SHARDS),
    "root": _TEXT,
    "run_root": _TEXT,
    "interpreter": _OBJECT,
    "distributions": _OBJECT,
    "environment": _OBJECT,
    "started_at": _TIME,
    "finished_at": _TIME,
    "timeout_seconds": _Domain((int,), 60, MAX_TIMEOUT_MINUTES * 60),
    "inputs_before": _OBJECT.or_null(),
    "inputs_after": _OBJECT.or_null(),
    "inputs_error": _TEXT.or_null(),
    "outcome": _TEXT,
    "containment": _OBJECT,
    "resources": _OBJECT,
    "processes": _LIST,
}
PROCESS_FIELDS: dict[str, _Domain] = {
    "name": _TEXT,
    "argv": _TEXTS,
    "log": _TEXT,
    "pid": _PROCESS_ID.or_null(),
    "started_at": _TIME.or_null(),
    "ended_at": _TIME.or_null(),
    "returncode": _WHOLE.or_null(),
    "status": _TEXT,
    "error": _TEXT.or_null(),
    "contained": _FLAG.or_null(),
    "log_sha256": _TEXT.or_null(),
    "report": _TEXT.or_null(),
    "report_sha256": _TEXT.or_null(),
}
RESULT_FIELDS: dict[str, _Domain] = {
    "outcome": _TEXT,
    "phases": _LIST,
    "duration_s": _Domain(_NUMBER),
}
INPUTS_FIELDS: dict[str, _Domain] = {
    "tree": _TEXT,
    "sha256": _TEXT,
    "files": _COUNT,
    "ignored_inputs": _COUNT,
    "started_at": _TIME,
    "finished_at": _TIME,
}
BASETEMP_FIELDS: dict[str, _Domain] = {
    "given": _TEXT.or_null(),
    "resolved_at_start": _TEXT.or_null(),
    "resolved_at_end": _TEXT.or_null(),
}
CONTAINMENT_FIELDS: dict[str, _Domain] = {
    "kind": _TEXT,
    "settled": _FLAG,
    "leftover_processes": _COUNT.or_null(),
}
# Who ran the tests: the same record in the receipt and in every trace.
IDENTITY_FIELDS: dict[str, dict[str, _Domain]] = {
    "interpreter": dict.fromkeys(("executable", "version", "implementation", "prefix", "base_prefix"), _TEXT),
    "distributions": {"count": _COUNT, "sha256": _TEXT},  # an interpreter may have none installed
    "environment": dict.fromkeys(ENVIRONMENT_NAMES, _TEXT.or_null()),
}
# The host capacity a run was admitted on (``host_capacity``) and the lowest values seen while it ran.  The sampler
# reads them once before the first process and once after the last has settled, and may fail to read either.
RESOURCE_FIELDS: dict[str, _Domain] = {
    "cpu_count": _Domain((int,), 1),
    "total_memory_bytes": _COUNT,
    "free_memory_bytes_at_start": _COUNT,
    "free_disk_bytes_at_start": _COUNT,
    "min_free_memory_bytes": _COUNT.or_null(),
    "min_free_disk_bytes": _COUNT.or_null(),
    "samples": _Domain((int,), 2),
}
# What a Windows job reports about its processes once the run has settled; a Linux session has no such accounts.
JOB_FIELDS: dict[str, _Domain] = {
    "cpu_user_seconds": _SECONDS,
    "cpu_kernel_seconds": _SECONDS,
    "total_processes": _COUNT,
    "active_processes": _COUNT,
    "terminated_processes": _COUNT,
}
# A measurement of the job that may be missing, but only as a whole.
JOB_PEAK_FIELDS: dict[str, _Domain] = {"peak_job_commit_bytes": _COUNT, "peak_process_commit_bytes": _COUNT}


def _shape_problems(label: str, value: object, fields: Mapping[str, _Domain]) -> list[str]:
    if not isinstance(value, dict):
        return [f"{label} is not a JSON object"]
    if set(value) != set(fields):
        return [
            f"{label} fields differ: missing {sorted(set(fields) - set(value))}, unexpected {sorted(set(value) - set(fields))}"
        ]
    found = ((name, domain.problem(value[name])) for name, domain in fields.items())
    return [f"{label}.{name} {problem}" for name, problem in found if problem is not None]


def _parse_json(data: bytes, label: str) -> tuple[object | None, list[str]]:
    try:
        return _loads(data.decode("ascii")), []
    except (ValueError, RecursionError) as error:
        return None, [f"{label} is not valid ASCII JSON ({type(error).__name__}: {str(error)[:120]})"]


def _read_json(path: Path, label: str) -> tuple[object | None, str | None, list[str]]:
    """``(value, SHA-256 of the bytes it was parsed from, problems)``."""
    try:
        data = _read_evidence(path)
    except FileNotFoundError:
        return None, None, [f"{label} {path} is missing"]
    except OSError as error:
        return None, None, [f"{label} {path} is unreadable ({error})"]
    value, problems = _parse_json(data, f"{label} {path}")
    return value, _digest(data), problems


def _same_path(left: str, right: str) -> bool:
    return os.path.normcase(os.path.abspath(left)) == os.path.normcase(os.path.abspath(right))


def parse_collection_log(data: bytes, longest: float) -> tuple[list[str] | None, list[str]]:
    """Node ids of a plugin-free ``pytest --collect-only`` at verbosity -1: ids, a blank line, the summary.

    The summary gives the seconds the collection took: no more than ``longest``, the life of the process that ran it.
    """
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
    if float(summary.group(2)) > longest:
        problems.append(f"the independent collection took {summary.group(2)} s, longer than its process lived")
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


def phase_problem(phases: object) -> str | None:
    """Why ``phases`` cannot be the reports of one test's pytest run protocol, or None if it can.

    Each record is ``[when, outcome, wasxfail, reason]``.  pytest reports setup, then call only when setup passed,
    then teardown, each once and in that order (``runtestprotocol``); every outcome is passed, failed or skipped, and
    ``wasxfail`` marks only a skip (an xfail, in any phase) or a passed call (an xpass).  A phase carries a reason
    exactly when it is an xfail, an xpass or a skip (``phase_reason``): every skip report holds pytest's
    ``(path, line, reason)`` triple and every xfail or xpass its ``wasxfail`` text.
    """
    if not isinstance(phases, list):
        return "phases are not a list"
    for item in phases:
        if not (
            isinstance(item, list)
            and len(item) == 4
            and _is(item[0], (str,))
            and _is(item[1], (str,))
            and _is(item[2], (bool,))
            and _is(item[3], (str, type(None)))
        ):
            return f"malformed phase record {item!r}"
        if item[1] not in PHASE_OUTCOMES:
            return f"phase {item[0]!r} has outcome {item[1]!r}"
    names = [item[0] for item in phases]
    setup_passed = bool(phases) and phases[0][0] == "setup" and phases[0][1] == "passed"
    lifecycle = ["setup", "call", "teardown"] if setup_passed else ["setup", "teardown"]
    if names != lifecycle:
        return f"phases {names} are not the pytest run protocol {lifecycle}"
    for when, outcome, wasxfail, reason in phases:
        if wasxfail and not (outcome == "skipped" or (when == "call" and outcome == "passed")):
            return f"phase {when!r} is {outcome} and cannot carry an xfail"
        if (wasxfail or outcome == "skipped") != (reason is not None):
            kind = f"{outcome} with an xfail" if wasxfail else outcome
            return f"phase {when!r} is {kind} {'without its reason' if reason is None else f'with reason {reason!r}'}"
    return None


def _result_problems(
    label: str, results: Mapping[str, object], expected: Sequence[str], longest: float = math.inf
) -> list[str]:
    """Every expected node, and no other, has exactly one complete, consistent result with an accepted outcome.

    Every record is validated before its outcome is derived, so a record ``local_outcome`` would read past (an unknown
    phase, an unknown outcome, a missing or extra phase, a missing or stray reason) never counts.  No test takes less
    than nothing or more than ``longest`` seconds, the life of the run that reports it.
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
        if not 0 <= entry["duration_s"] <= longest:
            problems.append(f"{label} result {nodeid} has duration {entry['duration_s']!r}, outside 0..{longest:.1f}")
            continue
        outcome = local_outcome({when: (state, wasxfail) for when, state, wasxfail, _ in entry["phases"]})
        if outcome != entry["outcome"]:
            problems.append(f"{label} result {nodeid} claims {entry['outcome']!r} but its phases give {outcome!r}")
        elif outcome not in plan.ACCEPTED_OUTCOMES:
            rejected.append((nodeid, outcome))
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
    if inputs["ignored_inputs"] > inputs["files"]:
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


# Evidence that passes the shape checks can still be malformed inside (a phase record of another shape, a path with a
# NUL, nesting too deep to print); reading it then fails, and a failed read is a failed decision, never a crash.  No
# arithmetic error belongs here: every number is in its range before anything is computed from it (``_Domain``).
_MALFORMED = (KeyError, TypeError, IndexError, AttributeError, ValueError, RecursionError)


@dataclass(frozen=True)
class _VerifiedRun:
    """The evidence of a run that passed, as it was read and checked: a comparison uses this and reads none of it again."""

    receipt: dict
    collection: list[str]
    traces: dict[int, dict]


def verify_run(run_root: Path, inputs_of: InputsOf = _current_inputs) -> dict:
    """Re-derive a sharded run's decision from its receipt, independent collection and worker traces alone."""
    return _judge_run(run_root, inputs_of)[0]


def _judge_run(run_root: Path, inputs_of: InputsOf) -> tuple[dict, _VerifiedRun | None]:
    """The verdict on a run and, only when it is ``PASS``, the evidence it was reached on."""
    try:
        verdict, verified = _verify_run(run_root, inputs_of)
    except _MALFORMED as error:
        return _verdict({"malformed": [f"malformed evidence: {type(error).__name__}: {error}"]}, {}), None
    return verdict, verified if verdict["decision"] == "PASS" else None


def _identity_problems(label: str, holder: Mapping[str, object]) -> list[str]:
    """The interpreter, distributions and environment of a record are there in full, so equal records mean something."""
    problems = []
    for name, fields in IDENTITY_FIELDS.items():
        problems += _shape_problems(f"{label} {name}", holder[name], fields)
    if not problems and _SHA256.fullmatch(holder["distributions"]["sha256"]) is None:
        problems.append(f"{label} distributions.sha256 is not a SHA-256 digest")
    return problems


def _launch_problems(receipt: Mapping[str, object]) -> list[str]:
    """The conditions a run is admitted under and what its containment counted, held to what ``run_sharded`` records.

    The capacity is asked the same question as before the start (``capacity_problems``).  A Windows job accounts for
    its processes; a settled run has none of them left, and none can have been ended by a limit, for the job sets none.
    On Linux nothing accounts for the processes, so such a figure there is no evidence of this run.
    """
    shards, resources = receipt["shards"], receipt["resources"]
    job = receipt["containment"].get("kind") == _JobContainment.kind
    fields = {**RESOURCE_FIELDS, **(JOB_FIELDS if job else {})}
    if job and any(name in resources for name in JOB_PEAK_FIELDS):
        fields.update(JOB_PEAK_FIELDS)
    problems = _shape_problems("receipt resources", resources, fields)
    if receipt["timeout_seconds"] % 60:
        problems.append(f"receipt timeout of {receipt['timeout_seconds']} s is no whole number of minutes")
    if problems:
        return problems
    problems += [f"receipt admission: {problem}" for problem in capacity_problems(shards, resources)]
    total = resources["total_memory_bytes"]
    for name in ("free_memory_bytes_at_start", "min_free_memory_bytes"):
        if resources[name] is not None and resources[name] > total:
            problems.append(f"receipt resources.{name} is {resources[name]}, more than the {total} bytes of the host")
    if job:
        started = shards + 1
        if resources["active_processes"] != 0:
            problems.append(
                f"the job still held {resources['active_processes']} active processes at the end of the run"
            )
        if resources["terminated_processes"] != 0:
            problems.append(f"the job ended {resources['terminated_processes']} processes by a limit it does not have")
        if resources["total_processes"] < started:
            problems.append(f"the job counted {resources['total_processes']} processes, the run started {started}")
    return problems


def _basetemp_problems(trace: Mapping[str, object]) -> list[str]:
    """Whether a trace proves which directory was its run's own basetemp root, so a reason may name it.

    The run resolved the root its invocation gives, at its start and at its end, to one and the same place.  pytest makes
    that directory itself, so whatever links lead to it, it carries the name the invocation gives it.
    """
    own = trace["basetemp"]
    shape = _shape_problems("basetemp", own, BASETEMP_FIELDS)
    if shape:
        return shape
    given, start, end = own["given"], own["resolved_at_start"], own["resolved_at_end"]
    if given is None or given != _basetemp_argument(trace["invocation"]) or not os.path.isabs(given):
        return [f"its basetemp root {given!r} is not the absolute one of its invocation"]
    if start is None or start != end:
        return [f"its own basetemp root is not proven: it was {start!r} at the start and {end!r} at the end"]
    name, made = (os.path.normcase(os.path.basename(path)) for path in (os.path.normpath(given), start))
    if not os.path.isabs(start) or not made or made != name:
        return [f"its own basetemp root is not proven: {given!r} led to {start!r}, a directory the run did not make"]
    return []


def _trace_process_problems(trace: Mapping[str, object], process: Mapping[str, object] | None) -> list[str]:
    """Whether the process the receipt records for a worker can have written its trace.

    pytest runs in the recorded process or, where a virtual environment starts its base interpreter through a launcher,
    as on Windows, in that launcher's child: one of the two ids is the recorded one.  The trace begins and ends within
    the life of that process, all four times read from the one clock of the host, equal ones included.
    """
    if process is None:
        return []  # the process section already rejects the run
    problems = []
    if process["pid"] not in (trace["pid"], trace["parent_pid"]):
        problems.append(
            f"written by process {trace['pid']} (child of {trace['parent_pid']}), not by the recorded process "
            f"{process['pid']} or its child"
        )
    started, ended = process["started_at"], process["ended_at"]
    if started is not None and ended is not None:
        if not started <= trace["started_at"] <= trace["finished_at"] <= ended:
            problems.append("trace times fall outside the life of its recorded process")
    return problems


def _verify_run(run_root: Path, inputs_of: InputsOf) -> tuple[dict, _VerifiedRun | None]:
    sections: dict[str, list[str]] = {}
    summary: dict[str, object] = {"run_root": str(run_root)}
    run_root = run_root.resolve()
    receipt, summary["receipt_sha256"], problems = _read_json(run_root / RECEIPT_FILE, "receipt")
    if receipt is not None:
        problems += _shape_problems("receipt", receipt, RECEIPT_FIELDS)
    sections["receipt"] = problems
    if problems:
        return _verdict(sections, summary), None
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
            (
                _same_path(receipt["run_root"], str(run_root)),
                f"receipt names run directory {receipt['run_root']}, not {run_root}",
            ),
            (receipt["outcome"] == "complete", f"the run did not complete: {receipt['outcome']}"),
            (receipt["started_at"] <= receipt["finished_at"], "receipt finished before it started"),
        )
        if not condition
    ]
    problems += _identity_problems("receipt", receipt)
    for name, required in LOCAL_ENVIRONMENT.items():
        if receipt["environment"].get(name) != required:
            problems.append(f"receipt environment {name} is {receipt['environment'].get(name)!r}, not {required!r}")
    containment = receipt["containment"]
    shape = _shape_problems("receipt containment", containment, CONTAINMENT_FIELDS)
    problems += shape
    if not shape:
        if containment["kind"] not in CONTAINMENT_KINDS:
            problems.append(f"receipt containment {containment['kind']!r} is not a supported containment")
        elif containment["kind"] != host_containment_kind():
            # A run is verified on the host that ran it (its tested inputs are re-read there), so only the containment
            # this host uses can be true.
            problems.append(
                f"receipt containment {containment['kind']!r} is not the containment of this host "
                f"({host_containment_kind() or 'none'})"
            )
        if containment["settled"] is not True:
            problems.append("an owned process was still alive, or could not be told dead, when the run ended")
        if containment["leftover_processes"] != 0:
            problems.append(
                f"owned processes outlived the processes that started them: {containment['leftover_processes']!r}"
            )
    problems += _launch_problems(receipt)
    sections["receipt"] = problems
    # tested inputs: bound before the first process and after the last, unchanged, and still the current state
    input_problems = []
    bracket: tuple[float, float] | None = None
    if before is None or after is None:
        input_problems.append(
            f"the run is not bound to its tested inputs: {receipt['inputs_error'] or 'no binding recorded'}"
        )
    elif receipt["inputs_error"] is not None:
        input_problems.append(f"the receipt records a binding error beside both bindings: {receipt['inputs_error']}")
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
    # Each log and trace is read once, here: its digest, its checks and a comparison all use these bytes.
    logs: dict[str, bytes | None] = {}
    reports: dict[str, bytes | None] = {}
    lives: list[tuple[float, float]] = []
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
        elif entry["error"] is not None:
            process_problems.append(f"{name}: contained and exited, yet records an error: {entry['error']}")
        if entry["pid"] is None or entry["pid"] <= 0:
            process_problems.append(f"{name}: no valid process id ({entry['pid']!r})")
        elif pids[entry["pid"]] > 1:
            process_problems.append(f"{name}: process id {entry['pid']} also names another process of the run")
        started, ended = entry["started_at"], entry["ended_at"]
        if started is None or ended is None or started > ended:
            process_problems.append(f"{name}: no consistent start and end time ({started!r}, {ended!r})")
        else:
            lives.append((started, ended))
            if not window[0] <= started <= ended <= window[1]:
                process_problems.append(f"{name}: ran outside the input bindings of the run")
        logs[name] = _evidence(directory / LOG_FILE)
        if entry["log_sha256"] is None or _digest(logs[name]) != entry["log_sha256"]:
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
        if name == COLLECT_NAME:
            if entry["report"] is not None or entry["report_sha256"] is not None:
                process_problems.append(f"{name}: names a trace, which the plugin-free collection never writes")
            continue
        reports[name] = _evidence(directory / REPORT_FILE)
        if (
            entry["report"] is None
            or not _same_path(entry["report"], str(directory / REPORT_FILE))
            or entry["report_sha256"] is None
            or _digest(reports[name]) != entry["report_sha256"]
        ):
            process_problems.append(f"{name}: trace missing or its digest does not match the receipt")
    if lives:
        # The timeout starts once every process has been started; what it stops is settled within SETTLE_SECONDS.
        ran = max(ended for _, ended in lives) - max(started for started, _ in lives)
        if ran > receipt["timeout_seconds"] + SETTLE_SECONDS:
            process_problems.append(
                f"the processes ran {ran:.1f} s, past the timeout of {receipt['timeout_seconds']} s"
            )
    sections["processes"] = process_problems
    # the independent collection
    expected: list[str] | None = None
    collected = logs.get(COLLECT_NAME)
    if collected is None:
        problems = ["there is no readable log of a recorded collection process"]
    else:
        life = processes[COLLECT_NAME]
        longest = math.inf
        if life["started_at"] is not None and life["ended_at"] is not None:
            longest = life["ended_at"] - life["started_at"] + CLOCK_TOLERANCE_SECONDS
        expected, problems = parse_collection_log(collected, longest)
    if expected is not None and not expected:
        problems.append("the independent collection is empty")
    if expected is not None and len(set(expected)) != len(expected):
        problems.append("the independent collection lists a node id twice")
    if expected is not None and split_files(expected):
        problems.append(f"the independent collection interleaves the tests of {split_files(expected)[0]}")
    sections["collection"] = problems
    if expected is None or problems:
        return _verdict(sections, summary), None
    files = plan.files_in_order(expected)
    summary.update({"collected": len(expected), "files": len(files)})
    # worker traces
    assignment = plan.assign_files(files, shards)
    worker_problems: list[str] = []
    traces: dict[int, dict] = {}
    for index in range(1, shards + 1):
        name = worker_name(index)
        report = reports.pop(name, None)
        if report is None:
            worker_problems.append(f"{name}: there is no readable trace {run_root / name / REPORT_FILE} of its process")
            continue
        trace, problems = _parse_json(report, f"{name} trace {run_root / name / REPORT_FILE}")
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
            (
                trace["inputs_start"] is None and trace["inputs_end"] is None and trace["inputs_error"] is None,
                f"a shard binds no inputs, yet its trace records a binding or an error ({trace['inputs_error']!r})",
            ),
            (
                _trailers(logs.get(name))
                == [
                    shard_trailer(
                        index, shards, len(trace["selected"]), len(trace["collection"]), directory / REPORT_FILE
                    )
                ],
                "its log does not hold, once, the line this shard writes after its trace",
            ),
        )
        worker_problems += [f"{name}: {message}" for ok, message in checks if not ok]
        worker_problems += [f"{name}: {problem}" for problem in _basetemp_problems(trace)]
        worker_problems += [f"{name}: {problem}" for problem in _trace_process_problems(trace, processes.get(name))]
        traces[index] = trace
    writers = Counter(trace["pid"] for trace in traces.values())
    for index, trace in traces.items():
        others = [entry["pid"] for name, entry in processes.items() if name != worker_name(index)]
        if writers[trace["pid"]] > 1 or trace["pid"] in others:
            worker_problems.append(
                f"{worker_name(index)}: process id {trace['pid']} also names another process of the run"
            )
    sections["workers"] = worker_problems
    if worker_problems:
        return _verdict(sections, summary), None
    # collection, plan shares, execution and outcomes
    suite_problems: list[str] = []
    varied: set[str] = set()
    covered: set[str] = set()
    sizes = []
    tally: Counter = Counter()
    teardowns: Counter = Counter()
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
        longest = trace["finished_at"] - trace["started_at"] + CLOCK_TOLERANCE_SECONDS
        suite_problems += _result_problems(name, trace["results"], trace["selected"], longest)
        sizes.append(len(trace["selected"]))
        tally.update(entry.get("outcome") for entry in trace["results"].values() if isinstance(entry, dict))
        teardowns.update(teardown_reports(trace["results"]))
    if not suite_problems and covered != set(expected):
        suite_problems.append(f"the workers ran {len(covered & set(expected))} of {len(expected)} collected tests")
    sections["suite"] = suite_problems
    summary.update(
        {
            "selected_per_worker": sizes,
            "outcomes": dict(sorted(tally.items())),
            "teardown_reports": dict(sorted(teardowns.items())),
            "inner_order_variance": sorted(varied),
        }
    )
    summary["timing"] = _timing(receipt, processes)
    summary["resources"] = receipt["resources"]
    summary["containment"] = receipt["containment"]
    return _verdict(sections, summary), _VerifiedRun(receipt, expected, traces)


def _trailers(log: bytes | None) -> list[str]:
    """Every line of a worker's log that claims to end a shard (``shard_trailer``)."""
    lines = (log or b"").decode("ascii", "replace").splitlines()
    return [line for line in lines if line.startswith(_TRAILER)]


def teardown_reports(results: Mapping[str, object]) -> Counter:
    """How many valid results report a skip or an xfail from their teardown, which pytest counts besides the outcome."""
    found: Counter = Counter()
    for entry in results.values():
        phases = entry.get("phases") if isinstance(entry, dict) else None
        if phase_problem(phases) is None and phases[-1][1] == "skipped":
            found["xfailed" if phases[-1][2] else "skipped"] += 1
    return found


def _timing(receipt: Mapping[str, object], processes: Mapping[str, Mapping[str, object]]) -> dict[str, object]:
    durations = {
        name: round(entry["ended_at"] - entry["started_at"], 3)
        for name, entry in processes.items()
        if entry["started_at"] is not None and entry["ended_at"] is not None
    }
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
    if trace["inputs_error"] is not None:
        return [f"serial: the trace records a binding error beside both bindings: {trace['inputs_error']}"]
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
    verdict, verified = _judge_run(run_root, inputs_of)
    sections: dict[str, list[str]] = {"sharded_run": [f"sharded run: {problem}" for problem in verdict["violations"]]}
    summary: dict[str, object] = {"sharded": verdict["summary"]}
    trace, summary["serial_trace_sha256"], problems = _read_json(serial_trace, "serial trace")
    if trace is not None:
        problems += _shape_problems("serial trace", trace, TRACE_FIELDS)
    sections["serial"] = problems
    if problems or verified is None:
        return _equivalence(sections, summary, [])
    receipt = verified.receipt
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
        (_RUN_ID.fullmatch(trace["run_id"]) is not None, "its run id is malformed"),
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
    problems += [f"serial: {problem}" for problem in _basetemp_problems(trace)]
    problems += _serial_binding_problems(trace, receipt)
    collection_problems, varied = collection_differences("serial collection", trace["collection"], verified.collection)
    problems += collection_problems
    longest = trace["finished_at"] - trace["started_at"] + CLOCK_TOLERANCE_SECONDS
    problems += _result_problems("serial", trace["results"], trace["collection"], longest)
    sections["serial"] = problems
    if problems:
        return _equivalence(sections, summary, [])
    sharded: dict[str, dict] = {}
    sharded_basetemp: dict[str, list[tuple[str, str]]] = {}
    for worker in verified.traces.values():
        sharded.update(worker["results"])
        forms = basetemp_forms(worker["basetemp"])
        sharded_basetemp.update(dict.fromkeys(worker["results"], forms))
    serial_basetemp = basetemp_forms(trace["basetemp"])
    differences = []
    neutralised = 0
    for nodeid in trace["collection"]:
        left, right = trace["results"][nodeid], sharded[nodeid]
        # The outcome, every phase report as pytest gave it (a teardown skip or xfail included) and each phase's reason.
        fields: list[tuple[str, object, object, bool]] = [
            ("outcome", left["outcome"], right["outcome"], left["outcome"] == right["outcome"]),
        ]
        reports = [[when, state, wasxfail] for when, state, wasxfail, _ in left["phases"]]
        other = [[when, state, wasxfail] for when, state, wasxfail, _ in right["phases"]]
        fields.append(("phases", reports, other, reports == other))
        reasons = {when: reason for when, _, _, reason in left["phases"]}
        others = {when: reason for when, _, _, reason in right["phases"]}
        for when in ("setup", "call", "teardown"):
            mine, theirs = reasons.get(when), others.get(when)
            same = neutral(mine, serial_basetemp) == neutral(theirs, sharded_basetemp[nodeid])
            neutralised += same and mine != theirs
            fields.append((f"{when} reason", mine, theirs, same))
        differences += [
            {"nodeid": nodeid, "field": field, "serial": mine, "sharded": theirs}
            for field, mine, theirs, same in fields
            if not same
        ]
    sections["nodes"] = [
        f"{d['nodeid']}: {d['field']} serial {d['serial']!r} != sharded {d['sharded']!r}" for d in differences
    ]
    summary.update(
        {
            "serial_outcomes": dict(sorted(Counter(r["outcome"] for r in trace["results"].values()).items())),
            "sharded_outcomes": dict(sorted(Counter(sharded[n]["outcome"] for n in trace["collection"]).items())),
            "serial_teardown_reports": dict(sorted(teardown_reports(trace["results"]).items())),
            "nodes_compared": len(trace["collection"]),
            "reasons_equal_up_to_own_basetemp": neutralised,
            "serial_inner_order_variance": varied,
            "serial_elapsed_s": round(trace["finished_at"] - trace["started_at"], 3),
            "serial_peak_memory_bytes": trace["peak_memory_bytes"],
        }
    )
    return _equivalence(sections, summary, differences)


def basetemp_forms(own: Mapping[str, object]) -> list[tuple[str, str]]:
    """How a run's own ``--basetemp`` root can be spelled inside a message, longest first.

    ``(text, "plain")`` for the path as given and as the run itself resolved it (its trace's ``basetemp``, held to
    ``_basetemp_problems``); ``(text, "repr")`` for each of those that has backslashes, as ``repr`` writes it
    (backslashes doubled), the spelling an ``OSError`` message uses.  Nothing is resolved here: the file system of the
    comparison is not that of the run.
    """
    plain = {own[name] for name in ("given", "resolved_at_start") if own[name]}
    forms = {(form, "plain") for form in plain} | {
        (form.replace("\\", "\\\\"), "repr") for form in plain if "\\" in form
    }
    return sorted(forms, key=lambda form: (-len(form[0]), form))


# A character before a path that could still belong to a longer path or name: the root is not referenced there.
_PATH_BEFORE = frozenset("._-~$/\\")
# What may stand right before a root that itself starts with a separator, besides white space and quotes.
_OPENERS = frozenset("`([{<>=,;:|")
# Characters no Windows file name may contain; on POSIX only NUL (and the separator) cannot.
_WINDOWS_FORBIDDEN = frozenset('<>:"|?*')
_QUOTES = frozenset("'\"")


def _starts_a_path(text: str, start: int) -> bool:
    """Whether a path spelled from ``text[start]`` on begins there, instead of continuing a longer one on its left.

    Nothing before a drive letter can belong to the same path but a name or a ``\\\\?\\`` prefix.  A root that starts with
    a separator could also continue any name in front of it (``/data+/runs/bt``), so there only white space, a quote
    or an opening mark counts, and after a mark no separator may stand in the same word.
    """
    before = text[start - 1] if start else ""
    if before and (before.isalnum() or before in _PATH_BEFORE):
        return False
    if not before or text[start] not in "/\\" or before.isspace() or before in _QUOTES:
        return True
    word = re.split(r"[\s'\"]", text[:start])[-1]
    return before in _OPENERS and "/" not in word and "\\" not in word


def _owned_reference(text: str, start: int, end: int, spelling: str, windows: bool) -> bool:
    """Whether ``text[start:end]``, a spelling of a run's own basetemp root, names that root itself or a path under it.

    The match must start a path (``_starts_a_path``) and end the root's last name: at the end of the text, at a
    separator (``\\\\`` in a ``repr``, where a single one starts an escape of a longer name), at a character no file name
    can contain, or at the quote that closes a quote opened right before it.  Anything else (a sibling ``<root>2``, an
    embedded ``x<root>``, a ``<root>.old``) is ordinary text and still has to be equal.  A path that continues the root
    and may climb out of it (``_climbs``) is no reference to it either.
    """
    if not _starts_a_path(text, start):
        return False
    before = text[start - 1] if start else ""
    if end == len(text):
        return True
    after = text[end]
    if after == "/" or (before in _QUOTES and after == before):
        bounded = True
    elif spelling == "repr":
        bounded = text.startswith("\\\\", end)
    elif windows:
        bounded = after == "\\" or after in _WINDOWS_FORBIDDEN or ord(after) < 32
    else:
        bounded = after == "\0"
    return bounded and not _climbs(text[end:], spelling, windows)


# A path part that may name a parent directory: ``..`` with anything after it, or, as Windows reads names, only dots
# and spaces with at least two dots (``. .``, ``...``).
_PARENT_PART = re.compile(r" *\.\..*", re.DOTALL)
_WINDOWS_DOTS = re.compile(r"[ .]*\.[ .]*\.[ .]*")


def _climbs(rest: str, spelling: str, windows: bool) -> bool:
    """Whether the path that may continue a root in the text ``rest`` could leave that root.

    Nothing is read from the file system.  The continuation is taken as far as a path could reach, never shorter: on
    Windows up to the first character no path may hold after its drive (``<>:"|?*`` or a control character; a ``'``
    may belong to a name), on POSIX to the end of the text or a NUL.  It is split at every separator, however the root
    is spelled, for a message may join parts of both spellings: ``/`` everywhere, and wherever a backslash can separate,
    which is on Windows and after any root with backslashes, each one, single or doubled.  It climbs when any part may
    name a parent (``_PARENT_PART``, ``_WINDOWS_DOTS``): the same ``..`` reaches another target under another root,
    lexically or through a link, so such a reason is compared as the text it is.
    """
    stop = len(rest)
    for position, character in enumerate(rest):
        if (windows and (character in _WINDOWS_FORBIDDEN or ord(character) < 32)) or character == "\0":
            stop = position
            break
    parts = re.split(r"[\\/]" if windows or spelling == "repr" else "/", rest[:stop])
    return any(
        _PARENT_PART.fullmatch(part) is not None or (windows and _WINDOWS_DOTS.fullmatch(part) is not None)
        for part in parts
    )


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
