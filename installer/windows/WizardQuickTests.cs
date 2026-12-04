using System.IO;
using System.Text.Json;
using System.Windows;
using System.Windows.Controls;

namespace EwP.Setup;

sealed partial class Wizard
{
    async Task TestQuickWelcome(string? previews)
    {
        var priorFind = FindInstallation;
        string? priorPreferred = preferredMaintenanceRoot;
        string folder = Path.Combine(temporary, "quick-entry-test");
        Directory.CreateDirectory(folder);
        File.WriteAllText(Path.Combine(folder, "owner.json"), JsonSerializer.Serialize(new { kind = "ewp-transcripts-managed-v1", root = folder }));
        try
        {
            FindInstallation = (_, _) => InstallationDiscovery.Read(folder);
            foreach (int locale in new[] { 0, 1 })
            foreach (var pair in new[] { ("0.0.1", "update"), (version, "repair"), ("999.0.0", "newer") })
            {
                File.WriteAllText(Path.Combine(folder, "installation.json"), JsonSerializer.Serialize(new { kind = "ewp-transcripts-managed-v1", root = folder, version = pair.Item1, active = "versions/test", local_models = false }));
                language.SelectedIndex = locale;
                SelectOperation("install"); quickWelcome = true; Render();
                Assert(QuickOperation == pair.Item2 && next.Visibility == Visibility.Collapsed, "quick entry chooses older/same/newer version without a hidden default Install action");
                Assert(body.Children.OfType<Button>().Count() == 2, "quick entry has one primary action and Other actions");
                body.Children.OfType<Button>().Last().RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
                Assert(!quickWelcome && actionChoices.Count == VisibleOperations.Count(), "Other actions restores the full operation selector");
                quickWelcome = true; Render();
                await Capture(previews, (Pl ? "pl" : "en") + "-quick-" + pair.Item2);
                if (pair.Item2 != "newer")
                {
                    await RunQuickAction();
                    Assert(page == 1 && operation == pair.Item2 && root.Text == folder && !finished,
                        "quick action opens ordinary preflight for the displayed root without running installation");
                }
            }
        }
        finally { FindInstallation = priorFind; preferredMaintenanceRoot = priorPreferred; quickWelcome = false; SelectOperation("install"); }
    }
}
