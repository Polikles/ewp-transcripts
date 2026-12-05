[CmdletBinding()]
param(
    [string]$InstallRoot,
    [string]$Model='qwen3:8b',
    [string]$Endpoint='http://127.0.0.1:11434',
    [switch]$SelfTest
)
# ASCII source for Windows PowerShell 5.1. No UAC, policy changes or model downloads.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$OutputEncoding=[Console]::OutputEncoding
function Test-EwPEndpoint([string]$Value){
    $ewpMatch=[regex]::Match($Value,'\Ahttp://(?:127\.0\.0\.1|localhost|\[::1\]):([1-9][0-9]{0,4})/?\z',[Text.RegularExpressions.RegexOptions]::IgnoreCase)
    return ($ewpMatch.Success -and [int]$ewpMatch.Groups[1].Value -le 65535)
}
function Write-EwPZip([string]$JsonPath,[string]$ZipPath){
    Add-Type -AssemblyName System.IO.Compression
    $ewpStream=[IO.File]::Open($ZipPath,[IO.FileMode]::CreateNew)
    $ewpArchive=[IO.Compression.ZipArchive]::new($ewpStream,[IO.Compression.ZipArchiveMode]::Create,$false)
    try{
        $ewpEntry=$ewpArchive.CreateEntry('correction-metadata.json')
        $ewpTarget=$ewpEntry.Open()
        $ewpSource=[IO.File]::OpenRead($JsonPath)
        try{$ewpSource.CopyTo($ewpTarget)}finally{$ewpSource.Dispose();$ewpTarget.Dispose()}
    }finally{$ewpArchive.Dispose();$ewpStream.Dispose()}
}
if($SelfTest){
    foreach($ewpValue in @('http://127.0.0.1:11434','http://localhost:1/','http://[::1]:65535')){
        if(-not(Test-EwPEndpoint $ewpValue)){throw 'SAFE_ENDPOINT_REJECTED'}
    }
    foreach($ewpValue in @('http://127.0.0.1:65536','https://ollama.com','http://user@localhost:11434','http://localhost:11434/api','http://localhost:11434?x=1')){
        if(Test-EwPEndpoint $ewpValue){throw 'UNSAFE_ENDPOINT_ACCEPTED'}
    }
    $ewpTemporary=Join-Path ([IO.Path]::GetTempPath()) ('ewp-ollama-selftest-'+[Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($ewpTemporary)
    try{
        $ewpJson=Join-Path $ewpTemporary 'report.json'
        [IO.File]::WriteAllText($ewpJson,'{"schema":1,"cases":[]}',[Text.UTF8Encoding]::new($false))
        $ewpZip=Join-Path $ewpTemporary 'report.zip'
        Write-EwPZip $ewpJson $ewpZip
        $ewpReadStream=[IO.File]::OpenRead($ewpZip)
        $ewpRead=[IO.Compression.ZipArchive]::new($ewpReadStream,[IO.Compression.ZipArchiveMode]::Read,$false)
        try{if($ewpRead.Entries.Count -ne 1 -or $ewpRead.Entries[0].FullName -cne 'correction-metadata.json'){throw 'ARCHIVE_INVALID'}}finally{$ewpRead.Dispose();$ewpReadStream.Dispose()}
    }finally{Remove-Item -LiteralPath $ewpTemporary -Recurse -Force}
    Write-Host 'Probe self-test: PASS. Synthetic endpoint and one-JSON archive checks only; no API/model/installation operation.'
    exit 0
}
if(-not $InstallRoot){throw 'Supply -InstallRoot, or use -SelfTest.'}
if(-not(Test-EwPEndpoint $Endpoint)){throw 'Use a literal HTTP loopback root with an explicit port.'}
$ewpRoot=[IO.Path]::GetFullPath($InstallRoot).TrimEnd('\','/')
$ewpInventory=Get-Content -LiteralPath (Join-Path $ewpRoot 'installation.json') -Raw -Encoding UTF8|ConvertFrom-Json
if($ewpInventory.kind -cne 'ewp-transcripts-managed-v1' -or
   $ewpInventory.active -cnotmatch '^versions[\/][a-zA-Z0-9.\-]+$' -or
   -not [string]::Equals($ewpInventory.root.TrimEnd('\','/'),$ewpRoot,[StringComparison]::OrdinalIgnoreCase)){
    throw 'INVALID_INSTALLATION_INVENTORY'
}
$ewpPython=Join-Path $ewpRoot ($ewpInventory.active+'\app\.venv\Scripts\python.exe')
if(-not(Test-Path -LiteralPath $ewpPython -PathType Leaf)){throw 'INSTALLED_PYTHON_MISSING'}
$ewpRun=Join-Path $env:LOCALAPPDATA ('EwPTranscriptsState\OllamaDiagnostic-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[Guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($ewpRun)
$ewpArguments=Join-Path $ewpRun 'PRIVATE-arguments.json'
[IO.File]::WriteAllText($ewpArguments,(@{endpoint=$Endpoint;model=$Model}|ConvertTo-Json -Compress),[Text.UTF8Encoding]::new($false))
$ewpJson=Join-Path $ewpRun 'correction-metadata.json'
Write-Host 'Close EwP before this test. Six synthetic requests; no translation, audio or saved work. Allow up to 12 minutes total.'
$ewpPreviousPreference=$ErrorActionPreference
try{
    $ErrorActionPreference='Continue'
    & $ewpPython -I -X utf8 (Join-Path $PSScriptRoot 'probe.py') --arguments $ewpArguments --output $ewpJson 2>(Join-Path $ewpRun 'PRIVATE-helper-stderr.txt')
    $ewpExitCode=$LASTEXITCODE
}finally{$ErrorActionPreference=$ewpPreviousPreference}
if($ewpExitCode -ne 0 -or -not(Test-Path -LiteralPath $ewpJson -PathType Leaf)){
    Write-Host 'Probe helper failed. No raw log is packaged. Report HELPER_FAILED in chat; keep private files local.'
    exit 1
}
$ewpDesktop=[Environment]::GetFolderPath('Desktop')
$ewpDestination=if($ewpDesktop -and (Test-Path -LiteralPath $ewpDesktop -PathType Container)){$ewpDesktop}else{$ewpRun}
$ewpZip=Join-Path $ewpDestination ('EwP-Ollama-correction-diagnostic-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[Guid]::NewGuid().ToString('N').Substring(0,8)+'.zip')
Write-EwPZip $ewpJson $ewpZip
Write-Host 'Diagnostic completed. VALID_RESPONSE confirms format, not correction quality. Individual failures are part of the evidence.'
Write-Host ('Send ONLY metadata ZIP: '+$ewpZip)
Write-Host 'No raw prompt, model output, local path, model name, transcript or credentials are included.'
