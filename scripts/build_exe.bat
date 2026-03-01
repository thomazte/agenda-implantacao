@echo off
cd /d "%~dp0.."

where py >nul 2>&1
if %errorlevel% equ 0 (set PY=py) else (
    where python >nul 2>&1
    if %errorlevel% neq 0 (
        echo Python nao encontrado no PATH. Instale o Python e marque "Add Python to PATH".
        pause
        exit /b 1
    )
    set PY=python
)

echo.
echo [1/3] Verificando PyInstaller...
%PY% -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller nao encontrado. Instalando...
    %PY% -m pip install pyinstaller
)

echo.
echo [2/3] Gerando AgendaSupervisor.exe...
%PY% -m PyInstaller --onefile --windowed --name AgendaSupervisor --clean src\agenda_supervisor.py
if errorlevel 1 (
    echo ERRO ao gerar supervisor.
    pause
    exit /b 1
)

echo.
echo [3/3] Gerando AgendaTecnico.exe...
%PY% -m PyInstaller --onefile --windowed --name AgendaTecnico --clean src\agenda_tecnico.py
if errorlevel 1 (
    echo ERRO ao gerar tecnico.
    pause
    exit /b 1
)

echo.
echo Pronto! Executaveis em: dist\AgendaSupervisor.exe e dist\AgendaTecnico.exe
echo Copie a pasta dist e coloque o config.txt na mesma pasta do .exe
echo.
pause
