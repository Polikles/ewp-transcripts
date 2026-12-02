// Read ONLY the trial's own Windows security attribute. No credentials/token dump.
using System;
using System.Runtime.InteropServices;
namespace EwP.AppId
{
    public sealed class MarkerResult
    {
        public string Status = "UNREAD";
        public int ErrorCode;
        public bool Present, ValueMatches, Disabled;
        public uint MarkerFlags;
    }
    public static class MarkerReader
    {
        [DllImport("kernel32.dll", SetLastError = true)] static extern IntPtr OpenProcess(uint rights, bool inherit, int id);
        [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr handle);
        [DllImport("advapi32.dll", SetLastError = true)] static extern bool OpenProcessToken(IntPtr process, uint rights, out IntPtr token);
        [DllImport("advapi32.dll", SetLastError = true)] static extern bool GetTokenInformation(IntPtr token, int kind, IntPtr data, uint length, out uint required);
        static void Bound(IntPtr start, int length, IntPtr pointer, int bytes)
        {
            long first = start.ToInt64(), value = pointer.ToInt64();
            if (bytes < 0 || value < first || value - first > length || bytes > length - (value - first)) throw new ArgumentException("Attribute buffer bounds");
        }
        static string Unicode(IntPtr start, int length, IntPtr value)
        {
            Bound(start, length, value, 16);
            int bytes = (ushort)Marshal.ReadInt16(value);
            int maximum = (ushort)Marshal.ReadInt16(value, 2);
            IntPtr data = Marshal.ReadIntPtr(value, 8);
            if ((bytes & 1) != 0 || maximum < bytes || bytes > 2048) throw new ArgumentException("Attribute string bounds");
            if (bytes == 0) return "";
            Bound(start, length, data, bytes);
            return Marshal.PtrToStringUni(data, bytes / 2);
        }
        public static MarkerResult Decode(IntPtr start, int length, string marker)
        {
            if (IntPtr.Size != 8 || length < 16 || length > 1024 * 1024 || marker == null || marker.Length > 120 || !(marker.StartsWith("POLICYAPPID://EwP-F11-Trial-", StringComparison.Ordinal) || marker.StartsWith("POLICYAPPID://EwP.F11.Filter.", StringComparison.Ordinal))) throw new ArgumentException("Trial attribute scope");
            Bound(start, length, start, 16);
            if (Marshal.ReadInt16(start) != 1) throw new ArgumentException("Unsupported attribute version");
            int count = Marshal.ReadInt32(start, 4);
            if (count < 0 || count > 256) throw new ArgumentException("Attribute count bounds");
            MarkerResult result = new MarkerResult(); result.Status = "READ";
            if (count == 0) return result;
            IntPtr attributes = Marshal.ReadIntPtr(start, 8);
            Bound(start, length, attributes, checked(count * 40));
            for (int i = 0; i < count; ++i)
            {
                IntPtr attribute = IntPtr.Add(attributes, i * 40);
                string name = Unicode(start, length, attribute);
                if (!String.Equals(name, marker, StringComparison.OrdinalIgnoreCase)) continue;
                if (result.Present) throw new ArgumentException("Duplicate trial attribute");
                result.Present = true;
                result.MarkerFlags = unchecked((uint)Marshal.ReadInt32(attribute, 20));
                result.Disabled = (result.MarkerFlags & 0x10) != 0;
                int values = Marshal.ReadInt32(attribute, 24);
                if (Marshal.ReadInt16(attribute, 16) != 3 || values != 1) { result.Status = "UNSUPPORTED_MARKER"; continue; }
                IntPtr strings = Marshal.ReadIntPtr(attribute, 32);
                result.ValueMatches = Unicode(start, length, strings) == "BrowserOnly";
            }
            return result;
        }
        public static MarkerResult Read(int id, string marker)
        {
            MarkerResult result = new MarkerResult();
            IntPtr process = OpenProcess(0x1000, false, id), token = IntPtr.Zero, data = IntPtr.Zero;
            if (process == IntPtr.Zero) { result.Status = "ERROR"; result.ErrorCode = Marshal.GetLastWin32Error(); return result; }
            try
            {
                if (!OpenProcessToken(process, 8, out token)) { result.Status = "ERROR"; result.ErrorCode = Marshal.GetLastWin32Error(); return result; }
                uint required;
                bool unexpected = GetTokenInformation(token, 39, IntPtr.Zero, 0, out required);
                int code = Marshal.GetLastWin32Error();
                if (unexpected || code != 122 || required < 16 || required > 1024 * 1024) { result.Status = "ERROR"; result.ErrorCode = code; return result; }
                data = Marshal.AllocHGlobal((int)required); uint written;
                if (!GetTokenInformation(token, 39, data, required, out written)) { result.Status = "ERROR"; result.ErrorCode = Marshal.GetLastWin32Error(); return result; }
                return Decode(data, checked((int)written), marker);
            }
            finally { if (data != IntPtr.Zero) Marshal.FreeHGlobal(data); if (token != IntPtr.Zero) CloseHandle(token); CloseHandle(process); }
        }
        public static bool IsElevated(int id)
        {
            IntPtr process = OpenProcess(0x1000, false, id), token = IntPtr.Zero, data = Marshal.AllocHGlobal(4);
            try
            {
                uint written;
                if (process == IntPtr.Zero || !OpenProcessToken(process, 8, out token) || !GetTokenInformation(token, 20, data, 4, out written) || written != 4) throw new InvalidOperationException("Elevation query failed");
                return Marshal.ReadInt32(data) != 0;
            }
            finally { Marshal.FreeHGlobal(data); if (token != IntPtr.Zero) CloseHandle(token); if (process != IntPtr.Zero) CloseHandle(process); }
        }
    }
}
