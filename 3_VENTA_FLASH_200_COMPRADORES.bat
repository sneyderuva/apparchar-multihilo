@echo off
cd /d "%~dp0codigo"
set PY=python
where py >nul 2>nul && set PY=py -3
title Venta flash
%PY% simulador_compradores.py standup-llanero 200
pause
