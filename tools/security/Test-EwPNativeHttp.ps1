# Synthetic decoder/controller/archive tests; dot-sourced only by the verified entry point.
function Invoke-EwPNativeSelfTest {
    [EwP.F11.ControllerTests]::Run()
    Write-Host 'PASS: x64 layout, unmanaged PID filter, enable failure, session ownership and stop failure handling.'
    $provider='11111111-2222-3333-4444-555555555555'
    $xml=@'
<Event xmlns="http://schemas.microsoft.com/win/2004/08/events/event"><System>
<Provider Name="Synthetic" Guid="{11111111-2222-3333-4444-555555555555}"/><EventID>17</EventID><Version>1</Version><Task>3</Task><Opcode>2</Opcode>
<TimeCreated SystemTime="2026-12-01T10:00:00Z"/><Execution ProcessID="4321"/></System><EventData>
<Data Name="RequestURL">https://user:CANARYPASSWORD@edge.microsoft.com/componentupdater/private-file?token=CANARYQUERY</Data>
<Data Name="Verb">POST</Data><Data Name="StatusCode">200</Data><Data Name="ResponseCode">401</Data><Data Name="ContentLength">5592</Data>
<Data Name="Headers">Authorization: Bearer CANARYAUTH</Data><Data Name="Body">CANARYTRANSCRIPT</Data>
<Data Name="Cookie">CANARYCOOKIE</Data><Data Name="Unknown">CANARYUNKNOWN</Data>
<Data Name="ErrorCode">CANARYERROR</Data><Data Name="HostName">localhost</Data>
</EventData><UserData><Private>CANARYUSERDATA</Private></UserData></Event>
'@
    $arguments=@{Xml=$xml;ExpectedPid=4321;ProviderIds=@($provider);FromUtc=[datetime]'2026-12-01T09:59:00Z';ToUtc=[datetime]'2026-12-01T10:01:00Z'}
    $reduced=ConvertTo-EwPHttpMetadata @arguments
    $json=$reduced | ConvertTo-Json -Depth 6
    if ($json -match 'CANARY|private-file|token=|Authorization|localhost' -or $reduced.fields.origin -ne 'https://edge.microsoft.com:443' -or $reduced.fields.contentlength -ne 5592 -or $reduced.fields.responsecode -ne 401) {throw 'Allowlist privacy/status failure'}
    foreach ($change in @(@{ExpectedPid=9999},@{ProviderIds=@('00000000-0000-0000-0000-000000000000')},@{FromUtc=[datetime]'2026-12-01T10:00:01Z'},@{ToUtc=[datetime]'2026-12-01T09:59:59Z'})) {
        $args2=$arguments.Clone();foreach ($key in $change.Keys) {$args2[$key]=$change[$key]}
        if ($null -ne (ConvertTo-EwPHttpMetadata @args2)) {throw 'PID/provider/time filter failure'}
    }
    foreach ($private in @('127.0.0.1','10.2.3.4','192.168.1.1','172.16.0.1','169.254.1.1','100.64.0.1','192.0.2.1','198.18.0.1','198.51.100.1','203.0.113.1','::1','localhost','workstation','pc.local','pc.internal','CANARY/file?token=x')) {
        if ($null -ne (Get-EwPPublicHost $private)) {throw 'Local host disclosure'}
    }
    $args2=$arguments.Clone();$args2.Xml=$xml.Replace('https://user:CANARYPASSWORD@edge.microsoft.com/componentupdater/private-file?token=CANARYQUERY','http://127.0.0.1:8765/media/CANARYMEDIA')
    if ((ConvertTo-EwPHttpMetadata @args2 | ConvertTo-Json -Depth 6) -match 'CANARY|8765|/media') {throw 'Loopback path disclosure'}
    $blocked=$false
    try {$args2=$arguments.Clone();$args2.Xml='<!DOCTYPE Event [<!ENTITY leak SYSTEM "file:///CANARY">]>'+$xml;ConvertTo-EwPHttpMetadata @args2 | Out-Null} catch {$blocked=$true}
    if (!$blocked) {throw 'DTD allowed'}
    $template='<template xmlns="http://schemas.microsoft.com/win/2004/08/events"><data name="RequestURL" inType="win:UnicodeString"/><data name="Headers" inType="win:UnicodeString" value="CANARYSCHEMA"/><data name="invalid/token" inType="win:UnicodeString"/></template>'
    $fields=@(ConvertTo-EwPManifestFields $template)
    if ($fields.Count -ne 2 -or ($fields | ConvertTo-Json) -match 'CANARY|invalid/token') {throw 'Manifest fields not minimized'}
    Write-Host 'PASS: credentials, paths, query values, headers, body, UserData, loopback and foreign PID/time/provider excluded; DTD blocked.'
    $scratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-f11-selftest-'+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $scratch | Out-Null
    try {
        foreach ($name in @('F11-native-session.json','F11-native-http.json','F11-native-sockets.json')) {[IO.File]::WriteAllText((Join-Path $scratch $name),'{"synthetic":true}')}
        [IO.File]::WriteAllText((Join-Path $scratch 'PRIVATE-native.etl'),'CANARYRAW')
        $zip=Join-Path $scratch 'result.zip';Write-EwPMetadataZip $scratch $zip
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $archive=[IO.Compression.ZipFile]::OpenRead($zip)
        try {
            $names=@($archive.Entries | ForEach-Object {$_.FullName})
            if ($names.Count -ne 3 -or @($names | Where-Object {$_ -notin @('F11-native-session.json','F11-native-http.json','F11-native-sockets.json')}).Count -gt 0) {throw 'Raw archive disclosure'}
        } finally {$archive.Dispose()}
    } finally {Remove-Item -LiteralPath $scratch -Recurse -Force}
    Write-Host 'PASS: actual ZIP contains exactly three metadata JSON files; raw ETL canary excluded.'
}
