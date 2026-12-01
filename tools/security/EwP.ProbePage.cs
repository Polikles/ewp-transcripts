// Synthetic loopback origin shared by all cases so localStorage retention is measurable.
using System;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading.Tasks;
namespace EwP.F11Probe
{
    public sealed class PageServer : IDisposable
    {
        readonly TcpListener listener = new TcpListener(IPAddress.Loopback, 0);
        volatile bool stopped;
        public int Port { get; private set; }
        public PageServer()
        {
            listener.Start(); Port = ((IPEndPoint)listener.LocalEndpoint).Port;
            Task.Run((Func<Task>)Serve);
        }
        async Task Serve()
        {
            while (!stopped)
            {
                try
                {
                    using (TcpClient client = await listener.AcceptTcpClientAsync())
                    {
                        client.ReceiveTimeout = 3000; client.SendTimeout = 3000;
                        using (NetworkStream stream = client.GetStream())
                        {
                            byte[] request = new byte[4096]; int used = 0;
                            string input = "";
                            while (used < request.Length && input.IndexOf("\r\n\r\n", StringComparison.Ordinal) < 0)
                            {
                                int count = stream.Read(request, used, request.Length - used); if (count == 0) break;
                                used += count; input = Encoding.ASCII.GetString(request, 0, used);
                            }
                            string first = input.Split(new string[] { "\r\n" }, StringSplitOptions.None)[0];
                            bool secretMode = first != null && first.StartsWith("GET /?mode=private HTTP/", StringComparison.Ordinal);
                            bool regular = first != null && first.StartsWith("GET /?mode=regular HTTP/", StringComparison.Ordinal);
                            string body = regular || secretMode ? Html(secretMode) : "Unknown synthetic resource";
                            byte[] data = Encoding.UTF8.GetBytes(body);
                            string header = "HTTP/1.1 " + (regular || secretMode ? "200 OK" : "404 Not Found") + "\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-store\r\nConnection: close\r\nContent-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'\r\nContent-Length: " + data.Length + "\r\n\r\n";
                            byte[] head = Encoding.ASCII.GetBytes(header);
                            await stream.WriteAsync(head, 0, head.Length); await stream.WriteAsync(data, 0, data.Length);
                        }
                    }
                }
                catch (Exception) { if (stopped) return; }
            }
        }
        static string Html(bool secretMode)
        {
            return @"<!doctype html><meta charset='utf-8'><title>EwP synthetic privacy probe</title>
<style>body{background:#10232d;color:#eef3f7;font:20px Segoe UI;padding:24px}textarea{width:90%;height:90px}</style>
<h2>EwP: synthetic WebView2 test</h2><p>No application files or API keys are loaded.</p>
<textarea>Editing and browser storage canary only.</textarea><p id='status'>Checking storage...</p>
<script>let before=null,after=null,works=false;
try{before=localStorage.getItem('ewp-f11-canary');localStorage.setItem('ewp-f11-canary','MARKER');after=localStorage.getItem('ewp-f11-canary');works=after==='MARKER';}catch(e){}
document.getElementById('status').textContent='Storage check complete. Leave this window open.';
chrome.webview.postMessage({kind:'synthetic-ready',before:before,after:after,works:works});</script>".Replace("MARKER", secretMode ? "private-marker" : "regular-marker");
        }
        public void Dispose() { stopped = true; listener.Stop(); }
    }
}
