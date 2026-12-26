[CmdletBinding()]
param(
    [switch]$SelfTest
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:BootstrapOutcome = 'NOT_STARTED'
$script:ChildRunnerStarted = $false
$script:HttpResponse = $null
$script:HttpStream = $null
$script:MemoryStream = $null
$script:OriginalSecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol

$script:RepositoryRoot = 'C:\Users\Yago\project-zohar-ptbr'
$script:IsoPath = 'C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso'
$script:ExtractorRoot = 'C:\Users\Yago\Xenosaga1PythonExtractor'
$script:BuildRoot = 'D:\Zohar-MediaAudit\zohar-0.4.3-ci154-test\zohar-0.4.3-windows-x86_64'
$script:RuntimeRoot = 'D:\Zohar-MediaAudit\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196'
$script:MainPack = Join-Path $script:RuntimeRoot 'converted\main.zpk'
$script:Profile = Join-Path $script:RuntimeRoot 'runtime-profile'
$script:StageBase = 'D:\Zohar-MediaAudit'

$script:BuildCommit = 'ddaed1f8e8764f416b07f52ca8ae83342e04ec3c'
$script:TyaRemoteUrl = 'https://raw.githubusercontent.com/mYagoSec/project-zohar-ptbr/ddaed1f8e8764f416b07f52ca8ae83342e04ec3c/games/x1/src/ov02/tya_uml.c'

$script:ExpectedRunnerHash = 'fc0adbcbfe82feb953b25b560f9c3b669c745cc5'
$script:ExpectedBridgeHash = 'a85fca3fa9402e4043e191bfc525f1f60de321ce'
$script:ExpectedAdapterHash = 'fb3242375a74b30b9b6e8fda6693351f44b89106'

$script:TyaBuildHash = '657331cfaf3e25513ad4aada63b83fa88041f49b'
$script:TyaKnownHistoricalHash = '5780cac3605f723d6c1f538343e3faed19b08f3f'

$script:SourceSpecs = @(
    [PSCustomObject]@{ RelativePath = 'games\x1\text\ov02.en.txt'; ExpectedHash = 'b67dd83815c9eadd5815d5f2aa598a20acc0a8d7' }
    [PSCustomObject]@{ RelativePath = 'games\x1\src\ov02\task_umn_top_win.c'; ExpectedHash = 'd0aa0c84a58b0ae96d49224456b51c080cec1520' }
    [PSCustomObject]@{ RelativePath = 'games\x1\src\ov02\title_hdd_install.c'; ExpectedHash = 'bd870cd38deb1dbce197ca420b15d588469cdeaf' }
    [PSCustomObject]@{ RelativePath = 'games\x1\src\ov02\tsk_umn_mail_pas.c'; ExpectedHash = '4899b35f0e117b53cd3ff9f75847165f7820e4a9' }
    [PSCustomObject]@{ RelativePath = 'games\x1\src\ov02\tsk_umn_plugin_pas.c'; ExpectedHash = 'eef28eb37f8caa92a982b525cd7f10eb75cbcf86' }
    [PSCustomObject]@{ RelativePath = 'games\x1\src\ov02\tsk_umn_simulation_pas.c'; ExpectedHash = 'b0089485988417ce9124fb96018c9897e40c35ec' }
    [PSCustomObject]@{ RelativePath = 'games\x1\src\ov02\tya_uml.c'; ExpectedHash = '657331cfaf3e25513ad4aada63b83fa88041f49b' }
    [PSCustomObject]@{ RelativePath = 'games\x1\src\ov02\umn_guno_data_base_get.c'; ExpectedHash = '3026d66c7392fd58370c678dfac8e1711f419dea' }
)

function Write-BootstrapProgress {
    param(
        [Parameter(Mandatory = $true)][int]$Percent,
        [Parameter(Mandatory = $true)][string]$Phase
    )

    $bounded = [Math]::Max(0, [Math]::Min(100, $Percent))
    Write-Progress -Id 2 -Activity 'Project Zohar — preparando auditoria OV02' -PercentComplete $bounded -Status ("{0}% | {1} | sem ETA artificial" -f $bounded, $Phase)
}

function Get-GitBlobSha1 {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [byte[]]$Bytes
    )

    $headerText = ('blob {0}' -f $Bytes.Length) + [char]0
    $header = [System.Text.Encoding]::ASCII.GetBytes($headerText)
    [byte[]]$combined = New-Object byte[] ($header.Length + $Bytes.Length)

    [System.Buffer]::BlockCopy($header, 0, $combined, 0, $header.Length)

    if ($Bytes.Length -gt 0) {
        [System.Buffer]::BlockCopy($Bytes, 0, $combined, $header.Length, $Bytes.Length)
    }

    $hasher = [System.Security.Cryptography.SHA1]::Create()
    try {
        $digest = $hasher.ComputeHash($combined)
        return [System.BitConverter]::ToString($digest).Replace('-', '').ToLowerInvariant()
    }
    finally {
        $hasher.Dispose()
    }
}

