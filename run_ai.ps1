
param(
    [ValidateSet(
        "verify",
        "relationships",
        "preprocess",
        "test"
    )]
    [string]$Task = "verify"
)

$Root = $PSScriptRoot
$Backend = Join-Path $Root "backend"
$Python = Join-Path $Backend ".venv\Scripts\python.exe"

$Scripts = @{
    "verify" = "scripts\verify_datasets.py"
    "relationships" = "scripts\check_relationships.py"
    "preprocess" = "scripts\preprocess_datasets.py"
    "test" = "scripts\test_environment.py"
}

$ScriptPath = Join-Path $Backend $Scripts[$Task]

if (-not (Test-Path $Python)) {
    Write-Error "Python environment not found: $Python"
    exit 1
}

if (-not (Test-Path $ScriptPath)) {
    Write-Error "Python script not found: $ScriptPath"
    exit 1
}

Push-Location $Backend

try {
    Write-Host "Running SYNAPSE task: $Task"
    & $Python $ScriptPath

    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
