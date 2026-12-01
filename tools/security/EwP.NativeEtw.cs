// Diagnostic-only ETW controller. Compatible with Windows PowerShell 5.1 Add-Type.
using System;
using System.Runtime.InteropServices;

namespace EwP.F11
{
    [StructLayout(LayoutKind.Sequential)]
    public struct Wnode
    {
        public uint BufferSize, ProviderId;
        public ulong HistoricalContext;
        public long TimeStamp;
        public Guid Guid;
        public uint ClientContext, Flags;
    }
    [StructLayout(LayoutKind.Sequential)]
    public struct Properties
    {
        public Wnode Wnode;
        public uint BufferSize, MinimumBuffers, MaximumBuffers, MaximumFileSize;
        public uint LogFileMode, FlushTimer, EnableFlags, AgeLimit;
        public uint NumberOfBuffers, FreeBuffers, EventsLost, BuffersWritten;
        public uint LogBuffersLost, RealTimeBuffersLost;
        public IntPtr LoggerThreadId;
        public uint LogFileNameOffset, LoggerNameOffset;
    }
    [StructLayout(LayoutKind.Sequential)]
    public struct Filter
    {
        public ulong Ptr;
        public uint Size, Type;
    }
    [StructLayout(LayoutKind.Sequential)]
    public struct EnableParameters
    {
        public uint Version, EnableProperty, ControlFlags;
        public Guid SourceId;
        public IntPtr EnableFilterDesc;
        public uint FilterDescCount;
    }
    public interface IEtwApi
    {
        uint Start(out ulong handle, string name, IntPtr properties);
        uint Enable(ulong handle, ref Guid provider, ref EnableParameters parameters);
        uint Stop(ulong handle, string name, IntPtr properties);
    }
    public sealed class WindowsEtwApi : IEtwApi
    {
        [DllImport("kernel32.dll", SetLastError = true)]
        static extern IntPtr OpenProcess(uint access, bool inherit, int processId);
        [DllImport("kernel32.dll")]
        static extern bool CloseHandle(IntPtr handle);
        [DllImport("advapi32.dll", SetLastError = true)]
        static extern bool OpenProcessToken(IntPtr process, uint access, out IntPtr token);
        [DllImport("advapi32.dll", SetLastError = true)]
        static extern bool GetTokenInformation(IntPtr token, int informationClass, out int elevation, int size, out int returned);
        public static bool ProcessIsElevated(int processId)
        {
            IntPtr process = OpenProcess(0x1000, false, processId); // QUERY_LIMITED_INFORMATION
            IntPtr token = IntPtr.Zero;
            try
            {
                int elevation, returned;
                if (process == IntPtr.Zero || !OpenProcessToken(process, 8, out token) ||
                    !GetTokenInformation(token, 20, out elevation, 4, out returned))
                    throw new InvalidOperationException("Cannot verify application token");
                return elevation != 0;
            }
            finally { if (token != IntPtr.Zero) CloseHandle(token); if (process != IntPtr.Zero) CloseHandle(process); }
        }
        [DllImport("advapi32.dll", CharSet = CharSet.Unicode, ExactSpelling = true)]
        static extern uint StartTraceW(out ulong handle, string name, IntPtr properties);
        [DllImport("advapi32.dll", ExactSpelling = true)]
        static extern uint EnableTraceEx2(ulong handle, ref Guid provider, uint controlCode,
            byte level, ulong anyKeyword, ulong allKeyword, uint timeout, ref EnableParameters parameters);
        [DllImport("advapi32.dll", CharSet = CharSet.Unicode, ExactSpelling = true)]
        static extern uint ControlTraceW(ulong handle, string name, IntPtr properties, uint controlCode);
        public uint Start(out ulong handle, string name, IntPtr properties)
        { return StartTraceW(out handle, name, properties); }
        public uint Enable(ulong handle, ref Guid provider, ref EnableParameters parameters)
        { return EnableTraceEx2(handle, ref provider, 1, 5, UInt64.MaxValue, 0, 5000, ref parameters); }
        public uint Stop(ulong handle, string name, IntPtr properties)
        { return ControlTraceW(handle, name, properties, 1); }
    }
    public sealed class Controller : IDisposable
    {
        readonly IEtwApi api;
        readonly string name;
        IntPtr properties;
        ulong handle;
        bool running;
        public uint LastCode { get; private set; }
        public uint EventsLost { get; private set; }
        public uint BuffersLost { get; private set; }
        public uint BuffersWritten { get; private set; }
        public Controller(string sessionName, string file, IEtwApi backend)
        {
            if (IntPtr.Size != 8 || sessionName == null || !sessionName.StartsWith("EwP-F11-Native-", StringComparison.Ordinal)
                || !Guid.TryParseExact(sessionName.Substring(15), "N", out ignoredGuid))
                throw new ArgumentException("Invalid owned x64 session");
            api = backend; name = sessionName;
            int fixedSize = Marshal.SizeOf(typeof(Properties));
            int nameSize = (name.Length + 1) * 2;
            int fileSize = (file.Length + 1) * 2;
            properties = Marshal.AllocHGlobal(fixedSize + nameSize + fileSize);
            for (int i = 0; i < fixedSize + nameSize + fileSize; ++i) Marshal.WriteByte(properties, i, 0);
            Properties p = new Properties();
            p.Wnode.BufferSize = (uint)(fixedSize + nameSize + fileSize);
            p.Wnode.Flags = 0x20000; // WNODE_FLAG_TRACED_GUID
            p.Wnode.ClientContext = 1;
            p.Wnode.Guid = Guid.NewGuid();
            p.BufferSize = 64; p.MinimumBuffers = 4; p.MaximumBuffers = 16;
            p.MaximumFileSize = 64; p.LogFileMode = 2; p.FlushTimer = 1; // circular 64 MiB
            p.LoggerNameOffset = (uint)fixedSize;
            p.LogFileNameOffset = (uint)(fixedSize + nameSize);
            Marshal.StructureToPtr(p, properties, false);
            Marshal.Copy((name + "\0").ToCharArray(), 0, IntPtr.Add(properties, fixedSize), name.Length + 1);
            Marshal.Copy((file + "\0").ToCharArray(), 0, IntPtr.Add(properties, fixedSize + nameSize), file.Length + 1);
        }
        Guid ignoredGuid;
        public void Start()
        {
            if (running || properties == IntPtr.Zero) throw new InvalidOperationException("Invalid session state");
            LastCode = api.Start(out handle, name, properties);
            if (LastCode != 0) throw new InvalidOperationException("ETW start failed");
            running = true;
        }
        public void Enable(Guid provider, int processId)
        { EnableFiltered(provider, processId, null); }
        public void EnableMetadataOnly(Guid provider, int processId)
        {
            // Deliberately excludes request/response-header and UsageLog events (210/211/1057).
            EnableFiltered(provider, processId, new ushort[] { 101, 103, 104, 203, 305 });
        }
        void EnableFiltered(Guid provider, int processId, ushort[] eventIds)
        {
            if (!running || provider == Guid.Empty || processId <= 0) throw new ArgumentException("Invalid PID scope");
            IntPtr pid = Marshal.AllocHGlobal(4);
            int filterSize = Marshal.SizeOf(typeof(Filter));
            IntPtr descriptor = Marshal.AllocHGlobal(filterSize * (eventIds == null ? 1 : 2));
            IntPtr events = IntPtr.Zero;
            try
            {
                Marshal.WriteInt32(pid, processId);
                Filter f = new Filter();
                f.Ptr = (ulong)pid.ToInt64(); f.Size = 4; f.Type = 0x80000004;
                Marshal.StructureToPtr(f, descriptor, false);
                EnableParameters p = new EnableParameters();
                p.Version = 2; p.EnableFilterDesc = descriptor; p.FilterDescCount = 1;
                if (eventIds != null)
                {
                    int size = 4 + 2 * eventIds.Length;
                    events = Marshal.AllocHGlobal(size);
                    Marshal.WriteByte(events, 0, 1); // FilterIn, not an exclusion list.
                    Marshal.WriteByte(events, 1, 0);
                    Marshal.WriteInt16(events, 2, (short)eventIds.Length);
                    for (int i = 0; i < eventIds.Length; ++i) Marshal.WriteInt16(events, 4 + 2 * i, (short)eventIds[i]);
                    Filter ef = new Filter(); ef.Ptr = (ulong)events.ToInt64(); ef.Size = (uint)size; ef.Type = 0x80000200;
                    Marshal.StructureToPtr(ef, IntPtr.Add(descriptor, filterSize), false);
                    p.FilterDescCount = 2;
                }
                LastCode = api.Enable(handle, ref provider, ref p);
                if (LastCode != 0) throw new InvalidOperationException("PID-filtered ETW enable failed; no fallback");
            }
            finally { if (events != IntPtr.Zero) Marshal.FreeHGlobal(events); Marshal.FreeHGlobal(descriptor); Marshal.FreeHGlobal(pid); }
        }
        public bool Stop()
        {
            if (!running) return true;
            LastCode = api.Stop(handle, name, properties);
            Properties p = (Properties)Marshal.PtrToStructure(properties, typeof(Properties));
            EventsLost = p.EventsLost; BuffersLost = p.LogBuffersLost + p.RealTimeBuffersLost; BuffersWritten = p.BuffersWritten;
            if (LastCode == 0 || LastCode == 4201) running = false;
            return !running;
        }
        public void Dispose()
        {
            // Caller only disposes after confirmed Stop; an external watchdog remains on failure.
            if (running) throw new InvalidOperationException("Stop owned session before disposing");
            if (properties != IntPtr.Zero) { Marshal.FreeHGlobal(properties); properties = IntPtr.Zero; }
        }
    }
}
