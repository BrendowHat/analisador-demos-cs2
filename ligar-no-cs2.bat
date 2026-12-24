@echo off
setlocal EnableExtensions DisableDelayedExpansion
title Ligar o Analisador de demos ao CS2
rem O que este arquivo faz:
rem  1. acha o CS2 pela instalacao do Steam;
rem  2. cria a pasta DemosCS2 em Documentos;
rem  3. grava nela quatro arquivos de comandos do CS2 (F7 a F10);
rem     e um guia vazio para cada mapa;
rem  4. cria dois atalhos de pasta dentro do CS2 que apontam para ela.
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

>"%PASTA%\ligado.txt" echo criando
mklink /J "%JOGO%\cfg\demos" "%PASTA%" >nul
rem confere abrindo um arquivo atraves do atalho
if not exist "%JOGO%\cfg\demos\ligado.txt" goto erro
call :grava
if errorlevel 1 goto erro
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
call :grava
if errorlevel 1 goto erro
echo Ja esta ligado, e os comandos foram atualizados. Pode fechar.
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

:grava
rem os quatro .cfg sao fixos; o site so grava arquivos .txt nesta pasta
set "D=%JOGO%\cfg\demos"
>"%D%\treino.cfg" echo sv_cheats 1
>>"%D%\treino.cfg" echo mp_warmup_end
>>"%D%\treino.cfg" echo mp_freezetime 0
>>"%D%\treino.cfg" echo mp_roundtime 60
>>"%D%\treino.cfg" echo mp_roundtime_defuse 60
>>"%D%\treino.cfg" echo mp_limitteams 0
>>"%D%\treino.cfg" echo mp_autoteambalance 0
>>"%D%\treino.cfg" echo mp_maxmoney 60000
>>"%D%\treino.cfg" echo mp_startmoney 60000
>>"%D%\treino.cfg" echo mp_buytime 9999
>>"%D%\treino.cfg" echo mp_buy_anywhere 1
>>"%D%\treino.cfg" echo ammo_grenade_limit_total 5
>>"%D%\treino.cfg" echo sv_infinite_ammo 1
>>"%D%\treino.cfg" echo sv_grenade_trajectory_prac_pipreview 1
>>"%D%\treino.cfg" echo bot_kick
>>"%D%\treino.cfg" echo mp_restartgame 1
>"%D%\pos.cfg" echo sv_cheats 1
>>"%D%\pos.cfg" echo exec demos/pos.txt
>"%D%\ligar.cfg" echo bind "F7" "ad_ant"
>>"%D%\ligar.cfg" echo bind "F8" "exec demos/ligar"
>>"%D%\ligar.cfg" echo bind "F9" "exec demos/pos"
>>"%D%\ligar.cfg" echo bind "F10" "exec demos/guia"
>>"%D%\ligar.cfg" echo exec demos/lista.txt
>>"%D%\ligar.cfg" echo exec demos/treino
>>"%D%\ligar.cfg" echo echo "Analisador de demos ligado: F8 prepara, F9 proxima granada, F7 volta, F10 carrega o treino"
>"%D%\guia.cfg" echo sv_cheats 1
>>"%D%\guia.cfg" echo sv_allow_annotations_access_level 2
>>"%D%\guia.cfg" echo exec demos/guia.txt
rem um guia vazio por mapa: o CS2 so lista os guias que existem quando ele abre
if not exist "%D%\treinos\Analisador\" mkdir "%D%\treinos\Analisador"
for %%M in (ancient anubis cache dust2 inferno mirage nuke overpass train vertigo) do call :vazio de_%%M
>"%D%\ligado.txt" echo versao 4
if not exist "%D%\guia.cfg" exit /b 1
exit /b 0

:vazio
set "V=%D%\treinos\Analisador\%1.txt"
if exist "%V%" exit /b 0
>"%V%" echo ^<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} --^>
>>"%V%" echo {
>>"%V%" echo 	MapName = "%1"
>>"%V%" echo 	WorkshopSubmissionID = ""
>>"%V%" echo 	ScreenText =
>>"%V%" echo 	{
>>"%V%" echo 	}
>>"%V%" echo }
exit /b 0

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
