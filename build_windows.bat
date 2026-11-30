@echo off
setlocal
cd /d "%~dp0"
title Gerar executavel - Gerador RSM

REM Uso normal: build_windows.bat        (programa SEM janela de terminal)
REM Diagnostico: build_windows.bat debug (mantem o terminal para ver mensagens de erro)
set CONSOLE=--noconsole
if /i "%~1"=="debug" set CONSOLE=--console

REM --- 1. Conferir se os arquivos necessarios estao na pasta ---
for %%F in (app_rsm.py launcher.py requirements.txt copiar_plotly.py) do (
    if not exist "%%F" (
        echo [ERRO] Arquivo nao encontrado nesta pasta: %%F
        pause
        exit /b 1
    )
)

REM --- 2. Escolher o Python (prefere 3.12 ou 3.11) ---
set PY=
py -3.12 --version >nul 2>&1 && set PY=py -3.12
if not defined PY py -3.11 --version >nul 2>&1 && set PY=py -3.11
if not defined PY python --version >nul 2>&1 && set PY=python
if not defined PY (
    echo [ERRO] Python nao encontrado. Instale o Python 3.12 em python.org
    echo        e marque "Add Python to PATH" no instalador.
    pause
    exit /b 1
)
echo Usando: %PY%
%PY% --version

REM --- 3. Ambiente virtual (reaproveitado se ja existir; apague a pasta .venv para recriar) ---
if not exist .venv\Scripts\activate.bat (
    %PY% -m venv .venv
    if errorlevel 1 ( echo [ERRO] Falha ao criar o ambiente virtual. & pause & exit /b 1 )
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 ( echo [ERRO] Falha ao instalar dependencias. & pause & exit /b 1 )

REM --- 4. Copiar o Plotly.js local (app 100%% offline) ---
python copiar_plotly.py
if errorlevel 1 ( echo [ERRO] Falha ao copiar o plotly.min.js. & pause & exit /b 1 )
if not exist assets\plotly.min.js ( echo [ERRO] assets\plotly.min.js nao foi criado. & pause & exit /b 1 )

REM --- 5. Gerar o executavel ---
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

python -m PyInstaller --noconfirm --clean --onedir %CONSOLE% --name RSM --collect-all streamlit --copy-metadata streamlit --recursive-copy-metadata streamlit --collect-submodules openpyxl --add-data "app_rsm.py;." --add-data "assets;assets" launcher.py
if errorlevel 1 (
    echo.
    echo [ERRO] O PyInstaller falhou. Leia as ultimas linhas acima.
    pause
    exit /b 1
)

if not exist dist\RSM\RSM.exe (
    echo [ERRO] O build terminou mas dist\RSM\RSM.exe nao existe.
    echo        Verifique se o antivirus apagou o arquivo.
    pause
    exit /b 1
)

echo.
echo ===== PRONTO! O programa esta em dist\RSM\RSM.exe =====
echo Lembrete: para enviar a alguem, gere o instalador (instalador.iss) ou compacte a pasta dist\RSM inteira.
echo Se algo falhar ao abrir o programa, veja: %%LOCALAPPDATA%%\GeradorRSM\rsm.log
echo.
choice /c SN /m "Abrir o programa agora para testar"
if errorlevel 2 goto fim
start "" "dist\RSM\RSM.exe"
:fim
pause
