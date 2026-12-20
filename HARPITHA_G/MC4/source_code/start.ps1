param([Parameter(Mandatory=$true)][string]$AppDir,[string]$Entry='main:app')
$ErrorActionPreference='Stop'
Set-Location $AppDir
if (!(Test-Path requirements.txt)) { throw 'Application requirements.txt missing' }
if (!(Test-Path .venv)) { python -m venv .venv; if ($LASTEXITCODE) { exit $LASTEXITCODE } }
$py='.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $py -m uvicorn $Entry --host 127.0.0.1 --port 8000
exit $LASTEXITCODE
