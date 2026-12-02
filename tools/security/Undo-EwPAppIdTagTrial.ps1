#requires -Version 5.1
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$RunDirectory)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
try {
    . (Join-Path $PSScriptRoot 'F11.TagTrial.Common.ps1');$source=Import-TagTrialKit $PSScriptRoot
    if ($source.ContainsKey('F11.MainFilter.Common.ps1')) {. ([scriptblock]::Create($source['F11.MainFilter.Common.ps1']))}
    $result=Remove-OwnedTagPolicy $RunDirectory
    Write-Host ('Own trial cleanup confirmed: '+$result.confirmed)
    Write-Host ('Send ONLY this metadata ZIP: '+(Export-TagTrialMetadata $RunDirectory))
    if (!$result.confirmed) {exit 2}
} catch {Write-Host ('Own trial cleanup NOT confirmed; '+$_.Exception.GetType().FullName+' / '+[int]$_.Exception.HResult);exit 2}
