@echo off
title Receptor do Analisador CS2
rem O que este arquivo faz: enquanto a janela esta aberta, olha a area de
rem transferencia. Quando o site copia um treino, confere linha por linha e
rem grava em Documentos\DemosCS2. Nao usa a internet e nao mexe no CS2.
set "EU=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t=[IO.File]::ReadAllText($env:EU);& ([scriptblock]::Create($t.Substring($t.IndexOf('#'+'INICIO'))))"
echo.
pause
exit /b
#INICIO
$ErrorActionPreference = 'Stop'
$Host.UI.RawUI.WindowTitle = 'Receptor do Analisador CS2'
$docs = [Environment]::GetFolderPath('MyDocuments')
$pasta = Join-Path $docs 'DemosCS2'
if (-not (Test-Path -LiteralPath (Join-Path $pasta 'ligado.txt'))) {
  Write-Host ''
  Write-Host 'Falta o primeiro passo: abra antes o arquivo ligar-no-cs2.bat.'
  Write-Host 'Procurei em:' $pasta
  return
}
Write-Host ''
Write-Host 'RECEPTOR LIGADO'
Write-Host 'Deixe esta janela aberta, pode minimizar. Feche quando acabar de treinar.'
Write-Host 'Ele so olha o que o site copiou e grava os treinos em:'
Write-Host "  $pasta"
Write-Host ''

# so passam comandos de treino: posicao, mira, dar granada e os atalhos ad_
$n = '-?\d{1,6}(?:\.\d{1,6})?'
$c = "(?:setpos $n $n $n|setang $n $n $n|give weapon_[a-z]{2,20}|sv_cheats 1|alias ad_[a-z0-9]{1,8} ad_[a-z0-9]{1,8}|ad_prox)"
$linha = "^(?:$c(?:; ?$c)*;?|alias ad_[a-z0-9]{1,8} ""$c(?:; ?$c)*""|exec demos/lista\.txt|annotation_load de_[a-z0-9_]{1,24}|echo ""[^"";]{0,200}"")?$"
$utf8 = New-Object System.Text.UTF8Encoding $false

function Recebe([string]$t) {
  $L = $t -split "\r?\n"
  if ($L[0] -notmatch '^#ANALISADOR-CS2 1 \d+$') { return 'cabecalho' }
  $nome = $null; $arq = @{}; $ordem = @(); $fim = $false
  foreach ($x in $L[1..($L.Length - 1)]) {
    if ($x -ceq '#FIM') { $fim = $true; break }
    if ($x -cmatch '^#ARQUIVO (pos\.txt|lista\.txt|guia\.txt|treinos/Analisador/de_[a-z0-9_]{1,24}\.txt)$') {
      $nome = $Matches[1]; $arq[$nome] = New-Object System.Collections.Generic.List[string]; $ordem += $nome; continue
    }
    if (-not $nome) { return 'formato' }
    if ($nome -notlike 'treinos/*' -and $x -cnotmatch $linha) { return "linha recusada: $x" }
    $arq[$nome].Add($x)
  }
  if (-not $fim -or $ordem.Count -eq 0) { return 'incompleto' }
  foreach ($k in $ordem) {
    if ($k -like 'treinos/*' -and -not ($arq[$k].Count -gt 0 -and $arq[$k][0].StartsWith('<!-- kv3 '))) { return 'guia estranho' }
  }
  foreach ($k in $ordem) {
    $p = $pasta
    foreach ($q in $k.Split('/')) { $p = Join-Path $p $q }
    $dir = Split-Path -Parent $p
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    [IO.File]::WriteAllText($p, (($arq[$k] -join "`r`n") + "`r`n"), $utf8)
  }
  if ($t.Contains('echo "Teste do site')) { return 'ok teste' }
  $m = $ordem | Where-Object { $_ -like 'treinos/*' }
  if ($m) { return 'ok pacote ' + ($m -replace '.*/|\.txt$', '') }
  return 'ok posicao'
}

$ant = ''
while ($true) {
  $t = $null
  try { $t = Get-Clipboard -Raw } catch { }
  if ($t -and $t.Length -lt 4000000 -and $t.StartsWith('#ANALISADOR-CS2') -and $t -cne $ant) {
    $ant = $t
    $h = Get-Date -Format 'HH:mm:ss'
    try { $r = Recebe $t } catch { $r = 'erro ao gravar: ' + $_.Exception.Message }
    if ($r -ceq 'ok teste') { Write-Host "$h  Teste recebido. Esta tudo ligado." }
    elseif ($r -ceq 'ok posicao') { Write-Host "$h  Posicao recebida. No CS2, aperte F9." }
    elseif ($r.StartsWith('ok pacote')) { Write-Host "$h  Pacote recebido ($($r.Substring(10))). No CS2, aperte F10 e depois F9." }
    else { Write-Host "$h  Nao gravei nada: $r" }
  }
  Start-Sleep -Milliseconds 700
}
