#requires -Version 5.1
<#
.SYNOPSIS
    Converte uma ISO local em pasta isolada e audita recursos visuais, filmes e legendas do Episode I.
.DESCRIPTION
    Não usa nem sobrescreve os pacotes instalados do usuário. A conversão, a extração bruta,
    os relatórios e os arquivos derivados ficam em uma pasta de trabalho nova. A auditoria
    imprime apenas caminhos, tamanhos, hashes e metadados; nenhum recurso do jogo é enviado.
#>
[CmdletBinding()]
param(
    [string]$IsoPath,
    [string]$ZconvExe,
    [string]$ZmodExe,
    [string]$ExtractorRoot,
    [switch]$SelfTestNativeProcess,
    [switch]$MediaOnly,
    [string]$ExistingMainPack,
    [string]$WorkRoot = (Join-Path ([IO.Path]::GetTempPath()) ("zohar-x1-visual-" + [guid]::NewGuid().ToString("N"))),
    [ValidateRange(0, 1000)]
    [int]$MinimumFreeSpaceGB = 16
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not [string]::IsNullOrWhiteSpace($ExistingMainPack) -and -not $MediaOnly) {
    throw "-ExistingMainPack só pode ser usado junto com -MediaOnly."
}
$resolvedExistingMainPack = $null
if (-not [string]::IsNullOrWhiteSpace($ExistingMainPack)) {
    $resolvedExistingMainPack = (Resolve-Path -LiteralPath $ExistingMainPack -ErrorAction Stop).Path
    if (-not (Test-Path -LiteralPath $resolvedExistingMainPack -PathType Leaf)) {
        throw "O main.zpk existente não foi encontrado: $ExistingMainPack"
    }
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
        [string[]]$ArgumentList = @()
    )

    $quotedArguments = @(
        foreach ($argument in $ArgumentList) {
            ConvertTo-NativeArgument -Argument ([string]$argument)
        }
    )

    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $FilePath
    $startInfo.Arguments = [string]::Join(' ', [string[]]$quotedArguments)
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true

    $process = New-Object System.Diagnostics.Process
    try {
        $process.StartInfo = $startInfo
        if (-not $process.Start()) {
            throw "Não foi possível iniciar o processo nativo: $FilePath"
        }

        # Read both streams asynchronously to avoid pipe-buffer deadlocks. Unlike
        # PowerShell's native-command 2>&1 redirection, stderr remains plain text
        # and cannot become a NativeCommandError under ErrorActionPreference Stop.
        $stdoutTask = $process.StandardOutput.ReadToEndAsync()
        $stderrTask = $process.StandardError.ReadToEndAsync()
        $process.WaitForExit()

        return [pscustomobject]@{
            ExitCode = $process.ExitCode
            StandardOutput = $stdoutTask.GetAwaiter().GetResult()
            StandardError = $stderrTask.GetAwaiter().GetResult()
        }
    } finally {
        $process.Dispose()
    }
}

function Save-ProcessLog {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Result,
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    # The converter or an external cleanup process may remove the work tree
    # while a native command is running. Recreate the complete parent path at
    # the point of writing, rather than relying only on startup initialization.
    $fullLogPath = [IO.Path]::GetFullPath($Path)
    $parentDirectory = [IO.Path]::GetDirectoryName($fullLogPath)
    if ([string]::IsNullOrWhiteSpace($parentDirectory)) {
        throw "Não foi possível determinar a pasta-pai do log: $Path"
    }
    [void][IO.Directory]::CreateDirectory($parentDirectory)
    if (-not [IO.Directory]::Exists($parentDirectory)) {
        throw "Não foi possível criar a pasta-pai do log: $parentDirectory"
    }

    $text = @(
        "EXIT_CODE: $($Result.ExitCode)"
        '--- STDOUT ---'
        [string]$Result.StandardOutput
        '--- STDERR ---'
        [string]$Result.StandardError
    ) -join [Environment]::NewLine
    [IO.File]::WriteAllText($fullLogPath, $text, [Text.UTF8Encoding]::new($false))
}

