@echo off
setlocal
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%~dp0outils\lancer_ecole.py" --profil eleve %*
) else (
  python "%~dp0outils\lancer_ecole.py" --profil eleve %*
)
exit /b %errorlevel%
