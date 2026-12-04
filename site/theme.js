(() => {
  const storageKey = "ewp-transcripts-theme";
  const root = document.documentElement;
  let theme = "system";

  try {
    const savedTheme = localStorage.getItem(storageKey);
    if (savedTheme === "light" || savedTheme === "dark") {
      theme = savedTheme;
    }
  } catch {
    // The system theme is available even when storage is disabled.
  }

  root.dataset.theme = theme;

  document.addEventListener("DOMContentLoaded", () => {
    const picker = document.getElementById("site-theme");
    picker.value = theme;
    picker.closest("label").hidden = false;

    picker.addEventListener("change", () => {
      root.dataset.theme = picker.value;
      try {
        localStorage.setItem(storageKey, picker.value);
      } catch {
        // The current page still uses the selected theme.
      }
    });
  });
})();
