@echo off
setlocal
call "%~dp0LANCER_EKOLE_QUEBEC.bat" --profil enseignant %*
exit /b %errorlevel%
