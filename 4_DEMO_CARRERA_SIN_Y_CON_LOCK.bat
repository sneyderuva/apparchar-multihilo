@echo off
cd /d "%~dp0codigo"
set PY=python
where py >nul 2>nul && set PY=py -3
title Demo de la carrera
%PY% demo_carrera.py
pause
