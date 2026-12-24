@echo off
setlocal
chcp 65001 >nul
title Gerar o EternalCut.exe
cd /d "%~dp0"

rem  Uso:  Gerar_EXE.bat            -> pasta dist\EternalCut com o EternalCut.exe (recomendado)
rem         Gerar_EXE.bat arquivo    -> um unico dist\EternalCut.exe
rem  Usage: Gerar_EXE.bat            -> folder dist\EternalCut with EternalCut.exe (recommended)
rem         Gerar_EXE.bat arquivo    -> a single dist\EternalCut.exe

if /i "%~1"=="arquivo" set "ETERNALCUT_UM_ARQUIVO=1"

for %%F in (EternalCut_gui.py EternalCut_idioma.py EternalCut_en.py EternalCut_core.py EternalCut_anuncios.py EternalCut.spec icone.png EternalCut.ico) do if not exist "%%F" (
  echo.
  echo  Falta o arquivo / Missing file: %%F
  echo  Coloque todos os arquivos do EternalCut na mesma pasta.
  echo  Put all EternalCut files in the same folder.
  echo.
  pause
  exit /b 1
)

set "PY="
python -c "import sys" >nul 2>&1
if not errorlevel 1 set "PY=python"
if not defined PY (
  py -3 -c "import sys" >nul 2>&1
  if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
  echo.
  echo  Python 3 nao encontrado. Instale em python.org marcando "Add python.exe to PATH".
  echo  Python 3 not found. Install it from python.org with "Add python.exe to PATH" checked.
  echo.
  pause
  exit /b 1
)

echo.
echo  Instalando os componentes (so demora na primeira vez)...
echo  Installing the components (slow only the first time)...
%PY% -m pip install pyinstaller numpy "PySide6==6.12.0"
if errorlevel 1 goto :erro

echo.
echo  Gerando o programa (pode levar alguns minutos)...
echo  Building the program (this can take a few minutes)...
%PY% -m PyInstaller EternalCut.spec --noconfirm --clean
if errorlevel 1 goto :erro

echo.
echo  Pronto! / Done!
if defined ETERNALCUT_UM_ARQUIVO (
  echo  dist\EternalCut.exe
  explorer dist
) else (
  echo  dist\EternalCut\EternalCut.exe
  explorer dist\EternalCut
)
echo.
echo  O FFmpeg nao vai junto: coloque ffmpeg.exe e ffprobe.exe ao lado do EternalCut.exe,
echo  ou rode no Prompt de Comando:  winget install Gyan.FFmpeg
echo  FFmpeg is not included: put ffmpeg.exe and ffprobe.exe next to EternalCut.exe,
echo  or run in a Command Prompt:  winget install Gyan.FFmpeg
echo.
pause
exit /b 0

:erro
echo.
echo  Deu erro. Copie o texto acima e relate em github.com/EternalTools/EternalCut/issues
echo  Something went wrong. Copy the text above and report it at github.com/EternalTools/EternalCut/issues
echo.
pause
exit /b 1
