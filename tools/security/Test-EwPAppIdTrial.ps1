function Invoke-EwPAppIdTrialPureTests([string]$Kit) {
    $root=Join-Path ([IO.Path]::GetTempPath()) 'ewp-managed-host-fixture';$paths=Get-TagManagedHostPaths $root 'versions/0.0.0-test'
    if ($paths.desktop -ne (Join-Path $root 'EwP.Transcripts.exe') -or $paths.desktop -eq $paths.release) {throw 'Desktop and retained release host confused'}
    $birth=[datetime]::SpecifyKind([datetime]'2026-01-01T10:00:00',[DateTimeKind]::Utc);$after=$birth.AddSeconds(-1)
    $desktop=[pscustomobject]@{Name='EwP.Transcripts.exe';ExecutablePath=$paths.desktop;CreationDate=$birth}
    $release=[pscustomobject]@{Name='EwP.Transcripts.exe';ExecutablePath=$paths.release;CreationDate=$birth}
    $stale=[pscustomobject]@{Name='EwP.Transcripts.exe';ExecutablePath=$paths.desktop;CreationDate=$birth.AddMinutes(-1)}
    $selected=@(Select-TagHostCandidates @($desktop,$release,$stale) $paths.desktop $after)
    if ($selected.Count -ne 1 -or $selected[0] -ne $desktop) {throw 'Wrong executable or stale host selected'}
    if (@(Select-TagHostCandidates @($release) $paths.desktop $after).Count) {throw 'Retained payload accepted as desktop process'}
    if (@(Select-TagHostCandidates @($desktop,$desktop) $paths.desktop $after).Count -ne 2) {throw 'Ambiguous hosts hidden'}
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
