[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$IsoPath,

    [Parameter(Mandatory = $true)]
    [string]$ExtractorRoot,

    [Parameter(Mandatory = $true)]
    [string]$BuildRoot,

    [Parameter(Mandatory = $true)]
    [string]$MainPack,

    [Parameter(Mandatory = $true)]
    [string]$Profile,

    [Parameter(Mandatory = $true)]
    [string]$WorkRoot,

    [Parameter(Mandatory = $true)]
    [string]$RepositoryRoot
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:AuditOutcome = 'CANCELLED'
$script:AuditStopwatch = [System.Diagnostics.Stopwatch]::StartNew()

# Seven native phases are the maximum path through this audit. The extractor and
# zmod do not expose byte-level progress, so the bar advances only after a real
# phase exits; it never invents in-phase percentages or an ETA.
$script:AuditProgressTotalSteps = 7
$script:AuditProgressStartedSteps = 0
$script:AuditProgressCompletedSteps = 0

function Get-AuditProgressPercent {
    $completed = [Math]::Min($script:AuditProgressCompletedSteps, $script:AuditProgressTotalSteps)
    return [int][Math]::Floor(($completed * 100.0) / $script:AuditProgressTotalSteps)
}

function Write-AuditProgress {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ActivityLabel,
        [Parameter(Mandatory = $true)]
        [string]$PhaseStatus
    )

    $percent = Get-AuditProgressPercent
    $completed = [Math]::Min($script:AuditProgressCompletedSteps, $script:AuditProgressTotalSteps)
    $status = "{0}% concluído | progresso por etapas ({1}/{2}) | {3} | sem percentual interno/ETA da ferramenta" -f $percent, $completed, $script:AuditProgressTotalSteps, $PhaseStatus
    Write-Progress -Id 1 -Activity 'Project Zohar — auditoria OV02' -CurrentOperation $ActivityLabel -PercentComplete $percent -Status $status
}

function Complete-AuditProgress {
    $completed = [Math]::Min($script:AuditProgressCompletedSteps, $script:AuditProgressTotalSteps)
    $notNeeded = $script:AuditProgressTotalSteps - $completed
    if ($notNeeded -gt 0) {
        $status = "100% | auditoria concluída; $notNeeded etapa(s) condicional(is) não eram necessárias neste caminho"
    } else {
        $status = '100% | todas as etapas necessárias foram concluídas'
    }

    Write-Progress -Id 1 -Activity 'Project Zohar — auditoria OV02' -CurrentOperation 'Auditoria concluída' -PercentComplete 100 -Status $status
}

function Assert-File([string]$Path, [string]$Label) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "$Label not found: $Path"
    }
}

function Test-SourceFlag($Value) {
    $valueText = [string]$Value
    return (-not [string]::IsNullOrWhiteSpace($valueText)) -and
        ($valueText -notin @('0', 'false', 'False', 'FALSE'))
}


function ConvertTo-NativeArgument {
    param([AllowEmptyString()][string]$Argument)

    $builder = New-Object System.Text.StringBuilder
    $backslash = [string][char]92
    $quote = [string][char]34
    [void]$builder.Append($quote)
    $backslashCount = 0

    foreach ($character in $Argument.ToCharArray()) {
        if ([int]$character -eq 92) {
            $backslashCount++
            continue
        }

        if ([int]$character -eq 34) {
            [void]$builder.Append(($backslash * (2 * $backslashCount + 1)))
            [void]$builder.Append($quote)
            $backslashCount = 0
            continue
        }

        if ($backslashCount -gt 0) {
            [void]$builder.Append(($backslash * $backslashCount))
            $backslashCount = 0
        }
        [void]$builder.Append($character)
    }

    if ($backslashCount -gt 0) {
        [void]$builder.Append(($backslash * (2 * $backslashCount)))
    }
    [void]$builder.Append($quote)
    return $builder.ToString()
}

