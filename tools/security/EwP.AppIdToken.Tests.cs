namespace EwP.AppId
{
    public static class MarkerTests
    {
        static void Check(bool value) { if (!value) throw new System.InvalidOperationException("Synthetic marker check"); }
        static void Text(System.IntPtr buffer, int descriptor, int offset, string value)
        {
            byte[] bytes = System.Text.Encoding.Unicode.GetBytes(value);
            System.Runtime.InteropServices.Marshal.Copy(bytes, 0, System.IntPtr.Add(buffer, offset), bytes.Length);
            System.Runtime.InteropServices.Marshal.WriteInt16(buffer, descriptor, (short)bytes.Length);
            System.Runtime.InteropServices.Marshal.WriteInt16(buffer, descriptor + 2, (short)bytes.Length);
            System.Runtime.InteropServices.Marshal.WriteIntPtr(buffer, descriptor + 8, System.IntPtr.Add(buffer, offset));
        }
        public static void Run()
        {
            System.IntPtr buffer = System.Runtime.InteropServices.Marshal.AllocHGlobal(4096);
            try
            {
                System.Runtime.InteropServices.Marshal.Copy(new byte[4096], 0, buffer, 4096);
                System.Runtime.InteropServices.Marshal.WriteInt16(buffer, 1);
                System.Runtime.InteropServices.Marshal.WriteInt32(buffer, 4, 2);
                System.Runtime.InteropServices.Marshal.WriteIntPtr(buffer, 8, System.IntPtr.Add(buffer, 16));
                Text(buffer, 16, 200, "CANARY-OTHER");
                string marker = "POLICYAPPID://EwP-F11-Trial-00000000000000000000000000000001";
                Text(buffer, 56, 400, marker);
                System.Runtime.InteropServices.Marshal.WriteInt16(buffer, 72, 3);
                System.Runtime.InteropServices.Marshal.WriteInt32(buffer, 80, 1);
                System.Runtime.InteropServices.Marshal.WriteIntPtr(buffer, 88, System.IntPtr.Add(buffer, 96));
                Text(buffer, 96, 700, "BrowserOnly");
                MarkerResult value = MarkerReader.Decode(buffer, 4096, marker);
                Check(value.Status == "READ" && value.Present && value.ValueMatches && !value.Disabled);
                Check(!MarkerReader.Decode(buffer, 4096, marker + "X").Present);
                string filterMarker = "POLICYAPPID://EwP.F11.Filter.00000000000000000000000000000001";
                Text(buffer, 56, 400, filterMarker);
                Check(MarkerReader.Decode(buffer, 4096, filterMarker).ValueMatches);
                Text(buffer, 56, 400, marker);
                System.Runtime.InteropServices.Marshal.WriteInt32(buffer, 76, 0x10);
                Check(MarkerReader.Decode(buffer, 4096, marker).Disabled);
                System.Runtime.InteropServices.Marshal.WriteInt16(buffer, 72, 2);
                Check(MarkerReader.Decode(buffer, 4096, marker).Status == "UNSUPPORTED_MARKER");
                bool failed = false;
                try { MarkerReader.Decode(buffer, 32, marker); } catch (System.ArgumentException) { failed = true; }
                Check(failed);
                System.Runtime.InteropServices.Marshal.WriteInt16(buffer, 2);
                failed = false; try { MarkerReader.Decode(buffer, 4096, marker); } catch (System.ArgumentException) { failed = true; } Check(failed);
            }
            finally { System.Runtime.InteropServices.Marshal.FreeHGlobal(buffer); }
        }
    }
}