function Get-ProcessDiagnostic {
    param([Parameter(Mandatory = $true)][object]$Result)

    $lines = New-Object System.Collections.Generic.List[string]
    if (-not [string]::IsNullOrWhiteSpace([string]$Result.StandardError)) {
        $lines.Add('STDERR:')
        foreach ($line in ([string]$Result.StandardError -split '\r?\n')) {
            if (-not [string]::IsNullOrWhiteSpace($line)) { $lines.Add($line) }
        }
    }
    if (-not [string]::IsNullOrWhiteSpace([string]$Result.StandardOutput)) {
        $lines.Add('STDOUT:')
        foreach ($line in ([string]$Result.StandardOutput -split '\r?\n')) {
            if (-not [string]::IsNullOrWhiteSpace($line)) { $lines.Add($line) }
        }
    }
    if ($lines.Count -eq 0) {
        return '(o processo não forneceu detalhes em stdout/stderr)'
    }
    $selected = @($lines | Select-Object -Last 40)
    return [string]::Join([Environment]::NewLine, [string[]]$selected)
}

function Get-AuditResultLabel {
    param([AllowEmptyString()][string]$StandardOutput)

    $resultLines = @(
        $StandardOutput -split '\r?\n' |
            Where-Object { $_ -match '^\s*AUDIT_RESULT:' } |
            Select-Object -Last 1
    )
    if ($resultLines.Count -eq 0) {
        return "AUDIT_RESULT: NOT_REPORTED"
    }
    return ([string]$resultLines[0]).Trim()
}

function Read-VisualPatternManifest {
    param([Parameter(Mandatory = $true)][string]$JsonText)

    $decoded = ConvertFrom-Json -InputObject $JsonText -ErrorAction Stop
    $items = New-Object 'System.Collections.Generic.List[string]'
    foreach ($entry in $decoded) {
        if ($entry -isnot [string] -or [string]::IsNullOrWhiteSpace([string]$entry)) {
            throw "O manifesto visual deve conter apenas padrões de caminho não vazios."
        }
        $items.Add([string]$entry)
    }
    return $items.ToArray()
}

