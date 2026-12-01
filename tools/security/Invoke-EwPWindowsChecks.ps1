# Focused private checks for the Windows security candidate. No downloads or real keys.
[CmdletBinding(DefaultParameterSetName='Installed')]
param(
    [Parameter(Mandatory=$true,ParameterSetName='Installed')][string]$InstallRoot,
    [Parameter(Mandatory=$true,ParameterSetName='SetupOnly')][switch]$SetupOnly,
    [string]$ReportDirectory = (Join-Path ([Environment]::GetFolderPath('Desktop')) 'EwP-Windows-tests-0.26.5'),
    [ValidateRange(0,1800)][int]$ObserveSeconds = 0,
    [switch]$TestLocalWorkflow,
    [switch]$TestCredentialStore
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
New-Item -ItemType Directory -Path $ReportDirectory -Force | Out-Null
$reportRoot=(Resolve-Path -LiteralPath $ReportDirectory).Path
$template=Join-Path $PSScriptRoot 'WYNIKI-RECZNE.txt'
$manual=Join-Path $reportRoot 'WYNIKI-RECZNE.txt'
if (!(Test-Path -LiteralPath $manual) -and (Test-Path -LiteralPath $template)) {Copy-Item -LiteralPath $template -Destination $manual}
$summary=@{version='0.26.5';recordedUtc=(Get-Date).ToUniversalTime().ToString('o');privateReports=$true;changesWindowsSettings=$false;paidCalls=$false}
$failed=$false
try {
    $packetRoot=Split-Path -Parent $PSScriptRoot
    $manifest=Join-Path $packetRoot 'SHA256SUMS.txt'
    if (!(Test-Path -LiteralPath $manifest -PathType Leaf)) {throw 'Extract the complete test package with its SHA256SUMS.txt.'}
    foreach ($line in Get-Content -LiteralPath $manifest) {
        if ($line -notmatch '^([a-f0-9]{64})  (.+)$') {throw 'Invalid packet digest entry.'}
        $expected=$Matches[1];$relative=$Matches[2]
        $path=[IO.Path]::GetFullPath((Join-Path $packetRoot $relative))
        if (!$path.StartsWith($packetRoot.TrimEnd('\')+'\',[StringComparison]::OrdinalIgnoreCase) -or
            ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'Invalid packet member.'}
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {throw 'Packet checksum mismatch. Extract a fresh copy.'}
    }
    $summary.packetDigestsVerified=$true
    # Parse the actual scripts using the owner's actual PowerShell engine before running them.
    $parsing=@()
    foreach ($script in @(Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.ps1' -File)) {
        $parseTokens=$null; $parseErrors=$null
        [System.Management.Automation.Language.Parser]::ParseFile($script.FullName,[ref]$parseTokens,[ref]$parseErrors) | Out-Null
        $parsing+=@{file=$script.Name;errorCount=@($parseErrors).Count}
        if (@($parseErrors).Count -gt 0) {throw 'PowerShell parser reported an error.'}
    }
    $summary.scriptParsing=$parsing
    $summary.powerShellVersion=$PSVersionTable.PSVersion.ToString()
    $summary.windowsVersion=[Environment]::OSVersion.Version.ToString()
    $summary.graphics=@(Get-CimInstance Win32_VideoController -Property Name,DriverVersion | ForEach-Object {@{name=$_.Name;driverVersion=$_.DriverVersion}})
    if ($SetupOnly) {
        $installer=Join-Path (Split-Path -Parent $PSScriptRoot) 'EwP-Setup-0.26.5.exe'
        if (!(Test-Path -LiteralPath $installer -PathType Leaf)) {throw 'Extract the complete test package before this check.'}
        $report=Join-Path $reportRoot ('EwP-setup-selftest-'+$stamp+'.json')
        $start=[Diagnostics.ProcessStartInfo]::new()
        $start.FileName=$installer
        $start.UseShellExecute=$false
        $start.Arguments='--self-test --self-test-report "'+$report+'"'
        Write-Host 'Installer self-test: temporary windows may appear; let them finish.'
        $process=[Diagnostics.Process]::Start($start)
        try {
            if (!$process.WaitForExit(180000)) {$process.Kill(); throw 'Installer self-test timed out.'}
            $summary.installerSelfTestExitCode=$process.ExitCode
            if ($process.ExitCode -ne 0) {
                $failed=$true
                Write-Host 'Installer self-test: FAIL. Keep the results ZIP; stop here and send it for review.' -ForegroundColor Red
            } else {
                Write-Host 'Installer self-test: PASS.' -ForegroundColor Green
            }
        } finally {$process.Dispose()}
    } else {
        $root=(Resolve-Path -LiteralPath $InstallRoot).Path.TrimEnd('\')
        $state=Get-Content -LiteralPath (Join-Path $root 'installation.json') -Raw | ConvertFrom-Json
        if ($state.kind -ne 'ewp-transcripts-managed-v1' -or $state.root -ne $root -or $state.active -notmatch '^versions[\\/][a-zA-Z0-9.\-]+$') {throw 'Invalid managed installation.'}
        $release=Join-Path $root $state.active
        foreach ($path in @((Join-Path $root 'versions'),$release,(Join-Path $release 'app'))) {
            if ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked release is not allowed.'}
        }
        $app=Join-Path $release 'app'
        $summary.bundledLibraryVersions=@(Get-ChildItem -LiteralPath (Join-Path $app '.venv\Lib\site-packages\torch\lib') -File -ErrorAction SilentlyContinue | Where-Object {
            $_.Name -match '^(cudart|cublas|cudnn).*\.dll$'
        } | ForEach-Object {@{file=$_.Name;version=$_.VersionInfo.FileVersion}})
        $python=Join-Path $app '.venv\Scripts\python.exe'
        if (!(Test-Path -LiteralPath $python -PathType Leaf)) {throw 'Active app interpreter not found.'}
        # Match the native host's per-OS-user state key. SID/path never enter the report.
        $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
        $sha=[Security.Cryptography.SHA256]::Create()
        try {$key=[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($root.ToUpperInvariant()+'|'+$sid))).Replace('-','')}
        finally {$sha.Dispose()}
        $environment=@{
            EWP_TEST_DESKTOP_STATE=(Join-Path $env:LOCALAPPDATA ('EwPTranscriptsState\desktop\'+$key));
            EWP_FFMPEG_PREFIX=(Join-Path $root 'runtime\ffmpeg-7');
            EWP_INSTALL_ROOT=$root; EWP_LOCAL_ACCELERATOR=$state.local_accelerator;
            PYTHONIOENCODING='utf-8'; PATH=((Join-Path $root 'runtime\ffmpeg-7\bin')+';'+$env:PATH)
        }
        $previous=@{}
        foreach ($name in $environment.Keys) {$previous[$name]=[Environment]::GetEnvironmentVariable($name,'Process');[Environment]::SetEnvironmentVariable($name,$environment[$name],'Process')}
        try {
            $report=Join-Path $reportRoot ('EwP-native-check-'+$stamp+'.json')
            $probeArgs=@('-I',(Join-Path $PSScriptRoot 'windows_probe.py'),'--root',$root,'--report',$report,'--expected-version','0.26.5')
            if ($TestLocalWorkflow) {$probeArgs+='--test-local-workflow'}
            Write-Host 'Collecting candidate/native metadata and checking synthetic local media.'
            & $python @probeArgs
            $summary.nativeProbeExitCode=$LASTEXITCODE
            if ($LASTEXITCODE -ne 0) {$failed=$true}
        } finally {
            foreach ($name in $previous.Keys) {[Environment]::SetEnvironmentVariable($name,$previous[$name],'Process')}
        }
        if ($ObserveSeconds -gt 0) {Write-Host 'Now start the local transcription in EwP. Sampling includes owned WebView2 children; no firewall changes.'}
        $privacyArgs=@{InstallRoot=$root;ReportDirectory=$reportRoot;ObserveSeconds=$ObserveSeconds;TestCredentialStore=$TestCredentialStore}
        & (Join-Path $PSScriptRoot 'Measure-EwPPrivacy.ps1') @privacyArgs
    }
} catch {
    $failed=$true
    $summary.errorType=$_.Exception.GetType().Name
    $summary.message='Checks did not finish. Check the candidate path/version and retry; no Windows security setting was changed.'
    Write-Host $summary.message
} finally {
    $summary.result=if($failed){'FAIL'}else{'COMPLETED - inspect individual results and manual scenarios'}
    $summary | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $reportRoot ('EwP-test-run-'+$stamp+'.json')) -Encoding UTF8
    # Only specifically named result files; never collect media, browser profiles, dumps or saved work.
    $files=@(Get-ChildItem -LiteralPath $reportRoot -File | Where-Object {
        !($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -and
        ($_.Name -match '^EwP-(native-check|privacy-check|setup-selftest|test-run)-[0-9-]+\.json$' -or $_.Name -eq 'WYNIKI-RECZNE.txt')
    })
    $archive=Join-Path (Split-Path -Parent $reportRoot) ('EwP-Windows-results-0.26.5-'+$stamp+'.zip')
    Compress-Archive -LiteralPath $files.FullName -DestinationPath $archive
    Write-Host ('Overall result: '+$summary.result)
    Write-Host ('Private results: '+$archive)
}
if ($failed) {exit 3}
