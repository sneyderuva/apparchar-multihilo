@echo off
if not "%~1"=="min" (start "" /min "%~f0" min & exit /b)
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py -3
title Construyendo los ejecutables
set OPC=--noconfirm --clean --onefile --distpath "%~dp0ejecutable" --workpath "%TEMP%\apparchar_build" --specpath "%TEMP%\apparchar_build" --paths "%~dp0codigo"
%PY% -m pip install --upgrade --quiet pyinstaller > construir_log.txt 2>&1
%PY% -m PyInstaller %OPC% --console --name ApparcharServidor "%~dp0codigo\apparchar.py" >> construir_log.txt 2>&1
%PY% -m PyInstaller %OPC% --windowed --name PuertaApparchar "%~dp0codigo\cliente_puerta.py" >> construir_log.txt 2>&1
%PY% -m PyInstaller %OPC% --console --name VentaFlash "%~dp0codigo\simulador_compradores.py" >> construir_log.txt 2>&1
%PY% -m PyInstaller %OPC% --console --name DemoCarrera "%~dp0codigo\demo_carrera.py" >> construir_log.txt 2>&1
echo FIN >> construir_log.txt
exit