if ($SelfTestNativeProcess) {
    $powershellPath = Join-Path $PSHOME "powershell.exe"
    $warningProbeCode = "[Console]::Out.WriteLine('ZOHAR_STDOUT_OK'); [Console]::Error.WriteLine('ZOHAR_STDERR_WARNING'); exit 0"
    $warningProbe = Invoke-NativeProcess -FilePath $powershellPath -ArgumentList @(
        "-NoProfile", "-NoLogo", "-NonInteractive", "-Command", $warningProbeCode
    )
    if ($warningProbe.ExitCode -ne 0 -or
        $warningProbe.StandardOutput.IndexOf("ZOHAR_STDOUT_OK", [StringComparison]::Ordinal) -lt 0 -or
        $warningProbe.StandardError.IndexOf("ZOHAR_STDERR_WARNING", [StringComparison]::Ordinal) -lt 0) {
        throw ("Teste de captura stdout/stderr (exit 0) falhou: {0}" -f (Get-ProcessDiagnostic -Result $warningProbe))
    }

    $failureProbeCode = "[Console]::Out.WriteLine('ZOHAR_EXIT_CODE_OK'); [Console]::Error.WriteLine('ZOHAR_STDERR_FAILURE'); exit 7"
    $failureProbe = Invoke-NativeProcess -FilePath $powershellPath -ArgumentList @(
        "-NoProfile", "-NoLogo", "-NonInteractive", "-Command", $failureProbeCode
    )
    if ($failureProbe.ExitCode -ne 7 -or
        $failureProbe.StandardOutput.IndexOf("ZOHAR_EXIT_CODE_OK", [StringComparison]::Ordinal) -lt 0 -or
        $failureProbe.StandardError.IndexOf("ZOHAR_STDERR_FAILURE", [StringComparison]::Ordinal) -lt 0) {
        throw ("Teste de captura do código de saída nativo (exit 7) falhou: {0}" -f (Get-ProcessDiagnostic -Result $failureProbe))
    }

    $manifestProbePatterns = Read-VisualPatternManifest -JsonText '["pattern-one","pattern-two","pattern-three"]'
    if ($manifestProbePatterns.Count -ne 3 -or
        $manifestProbePatterns[0] -ne "pattern-one" -or
        $manifestProbePatterns[1] -ne "pattern-two" -or
        $manifestProbePatterns[2] -ne "pattern-three") {
        throw "O teste de expansão do array JSON não preservou os três padrões separados."
    }

    $mediaProbePatterns = Read-VisualPatternManifest -JsonText '["picture-streams","cutscenes","caption-sidecars"]'
    if ($mediaProbePatterns.Count -ne 3 -or
        $mediaProbePatterns[0] -ne "picture-streams" -or
        $mediaProbePatterns[1] -ne "cutscenes" -or
        $mediaProbePatterns[2] -ne "caption-sidecars") {
        throw "The media pattern manifest self-test did not preserve all three separate patterns."
    }

    $crlfAuditProbe = "diagnostic header`r`nAUDIT_RESULT: REVIEW_REQUIRED`r`nAUDIT_RESULT: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL`r`n"
    $crlfAuditLabel = Get-AuditResultLabel -StandardOutput $crlfAuditProbe
    if ($crlfAuditLabel -cne "AUDIT_RESULT: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL") {
        throw "The CRLF audit-result parser did not select the final AUDIT_RESULT marker."
    }
    $lfAuditProbe = "diagnostic header`nAUDIT_RESULT: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL`n"
    $lfAuditLabel = Get-AuditResultLabel -StandardOutput $lfAuditProbe
    if ($lfAuditLabel -cne "AUDIT_RESULT: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL") {
        throw "The LF audit-result parser did not select the AUDIT_RESULT marker."
    }
    if ((Get-AuditResultLabel -StandardOutput "diagnostic output without a result") -cne "AUDIT_RESULT: NOT_REPORTED") {
        throw "The audit-result parser did not fail closed when the marker is missing."
    }

    $logSelfTestRoot = Join-Path ([IO.Path]::GetTempPath()) ("zohar-log-selftest-" + [guid]::NewGuid().ToString("N"))
    $logSelfTestPath = Join-Path $logSelfTestRoot "nested\logs\probe.log"
    try {
        $logProbeResult = [pscustomobject]@{
            ExitCode = 0
            StandardOutput = "ZOHAR_LOG_STDOUT_OK"
            StandardError = "ZOHAR_LOG_STDERR_OK"
        }
        Save-ProcessLog -Result $logProbeResult -Path $logSelfTestPath
        if (-not (Test-Path -LiteralPath $logSelfTestPath -PathType Leaf)) {
            throw "Save-ProcessLog did not create its missing nested parent directory."
        }
        $logProbeText = [IO.File]::ReadAllText($logSelfTestPath)
        foreach ($logMarker in @("EXIT_CODE: 0", "ZOHAR_LOG_STDOUT_OK", "ZOHAR_LOG_STDERR_OK")) {
            if ($logProbeText.IndexOf($logMarker, [StringComparison]::Ordinal) -lt 0) {
                throw "Save-ProcessLog output is missing marker: $logMarker"
            }
        }
    } finally {
        if (Test-Path -LiteralPath $logSelfTestRoot) {
            Remove-Item -LiteralPath $logSelfTestRoot -Recurse -Force -ErrorAction Stop
        }
    }

    Write-Host "NATIVE_PROCESS_SELF_TEST: PASS (stdout, stderr and exit codes captured separately)"
    Write-Host "VISUAL_PATTERN_MANIFEST_SELF_TEST: PASS (JSON array flattened into 3 distinct arguments)"
    Write-Host "MEDIA_PATTERN_MANIFEST_SELF_TEST: PASS (IPU/PSS/CAP manifest flattened into 3 distinct arguments)"
    Write-Host "AUDIT_RESULT_PARSER_SELF_TEST: PASS (CRLF/LF and last-marker selection)"
    Write-Host "PROCESS_LOG_DIRECTORY_SELF_TEST: PASS (missing nested parent recreated before writing)"
    exit 0
}

foreach ($requiredParameter in @(
    @{ Name = "IsoPath"; Value = $IsoPath },
    @{ Name = "ZconvExe"; Value = $ZconvExe },
    @{ Name = "ZmodExe"; Value = $ZmodExe },
    @{ Name = "ExtractorRoot"; Value = $ExtractorRoot }
)) {
    if ([string]::IsNullOrWhiteSpace([string]$requiredParameter.Value)) {
        throw ("Parâmetro obrigatório ausente: -{0}" -f $requiredParameter.Name)
    }
}

