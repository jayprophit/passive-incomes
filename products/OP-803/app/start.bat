@echo off
cd /d "%~dp0"
py -3 server.py --host 127.0.0.1 --port 8082 %*
if errorlevel 1 python server.py --host 127.0.0.1 --port 8082 %*
