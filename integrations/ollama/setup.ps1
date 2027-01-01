<#
Sets up rhystic-ai for a local Ollama model. Creates a private virtual environment and
installs this repository into it. Downloads Python packages only: it never pulls a model
and never changes Ollama's configuration.
#>
param([string]$Venv = "$env:LOCALAPPDATA\rhystic-math\venv")
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path

if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Python 3.10+ is required." }
if (-not (Test-Path "$Venv\Scripts\python.exe")) { python -m venv $Venv }
& "$Venv\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check -e $repo
if ($LASTEXITCODE -ne 0) { throw "Installation failed." }

if (Get-Command ollama -ErrorAction SilentlyContinue) {
    Write-Host "Installed models (starts Ollama if it is not running):"
    ollama list
} else {
    Write-Host "Ollama not found. Install it from https://ollama.com to use local models."
}
Write-Host "`nReady. Run: .\integrations\ollama\rhystic-ai.ps1 -Model <name>"
