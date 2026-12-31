@echo off
title Practice bot
cd /d "%~dp0"
if not exist bot.py goto zipped
if not exist start.py goto zipped
rem Everything stays in this folder, including Python and temporary files.
if not exist tmp mkdir tmp
set "TEMP=%~dp0tmp"
set "TMP=%~dp0tmp"
set "PIP_NO_CACHE_DIR=1"
set "PIP_DISABLE_PIP_VERSION_CHECK=1"
set "PYTHONNOUSERSITE=1"
if exist ready.txt goto run
echo First start: downloading what the bot needs into this folder. This happens once.
echo It can take a few minutes on a flash drive.
rem Already unpacked by an earlier try? Then use it.
python\tools\python.exe -c "import ssl, pip" >nul 2>nul
if "%errorlevel%"=="0" goto install
set "STEP=downloading Python"
curl.exe -fL -o python.zip https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg
if not "%errorlevel%"=="0" goto fail
set "STEP=unpacking Python"
if not exist python mkdir python
rem Some flash drives refuse to store file dates. That is harmless, so test Python itself instead.
tar.exe -xmf python.zip -C python
python\tools\python.exe -c "import ssl, pip"
if not "%errorlevel%"=="0" goto fail
del python.zip
:install
set "STEP=installing the MetaTrader 5 link"
python\tools\python.exe -m pip install --no-warn-script-location --only-binary=:all: MetaTrader5==5.0.6231 numpy==1.26.4 tzdata==2026.6
if not "%errorlevel%"=="0" goto fail
set "STEP=checking the MetaTrader 5 link"
python\tools\python.exe -c "import MetaTrader5, tzdata"
if not "%errorlevel%"=="0" goto fail
echo ok> ready.txt
:run
python\tools\python.exe start.py
goto stay
:zipped
echo The bot files are not next to this file.
echo You are probably running it from inside the zip.
echo.
echo Close this window. Right-click Trading Bot.zip, choose Extract All,
echo pick the CloudWork folder on your flash drive,
echo then open Start practice from there.
goto stay
:fail
echo.
echo It stopped while %STEP%. The reason is in the lines above.
:stay
echo.
echo Send Claude a picture of this window. It stays open until you close it with the X.
cmd /k
