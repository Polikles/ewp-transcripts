#requires -Version 5.1
[CmdletBinding()]
param([ValidateSet('Start','BeforeRepair','AfterRepair','AfterUninstall')][string]$Stage='Start',[string]$InstallRoot,[string]$RunDirectory,[switch]$SelfTest)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
. (Join-Path $PSScriptRoot 'F11.Maintenance.Common.ps1')
$script:MaintShowChecks=!$SelfTest
$Stage=@{start='Start';beforerepair='BeforeRepair';afterrepair='AfterRepair';afteruninstall='AfterUninstall'}[$Stage.ToLowerInvariant()]
$session=$null;$directory=$null;$lease=$null;$entry=$null;$exitCode=2
try {
    $script:MaintLocation='reference';. (Import-MaintReference)
    if ($SelfTest) {. (Join-Path $PSScriptRoot 'Test-EwPFilterMaintenance.Tests.ps1');exit 0}
    $script:MaintLocation='account';Assert-MaintEnvironment $Stage
    $parent=Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'EwPTranscriptsState';Assert-MaintPlain $parent
    if (!(Test-Path -LiteralPath $parent -PathType Container)) {throw 'Existing user state folder required'}
    if ($Stage -ceq 'Start') {
        if (!$InstallRoot -or $RunDirectory) {throw 'Start needs InstallRoot only'}
        $directory=Join-Path $parent ('FilterMaintenance-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N'))
        New-MaintPrivateDirectory $directory
    } else {
        if (!$RunDirectory -or $InstallRoot) {throw 'Continuation needs RunDirectory only'}
        $directory=[IO.Path]::GetFullPath($RunDirectory).TrimEnd('\')
        if ([IO.Path]::GetDirectoryName($directory) -ine $parent -or [IO.Path]::GetFileName($directory) -cnotmatch '^FilterMaintenance-[0-9]{8}-[0-9]{6}-[0-9]{3}-[a-f0-9]{32}$') {throw 'Wrong private run directory'}
        Assert-MaintPrivate $directory
    }
    $script:MaintLocation='collector-lock'
    $lock=Join-Path $directory '.collector.lock'
    if (!(Test-Path -LiteralPath $lock)) {$stream=New-MaintPrivateStream $lock;$stream.Dispose()}
    Assert-MaintPrivate $lock;$lease=[IO.File]::Open($lock,'Open','ReadWrite','None')
    $script:MaintLocation='session'
    if ($Stage -cne 'Start') {
        $path=Join-Path $directory 'PRIVATE-session.json';Assert-MaintPrivate $path;$session=Read-MaintJson $path
        Assert-MaintSequence $session $Stage
    }
    $entry=@{stage=$Stage;recordedUtc=[DateTime]::UtcNow.ToString('o');result='FAILED_CHECKS';checks=@();counts=@{}}
    $script:MaintChecks=@();$script:MaintDataCounts=@{}
    if ($Stage -ceq 'Start') {
        $install=Invoke-MaintStep 'installation' {Get-MaintInstallation $InstallRoot}
        $filter=Invoke-MaintStep 'filter' {Get-MaintFilter}
        if ($install.ok -and $filter.ok) {
            $i=$install.value
            $session=@{schema='ewp-filter-maintenance-private-v1';sid=(Get-MaintSid);root=$i.root;ownerId=$i.ownerId;models=@($i.models);native=$i.native;beforeActive='';anchor=$filter.value;phase='Start';otherIds=@();data=@();history=@()}
            $entry.result='SESSION_READY';$exitCode=0
        }
    } else {
        $ok=Invoke-MaintPhase $session $Stage
        if ($ok) {$entry.result=@{BeforeRepair='PASS_BEFORE_REPAIR';AfterRepair='PASS_AFTER_REPAIR';AfterUninstall='PASS_AFTER_UNINSTALL'}[$Stage];$exitCode=0}
    }
    $entry.checks=@($script:MaintChecks);$entry.counts=$script:MaintDataCounts
} catch {
    $location=$(if ($script:MaintLocation -cin $script:MaintCheckNames) {$script:MaintLocation} else {'installation'})
    if ($entry) {$entry.result='FAILED_PREFLIGHT';$entry.checks=@($script:MaintChecks)+@(@{name=$location;passed=$false;error=(Get-MaintError $_.Exception)})}
    else {Write-Host ('Check stopped at '+$script:MaintLocation+'; safe error codes: '+((Get-MaintError $_.Exception).codes -join ','))}
    if ($SelfTest -and (Get-Variable -Name MaintAssertion -Scope Script -ErrorAction SilentlyContinue)) {Write-Host ('Self-test assertion checkpoint: '+[int]$script:MaintAssertion)}
} finally {
    try {
        if ($directory -and $entry) {
            $history=@();if ($session) {$history=@($session.history)}
            $history+=@($entry)
            if ($session) {$session.history=$history;Write-MaintJson (Join-Path $directory 'PRIVATE-session.json') $session}
            $zip=Write-MaintReport $directory $history
            Write-Host ('Result: '+$entry.result+'; configuration/preservation checks only, no network verdict.')
            foreach ($check in @($entry.checks|Where-Object {!$_.passed})) {Write-Host ('Failed check: '+$check.name+'; reason: '+$check.error.condition+'; safe codes: '+($check.error.codes -join ','))}
            Write-Host ('Run directory (keep private): '+$directory)
            Write-Host ('Send ONLY the latest metadata ZIP: '+$zip)
        }
    } catch {
        $exitCode=2;Write-Host ('Metadata/session save stopped; safe error codes: '+((Get-MaintError $_.Exception).codes -join ','))
        Write-Host 'Stop here; do not perform the next maintenance action.'
    } finally {if ($lease) {$lease.Dispose()}}
}
exit $exitCode
