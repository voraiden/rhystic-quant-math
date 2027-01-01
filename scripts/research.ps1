# Start, stop, resume or review a bounded research session. Nothing is scheduled or run unattended.
# Usage: .\scripts\research.ps1 start research\sessions\example.json
#        .\scripts\research.ps1 stop|resume|review <session folder>
param([Parameter(Mandatory)][ValidateSet("start","stop","resume","review")][string]$Action,
      [Parameter(Mandatory)][string]$Path)
$ErrorActionPreference = "Stop"
$python = Join-Path $env:LOCALAPPDATA "rhystic-math\venv\Scripts\python.exe"
if (-not (Test-Path $python)) { $python = "python" }
& $python -m rhystic_math.ai.research $Action $Path
exit $LASTEXITCODE
