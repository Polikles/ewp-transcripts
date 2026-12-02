# Shared diagnostic primitives; no application installation/workspace mutation.
Set-StrictMode -Version Latest
function Assert-ProbePlainPath([string]$Path) {
    $component=[IO.Path]::GetFullPath($Path)
    while ($component) {
        if ((Get-Item -LiteralPath $component -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked probe component'}
        $next=[IO.Path]::GetDirectoryName($component)
        if (!$next -or $next -eq $component) {break};$component=$next
    }
}
function Get-ProbeWindowsIdentity {
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    return @{sid=$identity.User;admin=([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)}
}
function Set-ProbePrivateDirectory([string]$Path,$Sid) {
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($Sid);$acl.SetAccessRuleProtection($true,$false)
    foreach ($ownerSid in @($Sid,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($ownerSid,[Security.AccessControl.FileSystemRights]::FullControl,[Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit',[Security.AccessControl.PropagationFlags]::None,[Security.AccessControl.AccessControlType]::Allow))
    }
    Set-Acl -LiteralPath $Path -AclObject $acl
    Assert-ProbePrivateDirectory $Path $Sid
}
function Assert-ProbePrivateDirectory([string]$Path,$Sid) {
    Assert-ProbePlainPath $Path;$acl=Get-Acl -LiteralPath $Path
    if (!$acl.AreAccessRulesProtected -or $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $Sid.Value) {throw 'Probe ACL owner/protection mismatch'}
    foreach ($rule in $acl.Access) {
        if ($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin @($Sid.Value,'S-1-5-18')) {throw 'Unexpected probe directory grant'}
    }
}
function Write-ProbeJson([string]$Path,$Value) {
    $temp=$Path+'.'+[guid]::NewGuid().ToString('N')+'.tmp'
    try {
        [IO.File]::WriteAllText($temp,($Value | ConvertTo-Json -Depth 10),[Text.UTF8Encoding]::new($false))
        # PowerShell binds literal $null to String.Empty for this .NET string argument.
        # File.Replace needs a true null backup path; NullString also supports Windows PS5.1.
        if (Test-Path -LiteralPath $Path) {[IO.File]::Replace($temp,$Path,[System.Management.Automation.Language.NullString]::Value)} else {[IO.File]::Move($temp,$Path)}
    } finally {
        # On failure preserve the original journal and delete only our uncommitted temp file.
        if ([IO.File]::Exists($temp)) {[IO.File]::Delete($temp)}
    }
}
function Read-ProbeJson([string]$Path) {
    if (!(Test-Path -LiteralPath $Path)) {return $null}
    Assert-ProbePlainPath $Path
    if ((Get-Item -LiteralPath $Path).Length -gt 1MB) {throw 'Probe metadata size limit'}
    try {return [IO.File]::ReadAllText($Path) | ConvertFrom-Json} catch {return $null}
}
function Import-TagTrialKit([string]$Kit) {
    $seen=@{};$source=@{}
    Assert-ProbePlainPath (Join-Path $Kit 'SHA256SUMS.txt')
    foreach ($line in Get-Content -LiteralPath (Join-Path $Kit 'SHA256SUMS.txt')) {
        if ($line -notmatch '^([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)$') {throw 'Invalid kit manifest'}
        $expected=$Matches[1];$name=$Matches[2];$path=Join-Path $Kit $name
        if ($seen.ContainsKey($name)) {throw 'Duplicate kit member'};$seen[$name]=$true;Assert-ProbePlainPath $path
        if ((Get-Item -LiteralPath $path).Length -gt 4MB) {throw 'Kit size limit'}
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {throw 'Kit checksum mismatch'}
        if ($name.EndsWith('.cs') -or $name.EndsWith('.ps1')) {$source[$name]=[IO.File]::ReadAllText($path)}
    }
    foreach ($name in @('Invoke-EwPAppIdTagTrial.ps1','Use-EwPAppIdTagTrial.ps1','Undo-EwPAppIdTagTrial.ps1','F11.TagTrial.Common.ps1','EwP.AppIdToken.cs','EwP.AppIdToken.Tests.cs','Test-EwPAppIdTrial.ps1','AppId-tag-template.xml','Control.zip')) {if (!$seen.ContainsKey($name)) {throw 'Incomplete kit'}}
    return $source
}
function Get-TagTrialGuid([string]$Directory) {
    $full=[IO.Path]::GetFullPath($Directory);$parent=Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState'
    if ([IO.Path]::GetDirectoryName($full) -ine $parent -or [IO.Path]::GetFileName($full) -notmatch '^F11-AppIdTrial-\d{8}-\d{6}-\d{3}-([0-9a-f]{32})$') {throw 'Invalid trial scope'}
    return [guid]::ParseExact($Matches[1],'N')
}
function Get-TagManagedHostPaths([string]$Root,[string]$Active) {
    if ($Active -notmatch '^versions[/\\][a-zA-Z0-9.\-]+$') {throw 'Unsafe active version'}
    # installer.manager.native_executable and desktop shortcut use the ROOT copy.
    # The versioned control copy is retained payload, not the desktop process path.
    return @{desktop=(Join-Path $Root 'EwP.Transcripts.exe');release=(Join-Path (Join-Path $Root $Active) 'control/EwP.Transcripts.exe')}
}
function Select-TagHostCandidates($Processes,[string]$ExpectedExe,[datetime]$AfterUtc) {
    return @($Processes | Where-Object {$null -ne $_ -and $_.Name -ieq 'EwP.Transcripts.exe' -and $_.ExecutablePath -ieq $ExpectedExe -and $_.CreationDate.ToUniversalTime() -ge $AfterUtc})
}
function Get-TagTargetSnapshot([string]$ExpectedExe,[datetime]$AfterUtc,[scriptblock]$Query={param($Filter) Get-CimInstance Win32_Process -Filter $Filter}) {
    # Query injection is used by pure tests; the live helper uses only this fixed CIM query.
    # No host/browser yet is a normal polling state, not an exception or an identity fallback.
    $hosts=@(Select-TagHostCandidates @(& $Query "Name = 'EwP.Transcripts.exe'") $ExpectedExe $AfterUtc)
    $browser=$null
    if ($hosts.Count -eq 1) {
        $hostProcess=$hosts[0]
        $browsers=@(& $Query ('ParentProcessId = '+$hostProcess.ProcessId) | Where-Object {
            $null -ne $_ -and $_.Name -ieq 'msedgewebview2.exe' -and $_.CreationDate -ge $hostProcess.CreationDate
        })
        if ($browsers.Count -eq 1) {$browser=$browsers[0]}
    }
    return @{hosts=$hosts;browser=$browser}
}
function Get-TagFailureLocation([Management.Automation.ErrorRecord]$Failure) {
    $result=@{file='other';line=0};$invocation=$Failure.InvocationInfo
    if ($invocation) {
        $name=[IO.Path]::GetFileName($invocation.ScriptName)
        if ($name -cin @('Use-EwPAppIdTagTrial.ps1','F11.TagTrial.Common.ps1','Invoke-EwPAppIdTagTrial.ps1','Test-EwPAppIdTrial.ps1','F11.MainFilter.Common.ps1')) {
            $result.file=$name;$result.line=[math]::Max(0,[math]::Min(10000,$invocation.ScriptLineNumber))
        }
    }
    return $result
}
function Read-TagPolicy([string]$Path,[guid]$Id,[string]$Key) {
    Assert-ProbePlainPath $Path
    if ((Get-Item -LiteralPath $Path).Length -gt 64KB) {throw 'Policy size limit'}
    $settings=[Xml.XmlReaderSettings]::new();$settings.XmlResolver=$null;$settings.DtdProcessing=[Xml.DtdProcessing]::Prohibit;$settings.MaxCharactersInDocument=64KB
    $reader=[Xml.XmlReader]::Create($Path,$settings);$doc=[Xml.XmlDocument]::new();$doc.XmlResolver=$null
    try {$doc.Load($reader)} finally {$reader.Dispose()}
    if ($doc.DocumentElement.LocalName -ne 'SiPolicy' -or $doc.DocumentElement.NamespaceURI -ne 'urn:schemas-microsoft-com:sipolicy' -or $doc.DocumentElement.GetAttribute('PolicyType') -cne 'AppID Tagging Policy') {throw 'Tag-only policy required'}
    $nodes=@($doc.SelectNodes('//*'));if ($nodes.Count -gt 40) {throw 'Unexpected policy structure'}
    $files=@($doc.SelectNodes('//*[local-name()="FileRules"]/*'))
    if ($files.Count -ne 1 -or $files[0].LocalName -ne 'FileRule' -or $files[0].GetAttribute('Type') -cne 'Attribute' -or $files[0].GetAttribute('FileName') -cne 'msedgewebview2.exe' -or $files[0].GetAttribute('AppIDs') -cne 'EwP.Transcripts.dll' -or $files[0].GetAttribute('MinimumFileVersion') -cne '158.0.4370.45') {throw 'Unexpected file/parent selector'}
    if ($doc.SelectNodes('//*[local-name()="Allow" or local-name()="Deny" or local-name()="FilePath"]').Count -or $doc.SelectNodes('//@FilePath').Count) {throw 'Broad policy selector rejected'}
    foreach ($name in @('PolicyID','BasePolicyID')) {
        $node=$doc.SelectSingleNode('/*/*[local-name()="'+$name+'"]')
        if (!$node -or [guid]$node.InnerText -ne $Id) {throw 'Policy identity mismatch'}
    }
    $tags=@($doc.SelectNodes('//*[local-name()="AppIDTag"]'))
    if ($tags.Count -ne 1 -or $tags[0].GetAttribute('Key') -cne $Key -or $tags[0].GetAttribute('Value') -cne 'BrowserOnly') {throw 'Trial tag mismatch'}
    $options=@($doc.SelectNodes('//*[local-name()="Option"]') | ForEach-Object {$_.InnerText})
    if ($options.Count -ne 3 -or @($options | Select-Object -Unique).Count -ne 3 -or @($options | Where-Object {$_ -notin @('Enabled:UMCI','Enabled:Unsigned System Integrity Policy','Enabled:Update Policy No Reboot')}).Count) {throw 'Unexpected policy options'}
    if ($doc.SelectNodes('//*[local-name()="Signer"]').Count -ne 1 -or $doc.SelectNodes('//*[local-name()="CertRoot" and @Type="TBS"]').Count -ne 1 -or $doc.SelectNodes('//*[local-name()="CertPublisher" and @Value="Microsoft Corporation"]').Count -ne 1) {throw 'Expected Microsoft publisher selector'}
    if ($doc.SelectSingleNode('//*[local-name()="Signer"]').GetAttribute('Name') -cne 'EwP F11 Microsoft WebView2') {throw 'Required public signer label missing or changed'}
    return ,$doc
}
function Test-TagPolicySchema([string]$Path,[string]$SchemaPath) {
    # Full validation against the installed Windows schema before compilation/activation.
    # The explicit schema is local and DTD/external resolution are disabled in both readers.
    Assert-ProbePlainPath $Path;Assert-ProbePlainPath $SchemaPath
    if ((Get-Item -LiteralPath $Path).Length -gt 64KB -or (Get-Item -LiteralPath $SchemaPath).Length -gt 2MB) {throw 'Schema validation size limit'}
    $safe=[Xml.XmlReaderSettings]::new();$safe.XmlResolver=$null;$safe.DtdProcessing=[Xml.DtdProcessing]::Prohibit;$safe.MaxCharactersInDocument=2MB
    $schemas=[Xml.Schema.XmlSchemaSet]::new();$schemas.XmlResolver=$null
    $schemaReader=[Xml.XmlReader]::Create($SchemaPath,$safe)
    try {$null=$schemas.Add('urn:schemas-microsoft-com:sipolicy',$schemaReader);$schemas.Compile()} finally {$schemaReader.Dispose()}
    $issues=[Collections.Generic.List[object]]::new()
    $settings=[Xml.XmlReaderSettings]::new();$settings.XmlResolver=$null;$settings.DtdProcessing=[Xml.DtdProcessing]::Prohibit;$settings.MaxCharactersInDocument=64KB
    $settings.Schemas=$schemas;$settings.ValidationType=[Xml.ValidationType]::Schema
    $settings.ValidationFlags=$settings.ValidationFlags -bor [Xml.Schema.XmlSchemaValidationFlags]::ReportValidationWarnings
    $handler=[Xml.Schema.ValidationEventHandler]{param($sender,$event)
        if ($issues.Count -lt 32) {$issues.Add(@{severity=$event.Severity.ToString();line=[int]$event.Exception.LineNumber;position=[int]$event.Exception.LinePosition})}
    }.GetNewClosure()
    $settings.add_ValidationEventHandler($handler)
    $reader=[Xml.XmlReader]::Create($Path,$settings)
    try {while ($reader.Read()) { }} finally {$reader.Dispose()}
    return @{valid=($issues.Count -eq 0);issues=@($issues.ToArray())}
}
function Invoke-TagCi([string[]]$Arguments) {
    $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'CiTool.exe'
    $start.UseShellExecute=$false;$start.CreateNoWindow=$true;$start.RedirectStandardOutput=$true;$start.RedirectStandardError=$true
    $start.Arguments=($Arguments | ForEach-Object {'"'+$_+'"'}) -join ' '
    $process=[Diagnostics.Process]::Start($start)
    try {
        $stdout=$process.StandardOutput.ReadToEndAsync();$stderr=$process.StandardError.ReadToEndAsync()
        if (!$process.WaitForExit(20000)) {
            if ($Arguments[0] -in @('-up','-rp')) {$script:TagCiMutationUncertain=$true}
            try {$process.Kill();$null=$process.WaitForExit(5000)} catch { };throw 'Owned CiTool timeout; cleanup must be reviewed'
        }
        $out=$stdout.GetAwaiter().GetResult();$null=$stderr.GetAwaiter().GetResult()
        if ($process.ExitCode -ne 0 -or $out.Length -gt 1MB) {throw 'CiTool failed'}
        $json=$(if ([string]::IsNullOrWhiteSpace($out)) {[pscustomobject]@{}} else {$out | ConvertFrom-Json})
        $operation=$json.PSObject.Properties['OperationResult']
        if ($operation -and [string]$operation.Value -notin @('0','0x0','0x00000000')) {throw 'CiTool operation not successful'}
        return $json
    } finally {$process.Dispose()}
}
function Resolve-OwnedTagPolicy($inventory,[guid]$Id) {
    if (!$inventory.PSObject.Properties['Policies'] -or $null -eq $inventory.Policies -or $inventory.Policies -is [string]) {throw 'Policy inventory unavailable'}
    $found=@($inventory.Policies | Where-Object {$_.PSObject.Properties['PolicyID'] -and [guid]$_.PolicyID -eq $Id})
    if ($found.Count -gt 1) {throw 'Ambiguous policy identity'}
    if ($found.Count) {
        if (!$found[0].PSObject.Properties['IsSystemPolicy'] -or $found[0].IsSystemPolicy -isnot [bool] -or $found[0].IsSystemPolicy) {throw 'Refuse system/unknown policy ownership'}
        return @{present=$true}
    }
    return @{present=$false}
}
function Get-OwnedTagPolicy([guid]$Id) {
    return Resolve-OwnedTagPolicy -inventory (Invoke-TagCi -Arguments @('-lp','-json')) -Id $Id
}
function Remove-OwnedTagPolicy([string]$Directory) {
    $id=Get-TagTrialGuid $Directory;$identity=Get-ProbeWindowsIdentity
    if (!$identity.admin) {throw 'Same-account administrator required'};Assert-ProbePrivateDirectory $Directory $identity.sid
    $journal=Read-ProbeJson (Join-Path $Directory 'journal.json')
    if (!$journal -or $journal.schema -ne 'ewp-tag-trial-journal-v1' -or [guid]$journal.policyId -ne $id -or !$journal.preexistingAbsent) {throw 'Owned journal required'}
    $filterMode=$journal.PSObject.Properties['mode'] -and $journal.mode -eq 'main-filter'
    $key=$(if ($filterMode) {'EwP.F11.Filter.'+$id.ToString('N')} else {'EwP-F11-Trial-'+$id.ToString('N')})
    $null=Read-TagPolicy (Join-Path $Directory 'PRIVATE-trial.xml') $id $key
    $cip=Join-Path $Directory 'PRIVATE-trial.cip';Assert-ProbePlainPath $cip
    if ((Get-FileHash -LiteralPath $cip -Algorithm SHA256).Hash -ine $journal.cipSha256) {throw 'Owned compiled policy mismatch'}
    # Remove the rule even if policy removal later fails. Never leave a tagged running app blocked.
    if ($filterMode) {$null=Remove-OwnedMainFilter $Directory $journal}
    $state=Get-OwnedTagPolicy $id
    if ($state.present) {$null=Invoke-TagCi -Arguments @('-rp',$id.ToString('B'),'-json');$state=Get-OwnedTagPolicy $id}
    $result=@{confirmed=(!$state.present);ownPolicyStillListed=$state.present;noRebootRequested=$true}
    Write-ProbeJson (Join-Path $Directory 'cleanup.json') $result
    return $result
}
function Export-TagTrialMetadata([string]$Directory) {
    $files=@();foreach ($name in @('trial-result.json','launcher-result.json','cleanup.json','filter-cleanup.json','main-network.json')) {
        $path=Join-Path $Directory $name;if (Test-Path -LiteralPath $path) {Assert-ProbePlainPath $path;$files+=$path}
    }
    if (!$files.Count) {throw 'No metadata result'}
    $zip=Join-Path $Directory ('EwP-AppId-tags-'+(Get-Date -Format 'yyyyMMdd-HHmmss')+'.zip');Compress-Archive -LiteralPath $files -DestinationPath $zip
    return $zip
}
function Get-TagTrialResult($Rows) {
    if (@($Rows | Where-Object {$_.role -eq 'target-browser'}).Count -ne 1 -or @($Rows | Where-Object {$_.role -eq 'control-browser'}).Count -ne 1 -or @($Rows | Where-Object {$_.status -ne 'READ' -or $_.role -notin @('target-browser','target-child','control-browser','control-child')}).Count) {return 'INCONCLUSIVE_READ_ERROR'}
    if (@($Rows | Where-Object {$_.role.StartsWith('control') -and $_.present}).Count) {return 'SCOPE_REJECTED_CONTROL_TAGGED'}
    $target=@($Rows | Where-Object {$_.role -eq 'target-browser'})[0]
    if (!$target.present -or !$target.valueMatches -or $target.disabled) {return 'TARGET_TAG_NOT_OBSERVED'}
    if (@($Rows | Where-Object {$_.role.StartsWith('target') -and (!$_.present -or !$_.valueMatches -or $_.disabled)}).Count) {return 'PARTIAL_TARGET_TAG_COVERAGE'}
    return 'TAGS_SCOPED_IN_MEASURED_PROCESSES'
}
