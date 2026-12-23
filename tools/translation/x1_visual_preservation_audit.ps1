#requires -Version 5.1
<#
.SYNOPSIS
    Converte uma ISO local em pasta isolada e audita a preservação dos recursos visuais do Episode I.
.DESCRIPTION
    Não usa nem sobrescreve os pacotes instalados do usuário. A conversão, a extração bruta,
    os relatórios e os arquivos derivados ficam em uma pasta de trabalho nova. A auditoria
    imprime apenas caminhos, tamanhos, hashes e metadados; nenhum recurso do jogo é enviado.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$IsoPath,
    [Parameter(Mandatory = $true)]
    [string]$ZconvExe,
    [Parameter(Mandatory = $true)]
    [string]$ZmodExe,
    [Parameter(Mandatory = $true)]
    [string]$ExtractorRoot,
    [string]$WorkRoot = (Join-Path ([IO.Path]::GetTempPath()) ("zohar-x1-visual-" + [guid]::NewGuid().ToString("N"))),
    [ValidateRange(0, 1000)]
    [int]$MinimumFreeSpaceGB = 16
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Save-CommandOutput {
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$Items,
        [Parameter(Mandatory = $true)]
        [string]$Path
    )
    $text = [string]::Join([Environment]::NewLine, [string[]]@(
        $Items | ForEach-Object { [string]$_ }
    ))
    [IO.File]::WriteAllText($Path, $text, [Text.UTF8Encoding]::new($false))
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
& $pythonCommand.Source -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)"
if ($LASTEXITCODE -ne 0) {
    throw "Python 3.9 ou superior é necessário para as auditorias locais."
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
$logsRoot = Join-Path $fullWorkRoot "logs"
[void][IO.Directory]::CreateDirectory($convertedRoot)
[void][IO.Directory]::CreateDirectory($logsRoot)

$conversionLog = Join-Path $logsRoot "zconv-convert.log"
Write-Host "Convertendo a ISO para uma pasta nova e isolada..."
$conversionOutput = @(& $resolvedZconv convert $resolvedIso $convertedRoot 2>&1)
$conversionExit = $LASTEXITCODE
Save-CommandOutput -Items $conversionOutput -Path $conversionLog
if ($conversionExit -ne 0) {
    throw ("zconv convert falhou com código {0}. A ISO e os pacotes instalados não foram alterados. Consulte: {1}" -f $conversionExit, $conversionLog)
}

$mainPack = Join-Path $convertedRoot "main.zpk"
$renderPack = Join-Path $convertedRoot "render.zpk"
if (-not (Test-Path -LiteralPath $mainPack -PathType Leaf) -or
    -not (Test-Path -LiteralPath $renderPack -PathType Leaf)) {
    throw "A conversão terminou sem os dois pacotes esperados. Consulte: $conversionLog"
}

$identityScript = Join-Path $PSScriptRoot "x1_resource_identity_audit.py"
$umlScript = Join-Path $PSScriptRoot "x1_uml_image_audit.py"
$manifestOutput = @(& $pythonCommand.Source $identityScript --list-visual-patterns 2>&1)
$manifestExit = $LASTEXITCODE
$manifestText = [string]::Join([Environment]::NewLine, [string[]]@(
    $manifestOutput | ForEach-Object { [string]$_ }
))
if ($manifestExit -ne 0) {
    throw "Não foi possível ler o manifesto visual do auditor Python."
}
try {
    $patterns = @($manifestText | ConvertFrom-Json -ErrorAction Stop)
} catch {
    throw "O manifesto visual retornou JSON inválido: $($_.Exception.Message)"
}
if ($patterns.Count -eq 0) {
    throw "O manifesto visual está vazio; a extração foi cancelada."
}

Write-Host ("Extraindo {0} grupos de recursos visuais do main.zpk isolado..." -f $patterns.Count)
$extractArgs = @("extract", "--game", "x1", "--pack", $mainPack, "--raw", "--keep-going", "--quiet", $rawRoot) + $patterns
$extractLog = Join-Path $logsRoot "zmod-extract.log"
$extractOutput = @(& $resolvedZmod @extractArgs 2>&1)
$extractExit = $LASTEXITCODE
Save-CommandOutput -Items $extractOutput -Path $extractLog

Write-Host "Comparando os arquivos brutos da ISO com o main.zpk recém-convertido..."
$auditLog = Join-Path $logsRoot "visual-identity-audit.log"
$auditOutput = @(& $pythonCommand.Source $identityScript --iso $resolvedIso --extractor-root $resolvedExtractor --extract-root $rawRoot --visual 2>&1)
$auditExit = $LASTEXITCODE
$auditText = [string]::Join([Environment]::NewLine, [string[]]@($auditOutput | ForEach-Object { [string]$_ }))
[IO.File]::WriteAllText($auditLog, $auditText, [Text.UTF8Encoding]::new($false))
$auditResult = @($auditText -split '\r?\n' | Where-Object { $_ -match "^AUDIT_RESULT:" } | Select-Object -Last 1)
if ($auditResult.Count -eq 0) {
    $auditResult = @("AUDIT_RESULT: NOT_REPORTED")
}

Write-Host "Verificando a estrutura das imagens JPEG incorporadas nas páginas UML e das imagens JPEG isoladas..."
$umlLog = Join-Path $logsRoot "uml-image-audit.stderr.txt"
$umlReportPath = Join-Path $logsRoot "uml-image-ledger.json"
$umlOutput = @(& $pythonCommand.Source $umlScript --root $rawRoot 2>&1)
$umlExit = $LASTEXITCODE
$umlText = [string]::Join([Environment]::NewLine, [string[]]@($umlOutput | ForEach-Object { [string]$_ }))
[IO.File]::WriteAllText($umlLog, $umlText, [Text.UTF8Encoding]::new($false))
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
if ($null -ne $umlReport) {
    Write-Host ("  Páginas UML válidas: {0}/{1}" -f $umlReport.pages_valid, $umlReport.pages_found)
    Write-Host ("  Referências de imagem válidas: {0}/{1}" -f $umlReport.picture_references_valid, $umlReport.picture_slots_referenced)
    Write-Host ("  Problemas estruturais: {0}" -f @($umlReport.issues).Count)
}
Write-Host ("  Relatórios locais: {0}" -f $logsRoot)
Write-Host ("  Pacotes temporários: {0}" -f $convertedRoot)
Write-Host ("  Extração bruta temporária: {0}" -f $rawRoot)

$identityPassed = ($auditExit -eq 0) -and ($auditResult[0] -eq "AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL")
$umlPassed = ($umlExit -eq 0) -and ($null -ne $umlReport) -and (@($umlReport.issues).Count -eq 0)
if ($extractExit -ne 0 -or -not $identityPassed -or -not $umlPassed) {
    Write-Host "A auditoria não está limpa. Os relatórios e arquivos locais foram preservados; não gere nem instale um mod pack com base neste resultado."
    exit 1
}
Write-Host "AUDIT_COMPLETE: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL"
exit 0
