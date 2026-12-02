# Shared diagnostic primitives; no application installation/workspace access.
Set-StrictMode -Version Latest
function Assert-ProbePlainPath([string]$Path) {
    $component=[IO.Path]::GetFullPath($Path)
    while ($component) {
        if ((Get-Item -LiteralPath $component -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked probe component'}
        $next=[IO.Path]::GetDirectoryName($component)
        if (!$next -or $next -eq $component) {break};$component=$next
    }
}
function Import-ProbeKit([string]$Kit) {
    $seen=@{};$source=@{}
    if ([Environment]::OSVersion.Platform -eq 'Win32NT' -and [IO.DriveInfo]::new([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Kit))).DriveType -ne [IO.DriveType]::Fixed) {throw 'Use a local fixed-disk kit directory'}
    Assert-ProbePlainPath (Join-Path $Kit 'SHA256SUMS.txt')
    foreach ($line in Get-Content -LiteralPath (Join-Path $Kit 'SHA256SUMS.txt')) {
        if ($line -notmatch '^([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)$') {throw 'Invalid kit manifest'}
        $expected=$Matches[1];$name=$Matches[2];$path=Join-Path $Kit $name
        if ($seen.ContainsKey($name)) {throw 'Duplicate manifest member'};$seen[$name]=$true
        Assert-ProbePlainPath $path
        if ((Get-Item -LiteralPath $path).Length -gt 32MB) {throw 'Oversized kit member'}
        $bytes=[IO.File]::ReadAllBytes($path);$hash=[Security.Cryptography.SHA256]::Create()
        try {$actual=([BitConverter]::ToString($hash.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()} finally {$hash.Dispose()}
        if ($actual -ne $expected) {throw 'Probe checksum mismatch'}
        if ($name.EndsWith('.cs') -or $name.EndsWith('.ps1')) {$source[$name]=[Text.Encoding]::UTF8.GetString($bytes)}
    }
    foreach ($name in @('Invoke-EwPHardeningProbe.ps1','Trace-EwPProbeWorker.ps1','Show-EwPProbeWindow.ps1','F11.Probe.Common.ps1','EwP.WebViewProbe.cs','EwP.ProbePage.cs','EwP.NativeEtw.cs','EwP.NativeEtw.Tests.cs','native_http_metadata.ps1','Microsoft.Web.WebView2.Core.dll','Microsoft.Web.WebView2.Wpf.dll','WebView2Loader.dll')) {
        if (!$seen.ContainsKey($name)) {throw 'Incomplete probe kit'}
    }
    return $source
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
        # A true null backup path, including Windows PowerShell5.1 string binding.
        if (Test-Path -LiteralPath $Path) {[IO.File]::Replace($temp,$Path,[System.Management.Automation.Language.NullString]::Value)} else {[IO.File]::Move($temp,$Path)}
    } finally {
        if ([IO.File]::Exists($temp)) {[IO.File]::Delete($temp)}
    }
}
function Read-ProbeJson([string]$Path) {
    if (!(Test-Path -LiteralPath $Path)) {return $null}
    Assert-ProbePlainPath $Path
    if ((Get-Item -LiteralPath $Path).Length -gt 1MB) {throw 'Probe metadata size limit'}
    try {return [IO.File]::ReadAllText($Path) | ConvertFrom-Json} catch {return $null}
}
function Get-ProbeCases {return @('A1','B1','B2','A2')}
function Get-ProbePrivateMode([string]$Case) {return $Case -in @('B1','B2')}
function Export-ProbeSuccess([string]$Directory,$Summary) {
    $export=Join-Path $Directory 'metadata-export';New-Item -ItemType Directory -Path $export -ErrorAction Stop | Out-Null
    Write-ProbeJson (Join-Path $export 'summary.json') $Summary
    $members=@((Join-Path $export 'summary.json'))
    foreach ($case in Get-ProbeCases) {
        foreach ($kind in @('probe','trace')) {
            $path=Join-Path (Join-Path $Directory $case) ($kind+'.json');Assert-ProbePlainPath $path
            $destination=Join-Path $export ($case+'-'+$kind+'.json');Copy-Item -LiteralPath $path -Destination $destination;$members+=$destination
        }
    }
    $zip=Join-Path $Directory ('EwP-F11-hardening-metadata-'+(Get-Date -Format 'yyyyMMdd-HHmmss')+'.zip')
    Compress-Archive -LiteralPath $members -DestinationPath $zip
    return $zip
}
function Export-ProbeFailure([string]$Directory) {
    $export=Join-Path $Directory ('failure-export-'+[guid]::NewGuid().ToString('N'));New-Item -ItemType Directory -Path $export | Out-Null
    $files=@()
    foreach ($name in @('launcher-failure.json','worker-failure.json')) {
        $path=Join-Path $Directory $name
        if (Test-Path -LiteralPath $path) {Assert-ProbePlainPath $path;$destination=Join-Path $export $name;Copy-Item -LiteralPath $path -Destination $destination;$files+=$destination}
    }
    foreach ($case in Get-ProbeCases) {
        foreach ($name in @('window-failure.json','probe.json','trace.json')) {
            $path=Join-Path (Join-Path $Directory $case) $name
            if (Test-Path -LiteralPath $path) {Assert-ProbePlainPath $path;$destination=Join-Path $export ($case+'-'+$name);Copy-Item -LiteralPath $path -Destination $destination;$files+=$destination}
        }
    }
    $zip=Join-Path $Directory ('EwP-F11-hardening-failure-'+(Get-Date -Format 'yyyyMMdd-HHmmss')+'.zip')
    Compress-Archive -LiteralPath $files -DestinationPath $zip
    return $zip
}
function Get-ProbeResult($Cases) {
    if (@($Cases).Count -ne 4 -or @($Cases | Where-Object {$_.trace.status -ne 'COLLECTED' -or !$_.probe.pageReady -or !$_.probe.storageWorks -or $_.trace.startupGapSeconds -gt 3}).Count -gt 0) {return 'INCONCLUSIVE - coverage or synthetic-page check'}
    if (@($Cases | ForEach-Object {$_.probe.runtimeVersion} | Select-Object -Unique).Count -ne 1) {return 'INCONCLUSIVE - runtime changed'}
    if (@($Cases | Where-Object {$_.probe.requestedPrivate -ne $_.probe.effectivePrivate}).Count -gt 0) {return 'INCONCLUSIVE - requested mode not effective'}
    if (@($Cases | Where-Object {$_.probe.effectivePrivate -and $_.trace.identityRequestCount -gt 0}).Count -gt 0) {return 'INPRIVATE_STILL_MAKES_IDENTITY_REQUESTS'}
    if (@($Cases | Where-Object {!$_.probe.effectivePrivate -and $_.trace.identityRequestCount -gt 0}).Count -ne 2) {return 'INCONCLUSIVE - both regular controls must reproduce'}
    return 'OBSERVED_REDUCTION_CANDIDATE - not production qualification or zero-egress proof'
}
function Start-ProbeWatchdog([string]$SessionName,[int]$Seconds) {
    if ($SessionName -notmatch '^EwP-F11-Native-[0-9a-f]{32}$' -or $Seconds -lt 30 -or $Seconds -gt 180) {throw 'Invalid watchdog scope'}
    $name='Local\'+$SessionName+'-watchdog';$cancel=[Threading.EventWaitHandle]::new($false,[Threading.EventResetMode]::ManualReset,$name)
    $code=@'
$event=[Threading.EventWaitHandle]::OpenExisting('EVENTNAME')
try {if (!$event.WaitOne(DURATION)) {& ([IO.Path]::Combine([Environment]::GetFolderPath('System'),'logman.exe')) stop 'SESSIONNAME' -ets | Out-Null}} finally {$event.Dispose()}
'@
    $code=$code.Replace('EVENTNAME',$name).Replace('DURATION',[string]($Seconds*1000)).Replace('SESSIONNAME',$SessionName)
    $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell\v1.0\powershell.exe'
    $start.UseShellExecute=$false;$start.CreateNoWindow=$true;$start.Arguments='-NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand '+[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($code))
    try {$process=[Diagnostics.Process]::Start($start);return @{cancel=$cancel;process=$process}} catch {$cancel.Dispose();throw}
}
