function Invoke-EwPFilterMaintenanceSelfTest {
# Synthetic boundaries only. No real app, security modules, CiTool, elevation or maintenance.
$script:MaintLocation='selftest-reference'
$script:MaintAssertion=0
function Assert-MaintTest($Value,[string]$Name) {$script:MaintAssertion++;if (!$Value) {throw $Name}}
$sample=Import-MaintReference;$tokens=$null;$issues=$null
$ast=[Management.Automation.Language.Parser]::ParseInput($sample.ToString(),[ref]$tokens,[ref]$issues)
Assert-MaintTest (!$issues.Count -and @($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst]},$true)).Count -eq 17) 'Reference selection'
foreach ($node in @($ast.FindAll({param($n) $n -is [Management.Automation.Language.CommandAst]},$true))) {
    $name=$node.GetCommandName()
    Assert-MaintTest ($name -notmatch '(^|\\)(New|Set|Remove|Enable|Disable|Start|Stop|Write)-') 'Mutating reference command'
}
$idFixture=[pscustomobject]@{Policies=@([pscustomobject]@{PolicyID=('a'*32)},[pscustomobject]@{PolicyID=('c'*32)})}
$idRows=@(Get-MaintPolicyIds $idFixture)
Assert-MaintTest ($idRows.Count -eq 2 -and @($idRows|Where-Object {$_ -cne ('a'*32)}).Count -eq 1) 'Policy IDs must flow as scalar rows'
$idFixture.Policies+=@([pscustomobject]@{PolicyID=('a'*32)});$blocked=$false
try {$null=Get-MaintPolicyIds $idFixture} catch {$blocked=$true};Assert-MaintTest $blocked 'Duplicate policy identity accepted'
$script:MaintLocation='selftest-ci-arguments'
foreach ($argsBad in @(@('-up','private.cip'),@('-rp','private-id'),@('-lp'),@('-lp','-json','-r'))) {
    $blocked=$false;try {$null=Invoke-FilterCi $argsBad} catch {$blocked=$true};Assert-MaintTest $blocked 'Non-read inventory argument accepted'
}
$script:MaintLocation='selftest-io'
$scratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-maint-selftest-'+[guid]::NewGuid().ToString('N'));New-MaintPrivateDirectory $scratch
try {
    $privatePath=Join-Path $scratch 'state.json'
    foreach ($n in @(1,2,3)) {Write-MaintJson $privatePath @{revision=$n};Assert-MaintTest ((Read-MaintJson $privatePath).revision -eq $n) 'Actual atomic write/read'}
    $blockedPath=Join-Path $scratch 'blocked.json';$null=[IO.Directory]::CreateDirectory($blockedPath)
    $blocked=$false;try {Write-MaintJson $blockedPath @{revision=4}} catch {$blocked=$true}
    Assert-MaintTest ($blocked -and (Test-Path -LiteralPath $blockedPath -PathType Container) -and @(Get-ChildItem -LiteralPath $scratch -Filter '.pending-*').Count -eq 0) 'Failed commit preserved target/temp cleanup'
    if ([Environment]::OSVersion.Platform -eq 'Win32NT') {
        Assert-MaintPrivate $privatePath
        $held=[IO.File]::Open($privatePath,'Open','Read','Read');$blocked=$false
        try {try {Write-MaintJson $privatePath @{revision=4}} catch {$blocked=$true}} finally {$held.Dispose()}
        Assert-MaintTest ($blocked -and (Read-MaintJson $privatePath).revision -eq 3) 'Windows locked private session preservation'
    }
    $script:MaintLocation='selftest-data'
    $models=Join-Path $scratch 'SYNTHETIC-PRIVATE-MODEL';$work=Join-Path $scratch 'SYNTHETIC-PRIVATE-WORK'
    $null=[IO.Directory]::CreateDirectory($models);$null=[IO.Directory]::CreateDirectory($work)
    [IO.File]::WriteAllText((Join-Path $models 'weights.bin'),'synthetic-model');[IO.File]::WriteAllText((Join-Path $work 'private-transcript.json'),'SYNTHETIC-PRIVATE-CONTENT')
    $m=Get-MaintTree $models;$m.kind='model';$w=Get-MaintTree $work;$w.kind='work';$data=@($m,$w)
    $counts=Compare-MaintData $data -StrictWork;Assert-MaintTest (!$counts.missing -and !$counts.changed -and $counts.modelFiles -eq 1 -and $counts.workFiles -eq 1) 'Unchanged preservation'
    [IO.File]::AppendAllText((Join-Path $work 'private-transcript.json'),' refreshed')
    Assert-MaintTest ((Compare-MaintData $data).workRefreshed -eq 1 -and (Compare-MaintData $data -StrictWork).changed -eq 1) 'Repair refresh versus uninstall change'
    [IO.File]::Delete((Join-Path $models 'weights.bin'));Assert-MaintTest ((Compare-MaintData $data).missing -eq 1) 'Missing data detection'
    [IO.File]::WriteAllText((Join-Path $models 'weights.bin'),'synthetic-model')
    $blocked=$false;try {$null=Compare-MaintData @(@{path=$work;kind='work';existed=$true;files=@(@{name='../outside';bytes=1})})} catch {$blocked=$true};Assert-MaintTest $blocked 'Private relative escape accepted'
    Assert-MaintTest (Test-MaintSet @() @()) 'Empty models set'
    $script:MaintLocation='selftest-lifecycle'
    $script:MockMaintFilter=@{id=('a'*32);cipSha256=('b'*64);otherIds=@('c'*32)}
    $script:MockMaintInstallation=@{root=$scratch;ownerId=('d'*32);models=@($models);native=(Join-Path $scratch 'app.exe');active='versions/0.26.9-before'}
    function Get-MaintInstallation([string]$Root) {return $script:MockMaintInstallation}
    function Get-MaintFilter([switch]$Full) {return $script:MockMaintFilter}
    function Get-MaintData($Installation) {return @((@{path=$models;kind='model';existed=$true;files=@(@{name='weights.bin';bytes=15})}),(@{path=$work;kind='work';existed=$true;files=@()}))}
    $s=[pscustomobject]@{schema='ewp-filter-maintenance-private-v1';sid=(Get-MaintSid);root=$scratch;ownerId=('d'*32);models=@($models);native=(Join-Path $scratch 'app.exe');beforeActive='';anchor=@{id=('a'*32);cipSha256=('b'*64)};phase='Start';otherIds=@();data=@();history=@()}
    Assert-MaintTest (Invoke-MaintPhase $s 'BeforeRepair') 'Before repair flow'
    Assert-MaintTest ($s.phase -ceq 'BeforeRepair') 'Before repair commit'
    Assert-MaintTest (!(Invoke-MaintPhase $s 'AfterRepair')) 'Unperformed repair accepted'
    $script:MockMaintInstallation.active='versions/0.26.9-after'
    $script:MockMaintInstallation.native=Join-Path $scratch 'after.exe'
    $script:MockMaintFilter.id=('f'*32)
    Assert-MaintTest (!(Invoke-MaintPhase $s 'AfterRepair') -and $s.phase -ceq 'BeforeRepair') 'Changed policy must stop before removal'
    $script:MockMaintFilter.id=('a'*32)
    Assert-MaintTest (Invoke-MaintPhase $s 'AfterRepair') 'Repair flow'
    $blocked=$false;try {Assert-MaintSequence $s 'AfterRepair'} catch {$blocked=$true};Assert-MaintTest $blocked 'Out-of-order repair accepted'
    $wrong=[pscustomobject]@{schema=$s.schema;sid='WRONG-ACCOUNT';phase='AfterRepair';history=@();anchor=$s.anchor}
    $blocked=$false;try {Assert-MaintSequence $wrong 'AfterUninstall'} catch {$blocked=$true};Assert-MaintTest $blocked 'Wrong account accepted'
    foreach ($excludedStage in @('Update','Rollback','BeforeUpdate')) {$blocked=$false;try {Assert-MaintSequence $s $excludedStage} catch {$blocked=$true};Assert-MaintTest $blocked 'Excluded stage accepted'}
    # Model/file control surface mocked; reducers and cleanup decision are the real functions.
    function Import-MainFilterSystemModule {}
    function Get-FilterDirectory {return (Join-Path $scratch 'absent-controls')}
    $script:MockRulePresent=$false;$script:MockPolicyPresent=$false;$script:MockOtherMissing=$false
    function Get-OwnMainRule([string]$Name,[string]$Store) {if ($script:MockRulePresent) {return [pscustomobject]@{Name=$Name}}}
    function Invoke-FilterCi([string[]]$Arguments) {
        $ids=@();if (!$script:MockOtherMissing) {$ids+=@([pscustomobject]@{PolicyID=('c'*32);IsSystemPolicy=$true})}
        if ($script:MockPolicyPresent) {$ids+=@([pscustomobject]@{PolicyID=('a'*32);IsSystemPolicy=$false})}
        return [pscustomobject]@{Policies=$ids}
    }
    $script:MockRulePresent=$true
    Assert-MaintTest (!(Invoke-MaintPhase $s 'AfterUninstall') -and $s.phase -ceq 'AfterRepair') 'Remaining rule accepted'
    $script:MockRulePresent=$false;$script:MockPolicyPresent=$true
    Assert-MaintTest (!(Invoke-MaintPhase $s 'AfterUninstall')) 'Remaining own policy accepted'
    $script:MockPolicyPresent=$false;$script:MockOtherMissing=$true
    Assert-MaintTest (!(Invoke-MaintPhase $s 'AfterUninstall')) 'Unrelated policy loss ignored'
    $script:MockOtherMissing=$false
    Assert-MaintTest (Invoke-MaintPhase $s 'AfterUninstall') 'Removal absence flow'
    Assert-MaintTest ($s.phase -ceq 'AfterUninstall') 'Removal commit'
    $script:MaintLocation='selftest-projection'
    $entry=@{stage='AfterUninstall';recordedUtc='2026-12-02T12:00:00Z';result='PASS_AFTER_UNINSTALL';checks=$script:MaintChecks;counts=@{modelFiles=1;workFiles=0;missing=0;changed=0};PRIVATE='SYNTHETIC-PRIVATE-CONTENT';root=$scratch;policyId=('a'*32)}
    $safe=ConvertTo-MaintMetadata $entry
    $zip=Write-MaintReport $scratch @($entry)
    $z=[IO.Compression.ZipFile]::OpenRead($zip)
    try {
        Assert-MaintTest ($z.Entries.Count -eq 1 -and $z.Entries[0].FullName -ceq 'maintenance-check.json') 'One-member export'
        $reader=[IO.StreamReader]::new($z.Entries[0].Open());try {$body=$reader.ReadToEnd()} finally {$reader.Dispose()}
        foreach ($canary in @('SYNTHETIC-PRIVATE',$scratch,('a'*32),('b'*64),(Get-MaintSid))) {Assert-MaintTest (!$body.Contains($canary)) 'Private identity/path/content exported'}
        $j=$body|ConvertFrom-Json;Assert-MaintTest ($j.steps[0].result -ceq 'PASS_AFTER_UNINSTALL' -and !$j.probeChangesSystemPolicy -and !$j.rawIncluded) 'Archive JSON contract'
    } finally {$z.Dispose()}
    $entry.result='SYNTHETIC-PRIVATE-CONTENT';$blocked=$false;try {$null=ConvertTo-MaintMetadata $entry} catch {$blocked=$true};Assert-MaintTest $blocked 'Unbounded result accepted'
    $entry.result='FAILED_CHECKS';$entry.checks=@(@{name='data';passed=$false;error=(Get-MaintError ([IO.IOException]::new('SYNTHETIC-PRIVATE-CONTENT')))})
    Assert-MaintTest (!(ConvertTo-MaintMetadata $entry|ConvertTo-Json -Depth 10).Contains('SYNTHETIC-PRIVATE')) 'Private exception leaked'
} finally {[IO.Directory]::Delete($scratch,$true)}
Write-Host 'Maintenance self-test: PASS. Synthetic sequence/account/absence/data/privacy and actual atomic IO/one-JSON ZIP; no app/security policy operation. Windows readers pending.'

}
Invoke-EwPFilterMaintenanceSelfTest
