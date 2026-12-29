@echo off
cd /d "%~dp0"
if "%PORT%"=="" set PORT=8081
python server.py --host 127.0.0.1 --port %PORT% %*
