[CmdletBinding()]
param(
    [string]$PackPath = (Join-Path $env:APPDATA 'zohar\data\x1\main.zpk'),
    [string]$OutputRoot = 'D:\Zohar-LocalExport-Reports',
    [ValidateRange(1, 6)]
    [int]$Jobs = 3
)
$ErrorActionPreference = 'Stop'

function Quote-ProcessArgument {
    param([string]$Value)
    $escaped = [regex]::Replace($Value, '(\\*)"', '$1$1\"')
    $escaped = [regex]::Replace($escaped, '(\\+)
function Show-FinishNotice {
    param([bool]$Success, [string]$Message)
    try {
        if ($Success) { [Console]::Beep(880, 350) } else { [Console]::Beep(330, 500) }
    } catch {}
    try {
        $shell = New-Object -ComObject WScript.Shell
        $icon = if ($Success) { 64 } else { 16 }
        [void]$shell.Popup($Message, 6, 'Project Zohar - auditoria de textos', $icon)
    } catch {}
}

$ZoharExe = Join-Path $PSScriptRoot 'app\zohar.exe'
$ZscriptExe = Join-Path $PSScriptRoot 'app\zscript.exe'
$SweepScript = Join-Path $PSScriptRoot 'tools\sweep\x1_battle_sweep.py'
$Python = Get-Command 'py.exe' -ErrorAction SilentlyContinue
if (-not $Python) {
    Show-FinishNotice -Success $false -Message 'Python Launcher (py.exe) nao foi encontrado. Instale Python 3 e execute novamente.'
    throw 'Python Launcher py.exe was not found.'
}
foreach ($required in @($ZoharExe, $ZscriptExe, $SweepScript, $PackPath)) {
    if (-not (Test-Path -LiteralPath $required -PathType Leaf)) {
        Show-FinishNotice -Success $false -Message "Arquivo necessario nao encontrado: $required"
        throw "Required file not found: $required"
    }
}
if (-not (Test-Path -LiteralPath $OutputRoot -PathType Container)) {
    New-Item -ItemType Directory -Path $OutputRoot -Force | Out-Null
}

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$OutputDirectory = Join-Path $OutputRoot "x1-battle-texts-$stamp"
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$PythonOutputPath = Join-Path $OutputDirectory "python-stdout.log"
$PythonErrorPath = Join-Path $OutputDirectory "python-stderr.log"
$PythonErrorPath = Join-Path $OutputDirectory "python-stderr.log"
Write-Host ''
Write-Host 'Auditoria de mensagens de batalha - Xenosaga Episode I'
Write-Host "Executavel: $ZoharExe"
Write-Host "Pack existente (somente leitura): $PackPath"
Write-Host "Saida: $OutputDirectory"
Write-Host "Log de erro Python: $PythonErrorPath"
Write-Host 'Modo: batalhas alcancaveis na campanha; sem capturas de imagem; sem GDB.'
Write-Host ''

$timer = [System.Diagnostics.Stopwatch]::StartNew()
$script:TotalBattles = 0
$script:CompletedBattles = 0
$arguments = @(
    '-3', $SweepScript,
    '--zohar', $ZoharExe,
    '--zscript', $ZscriptExe,
    '--pack', $PackPath,
    '--out', $OutputDirectory,
    '--story',
    '--policy', 'v3',
    '--level', 'story',
    '--jobs', "$Jobs",
    '--no-captures',
    '--no-gdb'
)
$pythonOutputLine = {
    param([string]$line)
    Write-Host $line
    if ($line -match '(\d+) battle definitions in the pack, (\d+) asked, (\d+) to run') {
        $script:TotalBattles = [int]$Matches[3]
        if ($script:TotalBattles -gt 0) {
            Write-Progress -Activity 'Auditoria das batalhas de Episode I' -Status "0 de $($script:TotalBattles) batalhas; iniciando" -PercentComplete 0
        }
    }
    if ($line -match '^\[(\d+)/(\d+)\]') {
        $script:CompletedBattles = [int]$Matches[1]
        $script:TotalBattles = [int]$Matches[2]
        $percent = if ($script:TotalBattles -gt 0) {
            [math]::Min(100, [math]::Round(100 * $script:CompletedBattles / $script:TotalBattles))
        } else { 100 }
        $etaText = 'calculando ETA'
        if ($script:CompletedBattles -gt 0 -and $script:TotalBattles -gt $script:CompletedBattles) {
            $remaining = ($timer.Elapsed.TotalSeconds / $script:CompletedBattles) * ($script:TotalBattles - $script:CompletedBattles)
            $etaText = 'ETA ' + ([TimeSpan]::FromSeconds($remaining).ToString('hh\:mm\:ss'))
        } elseif ($script:TotalBattles -gt 0) {
            $etaText = 'quase concluido'
        }
        Write-Progress -Activity 'Auditoria das batalhas de Episode I' -Status "$($script:CompletedBattles)/$($script:TotalBattles) - $etaText" -PercentComplete $percent
    }
}

$quotedArguments = @()
foreach ($argument in $arguments) {
    $quotedArguments += (Quote-ProcessArgument -Value $argument)
}
$pythonArgumentLine = [string]::Join(' ', $quotedArguments)
$pythonProcess = Start-Process -FilePath $Python.Path -ArgumentList $pythonArgumentLine `
    -RedirectStandardOutput $PythonOutputPath -RedirectStandardError $PythonErrorPath -NoNewWindow -PassThru
$stdoutStream = $null
$stdoutReader = $null
try {
    while (-not (Test-Path -LiteralPath $PythonOutputPath -PathType Leaf)) {
        $pythonProcess.Refresh()
        if ($pythonProcess.HasExited) { break }
        Start-Sleep -Milliseconds 100
    }
    if (Test-Path -LiteralPath $PythonOutputPath -PathType Leaf) {
        $stdoutStream = [System.IO.File]::Open($PythonOutputPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
        $stdoutReader = New-Object System.IO.StreamReader($stdoutStream, [System.Text.Encoding]::Default, $true)
        while ($true) {
            while ($null -ne ($line = $stdoutReader.ReadLine())) {
                & $pythonOutputLine $line
            }
            $pythonProcess.Refresh()
            if ($pythonProcess.HasExited) { break }
            Start-Sleep -Milliseconds 250
        }
        while ($null -ne ($line = $stdoutReader.ReadLine())) {
            & $pythonOutputLine $line
        }
    }
    $pythonProcess.WaitForExit()
    $PythonExitCode = $pythonProcess.ExitCode
}
finally {
    if ($null -ne $stdoutReader) { $stdoutReader.Dispose() }
    elseif ($null -ne $stdoutStream) { $stdoutStream.Dispose() }
}
$timer.Stop()
if (Test-Path -LiteralPath $PythonErrorPath -PathType Leaf) {
    $PythonErrorLines = @(Get-Content -LiteralPath $PythonErrorPath)
    if ($PythonErrorLines.Count -gt 0) {
        Write-Host ''
        Write-Host 'Saida de erro do Python:'
        foreach ($errorLine in $PythonErrorLines) {
            Write-Host $errorLine
        }
    }
}
Write-Progress -Activity 'Auditoria das batalhas de Episode I' -Completed

$TextCsv = Join-Path $OutputDirectory 'battle-texts.csv'
$SummaryCsv = Join-Path $OutputDirectory 'battle-texts-summary.csv'
$SummaryTxt = Join-Path $OutputDirectory 'summary.txt'
if ($PythonExitCode -ne 0 -or -not (Test-Path -LiteralPath $SummaryCsv -PathType Leaf)) {
    $message = "A auditoria terminou com erro (codigo $PythonExitCode). Consulte a pasta $OutputDirectory"
    Show-FinishNotice -Success $false -Message $message
    throw $message
}
$summaryRows = @(Import-Csv -LiteralPath $SummaryCsv)
$battleRows = @($summaryRows | Where-Object { $_.unique_text_count -ne '' })
$totalUniqueTexts = 0
foreach ($item in $battleRows) {
    $value = 0
    if ([int]::TryParse($item.unique_text_count, [ref]$value)) {
        $totalUniqueTexts += $value
    }
}
$truncated = @($summaryRows | Where-Object { [int]$_.texts_truncated -gt 0 }).Count
$dropped = @($summaryRows | Where-Object { [int]$_.text_events_dropped -gt 0 }).Count

Write-Host ''
Write-Host "Batalhas listadas no relatorio: $($summaryRows.Count)"
Write-Host "Batalhas com relatorio de runtime: $($battleRows.Count)"
Write-Host "Mensagens unicas registradas: $totalUniqueTexts"
Write-Host "Batalhas com previas truncadas: $truncated"
Write-Host "Batalhas com eventos de mensagem nao registrados: $dropped"
Write-Host "Tempo: $($timer.Elapsed.ToString('hh\:mm\:ss'))"
Write-Host "CSV de mensagens: $TextCsv"
Write-Host "Resumo CSV: $SummaryCsv"
if (Test-Path -LiteralPath $SummaryTxt -PathType Leaf) {
    Write-Host "Resumo geral: $SummaryTxt"
}
Write-Host ''
Write-Host 'Os arquivos CSV contem mensagens do jogo e ficam somente nesta pasta local.'
Show-FinishNotice -Success $true -Message "Auditoria concluida. Mensagens: $totalUniqueTexts. Resultado: $OutputDirectory"
, '$1$1')
    return '"' + $escaped + '"'
}

function Show-FinishNotice {
    param([bool]$Success, [string]$Message)
    try {
        if ($Success) { [Console]::Beep(880, 350) } else { [Console]::Beep(330, 500) }
    } catch {}
    try {
        $shell = New-Object -ComObject WScript.Shell
        $icon = if ($Success) { 64 } else { 16 }
        [void]$shell.Popup($Message, 6, 'Project Zohar - auditoria de textos', $icon)
    } catch {}
}

$ZoharExe = Join-Path $PSScriptRoot 'app\zohar.exe'
$ZscriptExe = Join-Path $PSScriptRoot 'app\zscript.exe'
$SweepScript = Join-Path $PSScriptRoot 'tools\sweep\x1_battle_sweep.py'
$Python = Get-Command 'py.exe' -ErrorAction SilentlyContinue
if (-not $Python) {
    Show-FinishNotice -Success $false -Message 'Python Launcher (py.exe) nao foi encontrado. Instale Python 3 e execute novamente.'
    throw 'Python Launcher py.exe was not found.'
}
foreach ($required in @($ZoharExe, $ZscriptExe, $SweepScript, $PackPath)) {
    if (-not (Test-Path -LiteralPath $required -PathType Leaf)) {
        Show-FinishNotice -Success $false -Message "Arquivo necessario nao encontrado: $required"
        throw "Required file not found: $required"
    }
}
if (-not (Test-Path -LiteralPath $OutputRoot -PathType Container)) {
    New-Item -ItemType Directory -Path $OutputRoot -Force | Out-Null
}

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$OutputDirectory = Join-Path $OutputRoot "x1-battle-texts-$stamp"
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$PythonOutputPath = Join-Path $OutputDirectory "python-stdout.log"
$PythonErrorPath = Join-Path $OutputDirectory "python-stderr.log"
$PythonErrorPath = Join-Path $OutputDirectory "python-stderr.log"
Write-Host ''
Write-Host 'Auditoria de mensagens de batalha - Xenosaga Episode I'
Write-Host "Executavel: $ZoharExe"
Write-Host "Pack existente (somente leitura): $PackPath"
Write-Host "Saida: $OutputDirectory"
Write-Host "Log de erro Python: $PythonErrorPath"
Write-Host 'Modo: batalhas alcancaveis na campanha; sem capturas de imagem; sem GDB.'
Write-Host ''

$timer = [System.Diagnostics.Stopwatch]::StartNew()
$script:TotalBattles = 0
$script:CompletedBattles = 0
$arguments = @(
    '-3', $SweepScript,
    '--zohar', $ZoharExe,
    '--zscript', $ZscriptExe,
    '--pack', $PackPath,
    '--out', $OutputDirectory,
    '--story',
    '--policy', 'v3',
    '--level', 'story',
    '--jobs', "$Jobs",
    '--no-captures',
    '--no-gdb'
)
$pythonOutputLine = {
    param([string]$line)
    Write-Host $line
    if ($line -match '(\d+) battle definitions in the pack, (\d+) asked, (\d+) to run') {
        $script:TotalBattles = [int]$Matches[3]
        if ($script:TotalBattles -gt 0) {
            Write-Progress -Activity 'Auditoria das batalhas de Episode I' -Status "0 de $($script:TotalBattles) batalhas; iniciando" -PercentComplete 0
        }
    }
    if ($line -match '^\[(\d+)/(\d+)\]') {
        $script:CompletedBattles = [int]$Matches[1]
        $script:TotalBattles = [int]$Matches[2]
        $percent = if ($script:TotalBattles -gt 0) {
            [math]::Min(100, [math]::Round(100 * $script:CompletedBattles / $script:TotalBattles))
        } else { 100 }
        $etaText = 'calculando ETA'
        if ($script:CompletedBattles -gt 0 -and $script:TotalBattles -gt $script:CompletedBattles) {
            $remaining = ($timer.Elapsed.TotalSeconds / $script:CompletedBattles) * ($script:TotalBattles - $script:CompletedBattles)
            $etaText = 'ETA ' + ([TimeSpan]::FromSeconds($remaining).ToString('hh\:mm\:ss'))
        } elseif ($script:TotalBattles -gt 0) {
            $etaText = 'quase concluido'
        }
        Write-Progress -Activity 'Auditoria das batalhas de Episode I' -Status "$($script:CompletedBattles)/$($script:TotalBattles) - $etaText" -PercentComplete $percent
    }
}

$quotedArguments = @()
foreach ($argument in $arguments) {
    $quotedArguments += (Quote-ProcessArgument -Value $argument)
}
$pythonArgumentLine = [string]::Join(' ', $quotedArguments)
$pythonProcess = Start-Process -FilePath $Python.Path -ArgumentList $pythonArgumentLine `
    -RedirectStandardOutput $PythonOutputPath -RedirectStandardError $PythonErrorPath -NoNewWindow -PassThru
$stdoutStream = $null
$stdoutReader = $null
try {
    while (-not (Test-Path -LiteralPath $PythonOutputPath -PathType Leaf)) {
        $pythonProcess.Refresh()
        if ($pythonProcess.HasExited) { break }
        Start-Sleep -Milliseconds 100
    }
    if (Test-Path -LiteralPath $PythonOutputPath -PathType Leaf) {
        $stdoutStream = [System.IO.File]::Open($PythonOutputPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
        $stdoutReader = New-Object System.IO.StreamReader($stdoutStream, [System.Text.Encoding]::Default, $true)
        while ($true) {
            while ($null -ne ($line = $stdoutReader.ReadLine())) {
                & $pythonOutputLine $line
            }
            $pythonProcess.Refresh()
            if ($pythonProcess.HasExited) { break }
            Start-Sleep -Milliseconds 250
        }
        while ($null -ne ($line = $stdoutReader.ReadLine())) {
            & $pythonOutputLine $line
        }
    }
    $pythonProcess.WaitForExit()
    $PythonExitCode = $pythonProcess.ExitCode
}
finally {
    if ($null -ne $stdoutReader) { $stdoutReader.Dispose() }
    elseif ($null -ne $stdoutStream) { $stdoutStream.Dispose() }
}
$timer.Stop()
if (Test-Path -LiteralPath $PythonErrorPath -PathType Leaf) {
    $PythonErrorLines = @(Get-Content -LiteralPath $PythonErrorPath)
    if ($PythonErrorLines.Count -gt 0) {
        Write-Host ''
        Write-Host 'Saida de erro do Python:'
        foreach ($errorLine in $PythonErrorLines) {
            Write-Host $errorLine
        }
    }
}
Write-Progress -Activity 'Auditoria das batalhas de Episode I' -Completed

$TextCsv = Join-Path $OutputDirectory 'battle-texts.csv'
$SummaryCsv = Join-Path $OutputDirectory 'battle-texts-summary.csv'
$SummaryTxt = Join-Path $OutputDirectory 'summary.txt'
if ($PythonExitCode -ne 0 -or -not (Test-Path -LiteralPath $SummaryCsv -PathType Leaf)) {
    $message = "A auditoria terminou com erro (codigo $PythonExitCode). Consulte a pasta $OutputDirectory"
    Show-FinishNotice -Success $false -Message $message
    throw $message
}
$summaryRows = @(Import-Csv -LiteralPath $SummaryCsv)
$battleRows = @($summaryRows | Where-Object { $_.unique_text_count -ne '' })
$totalUniqueTexts = 0
foreach ($item in $battleRows) {
    $value = 0
    if ([int]::TryParse($item.unique_text_count, [ref]$value)) {
        $totalUniqueTexts += $value
    }
}
$truncated = @($summaryRows | Where-Object { [int]$_.texts_truncated -gt 0 }).Count
$dropped = @($summaryRows | Where-Object { [int]$_.text_events_dropped -gt 0 }).Count

Write-Host ''
Write-Host "Batalhas listadas no relatorio: $($summaryRows.Count)"
Write-Host "Batalhas com relatorio de runtime: $($battleRows.Count)"
Write-Host "Mensagens unicas registradas: $totalUniqueTexts"
Write-Host "Batalhas com previas truncadas: $truncated"
Write-Host "Batalhas com eventos de mensagem nao registrados: $dropped"
Write-Host "Tempo: $($timer.Elapsed.ToString('hh\:mm\:ss'))"
Write-Host "CSV de mensagens: $TextCsv"
Write-Host "Resumo CSV: $SummaryCsv"
if (Test-Path -LiteralPath $SummaryTxt -PathType Leaf) {
    Write-Host "Resumo geral: $SummaryTxt"
}
Write-Host ''
Write-Host 'Os arquivos CSV contem mensagens do jogo e ficam somente nesta pasta local.'
Show-FinishNotice -Success $true -Message "Auditoria concluida. Mensagens: $totalUniqueTexts. Resultado: $OutputDirectory"
