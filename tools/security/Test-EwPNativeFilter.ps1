#requires -Version 5.1
# Read-only installed-candidate checks plus synthetic embedded self-test. No policy activation.
[CmdletBinding()]
param([string]$InstallRoot,[ValidateSet('initial','enabled','disabled')][string]$Expected='initial',[switch]$SelfTest)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
function Assert-PlainFilterTestPath([string]$Path) {
    $p=[IO.Path]::GetFullPath($Path)
    if ($p.StartsWith('\\')) {throw 'Remote path rejected'}
    while ($p) {
        if ((Get-Item -LiteralPath $p -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked path rejected'}
        $next=[IO.Path]::GetDirectoryName($p);if (!$next -or $next -eq $p) {break};$p=$next
    }
}
function ConvertTo-FilterTestMetadata([string]$Json,[switch]$AllowCancelled) {
    if ($Json.Length -gt 8192) {throw 'Native result too large'}
    $r=$Json|ConvertFrom-Json
    if (($r.status -cnotin @('configured','disabled','removed','needs-repair','policy-check-required','unavailable') -and !($AllowCancelled -and $r.status -ceq 'cancelled')) -or $r.desired -isnot [bool] -or $r.configured -isnot [bool] -or $r.managed -isnot [bool] -or ($r.configured -ne ($r.status -eq 'configured')) -or ($r.configured -and !$r.desired)) {throw 'Unconfirmed native result'}
    $stages=@('powershell-result','host-entry','elevation','worker-connect','worker-peer','worker-account','worker-result','worker-exit','none','synthetic-self-test','preflight','status-ledger','status-module','status-profiles','status-compiled','status-rule','status-policy','policy-inventory','status-read','read-ledger','capabilities','remove-rule','compile-policy','deploy-policy','enable-rule','commit-enabled','other','selftest-directory','selftest-rule-shape','selftest-policy-scope','selftest-schema','selftest-initial','selftest-enable','selftest-policy-permission','selftest-disable','selftest-failed-enable','selftest-recovery-disable','selftest-remove','selftest-foreign-ledger','selftest-failed-remove','selftest-concurrency','selftest-locked-ledger')
    if ($r.stage -cnotin $stages -or (($r.code -isnot [int] -and $r.code -isnot [long]) -or $r.code -lt [int]::MinValue -or $r.code -gt [int]::MaxValue)) {throw 'Unknown native diagnostic fields'}
    if ($r.status -ceq 'policy-check-required' -and (!$r.desired -or $r.configured -or !$r.managed -or $r.stage -cne 'policy-inventory' -or $r.code -ne -2147024891)) {throw 'Unbound policy permission state'}
    # Explicit projection: no raw stdout/stderr, paths, policy IDs, addresses or user data.
    return @{status=$r.status;desired=$r.desired;configured=$r.configured;managed=$r.managed;stage=$r.stage;code=[int]$r.code}
}
function Invoke-InstalledFilterCheck([string]$Exe,[string]$Option) {
    if ($Option -notin @('--network-filter-self-test','--network-filter-status')) {throw 'Read-only option required'}
    $p=[Diagnostics.Process]::new();$p.StartInfo.FileName=$Exe;$p.StartInfo.Arguments=$Option
    $p.StartInfo.UseShellExecute=$false;$p.StartInfo.CreateNoWindow=$true;$p.StartInfo.RedirectStandardOutput=$true;$p.StartInfo.RedirectStandardError=$true
    $null=$p.Start()
    try {
        $stdout=$p.StandardOutput.ReadToEndAsync();$stderr=$p.StandardError.ReadToEndAsync()
        if (!$p.WaitForExit(120000)) {try {$p.Kill()} catch {};throw 'Read-only candidate check timed out'}
        $text=$stdout.GetAwaiter().GetResult();$null=$stderr.GetAwaiter().GetResult()
        return @{exitCode=$p.ExitCode;metadata=(ConvertTo-FilterTestMetadata $text)}
    } finally {$p.Dispose()}
}
if ($SelfTest) {
    $good='{"status":"disabled","desired":false,"configured":false,"managed":false,"stage":"none","code":0,"secret":"synthetic-do-not-export"}'
    $safe=ConvertTo-FilterTestMetadata $good
    if (($safe|ConvertTo-Json -Compress).Contains('synthetic-do-not-export') -or $safe.Count -ne 6) {throw 'Projection privacy failure'}
    foreach ($bad in @($good.Replace('"disabled"','"configured"'),$good.Replace('"none"','"raw/private/path"'),$good.Replace('"managed":false','"managed":"false"'))) {
        $failed=$false;try {$null=ConvertTo-FilterTestMetadata $bad} catch {$failed=$true}
        if (!$failed) {throw 'Invalid native metadata accepted'}
    }
    Write-Host 'Native filter wrapper self-test: PASS. Synthetic projection/privacy checks only; no application or Windows policy operation.'
    exit 0
}
$directory=$null;$report=$null
try {
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess -or !$InstallRoot) {throw 'Explicit InstallRoot and Windows x64 required'}
    $root=[IO.Path]::GetFullPath($InstallRoot).TrimEnd('\');Assert-PlainFilterTestPath $root
    foreach ($name in @('owner.json','installation.json')) {
        $path=Join-Path $root $name;Assert-PlainFilterTestPath $path
        if ((Get-Item -LiteralPath $path).Length -gt 1MB) {throw 'Inventory size bound'}
        $s=[IO.File]::ReadAllText($path)|ConvertFrom-Json
        if ($s.kind -cne 'ewp-transcripts-managed-v1' -or [IO.Path]::GetFullPath($s.root).TrimEnd('\') -ine $root) {throw 'Managed installation identity mismatch'}
    }
    if ($s.version -cne '0.26.9' -or $s.active -cnotmatch '^versions[/\\][a-zA-Z0-9.\-]+$') {throw 'This check requires the installed0.26.9 candidate'}
    $exe=Join-Path $root ($s.active+'\control\EwP.Transcripts.exe');Assert-PlainFilterTestPath $exe
    if ([Diagnostics.FileVersionInfo]::GetVersionInfo($exe).FileVersion -cne '0.26.9.0') {throw 'Native candidate version mismatch'}
    $id=[Security.Principal.WindowsIdentity]::GetCurrent().User
    $parent=Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'EwPTranscriptsState';Assert-PlainFilterTestPath $parent
    if ([IO.DriveInfo]::new([IO.Path]::GetPathRoot($root)).DriveType -ne 'Fixed' -or [IO.DriveInfo]::new([IO.Path]::GetPathRoot($parent)).DriveType -ne 'Fixed') {throw 'Local fixed storage required'}
    $directory=Join-Path $parent ('NativeFilterChecks-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N'))
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($id);$acl.SetAccessRuleProtection($true,$false)
    foreach ($sid in @($id,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))}
    [IO.Directory]::CreateDirectory($directory,$acl)|Out-Null
    $actual=Get-Acl -LiteralPath $directory
    if (!$actual.AreAccessRulesProtected -or $actual.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $id.Value) {throw 'Private output ACL mismatch'}
    foreach ($rule in $actual.Access) {if ($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin @($id.Value,'S-1-5-18')) {throw 'Private output ACL grant mismatch'}}
    $report=@{schema='ewp-native-filter-check-v1';version='0.26.9';expected=$Expected;recordedUtc=[datetime]::UtcNow.ToString('o');result='INCOMPLETE';selfTest=$null;configuration=$null;lastGuiAction=$null;lastGuiActionReadError=$false;policyChanged=$false;newCapture=$false;nativeEnforcementProven=$false;wholeApplicationIsolation=$false;rawIncluded=$false}
    if ($Expected -eq 'initial') {
        Write-Host 'Running embedded synthetic controller self-test; no firewall/AppControl/UAC changes.'
        $report.selfTest=Invoke-InstalledFilterCheck $exe '--network-filter-self-test'
        if ($report.selfTest.exitCode -ne 0 -or $report.selfTest.metadata.stage -cne 'synthetic-self-test') {throw 'Embedded native self-test failed'}
    }
    $hasher=[Security.Cryptography.SHA256]::Create()
    try {$key=([BitConverter]::ToString($hasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($root.ToUpperInvariant()+'|'+$id.Value)))).Replace('-','')} finally {$hasher.Dispose()}
    $last=Join-Path $parent ('desktop\'+$key+'\native-filter-last.json')
    try {
        if (Test-Path -LiteralPath $last) {
            Assert-PlainFilterTestPath $last
            if ((Get-Item -LiteralPath $last).Length -gt 8192) {throw 'Diagnostic size bound'}
            $history=[IO.File]::ReadAllText($last)|ConvertFrom-Json
            if ($history.schema -cne 'ewp-native-filter-action-v1' -or $history.application_version -cne '0.26.9' -or $history.action -cnotin @('enable','disable','verify')) {throw 'Unconfirmed last-action metadata'}
            $stamp=[DateTimeOffset]::MinValue
            if (![DateTimeOffset]::TryParse([string]$history.recorded_utc,[ref]$stamp)) {throw 'Invalid last-action time'}
            $report.lastGuiAction=@{action=$history.action;recordedUtc=$stamp.ToUniversalTime().ToString('o');metadata=(ConvertTo-FilterTestMetadata ($history.result|ConvertTo-Json -Compress) -AllowCancelled)}
        }
    } catch {$report.lastGuiActionReadError=$true}
    $report.configuration=Invoke-InstalledFilterCheck $exe '--network-filter-status'
    $wanted=$(if ($Expected -eq 'enabled') {'configured'} else {'disabled'})
    $report.result=$(if ($report.configuration.exitCode -eq 0 -and $report.configuration.metadata.status -ceq $wanted) {'PASS_CONFIGURATION_ONLY'} elseif ($Expected -eq 'enabled' -and $report.configuration.exitCode -eq 2 -and $report.configuration.metadata.status -ceq 'policy-check-required') {'PASS_LOCAL_GUARDS_POLICY_UNVERIFIED'} else {'UNCONFIRMED_CONFIGURATION'})
} catch {
    if (!$directory -or !$report -or !(Test-Path -LiteralPath $directory)) {Write-Host 'Candidate check stopped at preflight. Confirm installed version and use ordinary same-account PowerShell.';exit 2}
    $report.result='FAILED';$report.failureType=$_.Exception.GetType().FullName;$report.failureCode=[int]$_.Exception.HResult
} finally {
    if ($directory -and $report) {
        $json=Join-Path $directory 'filter-check.json';[IO.File]::WriteAllText($json,($report|ConvertTo-Json -Depth 8),[Text.UTF8Encoding]::new($false))
        $zip=Join-Path $directory ('EwP-native-filter-'+$Expected+'-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'.zip')
        Compress-Archive -LiteralPath $json -DestinationPath $zip
        Write-Host ('Result: '+$report.result+'; settings checks only, no network isolation verdict.')
        Write-Host ('Send ONLY metadata ZIP: '+$zip)
    }
}
if ($report.result -cnotin @('PASS_CONFIGURATION_ONLY','PASS_LOCAL_GUARDS_POLICY_UNVERIFIED')) {exit 2}