$resolvedIso = (Resolve-Path -LiteralPath $IsoPath -ErrorAction Stop).Path
$resolvedZconv = (Resolve-Path -LiteralPath $ZconvExe -ErrorAction Stop).Path
$resolvedZmod = (Resolve-Path -LiteralPath $ZmodExe -ErrorAction Stop).Path
$resolvedExtractor = (Resolve-Path -LiteralPath $ExtractorRoot -ErrorAction Stop).Path
foreach ($toolPath in @($resolvedIso, $resolvedZconv, $resolvedZmod)) {
    if (-not (Test-Path -LiteralPath $toolPath -PathType Leaf)) {
        throw "Arquivo local não encontrado: $toolPath"
    }
}
foreach ($moduleName in @("iso9660.py", "chains.py", "toc.py", "arx.py")) {
    if (-not (Test-Path -LiteralPath (Join-Path $resolvedExtractor $moduleName) -PathType Leaf)) {
        throw "O módulo $moduleName não foi encontrado em $resolvedExtractor"
    }
}

$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $pythonCommand) {
    throw "Python 3.9 ou superior é necessário para as auditorias locais."
}
$pythonCheck = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
    "-c",
    "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)"
)
if ($pythonCheck.ExitCode -ne 0) {
    throw ("Python 3.9 ou superior é necessário para as auditorias locais. {0}" -f (Get-ProcessDiagnostic -Result $pythonCheck))
}

$fullWorkRoot = [IO.Path]::GetFullPath($WorkRoot)
if (Test-Path -LiteralPath $fullWorkRoot) {
    throw "A pasta de trabalho já existe; escolha uma pasta nova para não reutilizar nem sobrescrever uma conversão anterior: $fullWorkRoot"
}
$driveRoot = [IO.Path]::GetPathRoot($fullWorkRoot)
if ([string]::IsNullOrWhiteSpace($driveRoot)) {
    throw "Não foi possível identificar a unidade de destino de $fullWorkRoot"
}
$drive = [IO.DriveInfo]::new($driveRoot)
$minimumBytes = [long]$MinimumFreeSpaceGB * 1GB
if ($drive.AvailableFreeSpace -lt $minimumBytes) {
    $availableGB = [math]::Round($drive.AvailableFreeSpace / 1GB, 1)
    throw ("Espaço livre insuficiente em {0}: {1} GB disponíveis; {2} GB exigidos pelo limite de segurança. Escolha outro WorkRoot ou reduza MinimumFreeSpaceGB somente após conferir o espaço necessário." -f $driveRoot, $availableGB, $MinimumFreeSpaceGB)
}

[void][IO.Directory]::CreateDirectory($fullWorkRoot)
$convertedRoot = Join-Path $fullWorkRoot "converted"
$rawRoot = Join-Path $fullWorkRoot "visual-raw"
$mediaRawRoot = Join-Path $fullWorkRoot "media-raw"
$logsRoot = Join-Path $fullWorkRoot "logs"
[void][IO.Directory]::CreateDirectory($logsRoot)

if ($null -ne $resolvedExistingMainPack) {
    # Reuse the previously converted source packs read-only; do not rewrite gigabytes to disk.
    $mainPack = $resolvedExistingMainPack
    $convertedRoot = Split-Path -Parent $mainPack
    $renderPack = Join-Path $convertedRoot "render.zpk"
    if (-not (Test-Path -LiteralPath $renderPack -PathType Leaf)) {
        throw "O render.zpk correspondente ao main.zpk existente não foi encontrado: $renderPack"
    }
    $conversionExit = 0
    $conversionLog = Join-Path $logsRoot "reuse-existing-main-pack.log"
    $reuseMessage = "READ_ONLY_REUSE: " + $mainPack + [Environment]::NewLine + "RENDER_PACK: " + $renderPack
    [IO.File]::WriteAllText($conversionLog, $reuseMessage, [Text.UTF8Encoding]::new($false))
    Write-Host "Usando main.zpk/render.zpk já convertidos, somente leitura; nenhuma nova conversão será gravada."
} else {
    [void][IO.Directory]::CreateDirectory($convertedRoot)
    $conversionLog = Join-Path $logsRoot "zconv-convert.log"
    Write-Host "Convertendo a ISO para uma pasta nova e isolada..."
    $conversionResult = Invoke-NativeProcess -FilePath $resolvedZconv -ArgumentList @(
        "convert", $resolvedIso, $convertedRoot
    )
    $conversionExit = $conversionResult.ExitCode
    Save-ProcessLog -Result $conversionResult -Path $conversionLog
    if ($conversionExit -ne 0) {
        $conversionDetails = Get-ProcessDiagnostic -Result $conversionResult
        throw ("zconv convert falhou com código {0}. A ISO e os pacotes instalados não foram alterados. Consulte: {1}{2}{3}" -f $conversionExit, $conversionLog, [Environment]::NewLine, $conversionDetails)
    }

    $mainPack = Join-Path $convertedRoot "main.zpk"
    $renderPack = Join-Path $convertedRoot "render.zpk"
    if (-not (Test-Path -LiteralPath $mainPack -PathType Leaf) -or
        -not (Test-Path -LiteralPath $renderPack -PathType Leaf)) {
        throw "A conversão terminou sem os dois pacotes esperados. Consulte: $conversionLog"
    }
}

