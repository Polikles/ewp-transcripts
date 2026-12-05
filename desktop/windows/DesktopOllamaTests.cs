namespace EwP.Desktop;

sealed partial class DesktopWindow
{
    async Task CheckOllamaControls()
    {
        // Runs only in the explicitly owned synthetic desktop installation.
        // An unavailable loopback endpoint exercises the first-install state without
        // installing Ollama, pulling models, transferring transcripts or entering keys.
        await view.ExecuteScriptAsync("window.ollamaSavedFields=collectWorkspaceFields()");
        try
        {
            foreach (string prefix in new[] { "correction", "translation" })
            {
                await view.ExecuteScriptAsync($"(()=>{{const p=document.getElementById('{prefix}-provider');p.value='ollama';p.dispatchEvent(new Event('change',{{bubbles:true}}));}})()");
                Check(await ScriptFlag($"document.getElementById('{prefix}-provider').value==='ollama' && document.getElementById('{prefix}-endpoint').value==='http://127.0.0.1:11434' && !document.getElementById('{prefix}-ollama-model-controls').hidden"),
                    prefix + " offers Ollama with its own local default and model controls");
                Check(await ScriptFlag($"(()=>{{const u=new URL(document.querySelector('#{prefix}-ollama-model-controls a').href);return u.origin===location.origin && u.pathname==='/help/ollama' && ['pl','en'].includes(u.searchParams.get('lang'));}})()"),
                    prefix + " links the packaged first-install guide");
                await view.ExecuteScriptAsync($"(()=>{{const e=document.getElementById('{prefix}-endpoint');e.value='http://127.0.0.1:1';e.dispatchEvent(new Event('input',{{bubbles:true}}));document.getElementById('{prefix}-ollama-refresh').click();}})()");
                await Until(() => ScriptFlag($"document.getElementById('{prefix}-ollama-status').textContent.includes('OLLAMA_UNAVAILABLE')"));
                Check(await ScriptFlag($"!document.getElementById('{prefix}-ollama-refresh').disabled"),
                    prefix + " missing Ollama is a controlled recoverable metadata failure");
            }
        }
        finally
        {
            await view.ExecuteScriptAsync("window.ollamaRestoreDone=false;applyWorkspaceFields(ollamaSavedFields).then(()=>window.ollamaRestoreDone=true)");
            await Until(() => ScriptFlag("window.ollamaRestoreDone===true"));
        }
    }
}