function Get-GitBlobSha1CandidatesFromFile {
    param([Parameter(Mandatory = $true)][string]$Path)

    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Arquivo não encontrado: $Path"
    }

    $candidates = New-Object 'System.Collections.Generic.List[string]'
    [byte[]]$rawBytes = [System.IO.File]::ReadAllBytes($Path)
    [void]$candidates.Add((Get-GitBlobSha1 -Bytes $rawBytes))

    try {
        $text = [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)
        $crlf = [string][char]13 + [char]10
        $lf = [string][char]10
        $normalized = $text.Replace($crlf, $lf).Replace([string][char]13, $lf)
        [byte[]]$normalizedBytes = [System.Text.UTF8Encoding]::new($false).GetBytes($normalized)
        $normalizedHash = Get-GitBlobSha1 -Bytes $normalizedBytes
        if (-not $candidates.Contains($normalizedHash)) {
            [void]$candidates.Add($normalizedHash)
        }
    }
    catch {
        # Um arquivo que não seja UTF-8 válido ainda tem seu hash bruto conferido.
    }

    return $candidates.ToArray()
}

function Get-GitBlobSha1FromFile {
    param([Parameter(Mandatory = $true)][string]$Path)

    $candidates = @(Get-GitBlobSha1CandidatesFromFile -Path $Path)
    if ($candidates.Count -eq 0) {
        throw "Não foi possível calcular o hash Git: $Path"
    }
    return [string]$candidates[0]
}

function Assert-ExactHash {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Expected,
        [Parameter(Mandatory = $true)][string]$Label
    )

    $candidates = @(Get-GitBlobSha1CandidatesFromFile -Path $Path)
    if ($candidates -notcontains $Expected) {
        throw ("Hash incorreto em {0}. Esperado: {1}; hashes encontrados: {2}" -f $Label, $Expected, ($candidates -join ', '))
    }

    Write-Host ("HASH OK: {0}" -f $Label) -ForegroundColor Green
    return $Expected
}

function Send-BootstrapFailureAlert {
    param([string]$Outcome)

    try {
        if ($Outcome -eq 'CANCELLED') {
            [System.Media.SystemSounds]::Exclamation.Play()
        }
        else {
            [System.Media.SystemSounds]::Hand.Play()
        }
    }
    catch {
        try { [Console]::Beep(500, 650) } catch { }
    }

    try {
        Add-Type -AssemblyName System.Windows.Forms
        Add-Type -AssemblyName System.Drawing

        $notifyIcon = New-Object System.Windows.Forms.NotifyIcon
        try {
            $notifyIcon.Icon = [System.Drawing.SystemIcons]::Error
            $notifyIcon.Visible = $true
            $notifyIcon.BalloonTipTitle = 'Project Zohar — preparação OV02'
            if ($Outcome -eq 'CANCELLED') {
                $notifyIcon.BalloonTipText = 'Preparação cancelada antes do início da auditoria.'
            }
            else {
                $notifyIcon.BalloonTipText = 'A preparação falhou antes do início da auditoria. Confira o PowerShell.'
            }
            $notifyIcon.ShowBalloonTip(2500)
            Start-Sleep -Milliseconds 1200
        }
        finally {
            $notifyIcon.Visible = $false
            $notifyIcon.Dispose()
        }
    }
    catch {
        # A notificação pode ser bloqueada pelo Windows; o som já foi tentado separadamente.
    }
}

