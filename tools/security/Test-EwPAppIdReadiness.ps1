#requires -Version 5.1
# Generates an OFFLINE draft file only. Never imports/activates CI or firewall policy.
[CmdletBinding()]
param([string]$InstallRoot,[switch]$SelfTest)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$kit=Split-Path -Parent $PSCommandPath;$directory=$null;$phase='verify-kit';$report=$null
function Assert-AppIdPlainPath([string]$Path) {
    $component=[IO.Path]::GetFullPath($Path)
    while ($component) {
        if ((Get-Item -LiteralPath $component -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked component rejected'}
        $next=[IO.Path]::GetDirectoryName($component);if (!$next -or $next -eq $component) {break};$component=$next
    }
}
function Read-AppIdManagedJson([string]$Path) {
    Assert-AppIdPlainPath $Path
    if ((Get-Item -LiteralPath $Path).Length -gt 1MB) {throw 'Managed metadata size limit'}
    return [IO.File]::ReadAllText($Path) | ConvertFrom-Json
}
function Write-AppIdJson([string]$Path,$Value) {[IO.File]::WriteAllText($Path,($Value | ConvertTo-Json -Depth 12),[Text.UTF8Encoding]::new($false))}
try {
    $manifest=Join-Path $kit 'SHA256SUMS.txt';Assert-AppIdPlainPath $manifest;$seen=@{};$source=@{}
    foreach ($line in Get-Content -LiteralPath $manifest) {
        if ($line -notmatch '^([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)$') {throw 'Invalid kit manifest'}
        $expected=$Matches[1];$name=$Matches[2];$path=Join-Path $kit $name
        if ($seen.ContainsKey($name)) {throw 'Duplicate kit member'};$seen[$name]=$true;Assert-AppIdPlainPath $path
        if ((Get-Item -LiteralPath $path).Length -gt 4MB) {throw 'Kit size limit'}
        $bytes=[IO.File]::ReadAllBytes($path);$hash=[Security.Cryptography.SHA256]::Create()
        try {$actual=([BitConverter]::ToString($hash.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()} finally {$hash.Dispose()}
        if ($actual -ne $expected) {throw 'Kit checksum mismatch'}
        if ($name.EndsWith('.ps1')) {$source[$name]=[Text.Encoding]::UTF8.GetString($bytes)}
    }
    foreach ($name in @('Test-EwPAppIdReadiness.ps1','Test-EwPAppIdMetadata.ps1','appid_draft_metadata.ps1')) {if (!$source.ContainsKey($name)) {throw 'Incomplete kit'}}
    . ([scriptblock]::Create($source['appid_draft_metadata.ps1']))
    if ($SelfTest) {. ([scriptblock]::Create($source['Test-EwPAppIdMetadata.ps1']));Invoke-EwPAppIdMetadataSelfTest;exit 0}
    $phase='preflight'
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess -or !$InstallRoot) {throw 'Windows x64 and explicit InstallRoot required'}
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    if (!([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'Run this draft-only check in same-account administrator PowerShell'}
    $parent=Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState'
    if ($parent.StartsWith('\\') -or [IO.DriveInfo]::new([IO.Path]::GetPathRoot($parent)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Private output must be on a local fixed disk'}
    if (!(Test-Path -LiteralPath $parent)) {New-Item -ItemType Directory -Path $parent | Out-Null}
    Assert-AppIdPlainPath $parent
    $directory=Join-Path $parent ('F11-AppId-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $directory | Out-Null
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($identity.User);$acl.SetAccessRuleProtection($true,$false)
    foreach ($sid in @($identity.User,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,[Security.AccessControl.FileSystemRights]::FullControl,[Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit',[Security.AccessControl.PropagationFlags]::None,[Security.AccessControl.AccessControlType]::Allow))
    }
    Set-Acl -LiteralPath $directory -AclObject $acl
    $check=Get-Acl -LiteralPath $directory
    if (!$check.AreAccessRulesProtected -or $check.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $identity.User.Value) {throw 'Private directory ACL mismatch'}
    foreach ($rule in $check.Access) {if ($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin @($identity.User.Value,'S-1-5-18')) {throw 'Unexpected ACL grant'}}
    $report=@{schema='ewp-appid-readiness-v1';status='INCOMPLETE';phase=$phase;recordedUtc=[datetime]::UtcNow.ToString('o');windowsVersion=[Environment]::OSVersion.Version.ToString();powerShellVersion=$PSVersionTable.PSVersion.ToString();changesSecurityPolicy=$false;changesFirewall=$false;applicationLaunched=$false;newRuntimeDownloaded=$false;effectiveFilteringQualified=$false;activationPerformed=$false}
    $phase='managed-installation'
    $root=[IO.Path]::GetFullPath($InstallRoot).TrimEnd('\')
    if ($root.StartsWith('\\') -or [IO.DriveInfo]::new([IO.Path]::GetPathRoot($root)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Installation must be on a local fixed disk'}
    Assert-AppIdPlainPath $root
    foreach ($name in @('owner.json','installation.json')) {
        $value=Read-AppIdManagedJson (Join-Path $root $name)
        if ($value.kind -ne 'ewp-transcripts-managed-v1' -or [IO.Path]::GetFullPath($value.root).TrimEnd('\') -ine $root) {throw 'Installation identity mismatch'}
        if ($name -eq 'installation.json') {$active=[string]$value.active}
    }
    if ($active -notmatch '^versions[/\\][a-zA-Z0-9.\-]+$') {throw 'Invalid active version path'}
    $hostExe=Join-Path (Join-Path $root $active) 'control\EwP.Transcripts.exe';Assert-AppIdPlainPath $hostExe
    if (!(Test-Path -LiteralPath $hostExe -PathType Leaf)) {throw 'Native host missing'}
    $report.managedNativeHostFound=$true
    foreach ($name in @('WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS','WEBVIEW2_USER_DATA_FOLDER','WEBVIEW2_BROWSER_EXECUTABLE_FOLDER','WEBVIEW2_RELEASE_CHANNEL_PREFERENCE','WEBVIEW2_CHANNEL_SEARCH_KIND')) {
        if ([Environment]::GetEnvironmentVariable($name)) {throw 'Existing WebView override; no ambiguous draft target'}
    }
    $phase='runtime-candidate';$candidates=@()
    foreach ($base in @((Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Microsoft\EdgeWebView\Application'),(Join-Path $env:LOCALAPPDATA 'Microsoft\EdgeWebView\Application'))) {
        if (!(Test-Path -LiteralPath $base)) {continue};Assert-AppIdPlainPath $base
        foreach ($item in Get-ChildItem -LiteralPath $base -Directory) {
            if ($item.Name -notmatch '^\d+\.\d+\.\d+\.\d+$') {continue}
            $exe=Join-Path $item.FullName 'msedgewebview2.exe'
            if (Test-Path -LiteralPath $exe -PathType Leaf) {Assert-AppIdPlainPath $exe;$candidates+=@{version=[version]$item.Name;path=$exe}}
        }
    }
    if (!$candidates.Count) {throw 'No standard-location Evergreen candidate; do not broaden search'}
    $candidate=$candidates | Sort-Object -Property version -Descending | Select-Object -First 1
    $runtimeExe=$candidate.path;$report.runtimeCandidateVersion=$candidate.version.ToString();$report.runtimeCandidateIsEffectiveSelectionProven=$false
    $phase='built-in-capabilities';$capabilities=@{};$moduleBases=@{}
    foreach ($module in @('ConfigCI','NetSecurity')) {
        $moduleFile=Join-Path ([Environment]::GetFolderPath('System')) ('WindowsPowerShell\v1.0\Modules\'+$module+'\'+$module+'.psd1')
        $capabilities[$module+'Available']=Test-Path -LiteralPath $moduleFile -PathType Leaf
        if ($capabilities[$module+'Available']) {Assert-AppIdPlainPath $moduleFile;Import-Module -Name $moduleFile -ErrorAction Stop -WarningAction SilentlyContinue;$moduleBases[$module]=[IO.Path]::GetDirectoryName($moduleFile)}
    }
    $requirements=@{'New-CIPolicyRule'=@('DriverFilePath','Level','AppID');'New-CIPolicy'=@('Rules','FilePath','AppIdTaggingPolicy','AppIdTaggingKey','AppIdTaggingValue');'Set-CIPolicyIdInfo'=@('FilePath','ResetPolicyID');'New-NetFirewallRule'=@('PolicyAppId')}
    $commands=@{}
    foreach ($name in $requirements.Keys) {
        $module=$(if ($name -eq 'New-NetFirewallRule') {'NetSecurity'} else {'ConfigCI'})
        $command=$null
        if ($capabilities[$module+'Available']) {
            $command=Get-Command -Name ($module+'\'+$name) -ErrorAction SilentlyContinue
            if ($command -and $command.Module.ModuleBase -ine $moduleBases[$module]) {throw 'Unexpected command module source'}
        }
        $commands[$name]=$command;$capabilities[$name]=@{available=($null -ne $command);parameters=@{}}
        foreach ($parameter in $requirements[$name]) {$capabilities[$name].parameters[$parameter]=($null -ne $command -and $command.Parameters.ContainsKey($parameter))}
    }
    $capabilities.firewallClassQuerySucceeded=$false;$capabilities.firewallClassPolicyAppId=$false
    try {
        $firewallClass=Get-CimClass -Namespace root/StandardCimv2 -ClassName MSFT_NetFirewallRule -ErrorAction Stop
        $capabilities.firewallClassQuerySucceeded=$true
        $capabilities.firewallClassPolicyAppId=@($firewallClass.CimClassProperties | Where-Object {$_.Name -eq 'PolicyAppId'}).Count -gt 0
    } catch { } # Capability absence is recorded, never a fallback that changes policy.
    $report.capabilities=$capabilities
    $canGenerate=$true
    foreach ($name in @('New-CIPolicyRule','New-CIPolicy')) {foreach ($parameter in $requirements[$name]) {if (!$capabilities[$name].parameters[$parameter]) {$canGenerate=$false}}}
    if (!$canGenerate) {$report.status='UNSUPPORTED_DRAFT_COMMANDS'} else {
        $phase='draft-rule'
        $rules=ConfigCI\New-CIPolicyRule -DriverFilePath $runtimeExe -Level FilePublisher -AppID $hostExe -ErrorAction Stop -WarningAction SilentlyContinue
        if (!$rules) {throw 'No candidate rules generated'}
        $report.candidateRuleCount=@($rules).Count;$phase='draft-policy'
        $draft=Join-Path $directory 'PRIVATE-appid-draft.xml'
        ConfigCI\New-CIPolicy -Rules $rules -FilePath $draft -AppIdTaggingPolicy -AppIdTaggingKey 'EwP-F11-Draft' -AppIdTaggingValue 'BrowserOnly' -ErrorAction Stop -WarningAction SilentlyContinue | Out-Null
        # Some Windows builds need explicit tag-policy identity finalization. File-only operation.
        $set=$commands['Set-CIPolicyIdInfo']
        if ($set -and $set.Parameters.ContainsKey('AppIdTaggingPolicy')) {
            $phase='draft-identity'
            ConfigCI\Set-CIPolicyIdInfo -FilePath $draft -ResetPolicyID -AppIdTaggingPolicy -ErrorAction Stop -WarningAction SilentlyContinue | Out-Null
        }
        $phase='project-local-draft';Assert-AppIdPlainPath $draft
        if ((Get-Item -LiteralPath $draft).Length -gt 1MB) {throw 'Draft size limit'}
        $original=[Diagnostics.FileVersionInfo]::GetVersionInfo($hostExe).OriginalFilename
        $projection=ConvertTo-EwPAppIdDraftMetadata ([IO.File]::ReadAllText($draft)) $hostExe $runtimeExe $original
        Write-AppIdJson (Join-Path $directory 'policy-structure.json') $projection
        $report.status='DRAFT_REVIEW_REQUIRED';$report.draftPolicyType=$projection.policyType;$report.directHostAppIdAttributes=$projection.directHostAppIdAttributes
    }
    $report.phase='complete';Write-AppIdJson (Join-Path $directory 'metadata.json') $report
    $zip=Write-EwPAppIdMetadataZip $directory
    Write-Host ('Result: '+$report.status+'; not an applied network restriction.')
    Write-Host ('Send ONLY this metadata ZIP: '+$zip)
    Write-Host 'PRIVATE-appid-draft.xml stays local. Do not deploy it manually; no policy was activated.'
} catch {
    Write-Host ('AppId readiness FAILED at '+$phase+'; '+$_.Exception.GetType().FullName+' / '+[int]$_.Exception.HResult)
    if ($report -and $directory) {
        $report.status='FAILED';$report.phase=$phase;$report.errorType=$_.Exception.GetType().FullName;$report.errorCode=[int]$_.Exception.HResult
        try {Write-AppIdJson (Join-Path $directory 'metadata.json') $report;$zip=Write-EwPAppIdMetadataZip $directory;Write-Host ('Send ONLY this failure metadata ZIP: '+$zip)} catch {Write-Host 'No archive created; send the fixed phase/type/code from the console.'}
    }
    exit 2
}
