@echo off
chcp 65001 > nul
echo.
echo ========================================
echo   RELATÓRIO ABC - ORACLE WINTHOR
echo ========================================
echo.

:: Verificar se Python está instalado
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ ERRO: Python não encontrado!
    echo    Por favor, instale Python 3.8 ou superior
    echo    Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Mostrar versão do Python
echo ✅ Python encontrado:
python --version

:: Navegar para o diretório do script
cd /d "%~dp0"

echo.
echo 📦 Instalando/Verificando dependências...
echo.

:: Instalar dependências
pip install -r requirements_oracle.txt --quiet --disable-pip-version-check

if errorlevel 1 (
    echo.
    echo ❌ ERRO: Falha ao instalar dependências!
    echo    Tentando com --user...
    pip install -r requirements_oracle.txt --user --quiet --disable-pip-version-check
    
    if errorlevel 1 (
        echo.
        echo ❌ ERRO: Não foi possível instalar as dependências!
        echo    Verifique sua conexão com a internet e tente novamente.
        pause
        exit /b 1
    )
)

echo ✅ Dependências instaladas com sucesso!
echo.

:: Verificar se o Oracle Instant Client está instalado
if not exist "C:\oracle\instantclient_23_9" (
    echo.
    echo ⚠️  AVISO: Oracle Instant Client não encontrado!
    echo    Caminho esperado: C:\oracle\instantclient_23_9
    echo.
    echo    Para instalar:
    echo    1. Baixe o Oracle Instant Client 23.9
    echo    2. Extraia para C:\oracle\instantclient_23_9
    echo    3. Execute novamente este script
    echo.
    pause
    exit /b 1
)

echo ✅ Oracle Instant Client encontrado!
echo.

echo 🚀 Iniciando Relatório ABC Oracle...
echo.

:: Executar o sistema
python relatorio_abc_oracle.py

:: Verificar se houve erro
if errorlevel 1 (
    echo.
    echo ❌ ERRO: Falha ao executar o sistema!
    echo    Verifique os logs acima para mais detalhes.
) else (
    echo.
    echo ✅ Sistema executado com sucesso!
)

echo.
echo Pressione qualquer tecla para sair...
pause > nul
