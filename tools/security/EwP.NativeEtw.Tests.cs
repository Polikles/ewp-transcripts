// In-process fake API: checks the actual unmanaged descriptor, never calls Windows ETW.
namespace EwP.F11
{
    public sealed class FakeApi : IEtwApi
    {
        public int Starts, Enables, Stops;
        public uint StartResult, EnableResult, StopResult;
        public bool BadFilter;
        public bool ExpectMetadataFilter;
        string ownedName;
        public uint Start(out ulong handle, string name, System.IntPtr properties)
        {
            Starts++; ownedName = name; handle = 123;
            Properties p = (Properties)System.Runtime.InteropServices.Marshal.PtrToStructure(properties, typeof(Properties));
            if (p.MaximumFileSize != 64 || p.LogFileMode != 2 || p.EnableFlags != 0 || p.Wnode.Flags != 0x20000)
                throw new System.Exception("Unexpected trace scope/bounds");
            return StartResult;
        }
        public uint Enable(ulong handle, ref System.Guid provider, ref EnableParameters parameters)
        {
            Enables++;
            if (handle != 123 || parameters.Version != 2 || parameters.FilterDescCount != (ExpectMetadataFilter ? 2 : 1) || parameters.EnableFilterDesc == System.IntPtr.Zero)
                BadFilter = true;
            else
            {
                Filter f = (Filter)System.Runtime.InteropServices.Marshal.PtrToStructure(parameters.EnableFilterDesc, typeof(Filter));
                if (f.Type != 0x80000004 || f.Size != 4 || f.Ptr == 0 ||
                    System.Runtime.InteropServices.Marshal.ReadInt32(new System.IntPtr((long)f.Ptr)) != 4321) BadFilter = true;
                if (ExpectMetadataFilter)
                {
                    Filter e = (Filter)System.Runtime.InteropServices.Marshal.PtrToStructure(System.IntPtr.Add(parameters.EnableFilterDesc, 16), typeof(Filter));
                    System.IntPtr data = new System.IntPtr((long)e.Ptr);
                    ushort[] expected = { 101, 103, 104, 203, 305 };
                    if (e.Type != 0x80000200 || e.Size != 14 || System.Runtime.InteropServices.Marshal.ReadByte(data, 0) != 1 ||
                        System.Runtime.InteropServices.Marshal.ReadByte(data, 1) != 0 || System.Runtime.InteropServices.Marshal.ReadInt16(data, 2) != 5) BadFilter = true;
                    for (int i = 0; i < expected.Length; ++i)
                        if (System.Runtime.InteropServices.Marshal.ReadInt16(data, 4 + 2 * i) != expected[i]) BadFilter = true;
                }
            }
            return EnableResult;
        }
        public uint Stop(ulong handle, string name, System.IntPtr properties)
        {
            Stops++;
            if (handle != 123 || name != ownedName) throw new System.Exception("Foreign session stop");
            return StopResult;
        }
    }
    public static class ControllerTests
    {
        static void Check(bool value) { if (!value) throw new System.Exception("Synthetic controller assertion"); }
        static Controller New(FakeApi api)
        { return new Controller("EwP-F11-Native-" + System.Guid.NewGuid().ToString("N"), "synthetic.etl", api); }
        public static void Run()
        {
            Check(System.Runtime.InteropServices.Marshal.SizeOf(typeof(Properties)) == 120);
            Check(System.Runtime.InteropServices.Marshal.SizeOf(typeof(Filter)) == 16);
            Check(System.Runtime.InteropServices.Marshal.SizeOf(typeof(EnableParameters)) == 48);
            FakeApi good = new FakeApi(); Controller c = New(good); c.Start(); c.Enable(System.Guid.NewGuid(), 4321);
            Check(!good.BadFilter && good.Enables == 1); Check(c.Stop()); Check(c.Stop()); c.Dispose(); Check(good.Stops == 1);
            FakeApi unsupported = new FakeApi(); unsupported.EnableResult = 87; c = New(unsupported); c.Start();
            bool failed = false;
            try { c.Enable(System.Guid.NewGuid(), 4321); } catch (System.InvalidOperationException) { failed = true; }
            Check(failed && unsupported.Enables == 1 && !unsupported.BadFilter && c.LastCode == 87);
            Check(c.Stop()); c.Dispose(); // No filterless retry.
            FakeApi collision = new FakeApi(); collision.StartResult = 183; c = New(collision); failed = false;
            try { c.Start(); } catch (System.InvalidOperationException) { failed = true; }
            Check(failed && c.Stop() && collision.Stops == 0); c.Dispose(); // Never stop an existing foreign session.
            FakeApi stopFailure = new FakeApi(); stopFailure.StopResult = 5; c = New(stopFailure); c.Start();
            Check(!c.Stop() && c.LastCode == 5); failed = false;
            try { c.Dispose(); } catch (System.InvalidOperationException) { failed = true; }
            Check(failed); stopFailure.StopResult = 4201; Check(c.Stop()); c.Dispose();
            FakeApi invalid = new FakeApi(); c = New(invalid); c.Start(); failed = false;
            try { c.Enable(System.Guid.NewGuid(), 0); } catch (System.ArgumentException) { failed = true; }
            Check(failed && invalid.Enables == 0); Check(c.Stop()); c.Dispose();
            FakeApi metadata = new FakeApi(); metadata.ExpectMetadataFilter = true;
            c = New(metadata); c.Start(); c.EnableMetadataOnly(System.Guid.NewGuid(), 4321);
            Check(!metadata.BadFilter && metadata.Enables == 1); Check(c.Stop()); c.Dispose();
            metadata = new FakeApi(); metadata.ExpectMetadataFilter = true; metadata.EnableResult = 87;
            c = New(metadata); c.Start(); failed = false;
            try { c.EnableMetadataOnly(System.Guid.NewGuid(), 4321); } catch (System.InvalidOperationException) { failed = true; }
            Check(failed && !metadata.BadFilter && metadata.Enables == 1); Check(c.Stop()); c.Dispose();
        }
    }
}