function Invoke-NativeProcess {
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,
        [AllowEmptyCollection()]
        [string[]]$ArgumentList = @(),
        [string]$WorkingDirectory,
        [Parameter(Mandatory = $true)]
        [string]$ActivityLabel
    )

    $quotedArguments = @(
        foreach ($argument in $ArgumentList) {
            ConvertTo-NativeArgument -Argument ([string]$argument)
        }
    )

    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $FilePath
    if (-not [string]::IsNullOrWhiteSpace($WorkingDirectory)) {
        $startInfo.WorkingDirectory = $WorkingDirectory
    }
    $startInfo.Arguments = [string]::Join(' ', [string[]]$quotedArguments)
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true

    $process = New-Object System.Diagnostics.Process
    try {
        if ($script:AuditProgressStartedSteps -ge $script:AuditProgressTotalSteps) {
            throw "O runner ultrapassou o limite documentado de $($script:AuditProgressTotalSteps) fases nativas."
        }

        $process.StartInfo = $startInfo
        if (-not $process.Start()) {
            throw "Não foi possível iniciar o processo nativo: $FilePath"
        }

        $script:AuditProgressStartedSteps++
        $currentStepNumber = $script:AuditProgressStartedSteps

        # Read both streams asynchronously so native stderr never becomes a
        # PowerShell NativeCommandError under ErrorActionPreference Stop.
        $stdoutTask = $process.StandardOutput.ReadToEndAsync()
        $stderrTask = $process.StandardError.ReadToEndAsync()
        $stepStopwatch = [System.Diagnostics.Stopwatch]::StartNew()

        while (-not $process.WaitForExit(1000)) {
            Write-AuditProgress -ActivityLabel $ActivityLabel -PhaseStatus ("Etapa {0}/{1} em andamento; aguardando conclusão real" -f $currentStepNumber, $script:AuditProgressTotalSteps)
        }

        $process.WaitForExit()
        $stepStopwatch.Stop()
        $script:AuditProgressCompletedSteps = $currentStepNumber
        Write-AuditProgress -ActivityLabel $ActivityLabel -PhaseStatus ("Etapa {0}/{1} concluída após {2}" -f $currentStepNumber, $script:AuditProgressTotalSteps, $stepStopwatch.Elapsed.ToString('hh\:mm\:ss'))

        return [pscustomobject]@{
            ExitCode = $process.ExitCode
            StandardOutput = $stdoutTask.GetAwaiter().GetResult()
            StandardError = $stderrTask.GetAwaiter().GetResult()
        }
    } finally {
        $process.Dispose()
    }
}


