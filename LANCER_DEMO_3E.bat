@echo off
setlocal
python -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto use_python
py -3 -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto use_py
echo Python 3.10 ou plus recent est requis.
pause
exit /b 1

:use_python
python "%~dp0outils\lancer_demo_3e.py" %*
goto finished

:use_py
py -3 "%~dp0outils\lancer_demo_3e.py" %*

:finished
if errorlevel 1 goto failed
exit /b 0

:failed
set "EKOLE_DEMO_EXIT=%errorlevel%"
if "%~1"=="" pause
exit /b %EKOLE_DEMO_EXIT%
