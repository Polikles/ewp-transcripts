#requires -Version 5.1
# Ordinary launcher. Default: tag-only. Explicit MainFilter: temporary owned main-browser block.
[CmdletBinding()]
param([string]$InstallRoot,[switch]$SelfTest,[switch]$MainFilter)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$directory=$null;$page=$null;$worker=$null;$window=$null;$phase='verify-kit'
try {
    . (Join-Path $PSScriptRoot 'F11.TagTrial.Common.ps1');$source=Import-TagTrialKit $PSScriptRoot
    if ($MainFilter) {
        foreach ($name in @('F11.MainFilter.Common.ps1','Test-EwPMainFilter.ps1','EwP.NativeEtw.cs','EwP.NativeEtw.Tests.cs','native_http_metadata.ps1')) {if (!$source.ContainsKey($name)) {throw 'Incomplete main-filter kit'}}
        . ([scriptblock]::Create($source['F11.MainFilter.Common.ps1']))
    }
    if ($SelfTest) {
        $phase='selftest-synthetic'
        Add-Type -TypeDefinition ($source['EwP.AppIdToken.cs']+"`n"+$source['EwP.AppIdToken.Tests.cs']) -Language CSharp
        [EwP.AppId.MarkerTests]::Run()
        . ([scriptblock]::Create($source['Test-EwPAppIdTrial.ps1']));Invoke-EwPAppIdTrialPureTests $PSScriptRoot
        if ($MainFilter) {
            Add-Type -TypeDefinition ($source['EwP.NativeEtw.cs']+"`n"+$source['EwP.NativeEtw.Tests.cs']) -Language CSharp
            [EwP.F11.ControllerTests]::Run()
            . ([scriptblock]::Create($source['Test-EwPMainFilter.ps1']));Invoke-MainFilterSelfTests $PSScriptRoot
        }
        $null=Read-TagPolicy (Join-Path $PSScriptRoot 'AppId-tag-template.xml') ([guid]::Empty) 'EwP-F11-Trial-TEMPLATE'
        if ([Environment]::OSVersion.Platform -eq 'Win32NT') {
            $phase='selftest-windows-schema'
            $schema=Join-Path ([Environment]::GetFolderPath('Windows')) 'schemas\CodeIntegrity\cipolicy.xsd'
            $validation=Test-TagPolicySchema (Join-Path $PSScriptRoot 'AppId-tag-template.xml') $schema
            if (!$validation.valid) {
                Write-Host ('Windows schema issues (numeric location/severity only): '+($validation.issues | ConvertTo-Json -Compress))
                throw 'Template rejected by installed Windows schema'
            }
            Write-Host 'Installed Windows policy schema: PASS. No policy compilation or activation in SelfTest.'
        }
        $scratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-tag-selftest-'+[guid]::NewGuid().ToString('N'));New-Item -ItemType Directory -Path $scratch | Out-Null
        try {
            $exportNames=@('trial-result.json','launcher-result.json','cleanup.json');if ($MainFilter) {$exportNames+=@('filter-cleanup.json','main-network.json')}
            foreach ($name in $exportNames) {Write-ProbeJson (Join-Path $scratch $name) @{synthetic=$true}}
            foreach ($name in @('PRIVATE-trial.xml','PRIVATE-trial.cip','journal.json','trial.json','PRIVATE-main-metadata.etl')) {[IO.File]::WriteAllText((Join-Path $scratch $name),'CANARYPRIVATE')}
            $zip=Export-TagTrialMetadata $scratch;Add-Type -AssemblyName System.IO.Compression.FileSystem
            $archive=[IO.Compression.ZipFile]::OpenRead($zip)
            try {
                if ($archive.Entries.Count -ne $exportNames.Count) {throw 'Metadata member count'}
                foreach ($entry in $archive.Entries) {
                    if ($entry.FullName -notin $exportNames) {throw 'Private member in ZIP'}
                    $reader=[IO.StreamReader]::new($entry.Open());try {if ($reader.ReadToEnd() -match 'CANARY') {throw 'Private value in ZIP'}} finally {$reader.Dispose()}
                }
            } finally {$archive.Dispose()}
        } finally {Remove-Item -LiteralPath $scratch -Recurse -Force}
        Write-Host 'AppId tag trial self-test: PASS. Synthetic buffer/policy/archive tests only; Windows activation not qualified.';exit 0
    }
    $phase='preflight'
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess -or !$InstallRoot) {throw 'Windows x64 and explicit InstallRoot required'}
    $identity=Get-ProbeWindowsIdentity;if ($identity.admin) {throw 'Run launcher in ordinary PowerShell; only helper requests UAC'}
    foreach ($name in @('WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS','WEBVIEW2_USER_DATA_FOLDER','WEBVIEW2_BROWSER_EXECUTABLE_FOLDER','WEBVIEW2_CHANNEL_SEARCH_KIND','WEBVIEW2_RELEASE_CHANNEL_PREFERENCE')) {if ([Environment]::GetEnvironmentVariable($name)) {throw 'Conflicting runtime override'}}
    $root=[IO.Path]::GetFullPath($InstallRoot).TrimEnd('\')
    if ($root.StartsWith('\\') -or [IO.DriveInfo]::new([IO.Path]::GetPathRoot($root)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Local fixed-disk installation required'}
    Assert-ProbePlainPath $root
    foreach ($name in @('owner.json','installation.json')) {
        $file=Join-Path $root $name;Assert-ProbePlainPath $file;if ((Get-Item -LiteralPath $file).Length -gt 1MB) {throw 'Managed metadata size limit'}
        $value=[IO.File]::ReadAllText($file) | ConvertFrom-Json
        if ($value.kind -ne 'ewp-transcripts-managed-v1' -or [IO.Path]::GetFullPath($value.root).TrimEnd('\') -ine $root) {throw 'Managed identity mismatch'}
        if ($name -eq 'installation.json') {$active=[string]$value.active}
    }
    if ($active -notmatch '^versions[/\\][a-zA-Z0-9.\-]+$') {throw 'Unsafe active version'}
    $paths=Get-TagManagedHostPaths $root $active
    foreach ($candidate in @($paths.desktop,$paths.release)) {
        Assert-ProbePlainPath $candidate
        if ([Diagnostics.FileVersionInfo]::GetVersionInfo($candidate).OriginalFilename -cne 'EwP.Transcripts.dll') {throw 'Unexpected host original filename'}
    }
    $hostExe=$paths.desktop
    if (@(Get-CimInstance Win32_Process -Filter "Name = 'EwP.Transcripts.exe'").Count) {throw 'Close EwP normally before the trial; no process was stopped'}
    $parent=Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState'
    if ($parent.StartsWith('\\') -or [IO.DriveInfo]::new([IO.Path]::GetPathRoot($parent)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Local fixed-disk output required'}
    if (!(Test-Path -LiteralPath $parent)) {New-Item -ItemType Directory -Path $parent | Out-Null};Assert-ProbePlainPath $parent
    $id=[guid]::NewGuid();$directory=Join-Path $parent ('F11-AppIdTrial-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+$id.ToString('N'))
    New-Item -ItemType Directory -Path $directory | Out-Null;Set-ProbePrivateDirectory $directory $identity.sid
    $phase='prepare-unrelated-control';$controlZip=Join-Path $PSScriptRoot 'Control.zip'
    if ((Get-FileHash -LiteralPath $controlZip -Algorithm SHA256).Hash.ToLowerInvariant() -ne '8eef6fa6926e3e1336f29af92d2307edd0c5d88a7810c01e748e0dd4bca80f59') {throw 'Unexpected immutable control kit'}
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive=[IO.Compression.ZipFile]::OpenRead($controlZip)
    try {
        if ($archive.Entries.Count -ne 19 -or @($archive.Entries | Where-Object {$_.FullName -notmatch '^[A-Za-z0-9_.-]+$' -or $_.Length -gt 4MB}).Count) {throw 'Unsafe control archive'}
    } finally {$archive.Dispose()}
    $controlKit=Join-Path $directory 'control-kit';[IO.Compression.ZipFile]::ExtractToDirectory($controlZip,$controlKit)
    New-Item -ItemType Directory -Path (Join-Path $directory 'A1') | Out-Null
    Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $controlKit 'EwP.ProbePage.cs'))) -Language CSharp
    $page=[EwP.F11Probe.PageServer]::new();$parentProcess=Get-CimInstance Win32_Process -Filter ('ProcessId = '+$PID)
    Write-ProbeJson (Join-Path $directory 'trial.json') @{schema='ewp-tag-trial-v1';hostExe=$hostExe;sid=$identity.sid.Value;parentPid=$PID;parentBirthUtc=$parentProcess.CreationDate.ToUniversalTime().ToString('o');mode=$(if ($MainFilter) {'main-filter'} else {'tag-only'})}
    Write-ProbeJson (Join-Path $directory 'run.json') @{schema='ewp-f11-hardening-v1';port=$page.Port}
    Write-ProbeJson (Join-Path (Join-Path $directory 'A1') 'enabled.json') @{ready=$true}
    $powershell=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe'
    $phase='start-tag-helper'
    if (!$MainFilter) {
        Write-Host 'This trial ACTIVATES a temporary AppId TAGGING policy, then removes only that policy.'
        Write-Host 'It does NOT block networking. UAC is for the same-account helper; EwP/control stay ordinary-user.'
    }
    if ($MainFilter) {
        Write-Host 'MAIN-FILTER MODE: temporary outbound firewall block for the marked EwP main browser, excluding native IPv4/IPv6 loopback. Children are outside scope.'
        Write-Host 'Metadata-only PID-scoped WinINet observation; private ETL stays local. UAC manages ONLY this temporary rule/tag policy.'
    }
    Write-Host ('Recovery if needed: '+(Join-Path $PSScriptRoot 'Undo-EwPAppIdTagTrial.ps1')+' -RunDirectory "'+$directory+'"')
    $arguments='-NoProfile -ExecutionPolicy Bypass -File "'+(Join-Path $PSScriptRoot 'Use-EwPAppIdTagTrial.ps1')+'" -RunDirectory "'+$directory+'"'
    $worker=Start-Process -FilePath $powershell -ArgumentList $arguments -Verb RunAs -PassThru
    $clock=[Diagnostics.Stopwatch]::StartNew();$prompted=$false;$observing=$false;$result=$null
    while ($clock.Elapsed.TotalSeconds -lt 240) {
        $result=Read-ProbeJson (Join-Path $directory 'trial-result.json');if ($result) {break}
        if (!$prompted -and (Test-Path -LiteralPath (Join-Path $directory 'policy-ready.json'))) {
            Write-Host 'NOW launch EwP normally from its desktop icon. Do not start a queue or enter keys. Wait for this test to finish.';$prompted=$true
        }
        if (!$window -and (Test-Path -LiteralPath (Join-Path $directory 'start-control.json'))) {
            $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=$powershell;$start.UseShellExecute=$false;$start.CreateNoWindow=$true
            $start.Arguments='-STA -NoProfile -ExecutionPolicy Bypass -File "'+(Join-Path $controlKit 'Show-EwPProbeWindow.ps1')+'" -RunDirectory "'+$directory+'" -Case A1'
            $window=[Diagnostics.Process]::Start($start)
        }
        if ($MainFilter -and !$observing -and (Test-Path -LiteralPath (Join-Path $directory 'filter-observing.json'))) {
            Write-Host 'Observing for 60 seconds. Check ordinary GUI steps and audio playback if available; do not start a queue, enter keys or use cloud operations.';$observing=$true
        }
        if ($worker.HasExited) {
            $result=Read-ProbeJson (Join-Path $directory 'trial-result.json');if ($result) {break}
            throw 'Tag helper exited before its final report'
        }
        Start-Sleep -Milliseconds 200
    }
    if (!$result) {throw 'Trial timeout; keep files and use owned recovery if cleanup is unconfirmed'}
    Write-Host ('Result: '+$result.status+'; network isolation is NOT qualified.')
    if ($MainFilter -and $result.PSObject.Properties['mainFilterPreparation']) {
        $preparation=$result.mainFilterPreparation
        if ($preparation.stage -cin @('not-started','preflight','profiles','fresh-identity','commit-ledger','create-disabled-rule','read-disabled-rule','verify-disabled-rule','enable-owned-rule','verify-persistent-rule','verify-active-rule','rule-verified')) {Write-Host ('Rule preparation stage: '+$preparation.stage)}
        if ($preparation.failureCode -cin @('none','OWNERSHIP_MISMATCH','RULE_FIELDS_MISMATCH','FILTER_FIELDS_MISMATCH')) {Write-Host ('Rule verification code: '+$preparation.failureCode)}
        foreach ($inspection in @($preparation.checks)) {
            if ($inspection.PSObject.Properties['packageCategory'] -and $inspection.packageCategory -cin @('not-read','unavailable','missing','null','empty','any','other')) {Write-Host ('Package field category: '+$inspection.packageCategory)}
            $failed=@($inspection.fields.PSObject.Properties | Where-Object {$_.Value -is [bool] -and !$_.Value -and $_.Name -cmatch '^(name|group|sourceLocal|enabled|outbound|block|allProfiles|tag|oneApplicationFilter|oneAddressFilter|onePortFilter|programAny|packageAny|protocolAny|localPortAny|remotePortAny|localAddressAny|remoteRangesExact)$'} | ForEach-Object {$_.Name})
            if ($failed.Count) {Write-Host ('Rule checks not satisfied: '+($failed -join ', '))}
        }
    }
    if ($result.cleanupMode -eq 'NOT_ACTIVATED') {Write-Host 'Policy activation was not attempted; no trial policy was installed.'}
    else {Write-Host ('Own policy removal confirmed: '+$result.cleanupConfirmed)}
    if ($MainFilter -and $result.PSObject.Properties['traceCleanupConfirmed']) {
        Write-Host ('Own metadata trace stopped: '+$result.traceCleanupConfirmed)
        if (!$result.traceCleanupConfirmed) {Write-Host 'Keep files; the separate owned-trace watchdog retries STOP after 120 seconds. Send metadata for review.'}
    }
    if (!$result.cleanupConfirmed) {Write-Host 'KEEP this kit/run folder. Let the independent watchdog retry, then use the printed recovery command in same-account admin PowerShell.'}
    Write-Host ('Send ONLY this metadata ZIP: '+(Export-TagTrialMetadata $directory))
    if ($prompted) {Write-Host 'Close EwP normally after the result; existing Windows process tags can last until process exit.'}
} catch {
    Write-Host ('Tag trial FAILED at '+$phase+'; '+$_.Exception.GetType().FullName+' / '+[int]$_.Exception.HResult)
    if ($directory) {
        Write-ProbeJson (Join-Path $directory 'launcher-result.json') @{schema='ewp-tag-launcher-v1';status='FAILED';phase=$phase;errorType=$_.Exception.GetType().FullName;errorCode=[int]$_.Exception.HResult}
        try {Write-Host ('Send ONLY this failure metadata ZIP: '+(Export-TagTrialMetadata $directory))} catch { }
        Write-Host ('Cleanup may be unconfirmed. Keep kit/run folder for: '+(Join-Path $PSScriptRoot 'Undo-EwPAppIdTagTrial.ps1')+' -RunDirectory "'+$directory+'"')
    }
    exit 2
} finally {
    if ($directory -and (Test-Path -LiteralPath (Join-Path $directory 'A1'))) {try {[IO.File]::WriteAllText((Join-Path (Join-Path $directory 'A1') 'close.request'),'close')} catch { }}
    if ($window) {$null=$window.WaitForExit(10000);$window.Dispose()};if ($worker) {$worker.Dispose()};if ($page) {$page.Dispose()}
}
