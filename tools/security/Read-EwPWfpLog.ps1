#requires -Version 5.1
[CmdletBinding()]
param([string]$RunDirectory,[switch]$SelfTest)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$phase='verify-kit';$output=$null
try {
    $seen=@{};$source=@{}
    $part=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot 'SHA256SUMS.txt'))
    while ($part) {if ((Get-Item -LiteralPath $part -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked manifest'};$next=[IO.Path]::GetDirectoryName($part);if (!$next -or $next -eq $part) {break};$part=$next}
    foreach ($line in Get-Content -LiteralPath (Join-Path $PSScriptRoot 'SHA256SUMS.txt')) {
        if ($line -cnotmatch '^([a-f0-9]{64})  ([A-Za-z0-9_.-]+)$') {throw 'Invalid manifest'}
        $hash=$Matches[1];$name=$Matches[2];if ($seen.ContainsKey($name)) {throw 'Duplicate manifest entry'};$seen[$name]=$true
        $path=Join-Path $PSScriptRoot $name
        # Check links before loading any helper code.
        $part=[IO.Path]::GetFullPath($path)
        while ($part) {if ((Get-Item -LiteralPath $part -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked kit'};$next=[IO.Path]::GetDirectoryName($part);if (!$next -or $next -eq $part) {break};$part=$next}
        if ((Get-Item -LiteralPath $path).Length -gt 1MB -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $hash) {throw 'Kit integrity failure'}
        if ($name.EndsWith('.ps1')) {$source[$name]=[IO.File]::ReadAllText($path)}
    }
    foreach ($name in @('Read-EwPWfpLog.ps1','F11.WfpLog.Common.ps1','Test-EwPWfpLog.ps1')) {if (!$source.ContainsKey($name)) {throw 'Incomplete kit'}}
    . ([scriptblock]::Create($source['F11.WfpLog.Common.ps1']))
    if ($SelfTest) {. ([scriptblock]::Create($source['Test-EwPWfpLog.ps1']));Invoke-WfpLogSelfTests;exit 0}
    $phase='preflight'
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or !$RunDirectory) {throw 'Windows and explicit prior RunDirectory required'}
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent();$sid=$identity.User
    if (!([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'Run in same-account administrator PowerShell to read Security log'}
    $run=[IO.Path]::GetFullPath($RunDirectory).TrimEnd('\');$parent=Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState'
    if ($run.StartsWith('\\') -or [IO.DriveInfo]::new([IO.Path]::GetPathRoot($run)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Original local fixed-disk trial required'}
    if ([IO.Path]::GetDirectoryName($run) -ine $parent -or [IO.Path]::GetFileName($run) -cnotmatch '^F11-AppIdTrial-\d{8}-\d{6}-\d{3}-([0-9a-f]{32})$') {throw 'Wrong prior trial scope'}
    $trialId=[guid]::ParseExact($Matches[1],'N');$ownRule='EwP.F11.MainFilter.'+$trialId.ToString('N');Assert-WfpPlainPath $run
    $acl=Get-Acl -LiteralPath $run
    if (!$acl.AreAccessRulesProtected -or $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $sid.Value) {throw 'Trial owner/protection mismatch'}
    foreach ($grant in $acl.Access) {if ($grant.AccessControlType -eq 'Allow' -and $grant.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin @($sid.Value,'S-1-5-18')) {throw 'Unexpected trial access grant'}}
    $trial=Read-WfpJson (Join-Path $run 'trial.json');$result=Read-WfpJson (Join-Path $run 'trial-result.json');$network=Read-WfpJson (Join-Path $run 'main-network.json')
    if ($trial.schema -ne 'ewp-tag-trial-v1' -or $result.schema -ne 'ewp-tag-trial-result-v1' -or $network.schema -ne 'ewp-main-filter-observation-v1') {throw 'Unknown prior trial schema'}
    if ($trial.sid -ne $sid.Value -or $trial.mode -ne 'main-filter' -or [guid]$result.policyId -ne $trialId -or $result.status -ne 'MAIN_FILTER_OBSERVED_REVIEW_REQUIRED' -or !$result.cleanupConfirmed -or !$result.traceCleanupConfirmed) {throw 'Completed own main-filter trial required'}
    if (!$network.pidScoped -or $network.scopeErrors -or $network.readErrors -or $network.eventsLost -or $network.buffersLost -or $network.bufferLimitReached) {throw 'Prior trace scope/loss check failed'}
    $etl=Join-Path $run 'PRIVATE-main-metadata.etl';Assert-WfpPlainPath $etl;$file=Get-Item -LiteralPath $etl
    if ([Management.Automation.WildcardPattern]::ContainsWildcardCharacters($etl)) {throw 'Wildcard path unsupported; no expanded input'}
    if ($file.Length -gt 66MB) {throw 'Trace size bound'}
    $from=$file.CreationTimeUtc;$to=$file.LastWriteTimeUtc
    if (($to-$from).TotalSeconds -lt 1 -or ($to-$from).TotalSeconds -gt 180 -or [math]::Abs(($to-$from).TotalSeconds-$network.observedSeconds) -gt 10) {throw 'Original trace timestamps do not bound completed observation; no broad fallback'}
    $phase='read-own-trace-identity';$tracePid=$null;$count=0
    Microsoft.PowerShell.Diagnostics\Get-WinEvent -Path $etl -Oldest | ForEach-Object {
        $record=$_
        try {
            if ($null -eq $record.ProviderId -or $record.ProviderId -ne [guid]'43d1a55c-76d6-4f7e-995c-64c711e5cafe') {return}
            if ($record.Id -notin @(101,103,104,203,305) -or $record.TimeCreated.ToUniversalTime() -lt $from -or $record.TimeCreated.ToUniversalTime() -gt $to) {throw 'Trace scope mismatch'}
            $count++;if ($count -gt 10000) {throw 'Trace count bound'}
            if ($null -eq $tracePid) {$tracePid=[int]$record.ProcessId}
            if ([int]$record.ProcessId -ne $tracePid) {throw 'Multiple trace processes'}
        } finally {$record.Dispose()}
    }
    if ($null -eq $tracePid -or $count -ne $network.nativeEvents) {throw 'Trace identity/count mismatch'}
    $phase='read-existing-security-events';$query=Get-WfpQuery $tracePid $from $to
    $summary=@{schema='ewp-wfp-existing-log-v1';status='NO_MATCHING_RECORDED_DENIALS';querySeconds=[math]::Round(($to-$from).TotalSeconds,3);traceEvents=$count;denials=0;ownRuleDenials=0;ownRuleNonLoopbackTcp443=0;originUnavailable=0;readErrors=0;scopeErrors=0;policyChanged=$false;newCapture=$false;rawIncluded=$false;wholeApplicationIsolation=$false}
    $readErrors=@()
    Microsoft.PowerShell.Diagnostics\Get-WinEvent -LogName Security -FilterXPath $query -MaxEvents 2001 -ErrorAction SilentlyContinue -ErrorVariable readErrors | ForEach-Object {
        $record=$_
        try {
            $summary.denials++;if ($summary.denials -gt 2000) {throw 'Security event bound'}
            $row=Convert-WfpDenial $record.ToXml() $tracePid $from $to $ownRule
            if (!$row.originAvailable) {$summary.originUnavailable++}
            if ($row.ownRule) {$summary.ownRuleDenials++;if ($row.nonLoopback -and $row.tcp443) {$summary.ownRuleNonLoopbackTcp443++}}
        } catch {$summary.scopeErrors++} finally {$record.Dispose()}
    }
    $summary.readErrors=@($readErrors | Where-Object {$_.FullyQualifiedErrorId -notmatch 'NoMatchingEventsFound'}).Count
    if ($summary.scopeErrors) {$summary.status='INCONCLUSIVE_SCOPE_ERROR'}
    elseif ($summary.readErrors) {$summary.status='SECURITY_LOG_UNAVAILABLE'}
    elseif ($summary.ownRuleDenials) {$summary.status='OWN_RULE_DENIAL_RECORDED'}
    elseif ($summary.denials) {$summary.status='DENIALS_WITHOUT_OWN_RULE_ATTRIBUTION'}
    $phase='write-minimized-result'
    $output=Join-Path $parent ('F11-WfpLog-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N'));New-Item -ItemType Directory -Path $output | Out-Null
    $private=[Security.AccessControl.DirectorySecurity]::new();$private.SetOwner($sid);$private.SetAccessRuleProtection($true,$false)
    foreach ($ownerSid in @($sid,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {$private.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($ownerSid,[Security.AccessControl.FileSystemRights]::FullControl,[Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit',[Security.AccessControl.PropagationFlags]::None,[Security.AccessControl.AccessControlType]::Allow))};Set-Acl -LiteralPath $output -AclObject $private
    $zip=Export-WfpLogResult $output $summary
    Write-Host ('Result: '+$summary.status);Write-Host ('Send ONLY metadata ZIP: '+$zip)
    Write-Host 'No audit/firewall policy changed. Missing events do not prove that no connection was blocked.'
} catch {Write-Host ('Read-only check stopped at '+$phase+'; '+$_.Exception.GetType().FullName+' / '+[int]$_.Exception.HResult);exit 2}
