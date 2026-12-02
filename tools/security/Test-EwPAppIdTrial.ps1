function Invoke-EwPAppIdTrialPureTests([string]$Kit) {
    # Actual IO, not the lifecycle mock: a journal is created, then updated before any rule.
    $writeScratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-journal-selftest-'+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $writeScratch | Out-Null
    try {
        $journalPath=Join-Path $writeScratch 'journal.json'
        foreach ($stage in @(1,2,3)) {
            Write-ProbeJson $journalPath @{stage=$stage;firewallIntent=($stage -gt 1)}
            $saved=Read-ProbeJson $journalPath
            if (!$saved -or $saved.stage -ne $stage -or $saved.firewallIntent -ne ($stage -gt 1)) {throw 'Actual journal update failed'}
            if (@(Get-ChildItem -LiteralPath $writeScratch -Filter '*.tmp').Count) {throw 'Committed journal left temporary file'}
        }
        # A destination directory forces a real failed commit on both Windows and Linux.
        # It must remain untouched, and the uncommitted sibling temp must be removed.
        $blockedPath=Join-Path $writeScratch 'blocked.json';New-Item -ItemType Directory -Path $blockedPath | Out-Null
        $failed=$false;try {Write-ProbeJson $blockedPath @{stage=4}} catch {$failed=$true}
        if (!$failed -or !(Test-Path -LiteralPath $blockedPath -PathType Container) -or @((Get-ChildItem -LiteralPath $writeScratch -Filter '*.tmp')).Count) {throw 'Failed write cleanup changed destination or left temporary data'}
        if ((Read-ProbeJson $journalPath).stage -ne 3) {throw 'Failed write changed committed journal'}
        if ([Environment]::OSVersion.Platform -eq 'Win32NT') {
            $locked=[IO.File]::Open($journalPath,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
            $failed=$false
            try {try {Write-ProbeJson $journalPath @{stage=4}} catch {$failed=$true}} finally {$locked.Dispose()}
            if (!$failed -or (Read-ProbeJson $journalPath).stage -ne 3 -or @(Get-ChildItem -LiteralPath $writeScratch -Filter '*.tmp').Count) {throw 'Locked destination not preserved or temporary data left'}
            Write-Host 'Windows locked-journal preservation: PASS. Synthetic temporary file only.'
        }
    } finally {Remove-Item -LiteralPath $writeScratch -Recurse -Force}
    Write-Host 'Journal file self-test: PASS. Actual create, repeated atomic update and failed-commit cleanup; no system policy or rule changes.'
    $root=Join-Path ([IO.Path]::GetTempPath()) 'ewp-managed-host-fixture';$paths=Get-TagManagedHostPaths $root 'versions/0.0.0-test'
    if ($paths.desktop -ne (Join-Path $root 'EwP.Transcripts.exe') -or $paths.desktop -eq $paths.release) {throw 'Desktop and retained release host confused'}
    $birth=[datetime]::SpecifyKind([datetime]'2026-01-01T10:00:00',[DateTimeKind]::Utc);$after=$birth.AddSeconds(-1)
    $desktop=[pscustomobject]@{Name='EwP.Transcripts.exe';ExecutablePath=$paths.desktop;CreationDate=$birth;ProcessId=1234}
    $release=[pscustomobject]@{Name='EwP.Transcripts.exe';ExecutablePath=$paths.release;CreationDate=$birth}
    $stale=[pscustomobject]@{Name='EwP.Transcripts.exe';ExecutablePath=$paths.desktop;CreationDate=$birth.AddMinutes(-1)}
    $selected=@(Select-TagHostCandidates @($desktop,$release,$stale) $paths.desktop $after)
    if ($selected.Count -ne 1 -or $selected[0] -ne $desktop) {throw 'Wrong executable or stale host selected'}
    if (@(Select-TagHostCandidates @($release) $paths.desktop $after).Count) {throw 'Retained payload accepted as desktop process'}
    if (@(Select-TagHostCandidates @($desktop,$desktop) $paths.desktop $after).Count -ne 2) {throw 'Ambiguous hosts hidden'}
    foreach ($empty in @($null,@(),@($null))) {
        if (@(Select-TagHostCandidates $empty $paths.desktop $after).Count) {throw 'Empty host set accepted'}
    }
    # Exercise the actual live polling snapshot with deterministic queries, not Windows APIs.
    $state=@{hosts=$null;children=$null;calls=0}
    $query={param($filter)
        $state.calls++
        if ($filter -ceq "Name = 'EwP.Transcripts.exe'") {return $state.hosts}
        if ($filter -ceq 'ParentProcessId = 1234') {return $state.children}
        throw 'Unexpected synthetic CIM filter'
    }.GetNewClosure()
    $snapshot=Get-TagTargetSnapshot $paths.desktop $after $query
    if ($snapshot.hosts.Count -or $snapshot.browser -or $state.calls -ne 1) {throw 'Absent process polling failed'}
    $state.hosts=@($desktop);$state.calls=0
    $snapshot=Get-TagTargetSnapshot $paths.desktop $after $query
    if ($snapshot.hosts.Count -ne 1 -or $snapshot.browser -or $state.calls -ne 2) {throw 'Browser startup gap failed'}
    $browser=[pscustomobject]@{Name='msedgewebview2.exe';CreationDate=$birth.AddSeconds(1)}
    $state.children=@($browser)
    $snapshot=Get-TagTargetSnapshot $paths.desktop $after $query
    if ($snapshot.browser -ne $browser) {throw 'Delayed startup not discovered'}
    $state.children=@($browser,$browser)
    if ((Get-TagTargetSnapshot $paths.desktop $after $query).browser) {throw 'Ambiguous browsers accepted'}
    $state.children=@([pscustomobject]@{Name='msedgewebview2.exe';CreationDate=$birth.AddMinutes(-1)})
    if ((Get-TagTargetSnapshot $paths.desktop $after $query).browser) {throw 'Stale browser ancestry accepted'}
    $state.hosts=@($desktop,$desktop);$state.calls=0
    $snapshot=Get-TagTargetSnapshot $paths.desktop $after $query
    if ($snapshot.hosts.Count -ne 2 -or $snapshot.browser -or $state.calls -ne 1) {throw 'Ambiguous hosts not preserved'}
    $blocked=$false;try {Get-TagTargetSnapshot $paths.desktop $after {throw 'Synthetic query failure'} | Out-Null} catch {$blocked=$true}
    if (!$blocked) {throw 'Failed process query accepted as ready'}
    try {throw 'CANARY-PRIVATE-PATH-AND-MESSAGE'} catch {$location=Get-TagFailureLocation $_}
    if (($location | ConvertTo-Json) -match 'CANARY|[/\\]' -or $location.file -notin @('Test-EwPAppIdTrial.ps1','other')) {throw 'Failure location exposed private data'}
    $rows=@(@{role='target-browser';status='READ';present=$true;valueMatches=$true;disabled=$false},@{role='control-browser';status='READ';present=$false;valueMatches=$false;disabled=$false})
    if ((Get-TagTrialResult $rows) -ne 'TAGS_SCOPED_IN_MEASURED_PROCESSES') {throw 'Positive marker classification'}
    $rows[1].present=$true;if ((Get-TagTrialResult $rows) -ne 'SCOPE_REJECTED_CONTROL_TAGGED') {throw 'Control tag ignored'};$rows[1].present=$false
    $rows[0].present=$false;if ((Get-TagTrialResult $rows) -ne 'TARGET_TAG_NOT_OBSERVED') {throw 'Missing target ignored'};$rows[0].present=$true
    $rows+=@{role='target-child';status='READ';present=$false;valueMatches=$false;disabled=$false}
    if ((Get-TagTrialResult $rows) -ne 'PARTIAL_TARGET_TAG_COVERAGE') {throw 'Child coverage ignored'}
    $rows[2].status='ERROR';if ((Get-TagTrialResult $rows) -ne 'INCONCLUSIVE_READ_ERROR') {throw 'Read failure accepted'}
    $id=[guid]'00000000-0000-0000-0000-000000000001'
    $inventory=[pscustomobject]@{Policies=@([pscustomobject]@{PolicyID=$id.ToString();IsSystemPolicy=$false})}
    if (!(Resolve-OwnedTagPolicy $inventory $id).present) {throw 'Owned policy resolution'}
    foreach ($bad in @([pscustomobject]@{Policies=@([pscustomobject]@{PolicyID=$id.ToString();IsSystemPolicy=$true})},[pscustomobject]@{Policies=@([pscustomobject]@{PolicyID=$id.ToString()})},[pscustomobject]@{Policies=$null})) {
        $blocked=$false;try {Resolve-OwnedTagPolicy $bad $id | Out-Null} catch {$blocked=$true};if (!$blocked) {throw 'Unknown/system policy ownership accepted'}
    }
    $scratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-tag-policy-test-'+[guid]::NewGuid().ToString('N'));New-Item -ItemType Directory -Path $scratch | Out-Null
    try {
        $original=[IO.File]::ReadAllText((Join-Path $Kit 'AppId-tag-template.xml'));$path=Join-Path $scratch 'candidate.xml'
        foreach ($bad in @($original.Replace('AppID Tagging Policy','Base Policy'),$original.Replace('msedgewebview2.exe','*'),$original.Replace('EwP.Transcripts.dll','powershell.exe'),$original.Replace('158.0.4370.45','0.0.0.0'),$original.Replace('Microsoft Corporation','Other publisher'),$original.Replace('Enabled:UMCI','Unexpected option'),$original.Replace('Enabled:UMCI','Enabled:Unsigned System Integrity Policy'),$original.Replace('<SiPolicy','<!DOCTYPE x [<!ENTITY x SYSTEM "file:///PRIVATE-CANARY">]><SiPolicy'),$original.Replace(' Name="EwP F11 Microsoft WebView2"',''))) {
            [IO.File]::WriteAllText($path,$bad);$blocked=$false
            try {Read-TagPolicy $path ([guid]::Empty) 'EwP-F11-Trial-TEMPLATE' | Out-Null} catch {$blocked=$true}
            if (!$blocked) {throw 'Unsafe tag candidate accepted'}
        }
        # A small independent XSD fixture exercises the validation engine, not Windows compilation.
        # Signer Name is required by Microsoft's SiPolicy contract; v1 omitted it.
        $schema=Join-Path $scratch 'fixture.xsd'
        [IO.File]::WriteAllText($schema,@'
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema" targetNamespace="urn:schemas-microsoft-com:sipolicy" elementFormDefault="qualified">
  <xs:element name="SiPolicy"><xs:complexType><xs:sequence>
    <xs:element name="Signer"><xs:complexType><xs:attribute name="Name" type="xs:string" use="required" /></xs:complexType></xs:element>
  </xs:sequence></xs:complexType></xs:element>
</xs:schema>
'@)
        $valid='<SiPolicy xmlns="urn:schemas-microsoft-com:sipolicy"><Signer Name="CANARY-PRIVATE" /></SiPolicy>'
        [IO.File]::WriteAllText($path,$valid)
        if (!(Test-TagPolicySchema $path $schema).valid) {throw 'Valid schema fixture rejected'}
        [IO.File]::WriteAllText($path,$valid.Replace(' Name="CANARY-PRIVATE"',''))
        $validation=Test-TagPolicySchema $path $schema
        if ($validation.valid -or !$validation.issues.Count) {throw 'Missing required attribute accepted by schema validator'}
        [IO.File]::WriteAllText($path,$valid.Replace('Name=','CANARY-PRIVATE='))
        $validation=Test-TagPolicySchema $path $schema
        if ($validation.valid -or ($validation | ConvertTo-Json -Depth 5) -match 'CANARY') {throw 'Schema error value leak or unsafe acceptance'}
        [IO.File]::WriteAllText($path,'<!DOCTYPE x [<!ENTITY x SYSTEM "file:///CANARY-PRIVATE">]>'+$valid)
        $blocked=$false;try {Test-TagPolicySchema $path $schema | Out-Null} catch {$blocked=$true}
        if (!$blocked) {throw 'Schema reader accepted DTD'}
    } finally {Remove-Item -LiteralPath $scratch -Recurse -Force}
}
