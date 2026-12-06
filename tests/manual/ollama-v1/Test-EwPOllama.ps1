[CmdletBinding()]
param(
    [string]$InstallRoot,
    [string]$Model='qwen3:8b',
    [string]$Endpoint='http://127.0.0.1:11434',
    [switch]$SelfTest,
    [switch]$ExpectUnavailable,
    [switch]$CheckOnly,
    [switch]$CorrectionOnly
)
# ASCII source: Windows PowerShell 5.1 can read it without a BOM.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$OutputEncoding=[Console]::OutputEncoding
$ewpVersion='0.29.7'

function Test-EwPEndpoint([string]$Value){
    # This bounded tester accepts only three literal loopback roots. Avoid differing
    # Windows Framework/Core Uri overload/path normalization in this syntax guard.
    $ewpMatch=[regex]::Match($Value,'\Ahttp://(?:127\.0\.0\.1|localhost|\[::1\])(?::([1-9][0-9]{0,4}))?/?\z',[Text.RegularExpressions.RegexOptions]::IgnoreCase)
    if(-not $ewpMatch.Success){return $false}
    return (-not $ewpMatch.Groups[1].Success -or [int]$ewpMatch.Groups[1].Value -le 65535)
}
function Get-EwPField($Value,[string]$Name){
    if($null -eq $Value){return $null}
    $ewpProperty=$Value.PSObject.Properties[$Name]
    if($null -ne $ewpProperty){return $ewpProperty.Value}
    return $null
}
function Get-EwPFileHash([string]$Path){
    $ewpHasher=[Security.Cryptography.SHA256]::Create()
    $ewpFile=[IO.File]::OpenRead($Path)
    try{return [BitConverter]::ToString($ewpHasher.ComputeHash($ewpFile)).Replace('-','').ToLowerInvariant()}
    finally{$ewpFile.Dispose();$ewpHasher.Dispose()}
}
function Test-EwPConnectionRefused([Exception]$Failure){
    # Core wraps socket failures differently from Windows Framework. Do not treat
    # timeout, HTTP rejection, bad JSON or an arbitrary exception as an absent server.
    for($ewpDepth=0;$null -ne $Failure -and $ewpDepth -lt 8;$ewpDepth++){
        if($Failure -is [Net.WebException] -and $Failure.Status -in @([Net.WebExceptionStatus]::ConnectFailure,[Net.WebExceptionStatus]::NameResolutionFailure)){return $true}
        if($Failure -is [Net.Sockets.SocketException] -and $Failure.SocketErrorCode -in @([Net.Sockets.SocketError]::ConnectionRefused,[Net.Sockets.SocketError]::HostNotFound)){return $true}
        $Failure=$Failure.InnerException
    }
    return $false
}
function Invoke-EwPMetadata([string]$Path,$Body=$null){
    $ewpRequest=[Net.HttpWebRequest]::Create($Endpoint.TrimEnd('/')+$Path)
    $ewpRequest.Proxy=$null
    $ewpRequest.AllowAutoRedirect=$false
    $ewpRequest.Timeout=5000
    $ewpRequest.ReadWriteTimeout=5000
    if($null -ne $Body){
        $ewpRequest.Method='POST'
        $ewpRequest.ContentType='application/json'
        $ewpBytes=[Text.Encoding]::UTF8.GetBytes(($Body|ConvertTo-Json -Compress))
        $ewpRequest.ContentLength=$ewpBytes.Length
        $ewpStream=$ewpRequest.GetRequestStream()
        try{$ewpStream.Write($ewpBytes,0,$ewpBytes.Length)}finally{$ewpStream.Dispose()}
    }
    $ewpResponse=$ewpRequest.GetResponse()
    try{
        if([int]$ewpResponse.StatusCode -ne 200){throw 'HTTP_STATUS_REJECTED'}
        $ewpReader=[IO.StreamReader]::new($ewpResponse.GetResponseStream(),[Text.Encoding]::UTF8)
        try{
            $ewpBuffer=New-Object char[] 4096
            $ewpText=[Text.StringBuilder]::new()
            while(($ewpRead=$ewpReader.Read($ewpBuffer,0,$ewpBuffer.Length)) -gt 0){
                if($ewpText.Length+$ewpRead -gt 1048576){throw 'METADATA_TOO_LARGE'}
                [void]$ewpText.Append($ewpBuffer,0,$ewpRead)
            }
            return ($ewpText.ToString()|ConvertFrom-Json)
        }finally{$ewpReader.Dispose()}
    }finally{$ewpResponse.Dispose()}
}
function Write-EwPMetadataZip($Report,[string]$Directory){
    # One allowlisted JSON. Never archive a directory containing CLI output or prompts.
    $ewpPublic=[ordered]@{
        schema=1;candidate=$ewpVersion;created_utc=[DateTime]::UtcNow.ToString('o')
        result=$Report.result;stage=$Report.stage;mode=$Report.mode;checks=@($Report.checks)
        error_code=$Report.error_code;server_version=$Report.server_version
        error_type=$Report.error_type;error_line=$Report.error_line;installed_cli_version=$Report.installed_cli_version
        user_no_cloud_setting=$Report.user_no_cloud_setting
    }
    $ewpJson=Join-Path $Directory 'results.json'
    [IO.File]::WriteAllText($ewpJson,($ewpPublic|ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))
    $ewpZip=Join-Path $Directory 'metadata.zip'
    Compress-Archive -LiteralPath $ewpJson -DestinationPath $ewpZip
    return $ewpZip
}
if($SelfTest){
    $ewpTest=Join-Path ([IO.Path]::GetTempPath()) ('EwP-Ollama-selftest-'+[Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($ewpTest)
    try{
        foreach($ewpAddress in @('http://127.0.0.1:11434','http://localhost:11434/','http://[::1]:11434')){
            if(-not(Test-EwPEndpoint $ewpAddress)){throw ('SELFTEST_VALID_ENDPOINT: '+$ewpAddress)}
        }
        foreach($ewpAddress in @('https://ollama.com','http://192.0.2.1:11434','http://127.0.0.1/api','http://a:b@localhost','http://localhost/?key=secret','http://localhost/#fragment','http://localhost:0','http://localhost:65536')){
            if(Test-EwPEndpoint $ewpAddress){throw 'SELFTEST_ENDPOINT_BOUNDARY'}
        }
        if($null -ne (Get-EwPField ([pscustomobject]@{}) 'missing')){throw 'SELFTEST_MISSING_PROPERTY'}
        $ewpRefused=[Net.Sockets.SocketException]::new([int][Net.Sockets.SocketError]::ConnectionRefused)
        if(-not(Test-EwPConnectionRefused ([Exception]::new('synthetic',$ewpRefused)))){throw 'SELFTEST_REFUSAL_CHAIN'}
        if(Test-EwPConnectionRefused ([Net.WebException]::new('synthetic',[Net.WebExceptionStatus]::Timeout))){throw 'SELFTEST_TIMEOUT_NOT_ABSENCE'}
        if(Test-EwPConnectionRefused ([Exception]::new('synthetic'))){throw 'SELFTEST_UNKNOWN_NOT_ABSENCE'}
        $ewpFake=@{result='PASS';stage='selftest';mode='synthetic';checks=@();error_code='';error_type='';error_line=0;server_version='';installed_cli_version='';user_no_cloud_setting='unknown';secret='DO_NOT_EXPORT';path='PRIVATE_PATH'}
        [IO.File]::WriteAllText((Join-Path $ewpTest 'private.txt'),'DO_NOT_EXPORT')
        if((Get-EwPFileHash (Join-Path $ewpTest 'private.txt')).Length -ne 64){throw 'SELFTEST_FILE_HASH'}
        $ewpZip=Write-EwPMetadataZip $ewpFake $ewpTest
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $ewpArchive=[IO.Compression.ZipFile]::OpenRead($ewpZip)
        try{
            if($ewpArchive.Entries.Count -ne 1 -or $ewpArchive.Entries[0].FullName -ne 'results.json'){throw 'SELFTEST_ARCHIVE'}
            $ewpReader=[IO.StreamReader]::new($ewpArchive.Entries[0].Open())
            try{$ewpText=$ewpReader.ReadToEnd()}finally{$ewpReader.Dispose()}
            if($ewpText -match 'DO_NOT_EXPORT|PRIVATE_PATH|private.txt'){throw 'SELFTEST_PRIVACY'}
            if(($ewpText|ConvertFrom-Json).result -ne 'PASS'){throw 'SELFTEST_JSON'}
        }finally{$ewpArchive.Dispose()}
        Write-Host 'Ollama wrapper self-test: PASS. Synthetic endpoint/property/privacy checks and actual one-JSON ZIP; no API, installation or model operation.'
    }finally{Remove-Item -LiteralPath $ewpTest -Recurse -Force}
    exit 0
}
if(-not $InstallRoot){throw 'Supply -InstallRoot, or use -SelfTest.'}
if(-not(Test-EwPEndpoint $Endpoint)){throw 'This test requires an HTTP loopback root endpoint without credentials, query or fragment.'}
if(($ExpectUnavailable -and $CheckOnly) -or ($CorrectionOnly -and ($ExpectUnavailable -or $CheckOnly))){throw 'Choose only one test mode.'}
$ewpMode=if($ExpectUnavailable){'unavailable'}elseif($CheckOnly){'metadata'}elseif($CorrectionOnly){'synthetic-correction'}else{'synthetic-workflow'}
$ewpRun=Join-Path $env:LOCALAPPDATA ('EwPTranscriptsState\OllamaTests-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[Guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($ewpRun)
$ewpReport=@{result='FAIL';stage='cli-version';mode=$ewpMode;checks=@();error_code='';error_type='';error_line=0;server_version='';installed_cli_version='';user_no_cloud_setting='unknown'}
function Invoke-EwPCli([string[]]$EwpArguments,[string]$Label){
    # The installed CLI owns its normal application lock. Close EwP before this test.
    # Windows PowerShell wraps native stderr as RemoteException records even for
    # a successful CLI warning. Capture it privately and use the actual exit code.
    $ewpPreviousPreference=$ErrorActionPreference
    try{
        $ErrorActionPreference='Continue'
        $ewpLines=& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $ewpLauncher @EwpArguments 2>(Join-Path $ewpRun ($Label+'-PRIVATE-stderr.txt'))
        $ewpCode=$LASTEXITCODE
    }finally{$ErrorActionPreference=$ewpPreviousPreference}
    $ewpText=$ewpLines -join "`n"
    [IO.File]::WriteAllText((Join-Path $ewpRun ($Label+'-PRIVATE-stdout.txt')),$ewpText,[Text.UTF8Encoding]::new($false))
    if($ewpCode -ne 0){throw 'CLI_COMMAND_FAILED'}
    return $ewpText
}
try{
    $ewpLauncher=Join-Path ([IO.Path]::GetFullPath($InstallRoot)) 'transcriber.ps1'
    if(-not(Test-Path -LiteralPath $ewpLauncher -PathType Leaf)){throw 'INSTALLED_CLI_MISSING'}
    $ewpActualVersion=(Invoke-EwPCli @('--version') 'version').Trim()
    $ewpReport.installed_cli_version=if($ewpActualVersion -match '^\d+\.\d+\.\d+$'){$ewpActualVersion}else{'unrecognized'}
    if($ewpActualVersion -ne $ewpVersion){
        Write-Host ('Expected CLI version: '+$ewpVersion+'; installed: '+$ewpReport.installed_cli_version)
        throw 'WRONG_CANDIDATE_VERSION'
    }
    $ewpReport.checks+=@{name='installed_cli_version';result='PASS'}
    $ewpReport.stage='metadata'
    if($ExpectUnavailable){
        $ewpUnavailable=$false
        try{[void](Invoke-EwPMetadata '/api/version')}catch{$ewpUnavailable=Test-EwPConnectionRefused $_.Exception}
        if(-not $ewpUnavailable){throw 'SERVER_NOT_CONFIRMED_ABSENT'}
        $ewpReport.checks+=@{name='server_connection_refused';result='PASS'}
    }else{
        $ewpInfo=Invoke-EwPMetadata '/api/version'
        $ewpServerVersion=Get-EwPField $ewpInfo 'version'
        if($ewpServerVersion -isnot [string] -or $ewpServerVersion -notmatch '^\d+\.\d+\.\d+$'){throw 'SERVER_VERSION_INVALID'}
        $ewpReport.server_version=$ewpServerVersion
        $ewpReport.user_no_cloud_setting=if([Environment]::GetEnvironmentVariable('OLLAMA_NO_CLOUD','User') -eq '1'){'configured'}else{'not-confirmed'}
        # A user environment value is not proof of the running server's configuration or egress.
        $ewpTags=Invoke-EwPMetadata '/api/tags'
        $ewpModels=@((Get-EwPField $ewpTags 'models')|Where-Object {(Get-EwPField $_ 'name') -ceq $Model})
        if($ewpModels.Count -ne 1){throw 'LOCAL_MODEL_MISSING'}
        $ewpLocal=$ewpModels[0]
        $ewpDigest=Get-EwPField $ewpLocal 'digest'
        if($ewpDigest -isnot [string] -or $ewpDigest -notmatch '^(sha256:)?[a-f0-9]{64}$' -or (Get-EwPField $ewpLocal 'size') -le 0){throw 'LOCAL_MODEL_INVALID'}
        $ewpShow=Invoke-EwPMetadata '/api/show' @{model=$Model}
        foreach($ewpRecord in @($ewpLocal,$ewpShow)){
            if((Get-EwPField $ewpRecord 'remote_host') -or (Get-EwPField $ewpRecord 'remote_model') -or $Model -match '(^|[:_-])cloud($|[:_-])'){throw 'REMOTE_MODEL_REJECTED'}
        }
        if(@(Get-EwPField $ewpShow 'capabilities') -notcontains 'completion'){throw 'MODEL_NOT_TEXT_CAPABLE'}
        $ewpReport.checks+=@{name='advertised_local_text_model';result='PASS'}
        if(-not $CheckOnly){
            $ewpReport.stage='synthetic-fixture'
            $ewpFixture=Join-Path $PSScriptRoot $(if($CorrectionOnly){'results.synthetic-correction-pl.json'}else{'results.synthetic.json'})
            if(-not(Test-Path -LiteralPath $ewpFixture -PathType Leaf)){throw 'SYNTHETIC_FIXTURE_MISSING'}
            $ewpOriginalHash=Get-EwPFileHash $ewpFixture
            $ewpReport.stage='synthetic-config'
            $ewpConfig=Join-Path $ewpRun 'PRIVATE-config.toml'
            $ewpConsent=(Join-Path $ewpRun 'PRIVATE-consent.json').Replace('\','/')
            [IO.File]::WriteAllText($ewpConfig,"[general]`ninteractive = false`n[correction]`ntimeout_seconds = 300`nconsent_store = `"$ewpConsent`"`n",[Text.UTF8Encoding]::new($false))
            $ewpOperations=if($CorrectionOnly){@('correction')}else{@('correction','translation')}
            foreach($ewpOperation in $ewpOperations){
                $ewpReport.stage=$ewpOperation+'-cli'
                Write-Host ('Running synthetic '+$ewpOperation+' with the local model; first load may take several minutes.')
                $ewpOutput=Join-Path $ewpRun ('PRIVATE-'+$ewpOperation)
                $ewpCommands=if($ewpOperation -eq 'correction'){@('revise','correct')}else{@('translate','automate')}
                $ewpArguments=@($ewpCommands)+@($ewpFixture,'--provider','ollama','--model',$Model,'--endpoint',$Endpoint,'--consent','once','--config',$ewpConfig,'--output-dir',$ewpOutput,'--resume-dir',(Join-Path $ewpRun ('PRIVATE-resume-'+$ewpOperation)))
                if($ewpOperation -eq 'translation'){$ewpArguments+=@('--target-language','pl')}
                [void](Invoke-EwPCli $ewpArguments $ewpOperation)
                $ewpReport.stage=$ewpOperation+'-candidate'
                $ewpFiles=@(Get-ChildItem -LiteralPath $ewpOutput -Filter '*.json' -File)
                if($ewpFiles.Count -ne 1){throw 'CANDIDATE_OUTPUT_MISSING'}
                $ewpCandidate=Get-Content -LiteralPath $ewpFiles[0].FullName -Raw -Encoding UTF8|ConvertFrom-Json
                $ewpLlm=$ewpCandidate.provenance.llm
                if($ewpLlm.provider -ne 'ollama' -or $ewpLlm.model -cne $Model -or $ewpLlm.endpoint_kind -ne 'local' -or $ewpLlm.parameters.model_digest -cne $ewpDigest.Replace('sha256:','')){throw 'CANDIDATE_PROVENANCE_MISMATCH'}
                $ewpReport.checks+=@{name=($ewpOperation+'_candidate_digest');result='PASS'}
                if($CorrectionOnly){
                    $ewpTokens=@($ewpCandidate.transcript.tokens|ForEach-Object {$_.text})
                    if($ewpTokens -cnotcontains 'transkrypcja' -or $ewpTokens -ccontains 'transkrypcjaa'){throw 'SYNTHETIC_TYPO_NOT_REPAIRED'}
                    $ewpReport.checks+=@{name='synthetic_typo_repaired';result='PASS'}
                }
            }
            if((Get-EwPFileHash $ewpFixture) -ne $ewpOriginalHash){throw 'SOURCE_CHANGED'}
            if(Test-Path -LiteralPath (Join-Path $ewpRun 'PRIVATE-consent.json')){throw 'ONCE_CONSENT_PERSISTED'}
            $ewpReport.checks+=@{name='synthetic_source_unchanged_once_consent';result='PASS'}
        }
    }
    $ewpReport.stage='complete';$ewpReport.result='PASS'
}catch{
    $ewpReport.error_type=$_.Exception.GetType().FullName
    $ewpReport.error_line=$_.InvocationInfo.ScriptLineNumber
    $ewpSafeCode=$_.Exception.Message.Split(':')[0]
    $ewpReport.error_code=if($ewpSafeCode -match '^[A-Z_]{1,80}$'){$ewpSafeCode}else{'CHECK_FAILED'}
}finally{
    $ewpZip=Write-EwPMetadataZip $ewpReport $ewpRun
    $ewpDesktop=[Environment]::GetFolderPath('Desktop')
    if($ewpDesktop -and (Test-Path -LiteralPath $ewpDesktop -PathType Container)){
        $ewpDestination=Join-Path $ewpDesktop ('EwP-Ollama-results-'+$ewpVersion+'-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[Guid]::NewGuid().ToString('N').Substring(0,8)+'.zip')
        Copy-Item -LiteralPath $ewpZip -Destination $ewpDestination
        $ewpZip=$ewpDestination
    }
    Write-Host ('Result: '+$ewpReport.result+'; stage: '+$ewpReport.stage+'; code: '+$ewpReport.error_code)
    Write-Host ('Send ONLY metadata ZIP: '+$ewpZip)
    Write-Host 'Private synthetic outputs/logs remain in the local test directory. This is not a network-egress or model-quality verdict.'
}
if($ewpReport.result -ne 'PASS'){exit 1}
