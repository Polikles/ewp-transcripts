#requires -Version 5.1
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$RunDirectory,[Parameter(Mandatory=$true)][ValidateSet('A1','B1','B2','A2')][string]$Case)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$kit=Split-Path -Parent $PSCommandPath;$phase='verify';$validatedDirectory=$false
try {
    . (Join-Path $kit 'F11.Probe.Common.ps1');$source=Import-ProbeKit $kit
    $identity=Get-ProbeWindowsIdentity
    if ($identity.admin -or ![Environment]::Is64BitProcess -or [Threading.Thread]::CurrentThread.ApartmentState -ne 'STA') {throw 'Ordinary x64 STA PowerShell required'}
    Assert-ProbePrivateDirectory $RunDirectory $identity.sid
    $validatedDirectory=$true
    $configuration=Read-ProbeJson (Join-Path $RunDirectory 'run.json')
    if (!$configuration -or $configuration.schema -ne 'ewp-f11-hardening-v1' -or $configuration.port -lt 1024 -or $configuration.port -gt 65535) {throw 'Invalid probe configuration'}
    $caseDirectory=Join-Path $RunDirectory $Case
    $phase='load-framework'
    foreach ($name in @('WindowsBase','PresentationCore','PresentationFramework','System.Xaml','System.Drawing','System.Web.Extensions')) {Add-Type -AssemblyName $name}
    $core=Join-Path $kit 'Microsoft.Web.WebView2.Core.dll';$wpf=Join-Path $kit 'Microsoft.Web.WebView2.Wpf.dll'
    $null=[Reflection.Assembly]::LoadFrom($core);$null=[Reflection.Assembly]::LoadFrom($wpf)
    # Resolve the checksum-verified x64 loader from this kit, independent of PATH/current folder.
    [Microsoft.Web.WebView2.Core.CoreWebView2Environment]::SetLoaderDllFolderPath($kit)
    # WPF reference DLLs may live in the framework WPF/GAC subdirectory; use loaded locations.
    $references=@([object].Assembly.Location,[Uri].Assembly.Location,[Linq.Enumerable].Assembly.Location,
        [Windows.DependencyObject].Assembly.Location,[Windows.Media.Visual].Assembly.Location,[Windows.Window].Assembly.Location,
        [System.Xaml.XamlReader].Assembly.Location,[Drawing.Color].Assembly.Location,[Web.Script.Serialization.JavaScriptSerializer].Assembly.Location,
        [Xml.XmlDocument].Assembly.Location,$core,$wpf)
    $phase='compile-wpf'
    Add-Type -TypeDefinition $source['EwP.WebViewProbe.cs'] -ReferencedAssemblies $references -Language CSharp
    $phase='show-synthetic-window'
    [EwP.F11Probe.WindowRunner]::Run($caseDirectory,(Join-Path $RunDirectory 'synthetic-browser-profile'),(Get-ProbePrivateMode $Case),[int]$configuration.port)
} catch {
    Write-Host ('Probe window FAILED: '+$_.Exception.GetType().FullName+' / '+[int]$_.Exception.HResult)
    if ($validatedDirectory) {
        $failure=@{status='FAILED';phase=$phase;errorType=$_.Exception.GetType().FullName;errorCode=[int]$_.Exception.HResult}
        $failure.compilerCodes=@([regex]::Matches([string]$_.Exception.Message,'\bCS\d{4}\b') | ForEach-Object {$_.Value} | Select-Object -Unique)
        try {Write-ProbeJson (Join-Path (Join-Path $RunDirectory $Case) 'window-failure.json') $failure} catch { }
    }
    exit 2
}
