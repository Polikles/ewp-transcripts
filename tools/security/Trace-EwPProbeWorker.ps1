#requires -Version 5.1
# Elevated ETW controller only; the ordinary parent launches all synthetic WPF windows.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$RunDirectory)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$kit=Split-Path -Parent $PSCommandPath;$phase='preflight';$session=$null;$watch=$null;$caseDirectory=$null;$stopped=$false;$validatedDirectory=$false;$failure=$null
try {
    . (Join-Path $kit 'F11.Probe.Common.ps1');$source=Import-ProbeKit $kit
    $identity=Get-ProbeWindowsIdentity
    if (!$identity.admin -or ![Environment]::Is64BitProcess) {throw 'Same-account x64 administrator worker required'}
    $parent=Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState'
    $full=[IO.Path]::GetFullPath($RunDirectory)
    if ([IO.Path]::GetDirectoryName($full) -ne $parent -or [IO.Path]::GetFileName($full) -notmatch '^F11-hardening-\d{8}-\d{6}-\d{3}-[0-9a-f]{32}$') {throw 'Invalid private run location'}
    Assert-ProbePrivateDirectory $RunDirectory $identity.sid
    $validatedDirectory=$true
    $run=Read-ProbeJson (Join-Path $RunDirectory 'run.json')
    if (!$run -or $run.schema -ne 'ewp-f11-hardening-v1' -or $run.sid -ne $identity.sid.Value -or $run.seconds -lt 30 -or $run.seconds -gt 60) {throw 'Run identity/bounds mismatch'}
    $launcher=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$run.launcherPid)
    if (!$launcher -or $launcher.CreationDate.ToUniversalTime().ToString('o') -ne $run.launcherBirthUtc) {throw 'Launcher instance mismatch'}
    if ((Invoke-CimMethod -InputObject $launcher -MethodName GetOwnerSid).Sid -ne $identity.sid.Value) {throw 'Alternate UAC account refused'}
    Add-Type -TypeDefinition $source['EwP.NativeEtw.cs'] -Language CSharp
    if ([EwP.F11.WindowsEtwApi]::ProcessIsElevated([int]$run.launcherPid)) {throw 'Launcher must remain ordinary-user'}
    . ([scriptblock]::Create($source['native_http_metadata.ps1']))
    $provider=Get-WinEvent -ListProvider 'Microsoft-Windows-WinINet'
    if ($provider.Id.ToString() -ne '43d1a55c-76d6-4f7e-995c-64c711e5cafe') {throw 'Unexpected HTTP provider'}
    Write-ProbeJson (Join-Path $RunDirectory 'worker-ready.json') @{status='READY';sid=$identity.sid.Value}
    foreach ($case in Get-ProbeCases) {
        $phase='wait-'+$case;$caseDirectory=Join-Path $RunDirectory $case
        $wait=[Diagnostics.Stopwatch]::StartNew();$probe=$null
        while ($wait.Elapsed.TotalSeconds -lt 90) {
            $probe=Read-ProbeJson (Join-Path $caseDirectory 'probe.json')
            if ($probe -and $probe.status -eq 'READY') {break}
            if ($probe -and $probe.status.StartsWith('FAILED')) {throw 'Synthetic window failed'}
            if (!(Get-Process -Id ([int]$run.launcherPid) -ErrorAction SilentlyContinue)) {throw 'Launcher exited'}
            Start-Sleep -Milliseconds 100
        }
        if (!$probe -or $probe.status -ne 'READY') {throw 'No fresh synthetic browser'}
        $hostProcess=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$probe.hostPid)
        $browser=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$probe.browserPid)
        $expectedHost=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe'
        if (!$hostProcess -or !$browser -or $hostProcess.ExecutablePath -ne $expectedHost -or $hostProcess.ParentProcessId -ne $run.launcherPid -or $browser.ParentProcessId -ne $hostProcess.ProcessId -or $browser.Name -ine 'msedgewebview2.exe') {throw 'Probe ancestry mismatch'}
        $reportedBirth=[datetime]::Parse($probe.hostBirthUtc).ToUniversalTime()
        # CIM truncates FILETIME to microseconds; compare UTC instants, not serialized precision.
        if ([Math]::Abs(($hostProcess.CreationDate.ToUniversalTime()-$reportedBirth).TotalMilliseconds) -gt 1 -or $hostProcess.CreationDate -lt $launcher.CreationDate -or $browser.CreationDate -lt $hostProcess.CreationDate) {throw 'Probe birth mismatch'}
        foreach ($process in @($hostProcess,$browser)) {
            if ((Invoke-CimMethod -InputObject $process -MethodName GetOwnerSid).Sid -ne $identity.sid.Value -or [EwP.F11.WindowsEtwApi]::ProcessIsElevated([int]$process.ProcessId)) {throw 'Probe account/elevation mismatch'}
        }
        if ($probe.requestedPrivate -ne (Get-ProbePrivateMode $case) -or $probe.effectivePrivate -ne $probe.requestedPrivate -or $probe.osAccountSsoRequested) {throw 'Mode/SSO mismatch'}
        $browserId=[int]$browser.ProcessId;$birth=$browser.CreationDate.ToUniversalTime()
        function Assert-ProbeBrowser {
            $current=Get-CimInstance Win32_Process -Filter ('ProcessId = '+$browserId)
            if (!$current -or $current.CreationDate.ToUniversalTime() -ne $birth -or $current.ParentProcessId -ne $hostProcess.ProcessId) {throw 'Browser exit/reuse'}
        }
        $phase='enable-'+$case;$sessionName='EwP-F11-Native-'+[guid]::NewGuid().ToString('N')
        $session=[EwP.F11.Controller]::new($sessionName,(Join-Path $caseDirectory 'PRIVATE-metadata.etl'),[EwP.F11.WindowsEtwApi]::new())
        $stopped=$false;$session.Start();$watch=Start-ProbeWatchdog $sessionName ([int]$run.seconds+30)
        Assert-ProbeBrowser;$from=[datetime]::UtcNow
        $session.EnableMetadataOnly($provider.Id,$browserId);Assert-ProbeBrowser
        Write-ProbeJson (Join-Path $caseDirectory 'enabled.json') @{enabledUtc=$from.ToString('o')}
        $phase='observe-'+$case;$clock=[Diagnostics.Stopwatch]::StartNew();$rows=[Collections.Generic.List[object]]::new();$queryErrors=0;$rounds=0
        while ($clock.Elapsed.TotalSeconds -lt $run.seconds) {
            Assert-ProbeBrowser
            if ($watch.process.HasExited) {throw 'Watchdog ended early'}
            $errors=@();$time=[datetime]::UtcNow;$rounds++
            foreach ($socket in @(Get-NetTCPConnection -OwningProcess $browserId -ErrorAction SilentlyContinue -ErrorVariable errors)) {
                $address=Get-EwPPublicHost ([string]$socket.RemoteAddress)
                if ($address -and [int]$socket.OwningProcess -eq $browserId) {$rows.Add(@{timeUtc=$time.ToString('o');address=$address;port=[int]$socket.RemotePort;ownerMatches=$true})}
            }
            foreach ($errorRecord in $errors) {if ($errorRecord.FullyQualifiedErrorId -notmatch 'CmdletizationQuery_NotFound') {$queryErrors++}}
            Start-Sleep -Milliseconds 400
        }
        $to=[datetime]::UtcNow;$observed=$clock.Elapsed.TotalSeconds;$phase='stop-'+$case;$stopped=$session.Stop()
        if (!$stopped) {throw 'Owned trace STOP failed'}
        $null=$watch.cancel.Set();$null=$watch.process.WaitForExit(5000)
        $events=[Collections.Generic.List[object]]::new();$readErrors=@();$seen=0;$scopeErrors=0;$connections=@{};$unresolved=0
        $phase='reduce-'+$case
        Get-WinEvent -Path (Join-Path $caseDirectory 'PRIVATE-metadata.etl') -Oldest -ErrorAction SilentlyContinue -ErrorVariable readErrors | ForEach-Object {
            try {
                $seen++;if ($seen -gt 10000) {throw 'Event bound exceeded'}
                if ($_.ProviderId -ne $provider.Id) {return} # ETL infrastructure is not HTTP.
                if ($_.ProcessId -ne $browserId -or $_.Id -notin @(101,103,104,203,305)) {$scopeErrors++;return}
                $xml=$_.ToXml()
                $event=ConvertTo-EwPHttpMetadata -Xml $xml -ExpectedPid $browserId -ProviderIds @($provider.Id.ToString()) -FromUtc $from -ToUtc $to
                if (!$event) {return}
                if ($_.Id -in @(103,104)) {
                    # The OS decoder handles the manifest's counted-length fields; no raw values export.
                    $doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null;$doc.LoadXml($xml)
                    if ($_.Id -eq 103) {
                        $handle=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ConnectionHandle"]')
                        $server=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ServerName"]')
                        if ($handle -and $server -and $server.InnerText -ieq 'substrate.office.com') {$connections[$handle.InnerText]=$true}
                    } else {
                        $node=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ObjectName"]')
                        $parentHandle=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ParentHandle"]')
                        if ($node) {
                            $category=Get-EwPFixedIdentityRoute $node.InnerText
                            if ($category) {
                                if ($parentHandle -and $connections.ContainsKey($parentHandle.InnerText)) {$event.fields['routeClass']=$category} else {$unresolved++}
                            }
                        }
                    }
                }
                $events.Add($event)
            } finally {$_.Dispose()}
        }
        $failures=@($readErrors | Where-Object {$_.FullyQualifiedErrorId -notmatch 'NoMatchingEventsFound'})
        $status='COLLECTED'
        if ($queryErrors -or $failures.Count -or $scopeErrors -or $unresolved -or $session.EventsLost -or $session.BuffersLost -or ([long]$session.BuffersWritten*64KB -ge 64MB)) {$status='INCOMPLETE'}
        $report=@{schema='ewp-f11-hardening-trace-v1';case=$case;status=$status;startupGapSeconds=[Math]::Round(($from-$birth).TotalSeconds,4);
            observedSeconds=[Math]::Round($observed,2);enabledUtc=$from.ToString('o');endUtc=$to.ToString('o');browserPid=$browserId;browserBirthUtc=$birth.ToString('o');stopConfirmed=$true;
            eventFilterIds=@(101,103,104,203,305);pidFilter=$true;sourceScopeErrors=$scopeErrors;unresolvedTargetHandles=$unresolved;eventsLost=$session.EventsLost;buffersLost=$session.BuffersLost;
            readErrors=$failures.Count;socketReadErrors=$queryErrors;socketRounds=$rounds;publicIpv4Samples=@($rows.ToArray());events=@($events.ToArray());
            identityRequestCount=@($events | Where-Object {$_.fields.ContainsKey('routeClass')}).Count;rawIncluded=$false;headerCaptureRequested=$false}
        Write-ProbeJson (Join-Path $caseDirectory 'trace.json') $report
        $session.Dispose();$session=$null;$watch.cancel.Dispose();$watch.process.Dispose();$watch=$null
        # Parent closes only its own synthetic window after reading this completion marker.
    }
    Write-ProbeJson (Join-Path $RunDirectory 'worker-complete.json') @{status='COLLECTED'}
} catch {
    Write-Host ('Probe collector FAILED at '+$phase+'; '+$_.Exception.GetType().FullName+' / '+[int]$_.Exception.HResult)
    if ($validatedDirectory) {
        $failure=@{status='FAILED';phase=$phase;errorType=$_.Exception.GetType().FullName;errorCode=[int]$_.Exception.HResult}
        if ($session) {$failure.etwCode=$session.LastCode;$failure.traceSession=$sessionName;$failure.manualStop='logman.exe stop '+$sessionName+' -ets'}
        try {Write-ProbeJson (Join-Path $RunDirectory 'worker-failure.json') $failure} catch { }
    }
    exit 2
} finally {
    if ($session) {
        if (!$stopped) {try {$stopped=$session.Stop()} catch {$stopped=$false}}
        if ($stopped) {if ($watch) {$null=$watch.cancel.Set()};$session.Dispose()}
        else {Write-Host ('If the watchdog is interrupted, stop ONLY: logman.exe stop '+$sessionName+' -ets')}
    }
    if ($watch) {$watch.cancel.Dispose();$watch.process.Dispose()}
    if ($failure -and $validatedDirectory) {$failure.stopConfirmed=$stopped;try {Write-ProbeJson (Join-Path $RunDirectory 'worker-failure.json') $failure} catch { }}
}