$identityScript = Join-Path $PSScriptRoot "x1_resource_identity_audit.py"
if ($MediaOnly) {
    # Targeted rerun after the static visual byte-identity gate has already passed.
    # Keep the converted packs in this isolated work root for a later portable test.
    $mediaManifestResult = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
        $identityScript, "--list-media-patterns"
    )
    $mediaManifestLog = Join-Path $logsRoot "media-manifest.log"
    Save-ProcessLog -Result $mediaManifestResult -Path $mediaManifestLog
    if ($mediaManifestResult.ExitCode -ne 0 -or [string]::IsNullOrWhiteSpace([string]$mediaManifestResult.StandardOutput)) {
        throw ("Não foi possível ler o manifesto de filmes/legendas. Consulte {0}: {1}" -f $mediaManifestLog, (Get-ProcessDiagnostic -Result $mediaManifestResult))
    }
    $mediaPatterns = Read-VisualPatternManifest -JsonText ([string]$mediaManifestResult.StandardOutput)
    if ($mediaPatterns.Count -ne 3) {
        throw ("O manifesto de mídia deveria conter 3 padrões independentes, mas foram carregados {0}." -f $mediaPatterns.Count)
    }
    [IO.File]::WriteAllLines((Join-Path $logsRoot "media-patterns.txt"), [string[]]$mediaPatterns, [Text.UTF8Encoding]::new($false))
    [void][IO.Directory]::CreateDirectory($mediaRawRoot)
    $mediaExtractArgs = @("extract", "--game", "x1", "--pack", $mainPack, "--raw", "--keep-going", "--quiet", $mediaRawRoot) + @($mediaPatterns)
    Write-Host ("Extraindo apenas os {0} padrões de filmes/legendas..." -f $mediaPatterns.Count)
    $mediaExtractResult = Invoke-NativeProcess -FilePath $resolvedZmod -ArgumentList $mediaExtractArgs
    $mediaExtractLog = Join-Path $logsRoot "media-zmod-extract.log"
    Save-ProcessLog -Result $mediaExtractResult -Path $mediaExtractLog
    $mediaExtractExit = $mediaExtractResult.ExitCode
    $mediaFilesRoot = Join-Path $mediaRawRoot "files"
    $mediaFileCount = 0
    if ($mediaExtractExit -eq 0 -and (Test-Path -LiteralPath $mediaFilesRoot -PathType Container)) {
        $mediaFileCount = @(Get-ChildItem -LiteralPath $mediaFilesRoot -File -Recurse -ErrorAction Stop).Count
    }
    $mediaAuditResult = $null
    $mediaAuditExit = 2
    $mediaIdentityLabel = "AUDIT_RESULT: NOT_REPORTED"
    if ($mediaExtractExit -eq 0 -and $mediaFileCount -gt 0) {
        $mediaAuditResult = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
            $identityScript, "--iso", $resolvedIso, "--extractor-root", $resolvedExtractor,
            "--extract-root", $mediaRawRoot, "--media"
        )
        $mediaAuditExit = $mediaAuditResult.ExitCode
        Save-ProcessLog -Result $mediaAuditResult -Path (Join-Path $logsRoot "media-identity-audit.log")
        $mediaIdentityLabel = Get-AuditResultLabel -StandardOutput ([string]$mediaAuditResult.StandardOutput)
    }
    Write-Host ""
    Write-Host "Resumo da auditoria isolada de filmes/legendas:"
    if ($null -ne $resolvedExistingMainPack) {
        Write-Host "  Pacotes: main.zpk/render.zpk existentes reutilizados em modo somente leitura"
    } else {
        Write-Host ("  Conversão isolada: concluída (zconv exit {0})" -f $conversionExit)
    }
    Write-Host ("  Arquivos brutos extraídos: {0}" -f $mediaFileCount)
    Write-Host ("  Comparação: exit {0}; {1}" -f $mediaAuditExit, $mediaIdentityLabel)
    Write-Host ("  Relatórios locais: {0}" -f $logsRoot)
    if ($null -ne $resolvedExistingMainPack) {
        Write-Host ("  Packs existentes (somente leitura): {0}" -f $convertedRoot)
    } else {
        Write-Host ("  Packs convertidos nesta execução: {0}" -f $convertedRoot)
    }
    if ($mediaExtractExit -ne 0) {
        Write-Host (Get-ProcessDiagnostic -Result $mediaExtractResult)
        exit 1
    }
    if ($mediaAuditExit -ne 0 -or $mediaIdentityLabel -ne "AUDIT_RESULT: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL") {
        if ($null -ne $mediaAuditResult) { Write-Host (Get-ProcessDiagnostic -Result $mediaAuditResult) }
        Write-Host "A auditoria de filmes/legendas não está limpa. Não gere nem instale um ZPK."
        exit 1
    }
    if (Test-Path -LiteralPath $mediaRawRoot) {
        Remove-Item -LiteralPath $mediaRawRoot -Recurse -Force -ErrorAction Stop
        Write-Host "Extração bruta de filmes removida após comparação byte a byte; logs e packs isolados mantidos."
    }
    Write-Host "MEDIA_AUDIT_COMPLETE: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL"
    exit 0
}