function Send-AuditCompletionAlert {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet('SUCCESS', 'FAILED', 'CANCELLED')]
        [string]$Outcome
    )

    $elapsed = $script:AuditStopwatch.Elapsed.ToString('hh\:mm\:ss')
    switch ($Outcome) {
        'SUCCESS' {
            $title = 'Project Zohar — auditoria concluída'
            $message = "OV02 terminou sem erro. Tempo total: $elapsed."
            $soundKind = 'Asterisk'
            $toastIcon = 'Info'
        }
        'FAILED' {
            $title = 'Project Zohar — auditoria falhou'
            $message = "OV02 encontrou um erro. Tempo até a falha: $elapsed."
            $soundKind = 'Hand'
            $toastIcon = 'Error'
        }
        default {
            $title = 'Project Zohar — auditoria interrompida'
            $message = "OV02 foi interrompida. Tempo decorrido: $elapsed."
            $soundKind = 'Exclamation'
            $toastIcon = 'Warning'
        }
    }

    try {
        switch ($Outcome) {
            'SUCCESS' { [System.Media.SystemSounds]::Asterisk.Play() }
            'FAILED' { [System.Media.SystemSounds]::Hand.Play() }
            default { [System.Media.SystemSounds]::Exclamation.Play() }
        }
    } catch {
        try {
            if ($Outcome -eq 'SUCCESS') {
                [Console]::Beep(880, 180)
                [Console]::Beep(1175, 260)
            } elseif ($Outcome -eq 'FAILED') {
                [Console]::Beep(440, 450)
                [Console]::Beep(330, 600)
            } else {
                [Console]::Beep(660, 180)
            }
        } catch {
            Write-Warning 'O Windows não permitiu reproduzir o alerta sonoro.'
        }
    }

    $notificationShown = $false
    try {
        Add-Type -AssemblyName System.Runtime.WindowsRuntime -ErrorAction Stop
        $null = [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
        $null = [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime]

        $safeTitle = [System.Security.SecurityElement]::Escape($title)
        $safeMessage = [System.Security.SecurityElement]::Escape($message)
        $toastXml = "<toast><visual><binding template='ToastGeneric'><text>$safeTitle</text><text>$safeMessage</text></binding></visual></toast>"
        $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
        $xml.LoadXml($toastXml)
        $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
        $notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Microsoft.Windows.PowerShell')
        $notifier.Show($toast)
        $notificationShown = $true
    } catch {
        # Fall through to the built-in notification-area balloon.
    }

    if (-not $notificationShown) {
        $notifyIcon = $null
        try {
            Add-Type -AssemblyName System.Windows.Forms -ErrorAction Stop
            Add-Type -AssemblyName System.Drawing -ErrorAction Stop

            $notifyIcon = New-Object System.Windows.Forms.NotifyIcon
            $notifyIcon.Icon = [System.Drawing.SystemIcons]::Application
            $notifyIcon.Visible = $true
            $notifyIcon.BalloonTipTitle = $title
            $notifyIcon.BalloonTipText = $message
            switch ($toastIcon) {
                'Error' { $notifyIcon.BalloonTipIcon = [System.Windows.Forms.ToolTipIcon]::Error }
                'Warning' { $notifyIcon.BalloonTipIcon = [System.Windows.Forms.ToolTipIcon]::Warning }
                default { $notifyIcon.BalloonTipIcon = [System.Windows.Forms.ToolTipIcon]::Info }
            }
            $notifyIcon.ShowBalloonTip(6000)
            Start-Sleep -Seconds 5
            $notificationShown = $true
        } catch {
            Write-Warning ("Não foi possível exibir a notificação do Windows: {0}" -f $_.Exception.Message)
        } finally {
            if ($null -ne $notifyIcon) {
                $notifyIcon.Visible = $false
                $notifyIcon.Dispose()
            }
        }
    }

    if (-not $notificationShown) {
        Write-Warning 'Nenhum método de notificação do Windows ficou disponível; o alerta sonoro foi tentado separadamente.'
    }
}

function Save-ProcessLog {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Result,
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    $fullLogPath = [IO.Path]::GetFullPath($Path)
    $parentDirectory = [IO.Path]::GetDirectoryName($fullLogPath)
    if ([string]::IsNullOrWhiteSpace($parentDirectory)) {
        throw "Não foi possível determinar a pasta-pai do log: $Path"
    }
    [void][IO.Directory]::CreateDirectory($parentDirectory)
    $content = @(
        "EXIT_CODE: $($Result.ExitCode)"
        '--- STDOUT ---'
        [string]$Result.StandardOutput
        '--- STDERR ---'
        [string]$Result.StandardError
    ) -join [Environment]::NewLine
    [IO.File]::WriteAllText($fullLogPath, $content, [Text.UTF8Encoding]::new($false))
}

