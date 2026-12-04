"use strict";

(() => {
  const native = window.chrome?.webview;
  let factor = 1;
  const bar = document.createElement("div");
  bar.id = "interface-zoom";
  bar.className = "interface-zoom";
  bar.setAttribute("role", "group");
  const less = document.createElement("button");
  const reset = document.createElement("button");
  const more = document.createElement("button");
  less.type = reset.type = more.type = "button";
  less.textContent = "−"; more.textContent = "+";
  reset.id = "interface-zoom-reset";
  bar.append(less, reset, more); document.body.append(bar);
  const render = () => {
    document.documentElement.toggleAttribute("data-gui-zoom-flow", factor >= 1.75);
    // Cancel application/native page zoom only for this fixed control.
    bar.style.zoom = String(1 / factor);
    const pl = document.documentElement.lang === "pl";
    bar.setAttribute("aria-label", pl ? "Powiększenie interfejsu" : "Interface scale");
    const percentage = `${Math.round(factor * 100)}%`;
    if (reset.textContent !== percentage) reset.textContent = percentage;
    reset.title = pl ? "Przywróć powiększenie 100%" : "Reset interface scale to 100%";
    reset.setAttribute("aria-label", `${bar.getAttribute("aria-label")}: ${reset.textContent}. ${reset.title}`);
    less.title = pl ? "Pomniejsz interfejs" : "Zoom out";
    more.title = pl ? "Powiększ interfejs" : "Zoom in";
    less.setAttribute("aria-label", less.title); more.setAttribute("aria-label", more.title);
    less.disabled = factor <= .25; more.disabled = factor >= 5;
  };
  const change = value => {
    const next = Math.max(.25, Math.min(5, Math.round(value * 100) / 100));
    if (native) native.postMessage({type:"zoom", factor:next});
    else {
      factor = next; document.documentElement.style.zoom = String(factor); render();
    }
  };
  less.addEventListener("click", () => change(factor - .1));
  more.addEventListener("click", () => change(factor + .1));
  reset.addEventListener("click", () => change(1));
  document.addEventListener("keydown", event => {
    if (!(event.ctrlKey || event.metaKey) || event.altKey || !["+", "=", "-", "0"].includes(event.key)) return;
    event.preventDefault();
    change(event.key === "0" ? 1 : factor + (event.key === "-" ? -.1 : .1));
  });
  if (native) {
    document.addEventListener("ewp-native-zoom", event => {
      if (!Number.isFinite(event.detail?.factor) || event.detail.factor < .25 || event.detail.factor > 5) return;
      factor = event.detail.factor; render();
    });
    native.postMessage({type:"zoom-query"});
  }
  document.addEventListener("ewp-preferences-changed", render);
  let lastLocale = document.documentElement.lang;
  new MutationObserver(() => {
    if (lastLocale === document.documentElement.lang) return;
    lastLocale = document.documentElement.lang; render();
  }).observe(document.documentElement, {attributes:true, attributeFilter:["lang"]});
  render();
})();
