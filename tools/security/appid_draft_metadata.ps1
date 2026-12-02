# Pure, bounded draft projection. No policy activation, process tokens or network APIs.
function ConvertTo-EwPAppIdDraftMetadata([string]$Xml,[string]$HostExe,[string]$RuntimeExe,[string]$HostOriginalFilename='') {
    if (!$Xml -or $Xml.Length -gt 1MB) {throw 'Draft size limit'}
    $settings=[Xml.XmlReaderSettings]::new();$settings.DtdProcessing=[Xml.DtdProcessing]::Prohibit
    $settings.XmlResolver=$null;$settings.MaxCharactersInDocument=1MB
    $reader=[Xml.XmlReader]::Create([IO.StringReader]::new($Xml),$settings)
    $doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null
    try {$doc.Load($reader)} finally {$reader.Dispose()}
    if ($doc.DocumentElement.LocalName -ne 'SiPolicy' -or $doc.DocumentElement.NamespaceURI -ne 'urn:schemas-microsoft-com:sipolicy') {throw 'Unexpected policy schema'}
    $nodes=@($doc.SelectNodes('//*'));if ($nodes.Count -gt 5000) {throw 'Draft node limit'}
    $elements=@('SiPolicy','VersionEx','PolicyID','BasePolicyID','PlatformID','Rules','Rule','Option','EKUs','EKU','FileRules','FileAttrib','FileRule','AppIDTags','AppIDTag','Allow','Deny','Signers','Signer','CertRoot','CertPublisher','CertIssuer','CertEKU','FileAttribRef','SigningScenarios','SigningScenario','ProductSigners','AllowedSigners','AllowedSigner','FileRulesRef','FileRuleRef','UpdatePolicySigners','Settings','Setting','Value','String','UInt32','Boolean','HvciOptions','CiSigners','CiSigner','SupplementalPolicySigners')
    $attributes=@('ID','FriendlyName','Name','FileName','FilePath','AppIDs','AppID','AppIDRef','Value','Type','PolicyType','IDRef','RuleID','SignerId','Provider','Key','ValueName','Version','Hash','MinimumFileVersion','MaximumFileVersion','PackageFamilyName','PackageVersion','FileDescription','ProductName','InternalName','OriginalFileName')
    $references=@('ID','IDRef','RuleID','SignerId','AppIDRef')
    $aliases=@{};$records=@();$hostBindings=0;$index=0
    # Handle Windows paths as strings even during portable synthetic tests.
    $hostName=($HostExe -split '[\\/]')[-1];$runtimeName=($RuntimeExe -split '[\\/]')[-1]
    foreach ($node in $nodes) {
        $fields=@();if ($node.Attributes.Count -gt 64) {throw 'Draft attribute limit'}
        foreach ($attribute in $node.Attributes) {
            $name=$attribute.LocalName;if ($name -notin $attributes) {$name='other'}
            $value=$attribute.Value;$kind='omitted';$alias=$null
            if ($attribute.LocalName -in $references -and $value) {
                if (!$aliases.ContainsKey($value)) {$aliases[$value]='ref-'+($aliases.Count+1)}
                $kind='reference';$alias=$aliases[$value]
            } elseif ($value -ieq $HostExe) {$kind='host-path'}
            elseif ($value -ieq $hostName) {$kind='host-filename'}
            elseif ($HostOriginalFilename -and $value -ceq $HostOriginalFilename) {$kind='host-original-filename'}
            elseif ($value -ieq $RuntimeExe) {$kind='runtime-path'}
            elseif ($value -ieq $runtimeName) {$kind='runtime-filename'}
            elseif ($value -ceq 'EwP-F11-Draft' -or $value -ceq 'BrowserOnly') {$kind='owned-test-marker'}
            if ($attribute.LocalName -in @('AppID','AppIDs') -and $kind -in @('host-path','host-filename','host-original-filename')) {$hostBindings++}
            $field=@{name=$name;valueClass=$kind};if ($alias) {$field.reference=$alias};$fields+=$field
        }
        $name=$node.LocalName;if ($name -notin $elements) {$name='other'}
        $record=@{index=$index;element=$name;attributes=$fields;children=$node.ChildNodes.Count};$index++
        if ($name -eq 'Option') {
            $option=$node.InnerText
            $record.option=$(if ($option -in @('Enabled:UMCI','Enabled:Update Policy No Reboot','Disabled:Runtime FilePath Rule Protection','Enabled:Unsigned System Integrity Policy','Enabled:Audit Mode')) {$option} else {'other'})
        }
        $records+=$record
    }
    $type=$doc.DocumentElement.GetAttribute('PolicyType')
    return @{schema='ewp-appid-draft-structure-v1';policyType=$(if ($type -ieq 'AppID Tagging Policy') {'tagging'} elseif ($type -ieq 'Base Policy') {'base'} elseif ($type -ieq 'Supplemental Policy') {'supplemental'} else {'other'});
        directHostAppIdAttributes=$hostBindings;records=$records;allUnrecognizedValuesOmitted=$true;
        provesEffectiveTagging=$false;activationPerformed=$false}
}
function Write-EwPAppIdMetadataZip([string]$Directory) {
    $names=@('metadata.json','policy-structure.json');$files=@()
    foreach ($name in $names) {
        $path=Join-Path $Directory $name
        if (Test-Path -LiteralPath $path) {
            if ((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked export rejected'}
            $files+=$path
        }
    }
    if (!$files.Count) {throw 'No metadata to export'}
    $zip=Join-Path $Directory ('EwP-AppId-readiness-'+(Get-Date -Format 'yyyyMMdd-HHmmss')+'.zip')
    Compress-Archive -LiteralPath $files -DestinationPath $zip
    return $zip
}
