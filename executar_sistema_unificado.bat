@echo off
chcp 65001 >nul
echo ========================================
echo Sistema Unificado de Relatórios PAG
echo ========================================
echo.
echo Iniciando sistema...
echo.

cd /d "%~dp0"

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python não encontrado no PATH
    echo Por favor, instale o Python 3.7+ e adicione ao PATH
    pause
    exit /b 1
)

REM Verificar se as dependências estão instaladas
echo Verificando dependências...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ATENÇÃO: Erro ao instalar dependências
    echo Tentando instalar manualmente...
    pip install pandas openpyxl tkinter
)

echo.
echo Executando sistema unificado...
python main.py

if errorlevel 1 (
    echo.
    echo ERRO: Falha ao executar o sistema
    echo Verifique se todas as dependências estão instaladas
    pause
)

echo.
echo Sistema finalizado.
pause