try {
Write-AuditProgress -ActivityLabel 'Validando caminhos e preparando a auditoria' -PhaseStatus 'preparação inicial'
if (-not (Test-Path -LiteralPath $RepositoryRoot -PathType Container)) {
    throw "Repository checkout not found: $RepositoryRoot"
}
Assert-File (Join-Path $RepositoryRoot 'games\x1\text\ov02.en.txt') 'OV02 source text table'
$ov02SourcePaths = @(
    (Join-Path $RepositoryRoot 'games\x1\src\ov02\task_umn_top_win.c'),
    (Join-Path $RepositoryRoot 'games\x1\src\ov02\title_hdd_install.c'),
    (Join-Path $RepositoryRoot 'games\x1\src\ov02\tsk_umn_mail_pas.c'),
    (Join-Path $RepositoryRoot 'games\x1\src\ov02\tsk_umn_plugin_pas.c'),
    (Join-Path $RepositoryRoot 'games\x1\src\ov02\tsk_umn_simulation_pas.c'),
    (Join-Path $RepositoryRoot 'games\x1\src\ov02\tya_uml.c'),
    (Join-Path $RepositoryRoot 'games\x1\src\ov02\umn_guno_data_base_get.c')
)
foreach ($sourcePath in $ov02SourcePaths) {
    Assert-File $sourcePath 'OV02 registered source'
}
Assert-File $IsoPath 'Source ISO'
Assert-File (Join-Path $ExtractorRoot 'txfam_ovl.py') 'txfam_ovl.py'
Assert-File (Join-Path $ExtractorRoot 'txcodec.py') 'txcodec.py'
Assert-File (Join-Path $ExtractorRoot 'ovltext.py') 'ovltext.py'
Assert-File (Join-Path $ExtractorRoot 'iso9660.py') 'iso9660.py'
Assert-File (Join-Path $ExtractorRoot 'chains.py') 'chains.py'
Assert-File (Join-Path $ExtractorRoot 'toc.py') 'toc.py'
Assert-File (Join-Path $ExtractorRoot 'arx.py') 'arx.py'
Assert-File (Join-Path $BuildRoot 'zmod.exe') 'zmod.exe'
Assert-File (Join-Path $BuildRoot 'x1.project.zpk') 'x1.project.zpk'
Assert-File $MainPack 'Converted main.zpk'
Assert-File (Join-Path (Split-Path -Parent $MainPack) 'render.zpk') 'Converted render.zpk'

if (-not (Test-Path -LiteralPath $Profile -PathType Container)) {
    throw "Isolated runtime profile not found: $Profile"
}
if (Test-Path -LiteralPath $WorkRoot) {
    throw "WorkRoot already exists; choose a new empty path: $WorkRoot"
}

New-Item -ItemType Directory -Path $WorkRoot -Force | Out-Null
$logs = Join-Path $WorkRoot 'logs'
$baseTree = Join-Path $WorkRoot 'base-tree'
$editedTree = Join-Path $WorkRoot 'edited-tree'
$modRoot = Join-Path $WorkRoot 'ov02-ui-mod'
$zmodProfile = Join-Path $WorkRoot 'zmod-profile'
New-Item -ItemType Directory -Path $logs -Force | Out-Null
New-Item -ItemType Directory -Path $zmodProfile -Force | Out-Null

$python = Get-Command python -ErrorAction Stop
$pythonVersion = Invoke-NativeProcess -FilePath $python.Source -ActivityLabel 'Verificando versão do Python' -ArgumentList @(
    '-c', "import sys; print(sys.version); raise SystemExit(0 if sys.version_info >= (3,9) else 1)"
)
Save-ProcessLog -Result $pythonVersion -Path (Join-Path $logs 'python-version.log')
if ($pythonVersion.ExitCode -ne 0) {
    throw 'Python 3.9 or newer is required.'
}
Write-Host ([string]$pythonVersion.StandardOutput).Trim()

$bridgeScript = Join-Path $PSScriptRoot 'x1_ovl_table_bridge.py'
$adapterScript = Join-Path $PSScriptRoot 'x1_text_import_adapter.py'
Assert-File $bridgeScript 'x1_ovl_table_bridge.py'
Assert-File $adapterScript 'x1_text_import_adapter.py'

$rowsJson = Join-Path $logs 'ov02-source-rows.json'
$bridgeJson = Join-Path $logs 'ov02-bridge-report.json'
$adapterJson = Join-Path $logs 'ov02-adapter-report.json'
$dumpScript = Join-Path $ExtractorRoot 'txfam_ovl.py'
$txcodec = Join-Path $ExtractorRoot 'txcodec.py'
$zmod = Join-Path $BuildRoot 'zmod.exe'
$projectPack = Join-Path $BuildRoot 'x1.project.zpk'

Write-Host 'Reading executable text rows from the ISO (read-only)...'
$dumpResult = Invoke-NativeProcess -FilePath $python.Source -ActivityLabel 'Lendo overlays/textos da ISO em modo somente leitura' -ArgumentList @(
    $dumpScript, 'dump', '--iso', $IsoPath, '--out', $rowsJson
)
Save-ProcessLog -Result $dumpResult -Path (Join-Path $logs 'txfam-ovl-dump.log')
if ($dumpResult.ExitCode -ne 0) {
    throw ("txfam_ovl.py dump failed with exit code {0}. See local log: {1}" -f $dumpResult.ExitCode, (Join-Path $logs 'txfam-ovl-dump.log'))
}
Assert-File $rowsJson 'Local executable text dump'

Write-Host 'Correlating OV02 rows with explicit source-code registrations...'
$bridgeArgs = @(
    $bridgeScript, '--rows-json', $rowsJson, '--out', $bridgeJson, '--family', 'ov02',
    '--ov02-text-table', (Join-Path $RepositoryRoot 'games\x1\text\ov02.en.txt')
)
foreach ($sourcePath in $ov02SourcePaths) {
    $bridgeArgs += @('--source-ov02-c', $sourcePath)
}
$bridgeResult = Invoke-NativeProcess -FilePath $python.Source -ActivityLabel 'Correlacionando linhas com registros explícitos do código' -ArgumentList $bridgeArgs
Save-ProcessLog -Result $bridgeResult -Path (Join-Path $logs 'ov02-bridge.log')
if ($bridgeResult.ExitCode -ne 0) {
    throw ("OV02 source mapping failed with exit code {0}. See local log: {1}" -f $bridgeResult.ExitCode, (Join-Path $logs 'ov02-bridge.log'))
}
Assert-File $bridgeJson 'OV02 bridge report'

$bridge = Get-Content -LiteralPath $bridgeJson -Raw -Encoding UTF8 | ConvertFrom-Json
$counts = $bridge.counts
$allRows = @($bridge.mappings) + @($bridge.unmapped)
$hiddenCount = @($allRows | Where-Object { Test-SourceFlag $_.hide }).Count
$lockedCount = @($allRows | Where-Object { Test-SourceFlag $_.lock }).Count
Write-Host ("OV02_SOURCE_ROWS: {0}" -f $counts.input_rows)
Write-Host ("OV02_MATCHED_ROWS: {0}" -f $counts.matched_rows)
Write-Host ("OV02_MAPPED_ROWS: {0}" -f $counts.mapped)
Write-Host ("OV02_POINTER_ARRAY_ROWS: {0}" -f $counts.pointer_array_rows)
Write-Host ("OV02_DIRECT_FUNCTION_ROWS: {0}" -f $counts.direct_function_rows)
Write-Host ("OV02_ARRAY_CELL_ROWS: {0}" -f $counts.array_cell_rows)
Write-Host ("OV02_UNMAPPED_OR_AMBIGUOUS: {0}" -f $counts.unmapped_or_ambiguous)
Write-Host ("OV02_HIDDEN_ROWS: {0}" -f $hiddenCount)
Write-Host ("OV02_LOCKED_ROWS: {0}" -f $lockedCount)
Write-Host ("OV02_KEY_CONFLICTS: {0}" -f $counts.key_conflicts)

$unmappedOwners = @(
    $bridge.unmapped |
        ForEach-Object { [string]$_.canonical_owner_table } |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) } |
        Group-Object |
        Sort-Object Count -Descending |
        Select-Object -First 20 |
        ForEach-Object { '{0}={1}' -f $_.Name, $_.Count }
)
if ($unmappedOwners.Count -gt 0) {
    Write-Host ("OV02_UNMAPPED_OWNERS: {0}" -f ($unmappedOwners -join '; '))
}