$umlScript = Join-Path $PSScriptRoot "x1_uml_image_audit.py"
$manifestResult = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
    $identityScript, "--list-visual-patterns"
)
$manifestExit = $manifestResult.ExitCode
$manifestLog = Join-Path $logsRoot "visual-manifest.log"
Save-ProcessLog -Result $manifestResult -Path $manifestLog
$manifestText = [string]$manifestResult.StandardOutput
if ($manifestExit -ne 0 -or [string]::IsNullOrWhiteSpace($manifestText)) {
    throw ("Não foi possível ler o manifesto visual do auditor Python. Consulte: {0}{1}{2}" -f $manifestLog, [Environment]::NewLine, (Get-ProcessDiagnostic -Result $manifestResult))
}
try {
    $patterns = Read-VisualPatternManifest -JsonText $manifestText
} catch {
    throw "O manifesto visual retornou JSON inválido ou malformado: $($_.Exception.Message)"
}
if ($patterns.Count -ne 15) {
    throw ("O manifesto visual deveria conter 15 padrões independentes, mas foram carregados {0}. A extração foi cancelada para evitar um falso sucesso." -f $patterns.Count)
}
$manifestListPath = Join-Path $logsRoot "visual-patterns.txt"
[IO.File]::WriteAllLines($manifestListPath, [string[]]$patterns, [Text.UTF8Encoding]::new($false))

Write-Host ("Extraindo {0} padrões visuais independentes do main.zpk isolado..." -f $patterns.Count)
$extractArgs = @("extract", "--game", "x1", "--pack", $mainPack, "--raw", "--keep-going", "--quiet", $rawRoot) + @($patterns)
$extractLog = Join-Path $logsRoot "zmod-extract.log"
$extractResult = Invoke-NativeProcess -FilePath $resolvedZmod -ArgumentList $extractArgs
$extractExit = $extractResult.ExitCode
Save-ProcessLog -Result $extractResult -Path $extractLog
if ($extractExit -ne 0) {
    throw ("zmod extract falhou com código {0}. Consulte {1}{2}{3}" -f $extractExit, $extractLog, [Environment]::NewLine, (Get-ProcessDiagnostic -Result $extractResult))
}

$rawFilesRoot = Join-Path $rawRoot "files"
if (-not (Test-Path -LiteralPath $rawFilesRoot -PathType Container)) {
    throw ("zmod retornou exit 0, mas não criou a pasta raw esperada. Padrões enviados: {0}. Consulte a lista {1} e o log {2}." -f $patterns.Count, $manifestListPath, $extractLog)
}
$rawFileCount = @(Get-ChildItem -LiteralPath $rawFilesRoot -File -Recurse -ErrorAction Stop).Count
if ($rawFileCount -eq 0) {
    throw ("zmod retornou exit 0, mas nenhum arquivo bruto foi extraído. Consulte a lista {0} e o log {1}." -f $manifestListPath, $extractLog)
}
Write-Host ("Arquivos brutos visuais extraídos: {0}" -f $rawFileCount)

