# Read-only projection of existing, narrowly queried Security5157 records. No audit changes.
Set-StrictMode -Version Latest
function Read-WfpSafeXml([string]$Xml) {
    if ($Xml.Length -gt 262144) {throw 'Event bound'}
    $settings=[Xml.XmlReaderSettings]::new();$settings.XmlResolver=$null;$settings.DtdProcessing='Prohibit';$settings.MaxCharactersInDocument=262144
    $reader=[Xml.XmlReader]::Create([IO.StringReader]::new($Xml),$settings);$doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null
    try {$doc.Load($reader)} finally {$reader.Dispose()};return ,$doc
}
function Convert-WfpPid([string]$Value) {
    if ($Value -cmatch '^0[xX][0-9a-fA-F]{1,16}$') {$number=[Convert]::ToInt64($Value.Substring(2),16)}
    elseif ($Value -cmatch '^\d{1,10}$') {$number=[long]$Value} else {throw 'Invalid process identity'}
    if ($number -lt 1 -or $number -gt [int]::MaxValue) {throw 'Process identity bound'};return [int]$number
}
function Get-WfpQuery([int]$ProcessId,[datetime]$FromUtc,[datetime]$ToUtc) {
    if ($ProcessId -lt 1 -or $ToUtc -lt $FromUtc -or ($ToUtc-$FromUtc).TotalSeconds -gt 180) {throw 'Query scope bound'}
    $forms=[Collections.Generic.List[string]]::new()
    foreach ($text in @([string]$ProcessId,('0x'+$ProcessId.ToString('x')),('0x'+$ProcessId.ToString('X')),('0x'+$ProcessId.ToString('x8')),('0x'+$ProcessId.ToString('X8')),('0x'+$ProcessId.ToString('x16')),('0x'+$ProcessId.ToString('X16')))) {if (!$forms.Contains($text)) {$forms.Add($text)}}
    $pidClause=($forms | ForEach-Object {"Data[@Name='ProcessID']='"+$_+"'"}) -join ' or '
    $from=$FromUtc.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffffffZ',[Globalization.CultureInfo]::InvariantCulture);$to=$ToUtc.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffffffZ',[Globalization.CultureInfo]::InvariantCulture)
    return "*[System[Provider[@Guid='{54849625-5478-4994-A5BA-3E3B0328C30D}'] and EventID=5157 and TimeCreated[@SystemTime >= '"+$from+"' and @SystemTime <= '"+$to+"']] and EventData["+$pidClause+"]]"
}
function Convert-WfpDenial([string]$Xml,[int]$ProcessId,[datetime]$FromUtc,[datetime]$ToUtc,[string]$OwnRule) {
    if ($OwnRule -cnotmatch '^EwP\.F11\.MainFilter\.[0-9a-f]{32}$') {throw 'Owned rule scope'}
    $doc=Read-WfpSafeXml $Xml;$ns=[Xml.XmlNamespaceManager]::new($doc.NameTable);$ns.AddNamespace('e','http://schemas.microsoft.com/win/2004/08/events/event')
    $system=$doc.SelectSingleNode('/e:Event/e:System',$ns);if (!$system) {throw 'Missing system scope'}
    $provider=$system.SelectSingleNode('e:Provider',$ns);$id=$system.SelectSingleNode('e:EventID',$ns);$time=$system.SelectSingleNode('e:TimeCreated',$ns)
    if (!$provider -or !$id -or !$time -or $provider.GetAttribute('Guid').Trim('{}').ToLowerInvariant() -ne '54849625-5478-4994-a5ba-3e3b0328c30d' -or $id.InnerText -ne '5157') {throw 'Wrong event scope'}
    $when=[datetime]::Parse($time.GetAttribute('SystemTime'),[Globalization.CultureInfo]::InvariantCulture,[Globalization.DateTimeStyles]::RoundtripKind).ToUniversalTime()
    if ($when -lt $FromUtc.ToUniversalTime() -or $when -gt $ToUtc.ToUniversalTime()) {throw 'Wrong event interval'}
    $data=@{}
    foreach ($name in @('ProcessID','Application','FilterOrigin','DestAddress','DestPort','Protocol')) {
        $nodes=$doc.SelectNodes('/e:Event/e:EventData/e:Data[@Name="'+$name+'"]',$ns)
        if ($nodes.Count -gt 1) {throw 'Ambiguous event field'}
        $data[$name]=$(if ($nodes.Count) {$nodes[0].InnerText} else {$null})
    }
    if ((Convert-WfpPid $data.ProcessID) -ne $ProcessId -or !$data.Application -or ($data.Application.Replace('\','/').Split('/')[-1]) -ine 'msedgewebview2.exe') {throw 'Wrong target process'}
    $address=$null;$validAddress=[Net.IPAddress]::TryParse([string]$data.DestAddress,[ref]$address)
    if ($validAddress -and $address.IsIPv4MappedToIPv6) {$address=$address.MapToIPv4()}
    return @{ownRule=($data.FilterOrigin -ceq $OwnRule);originAvailable=(![string]::IsNullOrEmpty($data.FilterOrigin));tcp443=($data.Protocol -ceq '6' -and $data.DestPort -ceq '443');nonLoopback=($validAddress -and ![Net.IPAddress]::IsLoopback($address))}
}
function Assert-WfpPlainPath([string]$Path) {
    $part=[IO.Path]::GetFullPath($Path)
    while ($part) {
        if ((Get-Item -LiteralPath $part -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked input'}
        $next=[IO.Path]::GetDirectoryName($part);if (!$next -or $next -eq $part) {break};$part=$next
    }
}
function Read-WfpJson([string]$Path) {
    Assert-WfpPlainPath $Path;if ((Get-Item -LiteralPath $Path).Length -gt 1MB) {throw 'Metadata size bound'}
    return [IO.File]::ReadAllText($Path) | ConvertFrom-Json
}
function Export-WfpLogResult([string]$Directory,$Summary) {
    $json=Join-Path $Directory 'wfp-log-summary.json';[IO.File]::WriteAllText($json,($Summary | ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
    $zip=Join-Path $Directory ('EwP-WFP-log-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'.zip')
    Compress-Archive -LiteralPath $json -DestinationPath $zip
    return $zip
}