function Get-RemoteFileBytes {
    param([Parameter(Mandatory = $true)][string]$Url)

    $request = [System.Net.HttpWebRequest]::Create($Url)
    $request.Method = 'GET'
    $request.UserAgent = 'Project-Zohar-OV02-Audit/1.0'
    $request.Timeout = 60000
    $request.ReadWriteTimeout = 60000
    $request.KeepAlive = $false

    $script:HttpResponse = $request.GetResponse()
    $script:HttpStream = $script:HttpResponse.GetResponseStream()
    $script:MemoryStream = New-Object System.IO.MemoryStream

    $expectedLength = $script:HttpResponse.ContentLength
    $buffer = New-Object byte[] 32768
    [long]$received = 0

    while (($read = $script:HttpStream.Read($buffer, 0, $buffer.Length)) -gt 0) {
        $script:MemoryStream.Write($buffer, 0, $read)
        $received += $read

        if ($expectedLength -gt 0) {
            $downloadPercent = [int][Math]::Floor(($received * 100.0) / $expectedLength)
            $overallPercent = 55 + [int][Math]::Floor([Math]::Min(100, $downloadPercent) * 0.15)
            Write-BootstrapProgress -Percent $overallPercent -Phase ("Baixando tya_uml.c da CI #154: {0:N0}/{1:N0} bytes" -f $received, $expectedLength)
        }
        else {
            Write-BootstrapProgress -Percent 56 -Phase ("Baixando tya_uml.c da CI #154: {0:N0} bytes; servidor não informou o tamanho total" -f $received)
        }
    }

    return ,$script:MemoryStream.ToArray()
}

function Invoke-BootstrapSelfTest {
    [byte[]]$emptyBytes = New-Object byte[] 0
    [byte[]]$abcBytes = [System.Text.Encoding]::ASCII.GetBytes('abc')

    $emptyHash = Get-GitBlobSha1 -Bytes $emptyBytes
    $abcHash = Get-GitBlobSha1 -Bytes $abcBytes

    if ($emptyHash -ne 'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391') {
        throw "Git blob self-test failed for empty content: $emptyHash"
    }

    if ($abcHash -ne 'f2ba8f84ab5c1bce84a7b441cb1959cfc7093b7f') {
        throw "Git blob self-test failed for abc: $abcHash"
    }

    if ($script:SourceSpecs.Count -ne 8) {
        throw "Expected eight staged OV02 files, found $($script:SourceSpecs.Count)"
    }

    $tyaSpec = @($script:SourceSpecs | Where-Object { $_.RelativePath -like '*\tya_uml.c' })
    if ($tyaSpec.Count -ne 1 -or $tyaSpec[0].ExpectedHash -ne $script:TyaBuildHash) {
        throw 'The CI #154 tya_uml.c source specification is inconsistent.'
    }

    if ($script:TyaKnownHistoricalHash -eq $script:TyaBuildHash) {
        throw 'The historical and CI #154 tya_uml.c hashes must remain distinct.'
    }

    Write-Host 'OV02_BOOTSTRAP_SELF_TEST: PASS' -ForegroundColor Green
}

if ($SelfTest) {
    Invoke-BootstrapSelfTest
    return
}

$stageRoot = $null
$workRoot = $null

