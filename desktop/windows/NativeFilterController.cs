using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.IO.Pipes;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.Win32.SafeHandles;

namespace EwP.Desktop;

sealed record NativeFilterResult(string status, bool desired = false, bool configured = false, string stage = "none", int code = 0, bool managed = false)
{
    public static NativeFilterResult Unknown => new("unavailable");
    public static NativeFilterResult Failed(string stage, int code = 0) => new("unavailable", stage: stage, code: code);
    public bool Success => status is "configured" or "disabled" or "removed";
}

// Fixed embedded operations only. No path, script, command or secret is accepted from a page.
static class NativeFilterController
{
    static readonly string[] UnneededEnvironment = [
        "HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HUGGINGFACE_TOKEN", "OPENROUTER_API_KEY",
        "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "LM_STUDIO_API_KEY", "PSModulePath",
        "DOTNET_STARTUP_HOOKS", "DOTNET_ADDITIONAL_DEPS", "DOTNET_SHARED_STORE",
        "DOTNET_ROOT", "DOTNET_ROOT_X64", "COR_ENABLE_PROFILING", "CORECLR_ENABLE_PROFILING",
        "COR_PROFILER", "CORECLR_PROFILER", "COR_PROFILER_PATH", "CORECLR_PROFILER_PATH",
        "COR_PROFILER_PATH_32", "COR_PROFILER_PATH_64", "CORECLR_PROFILER_PATH_32", "CORECLR_PROFILER_PATH_64"
    ];
    internal static string Resource(string name)
    {
        using var source = typeof(NativeFilterController).Assembly.GetManifestResourceStream(name) ?? throw new InvalidDataException();
        using var reader = new StreamReader(source); return reader.ReadToEnd();
    }
    internal static bool Installed => Directory.Exists(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "EwPTranscripts-NativeFilter"));
    internal static bool Administrator => new WindowsPrincipal(WindowsIdentity.GetCurrent()).IsInRole(WindowsBuiltInRole.Administrator);
    internal static string Script(string action)
    {
        if (action is not ("status" or "enable" or "disable" or "remove" or "verify" or "self-test")) throw new InvalidDataException();
        string core = Resource("NativeFilter.ps1");
        string template = Convert.ToBase64String(Encoding.UTF8.GetBytes(Resource("NativeFilter.xml")));
        if (action == "self-test") return "$ErrorActionPreference='Stop'\n" + core + "\n$script:NativeFilterTestTemplate=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('" + template + "'))\ntry {\n" + Resource("NativeFilterTests.ps1") + "\n" + """
        } catch {
          $allowed=@('directory','rule-shape','policy-scope','schema','initial','enable','policy-permission','disable','failed-enable','recovery-disable','remove','foreign-ledger','failed-remove','concurrency','locked-ledger')
          $stage=$(if($script:NativeTestStage -cin $allowed){'selftest-'+$script:NativeTestStage}else{'other'})
          [Console]::Out.WriteLine('EWP_FILTER_RESULT:'+(@{status='unavailable';desired=$false;configured=$false;stage=$stage;code=[int]$_.Exception.HResult}|ConvertTo-Json -Compress))
          exit 2
        }
        """;
        return """
        $ErrorActionPreference='Stop';Set-StrictMode -Version Latest
        $script:FilterStage='preflight'
        """ + "\n" + core + $$"""

        try {
          $template=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{{template}}'))
          $script:FilterStage='status-read'
          $result=$(if ('{{action}}' -eq 'status') {Get-FilterStatus} elseif ('{{action}}' -eq 'verify') {Assert-FilterAdministrator;Get-FilterStatus -RequirePolicy} else {Set-FilterState '{{action}}' $template})
          [Console]::Out.WriteLine('EWP_FILTER_RESULT:'+($result|ConvertTo-Json -Compress))
          exit 0
        } catch {
          $desired=$false
          try {$ledger=Read-FilterLedger (Get-FilterDirectory);if($ledger){$desired=$ledger.desired} } catch {}
          $stages=@('preflight','status-ledger','status-module','status-profiles','status-compiled','status-rule','status-policy','status-read','read-ledger','capabilities','remove-rule','compile-policy','deploy-policy','enable-rule','commit-enabled')
          $stage=$(if($script:FilterStage -cin $stages){$script:FilterStage}else{'other'})
          [Console]::Out.WriteLine('EWP_FILTER_RESULT:'+(@{status='unavailable';desired=$desired;configured=$false;stage=$stage;code=[int]$_.Exception.HResult}|ConvertTo-Json -Compress))
          exit 2
        }
        """;
    }
    internal static async Task<NativeFilterResult> Run(string action)
    {
        var start = new ProcessStartInfo(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.System), @"WindowsPowerShell\v1.0\powershell.exe"))
        { UseShellExecute = false, CreateNoWindow = true, RedirectStandardInput = true, RedirectStandardOutput = true, RedirectStandardError = true };
        foreach (string value in new[] { "-NoProfile", "-NonInteractive", "-Command", "[ScriptBlock]::Create([Console]::In.ReadToEnd()).Invoke()" }) start.ArgumentList.Add(value);
        // Module paths and commands inside the script are absolute/System32-qualified.
        foreach (string key in UnneededEnvironment) start.Environment.Remove(key);
        using var process = Process.Start(start) ?? throw new IOException();
        try
        {
            var stdout = process.StandardOutput.ReadToEndAsync(); var stderr = process.StandardError.ReadToEndAsync();
            await process.StandardInput.WriteAsync(Script(action)); process.StandardInput.Close();
            using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(110));
            await process.WaitForExitAsync(timeout.Token);
            string output = await stdout; _ = await stderr;
            return ParseResult(output, process.ExitCode);
        }
        catch
        {
            if (!process.HasExited) { process.Kill(entireProcessTree: true); await process.WaitForExitAsync(); }
            return NativeFilterResult.Unknown;
        }
    }
    internal static NativeFilterResult ParseResult(string output, int exitCode)
    {
        try
        {
            if (output.Length > 8192) return NativeFilterResult.Failed("powershell-result");
            string[] records = output.Split('\n').Where(line => line.StartsWith("EWP_FILTER_RESULT:", StringComparison.Ordinal)).ToArray();
            if (records.Length != 1) return NativeFilterResult.Failed("powershell-result", exitCode);
            var result = JsonSerializer.Deserialize<NativeFilterResult>(records[0]["EWP_FILTER_RESULT:".Length..].Trim()) ?? NativeFilterResult.Unknown;
            if (result.status is not ("configured" or "disabled" or "removed" or "needs-repair" or "policy-check-required" or "unavailable") ||
                result.configured != (result.status == "configured") || result.configured && !result.desired || result.status is "disabled" or "removed" && result.desired ||
                result.status == "policy-check-required" && (!result.desired || result.configured || !result.managed || result.stage != "policy-inventory" || result.code != -2147024891 || exitCode != 0) ||
                exitCode != 0 && result.Success) return NativeFilterResult.Unknown;
            return result;
        }
        catch (JsonException) { return NativeFilterResult.Failed("powershell-result", exitCode); }
    }
    internal static async Task<NativeFilterResult> Change(string action, Action? onAuthorized = null)
    {
        if (action is not ("enable" or "disable" or "remove" or "verify")) throw new InvalidDataException();
        if (!Administrator) return await Elevated(action, onAuthorized);
        onAuthorized?.Invoke();
        return await Run(action);
    }
    static async Task<NativeFilterResult> Elevated(string action, Action? onAuthorized)
    {
        string name = "ewp-filter-" + Guid.NewGuid().ToString("N");
        var sid = WindowsIdentity.GetCurrent().User ?? throw new UnauthorizedAccessException();
        var security = new PipeSecurity(); security.SetOwner(sid); security.SetAccessRuleProtection(true, false);
        security.AddAccessRule(new PipeAccessRule(sid, PipeAccessRights.FullControl, AccessControlType.Allow));
        using var pipe = NamedPipeServerStreamAcl.Create(name, PipeDirection.InOut, 1, PipeTransmissionMode.Byte,
            PipeOptions.Asynchronous | PipeOptions.FirstPipeInstance, 4096, 4096, security);
        var start = new ProcessStartInfo(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.System), @"WindowsPowerShell\v1.0\powershell.exe"))
        { UseShellExecute = true, Verb = "runas", WindowStyle = ProcessWindowStyle.Hidden };
        foreach (string value in new[] { "-NoProfile", "-NonInteractive", "-EncodedCommand", Convert.ToBase64String(Encoding.Unicode.GetBytes(ElevationBootstrap(name, Environment.ProcessId))) }) start.ArgumentList.Add(value);
        Process? worker;
        try { worker = await Task.Run(() => Process.Start(start)); }
        catch (Win32Exception error) when (error.NativeErrorCode == 1223) { return new("cancelled"); }
        catch (Exception error) { return NativeFilterResult.Failed("elevation", error.HResult); }
        string phase = "worker-connect";
        using (worker)
        {
            if (worker == null) return NativeFilterResult.Failed("elevation");
            using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(160));
            try
            {
                // Process.Start returned after consent. Never show applying-progress on UAC cancellation.
                onAuthorized?.Invoke();
                var connection = pipe.WaitForConnectionAsync(timeout.Token);
                if (await Task.WhenAny(connection, worker.WaitForExitAsync(timeout.Token)) != connection && !pipe.IsConnected) return NativeFilterResult.Failed(phase, worker.ExitCode);
                await connection;
                phase = "worker-peer";
                if (!GetNamedPipeClientProcessId(pipe.SafePipeHandle, out uint client) || !TrustedWorker(client, worker.Id)) throw new UnauthorizedAccessException();
                using var reader = new StreamReader(pipe, new UTF8Encoding(false), false, 4096, true);
                using var writer = new StreamWriter(pipe, new UTF8Encoding(false), 4096, true) { AutoFlush = true };
                phase = "worker-account";
                if (await reader.ReadLineAsync(timeout.Token) != sid.Value) throw new UnauthorizedAccessException();
                await writer.WriteLineAsync(action);
                phase = "worker-result";
                string result = await reader.ReadLineAsync(timeout.Token) ?? throw new IOException();
                if (result.Length > 8192) throw new InvalidDataException();
                phase = "worker-exit";
                await worker.WaitForExitAsync(timeout.Token);
                if (worker.ExitCode != 0) return NativeFilterResult.Failed(phase, worker.ExitCode);
                return JsonSerializer.Deserialize<NativeFilterResult>(result) ?? NativeFilterResult.Unknown;
            }
            catch (Exception error) { return NativeFilterResult.Failed(phase, error.HResult); }
        }
    }
    internal static string ElevationBootstrap(string pipe, int parent)
    {
        if (!Regex.IsMatch(pipe, @"^ewp-filter-[a-f0-9]{32}$") || parent <= 0) throw new InvalidDataException();
        string exe = "'" + Environment.ProcessPath!.Replace("'", "''") + "'";
        string clear = string.Join("\n", UnneededEnvironment.Select(key => "$start.EnvironmentVariables.Remove('" + key + "')"));
        return $$"""
        $ErrorActionPreference='Stop';$dir=$null;$created=$false;$code=2
        try {
          $dir=Join-Path ([Environment]::GetFolderPath('CommonProgramFiles')) ('EwP-filter-worker-'+[guid]::NewGuid().ToString('N'))
          $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetAccessRuleProtection($true,$false)
          $admin=[Security.Principal.SecurityIdentifier]::new('S-1-5-32-544');$acl.SetOwner($admin)
          foreach($sid in @($admin,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))){
            $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))
          }
          [IO.Directory]::CreateDirectory($dir,$acl)|Out-Null;$created=$true
          $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName={{exe}}
          $start.Arguments='--network-filter-worker --pipe {{pipe}} --parent {{parent}}';$start.UseShellExecute=$false
          {{clear}}
          $start.EnvironmentVariables['DOTNET_BUNDLE_EXTRACT_BASE_DIR']=$dir
          $p=[Diagnostics.Process]::Start($start);$p.WaitForExit();$code=$p.ExitCode
        } catch {$code=2}
        finally {if($created){try{[IO.Directory]::Delete($dir,$true)}catch{} } }
        exit $code
        """;
    }
    internal static async Task<int> Worker(string name, int parent)
    {
        try
        {
            if (!Administrator || !Regex.IsMatch(name, @"^ewp-filter-[a-f0-9]{32}$") || parent <= 0) return 2;
            using var pipe = new NamedPipeClientStream(".", name, PipeDirection.InOut, PipeOptions.Asynchronous);
            using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(40)); await pipe.ConnectAsync(timeout.Token);
            if (!GetNamedPipeServerProcessId(pipe.SafePipeHandle, out uint server) || server != parent || !SameExecutableAndUser(server)) return 2;
            string extraction = Environment.GetEnvironmentVariable("DOTNET_BUNDLE_EXTRACT_BASE_DIR") ?? "";
            string prefix = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonProgramFiles), "EwP-filter-worker-");
            if (!Path.GetFullPath(extraction).StartsWith(prefix, StringComparison.OrdinalIgnoreCase) ||
                !Guid.TryParseExact(Path.GetFileName(extraction)["EwP-filter-worker-".Length..], "N", out Guid extractionId)) return 2;
            var extractionAcl = new DirectoryInfo(extraction).GetAccessControl();
            var admin = new SecurityIdentifier(WellKnownSidType.BuiltinAdministratorsSid, null);
            var system = new SecurityIdentifier(WellKnownSidType.LocalSystemSid, null);
            if (!extractionAcl.AreAccessRulesProtected || !admin.Equals(extractionAcl.GetOwner(typeof(SecurityIdentifier))) ||
                (File.GetAttributes(extraction) & FileAttributes.ReparsePoint) != 0) return 2;
            foreach (FileSystemAccessRule rule in extractionAcl.GetAccessRules(true, true, typeof(SecurityIdentifier)))
                if (rule.AccessControlType == AccessControlType.Allow && !admin.Equals(rule.IdentityReference) && !system.Equals(rule.IdentityReference)) return 2;
            using var reader = new StreamReader(pipe, new UTF8Encoding(false), false, 4096, true);
            using var writer = new StreamWriter(pipe, new UTF8Encoding(false), 4096, true) { AutoFlush = true };
            await writer.WriteLineAsync(WindowsIdentity.GetCurrent().User!.Value);
            string? action = await reader.ReadLineAsync(timeout.Token);
            if (action is not ("enable" or "disable" or "remove" or "verify")) return 2;
            NativeFilterResult result = await Run(action);
            await writer.WriteLineAsync(JsonSerializer.Serialize(result));
            return result.Success ? 0 : 2;
        }
        catch { return 2; }
    }
    static bool SameExecutableAndUser(uint pid)
    {
        using var process = new SafeFileHandle(OpenProcess(0x1000, false, pid), true);
        if (process.IsInvalid) return false;
        var path = new StringBuilder(32768); uint size = (uint)path.Capacity;
        if (!QueryFullProcessImageName(process, 0, path, ref size) ||
            !string.Equals(Path.GetFullPath(path.ToString()), Path.GetFullPath(Environment.ProcessPath!), StringComparison.OrdinalIgnoreCase) ||
            !OpenProcessToken(process, 8, out SafeAccessTokenHandle token)) return false;
        using (token)
        using (var identity = new WindowsIdentity(token.DangerousGetHandle()))
            return identity.User is SecurityIdentifier user && WindowsIdentity.GetCurrent().User!.Equals(user);
    }
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool OpenProcessToken(SafeFileHandle process, uint access, out SafeAccessTokenHandle token);
    static bool TrustedWorker(uint pid, int parent)
    {
        using var snapshot = new SafeFileHandle(CreateToolhelp32Snapshot(2, 0), true);
        if (snapshot.IsInvalid) return false;
        var entry = new ProcessEntry { Size = (uint)Marshal.SizeOf<ProcessEntry>(), Executable = "" };
        bool found = false;
        if (Process32First(snapshot, ref entry)) do
        {
            if (entry.Pid == pid) { found = entry.Parent == parent; break; }
        } while (Process32Next(snapshot, ref entry));
        if (!found) return false;
        using var process = new SafeFileHandle(OpenProcess(0x1000, false, pid), true);
        if (process.IsInvalid) return false;
        var path = new StringBuilder(32768); uint size = (uint)path.Capacity;
        return QueryFullProcessImageName(process, 0, path, ref size) &&
            string.Equals(Path.GetFullPath(path.ToString()), Path.GetFullPath(Environment.ProcessPath!), StringComparison.OrdinalIgnoreCase);
    }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    struct ProcessEntry
    {
        public uint Size, Usage, Pid;
        public IntPtr Heap;
        public uint Module, Threads, Parent;
        public int Priority;
        public uint Flags;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string Executable;
    }
    [DllImport("kernel32.dll", SetLastError = true)] static extern IntPtr CreateToolhelp32Snapshot(uint flags, uint pid);
    [DllImport("kernel32.dll", EntryPoint = "Process32FirstW", CharSet = CharSet.Unicode)] static extern bool Process32First(SafeFileHandle snapshot, ref ProcessEntry entry);
    [DllImport("kernel32.dll", EntryPoint = "Process32NextW", CharSet = CharSet.Unicode)] static extern bool Process32Next(SafeFileHandle snapshot, ref ProcessEntry entry);
    [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(uint access, bool inherit, uint pid);
    [DllImport("kernel32.dll", EntryPoint = "QueryFullProcessImageNameW", CharSet = CharSet.Unicode)] static extern bool QueryFullProcessImageName(SafeFileHandle process, uint flags, StringBuilder name, ref uint size);
    [DllImport("kernel32.dll", SetLastError = true)] static extern bool GetNamedPipeClientProcessId(SafePipeHandle pipe, out uint pid);
    [DllImport("kernel32.dll", SetLastError = true)] static extern bool GetNamedPipeServerProcessId(SafePipeHandle pipe, out uint pid);
}
