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

    async Task CheckZoomScrollLayout()
    {
        double priorWidth = view.Width;
        double fullWidth = view.ActualWidth;
        try
        {
            foreach (double width in new[] { fullWidth, fullWidth / 2 })
            {
                view.Width = width; UpdateLayout(); await Task.Delay(100);
                foreach (var (factor, flow) in new[] { (1.74, false), (1.75, true), (2d, true), (1.74, false) })
                {
                    await view.ExecuteScriptAsync($"window.chrome.webview.postMessage({{type:'zoom',factor:{factor.ToString(System.Globalization.CultureInfo.InvariantCulture)}}})");
                    await Until(() => ScriptFlag($"document.querySelector('#interface-zoom-reset').textContent==='{Math.Round(factor * 100)}%' && document.documentElement.hasAttribute('data-gui-zoom-flow')==={flow.ToString().ToLowerInvariant()}"));
                    if (!flow)
                    {
                        Check(await ScriptFlag("['gui-active-context','gui-stage-nav'].every(id=>getComputedStyle(document.getElementById(id)).position==='sticky')"), "below175% restores existing sticky navigation");
                        continue;
                    }
                    await view.ExecuteScriptAsync("window.scrollTo({top:0,behavior:'instant'});window.zoomScrollItems=['gui-sidebar','gui-active-context','gui-stage-nav','gui-task-context'].map(id=>document.getElementById(id)).filter(e=>e.getClientRects().length);window.zoomScrollBefore=zoomScrollItems.map(e=>e.getBoundingClientRect().top);window.scrollTo({top:Math.max(...zoomScrollItems.map(e=>e.getBoundingClientRect().bottom))+100,behavior:'instant'})");
                    await Task.Delay(100);
                    Check(await ScriptFlag("zoomScrollItems.length>=3 && window.scrollY>100 && zoomScrollItems.every((e,i)=>getComputedStyle(e).position==='static' && e.getBoundingClientRect().bottom<0 && Math.abs(e.getBoundingClientRect().top-zoomScrollBefore[i]+window.scrollY)<2)"),
                        "at175% and above navigation scrolls completely out of full/half viewport");
                }
            }
        }
        finally
        {
            view.Width = priorWidth; UpdateLayout();
            await view.ExecuteScriptAsync("window.chrome.webview.postMessage({type:'zoom',factor:1});window.scrollTo({top:0,behavior:'instant'})");
            await Until(() => ScriptFlag("document.querySelector('#interface-zoom-reset').textContent==='100%' && !document.documentElement.hasAttribute('data-gui-zoom-flow')"));
        }
    }
}
