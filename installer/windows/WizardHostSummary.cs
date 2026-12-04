using System.Globalization;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace EwP.Setup;

sealed partial class Wizard
{
    static string HardwareName(string name, bool gpu = false)
    {
        name = Regex.Replace(name, @"\((?:R|TM)\)|[®™]|\b64[- ]bit\b", "", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
        if (gpu) name = Regex.Replace(name, @"\bGeForce\b", "", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
        return Regex.Replace(name, @"\s+", " ").Trim();
    }

    string HostText(JsonElement row)
    {
        string code = row.GetProperty("code").GetString()!;
        JsonElement context = row.TryGetProperty("context", out var value) ? value : default;
        string Field(string name) => context.ValueKind == JsonValueKind.Object && context.TryGetProperty(name, out var field) ? field.GetString() ?? "" : "";
        string system = Field("name"), display = Field("display_version");
        if (system.StartsWith("Windows ") && display.Length > 0)
            system = Regex.Replace(system, @"[ ,]+" + Regex.Escape(display) + "$", "") + ", " + display;
        string ram = context.ValueKind == JsonValueKind.Object && context.TryGetProperty("ram_bytes", out var memory)
            && memory.ValueKind == JsonValueKind.Number && memory.TryGetInt64(out long bytes) && bytes > 0
            ? (bytes / (double)(1024L * 1024 * 1024)).ToString("0.#", CultureInfo.GetCultureInfo(Pl ? "pl-PL" : "en-US")) + " GB"
            : T("not detected", "nie wykryto");
        return code switch
        {
            "architecture" => T("Processor: ", "Procesor: ") + HardwareName(Field("cpu_model")),
            "resources" => "RAM: " + ram,
            "platform" => T("System and version: ", "System i wersja: ") + system,
            "disk" => T("Disk space: ", "Miejsce na dysku: ") + GB(context.GetProperty("free_bytes").GetInt64())
                + T(" GB free, at least 25 GB required", " GB wolne, wymagane co najmniej 25 GB"),
            "gpu" => T("GPU and driver: ", "GPU i sterownik: ") + (context.TryGetProperty("devices", out var devices) && devices.GetArrayLength() > 0
                ? string.Join("; ", devices.EnumerateArray().Select(d => HardwareName(d.GetProperty("name").GetString() ?? "", gpu: true) + ", " + d.GetProperty("driver").GetString()))
                : T("not detected", "nie wykryto")),
            "vc_runtime" => T("Visual C++ libraries", "Biblioteki Visual C++"),
            _ => "FFmpeg / ffprobe"
        };
    }
}
