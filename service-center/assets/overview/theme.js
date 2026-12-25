/* Copyright (c) 2026 Imagery Business Systems, LLC. All rights reserved.
   Theme switcher: sets data-ibs-theme on <html> (css/themes.css holds the tokens) and Bootstrap's data-bs-theme to match,
   remembers the choice in this browser, and follows the system while the choice is "auto". */
(() => {
  const KEY = "ibs-theme";
  const THEMES = ["auto", "base", "light", "dark", "colorful"];
  const root = document.documentElement;
  const media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;

  const saved = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const save = (t) => { try { localStorage.setItem(KEY, t); } catch (e) { /* storage off: the choice lasts this visit */ } };

  const isDark = (t) => t === "dark" ||
    (t === "auto" && (root.dataset.theme === "dark" || (root.dataset.theme !== "light" && media && media.matches)));

  function apply(t) {
    if (!THEMES.includes(t)) t = "auto";
    root.dataset.ibsTheme = t;
    root.dataset.bsTheme = isDark(t) ? "dark" : "light";
    document.querySelectorAll("[data-ibs-set]").forEach((b) => {
      const on = b.dataset.ibsSet === t;
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    const label = document.getElementById("theme-current");
    if (label) label.textContent = { auto: "Auto", base: "Base", light: "Light", dark: "Dark", colorful: "Colorful" }[t];
  }

  apply(saved() || "auto");

  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-ibs-set]");
    if (!b) return;
    save(b.dataset.ibsSet);
    apply(b.dataset.ibsSet);
  });
  if (media && media.addEventListener) media.addEventListener("change", () => apply(root.dataset.ibsTheme));
  new MutationObserver(() => apply(root.dataset.ibsTheme)).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
})();
