# Read-only installation/network inspection; the optional synthetic credential test
# creates its own random entry and deletes it. Never retrieves the real OpenRouter key.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$InstallRoot,
    [string]$ReportDirectory = [Environment]::GetFolderPath('Desktop'),
    [ValidateRange(0,1800)][int]$ObserveSeconds = 0,
    [switch]$TestCredentialStore
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = (Resolve-Path -LiteralPath $InstallRoot).Path.TrimEnd('\')
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$output = Join-Path $ReportDirectory ('EwP-privacy-check-' + $stamp + '.json')
$checks = [Collections.Generic.List[object]]::new()
# Report fixed labels and access classes, not user names, full paths, SIDs or command lines.
$locations = @(@('work-state','work-state'), @('outputs','outputs'),
    @('user-runtime-locks',(Join-Path $env:LOCALAPPDATA 'EwPTranscriptsState\locks')),
    @('protected-install-state',(Join-Path $env:LOCALAPPDATA 'ewp-transcripts\installations')))
foreach ($item in $locations) {
    $path = if ([IO.Path]::IsPathRooted($item[1])) {$item[1]} else {Join-Path $root $item[1]}
    if (-not (Test-Path -LiteralPath $path)) {
        $checks.Add(@{name=$item[0];exists=$false}); continue
    }
    $acl = Get-Acl -LiteralPath $path
    $broad = @($acl.Access | Where-Object {
        $sid = $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
        $sid -in @('S-1-1-0','S-1-5-11','S-1-5-32-545') -and $_.AccessControlType -eq 'Allow'
    } | ForEach-Object { @{rights=$_.FileSystemRights.ToString();inherited=$_.IsInherited} })
    $checks.Add(@{name=$item[0];exists=$true;broadAccountGrants=$broad;inheritanceProtected=$acl.AreAccessRulesProtected})
}
$connections = [Collections.Generic.List[object]]::new()
$ownedBirth = @{}
$processEvidence = @{}
$tcpQueryIssues = 0
$tcpNoMatches = 0
$tcpErrors = 0
$tcpQueries = 0
$sampleRounds = 0
$clock = [Diagnostics.Stopwatch]::StartNew()
while ($ObserveSeconds -gt 0 -and $clock.Elapsed.TotalSeconds -lt $ObserveSeconds) {
    $sampleRounds++
    # Follow owned descendants too: the Evergreen WebView executable lives outside InstallRoot.
    # Retrieve only attribution metadata, never command lines or environment/credential contents.
    $all = @(Get-CimInstance Win32_Process -Property ProcessId,ParentProcessId,ExecutablePath,Name,CreationDate)
    $selected = @{}
    foreach ($process in $all) {
        $identity = [string]$process.CreationDate
        if (($process.ExecutablePath -and $process.ExecutablePath.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)) -or
            ($ownedBirth.ContainsKey([int]$process.ProcessId) -and $ownedBirth[[int]$process.ProcessId] -eq $identity)) {
            $selected[[int]$process.ProcessId] = $process
        }
    }
    do {
        $changed = $false
        foreach ($process in $all) {
            if ($selected.ContainsKey([int]$process.ProcessId)) { continue }
            $parent = $selected[[int]$process.ParentProcessId]
            if ($null -ne $parent -and $process.CreationDate -ge $parent.CreationDate) {
                $selected[[int]$process.ProcessId] = $process; $changed = $true
            }
        }
    } while ($changed)
    foreach ($process in $selected.Values) {
        $ownedBirth[[int]$process.ProcessId] = [string]$process.CreationDate
        $identityKey=[string]$process.ProcessId+'|'+[string]$process.CreationDate
        if (!$processEvidence.ContainsKey($identityKey)) {
            $birth=if($process.CreationDate){$process.CreationDate.ToUniversalTime().ToString('o')}else{$null}
            $processEvidence[$identityKey]=@{pid=$process.ProcessId;process=$process.Name;createdUtc=$birth;
                parentPid=if($selected.ContainsKey([int]$process.ParentProcessId)){$process.ParentProcessId}else{$null};
                insideInstallRoot=[bool]($process.ExecutablePath -and $process.ExecutablePath.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase))}
        }
        $tcpIssues = @()
        $tcpQueries++
        $sample = @(Get-NetTCPConnection -OwningProcess $process.ProcessId -ErrorAction SilentlyContinue -ErrorVariable tcpIssues)
        $tcpQueryIssues += @($tcpIssues).Count
        foreach ($issue in $tcpIssues) {
            if ($issue.CategoryInfo.Category -eq [System.Management.Automation.ErrorCategory]::ObjectNotFound) {$tcpNoMatches++}
            else {$tcpErrors++}
        }
        foreach ($connection in $sample) {
            if ($connection.State -in @('Listen','Bound')) {continue}
            $connections.Add(@{time=(Get-Date).ToUniversalTime().ToString('o');pid=$process.ProcessId;
                socketOwnerPid=$connection.OwningProcess;ownerMatchesQuery=($connection.OwningProcess -eq $process.ProcessId);
                process=$process.Name;remoteAddress=$connection.RemoteAddress;remotePort=$connection.RemotePort;
                state=$connection.State.ToString()})
        }
    }
    Start-Sleep -Milliseconds 250
}
$clock.Stop()
$credential = @{requested=[bool]$TestCredentialStore;tested=$false}
if ($TestCredentialStore) {
    # Uses the active managed app interpreter. Resolving owner metadata is local only.
    $state = Get-Content -LiteralPath (Join-Path $root 'installation.json') -Raw | ConvertFrom-Json
    if ($state.root -ne $root -or $state.active -notmatch '^versions[\\/][a-zA-Z0-9.\-]+$') {throw 'Invalid installation identity.'}
    $release = Join-Path $root $state.active
    if ((Get-Item -LiteralPath $release).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked active release is not allowed.'}
    $python = Join-Path $release 'app\.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python)) {throw 'Active app interpreter not found; inspect the candidate layout.'}
    $program = @'
import json, uuid
from ewp_transcripts.credentials import _secure_backend
store = _secure_backend(); service = 'ewp-security-probe-' + uuid.uuid4().hex
try:
    store.set_password(service, 'synthetic', 'not-an-api-key')
    print(json.dumps({'tested': True, 'synthetic_roundtrip': store.get_password(service, 'synthetic') == 'not-an-api-key'}))
finally:
    store.delete_password(service, 'synthetic')
'@
    $raw = & $python -I -c $program
    if ($LASTEXITCODE -ne 0) {throw 'Synthetic credential-store test failed; real provider entry was not queried.'}
    $credential = $raw | ConvertFrom-Json
}
$report = @{schema='ewp-private-workstation-check-v1';createdAt=(Get-Date).ToUniversalTime().ToString('o');
    checks=$checks.ToArray();credentialStore=$credential;observedSeconds=$ObserveSeconds;
    processesSeen=$ownedBirth.Count;tcpQueriesWithNoMatchOrError=$tcpQueryIssues;
    processes=@($processEvidence.Values);sampleRounds=$sampleRounds;tcpQueries=$tcpQueries;
    tcpQueriesWithoutConnections=$tcpNoMatches;tcpQueryErrors=$tcpErrors;
    elapsedObservationSeconds=[Math]::Round($clock.Elapsed.TotalSeconds,2);
    connections=$connections.ToArray();limitations=@('TCP sampling can miss short connections and UDP.',
    'No packet payloads, real keys, file contents, SIDs, user names or command lines collected.',
    'No firewall, ACL, real provider credential or installer configuration changed.',
    'Zero observed connections is not proof of zero egress or safety of third-party code.')}
New-Item -ItemType Directory -Path $ReportDirectory -Force | Out-Null
$report | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $output -Encoding UTF8
Write-Host ('Private report saved: ' + $output)
