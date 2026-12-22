#requires -Version 5.1
<#
.SYNOPSIS
    Gera um relatório textual de diagnóstico da tradução PT-BR do Xenosaga Episode I.
.DESCRIPTION
    Usa o zmod já fornecido pelo Project Zohar para exportar apenas tabelas de texto,
    tabelas de dados e algumas fontes/telas centrais. Não exporta a ISO nem arquivos
    brutos do jogo. O relatório contém contagens e pequenos exemplos detectados por
    heurísticas de português; não declara sozinho que a tradução está completa.
.EXAMPLE
    .\x1_ptbr_diagnostic.ps1 -ZmodExe "C:\Zohar\zmod.exe"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ZmodExe,

    [string]$DataRoot,

    [string]$ReportPath = (Join-Path $env:TEMP "zohar-x1-ptbr-diagnostic.txt"),

    [string]$RuntimeTextureDump,

    [switch]$KeepExtractedFiles
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$resolvedZmod = (Resolve-Path -LiteralPath $ZmodExe).Path
if (-not (Test-Path -LiteralPath $resolvedZmod -PathType Leaf)) {
    throw "zmod.exe não foi encontrado: $ZmodExe"
}

$tempRoot = Join-Path ([IO.Path]::GetTempPath()) ("zohar-x1-audit-" + [guid]::NewGuid().ToString("N"))
[void][IO.Directory]::CreateDirectory($tempRoot)

$patterns = @(
    "text/**",
    "data/scene/*.evt",
    "data/system.evt",
    "data/base.evt",

    "data/yamamoto/batdat.bin",
    "data/endou/shop/shopdata.bin",
    "data/endou/skill/skilldat.bin",
    "data/endou/tec/tecdata.bin",
    "data/endou/tec/tecinit.bin",
    "data/endou/para/paraup.bin",
    "data/endou/ether/etree.bin",
    "data/endou/mapex.bin",
    "data/endou/savemap.bin",
    "data/karakama/itembox.dat",
    "data/karakama/evtitem.dat",
    "data/umn/*.uml",
    "data/umn/header.lst",
    "data/umn/dbheader.lst",
    "data/umn/event*.txt",
    "data/endou/umn/umntxt.bin",
    "data/endou/umn/histree.bin",

    "data/font0.tex",
    "data/font1.tex",
    "data/endou/cfwin.xtx",
    "data/yajima/title_obj.xtx"
)

$commonArgs = @("--game", "x1")
if (-not [string]::IsNullOrWhiteSpace($DataRoot)) {
    $commonArgs += @("--data-dir", $DataRoot)
}