try {
    Write-BootstrapProgress -Percent 5 -Phase 'Validando pastas e arquivos-base'

    if (-not (Test-Path -LiteralPath $script:StageBase -PathType Container)) {
        throw "Pasta de trabalho não encontrada: $script:StageBase"
    }

    if (-not (Test-Path -LiteralPath $script:RepositoryRoot -PathType Container)) {
        throw "Checkout local não encontrado: $script:RepositoryRoot"
    }

    foreach ($path in @(
        $script:IsoPath,
        (Join-Path $script:ExtractorRoot 'txfam_ovl.py'),
        (Join-Path $script:ExtractorRoot 'txcodec.py'),
        (Join-Path $script:ExtractorRoot 'ovltext.py'),
        (Join-Path $script:ExtractorRoot 'iso9660.py'),
        (Join-Path $script:ExtractorRoot 'chains.py'),
        (Join-Path $script:ExtractorRoot 'toc.py'),
        (Join-Path $script:ExtractorRoot 'arx.py'),
        (Join-Path $script:BuildRoot 'zmod.exe'),
        (Join-Path $script:BuildRoot 'x1.project.zpk'),
        $script:MainPack,
        (Join-Path (Split-Path -Parent $script:MainPack) 'render.zpk')
    )) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
            throw "Pré-requisito não encontrado: $path"
        }
    }

    if (-not (Test-Path -LiteralPath $script:Profile -PathType Container)) {
        throw "Perfil isolado não encontrado: $($script:Profile)"
    }

    $runnerScript = Join-Path $PSScriptRoot 'x1_ov02_local_audit.ps1'
    $bridgeScript = Join-Path $PSScriptRoot 'x1_ovl_table_bridge.py'
    $adapterScript = Join-Path $PSScriptRoot 'x1_text_import_adapter.py'

    Write-BootstrapProgress -Percent 15 -Phase 'Validando os três scripts locais do runner'

    [void](Assert-ExactHash -Path $runnerScript -Expected $script:ExpectedRunnerHash -Label 'OV02 runner')
    [void](Assert-ExactHash -Path $bridgeScript -Expected $script:ExpectedBridgeHash -Label 'OV02 bridge')
    [void](Assert-ExactHash -Path $adapterScript -Expected $script:ExpectedAdapterHash -Label 'Text import adapter')

    Write-BootstrapProgress -Percent 25 -Phase 'Validando as sete fontes locais e a proveniência de tya_uml.c'

    $tyaRelativePath = 'games\x1\src\ov02\tya_uml.c'
    $localTyaPath = Join-Path $script:RepositoryRoot $tyaRelativePath
    $localTyaHashes = @(Get-GitBlobSha1CandidatesFromFile -Path $localTyaPath)

    if ($localTyaHashes -contains $script:TyaBuildHash) {
        $localTyaHash = $script:TyaBuildHash
    }
    elseif ($localTyaHashes -contains $script:TyaKnownHistoricalHash) {
        $localTyaHash = $script:TyaKnownHistoricalHash
    }
    else {
        $localTyaHash = $localTyaHashes -join ', '
    }

    if ($localTyaHash -ne $script:TyaBuildHash -and $localTyaHash -ne $script:TyaKnownHistoricalHash) {
        throw ((
            "tya_uml.c tem uma versão não reconhecida. Esperado o arquivo CI #154 ({0}) " +
            "ou a versão histórica comprovada ({1}); encontrado: {2}. Nada foi sobrescrito."
        ) -f $script:TyaBuildHash, $script:TyaKnownHistoricalHash, $localTyaHash)
    }

    if ($localTyaHash -eq $script:TyaKnownHistoricalHash) {
        Write-Host 'tya_uml.c local: versão histórica legítima do commit fa8b0e80; será preservada.' -ForegroundColor Yellow
    }
    else {
        Write-Host 'tya_uml.c local: já corresponde ao código-fonte da CI #154.' -ForegroundColor Green
    }

    foreach ($spec in $script:SourceSpecs) {
        $localPath = Join-Path $script:RepositoryRoot $spec.RelativePath

        if ($spec.RelativePath -ieq $tyaRelativePath) {
            continue
        }

        [void](Assert-ExactHash -Path $localPath -Expected $spec.ExpectedHash -Label $spec.RelativePath)
    }

    $pythonCommand = Get-Command python -ErrorAction Stop
    $pythonCheck = & $pythonCommand.Source -c "import sys; print(sys.version); raise SystemExit(0 if sys.version_info >= (3,9) else 1)"
    if ($LASTEXITCODE -ne 0) {
        throw 'Python 3.9 ou superior não está disponível.'
    }
    Write-Host ("Python detectado: {0}" -f (($pythonCheck | Out-String).Trim()))

    $powerShellExe = Join-Path $PSHOME 'powershell.exe'
    if (-not (Test-Path -LiteralPath $powerShellExe -PathType Leaf)) {
        throw "Windows PowerShell não encontrado: $powerShellExe"
    }

    $runId = '{0}-{1}' -f (Get-Date -Format 'yyyyMMdd-HHmmss'), ([Guid]::NewGuid().ToString('N').Substring(0, 8))
    $stageRoot = Join-Path $script:StageBase ("_ov02-ci154-source-staging-{0}" -f $runId)
    $workRoot = Join-Path $script:StageBase ("x1-ov02-local-audit-ci154-{0}" -f $runId)

    if ((Test-Path -LiteralPath $stageRoot) -or (Test-Path -LiteralPath $workRoot)) {
        throw 'Colisão inesperada de diretório temporário. Nenhuma pasta existente será reutilizada.'
    }

    Write-BootstrapProgress -Percent 35 -Phase 'Criando staging isolado; o checkout original permanecerá intacto'

    [void][System.IO.Directory]::CreateDirectory($stageRoot)

    foreach ($spec in $script:SourceSpecs) {
        if ($spec.RelativePath -ieq $tyaRelativePath) {
            continue
        }

        $sourcePath = Join-Path $script:RepositoryRoot $spec.RelativePath
        $destinationPath = Join-Path $stageRoot $spec.RelativePath
        $destinationDirectory = Split-Path -Parent $destinationPath

        [void][System.IO.Directory]::CreateDirectory($destinationDirectory)
        [System.IO.File]::Copy($sourcePath, $destinationPath, $false)
    }

    Write-BootstrapProgress -Percent 55 -Phase 'Obtendo a versão de tya_uml.c que corresponde ao BuildRoot CI #154'

    $tyaDestination = Join-Path $stageRoot $tyaRelativePath
    [void][System.IO.Directory]::CreateDirectory((Split-Path -Parent $tyaDestination))

    if ($localTyaHash -eq $script:TyaBuildHash) {
        [System.IO.File]::Copy($localTyaPath, $tyaDestination, $false)
    }
    else {
        [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.SecurityProtocolType]::Tls12
        [byte[]]$remoteBytes = Get-RemoteFileBytes -Url $script:TyaRemoteUrl
        $remoteHash = Get-GitBlobSha1 -Bytes $remoteBytes

        if ($remoteHash -ne $script:TyaBuildHash) {
            throw ((
                "O download de tya_uml.c não passou na validação. Esperado: {0}; encontrado: {1}. " +
                "O arquivo não será gravado no staging."
            ) -f $script:TyaBuildHash, $remoteHash)
        }

        [System.IO.File]::WriteAllBytes($tyaDestination, $remoteBytes)
    }

    Write-BootstrapProgress -Percent 80 -Phase 'Validando os oito arquivos do staging contra o commit de build'

    foreach ($spec in $script:SourceSpecs) {
        $stagedPath = Join-Path $stageRoot $spec.RelativePath
        [void](Assert-ExactHash -Path $stagedPath -Expected $spec.ExpectedHash -Label ("STAGING " + $spec.RelativePath))
    }

    Write-Host ''
    Write-Host ("SOURCE_STAGING_ROOT: {0}" -f $stageRoot) -ForegroundColor Cyan
    Write-Host ("BUILD_SOURCE_COMMIT: {0}" -f $script:BuildCommit)
    Write-Host ("LOCAL_TYA_UML_HASH: {0}" -f $localTyaHash)
    Write-Host ("STAGED_TYA_UML_HASH: {0}" -f (Get-GitBlobSha1FromFile -Path $tyaDestination))
    Write-Host 'CHECKOUT_MODIFIED: NO'
    Write-Host 'ISO_OR_PACK_MODIFIED: NO'

    Write-BootstrapProgress -Percent 90 -Phase 'Staging validado; iniciando runner em um processo PowerShell isolado'

    $childArguments = @(
        '-NoLogo',
        '-NoProfile',
        '-ExecutionPolicy',
        'Bypass',
        '-File',
        $runnerScript,
        '-IsoPath',
        $script:IsoPath,
        '-ExtractorRoot',
        $script:ExtractorRoot,
        '-BuildRoot',
        $script:BuildRoot,
        '-MainPack',
        $script:MainPack,
        '-Profile',
        $script:Profile,
        '-WorkRoot',
        $workRoot,
        '-RepositoryRoot',
        $stageRoot
    )

    $script:ChildRunnerStarted = $true
    & $powerShellExe @childArguments
    $childExitCode = $LASTEXITCODE

    if ($childExitCode -ne 0) {
        throw "O runner terminou com código $childExitCode. Consulte somente os indicadores agregados exibidos pelo runner."
    }

    $script:BootstrapOutcome = 'SUCCESS'
    Write-Host ''
    Write-Host 'OV02_BOOTSTRAP_AND_AUDIT_LAUNCH: SUCCESS' -ForegroundColor Green
    Write-Host ("SOURCE_STAGING_ROOT: {0}" -f $stageRoot)
    Write-Host ("AUDIT_WORK_ROOT: {0}" -f $workRoot)
}
catch {
    $script:BootstrapOutcome = 'FAILED'

    if ($_.Exception -is [System.Management.Automation.PipelineStoppedException] -or
        $_.Exception -is [System.OperationCanceledException]) {
        $script:BootstrapOutcome = 'CANCELLED'
    }

    Write-Host ''
    Write-Host ("OV02_BOOTSTRAP_{0}: {1}" -f $script:BootstrapOutcome, $_.Exception.Message) -ForegroundColor Red

    if ($stageRoot -and (Test-Path -LiteralPath $stageRoot -PathType Container)) {
        Write-Host ("SOURCE_STAGING_ROOT_RETAINED: {0}" -f $stageRoot) -ForegroundColor Yellow
    }

    throw
}
finally {
    if ($script:HttpStream) { $script:HttpStream.Dispose() }
    if ($script:MemoryStream) { $script:MemoryStream.Dispose() }
    if ($script:HttpResponse) { $script:HttpResponse.Dispose() }

    [System.Net.ServicePointManager]::SecurityProtocol = $script:OriginalSecurityProtocol
    Write-Progress -Id 2 -Activity 'Project Zohar — preparando auditoria OV02' -Completed

    if (-not $script:ChildRunnerStarted -and
        $script:BootstrapOutcome -ne 'SUCCESS' -and
        $script:BootstrapOutcome -ne 'NOT_STARTED') {
        Send-BootstrapFailureAlert -Outcome $script:BootstrapOutcome
    }
}
