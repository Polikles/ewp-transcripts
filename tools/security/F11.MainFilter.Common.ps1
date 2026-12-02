# Narrow experimental rule and metadata-only observation. No global firewall/audit changes.
$script:MainFilterEvidence=@{stage='not-started';createAttempted=$false;disabledRuleRead=$false;enableAttempted=$false;enabledVerified=$false;checks=@();failureCode='none'}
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
    if (!(Get-Command NetSecurity\Get-NetFirewallRule).Parameters.ContainsKey('TracePolicyStore')) {throw 'Policy-store source tracing unsupported'}
}
function Get-OwnMainRule([string]$Name,[string]$Store) {
    if ($Name -notmatch '^EwP\.F11\.MainFilter\.[0-9a-f]{32}$' -or $Store -notin @('PersistentStore','ActiveStore')) {throw 'Invalid own rule scope'}
    # SourceType is documented for ActiveStore queries with source tracing enabled.
    $query=@{PolicyStore=$Store;Name=$Name;ErrorAction='SilentlyContinue';ErrorVariable='errors'}
    if ($Store -eq 'ActiveStore') {$query.TracePolicyStore=$true}
    $errors=@();$rules=@(NetSecurity\Get-NetFirewallRule @query)
    if (@($errors | Where-Object {$_.FullyQualifiedErrorId -notmatch 'CmdletizationQuery_NotFound'}).Count -or $rules.Count -gt 1) {throw 'Rule inventory unavailable/ambiguous'}
    return $rules
}
function Assert-MainRuleOwnership($Rule,$Spec) {
    if ($Rule.Name -cne $Spec.name -or $Rule.Group -cne $Spec.name -or [string]$Rule.PolicyStoreSourceType -ne 'Local') {$script:MainFilterEvidence.failureCode='OWNERSHIP_MISMATCH';throw 'Unknown firewall rule ownership'}
}
function Test-MainField($Item,[string]$Name,[string]$Expected) {
    if ($null -eq $Item) {return $false}
    $property=$Item.PSObject.Properties[$Name]
    return ($null -ne $property -and [string]$property.Value -ceq $Expected)
}
function Get-MainPackageCategory($Item) {
    # Package is an optional application SID, not the PolicyAppId selector.
    # A missing property is unknown, while a present null/empty value is unassigned.
    if ($null -eq $Item) {return 'missing'}
    $property=$Item.PSObject.Properties['Package']
    if ($null -eq $property) {return 'missing'}
    if ($null -eq $property.Value) {return 'null'}
    if ($property.Value -isnot [string]) {return 'other'}
    if ($property.Value.Length -eq 0) {return 'empty'}
    if ($property.Value -ceq 'Any') {return 'any'}
    return 'other'
}
function Assert-MainRuleShape($Rule,$Spec,[string]$Enabled='True',[scriptblock]$ReadFilters={param($R) @{apps=@($R | NetSecurity\Get-NetFirewallApplicationFilter);addresses=@($R | NetSecurity\Get-NetFirewallAddressFilter);ports=@($R | NetSecurity\Get-NetFirewallPortFilter)}}) {
    $checks=[ordered]@{name=(Test-MainField $Rule 'Name' $Spec.name);group=(Test-MainField $Rule 'Group' $Spec.name);sourceLocal=(Test-MainField $Rule 'PolicyStoreSourceType' 'Local');enabled=(Test-MainField $Rule 'Enabled' $Enabled);outbound=(Test-MainField $Rule 'Direction' 'Outbound');block=(Test-MainField $Rule 'Action' 'Block');allProfiles=(Test-MainField $Rule 'Profile' 'Any');tag=(Test-MainField $Rule 'PolicyAppId' $Spec.key)}
    $sourceCategory='missing';$sourceProperty=$Rule.PSObject.Properties['PolicyStoreSourceType']
    if ($sourceProperty) {$sourceCategory='other';if ([string]$sourceProperty.Value -cin @('None','Local','GroupPolicy','Dynamic','Generated','Hardcoded')) {$sourceCategory=[string]$sourceProperty.Value}}
    $record=@{stage=$script:MainFilterEvidence.stage;requestedEnabled=$Enabled;sourceCategory=$sourceCategory;packageCategory='not-read';fields=$checks}
    if ($script:MainFilterEvidence.checks.Count -lt 3) {$script:MainFilterEvidence.checks+=@($record)}
    Assert-MainRuleOwnership $Rule $Spec
    if (@($checks.Values | Where-Object {!$_}).Count) {$script:MainFilterEvidence.failureCode='RULE_FIELDS_MISMATCH';throw 'Unexpected owned firewall rule shape/source'}
    $f=& $ReadFilters $Rule;$apps=@($f.apps);$addresses=@($f.addresses);$ports=@($f.ports)
    $checks['oneApplicationFilter']=($apps.Count -eq 1);$checks['oneAddressFilter']=($addresses.Count -eq 1);$checks['onePortFilter']=($ports.Count -eq 1)
    $record.packageCategory=$(if ($apps.Count -eq 1) {Get-MainPackageCategory $apps[0]} else {'unavailable'})
    $checks['programAny']=($apps.Count -eq 1 -and (Test-MainField $apps[0] 'Program' 'Any'))
    # Keep the diagnostic field name; it means no package restriction, not literal text.
    $checks['packageAny']=($apps.Count -eq 1 -and $record.packageCategory -cin @('any','null','empty'))
    foreach ($pair in @(@('Protocol','protocolAny'),@('LocalPort','localPortAny'),@('RemotePort','remotePortAny'))) {$checks[$pair[1]]=($ports.Count -eq 1 -and (Test-MainField $ports[0] $pair[0] 'Any'))}
    $checks['localAddressAny']=($addresses.Count -eq 1 -and (Test-MainField $addresses[0] 'LocalAddress' 'Any'))
    $checks['remoteRangesExact']=$false
    if ($addresses.Count -eq 1 -and $addresses[0].PSObject.Properties['RemoteAddress']) {$checks['remoteRangesExact']=(@(Compare-Object @($addresses[0].RemoteAddress | Sort-Object) @($Spec.ranges | Sort-Object)).Count -eq 0)}
    if (@($checks.Values | Where-Object {!$_}).Count) {$script:MainFilterEvidence.failureCode='FILTER_FIELDS_MISMATCH';throw 'Unexpected firewall filters or remote scope'}
}
function Add-OwnedMainFilter([string]$Directory,$Journal) {
    $script:MainFilterEvidence=@{stage='preflight';createAttempted=$false;disabledRuleRead=$false;enableAttempted=$false;enabledVerified=$false;checks=@();failureCode='none'}
    Import-MainFilterSystemModule;$id=Get-TagTrialGuid $Directory;$spec=Get-MainFilterSpec $id
    $script:MainFilterEvidence.stage='profiles'
    $profiles=@(NetSecurity\Get-NetFirewallProfile -PolicyStore ActiveStore)
    if ($profiles.Count -ne 3 -or @($profiles | Where-Object {[string]$_.Enabled -ne 'True' -or [string]$_.AllowLocalFirewallRules -eq 'False'}).Count) {throw 'Firewall disabled or local rules disallowed; no profile change'}
    $script:MainFilterEvidence.stage='fresh-identity'
    foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Fresh rule identity already exists'} }
    $Journal.firewallPreexistingAbsent=$true;$Journal.firewallIntent=$true
    $script:MainFilterEvidence.stage='commit-ledger';Write-ProbeJson (Join-Path $Directory 'journal.json') $Journal
    $script:MainFilterEvidence.stage='create-disabled-rule';$script:MainFilterEvidence.createAttempted=$true
    NetSecurity\New-NetFirewallRule -PolicyStore PersistentStore -Name $spec.name -DisplayName $spec.name -Group $spec.name -Enabled False -Profile Any -Direction Outbound -Action Block -Protocol Any -Program Any -PolicyAppId $spec.key -RemoteAddress $spec.ranges | Out-Null
    $script:MainFilterEvidence.stage='read-disabled-rule'
    $pending=@(Get-OwnMainRule $spec.name 'PersistentStore');if ($pending.Count -ne 1) {throw 'Own disabled rule missing'}
    $script:MainFilterEvidence.disabledRuleRead=$true;$script:MainFilterEvidence.stage='verify-disabled-rule'
    Assert-MainRuleShape $pending[0] $spec 'False'
    $script:MainFilterEvidence.stage='enable-owned-rule';$script:MainFilterEvidence.enableAttempted=$true
    $pending[0] | NetSecurity\Set-NetFirewallRule -Enabled True -Confirm:$false
    foreach ($store in @('PersistentStore','ActiveStore')) {
        $script:MainFilterEvidence.stage=$(if ($store -eq 'ActiveStore') {'verify-active-rule'} else {'verify-persistent-rule'})
        $rules=@(Get-OwnMainRule $spec.name $store);if ($rules.Count -ne 1) {throw 'Own rule absent from effective store'}
        Assert-MainRuleShape $rules[0] $spec
    }
    $script:MainFilterEvidence.stage='rule-verified';$script:MainFilterEvidence.enabledVerified=$true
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
