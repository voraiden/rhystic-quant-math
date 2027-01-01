<# Launcher: .\rhystic-ai.ps1 -Model qwen3.5:9b [extra rhystic-ai options] #>
param(
    [Parameter(Mandatory = $true)][string]$Model,
    [string]$Venv = "$env:LOCALAPPDATA\rhystic-math\venv",
    [Parameter(ValueFromRemainingArguments = $true)]$Rest
)
$exe = "$Venv\Scripts\rhystic-ai.exe"
if (-not (Test-Path $exe)) { throw "Run setup.ps1 first." }
& $exe --provider ollama --model $Model @Rest
exit $LASTEXITCODE
