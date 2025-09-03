@echo off
chcp 65001 >nul
echo ========================================
echo    RELATORIO ABC - VERSAO TKINTER
echo ========================================
echo.
echo 🚀 Iniciando sistema muito mais rapido!
echo.

REM Verifica se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERRO: Python nao encontrado!
    echo Instale o Python e tente novamente.
    pause
    exit /b 1
)

REM Verifica se as dependências estão instaladas
echo 📦 Verificando dependencias...
pip show fpdf2 >nul 2>&1
if errorlevel 1 (
    echo 📥 Instalando dependencias (muito mais leves que Streamlit)...
    pip install -r requirements_tkinter.txt
    if errorlevel 1 (
        echo ❌ ERRO: Falha ao instalar dependencias!
        pause
        exit /b 1
    )
)

echo.
echo ✅ Dependencias OK!
echo 🎯 Iniciando aplicacao Tkinter...
echo.
echo 💡 VANTAGENS desta versao:
echo    • PDF profissional com FPDF
echo    • Interface nativa muito mais rapida
echo    • Sem servidor web (sem porta 8501)
echo    • Exportacao Excel incluida
echo    • Muito mais leve e eficiente
echo.

REM Inicia a aplicação Tkinter
python relatorio_abc_tkinter_simples.py

if errorlevel 1 (
    echo.
    echo ❌ Erro ao executar aplicacao!
    pause
    exit /b 1
)

echo.
echo ✅ Aplicacao encerrada com sucesso!
pause
