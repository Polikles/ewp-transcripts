using System.Text.Json;
using System.Text.Json.Nodes;
using System.Windows.Controls;

namespace EwP.Setup;

sealed partial class Wizard
{
    async Task TestConciseHostSummary(string? previews)
    {
        var priorFind = FindInstallation;
        try
        {
            FindInstallation = (_, _) => null;
            foreach (int locale in new[] { 0, 1 })
            {
                language.SelectedIndex = locale; SelectOperation("install"); page = 1; SetFixtureHost(); hostReady = true;
                var report = JsonNode.Parse(host!.Value.GetRawText())!;
                var rows = report["checks"]!.AsArray();
                rows.Single(n => n!["code"]!.GetValue<string>() == "architecture")!["context"]!["cpu_model"] = "Intel(R) Core(TM) i7-14700K 64-bit";
                var gpu = rows.Single(n => n!["code"]!.GetValue<string>() == "gpu")!["context"]!;
                gpu["devices"] = JsonSerializer.SerializeToNode(new[] { new { name = "NVIDIA GeForce RTX 3090", driver = "617.42" } });
                gpu["compatibility"] = "supported"; gpu["local_tier"] = "recommended"; gpu["local_supported"] = true;
                host = JsonSerializer.SerializeToElement(report); Render();
                string text = VisibleText(hostRows);
                Assert(hostRows.Children.OfType<Grid>().Count() == 5, "normal host summary has exactly five rows");
                Assert(text.Contains(Pl ? "Procesor: Intel Core i7-14700K" : "Processor: Intel Core i7-14700K"), "processor omits trademarks and architecture clutter");
                Assert(text.Contains(Pl ? "RAM: 95,8 GB" : "RAM: 95.8 GB") && !text.Contains("102.8") && !text.Contains("102,8"), "RAM matches Windows binary units rather than decimal102.8GB");
                Assert(text.Contains(Pl ? "System i wersja: Windows 11, 26H2" : "System and version: Windows 11, 26H2"), "system and release are concise");
                Assert(text.Contains(Pl ? "100 GB wolne, wymagane co najmniej 25 GB" : "100 GB free, at least 25 GB required"), "disk label matches25GB gate");
                Assert(text.Contains(Pl ? "GPU i sterownik: NVIDIA RTX 3090, 617.42" : "GPU and driver: NVIDIA RTX 3090, 617.42") && !text.Contains("CUDA") && !text.Contains("64-bit"), "supported GPU has only model and driver");
                await Capture(previews, (Pl ? "pl" : "en") + "-concise-host");
                rows.Single(n => n!["code"]!.GetValue<string>() == "vc_runtime")!["status"] = "fail";
                host = JsonSerializer.SerializeToElement(report); hostReady = false; Render();
                Assert(hostRows.Children.OfType<Grid>().Count() == 6 && !CanAdvance, "failed hidden dependency reappears and still blocks progress");
                gpu["compatibility"] = "low_vram"; gpu["local_tier"] = "experimental";
                host = JsonSerializer.SerializeToElement(report); Render();
                Assert(VisibleText(hostRows).Contains("12 GB VRAM"), "compact summary retains necessary GPU compatibility warnings");
            }
        }
        finally { FindInstallation = priorFind; SelectOperation("install"); }
    }
}
