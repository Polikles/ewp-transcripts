function Invoke-EwPAppIdMetadataSelfTest {
    $hostExe='C:\Users\CANARYUSER\EwP\EwP.Transcripts.exe';$runtimeExe='C:\Program Files\CANARYRUNTIME\msedgewebview2.exe'
    $xml=@'
<SiPolicy xmlns="urn:schemas-microsoft-com:sipolicy" PolicyType="AppID Tagging Policy">
<FileRules><FileAttrib ID="CANARYID" AppIDs="C:\Users\CANARYUSER\EwP\EwP.Transcripts.exe" FriendlyName="CANARYNAME"/></FileRules>
<Signers><Signer ID="CANARYSIGNER"><FileAttribRef RuleID="CANARYID"/></Signer></Signers>
<Settings><Setting Provider="CANARYPROVIDER" Key="EwP-F11-Draft"><Value><String>CANARYSECRET</String></Value></Setting></Settings>
<CANARYELEMENT CANARYATTRIBUTE="CANARYVALUE"/>
</SiPolicy>
'@
    $value=ConvertTo-EwPAppIdDraftMetadata $xml $hostExe $runtimeExe
    $encoded=$value | ConvertTo-Json -Depth 10
    if ($encoded -match 'CANARY|Users|Program Files' -or $value.policyType -ne 'tagging' -or $value.directHostAppIdAttributes -ne 1 -or $value.provesEffectiveTagging) {throw 'Draft projection privacy/type failure'}
    $ids=@($value.records | ForEach-Object {$_.attributes} | Where-Object {$_.name -in @('ID','RuleID')})
    if ($ids.Count -ne 3 -or $ids[0].reference -ne $ids[2].reference -or $ids[0].reference -eq $ids[1].reference) {throw 'Reference projection failure'}
    $value=ConvertTo-EwPAppIdDraftMetadata ($xml.Replace('AppID Tagging Policy','Base Policy').Replace('AppIDs=','FriendlyName=').Replace(' FriendlyName="CANARYNAME"','')) $hostExe $runtimeExe
    if ($value.policyType -ne 'base' -or $value.directHostAppIdAttributes -ne 0) {throw 'Base/unbound draft incorrectly accepted'}
    $modern=$xml.Replace('FileAttrib ID=','FileRule Type="Attribute" ID=').Replace('C:\Users\CANARYUSER\EwP\EwP.Transcripts.exe','EwP.Transcripts.dll')
    $value=ConvertTo-EwPAppIdDraftMetadata $modern $hostExe $runtimeExe 'EwP.Transcripts.dll'
    if ($value.directHostAppIdAttributes -ne 1 -or @($value.records | Where-Object {$_.element -eq 'FileRule'}).Count -ne 1 -or ($value | ConvertTo-Json -Depth 10) -match 'CANARY') {throw 'Observed FileRule/original-filename format not handled safely'}
    foreach ($bad in @('<!DOCTYPE SiPolicy [<!ENTITY leak SYSTEM "file:///CANARY">]>'+$xml,'<Other/>',('x'*(1MB+1)))) {
        $blocked=$false;try {ConvertTo-EwPAppIdDraftMetadata $bad $hostExe $runtimeExe | Out-Null} catch {$blocked=$true}
        if (!$blocked) {throw 'Unsafe draft accepted'}
    }
    $scratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-appid-selftest-'+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $scratch | Out-Null
    try {
        foreach ($name in @('metadata.json','policy-structure.json')) {[IO.File]::WriteAllText((Join-Path $scratch $name),'{"synthetic":true}')}
        [IO.File]::WriteAllText((Join-Path $scratch 'PRIVATE-appid-draft.xml'),'CANARYPRIVATE')
        [IO.File]::WriteAllText((Join-Path $scratch 'PRIVATE-token.json'),'CANARYTOKEN')
        $zip=Write-EwPAppIdMetadataZip $scratch
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $archive=[IO.Compression.ZipFile]::OpenRead($zip)
        try {
            if ($archive.Entries.Count -ne 2) {throw 'Archive member count'}
            foreach ($entry in $archive.Entries) {
                if ($entry.FullName -notin @('metadata.json','policy-structure.json')) {throw 'Private draft included'}
                $reader=[IO.StreamReader]::new($entry.Open());try {if ($reader.ReadToEnd() -match 'CANARY') {throw 'Private data included'}} finally {$reader.Dispose()}
            }
        } finally {$archive.Dispose()}
    } finally {Remove-Item -LiteralPath $scratch -Recurse -Force}
    Write-Host 'AppId metadata self-test: PASS. Synthetic projection/archive checks only; Windows ConfigCI not qualified.'
}
