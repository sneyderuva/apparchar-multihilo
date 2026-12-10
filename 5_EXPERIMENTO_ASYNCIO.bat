@echo off
cd /d "%~dp0codigo"
set PY=python
where py >nul 2>nul && set PY=py -3
title Experimento asyncio
%PY% experimento_asyncio.py 100
pause
