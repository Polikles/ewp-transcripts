#requires -Version 5.1
[CmdletBinding()]
param([switch]$SelfTest,[ValidateRange(30,60)][int]$ObserveSeconds=35)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$kit=Split-Path -Parent $PSCommandPath;$directory=$null;$page=$null;$worker=$null;$window=$null;$phase='verify-kit';$caseDirectory=$null
try {
    . (Join-Path $kit 'F11.Probe.Common.ps1');$source=Import-ProbeKit $kit
    . ([scriptblock]::Create($source['native_http_metadata.ps1']))
    if ($SelfTest) {
        $phase='synthetic-self-test'
        Add-Type -TypeDefinition ($source['EwP.NativeEtw.cs']+"`n"+$source['EwP.NativeEtw.Tests.cs']) -Language CSharp
        [EwP.F11.ControllerTests]::Run()
        # Verify classification, including real decision failure branches, without Windows APIs.
        $cases=@()
        foreach ($case in Get-ProbeCases) {
            $private=Get-ProbePrivateMode $case
            $cases+=@{probe=@{pageReady=$true;storageWorks=$true;runtimeVersion='1.2.3.4';requestedPrivate=$private;effectivePrivate=$private};trace=@{status='COLLECTED';startupGapSeconds=1;identityRequestCount=$(if ($private) {0} else {2})}}
        }
        if (!(Get-ProbeResult $cases).StartsWith('OBSERVED_REDUCTION_CANDIDATE')) {throw 'Positive classification failed'}
        $cases[1].trace.identityRequestCount=1
        if ((Get-ProbeResult $cases) -ne 'INPRIVATE_STILL_MAKES_IDENTITY_REQUESTS') {throw 'Private positive not detected'}
        $cases[1].trace.identityRequestCount=0;$cases[3].trace.identityRequestCount=0
        if (!(Get-ProbeResult $cases).StartsWith('INCONCLUSIVE')) {throw 'Missing return control accepted'}
        $cases[3].trace.identityRequestCount=2;$cases[1].trace.startupGapSeconds=10
        if (!(Get-ProbeResult $cases).StartsWith('INCONCLUSIVE')) {throw 'Startup gap accepted'}
        $route=Get-EwPFixedIdentityRoute 'https://substrate.office.com/profileb2/v2.0/me/V1Profile?token=CANARY'
        if ($route -ne 'microsoft-account-profile' -or (Get-EwPFixedIdentityRoute '/imageB2/v1.0/me/image/$value') -ne 'microsoft-account-image' -or (Get-EwPFixedIdentityRoute 'https://user:CANARY@substrate.office.com/profileb2/v2.0/me/V1Profile') -or (Get-EwPFixedIdentityRoute '/unknown/CANARY')) {throw 'Route canary failure'}
        $scratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-hardening-selftest-'+[guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $scratch | Out-Null
        try {
            foreach ($case in Get-ProbeCases) {
                $folder=Join-Path $scratch $case;New-Item -ItemType Directory -Path $folder | Out-Null
                foreach ($name in @('probe.json','trace.json','window-failure.json')) {Write-ProbeJson (Join-Path $folder $name) @{synthetic=$true}}
                [IO.File]::WriteAllText((Join-Path $folder 'PRIVATE-metadata.etl'),'CANARYAUTH')
            }
            $profile=Join-Path $scratch 'synthetic-browser-profile';New-Item -ItemType Directory -Path $profile | Out-Null
            [IO.File]::WriteAllText((Join-Path $profile 'cookies.json'),'CANARYCOOKIE');[IO.File]::WriteAllText((Join-Path $scratch 'run.json'),'CANARYSID')
            foreach ($name in @('launcher-failure.json','worker-failure.json')) {Write-ProbeJson (Join-Path $scratch $name) @{synthetic=$true}}
            $success=Export-ProbeSuccess $scratch @{synthetic=$true};$failure=Export-ProbeFailure $scratch
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            foreach ($zip in @($success,$failure)) {
                $archive=[IO.Compression.ZipFile]::OpenRead($zip)
                try {
                    if ($zip -eq $success -and $archive.Entries.Count -ne 9) {throw 'Success member count'}
                    foreach ($entry in $archive.Entries) {
                        if ($entry.FullName -notmatch '^(summary|(?:A1|B1|B2|A2)-(?:probe|trace|window-failure)|launcher-failure|worker-failure)\.json$') {throw 'Archive member disclosure'}
                        $reader=[IO.StreamReader]::new($entry.Open())
                        try {if ($reader.ReadToEnd() -match 'CANARY') {throw 'Archive value disclosure'}} finally {$reader.Dispose()}
                    }
                } finally {$archive.Dispose()}
            }
        } finally {Remove-Item -LiteralPath $scratch -Recurse -Force}
        Write-Host 'Probe self-test: PASS. Synthetic PID+event-ID filter, decision and privacy checks only; Windows execution pending.'
        exit 0
    }
    $phase='preflight'
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess) {throw 'Requires Windows x64'}
    $identity=Get-ProbeWindowsIdentity
    if ($identity.admin) {throw 'Start this launcher in ordinary PowerShell, not administrator'}
    foreach ($name in @('WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS','WEBVIEW2_USER_DATA_FOLDER','WEBVIEW2_BROWSER_EXECUTABLE_FOLDER')) {
        if ([Environment]::GetEnvironmentVariable($name)) {throw 'Conflicting WebView2 override; no experiment mixed with existing flags'}
    }
    $parent=Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState'
    if (!(Test-Path -LiteralPath $parent)) {New-Item -ItemType Directory -Path $parent | Out-Null}
    Assert-ProbePlainPath $parent
    $drive=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($parent))
    if ($drive.DriveType -ne [IO.DriveType]::Fixed -or $drive.AvailableFreeSpace -lt 1GB) {throw 'Local fixed disk/1GiB free required'}
    $directory=Join-Path $parent ('F11-hardening-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $directory | Out-Null;Set-ProbePrivateDirectory $directory $identity.sid
    foreach ($case in Get-ProbeCases) {New-Item -ItemType Directory -Path (Join-Path $directory $case) | Out-Null}
    Add-Type -TypeDefinition $source['EwP.ProbePage.cs'] -Language CSharp
    $page=[EwP.F11Probe.PageServer]::new()
    $launcher=Get-CimInstance Win32_Process -Filter ('ProcessId = '+$PID)
    Write-ProbeJson (Join-Path $directory 'run.json') @{schema='ewp-f11-hardening-v1';sid=$identity.sid.Value;seconds=$ObserveSeconds;port=$page.Port;launcherPid=$PID;launcherBirthUtc=$launcher.CreationDate.ToUniversalTime().ToString('o')}
    $powershell=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe'
    $phase='start-elevated-collector'
    Write-Host 'UAC consent is for the bounded ETW collector only. Use this SAME Windows account.'
    Write-Host 'Four synthetic WPF windows run automatically (regular/private/private/regular), about 3 minutes total.'
    Write-Host 'Do not open files, enter keys or interact with the test windows. EwP installation/workspaces are not used.'
    $workerArguments='-NoProfile -ExecutionPolicy Bypass -File "'+(Join-Path $kit 'Trace-EwPProbeWorker.ps1')+'" -RunDirectory "'+$directory+'"'
    $worker=Start-Process -FilePath $powershell -ArgumentList $workerArguments -Verb RunAs -PassThru
    $wait=[Diagnostics.Stopwatch]::StartNew();$ready=$null
    while ($wait.Elapsed.TotalSeconds -lt 45) {
        $ready=Read-ProbeJson (Join-Path $directory 'worker-ready.json');if ($ready) {break}
        if ($worker.HasExited) {throw 'Elevated collector did not initialize'};Start-Sleep -Milliseconds 200
    }
    if (!$ready -or $ready.sid -ne $identity.sid.Value) {throw 'No same-account collector ready'}
    $all=@()
    foreach ($case in Get-ProbeCases) {
        $phase='case-'+$case;$caseDirectory=Join-Path $directory $case
        Write-Host ('Starting '+$case+' '+$(if (Get-ProbePrivateMode $case) {'InPrivate'} else {'regular'}))
        $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=$powershell;$start.UseShellExecute=$false;$start.CreateNoWindow=$true;$start.WorkingDirectory=$kit
        $start.Arguments='-STA -NoProfile -ExecutionPolicy Bypass -File "'+(Join-Path $kit 'Show-EwPProbeWindow.ps1')+'" -RunDirectory "'+$directory+'" -Case '+$case
        $window=[Diagnostics.Process]::Start($start);$wait=[Diagnostics.Stopwatch]::StartNew();$trace=$null
        while ($wait.Elapsed.TotalSeconds -lt 115) {
            $trace=Read-ProbeJson (Join-Path $caseDirectory 'trace.json');if ($trace) {break}
            if ($window.HasExited -or $worker.HasExited -or (Test-Path -LiteralPath (Join-Path $directory 'worker-failure.json'))) {throw 'Probe case ended early; keep failure metadata'}
            Start-Sleep -Milliseconds 200
        }
        if (!$trace) {throw 'Probe case timeout'}
        $probe=Read-ProbeJson (Join-Path $caseDirectory 'probe.json')
        if (!$probe -or !$probe.pageReady) {throw 'Synthetic page did not initialize'}
        # Close only the dedicated synthetic window we launched. Never kill EwP/WebView processes.
        [IO.File]::WriteAllText((Join-Path $caseDirectory 'close.request'),'close')
        if (!$window.WaitForExit(15000) -or $window.ExitCode -ne 0) {throw 'Synthetic host did not exit normally'}
        $window.Dispose();$window=$null
        $drain=[Diagnostics.Stopwatch]::StartNew()
        while ($drain.Elapsed.TotalSeconds -lt 15 -and (Get-Process -Id ([int]$probe.browserPid) -ErrorAction SilentlyContinue)) {Start-Sleep -Milliseconds 200}
        if (Get-Process -Id ([int]$probe.browserPid) -ErrorAction SilentlyContinue) {throw 'Synthetic browser did not exit; no process was killed'}
        $all+=@{case=$case;probe=$probe;trace=$trace}
    }
    $phase='summarize'
    if (!$worker.WaitForExit(10000) -or $worker.ExitCode -ne 0) {throw 'Collector did not finish normally'}
    $summary=@{schema='ewp-f11-hardening-summary-v1';result=(Get-ProbeResult $all);caseOrder=@(Get-ProbeCases);appInstallationUsed=$false;changesGlobalPolicies=$false;
        persistence=@{regularBeforeAfter=$all[3].probe.before;privateFirstBefore=$all[1].probe.before;privateSecondBefore=$all[2].probe.before};
        fullApplicationParityQualified=$false;productionDefaultsChanged=$false;
        limits='Synthetic WPF/.NET Framework host, same SDK/runtime; not full .NET10 app parity. PID-filter startup gap; no broker/UDP/all-API guarantee. InPrivate must not become default without persistence adaptation/qualification.'}
    $zip=Export-ProbeSuccess $directory $summary
    Write-Host ('Result: '+$summary.result);Write-Host ('Send ONLY this metadata ZIP: '+$zip)
    Write-Host 'Keep PRIVATE-metadata.etl and synthetic-browser-profile local. No raw/browser profile is packaged.'
} catch {
    $failure=@{status='FAILED';phase=$phase;errorType=$_.Exception.GetType().FullName;errorCode=[int]$_.Exception.HResult}
    Write-Host ('Hardening probe FAILED at '+$phase+'; '+$failure.errorType+' / '+$failure.errorCode)
    if ($directory) {
        try {
            Write-ProbeJson (Join-Path $directory 'launcher-failure.json') $failure
            $failureZip=Export-ProbeFailure $directory
            Write-Host ('Send ONLY this failure metadata ZIP: '+$failureZip)
        } catch {Write-Host ('If no ZIP was created, send only launcher-failure.json/worker-failure.json from: '+$directory)}
    }
    Write-Host 'No raw or browser profile packaged. Leave watchdog cleanup time; close synthetic windows normally if any remain.'
    exit 2
} finally {
    if ($caseDirectory -and (Test-Path -LiteralPath $caseDirectory)) {try {[IO.File]::WriteAllText((Join-Path $caseDirectory 'close.request'),'close')} catch { }}
    if ($page) {$page.Dispose()};if ($window) {$window.Dispose()};if ($worker) {$worker.Dispose()}
}