if ([int]$counts.key_conflicts -ne 0) {
    throw 'OV02_KEY_CONFLICTS is nonzero. No import tree or mod was created.'
}
if ([int]$counts.mapped -eq 0) {
    Write-Host 'NO_OV02_SOURCE_ROWS_MAPPED: no mod was created.'
    Write-Host ("LOCAL_REPORTS: {0}" -f $logs)
    $script:AuditOutcome = 'SUCCESS'
    return
}

Write-Host 'Extracting the original text tables from the isolated converted pack...'
$extractArgs = @(
    'extract', '--game', 'x1', '--data-dir', $zmodProfile, '--pack', $MainPack,
    '--project-pack', $projectPack, $baseTree, 'text/**'
)
$extractResult = Invoke-NativeProcess -FilePath $zmod -WorkingDirectory $BuildRoot -ActivityLabel 'Extraindo as tabelas-base do main.zpk no perfil isolado' -ArgumentList $extractArgs
Save-ProcessLog -Result $extractResult -Path (Join-Path $logs 'zmod-extract.log')
if ($extractResult.ExitCode -ne 0) {
    throw ("zmod extract failed with exit code {0}. See local log: {1}" -f $extractResult.ExitCode, (Join-Path $logs 'zmod-extract.log'))
}

$baseCsv = Join-Path $baseTree 'text\title-and-terminal.csv'
$editedCsv = Join-Path $editedTree 'text\title-and-terminal.csv'
Assert-File $baseCsv 'Extracted title-and-terminal.csv'

