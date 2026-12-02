using System.IO;
using System.Text.Json;

namespace EwP.Desktop;

sealed partial class DesktopWindow
{
    void SaveFilterDiagnostic(string action, NativeFilterResult result)
    {
        string temporary = Path.Combine(config.StateDirectory, ".native-filter-" + Guid.NewGuid() + ".tmp");
        try
        {
            File.WriteAllText(temporary, JsonSerializer.Serialize(new {
                schema = "ewp-native-filter-action-v1", action,
                application_version = typeof(DesktopWindow).Assembly.GetName().Version?.ToString(3),
                recorded_utc = DateTimeOffset.UtcNow, result
            }));
            File.Move(temporary, Path.Combine(config.StateDirectory, "native-filter-last.json"), true);
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException or System.Security.SecurityException or NotSupportedException) { }
        finally { try { File.Delete(temporary); } catch (IOException) { } catch (UnauthorizedAccessException) { } }
    }
    void SaveNativePrivacy(bool repaired = false)
    {
        // Content-free status only. Never collect browser profiles or crash dump contents.
        string temporary = Path.Combine(config.StateDirectory, ".native-privacy-" + Guid.NewGuid() + ".tmp");
        try
        {
            File.WriteAllText(temporary, JsonSerializer.Serialize(new {
                recorded_utc = DateTimeOffset.UtcNow,
                application_version = typeof(DesktopWindow).Assembly.GetName().Version?.ToString(3),
                runtime_version = view.CoreWebView2.Environment.BrowserVersionString,
                host_process_id = Environment.ProcessId,
                browser_process_id = view.CoreWebView2.BrowserProcessId,
                crash_upload_disabled = browserPrivacy.IsCustomCrashReportingEnabled,
                reputation_requests_disabled = !view.CoreWebView2.Settings.IsReputationCheckingRequired,
                settings_repaired = repaired,
                windows_diagnostics = "OS-controlled; not verified or changed",
                network_verified = false
            }));
            File.Move(temporary, Path.Combine(config.StateDirectory, "native-privacy.json"), true);
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException) { }
        finally { try { File.Delete(temporary); } catch (IOException) { } catch (UnauthorizedAccessException) { } }
    }
}
