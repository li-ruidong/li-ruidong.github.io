@echo off
setlocal
pushd "%~dp0"
set "PYTHONUTF8=1"
set "RUNNER="
py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 set "RUNNER=py -3"
if not defined RUNNER (
  python -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
  if not errorlevel 1 set "RUNNER=python"
)
if defined RUNNER goto build
rem A Codex desktop terminal can have the bundled runtime without Python on PATH.
for %%N in (node.exe) do set "NODEDIR=%%~dp$PATH:N"
if defined NODEDIR if exist "%NODEDIR%..\..\python\python.exe" (
  "%NODEDIR%..\..\python\python.exe" build.py %*
  goto done
)
echo Python 3.10 or later is required. See README.md.
set "RESULT=1"
goto finish
:build
%RUNNER% build.py %*
:done
set "RESULT=%ERRORLEVEL%"
:finish
popd
if "%~1"=="" pause
exit /b %RESULT%
