# Narrow experimental rule and metadata-only observation. No global firewall/audit changes.
function Get-MainFilterSpec([guid]$Id) {
    return @{name=('EwP.F11.MainFilter.'+$Id.ToString('N'));key=('EwP.F11.Filter.'+$Id.ToString('N'));
        ranges=@('0.0.0.0-126.255.255.255','128.0.0.0-255.255.255.255','::2-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff')}
}
function Import-MainFilterSystemModule {
    $path=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\Modules\NetSecurity\NetSecurity.psd1'
    Assert-ProbePlainPath $path;Import-Module -Name $path -ErrorAction Stop -WarningAction SilentlyContinue
    foreach ($name in @('New-NetFirewallRule','Get-NetFirewallRule','Remove-NetFirewallRule','Set-NetFirewallRule','Get-NetFirewallApplicationFilter','Get-NetFirewallAddressFilter','Get-NetFirewallPortFilter','Get-NetFirewallProfile')) {
        if ((Get-Command ('NetSecurity\'+$name)).Module.ModuleBase -ine [IO.Path]::GetDirectoryName($path)) {throw 'Unexpected firewall module'}
    }
    if (!(Get-Command NetSecurity\New-NetFirewallRule).Parameters.ContainsKey('PolicyAppId')) {throw 'PolicyAppId unsupported; no path-only fallback'}
}
function Get-OwnMainRule([string]$Name,[string]$Store) {
    if ($Name -notmatch '^EwP\.F11\.MainFilter\.[0-9a-f]{32}$' -or $Store -notin @('PersistentStore','ActiveStore')) {throw 'Invalid own rule scope'}
    $errors=@();$rules=@(NetSecurity\Get-NetFirewallRule -PolicyStore $Store -Name $Name -ErrorAction SilentlyContinue -ErrorVariable errors)
    if (@($errors | Where-Object {$_.FullyQualifiedErrorId -notmatch 'CmdletizationQuery_NotFound'}).Count -or $rules.Count -gt 1) {throw 'Rule inventory unavailable/ambiguous'}
    return $rules
}
function Assert-MainRuleOwnership($Rule,$Spec) {
    if ($Rule.Name -cne $Spec.name -or $Rule.Group -cne $Spec.name -or [string]$Rule.PolicyStoreSourceType -ne 'Local') {throw 'Unknown firewall rule ownership'}
}
function Assert-MainRuleShape($Rule,$Spec,[string]$Enabled='True',[scriptblock]$ReadFilters={param($R) @{apps=@($R | NetSecurity\Get-NetFirewallApplicationFilter);addresses=@($R | NetSecurity\Get-NetFirewallAddressFilter);ports=@($R | NetSecurity\Get-NetFirewallPortFilter)}}) {
    Assert-MainRuleOwnership $Rule $Spec
    if ($Rule.Name -cne $Spec.name -or $Rule.Group -cne $Spec.name -or [string]$Rule.PolicyStoreSourceType -ne 'Local' -or [string]$Rule.Enabled -ne $Enabled -or [string]$Rule.Direction -ne 'Outbound' -or [string]$Rule.Action -ne 'Block' -or [string]$Rule.Profile -ne 'Any') {throw 'Unexpected owned firewall rule shape/source'}
    $f=& $ReadFilters $Rule;$apps=@($f.apps);$addresses=@($f.addresses);$ports=@($f.ports)
    if ($apps.Count -ne 1 -or $Rule.PolicyAppId -cne $Spec.key -or $apps[0].Program -ne 'Any' -or $apps[0].Package -ne 'Any' -or $addresses.Count -ne 1 -or $ports.Count -ne 1 -or [string]$ports[0].Protocol -ne 'Any' -or [string]$ports[0].LocalPort -ne 'Any' -or [string]$ports[0].RemotePort -ne 'Any') {throw 'Unexpected firewall filters'}
    if (@(Compare-Object @($addresses[0].RemoteAddress | Sort-Object) @($Spec.ranges | Sort-Object)).Count -or [string]$addresses[0].LocalAddress -ne 'Any') {throw 'Unexpected remote scope; loopback must remain excluded'}
}
function Add-OwnedMainFilter([string]$Directory,$Journal) {
    Import-MainFilterSystemModule;$id=Get-TagTrialGuid $Directory;$spec=Get-MainFilterSpec $id
    $profiles=@(NetSecurity\Get-NetFirewallProfile -PolicyStore ActiveStore)
    if ($profiles.Count -ne 3 -or @($profiles | Where-Object {[string]$_.Enabled -ne 'True' -or [string]$_.AllowLocalFirewallRules -eq 'False'}).Count) {throw 'Firewall disabled or local rules disallowed; no profile change'}
    foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Fresh rule identity already exists'} }
    $Journal.firewallPreexistingAbsent=$true;$Journal.firewallIntent=$true
    Write-ProbeJson (Join-Path $Directory 'journal.json') $Journal
    NetSecurity\New-NetFirewallRule -PolicyStore PersistentStore -Name $spec.name -DisplayName $spec.name -Group $spec.name -Enabled False -Profile Any -Direction Outbound -Action Block -Protocol Any -Program Any -PolicyAppId $spec.key -RemoteAddress $spec.ranges | Out-Null
    $pending=@(Get-OwnMainRule $spec.name 'PersistentStore');if ($pending.Count -ne 1) {throw 'Own disabled rule missing'}
    Assert-MainRuleShape $pending[0] $spec 'False'
    $pending[0] | NetSecurity\Set-NetFirewallRule -Enabled True -Confirm:$false
    foreach ($store in @('PersistentStore','ActiveStore')) {
        $rules=@(Get-OwnMainRule $spec.name $store);if ($rules.Count -ne 1) {throw 'Own rule absent from effective store'}
        Assert-MainRuleShape $rules[0] $spec
    }
}
function Remove-OwnedMainFilter([string]$Directory,$Journal) {
    if (!$Journal.PSObject.Properties['firewallIntent'] -or !$Journal.firewallIntent) {return}
    if (!$Journal.firewallPreexistingAbsent) {throw 'Own firewall provenance missing'}
    Import-MainFilterSystemModule;$spec=Get-MainFilterSpec (Get-TagTrialGuid $Directory)
    $rules=@(Get-OwnMainRule $spec.name 'PersistentStore')
    if ($rules.Count) {Assert-MainRuleOwnership $rules[0] $spec;$rules[0] | NetSecurity\Remove-NetFirewallRule -Confirm:$false}
    foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Own firewall rule still present'} }
    Write-ProbeJson (Join-Path $Directory 'filter-cleanup.json') @{confirmed=$true;ownRuleStillListed=$false}
}
function Start-MainTraceWatchdog([string]$SessionName) {
    if ($SessionName -notmatch '^EwP-F11-Native-[0-9a-f]{32}$') {throw 'Invalid trace ownership'}
    $name='Local\'+$SessionName+'-watchdog';$cancel=[Threading.EventWaitHandle]::new($false,[Threading.EventResetMode]::ManualReset,$name)
    $code="`$e=[Threading.EventWaitHandle]::OpenExisting('"+$name+"');try {if (!`$e.WaitOne(120000)) {& ([IO.Path]::Combine([Environment]::GetFolderPath('System'),'logman.exe')) stop '"+$SessionName+"' -ets | Out-Null}} finally {`$e.Dispose()}"
    $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe';$start.UseShellExecute=$false;$start.CreateNoWindow=$true
    $start.Arguments='-NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand '+[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($code))
    try {return @{cancel=$cancel;process=[Diagnostics.Process]::Start($start)}} catch {$cancel.Dispose();throw}
}
function Start-OwnMainTrace([string]$Directory,$Browser) {
    $provider=Get-WinEvent -ListProvider 'Microsoft-Windows-WinINet'
    if ($provider.Id.ToString() -ne '43d1a55c-76d6-4f7e-995c-64c711e5cafe') {throw 'Unexpected HTTP provider'}
    $name='EwP-F11-Native-'+(Get-TagTrialGuid $Directory).ToString('N')
    $trace=[EwP.F11.Controller]::new($name,(Join-Path $Directory 'PRIVATE-main-metadata.etl'),[EwP.F11.WindowsEtwApi]::new())
    $watch=$null
    try {
        $trace.Start();$watch=Start-MainTraceWatchdog $name
        $from=[datetime]::UtcNow;$trace.EnableMetadataOnly($provider.Id,[int]$Browser.ProcessId)
        return @{controller=$trace;watch=$watch;from=$from;provider=$provider.Id;pid=[int]$Browser.ProcessId;birth=$Browser.CreationDate;gap=[math]::Round(($from-$Browser.CreationDate.ToUniversalTime()).TotalSeconds,4)}
    } catch {if ($trace.Stop()) {if ($watch) {$null=$watch.cancel.Set();$watch.cancel.Dispose();$watch.process.Dispose()};$trace.Dispose()};throw}
}
function Stop-OwnMainTrace($Trace) {
    $stopped=$Trace.controller.Stop()
    if ($stopped) {$null=$Trace.watch.cancel.Set();$null=$Trace.watch.process.WaitForExit(5000)}
    return $stopped
}
function Read-MainTraceSummary([string]$Directory,$Trace) {
    $to=[datetime]::UtcNow;$counts=@{requests=0;image=0;profile=0;responses=0};$errors=@{};$hosts=@{};$scope=0;$seen=0;$readErrors=@()
    Get-WinEvent -Path (Join-Path $Directory 'PRIVATE-main-metadata.etl') -Oldest -ErrorAction SilentlyContinue -ErrorVariable readErrors | ForEach-Object {
        try {
            if ($_.ProviderId -ne $Trace.provider) {return};$seen++;if ($seen -gt 10000) {throw 'Trace event bound'}
            if ($_.ProcessId -ne $Trace.pid -or $_.Id -notin @(101,103,104,203,305)) {$scope++;return}
            $xml=$_.ToXml();$event=ConvertTo-EwPHttpMetadata $xml $Trace.pid @($Trace.provider.ToString()) $Trace.from $to
            if (!$event) {return}
            foreach ($key in @('errorcode','hresult')) {if ($event.fields.ContainsKey($key)) {$value=[string]$event.fields[$key];if (!$errors.ContainsKey($value)) {$errors[$value]=0};$errors[$value]++}}
            if ($_.Id -eq 203 -and $event.fields.ContainsKey('statuscode') -and $event.fields.statuscode -ge 100) {$counts.responses++}
            # Only static known route categories are counted. Arbitrary paths/values stay private.
            if ($_.Id -in @(103,104)) {
                $doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null;$doc.LoadXml($xml)
                if ($_.Id -eq 103) {
                    $h=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ConnectionHandle"]');$server=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ServerName"]')
                    if ($h -and $server -and $server.InnerText -ieq 'substrate.office.com') {$hosts[$h.InnerText]=$true}
                } else {
                    $p=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ParentHandle"]');$route=$doc.SelectSingleNode('//*[local-name()="Data" and @Name="ObjectName"]')
                    if ($p -and $route -and $hosts.ContainsKey($p.InnerText)) {
                        $kind=Get-EwPFixedIdentityRoute $route.InnerText
                        if ($kind) {$counts.requests++;if ($kind -eq 'microsoft-account-image') {$counts.image++} else {$counts.profile++}}
                    }
                }
            }
        } finally {$_.Dispose()}
    }
    return @{schema='ewp-main-filter-observation-v1';pidScoped=$true;metadataEventIds=@(101,103,104,203,305);startupGapSeconds=$Trace.gap;observedSeconds=[math]::Round(($to-$Trace.from).TotalSeconds,2);counts=$counts;errorCodes=$errors;
        readErrors=@($readErrors | Where-Object {$_.FullyQualifiedErrorId -notmatch 'NoMatchingEventsFound'}).Count;scopeErrors=$scope;eventsLost=$Trace.controller.EventsLost;buffersLost=$Trace.controller.BuffersLost;
        nativeEvents=$seen;bufferLimitReached=([long]$Trace.controller.BuffersWritten*64KB -ge 64MB);rawIncluded=$false;headerCaptureRequested=$false;packetDenialProven=$false;childrenObserved=$false}
}
