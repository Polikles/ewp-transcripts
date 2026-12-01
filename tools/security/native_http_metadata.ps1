# Pure allowlist reducer. Never render EventRecord.Message or serialize raw EventData.
Set-StrictMode -Version Latest

function Get-EwPPublicHost([string]$Value) {
    if (!$Value -or $Value.Length -gt 2048) {return $null}
    $hostName=$Value.TrimEnd('.').ToLowerInvariant()
    $ip=$null
    if ([Net.IPAddress]::TryParse($hostName,[ref]$ip)) {
        if ($ip.AddressFamily -ne [Net.Sockets.AddressFamily]::InterNetwork) {return $null}
        $b=$ip.GetAddressBytes()
        if ($b[0] -in @(0,10,127) -or $b[0] -ge 224 -or ($b[0] -eq 169 -and $b[1] -eq 254) -or
            ($b[0] -eq 172 -and $b[1] -ge 16 -and $b[1] -le 31) -or
            ($b[0] -eq 192 -and ($b[1] -eq 168 -or ($b[1] -eq 0 -and $b[2] -in @(0,2)) -or ($b[1] -eq 88 -and $b[2] -eq 99))) -or
            ($b[0] -eq 198 -and ($b[1] -in @(18,19) -or ($b[1] -eq 51 -and $b[2] -eq 100))) -or
            ($b[0] -eq 203 -and $b[1] -eq 0 -and $b[2] -eq 113) -or
            ($b[0] -eq 100 -and $b[1] -ge 64 -and $b[1] -le 127)) {return $null}
        return $ip.ToString()
    }
    if ($hostName -notmatch '^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$' -or
        $hostName -match '\.(local|localhost|internal|lan|home|invalid|test|example)$') {return $null}
    return $hostName
}

function ConvertTo-EwPHttpMetadata {
    param([string]$Xml,[int]$ExpectedPid,[string[]]$ProviderIds,[datetime]$FromUtc,[datetime]$ToUtc)
    $FromUtc=$FromUtc.ToUniversalTime();$ToUtc=$ToUtc.ToUniversalTime()
    if ($Xml.Length -gt 262144) {throw 'Event exceeds decoder bound'}
    $settings=[Xml.XmlReaderSettings]::new();$settings.DtdProcessing='Prohibit';$settings.XmlResolver=$null
    $reader=[Xml.XmlReader]::Create([IO.StringReader]::new($Xml),$settings)
    $doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null
    try {$doc.Load($reader)} finally {$reader.Dispose()}
    $ns=[Xml.XmlNamespaceManager]::new($doc.NameTable);$ns.AddNamespace('e','http://schemas.microsoft.com/win/2004/08/events/event')
    $system=$doc.SelectSingleNode('/e:Event/e:System',$ns)
    if (!$system) {return $null}
    $execution=$system.SelectSingleNode('e:Execution',$ns);$provider=$system.SelectSingleNode('e:Provider',$ns)
    $time=$system.SelectSingleNode('e:TimeCreated',$ns)
    if (!$execution -or !$provider -or !$time) {return $null}
    $eventTime=[datetime]::Parse($time.GetAttribute('SystemTime'),[Globalization.CultureInfo]::InvariantCulture,[Globalization.DateTimeStyles]::RoundtripKind).ToUniversalTime()
    $providerId=$provider.GetAttribute('Guid').Trim('{}').ToLowerInvariant()
    # Identity and time checks precede any user-data reduction. No PID reuse/future instance following.
    if ([int]$execution.GetAttribute('ProcessID') -ne $ExpectedPid -or $providerId -notin $ProviderIds -or $eventTime -lt $FromUtc -or $eventTime -gt $ToUtc) {return $null}
    $result=[ordered]@{timeUtc=$eventTime.ToString('o');pid=$ExpectedPid;providerId=$providerId;fields=@{};omittedFields=0}
    foreach ($name in @('EventID','Task','Opcode','Version')) {
        $node=$system.SelectSingleNode(('e:'+$name),$ns)
        if ($node -and $node.InnerText -match '^\d{1,10}$') {$result[$name]=[long]$node.InnerText}
    }
    foreach ($node in $doc.SelectNodes('/e:Event/e:EventData/e:Data',$ns)) {
        $name=$node.GetAttribute('Name').ToLowerInvariant() -replace '[_-]','';$value=$node.InnerText
        if ($name -in @('url','uri','requesturl','requesturi')) {
            $uri=$null
            if ([Uri]::TryCreate($value,[UriKind]::Absolute,[ref]$uri) -and $uri.Scheme -in @('http','https')) {
                $public=Get-EwPPublicHost $uri.DnsSafeHost
                if ($public) {$result.fields['origin']=$uri.Scheme+'://'+$public+':'+$uri.Port}
            }
        } elseif ($name -in @('hostname','host','servername','server','address','remoteaddress','serveraddress')) {
            $public=Get-EwPPublicHost $value
            if ($public) {$result.fields[$name]=$public}
        } elseif ($name -in @('method','verb','requestverb') -and $value -cmatch '^(GET|HEAD|POST|PUT|DELETE|OPTIONS|PATCH|CONNECT)$') {
            $result.fields['method']=$value
        } elseif ($name -in @('port','serverport','remoteport','statuscode','responsecode','httpstatuscode','errorcode','hresult','length','size','bytes','bytesread','byteswritten','bytesreceived','bytessent','contentlength') -and $value -match '^\d{1,12}$') {
            $result.fields[$name]=[long]$value
        } else {$result.omittedFields++}
    }
    # UserData, buffers, headers, cookies, credentials, query/path values and stack addresses omitted.
    return [pscustomobject]$result
}

