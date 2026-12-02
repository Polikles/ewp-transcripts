#requires -Version 5.1
# Elevated scoped helper. Optional main-filter mode also owns one temporary firewall rule.
# NEVER launches/elevates the installed application.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$RunDirectory)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$script:TagCiMutationUncertain=$false
$phase='verify';$valid=$false;$intent=$false;$watch=$null;$report=$null;$mainTrace=$null;$filterMode=$false
try {
    . (Join-Path $PSScriptRoot 'F11.TagTrial.Common.ps1');$source=Import-TagTrialKit $PSScriptRoot
    $id=Get-TagTrialGuid $RunDirectory;$identity=Get-ProbeWindowsIdentity
    if (!$identity.admin -or ![Environment]::Is64BitProcess) {throw 'Same-account x64 administrator helper required'}
    Assert-ProbePrivateDirectory $RunDirectory $identity.sid;$valid=$true
    $run=Read-ProbeJson (Join-Path $RunDirectory 'trial.json')
    if (!$run -or $run.schema -ne 'ewp-tag-trial-v1' -or $run.sid -ne $identity.sid.Value) {throw 'Trial identity mismatch'}
    $filterMode=$run.PSObject.Properties['mode'] -and $run.mode -eq 'main-filter'
    if ($filterMode) {
        foreach ($name in @('F11.MainFilter.Common.ps1','EwP.NativeEtw.cs','native_http_metadata.ps1')) {if (!$source.ContainsKey($name)) {throw 'Incomplete main-filter kit'}}
        . ([scriptblock]::Create($source['F11.MainFilter.Common.ps1']))
        . ([scriptblock]::Create($source['native_http_metadata.ps1']))
        Add-Type -TypeDefinition $source['EwP.NativeEtw.cs'] -Language CSharp
        Import-MainFilterSystemModule
        if ([IO.DriveInfo]::new([IO.Path]::GetPathRoot($RunDirectory)).AvailableFreeSpace -lt 320MB) {throw 'Metadata trace needs 320 MiB free'}
    }
    $parent=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$run.parentPid)
    if (!$parent -or $parent.CreationDate.ToUniversalTime().ToString('o') -ne $run.parentBirthUtc -or (Invoke-CimMethod -InputObject $parent -MethodName GetOwnerSid).Sid -ne $identity.sid.Value) {throw 'Ordinary parent instance mismatch'}
    $report=@{schema='ewp-tag-trial-result-v1';status='INCOMPLETE';policyId=$id.ToString('B');networkRulesChanged=$false;networkIsolationQualified=$false;roles=@();otherTokenValuesExported=$false;childDepth=1;capture='single live marker snapshot, main browsers and direct WebView children';activationAttempted=$false;policyCompilationCompleted=$false;policySchemaValidated=$false}
    function Assert-TagParent {
        $current=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$run.parentPid)
        if (!$current -or $current.CreationDate.ToUniversalTime().ToString('o') -ne $run.parentBirthUtc) {$report.failureCode='LAUNCHER_INSTANCE_CHANGED';throw 'Launcher exited/reused'}
    }
    $phase='load-inspector';Add-Type -TypeDefinition $source['EwP.AppIdToken.cs'] -Language CSharp
    if ([EwP.AppId.MarkerReader]::IsElevated([int]$run.parentPid)) {throw 'Launcher must remain ordinary-user'}
    $phase='validate-host';Assert-ProbePlainPath $run.hostExe
    if ([Diagnostics.FileVersionInfo]::GetVersionInfo($run.hostExe).OriginalFilename -cne 'EwP.Transcripts.dll') {throw 'Host original filename changed; do not broaden selector'}
    $module=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\Modules\ConfigCI\ConfigCI.psd1'
    Assert-ProbePlainPath $module;Import-Module -Name $module -ErrorAction Stop -WarningAction SilentlyContinue
    $convert=Get-Command ConfigCI\ConvertFrom-CIPolicy
    if ($convert.Module.ModuleBase -ine [IO.Path]::GetDirectoryName($module)) {throw 'Unexpected compiler module'}
    $phase='prepare-tag-policy';$key=$(if ($filterMode) {(Get-MainFilterSpec $id).key} else {'EwP-F11-Trial-'+$id.ToString('N')})
    $template=Join-Path $PSScriptRoot 'AppId-tag-template.xml';$doc=Read-TagPolicy $template ([guid]::Empty) 'EwP-F11-Trial-TEMPLATE'
    foreach ($name in @('PolicyID','BasePolicyID')) {$doc.SelectSingleNode('/*/*[local-name()="'+$name+'"]').InnerText=$id.ToString('B')}
    $doc.SelectSingleNode('//*[local-name()="AppIDTag"]').SetAttribute('Key',$key)
    $xml=Join-Path $RunDirectory 'PRIVATE-trial.xml';$cip=Join-Path $RunDirectory 'PRIVATE-trial.cip';$doc.Save($xml)
    $null=Read-TagPolicy $xml $id $key
    $phase='validate-windows-policy-schema'
    $schema=Join-Path ([Environment]::GetFolderPath('Windows')) 'schemas\CodeIntegrity\cipolicy.xsd'
    $validation=Test-TagPolicySchema $xml $schema;$report.schemaIssues=$validation.issues
    if (!$validation.valid) {throw 'Tag policy rejected by installed Windows schema'}
    $report.policySchemaValidated=$true
    $phase='compile-tag-policy'
    & $convert $xml $cip | Out-Null
    Assert-ProbePlainPath $cip
    if ((Get-Item -LiteralPath $cip).Length -gt 1MB) {throw 'Compiled policy size limit'}
    $report.policyCompilationCompleted=$true
    $phase='verify-new-policy-identity'
    if ((Get-OwnedTagPolicy $id).present) {throw 'Policy GUID already exists; no replacement allowed'}
    $journal=@{schema='ewp-tag-trial-journal-v1';policyId=$id.ToString('B');preexistingAbsent=$true;activationIntent=$true;cipSha256=(Get-FileHash -LiteralPath $cip -Algorithm SHA256).Hash;mode=$(if ($filterMode) {'main-filter'} else {'tag-only'})}
    Write-ProbeJson (Join-Path $RunDirectory 'journal.json') $journal
    # Independent cleanup process; only this random GUID, same protected journal checks.
    $script=Join-Path $PSScriptRoot 'Undo-EwPAppIdTagTrial.ps1';$eventName='Local\EwP-F11-Tag-'+$id.ToString('N')
    $cancel=[Threading.EventWaitHandle]::new($false,[Threading.EventResetMode]::ManualReset,$eventName)
    $code="`$event=[Threading.EventWaitHandle]::OpenExisting('"+$eventName+"');try {if (!`$event.WaitOne(300000)) {& '"+$script.Replace("'","''")+"' -RunDirectory '"+$RunDirectory.Replace("'","''")+"'}} finally {`$event.Dispose()}"
    $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe';$start.UseShellExecute=$false;$start.CreateNoWindow=$true
    $start.Arguments='-NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand '+[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($code))
    $watch=@{cancel=$cancel;process=[Diagnostics.Process]::Start($start)}
    $phase='activate-owned-tag-policy';$intent=$true;$report.activationAttempted=$true
    $null=Invoke-TagCi -Arguments @('-up',$cip,'-json')
    if (!(Get-OwnedTagPolicy $id).present) {throw 'Owned policy not listed after update; no app launch requested'}
    if ($filterMode) {
        $phase='activate-owned-main-filter';$report.networkRuleAttempted=$true
        # A partial creation/verification failure can still have changed the rule store.
        $report.networkRulesChanged=$null
        Add-OwnedMainFilter $RunDirectory $journal
        $report.networkRulesChanged=$true;$report.mainFilterRuleVerified=$true;$report.childrenOutsideFilterScope=$true
    }
    $activated=[datetime]::UtcNow
    $report.policyAcceptedByTool=$true
    Write-ProbeJson (Join-Path $RunDirectory 'policy-ready.json') @{ready=$true}
    $phase='wait-target';$clock=[Diagnostics.Stopwatch]::StartNew();$hostProcess=$null;$browser=$null
    $report.targetDiscovery=@{expectedDesktopHostSeen=$false;multipleExpectedHostsSeen=$false;directBrowserSeen=$false}
    while ($clock.Elapsed.TotalSeconds -lt 100) {
        Assert-TagParent
        $snapshot=Get-TagTargetSnapshot $run.hostExe $activated;$hosts=@($snapshot.hosts)
        if ($hosts.Count) {$report.targetDiscovery.expectedDesktopHostSeen=$true}
        if ($hosts.Count -gt 1) {$report.targetDiscovery.multipleExpectedHostsSeen=$true;Start-Sleep -Milliseconds 250;continue}
        if ($hosts.Count -eq 1) {
            $hostProcess=$hosts[0]
            if ($snapshot.browser) {$browser=$snapshot.browser;$report.targetDiscovery.directBrowserSeen=$true;break}
            # Wait out a temporary bootstrap process; never choose the first of several.
        }
        Start-Sleep -Milliseconds 250
    }
    $report.targetWaitSeconds=[math]::Round($clock.Elapsed.TotalSeconds,2)
    if (!$browser) {$report.failureCode='TARGET_BROWSER_NOT_DISCOVERED';throw 'No fresh ordinary EwP browser; close normally and retain results'}
    $phase='validate-target-instance'
    if ((Invoke-CimMethod -InputObject $hostProcess -MethodName GetOwnerSid).Sid -ne $identity.sid.Value) {throw 'Target user mismatch'}
    if ([EwP.AppId.MarkerReader]::IsElevated([int]$hostProcess.ProcessId)) {throw 'Target app must remain ordinary-user'}
    if ($filterMode) {
        $phase='start-main-metadata-trace'
        if ((Invoke-CimMethod -InputObject $browser -MethodName GetOwnerSid).Sid -ne $identity.sid.Value -or [EwP.AppId.MarkerReader]::IsElevated([int]$browser.ProcessId)) {throw 'Browser identity mismatch'}
        $mainTrace=Start-OwnMainTrace $RunDirectory $browser
    }
    $phase='wait-control';Write-ProbeJson (Join-Path $RunDirectory 'start-control.json') @{ready=$true}
    $clock.Restart();$control=$null
    while ($clock.Elapsed.TotalSeconds -lt 40) {
        $control=Read-ProbeJson (Join-Path (Join-Path $RunDirectory 'A1') 'probe.json')
        if ($control -and $control.status -eq 'READY' -and $control.pageReady) {break}
        Assert-TagParent
        Start-Sleep -Milliseconds 200
    }
    if (!$control -or !$control.pageReady) {throw 'Control browser not ready'}
    $controlHost=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$control.hostPid)
    $controlBrowser=Get-CimInstance Win32_Process -Filter ('ProcessId = '+[int]$control.browserPid)
    $expected=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe'
    if (!$controlHost -or !$controlBrowser -or $controlHost.ParentProcessId -ne $run.parentPid -or $controlHost.ExecutablePath -ine $expected -or $controlBrowser.ParentProcessId -ne $controlHost.ProcessId -or $controlBrowser.Name -ine 'msedgewebview2.exe' -or $controlBrowser.ExecutablePath -ine $browser.ExecutablePath -or $controlHost.CreationDate.ToUniversalTime() -lt $activated) {throw 'Control ancestry/runtime mismatch'}
    if ([EwP.AppId.MarkerReader]::IsElevated([int]$controlHost.ProcessId)) {throw 'Control must remain ordinary-user'}
    Start-Sleep -Seconds 2
    $phase='measure-markers';$marker='POLICYAPPID://'+$key
    Assert-TagParent
    function Inspect-TagProcess($Process,[string]$Role) {
        if ((Invoke-CimMethod -InputObject $Process -MethodName GetOwnerSid).Sid -ne $identity.sid.Value) {throw 'Process owner mismatch'}
        if ([EwP.AppId.MarkerReader]::IsElevated([int]$Process.ProcessId)) {throw 'Measured process must remain ordinary-user'}
        $value=[EwP.AppId.MarkerReader]::Read([int]$Process.ProcessId,$marker)
        $now=Get-CimInstance Win32_Process -Filter ('ProcessId = '+$Process.ProcessId)
        if (!$now -or $now.CreationDate -ne $Process.CreationDate) {throw 'Process exit/reuse during measurement'}
        return @{role=$Role;status=$value.Status;errorCode=$value.ErrorCode;present=$value.Present;valueMatches=$value.ValueMatches;disabled=$value.Disabled;markerFlags=$value.MarkerFlags}
    }
    $rows=@((Inspect-TagProcess $browser 'target-browser'),(Inspect-TagProcess $controlBrowser 'control-browser'))
    $report.roles=$rows
    foreach ($pair in @(@{root=$browser;role='target-child'},@{root=$controlBrowser;role='control-child'})) {
        foreach ($child in @(Get-CimInstance Win32_Process -Filter ('ParentProcessId = '+$pair.root.ProcessId) | Where-Object {$_.Name -ieq 'msedgewebview2.exe'})) {
            if ($child.ExecutablePath -ine $browser.ExecutablePath -or $child.CreationDate -lt $pair.root.CreationDate) {throw 'Child runtime/birth mismatch'}
            if ($rows.Count -gt 30) {throw 'Child count limit'};$rows+=Inspect-TagProcess $child $pair.role;$report.roles=$rows
        }
    }
    $report.roles=$rows;$report.runtimeVersion=$control.runtimeVersion;$report.sameRuntimeExecutable=$true
    $report.status=Get-TagTrialResult $rows
    if ($filterMode) {
        $report.tagScopeStatus=$report.status
        if ($report.status -ne 'PARTIAL_TARGET_TAG_COVERAGE' -or @($rows | Where-Object {$_.role -eq 'target-child' -and $_.present}).Count) {throw 'Expected main-only marker scope changed'}
        $phase='observe-main-filter';Write-ProbeJson (Join-Path $RunDirectory 'filter-observing.json') @{seconds=60}
        $clock.Restart();$socketRounds=0;$socketErrors=0;$nonLoopbackEstablished=0
        while ($clock.Elapsed.TotalSeconds -lt 60) {
            Assert-TagParent
            $current=Get-CimInstance Win32_Process -Filter ('ProcessId = '+$browser.ProcessId)
            if (!$current -or $current.CreationDate -ne $browser.CreationDate) {throw 'Browser exited/reused during observation'}
            $errors=@();$socketRounds++
            foreach ($socket in @(Get-NetTCPConnection -OwningProcess $browser.ProcessId -State Established -ErrorAction SilentlyContinue -ErrorVariable errors)) {
                $ip=[Net.IPAddress]::Parse($socket.RemoteAddress);if (![Net.IPAddress]::IsLoopback($ip)) {$nonLoopbackEstablished++}
            }
            $socketErrors+=@($errors | Where-Object {$_.FullyQualifiedErrorId -notmatch 'CmdletizationQuery_NotFound'}).Count
            Start-Sleep -Milliseconds 500
        }
        $phase='stop-main-metadata-trace'
        if (!(Stop-OwnMainTrace $mainTrace)) {throw 'Owned trace STOP unconfirmed'}
        $summary=Read-MainTraceSummary $RunDirectory $mainTrace
        $summary.socketRounds=$socketRounds;$summary.socketErrors=$socketErrors;$summary.nonLoopbackEstablishedSamples=$nonLoopbackEstablished
        Write-ProbeJson (Join-Path $RunDirectory 'main-network.json') $summary
        $report.status='MAIN_FILTER_OBSERVED_REVIEW_REQUIRED'
    }
} catch {
    if ($valid) {
        if (!$report) {$report=@{schema='ewp-tag-trial-result-v1';networkRulesChanged=$false;networkIsolationQualified=$false}}
        $report.status='FAILED';$report.phase=$phase;$report.errorType=$_.Exception.GetType().FullName;$report.errorCode=[int]$_.Exception.HResult
        $report.errorLocation=Get-TagFailureLocation $_
    }
} finally {
    if ($mainTrace) {
        try {$stopped=Stop-OwnMainTrace $mainTrace;if ($report) {$report.traceCleanupConfirmed=$stopped};if ($stopped) {$mainTrace.controller.Dispose()};$mainTrace.watch.cancel.Dispose();$mainTrace.watch.process.Dispose()} catch {if ($report) {$report.traceCleanupConfirmed=$false}}
    }
    if ($valid) {
        if ($filterMode -and (Get-Variable -Name MainFilterEvidence -Scope Script -ErrorAction SilentlyContinue)) {$report.mainFilterPreparation=($script:MainFilterEvidence | ConvertTo-Json -Depth 10 | ConvertFrom-Json)}
        $report.activationAttempted=$intent
        if ($intent) {
            $report.cleanupMode='OWNED_POLICY_REMOVAL'
            try {$cleanup=Remove-OwnedTagPolicy $RunDirectory;$report.cleanupConfirmed=$cleanup.confirmed} catch {$report.cleanupConfirmed=$false;$report.cleanupErrorType=$_.Exception.GetType().FullName;$report.cleanupErrorCode=[int]$_.Exception.HResult}
        } else {$report.cleanupConfirmed=$true;$report.cleanupMode='NOT_ACTIVATED'}
        if ($script:TagCiMutationUncertain) {$report.cleanupConfirmed=$false;$report.mutationTimeoutNeedsFollowup=$true}
        if ($watch) {
            if ($report.cleanupConfirmed) {$null=$watch.cancel.Set();$null=$watch.process.WaitForExit(5000)}
            $watch.cancel.Dispose();$watch.process.Dispose()
        }
        Write-ProbeJson (Join-Path $RunDirectory 'trial-result.json') $report
    }
}