# Audit movie media separately from static visual resources. CAP sidecars are
# optional because neither retail disc includes them.
$mediaManifestResult = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
    $identityScript, "--list-media-patterns"
)
$mediaManifestLog = Join-Path $logsRoot "media-manifest.log"
Save-ProcessLog -Result $mediaManifestResult -Path $mediaManifestLog
if ($mediaManifestResult.ExitCode -ne 0 -or [string]::IsNullOrWhiteSpace([string]$mediaManifestResult.StandardOutput)) {
    throw ("Não foi possível ler o manifesto de filmes/legendas. Consulte {0}: {1}" -f $mediaManifestLog, (Get-ProcessDiagnostic -Result $mediaManifestResult))
}
$mediaPatterns = Read-VisualPatternManifest -JsonText ([string]$mediaManifestResult.StandardOutput)
if ($mediaPatterns.Count -ne 3) {
    throw ("O manifesto de mídia deveria conter 3 padrões independentes, mas foram carregados {0}." -f $mediaPatterns.Count)
}
$mediaPatternPath = Join-Path $logsRoot "media-patterns.txt"
[IO.File]::WriteAllLines($mediaPatternPath, [string[]]$mediaPatterns, [Text.UTF8Encoding]::new($false))
[void][IO.Directory]::CreateDirectory($mediaRawRoot)
Write-Host ("Extraindo {0} padrões de filmes/legendas do main.zpk isolado..." -f $mediaPatterns.Count)
$mediaExtractArgs = @("extract", "--game", "x1", "--pack", $mainPack, "--raw", "--keep-going", "--quiet", $mediaRawRoot) + @($mediaPatterns)
$mediaExtractResult = Invoke-NativeProcess -FilePath $resolvedZmod -ArgumentList $mediaExtractArgs
$mediaExtractLog = Join-Path $logsRoot "media-zmod-extract.log"
Save-ProcessLog -Result $mediaExtractResult -Path $mediaExtractLog
$mediaExtractExit = $mediaExtractResult.ExitCode
$mediaFilesRoot = Join-Path $mediaRawRoot "files"
$mediaFileCount = 0
if ($mediaExtractExit -eq 0 -and (Test-Path -LiteralPath $mediaFilesRoot -PathType Container)) {
    $mediaFileCount = @(Get-ChildItem -LiteralPath $mediaFilesRoot -File -Recurse -ErrorAction Stop).Count
}

$mediaAuditResult = $null
$mediaAuditExit = 2
$mediaIdentityLabel = "AUDIT_RESULT: NOT_REPORTED"
if ($mediaExtractExit -eq 0 -and $mediaFileCount -gt 0) {
    $mediaAuditResult = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
        $identityScript, "--iso", $resolvedIso, "--extractor-root", $resolvedExtractor,
        "--extract-root", $mediaRawRoot, "--media"
    )
    $mediaAuditExit = $mediaAuditResult.ExitCode
    Save-ProcessLog -Result $mediaAuditResult -Path (Join-Path $logsRoot "media-identity-audit.log")
    $mediaIdentityLabel = Get-AuditResultLabel -StandardOutput ([string]$mediaAuditResult.StandardOutput)
}
Write-Host ("Arquivos brutos de filmes/legendas extraídos: {0}" -f $mediaFileCount)
Write-Host ("Comparação de filmes/legendas: exit {0}; {1}" -f $mediaAuditExit, $mediaIdentityLabel)

Write-Host "Comparando os arquivos brutos da ISO com o main.zpk recém-convertido..."
$auditLog = Join-Path $logsRoot "visual-identity-audit.log"
$auditProcessResult = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
    $identityScript, "--iso", $resolvedIso, "--extractor-root", $resolvedExtractor,
    "--extract-root", $rawRoot, "--visual"
)
$auditExit = $auditProcessResult.ExitCode
Save-ProcessLog -Result $auditProcessResult -Path $auditLog
$auditResult = @(Get-AuditResultLabel -StandardOutput ([string]$auditProcessResult.StandardOutput))

