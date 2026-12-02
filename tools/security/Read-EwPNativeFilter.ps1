#requires -Version 5.1
# Read-only breakdown of the 0.26.7 status reader. Never activates/removes a policy/rule.
[CmdletBinding()]
param([switch]$SelfTest)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$reference=Join-Path $PSScriptRoot 'Reference-NativeFilter-0.26.7.ps1'
if (!(Test-Path -LiteralPath $reference)) {$reference=Join-Path $PSScriptRoot '../../desktop/windows/NativeFilter.ps1'}
$script:ReadCi=@{exitCode=$null;operationCode=$null;jsonRead=$false}
function Import-ReadOnlyReference {
    $item=Get-Item -LiteralPath $reference -Force
    if ($item.Length -gt 100KB -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'Reference rejected'}
    $text=[IO.File]::ReadAllText($item.FullName).Replace("`r`n","`n")
    $sha=[Security.Cryptography.SHA256]::Create()
    try {$digest=([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($text)))).Replace('-','').ToLowerInvariant()} finally {$sha.Dispose()}
    if ($digest -cne 'f75d12c281f58e199239ddd707e00a502bbd74271e85f00bedc5d9336e6ac248') {throw 'Reference hash mismatch'}
    $tokens=$null;$errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseInput($text,[ref]$tokens,[ref]$errors)
    if ($errors.Count) {throw 'Reference syntax invalid'}
    $names=@('Get-MainFilterSpec','Import-MainFilterSystemModule','Get-OwnMainRule','Assert-MainRuleOwnership','Test-MainField','Get-MainPackageCategory','Assert-MainRuleShape','Assert-FilterPlainPath','Get-FilterDirectory','Assert-FilterAcl','Read-FilterLedger','Assert-FilterProfiles','Assert-FilterCompiled','Get-FilterPolicy','Resolve-FilterPolicy')
    $definitions=@()
    foreach ($name in $names) {
        $matches=@($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq $name},$true))
        if ($matches.Count -ne 1) {throw 'Reference definition ambiguous'}
        $definitions+=@($matches[0].Extent.Text)
    }
    # Only the hash-pinned, enumerated read functions enter this script's scope.
    return [scriptblock]::Create(($definitions -join "`n"))
}
function Invoke-FilterCi([string[]]$Arguments) {
    if ($Arguments.Count -ne 2 -or $Arguments[0] -cne '-lp' -or $Arguments[1] -cne '-json') {throw 'Read-only inventory arguments required'}
    $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'CiTool.exe'
    Assert-FilterPlainPath $start.FileName
    $start.Arguments='-lp -json';$start.UseShellExecute=$false;$start.CreateNoWindow=$true
    $start.RedirectStandardOutput=$true;$start.RedirectStandardError=$true
    $p=[Diagnostics.Process]::Start($start)
    try {
        $stdout=$p.StandardOutput.ReadToEndAsync();$stderr=$p.StandardError.ReadToEndAsync()
        if (!$p.WaitForExit(20000)) {try {$p.Kill()} catch {};throw 'Read-only inventory timeout'}
        $out=$stdout.GetAwaiter().GetResult();$null=$stderr.GetAwaiter().GetResult();$script:ReadCi.exitCode=[int]$p.ExitCode
        if ($out.Length -gt 1MB) {throw 'Inventory size bound'}
        # Try parsing even on a nonzero exit so a numeric operation result survives.
        $j=$null;try {$j=$out|ConvertFrom-Json} catch {}
        if ($null -ne $j) {
            $script:ReadCi.jsonRead=$true
            if ($j.PSObject.Properties['OperationResult']) {
                $code=[long]0;$value=[string]$j.OperationResult
                if ($value -cmatch '^0x[0-9a-fA-F]{1,8}$') {$code=[Convert]::ToInt64($value.Substring(2),16);$script:ReadCi.operationCode=$code}
                elseif ([long]::TryParse($value,[ref]$code)) {$script:ReadCi.operationCode=$code}
                else {throw 'Unknown numeric inventory result'}
            }
        }
        if ($p.ExitCode -ne 0 -or $null -eq $j -or ($null -ne $script:ReadCi.operationCode -and $script:ReadCi.operationCode -ne 0)) {throw 'Read-only inventory failed'}
        return $j
    } finally {$p.Dispose()}
}
function New-ReadFailure([Exception]$Exception) {
    $types=@('System.UnauthorizedAccessException','System.Security.SecurityException','System.IO.IOException','System.IO.FileNotFoundException','System.Management.Automation.RuntimeException','System.Management.Automation.CommandNotFoundException','System.Management.Automation.MethodInvocationException','System.ComponentModel.Win32Exception')
    $codes=@();$kinds=@();$e=$Exception
    for ($i=0;$i -lt 4 -and $null -ne $e;$i++) {
        $kind=$e.GetType().FullName
        $kinds+=@($(if ($kind -cin $types) {$kind} else {'other'}));$codes+=@([int]$e.HResult);$e=$e.InnerException
    }
    return @{types=$kinds;codes=$codes}
}
function Invoke-ReadStage([string]$Name,[scriptblock]$Read,[switch]$Skip) {
    $allowed=@('ledger','firewall-module','firewall-profiles','compiled-policy','policy-inventory','persistent-rule','active-rule')
    if ($Name -cnotin $allowed) {throw 'Unknown stage'}
    if ($Skip) {return @{stage=$Name;result='skipped';error=$null;present=$null;shape=$null;failedFields=@()}}
    $script:ReadPresent=$null;$script:ReadShape=$null;$script:MainFilterEvidence=@{stage=$Name;checks=@();failureCode='none'}
    try {
        $null=& $Read
        return @{stage=$Name;result='read';error=$null;present=$script:ReadPresent;shape=$script:ReadShape;failedFields=@()}
    } catch {
        $fields=@('name','group','sourceLocal','enabled','outbound','block','allProfiles','tag','oneApplicationFilter','oneAddressFilter','onePortFilter','programAny','packageAny','protocolAny','localPortAny','remotePortAny','localAddressAny','remoteRangesExact')
        $failed=@()
        foreach ($check in $script:MainFilterEvidence.checks) {foreach ($field in $fields) {if ($check.fields.Contains($field) -and !$check.fields[$field]) {$failed+=@($field)}}}
        return @{stage=$Name;result='failed';error=(New-ReadFailure $_.Exception);present=$script:ReadPresent;shape=$script:ReadShape;failedFields=@($failed|Select-Object -Unique)}
    }
}
function Write-ReadArchive([string]$Directory,$Report) {
    $json=Join-Path $Directory 'filter-read.json'
    [IO.File]::WriteAllText($json,($Report|ConvertTo-Json -Depth 10),[Text.UTF8Encoding]::new($false))
    if ((Get-Item -LiteralPath $json).Length -gt 32KB) {throw 'Metadata size bound'}
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip=Join-Path $Directory ('EwP-native-filter-read-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'.zip')
    $archive=[IO.Compression.ZipFile]::Open($zip,[IO.Compression.ZipArchiveMode]::Create)
    try {$null=[IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive,$json,'filter-read.json')} finally {$archive.Dispose()}
    return $zip
}
try {
    . (Import-ReadOnlyReference)
    if ($SelfTest) {
        # These run the real projection, native-argument guard and one-JSON exporter;
        # no Windows module, inventory, elevation or machine-state access occurs.
        foreach ($bad in @(@('-up','private-policy.cip'),@('-lp'),@('-lp','-json','-r'))) {
            $rejected=$false;try {$null=Invoke-FilterCi $bad} catch {$rejected=$true}
            if (!$rejected) {throw 'Mutation argument accepted'}
        }
        $good=Invoke-ReadStage 'ledger' {$script:ReadPresent=$true}
        $bad=Invoke-ReadStage 'policy-inventory' {throw 'synthetic-private-path-and-token-do-not-export'}
        $skip=Invoke-ReadStage 'compiled-policy' {} -Skip
        if ($good.result -cne 'read' -or $bad.result -cne 'failed' -or $skip.result -cne 'skipped' -or @($bad.error.codes).Count -lt 1) {throw 'Projection regression'}
        $report=@{schema='ewp-native-filter-read-v1';stages=@($good,$bad,$skip);nativeEnforcementProven=$false;policyChanged=$false}
        $temp=Join-Path ([IO.Path]::GetTempPath()) ('ewp-read-selftest-'+[guid]::NewGuid().ToString('N'))
        $null=[IO.Directory]::CreateDirectory($temp)
        try {
            $zip=Write-ReadArchive $temp $report
            $archive=[IO.Compression.ZipFile]::OpenRead($zip)
            try {
                if ($archive.Entries.Count -ne 1 -or $archive.Entries[0].FullName -cne 'filter-read.json') {throw 'Archive projection failed'}
                $reader=[IO.StreamReader]::new($archive.Entries[0].Open());try {$body=$reader.ReadToEnd()} finally {$reader.Dispose()}
                if ($body.Contains('synthetic-private') -or $body.Contains('token-do-not-export')) {throw 'Private detail exported'}
            } finally {$archive.Dispose()}
        } finally {[IO.Directory]::Delete($temp,$true)}
        Write-Host 'Read-only filter self-test: PASS. Pinned read-function selection, argument rejection, error projection and one-JSON ZIP; Windows readers not exercised.'
        exit 0
    }
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess -or [Environment]::Version.Major -ne 4) {throw 'Use Windows PowerShell 5.1 x64 as the ordinary same Windows account'}
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    if (([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'Ordinary account token required to reproduce normal status reads'}
    $base=Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'EwPTranscriptsState'
    if ([IO.DriveInfo]::new([IO.Path]::GetPathRoot($base)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Fixed local output required'}
    Assert-FilterPlainPath $base
    if (!(Test-Path -LiteralPath $base)) {throw 'Existing EwP user-state directory required'}
    $directory=Join-Path $base ('NativeFilterRead-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N'))
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetAccessRuleProtection($true,$false);$acl.SetOwner($identity.User)
    foreach ($sid in @($identity.User,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))}
    $null=[IO.Directory]::CreateDirectory($directory,$acl)
    $script:ReadState=$null;$script:ReadDirectory=$null;$stages=@()
    $stages+=@(Invoke-ReadStage 'ledger' {$script:ReadDirectory=Get-FilterDirectory;$script:ReadState=Read-FilterLedger $script:ReadDirectory;$script:ReadPresent=($null -ne $script:ReadState)})
    $have=($null -ne $script:ReadState)
    $module=Invoke-ReadStage 'firewall-module' {Import-MainFilterSystemModule};$stages+=@($module)
    $stages+=@(Invoke-ReadStage 'firewall-profiles' {Assert-FilterProfiles} -Skip:($module.result -cne 'read'))
    $intent=($have -and $script:ReadState.policyIntent)
    $stages+=@(Invoke-ReadStage 'compiled-policy' {Assert-FilterCompiled $script:ReadDirectory $script:ReadState} -Skip:(!$intent))
    $stages+=@(Invoke-ReadStage 'policy-inventory' {$script:ReadPresent=Get-FilterPolicy ([guid]$script:ReadState.id) -RequireActive} -Skip:(!$intent))
    foreach ($store in @('PersistentStore','ActiveStore')) {
        $stage=$(if ($store -ceq 'PersistentStore') {'persistent-rule'} else {'active-rule'})
        $stages+=@(Invoke-ReadStage $stage {
            $spec=Get-MainFilterSpec ([guid]$script:ReadState.id);$rules=@(Get-OwnMainRule $spec.name $store);$script:ReadPresent=($rules.Count -eq 1)
            if ($rules.Count) {$enabled=$(if ($script:ReadState.desired) {'True'} else {'False'});Assert-MainRuleShape $rules[0] $spec $enabled;$script:ReadShape=$true}
        } -Skip:(!$have -or $module.result -cne 'read'))
    }
    $report=@{schema='ewp-native-filter-read-v1';referenceVersion='0.26.7';recordedUtc=[DateTime]::UtcNow.ToString('o');result='READ_CHECKS_REVIEW_REQUIRED';policyChanged=$false;newCapture=$false;rawIncluded=$false;nativeEnforcementProven=$false;wholeApplicationIsolation=$false;stages=$stages;ci=$script:ReadCi;ledger=$null}
    if ($have) {$report.ledger=@{desired=$script:ReadState.desired;phase=$script:ReadState.phase;policyIntent=$script:ReadState.policyIntent;ruleIntent=$script:ReadState.ruleIntent}}
    $zip=Write-ReadArchive $directory $report
    Write-Host 'Result: READ_CHECKS_REVIEW_REQUIRED. No rule/policy change; no isolation verdict.'
    Write-Host ('Send ONLY metadata ZIP: '+$zip)
} catch {
    $safe=New-ReadFailure $_.Exception
    Write-Host ('Read-only check stopped; safe error codes: '+($safe.codes -join ','))
    exit 2
}