Write-Host 'Applying only source rows that pass font/byte validation; hidden rows stay excluded...'
$adapterArgs = @(
    $adapterScript,
    '--report', $bridgeJson,
    '--family', 'ov02',
    '--base-csv', $baseCsv,
    '--out-csv', $editedCsv,
    '--txcodec', $txcodec,
    '--report-out', $adapterJson
)
$adapterResult = Invoke-NativeProcess -FilePath $python.Source -ActivityLabel 'Validando e codificando somente textos elegíveis' -ArgumentList $adapterArgs
Save-ProcessLog -Result $adapterResult -Path (Join-Path $logs 'ov02-adapter.log')
$adapterExit = $adapterResult.ExitCode
if ($adapterExit -gt 1 -or $adapterExit -lt 0) {
    throw ("Text import adapter failed with exit code {0}. See local log: {1}" -f $adapterExit, (Join-Path $logs 'ov02-adapter.log'))
}
Assert-File $adapterJson 'OV02 adapter report'

$adapter = Get-Content -LiteralPath $adapterJson -Raw -Encoding UTF8 | ConvertFrom-Json
$unexpectedRefusals = @(
    $adapter.refused | Where-Object {
        ([string]$_.reason) -notmatch '(?i)^source row is (locked|hidden) \('
    }
)
Write-Host ("OV02_ADAPTER_ENCODED_ROWS: {0}" -f $adapter.encoded_rows)
Write-Host ("OV02_ADAPTER_REFUSED_ROWS: {0}" -f $adapter.refused_rows)
Write-Host ("OV02_ADAPTER_HIDDEN_ROWS_SEEN: {0}" -f $adapter.hidden_rows_seen)
Write-Host ("OV02_ADAPTER_LOCKED_ROWS_REFUSED: {0}" -f $adapter.locked_rows_refused)
Write-Host ("OV02_ADAPTER_WARNING_ROWS: {0}" -f $adapter.warning_rows)
Write-Host ("OV02_ADAPTER_UNEXPECTED_REFUSALS: {0}" -f $unexpectedRefusals.Count)

