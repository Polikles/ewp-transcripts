function Invoke-MainFilterSelfTests([string]$Kit) {
    $spec=Get-MainFilterSpec ([guid]'00000000-0000-0000-0000-000000000001')
    if ($spec.key -notmatch '^[A-Za-z0-9_.:/]+$' -or $spec.ranges.Count -ne 3) {throw 'Firewall identifier/range contract'}
    $rule=[pscustomobject]@{Name=$spec.name;Group=$spec.name;PolicyStoreSourceType='Local';Enabled='False';Direction='Outbound';Action='Block';Profile='Any';PolicyAppId=$spec.key}
    $filters=@{apps=@([pscustomobject]@{Program='Any';Package='Any'});addresses=@([pscustomobject]@{RemoteAddress=$spec.ranges;LocalAddress='Any'});ports=@([pscustomobject]@{Protocol='Any';LocalPort='Any';RemotePort='Any'})}
    $reader={param($r) return $filters}.GetNewClosure()
    Assert-MainRuleShape $rule $spec 'False' $reader
    $rule.Enabled='True';Assert-MainRuleShape $rule $spec 'True' $reader
    # Native package selector is optional. Do not equate missing schema/unknown values
    # with a present, unassigned SID field; never stringify arrays/objects to "Any".
    foreach ($value in @($null,'','Any')) {
        $filters.apps[0].Package=$value;$script:MainFilterEvidence.checks=@()
        Assert-MainRuleShape $rule $spec 'True' $reader
        if (!$script:MainFilterEvidence.checks[0].fields.packageAny -or $script:MainFilterEvidence.checks[0].packageCategory -notin @('null','empty','any')) {throw 'Unassigned package incorrectly rejected'}
    }
    foreach ($value in @(' ','*','NotConfigured','S-1-15-2-12345','CANARY-PRIVATE',@('Any'),@('Any','CANARY-PRIVATE'),[pscustomobject]@{Value='Any'})) {
        $filters.apps[0].Package=$value;$script:MainFilterEvidence.checks=@();$blocked=$false
        try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
        $projection=$script:MainFilterEvidence | ConvertTo-Json -Depth 10
        if (!$blocked -or $script:MainFilterEvidence.checks[0].fields.packageAny -or $projection -match 'CANARY|S-1-15') {throw 'Assigned/unknown package accepted or leaked'}
    }
    $filters.apps[0]=[pscustomobject]@{Program='Any'};$script:MainFilterEvidence.checks=@();$blocked=$false
    try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
    if (!$blocked -or $script:MainFilterEvidence.checks[0].packageCategory -ne 'missing') {throw 'Missing package property accepted'}
    $filters.apps[0]=[pscustomobject]@{Program='Any';Package=$null};$rule.PolicyAppId='CANARY-PRIVATE';$blocked=$false
    try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
    if (!$blocked) {throw 'Unassigned package bypassed mandatory AppId tag'}
    $rule.PolicyAppId=$spec.key;$filters.apps[0].Package='Any'
    foreach ($field in @('Name','Group','PolicyStoreSourceType','Direction','Action','Profile')) {
        $before=$rule.$field;$rule.$field='CANARY-OTHER';$blocked=$false
        try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
        $rule.$field=$before;if (!$blocked) {throw 'Foreign/broadened rule accepted'}
    }
    $rule.PolicyAppId='Other.Key';$blocked=$false
    try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
    if (!$blocked) {throw 'Wrong tag accepted'};$rule.PolicyAppId=$spec.key
    $filters.addresses[0].RemoteAddress=@('Any');$blocked=$false
    try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
    if (!$blocked) {throw 'Loopback-overlapping block accepted'}
    # IPv4 ranges exclude all127/8; IPv6 range starts after ::1. No overlapping allow rule.
    if ($spec.ranges[0] -cne '0.0.0.0-126.255.255.255' -or $spec.ranges[1] -cne '128.0.0.0-255.255.255.255' -or $spec.ranges[2] -cne '::2-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff') {throw 'Loopback exclusion changed'}
    $filters.addresses[0].RemoteAddress=$spec.ranges
    $script:MainFilterEvidence.checks=@();$rule.PolicyStoreSourceType='None';$blocked=$false
    try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
    if (!$blocked -or $script:MainFilterEvidence.checks[0].fields.sourceLocal -or $script:MainFilterEvidence.checks[0].sourceCategory -ne 'None') {throw 'Untraced/unknown source accepted or diagnostic missing'}
    $script:MainFilterEvidence.checks=@();$rule.PolicyStoreSourceType='CANARY-PRIVATE';$rule.PolicyAppId='CANARY-PRIVATE';$blocked=$false
    try {Assert-MainRuleShape $rule $spec 'True' $reader} catch {$blocked=$true}
    $projection=$script:MainFilterEvidence | ConvertTo-Json -Depth 10
    if (!$blocked -or $projection -match 'CANARY|POLICYAPPID|00000000000000000000000000000001' -or $script:MainFilterEvidence.checks[0].sourceCategory -ne 'other') {throw 'Rule projection leaks identity or relaxes ownership'}
    $rule.PolicyStoreSourceType='Local';$rule.PolicyAppId=$spec.key;$script:MainFilterEvidence.checks=@()
    for ($i=0;$i -lt 5;$i++) {Assert-MainRuleShape $rule $spec 'True' $reader}
    if ($script:MainFilterEvidence.checks.Count -ne 3) {throw 'Rule projection bound'}
    # Execute the actual mutation/cleanup function bodies with every OS boundary replaced
    # by local mocks. No NetSecurity import, policy operation or real rule is possible.
    $module=[IO.File]::ReadAllText((Join-Path $Kit 'F11.MainFilter.Common.ps1'))
    $tokens=$null;$parseErrors=$null
    $ast=[Management.Automation.Language.Parser]::ParseInput($module,[ref]$tokens,[ref]$parseErrors)
    if ($parseErrors.Count) {throw 'Main-filter parser failure'}
    $queryBody=@($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Get-OwnMainRule'},$true))
    if ($queryBody.Count -ne 1) {throw 'Missing rule query'}
    . ([scriptblock]::Create($queryBody[0].Extent.Text.Replace('Get-OwnMainRule','TestMainMock-ReadOwnRule').Replace('NetSecurity\Get-NetFirewallRule','TestMainMock-QueryRule')))
    $queryState=@{calls=0;mode='normal'}
    function TestMainMock-QueryRule {
        [CmdletBinding()]param($PolicyStore,$Name,[switch]$TracePolicyStore)
        $queryState.calls++
        if ($Name -cne $spec.name -or ($PolicyStore -eq 'ActiveStore') -ne $PSBoundParameters.ContainsKey('TracePolicyStore')) {throw 'Wrong query identity or missing ActiveStore source trace'}
        if ($queryState.mode -eq 'notfound') {Write-Error 'CANARY-PRIVATE' -ErrorId CmdletizationQuery_NotFound;return}
        if ($queryState.mode -eq 'error') {Write-Error 'CANARY-PRIVATE' -ErrorId SyntheticReadFailure;return}
        $result=[pscustomobject]@{Name=$Name;PolicyStoreSourceType='Local'}
        if ($PolicyStore -eq 'ActiveStore' -and !$TracePolicyStore) {$result.PolicyStoreSourceType='None'}
        if ($queryState.mode -eq 'ambiguous') {return @($result,$result)}
        return $result
    }
    foreach ($store in @('PersistentStore','ActiveStore')) {
        $queryState.mode='normal';$found=@(TestMainMock-ReadOwnRule $spec.name $store)
        if ($found.Count -ne 1 -or $found[0].PolicyStoreSourceType -ne 'Local') {throw 'Source trace query contract'}
        $queryState.mode='notfound';if (@(TestMainMock-ReadOwnRule $spec.name $store).Count) {throw 'Absent rule not empty'}
        foreach ($mode in @('error','ambiguous')) {
            $queryState.mode=$mode;$blocked=$false
            try {TestMainMock-ReadOwnRule $spec.name $store | Out-Null} catch {$blocked=$true}
            if (!$blocked) {throw 'Unavailable/ambiguous inventory accepted'}
        }
    }
    foreach ($name in @('Add-OwnedMainFilter','Remove-OwnedMainFilter')) {
        $body=@($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq $name},$true))
        if ($body.Count -ne 1) {throw 'Missing lifecycle function'}
        $text=$body[0].Extent.Text.Replace($name,('TestMainMock-'+$name)).Replace('NetSecurity\','TestMainMock-')
        foreach ($boundary in @('Import-MainFilterSystemModule','Get-TagTrialGuid','Get-OwnMainRule','Write-ProbeJson','Assert-MainRuleShape')) {$text=$text.Replace($boundary,('TestMainMock-'+$boundary))}
        . ([scriptblock]::Create($text))
    }
    $state=@{rule=$null;calls=[Collections.Generic.List[string]]::new();rejectShape=$false;rejectEnable=$false;preexisting=$false}
    function TestMainMock-Import-MainFilterSystemModule { }
    function TestMainMock-Get-TagTrialGuid {return [guid]'00000000-0000-0000-0000-000000000001'}
    function TestMainMock-Get-NetFirewallProfile {param($PolicyStore) return @(@{Enabled='True';AllowLocalFirewallRules='True'})*3}
    function TestMainMock-Get-OwnMainRule {param($Name,$Store) if ($state.preexisting) {return @{Name='FOREIGN'}};if ($state.rule) {return $state.rule}}
    function TestMainMock-Write-ProbeJson {param($Path,$Value) $state.calls.Add('journal-or-receipt')}
    function TestMainMock-New-NetFirewallRule {
        param($PolicyStore,$Name,$DisplayName,$Group,$Enabled,$Profile,$Direction,$Action,$Protocol,$Program,$PolicyAppId,$RemoteAddress)
        if ($Enabled -ne 'False' -or $PolicyAppId -cne $spec.key -or $PolicyStore -ne 'PersistentStore') {throw 'Unsafe creation'}
        $state.calls.Add('create-disabled');$state.rule=[pscustomobject]@{Name=$Name;Group=$Group;PolicyStoreSourceType='Local';Enabled='False'}
    }
    function TestMainMock-Assert-MainRuleShape {
        param($Rule,$Spec,$Enabled='True')
        $state.calls.Add('verify-'+$Enabled)
        if ($state.rejectShape -or $Rule.Enabled -ne $Enabled) {throw 'Simulated shape failure'}
    }
    function TestMainMock-Set-NetFirewallRule {
        [CmdletBinding()]param([Parameter(ValueFromPipeline=$true)]$Rule,$Enabled,[switch]$Confirm)
        process {
            if ($state.calls[$state.calls.Count-1] -ne 'verify-False') {throw 'Enabled without disabled verification'}
            $state.calls.Add('enable');if ($state.rejectEnable) {throw 'Simulated enable failure'};$state.rule.Enabled='True'
        }
    }
    function TestMainMock-Remove-NetFirewallRule {
        [CmdletBinding()]param([Parameter(ValueFromPipeline=$true)]$Rule,[switch]$Confirm)
        process {$state.calls.Add('remove');$state.rule=$null}
    }
    foreach ($failure in @('none','shape','enable','preexisting')) {
        $state.rule=$null;$state.calls.Clear();$state.rejectShape=$failure -eq 'shape';$state.rejectEnable=$failure -eq 'enable';$state.preexisting=$failure -eq 'preexisting'
        $journal=@{};$failed=$false
        try {TestMainMock-Add-OwnedMainFilter 'SYNTHETIC' $journal} catch {$failed=$true}
        if ($failed -ne ($failure -ne 'none')) {throw 'Lifecycle failure not propagated'}
        if ($failure -eq 'preexisting') {if ($state.calls.Count -or $journal.ContainsKey('firewallIntent')) {throw 'Preexisting rule touched'};continue}
        if (!$journal.firewallIntent -or !$journal.firewallPreexistingAbsent -or $state.calls[0] -ne 'journal-or-receipt') {throw 'Mutation precedes ownership ledger'}
        if ($failure -eq 'shape' -and $state.calls.Contains('enable')) {throw 'Invalid rule enabled'}
        # Cleanup intentionally uses provenance/ownership even if shape/enabling failed.
        $reloaded=[pscustomobject]$journal
        TestMainMock-Remove-OwnedMainFilter 'SYNTHETIC' $reloaded
        if ($state.rule -or !$state.calls.Contains('remove')) {throw 'Partial rule not removed'}
    }
    $state.preexisting=$false;$state.rule=[pscustomobject]@{Name=$spec.name;Group='FOREIGN';PolicyStoreSourceType='Local'}
    $rejected=$false
    try {TestMainMock-Remove-OwnedMainFilter 'SYNTHETIC' ([pscustomobject]@{firewallIntent=$true;firewallPreexistingAbsent=$true})} catch {$rejected=$true}
    if (!$rejected -or !$state.rule) {throw 'Foreign rule removal accepted'}
    . ([scriptblock]::Create([IO.File]::ReadAllText((Join-Path $Kit 'native_http_metadata.ps1'))))
    $summaryBody=@($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Read-MainTraceSummary'},$true))
    if ($summaryBody.Count -ne 1) {throw 'Missing summary function'}
    . ([scriptblock]::Create($summaryBody[0].Extent.Text.Replace('Read-MainTraceSummary','TestMainMock-Read-MainTraceSummary').Replace('Get-WinEvent','TestMainMock-Get-WinEvent')))
    $provider=[guid]'43d1a55c-76d6-4f7e-995c-64c711e5cafe';$time=[datetime]::UtcNow.AddSeconds(-1)
    $events=[Collections.Generic.List[object]]::new()
    foreach ($case in @(
        @{id=103;data='<Data Name="ConnectionHandle">42</Data><Data Name="ServerName">substrate.office.com</Data>'},
        @{id=104;data='<Data Name="ParentHandle">42</Data><Data Name="ObjectName">/imageb2/v1.0/me/image/$value?secret=CANARYPRIVATE</Data>'},
        @{id=104;data='<Data Name="ParentHandle">42</Data><Data Name="ObjectName">/profileb2/v2.0/me/V1Profile</Data>'},
        @{id=104;data='<Data Name="ParentHandle">42</Data><Data Name="ObjectName">/CANARYPRIVATE</Data>'},
        @{id=203;data='<Data Name="StatusCode">401</Data><Data Name="Authorization">CANARYPRIVATE</Data>'},
        @{id=305;data='<Data Name="ErrorCode">12029</Data>'},
        @{id=210;data='MUST-NOT-READ'}
    )) {
        $xml='<Event xmlns="http://schemas.microsoft.com/win/2004/08/events/event"><System><Provider Guid="{'+$provider+'}"/><Execution ProcessID="123"/><TimeCreated SystemTime="'+$time.ToString('o')+'"/><EventID>'+$case.id+'</EventID></System><EventData>'+$case.data+'</EventData></Event>'
        $event=[pscustomobject]@{ProviderId=$provider;ProcessId=123;Id=$case.id;SyntheticXml=$xml}
        $event | Add-Member ScriptMethod ToXml {if ($this.Id -eq 210) {throw 'Header event rendered'};return $this.SyntheticXml}
        $event | Add-Member ScriptMethod Dispose { }
        $events.Add($event)
    }
    function TestMainMock-Get-WinEvent {[CmdletBinding()]param($Path,[switch]$Oldest) return $events.ToArray()}
    $trace=@{provider=$provider;pid=123;from=$time.AddSeconds(-1);gap=1;controller=@{EventsLost=0;BuffersLost=0;BuffersWritten=1}}
    $summary=TestMainMock-Read-MainTraceSummary 'SYNTHETIC' $trace
    $json=$summary | ConvertTo-Json -Depth 10
    if ($summary.counts.requests -ne 2 -or $summary.counts.image -ne 1 -or $summary.counts.profile -ne 1 -or $summary.counts.responses -ne 1 -or $summary.scopeErrors -ne 1 -or $summary.errorCodes['12029'] -ne 1) {throw 'Summary scope/correlation/counters'}
    if ($json -match 'CANARY|Authorization|substrate|ConnectionHandle|ParentHandle|123' -or $summary.packetDenialProven -or $summary.childrenObserved) {throw 'Summary privacy/evidence boundary'}
    Write-Host 'Main filter self-test: PASS. Synthetic scope/ownership/loopback guards and native ETW descriptor mocks only; Windows firewall enforcement pending.'
}
