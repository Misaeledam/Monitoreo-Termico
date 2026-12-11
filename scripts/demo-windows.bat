@echo off
REM Demostracion del sistema en Windows, sin hardware (entorno virtual simulado).
REM Uso: doble clic, o desde una terminal:  scripts\demo-windows.bat
REM Requiere Python 3.11 o superior instalado (python.org).
cd /d "%~dp0.."
if not exist .venv (
  echo Creando el entorno virtual...
  py -3 -m venv .venv || python -m venv .venv
)
call .venv\Scripts\activate.bat
echo Instalando dependencias...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -e .
python -m monitoreo demo --campana 7 %*
pause
