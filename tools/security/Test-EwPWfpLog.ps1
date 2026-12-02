function Invoke-WfpLogSelfTests {
    $from=[datetime]::SpecifyKind([datetime]'2026-01-01T10:00:00',[DateTimeKind]::Utc);$to=$from.AddSeconds(80)
    $own='EwP.F11.MainFilter.00000000000000000000000000000001'
    $xml=@'
<Event xmlns="http://schemas.microsoft.com/win/2004/08/events/event"><System><Provider Guid="{54849625-5478-4994-A5BA-3E3B0328C30D}"/><EventID>5157</EventID><TimeCreated SystemTime="2026-01-01T10:00:01Z"/><Computer>CANARY-PRIVATE</Computer></System><EventData><Data Name="ProcessID">0x2a</Data><Data Name="Application">\device\CANARY-PRIVATE\msedgewebview2.exe</Data><Data Name="FilterOrigin">OWNRULE</Data><Data Name="DestAddress">198.51.100.1</Data><Data Name="DestPort">443</Data><Data Name="Protocol">6</Data><Data Name="RemoteUserID">CANARY-PRIVATE</Data></EventData></Event>
'@
    $xml=$xml.Replace('OWNRULE',$own)
    foreach ($pidText in @('42','0x2a','0x0000002a','0x000000000000002A')) {
        $row=Convert-WfpDenial ($xml.Replace('0x2a',$pidText)) 42 $from $to $own
        if (!$row.ownRule -or !$row.originAvailable -or !$row.tcp443 -or !$row.nonLoopback) {throw 'Expected scoped own denial not recognized'}
        if (($row | ConvertTo-Json) -match 'CANARY|S-1-|198\.51|00000000000000000000000000000001|42') {throw 'Private event fields exported'}
    }
    $row=Convert-WfpDenial ($xml.Replace($own,'CANARY-PRIVATE')) 42 $from $to $own
    if ($row.ownRule -or !$row.originAvailable) {throw 'Foreign origin attributed to own rule'}
    $row=Convert-WfpDenial ($xml.Replace('<Data Name="FilterOrigin">'+$own+'</Data>','')) 42 $from $to $own
    if ($row.ownRule -or $row.originAvailable) {throw 'Missing origin treated as proof'}
    $row=Convert-WfpDenial ($xml.Replace('198.51.100.1','::ffff:127.0.0.1')) 42 $from $to $own
    if ($row.nonLoopback) {throw 'Mapped loopback classified external'}
    foreach ($bad in @($xml.Replace('0x2a','43'),$xml.Replace('5157','5156'),$xml.Replace('msedgewebview2.exe','CANARY-OTHER.exe'),$xml.Replace('10:00:01Z','11:00:01Z'),$xml.Replace('54849625','00000000'),$xml.Replace('<Data Name="ProcessID">','<Data Name="ProcessID">42</Data><Data Name="ProcessID">'),('<!DOCTYPE x [<!ENTITY x SYSTEM "file:///CANARY-PRIVATE">]>'+$xml))) {
        $blocked=$false;try {Convert-WfpDenial $bad 42 $from $to $own | Out-Null} catch {$blocked=$true}
        if (!$blocked) {throw 'Unscoped/ambiguous/DTD event accepted'}
    }
    $query=Get-WfpQuery 42 $from $to
    $null=[Xml.XPath.XPathExpression]::Compile($query)
    if ($query -notmatch 'EventID=5157' -or $query -notmatch "@Name='ProcessID'" -or $query -notmatch '0x000000000000002a' -or $query -notmatch '2026-01-01T10:01:20' -or $query -match 'CANARY') {throw 'Query scope not fixed'}
    foreach ($pidText in @('-1','0','CANARY','0xFFFFFFFFFFFFFFFF')) {$blocked=$false;try {Convert-WfpPid $pidText | Out-Null} catch {$blocked=$true};if (!$blocked) {throw 'Invalid PID accepted'}}
    $blocked=$false;try {Get-WfpQuery 42 $from $from.AddMinutes(4) | Out-Null} catch {$blocked=$true};if (!$blocked) {throw 'Broad time query accepted'}
    $scratch=Join-Path ([IO.Path]::GetTempPath()) ('ewp-wfp-log-selftest-'+[guid]::NewGuid().ToString('N'));New-Item -ItemType Directory -Path $scratch | Out-Null
    try {
        foreach ($name in @('PRIVATE.etl','Security.evtx','private-event.xml')) {[IO.File]::WriteAllText((Join-Path $scratch $name),'CANARY-PRIVATE')}
        $zip=Export-WfpLogResult $scratch @{synthetic=$true};Add-Type -AssemblyName System.IO.Compression.FileSystem
        $archive=[IO.Compression.ZipFile]::OpenRead($zip)
        try {
            if ($archive.Entries.Count -ne 1 -or $archive.Entries[0].FullName -cne 'wfp-log-summary.json') {throw 'Raw member exported'}
            $reader=[IO.StreamReader]::new($archive.Entries[0].Open());try {if ($reader.ReadToEnd() -match 'CANARY') {throw 'Raw data exported'}} finally {$reader.Dispose()}
        } finally {$archive.Dispose()}
    } finally {Remove-Item -LiteralPath $scratch -Recurse -Force}
    Write-Host 'WFP existing-log self-test: PASS. Synthetic identity/time/origin/privacy/XML/query checks only; no Windows log read or audit/firewall changes.'
}
