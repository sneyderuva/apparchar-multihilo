@echo off
cd /d "%~dp0codigo"
set PYW=pythonw
where pyw >nul 2>nul && set PYW=pyw -3
start "" %PYW% cliente_puerta.py
