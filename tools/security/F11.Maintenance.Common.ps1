# Read-only repair/removal evidence. User performs maintenance in the existing installer.
Set-StrictMode -Version Latest
$script:MaintShowChecks=$false;$script:MaintChecks=@();$script:MaintCiInventory=$null;$script:MaintLocation='preflight'
$script:MaintStages=@('Start','BeforeRepair','AfterRepair','AfterUninstall')
$script:MaintCheckNames=@('installation','filter','installation-identity','filter-identity','repair-publication','other-policies','data','rule-absence','policy-absence','control-files','application-files')
function Get-MaintSid {
    if ([Environment]::OSVersion.Platform -ne 'Win32NT') {return 'synthetic-linux-user'}
    return [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
}
function Assert-MaintEnvironment([string]$Stage) {
    if ($Stage -cnotin $script:MaintStages -or [Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitProcess -or [Environment]::Version.Major -ne 4) {throw 'Windows PowerShell5.1 x64 required'}
    $admin=([Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (($Stage -ceq 'Start' -and $admin) -or ($Stage -cne 'Start' -and !$admin)) {throw 'Wrong privilege level for this stage'}
}
function Assert-MaintPlain([string]$Path) {
    $p=[IO.Path]::GetFullPath($Path)
    if ($p.StartsWith('\\')) {throw 'Remote path rejected'}
    if ([Environment]::OSVersion.Platform -eq 'Win32NT' -and [IO.DriveInfo]::new([IO.Path]::GetPathRoot($p)).DriveType -ne [IO.DriveType]::Fixed) {throw 'Fixed local storage required'}
    while ($p) {
        if ((Test-Path -LiteralPath $p) -and ((Get-Item -LiteralPath $p -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'Linked path rejected'}
        $next=[IO.Path]::GetDirectoryName($p);if (!$next -or $next -eq $p) {break};$p=$next
    }
}
function New-MaintPrivateDirectory([string]$Path) {
    Assert-MaintPlain $Path
    if (Test-Path -LiteralPath $Path) {throw 'Fresh private directory required'}
    if ([Environment]::OSVersion.Platform -ne 'Win32NT') {$null=[IO.Directory]::CreateDirectory($Path);return}
    $sid=[Security.Principal.SecurityIdentifier]::new((Get-MaintSid));$acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($sid);$acl.SetAccessRuleProtection($true,$false)
    foreach ($s in @($sid,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($s,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))}
    $null=[IO.Directory]::CreateDirectory($Path,$acl);Assert-MaintPrivate $Path
}
function Assert-MaintPrivate([string]$Path) {
    Assert-MaintPlain $Path
    if ([Environment]::OSVersion.Platform -ne 'Win32NT') {return}
    $acl=Get-Acl -LiteralPath $Path;$sid=Get-MaintSid
    if (!$acl.AreAccessRulesProtected -or $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -cne $sid) {throw 'Private owner/protection mismatch'}
    foreach ($r in $acl.Access) {if ($r.AccessControlType -eq 'Allow' -and $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -cnotin @($sid,'S-1-5-18')) {throw 'Unexpected private grant'}}
}
function New-MaintPrivateStream([string]$Path) {
    if ([Environment]::OSVersion.Platform -ne 'Win32NT') {return [IO.File]::Open($Path,'CreateNew','Write','None')}
    $sid=[Security.Principal.SecurityIdentifier]::new((Get-MaintSid));$acl=[Security.AccessControl.FileSecurity]::new();$acl.SetOwner($sid);$acl.SetAccessRuleProtection($true,$false)
    foreach ($s in @($sid,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($s,'FullControl','Allow'))}
    return [IO.FileStream]::new($Path,[IO.FileMode]::CreateNew,[Security.AccessControl.FileSystemRights]::Write,[IO.FileShare]::None,4096,[IO.FileOptions]::None,$acl)
}
function Write-MaintJson([string]$Path,$Value) {
    $parent=[IO.Path]::GetDirectoryName($Path);Assert-MaintPrivate $parent;Assert-MaintPlain $Path
    if (Test-Path -LiteralPath $Path) {Assert-MaintPrivate $Path}
    $text=$Value|ConvertTo-Json -Depth 16;$bytes=[Text.UTF8Encoding]::new($false).GetBytes($text)
    if ($bytes.Length -gt 16MB) {throw 'Private session size limit'}
    $temp=Join-Path $parent ('.pending-'+[guid]::NewGuid().ToString('N')+'.tmp')
    try {
        $stream=New-MaintPrivateStream $temp;try {$stream.Write($bytes,0,$bytes.Length)} finally {$stream.Dispose()}
        if (Test-Path -LiteralPath $Path) {[IO.File]::Replace($temp,$Path,[Management.Automation.Language.NullString]::Value)} else {[IO.File]::Move($temp,$Path)}
    } finally {if (Test-Path -LiteralPath $temp) {[IO.File]::Delete($temp)}}
}
function Read-MaintJson([string]$Path,[int]$Limit=16777216) {
    Assert-MaintPlain $Path
    if ((Get-Item -LiteralPath $Path).Length -gt $Limit) {throw 'JSON size bound'}
    return [IO.File]::ReadAllText($Path)|ConvertFrom-Json
}
function Import-MaintReference {
    $path=Join-Path $PSScriptRoot 'Reference-NativeFilter-0.26.9.ps1'
    if (!(Test-Path -LiteralPath $path)) {$path=Join-Path $PSScriptRoot '../../desktop/windows/NativeFilter.ps1'}
    Assert-MaintPlain $path
    if ((Get-Item -LiteralPath $path).Length -gt 100KB) {throw 'Reference size bound'}
    $text=[IO.File]::ReadAllText($path).Replace("`r`n","`n");$sha=[Security.Cryptography.SHA256]::Create()
    try {$digest=([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($text)))).Replace('-','').ToLowerInvariant()} finally {$sha.Dispose()}
    if ($digest -cne '7c845f2ca73fd3c1a6941df1c58c425975d56f3fc0c3048b6aadb22a9c91773e') {throw 'Pinned reference mismatch'}
    $tokens=$null;$errors=$null;$ast=[Management.Automation.Language.Parser]::ParseInput($text,[ref]$tokens,[ref]$errors)
    if ($errors.Count) {throw 'Reference syntax invalid'}
    $names=@('Get-MainFilterSpec','Import-MainFilterSystemModule','Get-OwnMainRule','Assert-MainRuleOwnership','Test-MainField','Get-MainPackageCategory','Assert-MainRuleShape','Assert-FilterPlainPath','Get-FilterDirectory','Assert-FilterAcl','Read-FilterLedger','Assert-FilterProfiles','Assert-FilterCompiled','Get-FilterPolicy','Resolve-FilterPolicy','Test-FilterRule','Get-FilterStatus')
    $definitions=@()
    foreach ($name in $names) {
        $found=@($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq $name},$true))
        if ($found.Count -ne 1) {throw 'Read definition ambiguous'}
        $definitions+=@($found[0].Extent.Text)
    }
    return [scriptblock]::Create(($definitions -join "`n"))
}
function Invoke-FilterCi([string[]]$Arguments) {
    if ($Arguments.Count -ne 2 -or $Arguments[0] -cne '-lp' -or $Arguments[1] -cne '-json') {throw 'Only policy inventory is permitted'}
    $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=Join-Path ([Environment]::GetFolderPath('System')) 'CiTool.exe';Assert-MaintPlain $start.FileName
    foreach ($key in @('HF_TOKEN','HUGGING_FACE_HUB_TOKEN','HUGGINGFACE_TOKEN','OPENROUTER_API_KEY','OPENAI_API_KEY','ANTHROPIC_API_KEY','LM_STUDIO_API_KEY','DOTNET_STARTUP_HOOKS','DOTNET_ADDITIONAL_DEPS','DOTNET_SHARED_STORE','COR_ENABLE_PROFILING','CORECLR_ENABLE_PROFILING','COR_PROFILER','CORECLR_PROFILER','COR_PROFILER_PATH','CORECLR_PROFILER_PATH','COR_PROFILER_PATH_32','COR_PROFILER_PATH_64','CORECLR_PROFILER_PATH_32','CORECLR_PROFILER_PATH_64','DOTNET_ROOT','DOTNET_ROOT_X64')) {$start.EnvironmentVariables.Remove($key)}
    $start.WorkingDirectory=[Environment]::GetFolderPath('System')
    $start.Arguments='-lp -json';$start.UseShellExecute=$false;$start.CreateNoWindow=$true;$start.RedirectStandardOutput=$true;$start.RedirectStandardError=$true
    $p=[Diagnostics.Process]::Start($start)
    try {
        $stdout=$p.StandardOutput.ReadToEndAsync();$stderr=$p.StandardError.ReadToEndAsync()
        if (!$p.WaitForExit(20000)) {try {$p.Kill()} catch {};throw 'Policy inventory timeout'}
        $text=$stdout.GetAwaiter().GetResult();$null=$stderr.GetAwaiter().GetResult()
        if ($text.Length -gt 1MB) {throw 'Inventory size bound'}
        if ($p.ExitCode -eq -2147024891) {throw [UnauthorizedAccessException]::new('Policy inventory permission required')}
        if ($p.ExitCode -ne 0) {throw 'Policy inventory failed'}
        $j=$text|ConvertFrom-Json
        if ($j.PSObject.Properties['OperationResult'] -and [string]$j.OperationResult -cnotin @('0','0x0','0x00000000')) {throw 'Policy inventory operation failed'}
        $script:MaintCiInventory=$j;return $j
    } finally {$p.Dispose()}
}
function Get-MaintPolicyIds($Inventory) {
    if (!$Inventory.PSObject.Properties['Policies'] -or $null -eq $Inventory.Policies -or $Inventory.Policies -is [string] -or @($Inventory.Policies).Count -gt 2048) {throw 'Unknown policy inventory'}
    $ids=@($Inventory.Policies|ForEach-Object {([guid]$_.PolicyID).ToString('N')})
    if (@($ids|Sort-Object -Unique).Count -ne $ids.Count) {throw 'Duplicate inventory identity'}
    return $ids
}
function Get-MaintInstallation([string]$Root) {
    $rootPath=[IO.Path]::GetFullPath($Root).TrimEnd('\');Assert-MaintPlain $rootPath
    $owner=Read-MaintJson (Join-Path $rootPath 'owner.json') 1MB;$state=Read-MaintJson (Join-Path $rootPath 'installation.json') 1MB
    foreach ($item in @($owner,$state)) {if ($item.kind -cne 'ewp-transcripts-managed-v1' -or [IO.Path]::GetFullPath($item.root).TrimEnd('\') -ine $rootPath) {throw 'Managed root mismatch'}}
    if ($state.version -cne '0.26.9' -or $state.active -cnotmatch '^versions[/\\][a-zA-Z0-9.\-]+$' -or $owner.id -cnotmatch '^[a-f0-9]{32}$' -or @($owner.models).Count -gt 32) {throw 'Candidate identity mismatch'}
    $native=Join-Path $rootPath ($state.active+'\control\EwP.Transcripts.exe');Assert-MaintPlain $native
    if ([Diagnostics.FileVersionInfo]::GetVersionInfo($native).FileVersion -cne '0.26.9.0' -or (Get-FileHash -LiteralPath $native -Algorithm SHA256).Hash -ine '26142e1aea7d643bd2cc26eebabbe5fbf83ff76c612104aec1cc8a7051180665') {throw 'Candidate PE/hash mismatch'}
    $rootPath=[IO.Path]::GetFullPath($owner.root).TrimEnd('\')
    $models=@()
    foreach ($value in @($owner.models)) {
        $path=[string]$value
        if ($path.StartsWith('~/') -or $path.StartsWith('~\')) {$path=Join-Path ([Environment]::GetFolderPath('UserProfile')) $path.Substring(2)}
        $path=[IO.Path]::GetFullPath($path);Assert-MaintPlain $path
        if ($path.TrimEnd('\') -ieq [IO.Path]::GetPathRoot($path).TrimEnd('\') -or $path.TrimEnd('\') -ieq $rootPath) {throw 'Overbroad model path rejected'}
        $models+=@($path)
    }
    return @{root=$rootPath;ownerId=$owner.id;models=@($models|Sort-Object -Unique);native=$native;active=$state.active}
}
function Get-MaintFilter([switch]$Full) {
    $script:MaintCiInventory=$null;$script:MainFilterEvidence=@{stage='maintenance';checks=@();failureCode='none'}
    $status=Get-FilterStatus -RequirePolicy:$Full
    if (!$status.desired -or $status.status -cnotin @('configured','policy-check-required') -or ($Full -and !$status.configured)) {throw 'Enabled filter required'}
    $s=Read-FilterLedger (Get-FilterDirectory)
    if (!$s -or !$s.desired -or $s.phase -cne 'enabled') {throw 'Enabled ledger required'}
    $others=@()
    if ($Full) {$others=@((Get-MaintPolicyIds $script:MaintCiInventory)|Where-Object {$_ -cne $s.id})}
    return @{id=$s.id;cipSha256=$s.cipSha256;otherIds=$others}
}
function Get-MaintWorkRoots([string]$Root) {
    $sha=[Security.Cryptography.SHA256]::Create()
    try {$identity=([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($Root)))).Replace('-','').ToLowerInvariant().Substring(0,24)} finally {$sha.Dispose()}
    $fallback=Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) ('ewp-transcripts\installations\'+$identity)
    return @((Join-Path $Root 'work-state'),(Join-Path $Root 'outputs'),(Join-Path $fallback 'work-state'),(Join-Path $fallback 'outputs'))
}
function Get-MaintTree([string]$Path) {
    Assert-MaintPlain $Path;$files=@();$exists=Test-Path -LiteralPath $Path -PathType Container
    if (!$exists) {return @{path=$Path;existed=$false;files=@()}}
    $todo=[Collections.Generic.Queue[string]]::new();$todo.Enqueue($Path);$directories=0
    while ($todo.Count) {
        $dir=$todo.Dequeue();$directories++
        if ($directories -gt 5000) {throw 'Directory count bound'}
        foreach ($entry in @(Get-ChildItem -LiteralPath $dir -Force)) {
            if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Linked data entry rejected'}
            if ($entry.PSIsContainer) {$todo.Enqueue($entry.FullName)} else {
                if ($files.Count -ge 20000) {throw 'File count bound'}
                $files+=@(@{name=$entry.FullName.Substring($Path.TrimEnd([char[]]'\/').Length).TrimStart([char[]]'\/');bytes=[long]$entry.Length})
            }
        }
    }
    return @{path=$Path;existed=$true;files=$files}
}
function Get-MaintData($Installation) {
    $sets=@()
    foreach ($path in @($Installation.models)) {$tree=Get-MaintTree $path;$tree.kind='model';$sets+=@($tree)}
    foreach ($path in @(Get-MaintWorkRoots $Installation.root)) {$tree=Get-MaintTree $path;$tree.kind='work';$sets+=@($tree)}
    return ,$sets
}
function Compare-MaintData($Baseline,[switch]$StrictWork) {
    $counts=@{modelFiles=0;workFiles=0;missing=0;changed=0;workRefreshed=0}
    foreach ($set in @($Baseline)) {
        Assert-MaintPlain $set.path
        if ($set.existed -and !(Test-Path -LiteralPath $set.path -PathType Container)) {$counts.missing++}
        foreach ($file in @($set.files)) {
            if ($file.name -match '(^[\\/]|(^|[\\/])\.\.([\\/]|$)|:)') {throw 'Unsafe private relative name'}
            $path=Join-Path $set.path $file.name;Assert-MaintPlain $path
            if ($set.kind -ceq 'model') {$counts.modelFiles++} elseif ($set.kind -ceq 'work') {$counts.workFiles++} else {throw 'Unknown preservation category'}
            if (!(Test-Path -LiteralPath $path -PathType Leaf)) {$counts.missing++;continue}
            if ((Get-Item -LiteralPath $path).Length -ne $file.bytes) {if ($set.kind -ceq 'model' -or $StrictWork) {$counts.changed++} else {$counts.workRefreshed++}}
        }
    }
    return $counts
}
function Get-MaintError([Exception]$Exception) {
    $types=@('System.UnauthorizedAccessException','System.Security.SecurityException','System.IO.IOException','System.Management.Automation.RuntimeException','System.Management.Automation.MethodInvocationException','System.ComponentModel.Win32Exception')
    $conditions=@{
        'Linked path rejected'='LINKED_PATH';'Linked data entry rejected'='LINKED_DATA';'Candidate identity mismatch'='CANDIDATE_MISMATCH';'Candidate PE/hash mismatch'='NATIVE_HASH_MISMATCH';'Session account/sequence/identity mismatch'='SESSION_MISMATCH';'Installation/model identity changed'='INSTALLATION_CHANGED';'Owned filter identity changed'='FILTER_IDENTITY_CHANGED';'Enabled filter required'='FILTER_NOT_ENABLED';'Enabled ledger required'='FILTER_NOT_ENABLED';'Own blocking rule remains'='RULE_REMAINS';'Own policy remains'='POLICY_REMAINS';'Owned control artifact remains'='CONTROL_FILES_REMAIN';'Known application file remains after close'='APPLICATION_FILES_REMAIN';'Recorded data missing/size changed'='DATA_MISSING_OR_SIZE_CHANGED';'Other policies changed; attribution requires review'='OTHER_POLICY_CHANGE_REVIEW';'Repair runtime publication not observed'='REPAIR_NOT_OBSERVED';'File count bound'='FILE_COUNT_LIMIT';'Directory count bound'='DIRECTORY_COUNT_LIMIT';'Policy inventory permission required'='POLICY_READ_DENIED'
    }
    $condition='UNKNOWN';$names=@();$codes=@();$e=$Exception
    for ($i=0;$i -lt 4 -and $null -ne $e;$i++) {if ($conditions.ContainsKey($e.Message)) {$condition=$conditions[$e.Message]};$name=$e.GetType().FullName;$names+=@($(if ($name -cin $types) {$name} else {'other'}));$codes+=@([int]$e.HResult);$e=$e.InnerException}
    return @{types=$names;codes=$codes;condition=$condition}
}
function Invoke-MaintStep([string]$Name,[scriptblock]$Read) {
    if ($Name -cnotin $script:MaintCheckNames) {throw 'Unknown check name'}
    $script:MaintLocation=$Name
    if ($script:MaintShowChecks) {Write-Host ('Reading: '+$Name+'...')}
    try {$value=& $Read;$script:MaintChecks+=@(@{name=$Name;passed=$true;error=$null});return @{ok=$true;value=$value}}
    catch {$script:MaintChecks+=@(@{name=$Name;passed=$false;error=(Get-MaintError $_.Exception)});return @{ok=$false;value=$null}}
}
function Assert-MaintSequence($Session,[string]$Stage) {
    if ($Stage -cnotin @('BeforeRepair','AfterRepair','AfterUninstall')) {throw 'Unknown continuation stage'}
    $wanted=@{BeforeRepair='Start';AfterRepair='BeforeRepair';AfterUninstall='AfterRepair'}
    if ($Session.schema -cne 'ewp-filter-maintenance-private-v1' -or $Session.sid -cne (Get-MaintSid) -or $Session.phase -cne $wanted[$Stage] -or @($Session.history).Count -ge 12 -or $Session.anchor.id -cnotmatch '^[0-9a-f]{32}$' -or $Session.anchor.cipSha256 -cnotmatch '^[0-9a-f]{64}$') {throw 'Session account/sequence/identity mismatch'}
}
function Test-MaintSet($Left,$Right) {
    $a=@($Left);$b=@($Right)
    if ($a.Count -ne $b.Count) {return $false}
    if (!$a.Count) {return $true}
    return (@(Compare-Object $a $b).Count -eq 0)
}
function Invoke-MaintPhase($Session,[string]$Stage) {
    $script:MaintChecks=@();$script:MaintDataCounts=@{};Assert-MaintSequence $Session $Stage
    if ($Stage -cne 'AfterUninstall') {
        $install=Invoke-MaintStep 'installation' {Get-MaintInstallation $Session.root}
        if ($install.ok) {
            $installation=$install.value
            if ($Stage -ceq 'BeforeRepair') {$Session.beforeActive=$installation.active}
            else {$null=Invoke-MaintStep 'repair-publication' {if ($installation.active -ceq $Session.beforeActive) {throw 'Repair runtime publication not observed'}}}
            $same=Invoke-MaintStep 'installation-identity' {if ($installation.ownerId -cne $Session.ownerId -or !(Test-MaintSet @($installation.models) @($Session.models))) {throw 'Installation/model identity changed'}}
            $filter=Invoke-MaintStep 'filter' {Get-MaintFilter -Full}
            if ($filter.ok) {
                $snapshot=$filter.value
                $null=Invoke-MaintStep 'filter-identity' {if ($snapshot.id -cne $Session.anchor.id -or $snapshot.cipSha256 -cne $Session.anchor.cipSha256) {throw 'Owned filter identity changed'}}
                if ($Stage -ceq 'BeforeRepair') {$Session.otherIds=$snapshot.otherIds}
                else {$null=Invoke-MaintStep 'other-policies' {if (@($Session.otherIds|Where-Object {$_ -cnotin $snapshot.otherIds}).Count) {throw 'Other policies changed; attribution requires review'}}}
            }
            $data=Invoke-MaintStep 'data' {
                if ($Stage -ceq 'AfterRepair') {$script:MaintDataCounts=Compare-MaintData $Session.data;if ($script:MaintDataCounts.missing -or $script:MaintDataCounts.changed) {throw 'Recorded data missing/size changed'}}
                return Get-MaintData $installation
            }
            if ($data.ok) {$Session.data=@($data.value)}
        }
    } else {
        $null=Invoke-MaintStep 'rule-absence' {
            Import-MainFilterSystemModule;$spec=Get-MainFilterSpec ([guid]$Session.anchor.id)
            foreach ($store in @('PersistentStore','ActiveStore')) {if (@(Get-OwnMainRule $spec.name $store).Count) {throw 'Own blocking rule remains'}}
        }
        $null=Invoke-MaintStep 'policy-absence' {
            $inventory=Invoke-FilterCi @('-lp','-json')
            if (Resolve-FilterPolicy $inventory ([guid]$Session.anchor.id)) {throw 'Own policy remains'}
            $ids=Get-MaintPolicyIds $inventory
            if (@($Session.otherIds|Where-Object {$_ -cnotin $ids}).Count) {throw 'Other policies changed; attribution requires review'}
        }
        $null=Invoke-MaintStep 'control-files' {
            $dir=Get-FilterDirectory;Assert-MaintPlain $dir
            foreach ($name in @('state.json','policy.cip','policy.xml')) {if (Test-Path -LiteralPath (Join-Path $dir $name)) {throw 'Owned control artifact remains'}}
        }
        $null=Invoke-MaintStep 'application-files' {
            foreach ($path in @((Join-Path $Session.root 'owner.json'),(Join-Path $Session.root 'installation.json'),(Join-Path $Session.root 'manager.py'),(Join-Path $Session.root 'EwP.Transcripts.exe'),(Join-Path $Session.root 'uninstall.exe'),$Session.native)) {
                Assert-MaintPlain $path;if (Test-Path -LiteralPath $path) {throw 'Known application file remains after close'}
            }
        }
        $null=Invoke-MaintStep 'data' {$script:MaintDataCounts=Compare-MaintData $Session.data -StrictWork;if ($script:MaintDataCounts.missing -or $script:MaintDataCounts.changed) {throw 'Recorded data missing/size changed'}}
    }
    $passed=(@($script:MaintChecks|Where-Object {!$_.passed}).Count -eq 0)
    if ($passed) {$Session.phase=$Stage;if ($Stage -ceq 'AfterRepair') {$Session.native=$installation.native}}
    return $passed
}
function ConvertTo-MaintMetadata($Entry) {
    $results=@('SESSION_READY','PASS_BEFORE_REPAIR','PASS_AFTER_REPAIR','PASS_AFTER_UNINSTALL','FAILED_CHECKS','FAILED_PREFLIGHT')
    if ($Entry.stage -cnotin $script:MaintStages -or $Entry.result -cnotin $results) {throw 'Unknown public result'}
    $time=[DateTimeOffset]::MinValue
    if ($Entry.recordedUtc -is [DateTimeOffset]) {$time=$Entry.recordedUtc}
    elseif ($Entry.recordedUtc -is [DateTime]) {$time=[DateTimeOffset]::new($Entry.recordedUtc)}
    elseif (![DateTimeOffset]::TryParse([string]$Entry.recordedUtc,[ref]$time)) {throw 'Unknown public timestamp'}
    $checks=@()
    foreach ($check in @($Entry.checks)) {
        if ($check.name -cnotin $script:MaintCheckNames -or $check.passed -isnot [bool]) {throw 'Unknown public check'}
        $publicError=$null
        if ($null -ne $check.error) {
            $codes=@();foreach ($code in @($check.error.codes)) {if (($code -isnot [int] -and $code -isnot [long]) -or $code -lt [int]::MinValue -or $code -gt [int]::MaxValue) {throw 'Unknown error code'};$codes+=@([int]$code)}
            if ($codes.Count -gt 4) {throw 'Error bound'}
            # Exception classes are reduced to a fixed taxonomy; no message/FQID/stack.
            $types=@();foreach ($kind in @($check.error.types)) {$types+=@($(if ($kind -cin @('System.UnauthorizedAccessException','System.Security.SecurityException','System.IO.IOException','System.Management.Automation.RuntimeException','System.Management.Automation.MethodInvocationException','System.ComponentModel.Win32Exception')) {$kind} else {'other'}))}
            if ($types.Count -gt 4) {throw 'Error type bound'};$condition='UNKNOWN'
            if ($check.error.PSObject.Properties['condition'] -or ($check.error -is [Collections.IDictionary] -and $check.error.Contains('condition'))) {
                if ($check.error.condition -cin @('LINKED_PATH','LINKED_DATA','CANDIDATE_MISMATCH','NATIVE_HASH_MISMATCH','SESSION_MISMATCH','INSTALLATION_CHANGED','FILTER_IDENTITY_CHANGED','FILTER_NOT_ENABLED','RULE_REMAINS','POLICY_REMAINS','CONTROL_FILES_REMAIN','APPLICATION_FILES_REMAIN','DATA_MISSING_OR_SIZE_CHANGED','OTHER_POLICY_CHANGE_REVIEW','FILE_COUNT_LIMIT','DIRECTORY_COUNT_LIMIT','POLICY_READ_DENIED','REPAIR_NOT_OBSERVED')) {$condition=$check.error.condition}
            }
            $publicError=@{codes=$codes;types=$types;condition=$condition}
        }
        $checks+=@(@{name=$check.name;passed=$check.passed;error=$publicError})
    }
    $counts=@()
    foreach ($name in @('modelFiles','workFiles','missing','changed','workRefreshed')) {
        if ($Entry.counts.PSObject.Properties[$name] -or ($Entry.counts -is [Collections.IDictionary] -and $Entry.counts.Contains($name))) {
            $value=$Entry.counts.$name;if (($value -isnot [int] -and $value -isnot [long]) -or $value -lt 0 -or $value -gt 10000000) {throw 'Invalid public count'}
            $counts+=@(@{name=$name;value=[long]$value})
        }
    }
    return @{stage=$Entry.stage;recordedUtc=$time.ToUniversalTime().ToString('o');result=$Entry.result;checks=$checks;counts=$counts}
}
function Write-MaintReport([string]$Directory,$History) {
    $safe=@();foreach ($item in @($History)) {$safe+=@(ConvertTo-MaintMetadata $item)}
    $report=@{schema='ewp-filter-maintenance-metadata-v1';candidate='0.26.9';steps=$safe;probeChangesSystemPolicy=$false;probeRunsMaintenance=$false;userMediaContentRead=$false;newTrace=$false;rawIncluded=$false;networkEnforcementProven=$false;preservation='recorded paths/presence/size only; no content hashes; external custom work locations not inventoried'}
    $json=Join-Path $Directory ('metadata-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N').Substring(0,8)+'.json');Write-MaintJson $json $report
    if ((Get-Item -LiteralPath $json).Length -gt 64KB) {throw 'Public metadata bound'}
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip=Join-Path $Directory ('EwP-filter-maintenance-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[guid]::NewGuid().ToString('N').Substring(0,8)+'.zip')
    $stream=New-MaintPrivateStream $zip
    try {$archive=[IO.Compression.ZipArchive]::new($stream,[IO.Compression.ZipArchiveMode]::Create,$true);try {$entry=$archive.CreateEntry('maintenance-check.json');$out=$entry.Open();try {$bytes=[IO.File]::ReadAllBytes($json);$out.Write($bytes,0,$bytes.Length)} finally {$out.Dispose()}} finally {$archive.Dispose()}} finally {$stream.Dispose()}
    return $zip
}
