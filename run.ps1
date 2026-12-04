$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$demoPython = Get-Command python -ErrorAction SilentlyContinue
if (-not $demoPython) {
    $bundled = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
    if (Test-Path -LiteralPath $bundled) { & $bundled app.py; exit $LASTEXITCODE }
    throw 'Install Python 3.11+ and make it available on PATH.'
}
& $demoPython.Source app.py
exit $LASTEXITCODE

