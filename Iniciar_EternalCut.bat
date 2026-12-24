@echo off
setlocal
chcp 65001 >nul
title EternalCut
cd /d "%~dp0"

for %%F in (EternalCut_gui.py EternalCut_idioma.py EternalCut_en.py EternalCut_core.py EternalCut_anuncios.py) do if not exist "%%F" (
  echo.
  echo  Falta o arquivo / Missing file: %%F
  echo  %~dp0
  echo  Coloque todos os arquivos do EternalCut na mesma pasta.
  echo  Put all EternalCut files in the same folder.
  echo.
  pause
  exit /b 1
)

call :procurar
if defined PY goto :run

echo.
echo  Instalando componentes (numpy, PySide6) - so na primeira vez...
echo  Installing components (numpy, PySide6) - first run only...
echo.
python -m pip install numpy "PySide6==6.12.0"
if errorlevel 1 py -3 -m pip install numpy "PySide6==6.12.0"
call :procurar
if defined PY goto :run

echo.
echo  Nao consegui instalar. Confira se o Python 3 esta instalado (python.org,
echo  marcando "Add python.exe to PATH") e rode este arquivo de novo.
echo  Could not install. Make sure Python 3 is installed (python.org, with
echo  "Add python.exe to PATH" checked) and run this file again.
echo.
pause
exit /b 1

:run
echo.
echo  Abrindo o EternalCut... / Starting EternalCut...
echo  (nao feche esta janela / do not close this window)
%PY% EternalCut_gui.py %*
if errorlevel 1 pause
exit /b

:procurar
set "PY="
python -c "import numpy, PySide6" >nul 2>&1
if not errorlevel 1 set "PY=python"
if defined PY exit /b 0
py -3 -c "import numpy, PySide6" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
exit /b 0
