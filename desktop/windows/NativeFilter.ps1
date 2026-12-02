# Rule validation retained from the qualified main-filter-v4 trial. No broad path fallback.
$script:MainFilterEvidence=@{stage='not-started';createAttempted=$false;disabledRuleRead=$false;enableAttempted=$false;enabledVerified=$false;checks=@();failureCode='none'}
function Get-MainFilterSpec([guid]$Id) {
    return @{name=('EwP.NativePrivacy.Main.'+$Id.ToString('N'));key=('EwP.NativePrivacy.Tag.'+$Id.ToString('N'));
        ranges=@('0.0.0.0-126.255.255.255','128.0.0.0-255.255.255.255','::2-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff')}
}
function Import-MainFilterSystemModule {
    $path=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\Modules\NetSecurity\NetSecurity.psd1'
    Assert-FilterPlainPath $path;Import-Module -Name $path -ErrorAction Stop -WarningAction SilentlyContinue
    foreach ($name in @('New-NetFirewallRule','Get-NetFirewallRule','Remove-NetFirewallRule','Set-NetFirewallRule','Get-NetFirewallApplicationFilter','Get-NetFirewallAddressFilter','Get-NetFirewallPortFilter','Get-NetFirewallProfile')) {
        if ((Get-Command ('NetSecurity\'+$name)).Module.ModuleBase -ine [IO.Path]::GetDirectoryName($path)) {throw 'Unexpected firewall module'}
    }
    if (!(Get-Command NetSecurity\New-NetFirewallRule).Parameters.ContainsKey('PolicyAppId')) {throw 'PolicyAppId unsupported; no path-only fallback'}
    if (!(Get-Command NetSecurity\Get-NetFirewallRule).Parameters.ContainsKey('TracePolicyStore')) {throw 'Policy-store source tracing unsupported'}
}
function Get-OwnMainRule([string]$Name,[string]$Store) {
    if ($Name -notmatch '^EwP\.NativePrivacy\.Main\.[0-9a-f]{32}$' -or $Store -notin @('PersistentStore','ActiveStore')) {throw 'Invalid own rule scope'}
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

# No top-level mutation: callers choose a fixed operation only after same-account authorization.
function Assert-FilterPlainPath([string]$Path) {
    $p=[IO.Path]::GetFullPath($Path)
    if ($p.StartsWith('\\')) {throw 'Remote path rejected'}
    while ($p) {
        if ((Test-Path -LiteralPath $p) -and ((Get-Item -LiteralPath $p -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'Linked path rejected'}
        $next=[IO.Path]::GetDirectoryName($p);if (!$next -or $next -eq $p) {break};$p=$next
    }
}
function Get-FilterDirectory {
    $path=Join-Path ([Environment]::GetFolderPath('CommonApplicationData')) 'EwPTranscripts-NativeFilter'
    if ([IO.DriveInfo]::new([IO.Path]::GetPathRoot($path)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Local fixed machine storage required'}
    return $path
}
function Assert-FilterAcl([string]$Path) {
    Assert-FilterPlainPath $Path
    $acl=Get-Acl -LiteralPath $Path
    if (!$acl.AreAccessRulesProtected -and (Get-Item -LiteralPath $Path).PSIsContainer) {throw 'Unprotected filter directory'}
    if ($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -notin @('S-1-5-18','S-1-5-32-544')) {throw 'Unknown filter owner'}
    foreach ($rule in $acl.Access) {
        if ($rule.AccessControlType -ne 'Allow') {continue}
        $sid=$rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
        if ($sid -in @('S-1-5-18','S-1-5-32-544')) {continue}
        $write=[Security.AccessControl.FileSystemRights]'Write,Delete,DeleteSubdirectoriesAndFiles,ChangePermissions,TakeOwnership'
        if ($sid -ne 'S-1-5-32-545' -or ($rule.FileSystemRights -band $write)) {throw 'Unexpected filter writer or reader'}
    }
}
function New-FilterDirectory([string]$Path) {
    Assert-FilterPlainPath $Path
    if (Test-Path -LiteralPath $Path) {Assert-FilterAcl $Path;return}
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetAccessRuleProtection($true,$false)
    $admin=[Security.Principal.SecurityIdentifier]::new('S-1-5-32-544');$acl.SetOwner($admin)
    foreach ($sid in @($admin,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))
    }
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new([Security.Principal.SecurityIdentifier]::new('S-1-5-32-545'),'ReadAndExecute','ContainerInherit,ObjectInherit','None','Allow'))
    [IO.Directory]::CreateDirectory($Path,$acl) | Out-Null
    Assert-FilterAcl $Path
}
function Assert-FilterAdministrator {
    $id=[Security.Principal.WindowsIdentity]::GetCurrent()
    if (!([Security.Principal.WindowsPrincipal]::new($id)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'Administrator required'}
}
function Assert-FilterCapabilities {
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess -or [Environment]::OSVersion.Version.Build -lt 26100) {throw 'Initial filter requires Windows11 24H2 x64 or later'}
    $ci=Join-Path ([Environment]::GetFolderPath('System')) 'CiTool.exe';Assert-FilterPlainPath $ci
    if (!(Test-Path -LiteralPath $ci -PathType Leaf)) {throw 'CiTool unavailable'}
    Import-MainFilterSystemModule
    $module=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\Modules\ConfigCI\ConfigCI.psd1'
    Assert-FilterPlainPath $module;Import-Module -Name $module -ErrorAction Stop -WarningAction SilentlyContinue
    if ((Get-Command ConfigCI\ConvertFrom-CIPolicy).Module.ModuleBase -ine [IO.Path]::GetDirectoryName($module)) {throw 'Unexpected ConfigCI module'}
    Assert-FilterProfiles
}
function Assert-FilterProfiles {
    $profiles=@(NetSecurity\Get-NetFirewallProfile -PolicyStore ActiveStore)
    if ($profiles.Count -ne 3 -or @($profiles | Where-Object {[string]$_.Enabled -ne 'True' -or [string]$_.AllowLocalFirewallRules -eq 'False'}).Count) {throw 'Firewall disabled or local rules disallowed'}
}
function New-FilterWriteStream([string]$Path,[IO.FileMode]$Mode) {
    if ([Environment]::OSVersion.Platform -ne 'Win32NT') {return [IO.File]::Open($Path,$Mode,[IO.FileAccess]::Write,[IO.FileShare]::None)}
    # The elevated user's default file owner is not necessarily Administrators. Set the
    # descriptor AT CREATION, before ordinary users can claim WRITE_DAC as a file owner.
    $acl=[Security.AccessControl.FileSecurity]::new();$acl.SetAccessRuleProtection($true,$false)
    $admin=[Security.Principal.SecurityIdentifier]::new('S-1-5-32-544');$acl.SetOwner($admin)
    foreach ($sid in @($admin,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','Allow'))}
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new([Security.Principal.SecurityIdentifier]::new('S-1-5-32-545'),'ReadAndExecute','Allow'))
    return [IO.FileStream]::new($Path,$Mode,[Security.AccessControl.FileSystemRights]::Write,[IO.FileShare]::None,4096,[IO.FileOptions]::None,$acl)
}
function Write-FilterFile([string]$Path,[byte[]]$Bytes,[switch]$NewOnly) {
    Assert-FilterPlainPath $Path
    $exists=Test-Path -LiteralPath $Path
    if ($exists) {if ($NewOnly) {throw 'Fresh file exists'};Assert-FilterAcl $Path}
    $mode=$(if ($exists) {[IO.FileMode]::Create} else {[IO.FileMode]::CreateNew})
    $stream=New-FilterWriteStream $Path $mode
    try {$stream.Write($Bytes,0,$Bytes.Length)} finally {$stream.Dispose()}
}
function Write-FilterLedger([string]$Directory,$State) {
    $target=Join-Path $Directory 'state.json';Assert-FilterPlainPath $target
    if (Test-Path -LiteralPath $target) {Assert-FilterAcl $target}
    $tmp=Join-Path $Directory ('.state-'+[guid]::NewGuid().ToString('N')+'.tmp')
    try {
        Write-FilterFile $tmp ([Text.UTF8Encoding]::new($false).GetBytes(($State|ConvertTo-Json -Depth 6))) -NewOnly
        if (Test-Path -LiteralPath $target) {[IO.File]::Replace($tmp,$target,[Management.Automation.Language.NullString]::Value)}
        else {[IO.File]::Move($tmp,$target)}
    } finally {if (Test-Path -LiteralPath $tmp) {[IO.File]::Delete($tmp)}}
}
function Read-FilterLedger([string]$Directory) {
    if (!(Test-Path -LiteralPath $Directory)) {return $null}
    Assert-FilterAcl $Directory;$path=Join-Path $Directory 'state.json'
    if (!(Test-Path -LiteralPath $path)) {
        if (@(Get-ChildItem -LiteralPath $Directory -Force | Where-Object {$_.Name -ne '.operation.lock'}).Count) {throw 'Unknown filter artifacts'}
        return $null
    }
    Assert-FilterAcl $path
    if ((Get-Item -LiteralPath $path).Length -gt 8192) {throw 'Ledger size limit'}
    $s=[IO.File]::ReadAllText($path)|ConvertFrom-Json
    if ($s.schema -cne 'ewp-native-filter-v1' -or [string]$s.id -cnotmatch '^[0-9a-f]{32}$' -or $s.fresh -isnot [bool] -or !$s.fresh -or $s.desired -isnot [bool] -or $s.policyIntent -isnot [bool] -or $s.ruleIntent -isnot [bool] -or $s.phase -cnotin @('prepared','tagged','enabled','disabled','recovery')) {throw 'Invalid filter ledger'}
    if ($s.policyIntent -and [string]$s.cipSha256 -cnotmatch '^[a-f0-9]{64}$') {throw 'Invalid compiled policy identity'}
    return $s
}
function Invoke-FilterCi([string[]]$Arguments) {
    $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'CiTool.exe'
    $start.UseShellExecute=$false;$start.CreateNoWindow=$true;$start.RedirectStandardOutput=$true;$start.RedirectStandardError=$true
    $start.Arguments=($Arguments | ForEach-Object {'"'+$_+'"'}) -join ' '
    $p=[Diagnostics.Process]::Start($start)
    try {
        $stdout=$p.StandardOutput.ReadToEndAsync();$stderr=$p.StandardError.ReadToEndAsync()
        if (!$p.WaitForExit(20000)) {try {$p.Kill()} catch {};throw 'CiTool timeout; owned recovery retained'}
        $out=$stdout.GetAwaiter().GetResult();$null=$stderr.GetAwaiter().GetResult()
        if ($out.Length -gt 1MB) {throw 'CiTool output size limit'}
        if ($p.ExitCode -eq -2147024891 -and $Arguments.Count -eq 2 -and $Arguments[0] -ceq '-lp' -and $Arguments[1] -ceq '-json') {throw [UnauthorizedAccessException]::new('Policy inventory requires administrator permission')}
        if ($p.ExitCode -ne 0 -or $out.Length -gt 1MB) {throw 'CiTool failed'}
        $j=$out|ConvertFrom-Json
        if ($j.PSObject.Properties['OperationResult'] -and [string]$j.OperationResult -notin @('0','0x0','0x00000000')) {throw 'CiTool operation failed'}
        return $j
    } finally {$p.Dispose()}
}
function Get-FilterPolicy([guid]$Id,[switch]$RequireActive) {
    return Resolve-FilterPolicy (Invoke-FilterCi @('-lp','-json')) $Id -RequireActive:$RequireActive
}
function Resolve-FilterPolicy($inventory,[guid]$Id,[switch]$RequireActive) {
    if (!$inventory.PSObject.Properties['Policies'] -or $null -eq $inventory.Policies -or $inventory.Policies -is [string]) {throw 'Unknown policy inventory'}
    $found=@($inventory.Policies|Where-Object {$_.PSObject.Properties['PolicyID'] -and [guid]$_.PolicyID -eq $Id})
    if ($found.Count -gt 1) {throw 'Ambiguous policy'}
    if ($found.Count -and (!$found[0].PSObject.Properties['IsSystemPolicy'] -or $found[0].IsSystemPolicy -isnot [bool] -or $found[0].IsSystemPolicy)) {throw 'System or unknown policy preserved'}
    if ($found.Count -eq 1 -and $RequireActive) {
        $property=$found[0].PSObject.Properties['IsEnforced']
        if (!$property -or !(($property.Value -is [bool] -and $property.Value) -or ($property.Value -is [string] -and $property.Value -ceq 'True'))) {throw 'Own policy is not confirmed active'}
    }
    return ($found.Count -eq 1)
}
function Assert-FilterCompiled([string]$Directory,$State) {
    $path=Join-Path $Directory 'policy.cip';Assert-FilterAcl $path
    if ((Get-Item -LiteralPath $path).Length -gt 1MB -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ine $State.cipSha256) {throw 'Compiled policy ownership mismatch'}
}
function Test-FilterSchema([Xml.XmlDocument]$Document,[string]$Path) {
    Assert-FilterPlainPath $Path
    if ((Get-Item -LiteralPath $Path).Length -gt 2MB) {throw 'Schema size limit'}
    $settings=[Xml.XmlReaderSettings]::new();$settings.XmlResolver=$null;$settings.DtdProcessing=[Xml.DtdProcessing]::Prohibit;$settings.MaxCharactersInDocument=2MB
    $schemas=[Xml.Schema.XmlSchemaSet]::new();$schemas.XmlResolver=$null
    $r=[Xml.XmlReader]::Create($Path,$settings)
    try {$null=$schemas.Add('urn:schemas-microsoft-com:sipolicy',$r);$schemas.Compile()} finally {$r.Dispose()}
    $Document.Schemas=$schemas;$Document.Validate($null)
}
function Assert-FilterTemplate([string]$Template) {
    # Pin the complete reviewed selector/options/certificate structure, independent of the
    # diagnostic tools. Only GUID and tag key are substituted AFTER this check.
    $hash=[Security.Cryptography.SHA256]::Create()
    try {$actual=([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($Template.Replace("`r`n","`n"))))).Replace('-','').ToLowerInvariant()} finally {$hash.Dispose()}
    if ($actual -cne '35bc34290589833d45244e72eb9b110f1229cef42b8ec4cf6d191e62aa2f0387') {throw 'Unreviewed native tag template'}
}
function New-FilterPolicy([string]$Directory,$State,[string]$Template) {
    Assert-FilterTemplate $Template
    $settings=[Xml.XmlReaderSettings]::new();$settings.XmlResolver=$null;$settings.DtdProcessing=[Xml.DtdProcessing]::Prohibit;$settings.MaxCharactersInDocument=65536
    $reader=[Xml.XmlReader]::Create([IO.StringReader]::new($Template),$settings)
    $doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null
    try {$doc.Load($reader)} finally {$reader.Dispose()}
    $spec=Get-MainFilterSpec ([guid]$State.id)
    foreach ($name in @('PolicyID','BasePolicyID')) {$doc.SelectSingleNode('/*/*[local-name()="'+$name+'"]').InnerText=([guid]$State.id).ToString('B')}
    $doc.SelectSingleNode('//*[local-name()="AppIDTag"]').SetAttribute('Key',$spec.key)
    $xml=Join-Path $Directory 'policy.xml'
    Write-FilterFile $xml ([Text.UTF8Encoding]::new($false).GetBytes($doc.OuterXml))
    # The template is embedded trusted source, not a caller-selected file or policy.
    $schema=Join-Path ([Environment]::GetFolderPath('Windows')) 'schemas\CodeIntegrity\cipolicy.xsd'
    Test-FilterSchema $doc $schema
    $cip=Join-Path $Directory 'policy.cip'
    Write-FilterFile $cip ([byte[]]@())
    ConfigCI\ConvertFrom-CIPolicy -XmlFilePath $xml -BinaryFilePath $cip | Out-Null
    Assert-FilterAcl $cip
    if ((Get-Item -LiteralPath $cip).Length -gt 1MB) {throw 'Compiled policy size limit'}
    $State.cipSha256=(Get-FileHash -LiteralPath $cip -Algorithm SHA256).Hash.ToLowerInvariant()
    $State.policyIntent=$true;Write-FilterLedger $Directory $State
}
function Remove-FilterRule($State) {
    if (!$State.ruleIntent) {return}
    Import-MainFilterSystemModule;$spec=Get-MainFilterSpec ([guid]$State.id)
    $rules=@(Get-OwnMainRule $spec.name 'PersistentStore')
    if ($rules.Count) {Assert-MainRuleOwnership $rules[0] $spec;$rules[0] | NetSecurity\Remove-NetFirewallRule -Confirm:$false}
    foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Own rule still present'} }
}
function Enable-FilterRule([string]$Directory,$State) {
    $spec=Get-MainFilterSpec ([guid]$State.id)
    foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Own rule unexpectedly present'} }
    $State.ruleIntent=$true;Write-FilterLedger $Directory $State
    NetSecurity\New-NetFirewallRule -PolicyStore PersistentStore -Name $spec.name -DisplayName 'EwP Transcripts: experimental main-window privacy filter' -Group $spec.name -Enabled False -Profile Any -Direction Outbound -Action Block -Protocol Any -Program Any -PolicyAppId $spec.key -RemoteAddress $spec.ranges | Out-Null
    $pending=@(Get-OwnMainRule $spec.name 'PersistentStore');if ($pending.Count -ne 1) {throw 'Own disabled rule missing'}
    Assert-MainRuleShape $pending[0] $spec 'False'
    $pending[0] | NetSecurity\Set-NetFirewallRule -Enabled True -Confirm:$false
    Test-FilterRule $State
}
function Test-FilterRule($State) {
    $spec=Get-MainFilterSpec ([guid]$State.id)
    foreach ($store in @('PersistentStore','ActiveStore')) {
        $rules=@(Get-OwnMainRule $spec.name $store);if ($rules.Count -ne 1) {throw 'Own rule absent'}
        Assert-MainRuleShape $rules[0] $spec
    }
}
function Get-FilterStatus([switch]$RequirePolicy) {
    $script:FilterStage='status-ledger';$s=Read-FilterLedger (Get-FilterDirectory)
    if (!$s) {return @{status='disabled';desired=$false;configured=$false}}
    if ($s.phase -eq 'recovery') {return @{status='needs-repair';desired=$s.desired;configured=$false;managed=$true}}
    $script:FilterStage='status-module';Import-MainFilterSystemModule
    if (!$s.desired) {
        $script:FilterStage='status-rule';$spec=Get-MainFilterSpec ([guid]$s.id)
        foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Disabled preference but rule present'} }
        return @{status='disabled';desired=$false;configured=$false;managed=$true}
    }
    if ($s.phase -ne 'enabled') {return @{status='needs-repair';desired=$s.desired;configured=$false;managed=$true}}
    $script:FilterStage='status-profiles';Assert-FilterProfiles
    $script:FilterStage='status-compiled';Assert-FilterCompiled (Get-FilterDirectory) $s
    # Verify all ordinary-readable guards before handling this one documented-in-evidence limit.
    $script:FilterStage='status-rule';Test-FilterRule $s
    $script:FilterStage='status-policy'
    try {if (!(Get-FilterPolicy ([guid]$s.id) -RequireActive)) {throw 'Own policy not active'}}
    catch [UnauthorizedAccessException] {
        if ($RequirePolicy) {throw}
        return @{status='policy-check-required';desired=$true;configured=$false;managed=$true;stage='policy-inventory';code=-2147024891}
    }
    return @{status='configured';desired=$true;configured=$true;managed=$true}
}
function Set-FilterState([string]$Action,[string]$Template) {
    if ($Action -notin @('enable','disable','remove')) {throw 'Invalid action'}
    Assert-FilterAdministrator
    $dir=Get-FilterDirectory
    if ($Action -ne 'enable' -and !(Test-Path -LiteralPath $dir)) {return @{status='disabled';desired=$false;configured=$false}}
    New-FilterDirectory $dir
    $lock=Join-Path $dir '.operation.lock';Assert-FilterPlainPath $lock
    if (Test-Path -LiteralPath $lock) {Assert-FilterAcl $lock} else {Write-FilterFile $lock ([byte[]]@()) -NewOnly}
    $lease=[IO.File]::Open($lock,[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    $s=$null
    try {
        $script:FilterStage='read-ledger';$s=Read-FilterLedger $dir
        if (!$s -and $Action -ne 'enable') {return @{status='disabled';desired=$false;configured=$false}}
        if (!$s) {
            $script:FilterStage='capabilities';Assert-FilterCapabilities;$id=[guid]::NewGuid();$spec=Get-MainFilterSpec $id
            if (Get-FilterPolicy $id) {throw 'Fresh policy identity collision'}
            foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Fresh rule identity collision'} }
            $s=[pscustomobject]@{schema='ewp-native-filter-v1';id=$id.ToString('N');fresh=$true;desired=$false;phase='prepared';policyIntent=$false;ruleIntent=$false;cipSha256=''}
            Write-FilterLedger $dir $s
        }
        # Emergency disable/removal always tries own rule FIRST, even if CI files are damaged.
        $script:FilterStage='remove-rule';Remove-FilterRule $s
        $s.desired=$false;$s.phase='disabled';Write-FilterLedger $dir $s
        if ($Action -eq 'disable') {return @{status='disabled';desired=$false;configured=$false}}
        if ($Action -eq 'remove') {
            if ($s.policyIntent) {
                Assert-FilterCompiled $dir $s
                if (Get-FilterPolicy ([guid]$s.id)) {$null=Invoke-FilterCi @('-rp',([guid]$s.id).ToString('B'),'-json')}
                if (Get-FilterPolicy ([guid]$s.id)) {throw 'Own tag policy removal incomplete'}
            }
            foreach ($name in @('policy.xml','policy.cip','state.json')) {
                $path=Join-Path $dir $name
                if (Test-Path -LiteralPath $path) {Assert-FilterAcl $path;[IO.File]::Delete($path)}
            }
            return @{status='removed';desired=$false;configured=$false}
        }
        $script:FilterStage='capabilities';Assert-FilterCapabilities
        $script:FilterStage='compile-policy'
        if (!$s.policyIntent) {New-FilterPolicy $dir $s $Template}
        Assert-FilterCompiled $dir $s
        $script:FilterStage='deploy-policy'
        if (!(Get-FilterPolicy ([guid]$s.id))) {$null=Invoke-FilterCi @('-up',(Join-Path $dir 'policy.cip'),'-json')}
        if (!(Get-FilterPolicy ([guid]$s.id) -RequireActive)) {throw 'Own tag policy deployment not confirmed active'}
        $s.phase='tagged';Write-FilterLedger $dir $s
        $script:FilterStage='enable-rule';Enable-FilterRule $dir $s
        $script:FilterStage='commit-enabled';$s.desired=$true;$s.phase='enabled';Write-FilterLedger $dir $s
        return @{status='configured';desired=$true;configured=$true}
    } catch {
        if ($s) {
            # Never report success after an uncertain transition. Retain identity for recovery.
            try {Remove-FilterRule $s;$s.desired=$false} catch {}
            $s.phase='recovery';try {Write-FilterLedger $dir $s} catch {}
        }
        throw
    } finally {$lease.Dispose()}
}
