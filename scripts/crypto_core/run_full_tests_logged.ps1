[CmdletBinding()]
param(
    [switch]$Help,
    [string]$RepoRoot = "",
    [int]$Shards = 0
)

if ($Help) {
    Write-Output "Run full crypto_core pytest with unique C:\tmp cache/base/log paths."
    Write-Output "Usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts/crypto_core/run_full_tests_logged.ps1"
    Write-Output "Optional: -RepoRoot <path>"
    Write-Output "Optional: -Shards <2..8>  opt-in local sharded run (docs/crypto_core/agent_workflow.md section 12);"
    Write-Output "          it prints SHARDED_DECISION and never PYTEST_EXIT. The serial run is the default and the proof."
    exit 0
}

$ErrorActionPreference = "Stop"

# Sharding is never implied: only an explicit -Shards within the supported bounds selects it.
$Sharded = $PSBoundParameters.ContainsKey("Shards")
if ($Sharded -and ($Shards -lt 2 -or $Shards -gt 8)) {
    Write-Output "SHARDED_REFUSED=-Shards must be within 2..8, got $Shards"
    exit 2
}

if ([string]::IsNullOrWhiteSpace($RepoRoot)) {
    $RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
}

# Deterministic interpreter: use the repo venv Python, never ambient `python` (which on some PATHs is a system
# interpreter missing optional deps like `websocket-client`, breaking full-suite collection). Fail closed if absent.
$PythonExe = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    Write-Output "PYTEST_PYTHON_MISSING=$PythonExe"
    Write-Output "ERROR: repo venv Python not found; create .venv and install deps before running the full suite."
    exit 1
}
Write-Output "PYTEST_PYTHON=$PythonExe"

$env:TMP = "C:\tmp"
$env:TEMP = "C:\tmp"
New-Item -ItemType Directory -Force "C:\tmp" | Out-Null

$stamp = Get-Date -Format "yyyyMMddHHmmss"
$runId = [guid]::NewGuid().ToString("N")
$pathSuffix = "${stamp}_${PID}_${runId}"

if ($Sharded) {
    # One top-level command: the orchestrator starts, contains and joins one independent collection and every
    # worker in its own directories under the run root; the verifier then decides from that evidence alone.
    $runRoot = "C:\tmp\crypto_core_sharded_$pathSuffix"
    Write-Output "SHARDED_RUN_ROOT=$runRoot"
    Push-Location $RepoRoot
    # Windows PowerShell 5.1 turns a native command's stderr into error records; under "Stop" one line would end
    # the wrapper before it records the exits. Each exit is read from $LASTEXITCODE, never inferred from output.
    $ErrorActionPreference = "Continue"
    try {
        $env:PYTHONWARNINGS = "error"
        & $PythonExe -m scripts.crypto_core.local_shard_evidence run --repo-root $RepoRoot --shards $Shards --run-root $runRoot --run-id $pathSuffix 2>&1 | ForEach-Object { "$_" }
        $orchestratorExit = $LASTEXITCODE
        & $PythonExe -m scripts.crypto_core.local_shard_evidence verify --run-root $runRoot --out "$runRoot\verdict.json" 2>&1 | ForEach-Object { "$_" }
        $verifierExit = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = "Stop"
        Pop-Location
    }
    $decision = if ($orchestratorExit -eq 0 -and $verifierExit -eq 0) { "PASS" } else { "FAIL" }
    Write-Output "ORCHESTRATOR_EXIT=$orchestratorExit"
    Write-Output "VERIFIER_EXIT=$verifierExit"
    Write-Output "SHARDED_DECISION=$decision"
    if ($decision -ne "PASS") {
        foreach ($workerLog in Get-ChildItem -Path $runRoot -Filter "pytest.log" -Recurse -ErrorAction SilentlyContinue) {
            Write-Output "--- tail of $($workerLog.FullName)"
            Get-Content $workerLog.FullName -Tail 40
        }
    }
    $wrapperExit = if ($decision -eq "PASS") { 0 } else { 1 }
    Write-Output "WRAPPER_EXIT=$wrapperExit"
    exit $wrapperExit
}

$cache = "C:\tmp\pytest_cache_crypto_core_full_$pathSuffix"
$base = "C:\tmp\pytest_basetemp_crypto_core_full_$pathSuffix"
$log = "C:\tmp\crypto_core_full_pytest_$pathSuffix.log"
$trace = "C:\tmp\crypto_core_full_trace_$pathSuffix.json"

Write-Output "PYTEST_CACHE=$cache"
Write-Output "PYTEST_BASETEMP=$base"
Write-Output "PYTEST_LOG=$log"
Write-Output "PYTEST_TRACE=$trace"

Push-Location $RepoRoot
try {
    # CI parity (.github/workflows/ci.yml tests job): warnings are errors there via PYTHONWARNINGS=error
    # and `-W error`, so the local full-suite proof must fail on the same warnings CI would fail on.
    # The local_shard_evidence plugin only observes: it selects nothing, changes no outcome or exit status and
    # writes the per-test trace that a sharded run is compared against.
    $env:PYTHONWARNINGS = "error"
    & $PythonExe -m pytest -p scripts.crypto_core.local_shard_evidence --local-observe --local-run-id=$pathSuffix --local-report=$trace -x -q -W error tests/crypto_core -o cache_dir=$cache --basetemp=$base *> $log
    $exit = $LASTEXITCODE
}
finally {
    Pop-Location
}

Write-Output "PYTEST_EXIT=$exit"
$traceStatus = if (Test-Path $trace) { "WRITTEN" } else { "MISSING" }
Write-Output "PYTEST_TRACE_STATUS=$traceStatus"
if (Test-Path $log) {
    Get-Content $log -Tail 160
}
exit $exit
