@echo off
cd /d "%~dp0codigo"
set PY=python
where py >nul 2>nul && set PY=py -3
title Prueba de carga
%PY% prueba_carga.py /lento 127.0.0.1
pause
