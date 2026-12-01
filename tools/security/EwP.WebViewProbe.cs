// Diagnostic WPF/.NET Framework host, using the same pinned WebView2 SDK/Core options.
// It never starts EwP/Python, opens a real workspace, reads credentials or uses cloud ASR.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Web.Script.Serialization;
using System.Windows;
using System.Windows.Threading;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.Wpf;
namespace EwP.F11Probe
{
    public static class WindowRunner
    {
        public static void Run(string caseDirectory, string profileDirectory, bool privateMode, int port)
        {
            Window window = new Window { Title = "EwP F11 hardening: " + (privateMode ? "InPrivate" : "regular"), Width = 760, Height = 470 };
            WebView2 view = new WebView2(); window.Content = view;
            window.Background = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(16, 35, 45));
            view.DefaultBackgroundColor = System.Drawing.Color.FromArgb(255, 16, 35, 45);
            Dictionary<string, object> report = new Dictionary<string, object>();
            report["schema"] = "ewp-f11-probe-v1"; report["status"] = "STARTING";
            report["hostPid"] = Process.GetCurrentProcess().Id;
            report["hostBirthUtc"] = Process.GetCurrentProcess().StartTime.ToUniversalTime().ToString("o");
            report["requestedPrivate"] = privateMode; report["pageReady"] = false;
            string origin = "http://127.0.0.1:" + port;
            Action save = delegate {
                string path = Path.Combine(caseDirectory, "probe.json");
                string temporary = path + ".tmp";
                File.WriteAllText(temporary, new JavaScriptSerializer().Serialize(report));
                // Same-user private fixture; reader retries partial/missing interval.
                if (File.Exists(path)) File.Delete(path); File.Move(temporary, path);
            };
            DispatcherTimer timer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(250) };
            Stopwatch lifetime = Stopwatch.StartNew(); bool navigating = false;
            timer.Tick += delegate {
                if (lifetime.Elapsed.TotalSeconds > 120 || File.Exists(Path.Combine(caseDirectory, "close.request"))) window.Close();
                if (!navigating && view.CoreWebView2 != null && File.Exists(Path.Combine(caseDirectory, "enabled.json")))
                {
                    navigating = true; view.CoreWebView2.Navigate(origin + "/?mode=" + (privateMode ? "private" : "regular"));
                }
            };
            window.Closed += delegate { timer.Stop(); view.Dispose(); };
            window.Loaded += async delegate {
                try
                {
                    var privacy = new CoreWebView2EnvironmentOptions { IsCustomCrashReportingEnabled = true, AllowSingleSignOnUsingOSPrimaryAccount = false };
                    var environment = await CoreWebView2Environment.CreateAsync(null, profileDirectory, privacy);
                    var options = environment.CreateCoreWebView2ControllerOptions();
                    options.IsInPrivateModeEnabled = privateMode;
                    await view.EnsureCoreWebView2Async(environment, options);
                    var core = view.CoreWebView2;
                    core.Settings.AreHostObjectsAllowed = false; core.Settings.AreDevToolsEnabled = false;
                    core.Settings.AreBrowserAcceleratorKeysEnabled = false; core.Settings.IsWebMessageEnabled = true;
                    core.Settings.IsPasswordAutosaveEnabled = false; core.Settings.IsGeneralAutofillEnabled = false;
                    core.Settings.IsReputationCheckingRequired = false;
                    core.NavigationStarting += delegate(object sender, CoreWebView2NavigationStartingEventArgs e) {
                        if (!e.Uri.StartsWith(origin + "/?mode=", StringComparison.Ordinal)) e.Cancel = true;
                    };
                    core.NewWindowRequested += delegate(object sender, CoreWebView2NewWindowRequestedEventArgs e) { e.Handled = true; };
                    core.FrameNavigationStarting += delegate(object sender, CoreWebView2NavigationStartingEventArgs e) { e.Cancel = true; };
                    core.AddWebResourceRequestedFilter("*", CoreWebView2WebResourceContext.All);
                    core.WebResourceRequested += delegate(object sender, CoreWebView2WebResourceRequestedEventArgs e) {
                        if (!e.Request.Uri.StartsWith(origin + "/", StringComparison.Ordinal))
                            e.Response = environment.CreateWebResourceResponse(new MemoryStream(), 403, "Blocked", "Content-Type: text/plain");
                    };
                    core.PermissionRequested += delegate(object sender, CoreWebView2PermissionRequestedEventArgs e) { e.State = CoreWebView2PermissionState.Deny; };
                    core.WebMessageReceived += delegate(object sender, CoreWebView2WebMessageReceivedEventArgs e) {
                        if (!e.Source.StartsWith(origin + "/?mode=", StringComparison.Ordinal)) return;
                        try
                        {
                            var value = new JavaScriptSerializer().Deserialize<Dictionary<string, object>>(e.WebMessageAsJson);
                            if (!value.ContainsKey("kind") || !Equals(value["kind"], "synthetic-ready")) return;
                            foreach (string key in new string[] { "before", "after" })
                            {
                                object marker = value[key];
                                if (marker != null && !Equals(marker, "regular-marker") && !Equals(marker, "private-marker")) throw new InvalidDataException();
                                report[key] = marker;
                            }
                            report["storageWorks"] = Equals(value["works"], true); report["pageReady"] = true; save();
                        }
                        catch (Exception) { report["status"] = "FAILED_SYNTHETIC_MESSAGE"; save(); }
                    };
                    report["browserPid"] = core.BrowserProcessId;
                    report["runtimeVersion"] = environment.BrowserVersionString;
                    report["effectivePrivate"] = core.Profile.IsInPrivateModeEnabled;
                    report["osAccountSsoRequested"] = privacy.AllowSingleSignOnUsingOSPrimaryAccount;
                    report["crashUploadDisabled"] = privacy.IsCustomCrashReportingEnabled;
                    report["reputationRequestsDisabled"] = !core.Settings.IsReputationCheckingRequired;
                    report["status"] = "READY"; report["readyUtc"] = DateTime.UtcNow.ToString("o"); save();
                }
                catch (Exception error) { report["status"] = "FAILED_INITIALIZATION"; report["errorType"] = error.GetType().FullName; report["errorCode"] = error.HResult; save(); window.Close(); }
            };
            save(); timer.Start(); window.ShowDialog();
        }
    }
}