Write-Host "Verificando a estrutura das imagens JPEG incorporadas nas páginas UML e das imagens JPEG isoladas..."
$umlLog = Join-Path $logsRoot "uml-image-audit.stderr.txt"
$umlReportPath = Join-Path $logsRoot "uml-image-ledger.json"
$umlProcessResult = Invoke-NativeProcess -FilePath $pythonCommand.Source -ArgumentList @(
    $umlScript, "--root", $rawRoot
)
$umlExit = $umlProcessResult.ExitCode
Save-ProcessLog -Result $umlProcessResult -Path $umlLog
$umlText = [string]$umlProcessResult.StandardOutput
$umlReport = $null
if ($umlExit -eq 0) {
    try {
        $umlReport = $umlText | ConvertFrom-Json -ErrorAction Stop
        $umlJson = $umlReport | ConvertTo-Json -Depth 12
        [IO.File]::WriteAllText($umlReportPath, $umlJson, [Text.UTF8Encoding]::new($false))
    } catch {
        $umlExit = 2
        [IO.File]::WriteAllText($umlLog, $_.Exception.Message, [Text.UTF8Encoding]::new($false))
    }
}

Write-Host ""
Write-Host "Resumo da auditoria local:"
Write-Host ("  Conversão isolada: concluída (zconv exit {0})" -f $conversionExit)
Write-Host ("  Extração visual: exit {0}" -f $extractExit)
Write-Host ("  {0}" -f $auditResult[0])
Write-Host ("  Auditoria UML/JPEG: exit {0}" -f $umlExit)
Write-Host ("  Auditoria de filmes/legendas: exit {0}" -f $mediaAuditExit)
Write-Host ("  {0}" -f $mediaIdentityLabel)
if ($null -ne $umlReport) {
    Write-Host ("  Páginas UML válidas: {0}/{1}" -f $umlReport.pages_valid, $umlReport.pages_found)
    Write-Host ("  Referências de imagem válidas: {0}/{1}" -f $umlReport.picture_references_valid, $umlReport.picture_slots_referenced)
    Write-Host ("  Problemas estruturais: {0}" -f @($umlReport.issues).Count)
}
Write-Host ("  Relatórios locais: {0}" -f $logsRoot)
Write-Host ("  Pacotes temporários: {0}" -f $convertedRoot)
Write-Host ("  Extração bruta temporária: {0}" -f $rawRoot)

$identityPassed = ($auditExit -eq 0) -and ($auditResult[0] -eq "AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL")
$mediaPassed = ($mediaExtractExit -eq 0) -and ($mediaFileCount -gt 0) -and
    ($mediaAuditExit -eq 0) -and ($mediaIdentityLabel -eq "AUDIT_RESULT: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL")
$umlPassed = ($umlExit -eq 0) -and ($null -ne $umlReport) -and (@($umlReport.issues).Count -eq 0)
if ($extractExit -ne 0 -or -not $identityPassed -or -not $mediaPassed -or -not $umlPassed) {
    if ($extractExit -ne 0) {
        Write-Host "Detalhes da extração zmod:"
        Write-Host (Get-ProcessDiagnostic -Result $extractResult)
    }
    if ($auditExit -ne 0) {
        Write-Host "Detalhes da auditoria de identidade:"
        Write-Host (Get-ProcessDiagnostic -Result $auditProcessResult)
    }
    if ($umlExit -ne 0) {
        Write-Host "Detalhes da auditoria UML/JPEG:"
        Write-Host (Get-ProcessDiagnostic -Result $umlProcessResult)
    }
    if ($mediaExtractExit -ne 0) {
        Write-Host "Detalhes da extração de filmes/legendas:"
        Write-Host (Get-ProcessDiagnostic -Result $mediaExtractResult)
    }
    if ($mediaAuditExit -ne 0 -and $null -ne $mediaAuditResult) {
        Write-Host "Detalhes da comparação de filmes/legendas:"
        Write-Host (Get-ProcessDiagnostic -Result $mediaAuditResult)
    }
    Write-Host "A auditoria não está limpa. Os relatórios e arquivos locais foram preservados; não gere nem instale um mod pack com base neste resultado."
    exit 1
}
Write-Host "AUDIT_COMPLETE: VISUAL_AND_MEDIA_SOURCES_BYTE_IDENTICAL"
exit 0
