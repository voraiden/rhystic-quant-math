@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
 echo Usage: research start config.json ^| resume folder ^| stop folder ^| review folder
 exit /b 2
)
python -m rhystic_math.ai.research %* --sessions local_data/sessions
