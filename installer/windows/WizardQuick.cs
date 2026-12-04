using System.Windows;
using System.Windows.Controls;

namespace EwP.Setup;

sealed partial class Wizard
{
    bool quickWelcome;

    string? QuickOperation => detected?.State != null &&
        System.Version.TryParse(detected.Version, out var found) &&
        System.Version.TryParse(version, out var candidate)
            ? found < candidate ? "update" : found == candidate ? "repair" : "newer"
            : null;

    void RenderQuickWelcome()
    {
        body.Children.Add(Heading(T("EwP Transcripts is already installed", "EwP Transcripts jest już zainstalowane")));
        RenderDetectedLocation(allowChange: false);
        string? action = QuickOperation;
        var primary = ActionButton(action == "update" ? T("Quick update", "Szybka aktualizacja")
            : action == "repair" ? T("Repair / reinstall", "Napraw / zainstaluj ponownie")
            : T("Download a newer installer", "Pobierz nowszy instalator"), async () => await RunQuickAction());
        primary.IsEnabled = action != null;
        body.Children.Add(primary);
        body.Children.Add(ActionButton(T("Other actions", "Inne działania"), () =>
        {
            quickWelcome = false; Render();
        }, secondary: true));
        body.Children.Add(Copy(T("Installer version: ", "Wersja instalatora: ") + version, muted: true));
    }

    async Task RunQuickAction()
    {
        string? action = QuickOperation;
        if (action == "newer") { Open("https://github.com/Polikles/ewp-transcripts/releases"); return; }
        if (action is not ("update" or "repair") || busy) return;
        preferredMaintenanceRoot = detected!.Root;
        SelectOperation(action);
        await Next(); // Ordinary location, automatic preflight and consent guards still apply.
    }
}
