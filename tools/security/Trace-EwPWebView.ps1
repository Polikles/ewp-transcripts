# Diagnostic-only child environment; no registry, firewall, TLS trust or application changes.
# Raw Default NetLog can still contain private URLs/custom headers. NEVER add it to the ZIP.
#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$InstallRoot,
    [ValidateRange(60,300)][int]$ObserveSeconds = 120
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ([Environment]::OSVersion.Platform -ne 'Win32NT') {throw 'This diagnostic requires Windows.'}
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
$principal=[Security.Principal.WindowsPrincipal]::new($identity)
if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'Use an ordinary, non-administrator PowerShell window; elevated hosts can ignore diagnostic flags.'}
if ($env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS) {throw 'Existing WebView2 diagnostic arguments detected. Do not mix captures.'}
$kit=Split-Path -Parent $PSCommandPath
foreach ($line in Get-Content -LiteralPath (Join-Path $kit 'SHA256SUMS.txt')) {
    if ($line -notmatch '^([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)$') {throw 'Invalid kit manifest.'}
    $expected=$Matches[1];$member=Join-Path $kit $Matches[2]
    if ((Get-Item -LiteralPath $member).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked diagnostic file refused.'}
    if ((Get-FileHash -LiteralPath $member -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {throw 'Kit checksum mismatch; extract the complete ZIP again.'}
}
$root=(Resolve-Path -LiteralPath $InstallRoot).Path.TrimEnd('\')
$state=Get-Content -LiteralPath (Join-Path $root 'installation.json') -Raw | ConvertFrom-Json
$owner=Get-Content -LiteralPath (Join-Path $root 'owner.json') -Raw | ConvertFrom-Json
foreach ($record in @($state,$owner)) {
    if ($record.kind -ne 'ewp-transcripts-managed-v1' -or [IO.Path]::GetFullPath($record.root).TrimEnd('\') -ne $root) {throw 'Invalid managed installation identity.'}
}
if ($state.active -notmatch '^versions[\\/][a-zA-Z0-9.\-]+$' -or ($state.active -split '[\\/]')[-1] -in @('.','..')) {throw 'Invalid active release.'}
if ($state.version -notmatch '^\d+\.\d+\.\d+$') {throw 'Invalid application version.'}
$release=Join-Path $root $state.active
$python=Join-Path $release 'app\.venv\Scripts\python.exe'
$executable=Join-Path $root 'EwP.Transcripts.exe'
# Validate every component of executable/interpreter paths before running installed code.
foreach ($target in @($executable,$python)) {
    $component=$target
    while ($component -and $component.Length -ge $root.Length) {
        if ((Get-Item -LiteralPath $component).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked installation component refused.'}
        $component=[IO.Path]::GetDirectoryName($component)
    }
}
$activeApps=@(Get-CimInstance Win32_Process -Property Name | Where-Object {$_.Name -ieq 'EwP.Transcripts.exe'})
if ($activeApps.Count -gt 0 -or @(Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue).Count -gt 0) {throw 'Close EwP normally before this startup capture. No existing process will be stopped.'}
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$directory=Join-Path $env:LOCALAPPDATA ('EwPTranscriptsState\F11-diagnostics\'+$stamp+'-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $directory -ErrorAction Stop | Out-Null
$acl=[Security.AccessControl.DirectorySecurity]::new()
$acl.SetOwner($identity.User);$acl.SetAccessRuleProtection($true,$false)
foreach ($sid in @($identity.User,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,[Security.AccessControl.FileSystemRights]::FullControl,[Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit',[Security.AccessControl.PropagationFlags]::None,[Security.AccessControl.AccessControlType]::Allow))
}
Set-Acl -LiteralPath $directory -AclObject $acl
$verified=Get-Acl -LiteralPath $directory
if (!$verified.AreAccessRulesProtected) {throw 'Cannot protect the private trace directory.'}
foreach ($rule in $verified.Access) {
    if ($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin @($identity.User.Value,'S-1-5-18')) {throw 'Unexpected trace directory grant.'}
}
$raw=Join-Path $directory 'PRIVATE-raw-netlog.json'
$summary=Join-Path $directory 'F11-summary.json'
$runFile=Join-Path $directory 'F11-session.json'
$run=@{schema='ewp-f11-session-v1';kitVersion=1;status='STARTING';applicationVersion=[string]$state.version;
    createdUtc=(Get-Date).ToUniversalTime().ToString('o');requestedSeconds=$ObserveSeconds;
    diagnosticCaptureModeRequested='Default';rawFileIncludedInZip=$false;changesSystemPolicies=$false;
    capturesBodyOrTlsKeysForExport=$false;phase='startup-idle-normal-close';cloudOrTranscriptionRequestedByScript=$false}
$phase='launch'
$traceProcess=$null;$sampler=$null
Write-Host 'Keep EwP idle: no files, transcription, keys, cloud operations or external links during this capture.'
Write-Host ('Private raw log stays HERE and must not be sent: '+$raw)
try {
    $start=[Diagnostics.ProcessStartInfo]::new()
    $start.FileName=$executable;$start.WorkingDirectory=$root;$start.UseShellExecute=$false
    $start.Arguments='--root "'+$root+'"'
    $start.EnvironmentVariables['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS']='--log-net-log="'+$raw+'" --net-log-capture-mode=Default --net-log-max-size-mb=16 --net-log-duration='+($ObserveSeconds+90)
    $traceProcess=[Diagnostics.Process]::Start($start)
    $run.launchPid=$traceProcess.Id
    $socketDirectory=Join-Path $directory 'socket-metadata'
    $sampleStart=[Diagnostics.ProcessStartInfo]::new()
    $sampleStart.FileName=Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
    $sampleStart.UseShellExecute=$false;$sampleStart.CreateNoWindow=$true
    $sampleStart.RedirectStandardOutput=$true;$sampleStart.RedirectStandardError=$true
    $sampleStart.Arguments='-NoProfile -ExecutionPolicy Bypass -File "'+(Join-Path $kit 'Measure-EwPPrivacy.ps1')+'" -InstallRoot "'+$root+'" -ReportDirectory "'+$socketDirectory+'" -ObserveSeconds '+$ObserveSeconds
    $sampler=[Diagnostics.Process]::Start($sampleStart)
    $sampleOutput=$sampler.StandardOutput.ReadToEndAsync();$sampleError=$sampler.StandardError.ReadToEndAsync()
    $phase='observe'
    $clock=[Diagnostics.Stopwatch]::StartNew()
    while (!$sampler.HasExited -and $clock.Elapsed.TotalSeconds -lt ($ObserveSeconds+45)) {
        Write-Progress -Activity 'EwP F11: startup and idle observation' -Status ([string][int]$clock.Elapsed.TotalSeconds+' s') -PercentComplete ([Math]::Min(99,100*$clock.Elapsed.TotalSeconds/$ObserveSeconds))
        Start-Sleep -Milliseconds 500
    }
    Write-Progress -Activity 'EwP F11: startup and idle observation' -Completed
    if (!$sampler.HasExited -or $sampler.ExitCode -ne 0) {throw 'Socket sampler did not complete.'}
    $phase='normal-close';$run.closeRequestedUtc=(Get-Date).ToUniversalTime().ToString('o')
    if (!$traceProcess.HasExited) {
        Write-Host 'Requesting ordinary save-and-close; no forced termination.'
        if (!$traceProcess.CloseMainWindow() -or !$traceProcess.WaitForExit(60000)) {throw 'EwP did not close normally. Close it yourself; no process was forced to stop.'}
    }
    $run.applicationExitCode=$traceProcess.ExitCode
    if ($traceProcess.ExitCode -ne 0) {throw 'Native host exited with an error.'}
    $phase='netlog-flush'
    $flush=[Diagnostics.Stopwatch]::StartNew();$flushed=$false
    while ($flush.Elapsed.TotalSeconds -lt 12) {
        try {
            $handle=[IO.File]::Open($raw,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::None)
            $handle.Dispose();$flushed=$true;break
        } catch [IO.IOException] {Start-Sleep -Milliseconds 250}
    }
    if (!$flushed) {throw 'NetLog is missing or still being written; no raw data exported.'}
    $phase='native-attribution'
    $hash=[Security.Cryptography.SHA256]::Create()
    try {$key=([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($root.ToUpperInvariant()+'|'+$identity.User.Value)))).Replace('-','')} finally {$hash.Dispose()}
    $nativePath=Join-Path $env:LOCALAPPDATA ('EwPTranscriptsState\desktop\'+$key+'\native-privacy.json')
    if ((Get-Item -LiteralPath $nativePath).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked native status refused.'}
    $native=Get-Content -LiteralPath $nativePath -Raw | ConvertFrom-Json
    if ($native.host_process_id -ne $traceProcess.Id -or $native.browser_process_id -le 0) {throw 'Cannot attribute capture to the launched native instance.'}
    $run.nativeHostPid=[int]$native.host_process_id;$run.browserPid=[int]$native.browser_process_id
    if ($native.runtime_version -match '^\d+(\.\d+){1,4}$') {$run.webviewRuntimeVersion=$native.runtime_version}
    $phase='summarize'
    # -I -S: stdlib only, no installed package/site hooks/model imports or provider calls.
    & $python -I -S (Join-Path $kit 'summarize_webview_netlog.py') --input $raw --output $summary
    if ($LASTEXITCODE -ne 0) {throw 'NetLog missing, incomplete or unsupported; raw file stays local.'}
    $socketFiles=@(Get-ChildItem -LiteralPath $socketDirectory -Filter 'EwP-privacy-check-*.json' -File)
    if ($socketFiles.Count -ne 1) {throw 'Expected one socket metadata report.'}
    $run.status='COLLECTED - interpretation pending';$run.finishedUtc=(Get-Date).ToUniversalTime().ToString('o')
    $run | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $runFile -Encoding UTF8
    $archive=Join-Path $directory ('EwP-F11-metadata-'+$stamp+'.zip')
    # Explicit allowlist ONLY: never recurse over the directory containing the private raw log.
    Compress-Archive -LiteralPath @($summary,$runFile,$socketFiles[0].FullName) -DestinationPath $archive
    Write-Host ('Send ONLY this metadata ZIP: '+$archive)
    Write-Host 'Keep PRIVATE-raw-netlog.json locally; it can contain private URLs or custom headers. Do not upload it.'
} catch {
    $run.status='FAILED';$run.failedPhase=$phase
    $run | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $runFile -Encoding UTF8
    Write-Host ('F11 diagnostic failed at fixed stage: '+$phase+'. No raw log was packaged.')
    Write-Host 'Close EwP normally if it remains open. Do not send the raw log; report the stage shown above.'
    exit 2
} finally {
    # Dispose handles only. Never kill the application or another user's work on failure.
    if ($null -ne $sampler) {$sampler.Dispose()}
    if ($null -ne $traceProcess) {$traceProcess.Dispose()}
}