try {
    Write-Host "Lendo os pacotes locais do Episode I e exportando somente os recursos selecionados..."
    $extractArgs = @("extract") + $commonArgs + @("--quiet", $tempRoot) + $patterns
    $extractOutput = @(& $resolvedZmod @extractArgs 2>&1)
    $extractExit = $LASTEXITCODE
    if ($extractExit -ne 0) {
        $details = ($extractOutput | ForEach-Object { "$_" }) -join [Environment]::NewLine
        throw ("zmod extract terminou com código $extractExit." + [Environment]::NewLine + $details)
    }

    $textRoot = Join-Path $tempRoot "text"
    $tablesRoot = Join-Path $tempRoot "tables"
    $textureRoot = Join-Path $tempRoot "textures"

    $textFiles = @()
    if (Test-Path -LiteralPath $textRoot) {
        $textFiles = @(Get-ChildItem -LiteralPath $textRoot -Recurse -File -Filter "*.csv" | Sort-Object FullName)
    }

    $tableFiles = @()
    if (Test-Path -LiteralPath $tablesRoot) {
        $tableFiles = @(Get-ChildItem -LiteralPath $tablesRoot -Recurse -File -Filter "*.csv" | Sort-Object FullName)
    }

    $ptPattern = [regex]'(?i)(?<![\p{L}])(não|nao|você|voces|vocês|está|estão|também|então|missão|missões|inimigo|inimigos|obrigado|obrigada|senhor|senhora|ajuda|precisa|precisamos|pode|podemos|vamos|aqui|agora|depois|antes|muito|muita|muitos|muitas|para|pela|pelas|pelos|porque|porquê|quem|quando|onde|nunca|sempre|talvez|entendido|cuidado|atenção|arma|armas|batalha|combate|energia|memória|mundo|máquina|humanidade)(?![\p{L}])|[ãõáéíóúâêôçÃÕÁÉÍÓÚÂÊÔÇ]'
    $textRowCount = 0
    $textSignalRows = 0
    $sceneRows = 0
    $sceneFiles = 0
    $sceneSignalRows = 0
    $programRows = 0
    $programSignalRows = 0
    $sceneSamples = New-Object System.Collections.Generic.List[string]
    $programSamples = New-Object System.Collections.Generic.List[string]
    $textSummary = New-Object System.Collections.Generic.List[string]

    foreach ($file in $textFiles) {
        try {
            $rows = @(Import-Csv -LiteralPath $file.FullName -Encoding UTF8)
        } catch {
            $textSummary.Add("ERRO CSV: $($file.Name) - $($_.Exception.Message)")
            continue
        }
        $relative = $file.FullName.Substring($textRoot.Length).TrimStart([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar)
        $isScene = $relative -match '^(?i:scenes)[\\/]'
        $signals = 0
        foreach ($row in $rows) {
            $textRowCount++
            if ($isScene) {
                $sceneRows++
            } else {
                $programRows++
            }
            $value = [string]$row.text
            if ($ptPattern.IsMatch($value)) {
                $signals++
                $textSignalRows++
                $sample = ($value -replace '\s+', ' ').Trim()
                if ($sample.Length -gt 115) { $sample = $sample.Substring(0, 112) + "..." }
                if ($isScene) {
                    $sceneSignalRows++
                    if ($sceneSamples.Count -lt 6) {
                        $sceneSamples.Add("$relative | $($row.id) | $sample")
                    }
                } else {
                    $programSignalRows++
                    if ($programSamples.Count -lt 12) {
                        $programSamples.Add("$relative | $($row.id) | $sample")
                    }
                }
            }
        }
        if ($isScene) {
            $sceneFiles++
        } else {
            $textSummary.Add(("{0}: {1} linhas; {2} com sinais de PT-BR" -f $relative, $rows.Count, $signals))
        }
    }

    $dataRowCount = 0
    $dataSignalRows = 0
    $dataSamples = New-Object System.Collections.Generic.List[string]
    $dataSummary = New-Object System.Collections.Generic.List[string]
    foreach ($file in $tableFiles) {
        try {
            $rows = @(Import-Csv -LiteralPath $file.FullName -Encoding UTF8)
        } catch {
            $dataSummary.Add("ERRO CSV: $($file.Name) - $($_.Exception.Message)")
            continue
        }
        $relative = $file.FullName.Substring($tablesRoot.Length).TrimStart([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar)
        $signals = 0
        foreach ($row in $rows) {
            $dataRowCount++
            $values = @($row.PSObject.Properties | ForEach-Object { [string]$_.Value })
            $joined = $values -join " | "
            if ($ptPattern.IsMatch($joined)) {
                $signals++
                $dataSignalRows++
                if ($dataSamples.Count -lt 8) {
                    $sample = ($joined -replace '\s+', ' ').Trim()
                    if ($sample.Length -gt 115) { $sample = $sample.Substring(0, 112) + "..." }
                    $dataSamples.Add("$relative | $sample")
                }
            }
        }
        $dataSummary.Add(("{0}: {1} registros; {2} com sinais de PT-BR" -f $relative, $rows.Count, $signals))
    }

    # A second, testable pass emits only scene counts/rankings and numeric item-table references.
    # It receives the exact .NET regex above and converts its Unicode-category token internally.
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $pythonCommand) {
        throw "Python 3.9+ is required for the aggregate scene/data audit helper."
    }
    $auditScript = Join-Path $PSScriptRoot "x1_scene_data_audit.py"
    $auditJsonPath = Join-Path $tempRoot "aggregate-scene-data-audit.json"
    $auditErrorPath = Join-Path $tempRoot "aggregate-scene-data-audit.stderr.txt"
    & $pythonCommand.Source $auditScript --root $tempRoot --pattern $ptPattern.ToString() > $auditJsonPath 2> $auditErrorPath
    $auditExit = $LASTEXITCODE
    if ($auditExit -ne 0) {
        $auditDetails = ""
        if (Test-Path -LiteralPath $auditErrorPath) {
            $auditDetails = Get-Content -LiteralPath $auditErrorPath -Raw
        }
        throw ("Aggregate scene/data audit failed with code {0}. {1}" -f $auditExit, $auditDetails)
    }
    if (-not (Test-Path -LiteralPath $auditJsonPath -PathType Leaf)) {
        throw "Aggregate scene/data audit did not create its JSON report."
    }
    $sceneDataAudit = Get-Content -LiteralPath $auditJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ([int]$sceneDataAudit.scene.files -ne $sceneFiles -or
        [int]$sceneDataAudit.scene.rows -ne $sceneRows -or
        [int]$sceneDataAudit.scene.signals -ne $sceneSignalRows) {
        throw "Scene audit counters disagree with the PowerShell diagnostic. Do not trust the ranking until this is resolved."
    }

    $textureFiles = @()
    $indexFiles = @()
    if (Test-Path -LiteralPath $textureRoot) {
        $textureFiles = @(Get-ChildItem -LiteralPath $textureRoot -Recurse -File -Filter "*.png")
        $indexFiles = @(Get-ChildItem -LiteralPath $textureRoot -Recurse -File -Filter "index.txt")
    }

    $assetSummary = New-Object System.Collections.Generic.List[string]
    foreach ($asset in @("data/font0.tex", "data/font1.tex", "data/endou/cfwin.xtx", "data/yajima/title_obj.xtx")) {
        $folder = Join-Path (Join-Path $textureRoot "data") ($asset.Substring(5).Replace("/", [IO.Path]::DirectorySeparatorChar))
        if (Test-Path -LiteralPath $folder -PathType Container) {
            $pngs = @(Get-ChildItem -LiteralPath $folder -File -Filter "*.png")
            $index = Join-Path $folder "index.txt"
            $indexLines = 0
            if (Test-Path -LiteralPath $index) {
                $indexLines = @(Get-Content -LiteralPath $index).Count
            }
            $assetSummary.Add(("{0}: {1} imagens, {2} entradas no index" -f $asset, $pngs.Count, $indexLines))
        } else {
            $assetSummary.Add(("{0}: sem imagens exportadas (twin ausente, sem path conhecido ou recurso não reconhecido)" -f $asset))
        }
    }

    $infoSummary = New-Object System.Collections.Generic.List[string]
    foreach ($gamePath in @("data/font0.tex", "data/font1.tex", "text/main.en.txt", "text/ov01.en.txt")) {
        $infoArgs = @("info") + $commonArgs + @($gamePath)
        $info = @(& $resolvedZmod @infoArgs 2>&1)
        $code = $LASTEXITCODE
        $details = (($info | ForEach-Object { "$_" } | Select-Object -First 5) -join " / ")
        if ([string]::IsNullOrWhiteSpace($details)) { $details = "(sem saída)" }
        $infoSummary.Add(("{0}: {1} [exit {2}]" -f $gamePath, $details, $code))
    }

    $runtimeSummary = "Não informado nesta execução."
    if (-not [string]::IsNullOrWhiteSpace($RuntimeTextureDump)) {
        if (Test-Path -LiteralPath $RuntimeTextureDump -PathType Container) {
            $runtimePng = @(Get-ChildItem -LiteralPath $RuntimeTextureDump -Recurse -File -Filter "*.png")
            $runtimeIndexes = @(Get-ChildItem -LiteralPath $RuntimeTextureDump -Recurse -File -Filter "index.txt")
            $runtimeSummary = ("{0} PNGs e {1} index.txt encontrados em {2}" -f $runtimePng.Count, $runtimeIndexes.Count, $RuntimeTextureDump)
        } else {
            $runtimeSummary = "Pasta de dump não encontrada: $RuntimeTextureDump"
        }
    }

    $extractTail = @($extractOutput | ForEach-Object { "$_" } | Where-Object { $_ -match '^(extracted|note:)' } | Select-Object -Last 8)

    $report = New-Object System.Collections.Generic.List[string]
    $report.Add("XENOSAGA EPISODE I - DIAGNÓSTICO PT-BR / PROJECT ZOHAR")
    $report.Add("Gerado em: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
    $report.Add("Ferramenta: $resolvedZmod")
    $report.Add("")
    $report.Add("ESCOPO")
    $report.Add("Exportados: tabelas de texto, tabelas de dados, fontes e algumas imagens centrais.")
    $report.Add("Não foram exportados arquivos brutos do jogo, ISO, executáveis ou conteúdo completo de texturas.")
    $report.Add("")
    $report.Add("TEXTOS")
    $report.Add(("Arquivos CSV: {0} | linhas totais: {1}" -f $textFiles.Count, $textRowCount))
    $report.Add(("Diálogos/cenas: {0} arquivos / {1} linhas / {2} sinais PT-BR; tabelas do programa: {3} linhas / {4} sinais PT-BR" -f $sceneFiles, $sceneRows, $sceneSignalRows, $programRows, $programSignalRows))
    $report.Add("Ranking de cenas (heurístico, por quantidade absoluta de sinais; não é percentual de tradução):")
    foreach ($family in @("ST", "SCE", "other")) {
        $group = $sceneDataAudit.scene.by_kind.$family
        $report.Add(("  {0}: {1} arquivos / {2} linhas / {3} sinais" -f $family, $group.files, $group.rows, $group.signals))
    }
    foreach ($scene in $sceneDataAudit.scene.top_files) {
        $report.Add(("  {0}: {1}/{2} ({3}%)" -f $scene.file, $scene.signals, $scene.rows, $scene.percent))
    }
    foreach ($line in $textSummary) { $report.Add("  " + $line) }
    if ($sceneSamples.Count -gt 0) {
        $report.Add("Exemplos das cenas:")
        foreach ($line in $sceneSamples) { $report.Add("  " + $line) }
    }
    if ($programSamples.Count -gt 0) {
        $report.Add("Exemplos das tabelas de menus/batalha/sistema:")
        foreach ($line in $programSamples) { $report.Add("  " + $line) }
    }
    $report.Add("")
    $report.Add("TABELAS DE DADOS")
    $report.Add(("Arquivos CSV: {0} | registros: {1} | registros com sinais heurísticos de português: {2}" -f $tableFiles.Count, $dataRowCount, $dataSignalRows))
    foreach ($line in $dataSummary) { $report.Add("  " + $line) }
    $report.Add("Auditoria numérica de caixas/event-items (sem nomes ou descrições):")
    $report.Add(("  field/item-boxes.csv: {0} registros; {1} linhas event_item com ID acima de 72; {2} recompensas efetivas (money=0 e count>0)" -f $sceneDataAudit.item_boxes.rows, $sceneDataAudit.item_boxes.high_event_item_rows.Count, $sceneDataAudit.item_boxes.effective_high_event_item_rows))
    foreach ($item in $sceneDataAudit.item_boxes.high_event_item_rows) {
        $report.Add(("  linha {0}: event item {1}, count {2}, money {3}" -f $item.id, $item.item, $item.count, $item.money))
    }
    $report.Add(("  field/event-items.csv: {0} registros; maior ID {1}; esperado no inventário: 255" -f $sceneDataAudit.event_items.rows, $sceneDataAudit.event_items.max_id))
    if ($dataSamples.Count -gt 0) {
        $report.Add("Exemplos encontrados:")
        foreach ($line in $dataSamples) { $report.Add("  " + $line) }
    }
    $report.Add("")
    $report.Add("FONTES E IMAGENS-TWIN EXPORTADAS")
    $report.Add(("Total selecionado: {0} PNGs e {1} index.txt" -f $textureFiles.Count, $indexFiles.Count))
    foreach ($line in $assetSummary) { $report.Add("  " + $line) }
    $report.Add("")
    $report.Add("PRESENÇA DOS ARQUIVOS NO PACOTE / MAPA DE RECURSOS")
    foreach ($line in $infoSummary) { $report.Add("  " + $line) }
    $report.Add("")
    $report.Add("DUMP DE TEXTURAS DURANTE O JOGO")
    $report.Add("  " + $runtimeSummary)
    $report.Add("")
    $report.Add("SAÍDA DO EXTRATOR")
    foreach ($line in $extractTail) { $report.Add("  " + $line)
    }
    $report.Add("")
    $report.Add("OBSERVAÇÃO")
    $report.Add("Os sinais de português são heurísticos e servem para localizar conteúdo candidato; não medem percentual de tradução.")
    $report.Add("A ausência de uma imagem exportada não prova, por si só, que ela não exista no jogo: pode não ter twin reconhecido ou exigir observação em tempo de execução.")

    $fullReport = $report -join [Environment]::NewLine
    $reportDirectory = Split-Path -Parent $ReportPath
    if (-not [string]::IsNullOrWhiteSpace($reportDirectory) -and -not (Test-Path -LiteralPath $reportDirectory)) {
        [void][IO.Directory]::CreateDirectory($reportDirectory)
    }
    [IO.File]::WriteAllText($ReportPath, $fullReport, [System.Text.UTF8Encoding]::new($true))
    Write-Output $fullReport
    Write-Host ""
    Write-Host "Relatório salvo em: $ReportPath"
    if ($KeepExtractedFiles) {
        Write-Host "Arquivos exportados mantidos em: $tempRoot"
    }
} finally {
    if (-not $KeepExtractedFiles -and (Test-Path -LiteralPath $tempRoot)) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