function Get-EwPFixedIdentityRoute([string]$ObjectName) {
    # Never export arbitrary path/query/userinfo. Only two independently identified static routes.
    $uri=$null
    if ($ObjectName.StartsWith('/')) {
        $uri=[Uri]::new('https://substrate.office.com'+$ObjectName)
    } elseif (![Uri]::TryCreate($ObjectName,[UriKind]::Absolute,[ref]$uri)) {return $null}
    if ($uri.Scheme -notin @('http','https') -or $uri.Host -ne 'substrate.office.com' -or $uri.UserInfo) {return $null}
    switch ($uri.AbsolutePath.ToLowerInvariant()) {
        '/imageb2/v1.0/me/image/$value' {return 'microsoft-account-image'}
        '/profileb2/v2.0/me/v1profile' {return 'microsoft-account-profile'}
    }
    return $null
}

function Write-EwPMetadataZip([string]$Directory,[string]$Destination) {
    # Explicit, fixed member names; PRIVATE-native.etl is NEVER traversed or included.
    $files=@('F11-native-session.json','F11-native-http.json','F11-native-sockets.json') | ForEach-Object {Join-Path $Directory $_}
    Compress-Archive -LiteralPath $files -DestinationPath $Destination -ErrorAction Stop
}

function ConvertTo-EwPManifestFields([string]$Template) {
    # Registered OS provider schema, NOT field names/values from captured application events.
    if (!$Template) {return}
    if ($Template.Length -gt 262144) {throw 'Schema exceeds decoder bound'}
    $settings=[Xml.XmlReaderSettings]::new();$settings.DtdProcessing='Prohibit';$settings.XmlResolver=$null
    $reader=[Xml.XmlReader]::Create([IO.StringReader]::new($Template),$settings)
    $doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null
    try {$doc.Load($reader)} finally {$reader.Dispose()}
    $count=0
    foreach ($node in $doc.SelectNodes('//*[local-name()="data"]')) {
        $name=$node.GetAttribute('name');$type=$node.GetAttribute('inType')
        if ($count -ge 64) {break}
        if ($name -cmatch '^[A-Za-z][A-Za-z0-9_]{0,79}$' -and $type -cmatch '^win:[A-Za-z0-9]{1,40}$') {
            [pscustomobject]@{name=$name;type=$type};$count++
        }
    }
}