if ($unexpectedRefusals.Count -gt 0 -or [int]$adapter.warning_rows -gt 0) {
    Write-Host 'IMPORT_REVIEW_REQUIRED: no mod was created because at least one row needs manual review.'
    Write-Host ("LOCAL_REPORTS: {0}" -f $logs)
    $script:AuditOutcome = 'SUCCESS'
    return
}
if ([int]$adapter.encoded_rows -eq 0) {
    Write-Host 'NO_OV02_ROWS_ENCODED: no text was eligible for import; no mod was created.'
    Write-Host ("LOCAL_REPORTS: {0}" -f $logs)
    $script:AuditOutcome = 'SUCCESS'
    return
}
Assert-File $editedCsv 'Edited title-and-terminal.csv'

Write-Host 'Creating a local mod folder from the edited text table...'
$diffArgs = @(
    'diff', '--game', 'x1', '--data-dir', $zmodProfile, '--pack', $MainPack,
    '--project-pack', $projectPack, $editedTree, $modRoot,
    '--id', 'x1-ptbr-ov02-interface', '--name', 'Xenosaga I PT-BR - UMN interface'
)
$diffResult = Invoke-NativeProcess -FilePath $zmod -WorkingDirectory $BuildRoot -ActivityLabel 'Criando a pasta de mod local a partir das diferenças' -ArgumentList $diffArgs
Save-ProcessLog -Result $diffResult -Path (Join-Path $logs 'zmod-diff.log')
if ($diffResult.ExitCode -ne 0) {
    throw ("zmod diff failed with exit code {0}. See local log: {1}" -f $diffResult.ExitCode, (Join-Path $logs 'zmod-diff.log'))
}

$payloadFiles = @(
    Get-ChildItem -LiteralPath $modRoot -Recurse -File |
        Where-Object { $_.Name -ne 'mod.toml' }
)
Write-Host ("OV02_CHANGED_MOD_FILES: {0}" -f $payloadFiles.Count)
if ($payloadFiles.Count -eq 0) {
    Write-Host 'NO_OV02_TRANSLATION_DIFFERENCES: source strings matched the base table; no text changes were produced.'
    Write-Host ("LOCAL_REPORTS: {0}" -f $logs)
    $script:AuditOutcome = 'SUCCESS'
    return
}

Write-Host 'Checking the local mod against the isolated converted pack...'
$checkArgs = @(
    'check', '--game', 'x1', '--data-dir', $zmodProfile, '--pack', $MainPack,
    '--project-pack', $projectPack, $modRoot
)
$checkResult = Invoke-NativeProcess -FilePath $zmod -WorkingDirectory $BuildRoot -ActivityLabel 'Validando o mod local com zmod check' -ArgumentList $checkArgs
Save-ProcessLog -Result $checkResult -Path (Join-Path $logs 'zmod-check.log')
if ($checkResult.ExitCode -ne 0) {
    throw ("zmod check failed with exit code {0}. See local log: {1}" -f $checkResult.ExitCode, (Join-Path $logs 'zmod-check.log'))
}

Write-Host 'OV02_LOCAL_MOD_CHECK: PASS'
Write-Host 'No ZPK was created, no mod was installed, and the game was not restarted.'
Write-Host ("LOCAL_MOD_FOLDER: {0}" -f $modRoot)
Write-Host ("LOCAL_REPORTS: {0}" -f $logs)
Write-Host 'SOURCE_TEXT_FILES_STAY_LOCAL: send only the summary lines, never the JSON/CSV/report files.'
$script:AuditOutcome = 'SUCCESS'

}
catch {
    $script:AuditOutcome = 'FAILED'
    throw
}
finally {
    $script:AuditStopwatch.Stop()
    if ($script:AuditOutcome -eq 'SUCCESS') {
        Complete-AuditProgress
    } else {
        Write-AuditProgress -ActivityLabel 'Auditoria encerrada sem sucesso' -PhaseStatus ("Resultado: {0}" -f $script:AuditOutcome)
    }
    Send-AuditCompletionAlert -Outcome $script:AuditOutcome
    Write-Progress -Id 1 -Activity 'Project Zohar — auditoria OV02' -Completed
}
