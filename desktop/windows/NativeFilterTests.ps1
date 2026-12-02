# Synthetic boundaries only: never imports system security modules or changes a Windows rule.
Set-StrictMode -Version Latest
function Assert-FilterTest($Condition,[string]$Message) {if (!$Condition) {throw $Message}}
$script:NativeTestStage='directory'
$testDirectory=Join-Path ([IO.Path]::GetTempPath()) ('ewp-filter-test-'+[guid]::NewGuid().ToString('N'))
if ([Environment]::OSVersion.Platform -eq 'Win32NT') {
    $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($sid);$acl.SetAccessRuleProtection($true,$false)
    foreach ($owner in @($sid,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($owner,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))}
    [IO.Directory]::CreateDirectory($testDirectory,$acl)|Out-Null
} else {[IO.Directory]::CreateDirectory($testDirectory)|Out-Null}
try {
    $script:NativeTestStage='rule-shape'
    if (Get-Variable -Name NativeFilterTestTemplate -Scope Script -ErrorAction SilentlyContinue) {
        Assert-FilterTemplate $script:NativeFilterTestTemplate
        $badTemplate=$script:NativeFilterTestTemplate.Replace('AppIDs="EwP.Transcripts.dll"','AppIDs=""')
        $failed=$false;try {Assert-FilterTemplate $badTemplate} catch {$failed=$true}
        Assert-FilterTest $failed 'Broadened parent selector accepted'
    }
    # Real rule-shape guard: broad ranges, wrong tags and missing Package must fail.
    $spec=Get-MainFilterSpec ([guid]'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa')
    $rule=[pscustomobject]@{Name=$spec.name;Group=$spec.name;PolicyStoreSourceType='Local';Enabled='True';Direction='Outbound';Action='Block';Profile='Any';PolicyAppId=$spec.key}
    $app=[pscustomobject]@{Program='Any';Package=$null}
    $address=[pscustomobject]@{LocalAddress='Any';RemoteAddress=$spec.ranges}
    $port=[pscustomobject]@{Protocol='Any';LocalPort='Any';RemotePort='Any'}
    $read={param($R) @{apps=@($app);addresses=@($address);ports=@($port)}}
    Assert-MainRuleShape $rule $spec 'True' $read
    foreach ($case in @('wrong-tag','broad-range','missing-package','foreign-source')) {
        $rule.PolicyAppId=$spec.key;$rule.PolicyStoreSourceType='Local';$address.RemoteAddress=$spec.ranges;$app=[pscustomobject]@{Program='Any';Package=$null}
        switch ($case) {
            'wrong-tag' {$rule.PolicyAppId='foreign'}
            'broad-range' {$address.RemoteAddress=@('Any')}
            'missing-package' {$app=[pscustomobject]@{Program='Any'}}
            'foreign-source' {$rule.PolicyStoreSourceType='GroupPolicy'}
        }
        $failed=$false;try {Assert-MainRuleShape $rule $spec 'True' $read} catch {$failed=$true}
        Assert-FilterTest $failed ('Unsafe rule accepted: '+$case)
    }
    $script:NativeTestStage='policy-scope'
    foreach ($enforced in @($true,'True')) {
        $inventory=[pscustomobject]@{Policies=@([pscustomobject]@{PolicyID='aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa';IsSystemPolicy=$false;IsEnforced=$enforced})}
        Assert-FilterTest (Resolve-FilterPolicy $inventory ([guid]'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa') -RequireActive) 'Active owned policy rejected'
    }
    foreach ($case in @('system','inactive','unknown-active','duplicate')) {
        $entry=[pscustomobject]@{PolicyID='aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa';IsSystemPolicy=$false;IsEnforced=$true}
        if ($case -eq 'system') {$entry.IsSystemPolicy=$true}
        if ($case -eq 'inactive') {$entry.IsEnforced=$false}
        if ($case -eq 'unknown-active') {$entry.IsEnforced='unknown'}
        $entries=@($entry);if ($case -eq 'duplicate') {$entries+=@($entry)}
        $failed=$false;try {$null=Resolve-FilterPolicy ([pscustomobject]@{Policies=$entries}) ([guid]'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa') -RequireActive} catch {$failed=$true}
        Assert-FilterTest $failed ('Unsafe policy accepted: '+$case)
    }
    $script:NativeTestStage='schema'
    # Exercise bounded schema validation with >64KiB input and deliberate schema mismatch.
    $schema=Join-Path $testDirectory 'synthetic.xsd'
    $xsd='<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema" targetNamespace="urn:schemas-microsoft-com:sipolicy"><!--'+('a'*70000)+'--><xs:element name="SiPolicy" type="xs:string"/></xs:schema>'
    [IO.File]::WriteAllText($schema,$xsd)
    $document=[Xml.XmlDocument]::new();$document.XmlResolver=$null;$document.LoadXml('<SiPolicy xmlns="urn:schemas-microsoft-com:sipolicy">safe</SiPolicy>')
    Test-FilterSchema $document $schema
    $document.LoadXml('<SiPolicy xmlns="urn:schemas-microsoft-com:sipolicy"><wrong/></SiPolicy>')
    $failed=$false;try {Test-FilterSchema $document $schema} catch {$failed=$true}
    Assert-FilterTest $failed 'Invalid schema accepted'
    [IO.File]::Delete($schema)
    # Real atomic IO, real exclusive operation lock, actual production transaction function.
    function Get-FilterDirectory {return $testDirectory}
    # Only the privileged descriptor-creation boundary is mocked; byte writes, atomic
    # replacements, lock rejection and recovery use the production implementation.
    function New-FilterWriteStream([string]$Path,[IO.FileMode]$Mode) {return [IO.File]::Open($Path,$Mode,[IO.FileAccess]::Write,[IO.FileShare]::None)}
    function Assert-FilterAdministrator {}
    function Assert-FilterAcl([string]$Path) {Assert-FilterPlainPath $Path}
    function New-FilterDirectory([string]$Path) {[IO.Directory]::CreateDirectory($Path)|Out-Null}
    function Assert-FilterCapabilities {if ($script:failCapabilities) {throw 'Synthetic unsupported system'}}
    function Import-MainFilterSystemModule {}
    $script:failCapabilities=$false;$script:policy=$false;$script:rule=$false;$script:failEnable=$false;$script:failRemove=$false;$script:order=@()
    function Get-FilterPolicy([guid]$Id,[switch]$RequireActive) {return $script:policy}
    function Get-OwnMainRule([string]$Name,[string]$Store) {if ($script:rule) {return [pscustomobject]@{Name=$Name}}}
    function New-FilterPolicy([string]$Directory,$State,[string]$Template) {
        $State.cipSha256=('a'*64);$State.policyIntent=$true;Write-FilterLedger $Directory $State
    }
    function Assert-FilterCompiled([string]$Directory,$State) {if ($script:badCompiled) {throw 'Synthetic compiled mismatch'}}
    $script:badCompiled=$false
    function Invoke-FilterCi([string[]]$Arguments) {
        if ($Arguments[0] -eq '-up') {$script:policy=$true;$script:order+='tag-on'}
        elseif ($Arguments[0] -eq '-rp') {$script:policy=$false;$script:order+='tag-off'}
        else {throw 'Unexpected synthetic CI operation'}
    }
    function Remove-FilterRule($State) {
        $script:order+='rule-off'
        if ($script:failRemove) {throw 'Synthetic removal failure'}
        $script:rule=$false
    }
    function Enable-FilterRule([string]$Directory,$State) {
        Assert-FilterTest $script:policy 'Rule enabled before tag'
        $State.ruleIntent=$true;Write-FilterLedger $Directory $State;$script:rule=$true;$script:order+='rule-on'
        if ($script:failEnable) {throw 'Synthetic enabled-rule verification failure'}
    }
    function Assert-FilterProfiles {}
    function Test-FilterRule($State) {if (!$script:rule) {throw 'Synthetic rule missing'}}
    $script:NativeTestStage='initial'
    Assert-FilterTest ((Get-FilterStatus).status -eq 'disabled') 'Initial state not disabled'
    $script:NativeTestStage='enable'
    $a=Set-FilterState 'enable' 'unused'
    Assert-FilterTest ($a.configured -and $script:policy -and $script:rule) 'Enable failed'
    Assert-FilterTest ((Read-FilterLedger $testDirectory).phase -eq 'enabled') 'Enabled ledger missing'
    Assert-FilterTest ((Get-FilterStatus).configured) 'Configured read failed'
    # Actual Windows ordinary CiTool returns E_ACCESSDENIED. This must not hide a
    # broken rule/hash/profile, nor be mistaken for a full policy verification.
    $script:NativeTestStage='policy-permission'
    function Get-FilterPolicy([guid]$Id,[switch]$RequireActive) {throw [UnauthorizedAccessException]::new('Synthetic inventory permission')}
    $partial=Get-FilterStatus
    Assert-FilterTest ($partial.status -ceq 'policy-check-required' -and $partial.desired -and !$partial.configured -and $partial.managed -and $partial.code -eq -2147024891) 'Policy permission boundary lost'
    $failed=$false;try {$null=Get-FilterStatus -RequirePolicy} catch {$failed=$true}
    Assert-FilterTest $failed 'Full verification silently accepted permission failure'
    $script:rule=$false;$failed=$false;try {$null=Get-FilterStatus} catch {$failed=$true}
    Assert-FilterTest $failed 'Missing rule hidden by policy permission state'
    $script:rule=$true;$script:badCompiled=$true;$failed=$false;try {$null=Get-FilterStatus} catch {$failed=$true}
    Assert-FilterTest $failed 'Bad compiled state hidden by policy permission state'
    $script:badCompiled=$false
    function Get-FilterPolicy([guid]$Id,[switch]$RequireActive) {throw 'Synthetic non-permission failure'}
    $failed=$false;try {$null=Get-FilterStatus} catch {$failed=$true}
    Assert-FilterTest $failed 'Other inventory error accepted as permission limit'
    function Get-FilterPolicy([guid]$Id,[switch]$RequireActive) {return $script:policy}
    $id=(Read-FilterLedger $testDirectory).id
    $script:NativeTestStage='disable'
    $b=Set-FilterState 'disable' 'unused'
    Assert-FilterTest ($b.status -eq 'disabled' -and !$script:rule -and $script:policy) 'Disable did not preserve inert tag/remove block'
    $null=Set-FilterState 'enable' 'unused'
    Assert-FilterTest ((Read-FilterLedger $testDirectory).id -eq $id) 'Re-enable changed ownership'
    $script:NativeTestStage='failed-enable'
    $script:failEnable=$true;$failed=$false
    try {$null=Set-FilterState 'enable' 'unused'} catch {$failed=$true}
    Assert-FilterTest ($failed -and !$script:rule -and (Read-FilterLedger $testDirectory).phase -eq 'recovery') 'Failed verification left a rule or false success'
    $script:failEnable=$false
    $null=Set-FilterState 'enable' 'unused'
    # Damaged compiled state must not prevent emergency removal of the blocking rule.
    $script:NativeTestStage='recovery-disable'
    $script:badCompiled=$true
    $null=Set-FilterState 'disable' 'unused'
    Assert-FilterTest (!$script:rule) 'Disable depends on compiled policy availability'
    $script:badCompiled=$false
    $null=Set-FilterState 'enable' 'unused'
    $script:NativeTestStage='remove'
    $script:order=@();$removed=Set-FilterState 'remove' 'unused'
    Assert-FilterTest ($removed.status -eq 'removed' -and !$script:rule -and !$script:policy) 'Remove incomplete'
    Assert-FilterTest (($script:order -join ',') -eq 'rule-off,tag-off') 'Removal order not rule first'
    Assert-FilterTest (!(Test-Path -LiteralPath (Join-Path $testDirectory 'state.json'))) 'Ledger retained after successful removal'
    $script:NativeTestStage='foreign-ledger'
    # No status can become enabled from a malformed/foreign ledger.
    [IO.File]::WriteAllText((Join-Path $testDirectory 'state.json'),'{"schema":"foreign"}')
    $failed=$false;try {$null=Get-FilterStatus} catch {$failed=$true}
    Assert-FilterTest $failed 'Foreign ledger accepted'
    [IO.File]::Delete((Join-Path $testDirectory 'state.json'))
    $null=Set-FilterState 'enable' 'unused'
    $script:NativeTestStage='failed-remove'
    $script:failRemove=$true;$failed=$false
    try {$null=Set-FilterState 'disable' 'unused'} catch {$failed=$true}
    Assert-FilterTest ($failed -and (Read-FilterLedger $testDirectory).phase -eq 'recovery') 'Removal failure reported success'
    $script:failRemove=$false;$null=Set-FilterState 'disable' 'unused'
    $script:NativeTestStage='concurrency'
    $lease=[IO.File]::Open((Join-Path $testDirectory '.operation.lock'),'OpenOrCreate','ReadWrite','None')
    try {
        $failed=$false;try {$null=Set-FilterState 'enable' 'unused'} catch {$failed=$true}
        Assert-FilterTest $failed 'Concurrent operation was not excluded'
    } finally {$lease.Dispose()}
    if ([Environment]::OSVersion.Platform -eq 'Win32NT') {
        $script:NativeTestStage='locked-ledger'
        $statePath=Join-Path $testDirectory 'state.json';$before=[IO.File]::ReadAllText($statePath)
        $current=Read-FilterLedger $testDirectory
        $held=[IO.File]::Open($statePath,'Open','ReadWrite','Read')
        try {
            $failed=$false;try {Write-FilterLedger $testDirectory $current} catch {$failed=$true}
            Assert-FilterTest $failed 'Locked ledger unexpectedly replaced'
        } finally {$held.Dispose()}
        Assert-FilterTest ([IO.File]::ReadAllText($statePath) -ceq $before) 'Locked ledger bytes changed'
    }
    Assert-FilterTest (!(Get-ChildItem -LiteralPath $testDirectory -Filter '.state-*.tmp')) 'Atomic temporary files retained'
    [Console]::Out.WriteLine('EWP_FILTER_RESULT:{"status":"disabled","desired":false,"configured":false,"stage":"synthetic-self-test","code":0}')
} finally {[IO.Directory]::Delete($testDirectory,$true)}
