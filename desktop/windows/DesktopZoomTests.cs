using System.Text.Json;

namespace EwP.Desktop;

sealed partial class DesktopWindow
{
    async Task<double[]> ZoomControlBounds()
    {
        using var result = JsonDocument.Parse(await view.ExecuteScriptAsync("(()=>{const r=document.querySelector('#interface-zoom').getBoundingClientRect();return [r.width,r.height]})()"));
        return result.RootElement.EnumerateArray().Select(v => v.GetDouble() * view.ZoomFactor).ToArray();
    }

    async Task CheckConstantZoomControl(double[] baseline)
    {
        foreach (var (factor, label) in new[] { (2d, "200%"), (5d, "500%"), (.25d, "25%") })
        {
            await view.ExecuteScriptAsync($"window.chrome.webview.postMessage({{type:'zoom',factor:{factor.ToString(System.Globalization.CultureInfo.InvariantCulture)}}})");
            await Until(() => ScriptFlag($"document.querySelector('#interface-zoom-reset').textContent==='{label}'"));
            var actual = await ZoomControlBounds();
            Check(Math.Abs(view.ZoomFactor - factor) < .001 && actual.Zip(baseline).All(pair => Math.Abs(pair.First - pair.Second) < 2),
                "zoom controls keep baseline visible width/height at actual native" + label);
        }
        await view.ExecuteScriptAsync("document.querySelector('#interface-zoom-reset').click()");
        await Until(() => ScriptFlag("document.querySelector('#interface-zoom-reset').textContent==='100%'"));
    }
}
