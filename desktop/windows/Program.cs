using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows;

namespace EwP.Desktop;

static class Program
{
    [STAThread]
    public static int Main(string[] args)
    {
        string? Option(string name) { int index = Array.IndexOf(args, name); return index >= 0 && index + 1 < args.Length ? args[index + 1] : null; }
        try
        {
            // Management entry points do not create a window, WebView profile or backend.
            if (args.Contains("--network-filter-worker"))
                return int.TryParse(Option("--parent"), out int parent) && Option("--pipe") is string pipe
                    ? NativeFilterController.Worker(pipe, parent).GetAwaiter().GetResult() : 2;
            if (args.Any(a => a is "--network-filter-remove" or "--network-filter-disable" or "--network-filter-status" or "--network-filter-verify" or "--network-filter-self-test"))
            {
                string action = args.Contains("--network-filter-remove") ? "remove" : args.Contains("--network-filter-disable") ? "disable" : args.Contains("--network-filter-verify") ? "verify" : args.Contains("--network-filter-self-test") ? "self-test" : "status";
                if (action == "self-test") NativeFilterProtocolTests.Check();
                bool changing = action is "remove" or "disable";
                var result = (action == "verify" ? NativeFilterController.Change(action) : NativeFilterController.Run(changing ? "status" : action)).GetAwaiter().GetResult();
                // No UAC on ordinary uninstall when this candidate has never installed a policy.
                if (changing && (result.status != "disabled" || action == "remove" && result.managed))
                    result = NativeFilterController.Change(action).GetAwaiter().GetResult();
                Console.WriteLine(System.Text.Json.JsonSerializer.Serialize(result));
                return result.Success ? 0 : 2;
            }
            SetCurrentProcessExplicitAppUserModelID("EtykaWPetli.EwPTranscripts");
            var config = AppConfig.Load(Option("--root") ?? AppContext.BaseDirectory);
            using var instance = new SingleInstance(config.InstanceKey);
            if (!instance.Owned) { instance.ActivateExisting().GetAwaiter().GetResult(); return 0; }
            var app = new Application { ShutdownMode = ShutdownMode.OnMainWindowClose };
            var window = new DesktopWindow(config, Option("--self-test-report"), Option("--preview-dir"));
            instance.Listen(() => app.Dispatcher.BeginInvoke(new Action(window.BringToFront)));
            return app.Run(window);
        }
        catch (Exception error)
        {
            if (args.Any(a => a.StartsWith("--network-filter-", StringComparison.Ordinal)))
            {
                Console.WriteLine(System.Text.Json.JsonSerializer.Serialize(NativeFilterResult.Failed("host-entry", error.HResult)));
                return 2;
            }
            if (Option("--self-test-report") is string report) { File.WriteAllText(report, System.Text.Json.JsonSerializer.Serialize(new { result = "FAIL", error = error.Message })); return 2; }
            bool pl = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "pl";
            MessageBox.Show(pl ? "Nie udało się uruchomić EwP Transcripts. Sprawdź, czy program jest już uruchomiony, albo wybierz Napraw w instalatorze." : "EwP Transcripts could not start. Check whether it is already running, or choose Repair in the installer.", "EwP Transcripts", MessageBoxButton.OK, MessageBoxImage.Warning);
            return 2;
        }
    }
    [DllImport("shell32.dll", CharSet = CharSet.Unicode)] static extern int SetCurrentProcessExplicitAppUserModelID(string id);
}
