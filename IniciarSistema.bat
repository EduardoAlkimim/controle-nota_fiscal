@echo off
TITLE Sistema de Notas Fiscais
color 0A

:: 1. Garante que esta na pasta certa
cd /d "%~dp0"

echo ==============================================
echo      INICIANDO SISTEMA (Arquivo: app.py)
echo ==============================================

:: 2. Verifica se a pasta venv existe
if not exist "venv" (
    echo [ERRO] A pasta 'venv' nao existe!
    pause
    exit
)

:: 3. Abre o navegador (delay de 3 segundos)
echo O navegador abrira em breve...
timeout /t 3 >nul
start http://127.0.0.1:8000

:: 4. Roda o servidor apontando para app:app
echo.
echo Servidor rodando! 
echo NAO FECHE ESTA JANELA.
echo.

"venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8000

:: Se cair, mostra o erro
echo.
echo ==============================================
echo          ERRO FATAL NO SERVIDOR
echo ==============================================
pause