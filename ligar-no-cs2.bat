@echo off
setlocal EnableExtensions DisableDelayedExpansion
title Ligar o Analisador de demos ao CS2
rem O que este arquivo faz:
rem  1. acha o CS2 pela instalacao do Steam;
rem  2. cria a pasta DemosCS2 em Documentos;
rem  3. cria dois atalhos de pasta dentro do CS2 que apontam para ela.
rem Nao altera nem apaga nenhum arquivo do jogo. Rode de novo para desfazer.

set "JOGO="
set "STEAM="
for /f "tokens=2,*" %%A in ('reg query "HKCU\Software\Valve\Steam" /v SteamPath 2^>nul ^| find "SteamPath"') do set "STEAM=%%B"
if not defined STEAM for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\WOW6432Node\Valve\Steam" /v InstallPath 2^>nul ^| find "InstallPath"') do set "STEAM=%%B"
if not defined STEAM goto semsteam
set "STEAM=%STEAM:/=\%"
call :testa "%STEAM%"
if defined JOGO goto achei
set "LISTA=%STEAM%\steamapps\libraryfolders.vdf"
if not exist "%LISTA%" goto naoachei
for /f "usebackq tokens=1,*" %%A in ("%LISTA%") do if /i "%%~A"=="path" call :testa %%B
if defined JOGO goto achei
goto naoachei

:achei
echo CS2 encontrado em:
echo   "%JOGO%"
echo.
if exist "%JOGO%\cfg\demos\" goto jaligado

set "DOCS="
for /f "tokens=2,*" %%A in ('reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders" /v Personal 2^>nul ^| find "Personal"') do set "DOCS=%%B"
if not defined DOCS set "DOCS=%USERPROFILE%\Documents"
if not exist "%DOCS%\" set "DOCS=%USERPROFILE%"
set "PASTA=%DOCS%\DemosCS2"
if not exist "%PASTA%\treinos\" mkdir "%PASTA%\treinos"
if not exist "%PASTA%\treinos\" goto erro

>"%PASTA%\ligado.txt" echo Pasta ligada ao CS2 pelo Analisador de demos.
mklink /J "%JOGO%\cfg\demos" "%PASTA%" >nul
rem confere abrindo um arquivo atraves do atalho
if not exist "%JOGO%\cfg\demos\ligado.txt" goto erro
if not exist "%JOGO%\annotations\" mkdir "%JOGO%\annotations"
if exist "%JOGO%\annotations\local\" goto temlocal
mklink /J "%JOGO%\annotations\local" "%PASTA%\treinos" >nul
if not exist "%JOGO%\annotations\local\" goto errotreino
echo PRONTO. Falta so um passo:
echo volte ao site, clique em "Escolher a pasta" e selecione DemosCS2:
echo   "%PASTA%"
goto fim

:temlocal
echo As posicoes foram ligadas (F9).
echo Voce ja tem uma pasta annotations\local no CS2, e ela nao foi alterada.
echo Por isso os treinos (F10) nao vao abrir sozinhos.
goto fim

:jaligado
if exist "%JOGO%\annotations\local\" goto completo
rem ficou pela metade: completa so a parte dos treinos
if not exist "%JOGO%\cfg\demos\treinos\" mkdir "%JOGO%\cfg\demos\treinos"
if not exist "%JOGO%\annotations\" mkdir "%JOGO%\annotations"
mklink /J "%JOGO%\annotations\local" "%JOGO%\cfg\demos\treinos" >nul
if not exist "%JOGO%\annotations\local\" goto erro
:completo
echo Ja esta ligado. Nao precisa fazer mais nada aqui.
echo.
set "R="
set /p "R=Para DESFAZER, digite D e aperte Enter. Para sair, so Enter: "
if /i "%R%"=="D" goto desfaz
exit /b 0

:desfaz
rem rmdir sem /s so tira o atalho: se a pasta for de verdade e tiver arquivos, ele recusa
if exist "%JOGO%\annotations\local\" rmdir "%JOGO%\annotations\local" 2>nul
rmdir "%JOGO%\cfg\demos"
if exist "%JOGO%\cfg\demos\" goto erro
echo Desfeito. Seus arquivos continuam na pasta DemosCS2.
goto fim

:testa
if defined JOGO exit /b 0
set "T=%~1"
set "T=%T:\\=\%"
set "T=%T%\steamapps\common\Counter-Strike Global Offensive\game\csgo"
if exist "%T%\cfg\" set "JOGO=%T%"
exit /b 0

:errotreino
rmdir "%JOGO%\cfg\demos"
goto erro

:semsteam
echo Nao achei o Steam neste computador.
goto fim
:naoachei
echo Achei o Steam, mas nao o CS2. Confira se o jogo esta instalado.
goto fim
:erro
echo Nao deu certo. Feche o CS2 e tente de novo.
echo Se repetir, clique com o botao direito neste arquivo e em "Executar como administrador".
:fim
echo.
pause
