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

    [string]$CoverageLedgerPath = (Join-Path $env:TEMP ("x1-ptbr-text-coverage-ledger-" + [guid]::NewGuid().ToString("N") + ".json")),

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
if (Test-Path -LiteralPath $CoverageLedgerPath) {
    throw "O ledger de cobertura já existe; escolha um caminho novo para não sobrescrever um resultado anterior: $CoverageLedgerPath"
}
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
    "data/tanaka/CASINO.res",
    "data/umn/*.uml",
    "data/umn/header.lst",
    "data/umn/dbheader.lst",
    "data/umn/event*.txt",
    "data/endou/umn/umntxt.bin",
    "data/endou/umn/histree.bin",

    "data/font0.tex",
    "data/font1.tex",

    # Every UI texture family with a registered Episode I twin, including the
    # dynamic Network Casino sheets and monitor display sheets.
    "data/endou/cfwin.xtx",
    "data/endou/menu01.xtx",
    "data/endou/menu02.xtx",
    "data/endou/umn/umn00.xtx",
    "data/yajima/title_obj.xtx",
    "data/yajima/cf_rader00.xtx",
    "data/yamamoto/stat/stat.xtx",
    "data/yamamoto/stat/manu.xtx",
    "data/yamamoto/stat/cur.xtx",
    "data/tanaka/*.xtx",
    "data/texture/fm*.xtx"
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

    # The terminal's page pictures are JPEGs embedded in UML files, not texture twins.
    # Export only those page files and the standalone title JPEG as raw data, to a separate
    # temporary tree. The companion Python audit records metadata/hashes only, never pixels/text.
    $pageRawRoot = Join-Path $tempRoot "terminal-page-raw"
    $rawExtractArgs = @("extract") + $commonArgs + @(
        $pageRawRoot,
        "data/umn/*.uml",
        "data/**.jpg",
        "data/**.jpeg",
        "--raw",
        "--quiet"
    )
    $rawExtractOutput = @(& $resolvedZmod @rawExtractArgs 2>&1)
    $rawExtractExit = $LASTEXITCODE
    if ($rawExtractExit -ne 0) {
        $details = ($rawExtractOutput | ForEach-Object { "$_" }) -join [Environment]::NewLine
        throw ("zmod raw page-image extract terminou com código $rawExtractExit." + [Environment]::NewLine + $details)
    }

    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $pythonCommand) {
        throw "Python 3.9+ é necessário para a auditoria estrutural das imagens do terminal."
    }
    python -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)"
    if ($LASTEXITCODE -ne 0) {
        throw "Python 3.9 ou superior é necessário."
    }

    $pageImageAuditScript = Join-Path $PSScriptRoot "x1_uml_image_audit.py"
    $pageImageAuditPath = Join-Path ([IO.Path]::GetTempPath()) (
        "x1-uml-image-ledger-" + [guid]::NewGuid().ToString("N") + ".json"
    )
    $pageImageAuditError = Join-Path $tempRoot "uml-image-audit.stderr.txt"
    & $pythonCommand.Source $pageImageAuditScript --root $pageRawRoot > $pageImageAuditPath 2> $pageImageAuditError
    $pageImageAuditExit = $LASTEXITCODE
    if ($pageImageAuditExit -ne 0 -or -not (Test-Path -LiteralPath $pageImageAuditPath -PathType Leaf)) {
        $details = ""
        if (Test-Path -LiteralPath $pageImageAuditError) {
            $details = Get-Content -LiteralPath $pageImageAuditError -Raw
        }
        throw ("Auditoria das imagens UML falhou ({0}). {1}" -f $pageImageAuditExit, $details)
    }
    $pageImageAudit = Get-Content -LiteralPath $pageImageAuditPath -Raw -Encoding UTF8 | ConvertFrom-Json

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
    $casinoPrizeRows = 0
    $casinoOfferRows = 0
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
        $portableRelative = $relative -replace '\\', '/'
        if ($portableRelative -eq "minigames/casino-prizes.csv") {
            $casinoPrizeRows = $rows.Count
        } elseif ($portableRelative -eq "minigames/casino-offers.csv") {
            $casinoOfferRows = $rows.Count
        }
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
    & $pythonCommand.Source $auditScript --root $tempRoot --pattern $ptPattern.ToString() --ledger-out $CoverageLedgerPath > $auditJsonPath 2> $auditErrorPath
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
    if ([int]$sceneDataAudit.program_text_catalog.files -ne ($textFiles.Count - $sceneFiles) -or
        [int]$sceneDataAudit.program_text_catalog.rows -ne $programRows -or
        [int]$sceneDataAudit.program_text_catalog.signals -ne $programSignalRows) {
        throw "Program text catalog counters disagree with the PowerShell diagnostic. Do not trust the ID ledger until this is resolved."
    }
    if (-not (Test-Path -LiteralPath $CoverageLedgerPath -PathType Leaf) -or
        [string]$sceneDataAudit.coverage_ledger.path -ne [IO.Path]::GetFullPath($CoverageLedgerPath) -or
        [bool]$sceneDataAudit.coverage_ledger.includes_text_values) {
        throw "The ID-only text coverage ledger was not written to the expected local path or contains unexpected content."
    }

    $textureFiles = @()
    $indexFiles = @()
    if (Test-Path -LiteralPath $textureRoot) {
        $textureFiles = @(Get-ChildItem -LiteralPath $textureRoot -Recurse -File -Filter "*.png")
        $indexFiles = @(Get-ChildItem -LiteralPath $textureRoot -Recurse -File -Filter "index.txt")
    }

    $assetSummary = New-Object System.Collections.Generic.List[string]
    $assetDirectories = @()
    if (Test-Path -LiteralPath $textureRoot) {
        $assetDirectories = @(Get-ChildItem -LiteralPath $textureRoot -Recurse -Directory |
            Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName "index.txt") } |
            Sort-Object FullName)
    }
    foreach ($folder in $assetDirectories) {
        $relative = $folder.FullName.Substring($textureRoot.Length).TrimStart([IO.Path]::DirectorySeparatorChar)
        $pngs = @(Get-ChildItem -LiteralPath $folder.FullName -File -Filter "*.png")
        $index = Join-Path $folder.FullName "index.txt"
        $indexLines = @(Get-Content -LiteralPath $index).Count
        $assetSummary.Add(("{0}: {1} imagens, {2} entradas no index" -f $relative, $pngs.Count, $indexLines))
    }

    $expectedTextureAssets = @(
        "data/font0.tex", "data/font1.tex",
        "data/endou/cfwin.xtx", "data/endou/menu01.xtx", "data/endou/menu02.xtx",
        "data/endou/umn/umn00.xtx",
        "data/yajima/title_obj.xtx", "data/yajima/cf_rader00.xtx",
        "data/yamamoto/stat/stat.xtx", "data/yamamoto/stat/manu.xtx", "data/yamamoto/stat/cur.xtx"
    )
    $missingAssetFolders = New-Object System.Collections.Generic.List[string]
    foreach ($asset in $expectedTextureAssets) {
        $relative = $asset.Substring(5).Replace("/", [IO.Path]::DirectorySeparatorChar)
        $folder = Join-Path (Join-Path $textureRoot "data") $relative
        if (-not (Test-Path -LiteralPath $folder -PathType Container)) {
            $missingAssetFolders.Add($asset)
        }
    }

    $infoSummary = New-Object System.Collections.Generic.List[string]
    $infoPaths = @(
        "data/font0.tex", "data/font1.tex",
        "data/endou/cfwin.xtx", "data/endou/menu01.xtx", "data/endou/menu02.xtx",
        "data/endou/umn/umn00.xtx",
        "data/yajima/title_obj.xtx", "data/yajima/cf_rader00.xtx",
        "data/yamamoto/stat/stat.xtx", "data/yamamoto/stat/manu.xtx", "data/yamamoto/stat/cur.xtx",
        "data/tanaka/CASINO.res",
        "text/main.en.txt", "text/ov01.en.txt", "data/title.jpg"
    )
    foreach ($gamePath in $infoPaths) {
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
    $report.Add("Exportados: tabelas de texto/dados, fontes, famílias completas de texturas de interface com twin e metadados das imagens JPEG do terminal.")
    $report.Add("Os únicos arquivos brutos exportados nesta auditoria são páginas UML do terminal e data/title.jpg; ISO e executáveis não são copiados.")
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
    $programTextAudit = $sceneDataAudit.program_text_catalog
    $report.Add("")
    $report.Add("TABELAS DE TEXTO DO PROGRAMA")
    $report.Add(("Arquivos CSV: {0}/{1} esperados; linhas: {2}; células não vazias: {3}; sinais PT-BR: {4}" -f $programTextAudit.files, $programTextAudit.expected_tables, $programTextAudit.rows, $programTextAudit.nonempty_cells, $programTextAudit.signals))
    foreach ($programTable in $programTextAudit.by_table.PSObject.Properties) {
        $tableStats = $programTable.Value
        $report.Add(("  {0}: {1} linhas; {2} com sinais PT-BR" -f $programTable.Name, $tableStats.rows, $tableStats.signals))
    }
    foreach ($missingProgramTable in @($programTextAudit.missing_expected)) {
        $report.Add(("  FALTA EXPORTAR: text/{0}" -f $missingProgramTable))
    }
    foreach ($extraProgramTable in @($programTextAudit.extra_tables)) {
        $report.Add(("  TABELA ADICIONAL MAPEADA: text/{0}" -f $extraProgramTable))
    }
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
    $report.Add(("Network Casino: {0}/51 prêmios e {1}/4 ofertas extraídos" -f $casinoPrizeRows, $casinoOfferRows))
    if ($casinoPrizeRows -ne 51 -or $casinoOfferRows -ne 4) {
        $report.Add("  AVISO: esperado exatamente 51 prêmios e quatro ofertas; confira se CASINO.res existe e se esta versão do extrator exporta as duas tabelas.")
    }
    foreach ($line in $dataSummary) { $report.Add("  " + $line) }
    $humanTextAudit = $sceneDataAudit.human_text_tables
    $report.Add("")
    $report.Add("CAMPOS DE TEXTO EDITÁVEIS DAS TABELAS BINÁRIAS")
    $report.Add(("Tabelas reconhecidas: {0}/{1}; células não vazias: {2}; sinais PT-BR: {3}" -f $humanTextAudit.available_tables, $humanTextAudit.expected_tables, $humanTextAudit.nonempty_cells, $humanTextAudit.signals))
    foreach ($tableProperty in $humanTextAudit.by_table.PSObject.Properties) {
        $fieldDetails = @(
            foreach ($fieldProperty in $tableProperty.Value.fields.PSObject.Properties) {
                "{0}: {1}/{2}" -f $fieldProperty.Name, $fieldProperty.Value.signals, $fieldProperty.Value.nonempty
            }
        ) -join "; "
        $report.Add(("  {0}: {1} registros; {2}" -f $tableProperty.Name, $tableProperty.Value.rows, $fieldDetails))
    }
    foreach ($missingTable in @($humanTextAudit.missing_tables)) {
        $report.Add(("  FALTA EXPORTAR: {0}" -f $missingTable))
    }
    $report.Add("Ledger ID-only v3: cenas, program_text_tables (oito catálogos do programa) e tabelas de texto de dados; todos os row_ids e signal_ids separados; sem valores de texto: $CoverageLedgerPath")
    $report.Add("Os sinais de PT-BR são heurísticos: cada ID é candidato para revisão, não prova automática de tradução.")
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
    $report.Add("FONTES E IMAGENS-TWIN DA INTERFACE")
    $report.Add(("Total: {0} PNGs, {1} index.txt e {2} conjuntos exportados" -f $textureFiles.Count, $indexFiles.Count, $assetDirectories.Count))
    foreach ($line in $assetSummary) { $report.Add("  " + $line) }
    if ($missingAssetFolders.Count -gt 0) {
        $report.Add("Conjuntos esperados sem pasta de imagens:")
        foreach ($asset in $missingAssetFolders) { $report.Add("  " + $asset) }
    }
    $report.Add("")
    $report.Add("IMAGENS JPEG INCORPORADAS NAS PÁGINAS DO TERMINAL")
    $report.Add(("Páginas UML encontradas: {0}; válidas: {1}; com imagens: {2}" -f $pageImageAudit.pages_found, $pageImageAudit.pages_valid, $pageImageAudit.pages_with_pictures))
    $report.Add(("Slots referenciados: {0}; imagens válidas: {1}; hashes únicos: {2}; bytes de imagens referenciadas: {3}" -f $pageImageAudit.picture_slots_referenced, $pageImageAudit.picture_references_valid, $pageImageAudit.unique_picture_hashes, $pageImageAudit.referenced_picture_bytes))
    $report.Add(("JPEGs avulsos: {0}; problemas estruturais: {1}" -f $pageImageAudit.standalone_images.Count, $pageImageAudit.issues.Count))
    $report.Add("Ledger seguro (só caminhos/slots/dimensões/tamanhos/SHA-256, sem texto ou pixels): $pageImageAuditPath")
    foreach ($issue in @($pageImageAudit.issues | Select-Object -First 20)) {
        $report.Add(("  {0} slot {1}: {2}" -f $issue.file, $issue.slot, $issue.problem))
    }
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
    $report.Add("As texturas exportadas cobrem as famílias de interface reconhecidas pelo hook de Episode I (menus, terminal, radar, batalha, casino, monitor e fontes), não todas as texturas do mundo.")
    $report.Add("As páginas UML também foram examinadas pelos offsets reais dos 8 slots de JPEG; o ledger contém metadados e hashes, nunca as imagens ou textos.")
    $report.Add("A ausência de uma imagem-twin não prova que ela não exista no jogo: pode ser um JPEG/raw asset, estar dentro de outro container ou exigir observação em tempo de execução.")

    $fullReport = $report -join [Environment]::NewLine
    $reportDirectory = Split-Path -Parent $ReportPath
    if (-not [string]::IsNullOrWhiteSpace($reportDirectory) -and -not (Test-Path -LiteralPath $reportDirectory)) {
        [void][IO.Directory]::CreateDirectory($reportDirectory)
    }
    [IO.File]::WriteAllText($ReportPath, $fullReport, [System.Text.UTF8Encoding]::new($true))
    Write-Output $fullReport
    Write-Host ""
    Write-Host "Relatório salvo em: $ReportPath"
    Write-Host "Ledger de imagens UML (metadados apenas): $pageImageAuditPath"
    Write-Host "Ledger de cobertura textual ID-only (sem valores de texto): $CoverageLedgerPath"
    if ($KeepExtractedFiles) {
        Write-Host "Arquivos exportados mantidos em: $tempRoot"
    } else {
        Write-Host "O ledger JSON permanece em %TEMP% mesmo quando os arquivos extraídos são removidos."
    }
} finally {
    if (-not $KeepExtractedFiles -and (Test-Path -LiteralPath $tempRoot)) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
