#requires -Version 5.1
# Diagnostic-only. Elevated collector; NEVER launches/elevates the observed application.
[CmdletBinding(DefaultParameterSetName='Capture')]
param(
    [Parameter(Mandatory=$true,ParameterSetName='Capture')][string]$InstallRoot,
    [Parameter(Mandatory=$true,ParameterSetName='SelfTest')][switch]$SelfTest,
    [ValidateRange(60,180)][int]$ObserveSeconds=120
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$kit=Split-Path -Parent $PSCommandPath
function Assert-EwPPlainPath([string]$Path) {
    $component=[IO.Path]::GetFullPath($Path)
    while ($component) {
        if ((Get-Item -LiteralPath $component -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked diagnostic path refused'}
        $parent=[IO.Path]::GetDirectoryName($component)
        if (!$parent -or $parent -eq $component) {break}
        $component=$parent
    }
}
function Read-EwPVerifiedSources {
    $manifest=Join-Path $kit 'SHA256SUMS.txt'
    Assert-EwPPlainPath $manifest
    $seen=@{};$sources=@{}
    foreach ($line in Get-Content -LiteralPath $manifest) {
        if ($line -notmatch '^([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)$') {throw 'Invalid kit manifest'}
        $expected=$Matches[1];$name=$Matches[2];$path=Join-Path $kit $name
        if ($seen.ContainsKey($name)) {throw 'Duplicate manifest member'}
        $seen[$name]=$true;Assert-EwPPlainPath $path
        $bytes=[IO.File]::ReadAllBytes($path)
        $hash=[Security.Cryptography.SHA256]::Create()
        try {$actual=([BitConverter]::ToString($hash.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()} finally {$hash.Dispose()}
        if ($actual -ne $expected) {throw 'Kit checksum mismatch'}
        if ($name -in @('EwP.NativeEtw.cs','native_http_metadata.ps1','Test-EwPNativeHttp.ps1','EwP.NativeEtw.Tests.cs')) {$sources[$name]=[Text.Encoding]::UTF8.GetString($bytes)}
    }
    foreach ($name in @('Trace-EwPNativeHttp.ps1','EwP.NativeEtw.cs','native_http_metadata.ps1','Test-EwPNativeHttp.ps1','EwP.NativeEtw.Tests.cs')) {
        if (!$seen.ContainsKey($name)) {throw 'Incomplete kit manifest'}
    }
    return $sources
}

$phase='verify-kit';$session=$null;$watchdog=$null;$cancel=$null;$directory=$null;$stopped=$false;$run=@{}
try {
    $source=Read-EwPVerifiedSources
    # Compile/evaluate the very bytes checked above; no downloaded modules or installed app code.
    $compile=$source['EwP.NativeEtw.cs']
    if ($SelfTest) {$compile+="`n"+$source['EwP.NativeEtw.Tests.cs']}
    Add-Type -TypeDefinition $compile -Language CSharp
    . ([scriptblock]::Create($source['native_http_metadata.ps1']))
    if ($SelfTest) {
        $phase='synthetic-self-test'
        . ([scriptblock]::Create($source['Test-EwPNativeHttp.ps1']))
        Invoke-EwPNativeSelfTest
        Write-Host 'Collector self-test: PASS (synthetic only; Windows ETW coverage not yet qualified).'
        exit 0
    }
    $phase='preflight'
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess) {throw 'Requires Windows x64 PowerShell'}
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    $principal=[Security.Principal.WindowsPrincipal]::new($identity)
    if (!$principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'Use administrator PowerShell in the SAME account; app stays ordinary-user'}
    $phase='preflight-installation'
    $root=(Resolve-Path -LiteralPath $InstallRoot).Path.TrimEnd('\');Assert-EwPPlainPath $root
    foreach ($name in @('installation.json','owner.json')) {
        $path=Join-Path $root $name;Assert-EwPPlainPath $path
        $record=Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
        if ($record.kind -ne 'ewp-transcripts-managed-v1' -or [IO.Path]::GetFullPath($record.root).TrimEnd('\') -ne $root) {throw 'Invalid installation identity'}
        if ($name -eq 'installation.json') {$state=$record}
    }
    if ($state.version -notmatch '^\d+\.\d+\.\d+$' -or $state.active -notmatch '^versions[\\/][a-zA-Z0-9][a-zA-Z0-9.\-]*$') {throw 'Invalid active release'}
    $allowedExe=@((Join-Path $root 'EwP.Transcripts.exe'),(Join-Path (Join-Path $root $state.active) 'control\EwP.Transcripts.exe'))
    foreach ($path in $allowedExe) {Assert-EwPPlainPath $path}
    $phase='preflight-close-existing-app'
    if (@(Get-CimInstance Win32_Process -Filter "Name='EwP.Transcripts.exe'").Count -gt 0 -or
        @(Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue).Count -gt 0) {throw 'Close EwP normally first; no process will be stopped'}
    $phase='preflight-provider-discovery';$providers=@()
    foreach ($name in @('Microsoft-Windows-WinHttp','Microsoft-Windows-WinINet')) {
        $metadata=Get-WinEvent -ListProvider $name -ErrorAction SilentlyContinue
        if ($null -ne $metadata -and $metadata.Id -ne [guid]::Empty) {$providers+=@{name=$name;id=$metadata.Id.ToString().ToLowerInvariant()}}
    }
    if ($providers.Count -eq 0) {throw 'No supported registered HTTP providers'}
    $phase='preflight-private-directory'
    $stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff';$unique=[Guid]::NewGuid().ToString('N')
    $sessionName='EwP-F11-Native-'+$unique
    $parent=Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState'
    Assert-EwPPlainPath $parent
    $directory=Join-Path $parent ('F11-native-'+$stamp+'-'+$unique)
    New-Item -ItemType Directory -Path $directory | Out-Null
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($identity.User);$acl.SetAccessRuleProtection($true,$false)
    foreach ($sid in @($identity.User,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,[Security.AccessControl.FileSystemRights]::FullControl,[Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit',[Security.AccessControl.PropagationFlags]::None,[Security.AccessControl.AccessControlType]::Allow))
    }
    Set-Acl -LiteralPath $directory -AclObject $acl
    $verified=Get-Acl -LiteralPath $directory
    if (!$verified.AreAccessRulesProtected) {throw 'Trace ACL not protected'}
    foreach ($rule in $verified.Access) {
        if ($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin @($identity.User.Value,'S-1-5-18')) {throw 'Unexpected trace directory grant'}
    }
    $drive=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($directory))
    if ($drive.DriveType -ne [IO.DriveType]::Fixed -or $drive.AvailableFreeSpace -lt 320MB) {throw 'Private trace needs local fixed disk and 320 MiB free'}
    $createdUtc=[datetime]::UtcNow
    $run=@{schema='ewp-f11-native-v1';status='STARTING';session=$sessionName;applicationVersion=$state.version;providers=$providers;
        requestedSeconds=$ObserveSeconds;maxEtlMiB=64;filter='EnableTraceEx2 EVENT_FILTER_TYPE_PID';scope='existing main browser instance only';
        rawIncluded=$false;changesGlobalPolicies=$false;launchesApplication=$false;capturesTlsKeys=$false;
        preEnableStartupGap=$true;coverage='UNKNOWN';createdUtc=$createdUtc.ToString('o')}
    $hash=[Security.Cryptography.SHA256]::Create()
    try {$key=([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($root.ToUpperInvariant()+'|'+$identity.User.Value)))).Replace('-','')} finally {$hash.Dispose()}
    $nativePath=Join-Path $parent ('desktop\'+$key+'\native-privacy.json')
    $phase='start-session'
    $session=[EwP.F11.Controller]::new($sessionName,(Join-Path $directory 'PRIVATE-native.etl'),[EwP.F11.WindowsEtwApi]::new())
    $session.Start() # No provider is enabled before attribution AND independent watchdog.
    $phase='start-watchdog'
    $eventName='Local\'+$sessionName+'-watchdog'
    $cancel=[Threading.EventWaitHandle]::new($false,[Threading.EventResetMode]::ManualReset,$eventName)
    $duration=90+$ObserveSeconds+30
    $run.watchdogMaximumSeconds=$duration;$run.watchdogDeadlineUtc=[datetime]::UtcNow.AddSeconds($duration).ToString('o')
    # Fixed validated names only; independent timeout even if this controller is closed/killed.
    $watchCode=@'
$ErrorActionPreference='Stop'
$event=[Threading.EventWaitHandle]::OpenExisting('EVENTNAME')
try {
    if (!$event.WaitOne(DURATION000)) {
        & ([IO.Path]::Combine([Environment]::GetFolderPath('System'),'logman.exe')) stop 'SESSIONNAME' -ets | Out-Null
    }
} finally {$event.Dispose()}
'@
    $watchCode=$watchCode.Replace('EVENTNAME',$eventName).Replace('DURATION000',[string]($duration*1000)).Replace('SESSIONNAME',$sessionName)
    $start=[Diagnostics.ProcessStartInfo]::new()
    $start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe'
    $start.UseShellExecute=$false;$start.CreateNoWindow=$true
    $start.Arguments='-NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand '+[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($watchCode))
    $watchdog=[Diagnostics.Process]::Start($start)
    Start-Sleep -Milliseconds 500
    if ($watchdog.HasExited) {throw 'Independent watchdog did not remain active'}
    $phase='wait-for-ordinary-app'
    Write-Host 'NOW start EwP normally from its desktop shortcut. Do NOT start it from this administrator window.'
    Write-Host 'Leave EwP idle: no files, transcription, keys, cloud requests or external links. Keep it open until the report is ready.'
    Write-Host ('Private ETL stays local: '+(Join-Path $directory 'PRIVATE-native.etl'))
    $wait=[Diagnostics.Stopwatch]::StartNew();$found=$false
    while ($wait.Elapsed.TotalSeconds -lt 90) {
        if (Test-Path -LiteralPath $nativePath) {
            Assert-EwPPlainPath $nativePath
            $native=$null
            try {$native=Get-Content -LiteralPath $nativePath -Raw | ConvertFrom-Json} catch {Start-Sleep -Milliseconds 250;continue}
            $hostProcess=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$native.host_process_id)
            $browser=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$native.browser_process_id)
            if ($hostProcess -and $browser -and $hostProcess.ExecutablePath -in $allowedExe -and $browser.Name -ieq 'msedgewebview2.exe' -and
                $browser.ParentProcessId -eq $hostProcess.ProcessId -and $hostProcess.CreationDate.ToUniversalTime() -ge $createdUtc -and
                $browser.CreationDate -ge $hostProcess.CreationDate -and (Get-Item -LiteralPath $nativePath).LastWriteTimeUtc -ge $hostProcess.CreationDate.ToUniversalTime()) {
                # Current-user state key plus explicit process owner SID; reject alternate UAC accounts.
                $hostOwner=Invoke-CimMethod -InputObject $hostProcess -MethodName GetOwnerSid
                $browserOwner=Invoke-CimMethod -InputObject $browser -MethodName GetOwnerSid
                if ($hostOwner.Sid -ne $identity.User.Value -or $browserOwner.Sid -ne $identity.User.Value) {throw 'Observed processes belong to a different Windows account'}
                if ([EwP.F11.WindowsEtwApi]::ProcessIsElevated([int]$hostProcess.ProcessId) -or [EwP.F11.WindowsEtwApi]::ProcessIsElevated([int]$browser.ProcessId)) {throw 'Observed application must not be elevated'}
                $found=$true;break
            }
        }
        if ($watchdog.HasExited) {throw 'Watchdog ended before attribution'}
        Start-Sleep -Milliseconds 250
    }
    if (!$found) {throw 'No fresh ordinary EwP browser instance in this account'}
    $browserId=[int]$browser.ProcessId;$birth=$browser.CreationDate.ToUniversalTime()
    $run.browserPid=$browserId;$run.browserBirthUtc=$birth.ToString('o');$run.hostPid=[int]$hostProcess.ProcessId
    $run.hostBirthUtc=$hostProcess.CreationDate.ToUniversalTime().ToString('o')
    if ($native.runtime_version -match '^\d+(\.\d+){1,4}$') {$run.runtimeVersion=$native.runtime_version}
    function Assert-EwPBrowserInstance {
        $current=Get-CimInstance Win32_Process -Filter ('ProcessId = '+$browserId)
        if (!$current -or $current.CreationDate.ToUniversalTime() -ne $birth -or $current.ParentProcessId -ne $hostProcess.ProcessId -or $current.Name -ine 'msedgewebview2.exe') {throw 'Browser instance exited or changed; no reused PID following'}
    }
    $phase='enable-pid-filter'
    $from=[datetime]::UtcNow
    foreach ($provider in $providers) {Assert-EwPBrowserInstance;$session.Enable([guid]$provider.id,$browserId);Assert-EwPBrowserInstance}
    $run.enabledUtc=$from.ToString('o');$run.startupGapSeconds=[Math]::Round(($from-$birth).TotalSeconds,3)
    $phase='observe';$rows=[Collections.Generic.List[object]]::new();$queryErrors=0;$rounds=0;$empty=0
    $clock=[Diagnostics.Stopwatch]::StartNew()
    while ($clock.Elapsed.TotalSeconds -lt $ObserveSeconds) {
        Assert-EwPBrowserInstance
        if ($watchdog.HasExited) {throw 'Watchdog ended during capture'}
        $rounds++;$errors=@();$at=[datetime]::UtcNow
        $connections=@(Get-NetTCPConnection -OwningProcess $browserId -ErrorAction SilentlyContinue -ErrorVariable errors)
        # CIM no-instance error is distinct from an access/provider read failure.
        foreach ($errorRecord in $errors) {
            if ($errorRecord.FullyQualifiedErrorId -notmatch 'CmdletizationQuery_NotFound') {$queryErrors++}
        }
        if ($connections.Count -eq 0) {$empty++}
        foreach ($connection in $connections) {
            $public=Get-EwPPublicHost ([string]$connection.RemoteAddress)
            if ($public -and [int]$connection.OwningProcess -eq $browserId) {
                $rows.Add(@{timeUtc=$at.ToString('o');queryPid=$browserId;actualOwnerPid=[int]$connection.OwningProcess;
                    address=$public;port=[int]$connection.RemotePort;state=[string]$connection.State})
            }
        }
        Assert-EwPBrowserInstance
        Write-Progress -Activity 'EwP F11: native HTTP observation' -Status ([string][int]$clock.Elapsed.TotalSeconds+' s') -PercentComplete ([Math]::Min(99,100*$clock.Elapsed.TotalSeconds/$ObserveSeconds))
        Start-Sleep -Milliseconds 750
    }
    $to=[datetime]::UtcNow;$run.observedSeconds=[Math]::Round($clock.Elapsed.TotalSeconds,2)
    $phase='stop-session';$stopped=$session.Stop()
    if (!$stopped) {throw 'Owned trace could not be stopped; watchdog remains active'}
    $null=$cancel.Set();$null=$watchdog.WaitForExit(5000)
    $run.stoppedUtc=[datetime]::UtcNow.ToString('o');$run.eventsLost=$session.EventsLost;$run.buffersLost=$session.BuffersLost
    $run.stopConfirmed=$true;$run.buffersWritten=$session.BuffersWritten;$run.circularOverwritePossible=([long]$session.BuffersWritten*64KB -ge 64MB)
    Write-Progress -Activity 'EwP F11: native HTTP observation' -Completed
    $phase='reduce-private-etl';$events=[Collections.Generic.List[object]]::new();$readErrors=@();$seen=0;$excluded=0;$capped=$false
    $providerIds=@($providers | ForEach-Object {$_.id})
    Get-WinEvent -Path (Join-Path $directory 'PRIVATE-native.etl') -Oldest -ErrorAction SilentlyContinue -ErrorVariable readErrors | ForEach-Object {
        try {
            $seen++
            if ($seen -gt 100000 -or $events.Count -ge 5000) {$capped=$true;return}
            if ($_.ProcessId -ne $browserId -or $_.TimeCreated.ToUniversalTime() -lt $from -or $_.TimeCreated.ToUniversalTime() -gt $to) {$excluded++;return}
            $reduced=ConvertTo-EwPHttpMetadata -Xml $_.ToXml() -ExpectedPid $browserId -ProviderIds $providerIds -FromUtc $from -ToUtc $to
            if ($null -ne $reduced) {$events.Add($reduced)} else {$excluded++}
        } finally {$_.Dispose()}
    }
    $readFailures=@($readErrors | Where-Object {$_.FullyQualifiedErrorId -notmatch 'NoMatchingEventsFound'})
    $schemas=@();$schemaErrors=0
    foreach ($provider in $providers) {
        try {
            $ids=@($events | Where-Object {$_.providerId -eq $provider.id} | ForEach-Object {$_.EventID} | Select-Object -Unique)
            $metadata=Get-WinEvent -ListProvider $provider.name
            foreach ($definition in $metadata.Events) {
                if ($definition.Id -in $ids) {
                    $schemas+=@{providerId=$provider.id;eventId=[long]$definition.Id;version=[int]$definition.Version;
                        fields=@(ConvertTo-EwPManifestFields $definition.Template)}
                }
            }
        } catch {$schemaErrors++}
    }
    $run.status='COLLECTED - interpretation pending';$run.coverage='PARTIAL - startup gap; IPv4 TCP sampler only; no broker/child/UDP coverage; vendor schemas may omit calls or fields'
    if ($events.Count -eq 0) {$run.status='NO_MATCHING_HTTP_EVENTS - inconclusive'}
    if ($rows.Count -eq 0) {$run.status='NO_PUBLIC_SOCKET_SAMPLED - inconclusive'}
    if ($readFailures.Count -gt 0 -or $queryErrors -gt 0 -or $capped -or $run.eventsLost -gt 0 -or $run.buffersLost -gt 0 -or $run.circularOverwritePossible) {$run.status='INCOMPLETE - decoder/socket/size/loss limit; inspect counts'}
    $run.decoderReadErrors=$readFailures.Count;$run.schemaReadErrors=$schemaErrors;$run.eventExportCapped=$capped;$run.finishedUtc=[datetime]::UtcNow.ToString('o')
    $run | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $directory 'F11-native-session.json') -Encoding UTF8
    @{schema='ewp-f11-native-http-v1';seen=$seen;excluded=$excluded;events=@($events.ToArray());registeredSchemas=$schemas;rawIncluded=$false} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $directory 'F11-native-http.json') -Encoding UTF8
    @{schema='ewp-f11-native-sockets-v1';rounds=$rounds;emptyRounds=$empty;queryErrors=$queryErrors;rows=@($rows.ToArray())} | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $directory 'F11-native-sockets.json') -Encoding UTF8
    $archive=Join-Path $directory ('EwP-F11-native-metadata-'+$stamp+'.zip');Write-EwPMetadataZip $directory $archive
    Write-Host ('Result: '+$run.status)
    Write-Host ('Send ONLY this metadata ZIP: '+$archive)
    Write-Host 'Keep PRIVATE-native.etl local. It may contain sensitive URLs, headers or data; DO NOT upload it. EwP has been left open.'
} catch {
    Write-Host ('Collector FAILED at fixed stage: '+$phase)
    $errorType=$_.Exception.GetType().FullName;$errorCode=[int]$_.Exception.HResult
    Write-Host ('Error type/code: '+$errorType+' / '+$errorCode)
    if ($null -ne $session) {Write-Host ('ETW API code (0 can mean a non-API failure): '+$session.LastCode)}
    if ($directory) {
        $run.status='FAILED';$run.failedPhase=$phase
        $run.errorType=$errorType;$run.errorCode=$errorCode
        if ($session) {$run.etwCode=$session.LastCode}
        try {
            $run | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $directory 'F11-native-session.json') -Encoding UTF8
            Write-Host ('Send only this failure metadata file: '+(Join-Path $directory 'F11-native-session.json'))
        } catch {Write-Host 'Failure metadata could not be written; send the fixed terminal stage/type/code only.'}
    }
    if ($phase.StartsWith('preflight')) {Write-Host 'Check: same-account administrator PowerShell, existing managed root, EwP closed, local disk, registered providers.'}
    Write-Host 'No raw trace was packaged. No application was killed. Report the stage above; do not send PRIVATE-native.etl.'
    exit 2
} finally {
    if ($null -ne $session) {
        if (!$stopped) {try {$stopped=$session.Stop()} catch {$stopped=$false}}
        if ($stopped) {
            if ($directory) {
                $run.stopConfirmed=$true
                # Keep failure metadata honest about cleanup too; never serialize exceptions.
                if ($run.status -eq 'FAILED') {$run | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $directory 'F11-native-session.json') -Encoding UTF8}
            }
            if ($cancel) {$null=$cancel.Set()}
            $session.Dispose()
        } else {
            Write-Host ('Watchdog will stop only '+$sessionName+'. If interrupted, stop this exact session with:')
            Write-Host ('logman.exe stop '+$sessionName+' -ets')
        }
    }
    if ($cancel) {$cancel.Dispose()}
    if ($watchdog) {$watchdog.Dispose()}
}
