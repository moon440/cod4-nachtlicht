@echo off
rem SPDX-License-Identifier: GPL-3.0-or-later
rem Play the campaign: play.cmd [mission], ger_bunker if none is named.
rem The installed CoD4 runs with the "game" folder beside this file as its home:
rem levels, settings and saves are read and written there, not in the install.
rem What went wrong, if anything did, stands in game\main\console.log afterwards.
rem Steam must be running with the account that has CoD4.
setlocal
for /f "usebackq tokens=1,* delims==" %%a in ("%~dp0folders.txt") do if "%%a"=="COD4" set INSTALL=%%b
set INSTALL=%INSTALL:/=\%
set MISSION=%1
if "%MISSION%"=="" set MISSION=ger_bunker
cd /d "%~dp0game"
rem The first time, take over the keys and picture settings of the usual profile.
if not exist "players\profiles\Keller\config.cfg" (
	mkdir "players\profiles\Keller" 2>nul
	for /d %%p in ("%INSTALL%\players\profiles\*") do copy /y "%%p\config.cfg" "players\profiles\Keller\" >nul
)
rem CoD4 runs only once at a time, and a second start does nothing without saying
rem so. Tests (tools\hidden.py) look for this file and close their game at once.
echo Somebody wants to play.>player_waits
set TRIES=0
:wait
tasklist /fi "imagename eq iw3sp.exe" /nh 2>nul | "%SystemRoot%\System32\find.exe" /i "iw3sp.exe" >nul || goto free
if %TRIES%==0 echo CoD4 is still running, probably a test. Waiting for it to close...
set /a TRIES+=1
if %TRIES% geq 15 goto stuck
ping -n 3 127.0.0.1 >nul
goto wait

:free
echo Starting %MISSION%...
<nul set /p=Keller>"players\profiles\active.txt"
set SteamAppId=7940
start "" "%INSTALL%\iw3sp.exe" +set com_introplayed 1 +set logfile 2 +exec ger_keys.cfg +map %MISSION%
ping -n 11 127.0.0.1 >nul
del player_waits
tasklist /fi "imagename eq iw3sp.exe" /nh 2>nul | "%SystemRoot%\System32\find.exe" /i "iw3sp.exe" >nul && exit /b 0
echo.
echo CoD4 did not start, or closed again at once.
echo Is Steam open, and signed in with the account that has Call of Duty 4?
pause
exit /b 1

:stuck
del player_waits
echo.
echo Another CoD4 is still open. Close it (Alt+Tab, or the Task Manager: iw3sp.exe)
echo and start this file again.
pause
exit /b 1
