[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$InstallRoot)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false)
$OutputEncoding=[Console]::OutputEncoding
$ewpVersion='0.28.0'
$ewpStamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$ewpTemporary=Join-Path ([IO.Path]::GetTempPath()) ('EwP-feature-cli-'+[Guid]::NewGuid().ToString('N'))
$ewpReport=[ordered]@{version=$ewpVersion;result='FAIL';stage='cli-version';checks=@();error_type='';error_code=''}
New-Item -ItemType Directory -Path $ewpTemporary|Out-Null
function Invoke-EwPCli([string[]]$EwpArguments){
    $ewpLines=& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $ewpLauncher @EwpArguments 2>(Join-Path $ewpTemporary 'stderr-local.txt')
    if($LASTEXITCODE -ne 0){throw 'CLI_COMMAND_FAILED: close EwP and verify the installed version.'}
    return ($ewpLines -join "`n")
}
function Write-EwPWav([string]$EwpPath){
    $ewpWriter=[IO.BinaryWriter]::new([IO.File]::Create($EwpPath))
    try{
        $ewpWriter.Write([Text.Encoding]::ASCII.GetBytes('RIFF'));$ewpWriter.Write([int]16036)
        $ewpWriter.Write([Text.Encoding]::ASCII.GetBytes('WAVEfmt '));$ewpWriter.Write([int]16)
        $ewpWriter.Write([int16]1);$ewpWriter.Write([int16]1);$ewpWriter.Write([int]16000)
        $ewpWriter.Write([int]32000);$ewpWriter.Write([int16]2);$ewpWriter.Write([int16]16)
        $ewpWriter.Write([Text.Encoding]::ASCII.GetBytes('data'));$ewpWriter.Write([int]16000)
        for($ewpSample=0;$ewpSample -lt 8000;$ewpSample++){$ewpWriter.Write([int16](2000*[Math]::Sin(2*[Math]::PI*440*$ewpSample/16000)))}
    }finally{$ewpWriter.Dispose()}
}
try{
    $ewpLauncher=Join-Path ([IO.Path]::GetFullPath($InstallRoot)) 'transcriber.ps1'
    if(-not(Test-Path -LiteralPath $ewpLauncher -PathType Leaf)){throw 'INSTALLED_CLI_MISSING'}
    $ewpActual=(Invoke-EwPCli -EwpArguments @('--version')).Trim()
    if($ewpActual -ne $ewpVersion){throw 'WRONG_CANDIDATE_VERSION'}
    $ewpReport.checks+=@{name='installed_cli_version';result='PASS'}
    # ASCII source also runs correctly under Windows PowerShell 5.1 without a BOM.
    $ewpMedia=Join-Path $ewpTemporary ('media za'+[char]0x017c+[char]0x00f3+[char]0x0142+[char]0x0107+' with spaces')
    New-Item -ItemType Directory -Path $ewpMedia|Out-Null
    Write-EwPWav (Join-Path $ewpMedia 'episode_one.data')
    Write-EwPWav (Join-Path $ewpMedia 'episode_two')
    [IO.File]::WriteAllText((Join-Path $ewpMedia 'notes.txt'),'Synthetic non-media note.')
    $ewpNested=Join-Path $ewpMedia 'nested';New-Item -ItemType Directory -Path $ewpNested|Out-Null
    Write-EwPWav (Join-Path $ewpNested 'episode_three.wav')
    $ewpBefore=(Get-FileHash -LiteralPath (Join-Path $ewpMedia 'episode_one.data')).Hash
    $ewpReport.stage='flat-inspection'
    $ewpFlat=(Invoke-EwPCli -EwpArguments @('inspect',$ewpMedia,'--json-output'))|ConvertFrom-Json
    if(@($ewpFlat.episodes).Count -ne 2 -or @($ewpFlat.discovery.files).Count -ne 2){throw 'DIRECTORY_CONTENT_DISCOVERY_FAILED'}
    if(@($ewpFlat.discovery.skipped|Where-Object {$_.reason -eq 'non-media'}).Count -ne 1){throw 'NON_MEDIA_SKIP_FAILED'}
    if(-not(@($ewpFlat.discovery.files|Where-Object {$_.path -eq (Join-Path $ewpMedia 'episode_one.data')}).Count -eq 1)){throw 'UNICODE_PATH_FAILED'}
    $ewpReport.checks+=@{name='content_discovery_unicode_pure_json_nonrecursive';result='PASS'}
    $ewpReport.stage='recursive-inspection'
    $ewpRecursive=(Invoke-EwPCli -EwpArguments @('inspect',$ewpMedia,'--recursive','--json-output'))|ConvertFrom-Json
    if(@($ewpRecursive.episodes).Count -ne 3){throw 'RECURSION_FAILED'}
    if((Get-FileHash -LiteralPath (Join-Path $ewpMedia 'episode_one.data')).Hash -ne $ewpBefore){throw 'SYNTHETIC_SOURCE_CHANGED'}
    $ewpReport.checks+=@{name='explicit_recursion_source_preservation';result='PASS'}
    $ewpReport.result='PASS'
    $ewpReport.stage='complete'
}catch{
    $ewpReport.error_type=$_.Exception.GetType().Name
    $ewpSafeCode=$_.Exception.Message.Split(':')[0]
    $ewpReport.error_code=if($ewpSafeCode -match '^[A-Z_]{1,80}$'){$ewpSafeCode}else{'CHECK_FAILED'}
    Write-Host 'CLI checks failed. Close EwP and confirm that 0.28.0 is installed; send the metadata ZIP.'
}finally{
    $ewpDestination=Join-Path ([Environment]::GetFolderPath('Desktop')) ('EwP-feature-results-'+$ewpVersion+'-'+$ewpStamp)
    New-Item -ItemType Directory -Path $ewpDestination|Out-Null
    [IO.File]::WriteAllText((Join-Path $ewpDestination 'results.json'),($ewpReport|ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))
    Compress-Archive -LiteralPath (Join-Path $ewpDestination 'results.json') -DestinationPath ($ewpDestination+'.zip')
    Remove-Item -LiteralPath $ewpTemporary -Recurse -Force
    Write-Host ('Result: '+$ewpReport.result)
    Write-Host ('Metadata ZIP: '+$ewpDestination+'.zip')
}
if($ewpReport.result -ne 'PASS'){exit 1}
