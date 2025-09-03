@echo off
chcp 65001 >nul
echo ========================================
echo    RELATORIO ABC - VENDA E MARGEM
echo ========================================
echo.
echo Iniciando sistema de relatórios...
echo.

REM Verifica se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Instale o Python e tente novamente.
    pause
    exit /b 1
)

REM Verifica se as dependências estão instaladas
echo Verificando dependencias...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r requirements_relatorio_abc.txt
    if errorlevel 1 (
        echo ERRO: Falha ao instalar dependencias!
        pause
        exit /b 1
    )
)

echo.
echo Iniciando interface web...
echo Acesse: http://localhost:8501
echo.
echo Pressione Ctrl+C para parar o servidor
echo.

REM Inicia o Streamlit
streamlit run relatorio_abc_venda_margem.py --server.port 8501 --server.headless true

pause
