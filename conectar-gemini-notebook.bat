@echo off
setlocal EnableExtensions
title Conectar Claude ao Gemini Notebook (NotebookLM)

rem ======================================================================
rem  Conecta o Claude (Desktop e/ou Code) ao Gemini Notebook / NotebookLM
rem  usando o projeto open source jacob-bd/gemini-notebook-mcp-cli.
rem
rem  O que este script faz, em ordem:
rem    1. Instala o gerenciador "uv" (se ainda nao existir)
rem    2. Instala ou atualiza o pacote notebooklm-mcp-cli
rem    3. Abre o navegador para o login na conta Google
rem    4. Registra o servidor MCP no Claude Desktop e no Claude Code
rem    5. Mostra o estado final da configuracao
rem
rem  Pode ser executado de novo a qualquer momento: ele atualiza o pacote
rem  e refaz o login/configuracao sem duplicar nada.
rem  Nao precisa de "Executar como administrador".
rem ======================================================================

echo.
echo ==================================================================
echo   CONECTAR CLAUDE AO GEMINI NOTEBOOK (NotebookLM)
echo ==================================================================
echo.
echo  AVISOS IMPORTANTES - leia antes de continuar:
echo.
echo   - Ferramenta NAO OFICIAL. Usa APIs internas do Google, que podem
echo     mudar sem aviso e podem nao estar alinhadas aos Termos de Uso.
echo   - O login guarda os cookies da sessao Google neste computador.
echo     Esses cookies dao acesso a conta inteira, nao so aos notebooks.
echo   - Recomendado: usar uma conta Google dedicada, contendo apenas
echo     os notebooks que o Claude precisa consultar.
echo.
choice /C SN /N /M "Deseja continuar? [S/N] "
if errorlevel 2 goto :cancelado

rem O uv e as ferramentas instaladas por ele ficam nesta pasta.
set "PATH=%USERPROFILE%\.local\bin;%PATH%"

rem ---------------------------------------------------------------- 1/5
echo.
echo [1/5] Verificando o gerenciador de pacotes uv...
where uv >nul 2>nul
if not errorlevel 1 goto :uv_ok

echo       uv nao encontrado. Instalando pelo instalador oficial...
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if errorlevel 1 goto :erro_uv
where uv >nul 2>nul
if errorlevel 1 goto :erro_uv

:uv_ok
echo       uv disponivel.

rem ---------------------------------------------------------------- 2/5
echo.
echo [2/5] Instalando ou atualizando o notebooklm-mcp-cli...
uv tool install --force notebooklm-mcp-cli
if errorlevel 1 goto :erro_pacote

where nlm >nul 2>nul
if errorlevel 1 goto :erro_path
echo       Pacote instalado.

rem ---------------------------------------------------------------- 3/5
echo.
echo [3/5] Login na conta Google.
echo       Um navegador sera aberto. Entre com a conta Google que contem
echo       os seus notebooks e aguarde a janela fechar sozinha.
echo.
pause
nlm login --storage protected
if errorlevel 1 goto :erro_login

echo.
echo       Conferindo o login...
nlm login --check
if errorlevel 1 goto :erro_login

rem ---------------------------------------------------------------- 4/5
echo.
echo [4/5] Registrando o servidor MCP no Claude.
echo.
echo       ATENCAO: feche o Claude Desktop COMPLETAMENTE antes de seguir
echo       (clique com o botao direito no icone da bandeja, ao lado do
echo       relogio, e escolha Sair). Com ele aberto, a configuracao nao
echo       e gravada.
echo.
pause

set "ALGUM_OK=0"

echo.
echo       - Claude Desktop:
nlm setup add claude-desktop --profile regular
if errorlevel 1 goto :desktop_falhou
set "ALGUM_OK=1"
goto :claude_code

:desktop_falhou
echo         Nao foi possivel configurar o Claude Desktop (nao instalado
echo         ou ainda aberto). Seguindo adiante.

:claude_code
echo.
echo       - Claude Code:
where claude >nul 2>nul
if errorlevel 1 goto :code_ausente
nlm setup add claude-code
if errorlevel 1 goto :code_falhou
set "ALGUM_OK=1"
goto :resumo

:code_ausente
echo         Claude Code nao encontrado neste computador. Etapa ignorada.
goto :resumo

:code_falhou
echo         Nao foi possivel configurar o Claude Code. Seguindo adiante.

rem ---------------------------------------------------------------- 5/5
:resumo
echo.
echo [5/5] Estado da configuracao:
echo.
nlm setup list

echo.
echo ==================================================================
if "%ALGUM_OK%"=="1" goto :sucesso

echo   INSTALACAO FEITA, MAS NENHUM CLAUDE FOI CONFIGURADO.
echo.
echo   O pacote e o login estao prontos. Para concluir, instale o Claude
echo   Desktop ou o Claude Code, feche-o por completo e rode este script
echo   de novo - ou execute o assistente:  nlm setup
echo ==================================================================
goto :fim_erro

:sucesso
echo   CONCLUIDO.
echo.
echo   Abra o Claude novamente. O servidor aparece com o nome
echo   "gemini-notebook-mcp". Teste pedindo: "liste meus notebooks".
echo.
echo   Manutencao:
echo     - Login expirou (ocorre a cada poucas semanas):  nlm login
echo     - Diagnostico de problemas:                      nlm doctor
echo     - Desconectar do Claude Desktop:
echo         nlm setup remove claude-desktop --profile regular
echo     - Este servidor expoe 55 ferramentas e consome contexto do
echo       Claude. Desative-o quando nao estiver usando.
echo ==================================================================
echo.
pause
endlocal
exit /b 0

rem ------------------------------------------------------------- erros
:cancelado
echo.
echo Operacao cancelada. Nada foi instalado.
goto :fim_erro

:erro_uv
echo.
echo ERRO: nao foi possivel instalar o uv.
echo Verifique a conexao com a internet (ou o proxy/antivirus da rede) e
echo tente de novo. Instalacao manual: https://docs.astral.sh/uv/
goto :fim_erro

:erro_pacote
echo.
echo ERRO: a instalacao do notebooklm-mcp-cli falhou.
echo Veja a mensagem acima. Causa mais comum: sem acesso ao pypi.org.
goto :fim_erro

:erro_path
echo.
echo ERRO: o pacote foi instalado, mas o comando "nlm" nao foi encontrado.
echo Execute:  uv tool update-shell
echo Depois feche esta janela e rode o script novamente.
goto :fim_erro

:erro_login
echo.
echo ERRO: o login na conta Google nao foi concluido.
echo Rode o script de novo e finalize o login no navegador que abrir.
echo Se persistir, execute:  nlm doctor
goto :fim_erro

:fim_erro
echo.
pause
endlocal
exit /b 1
