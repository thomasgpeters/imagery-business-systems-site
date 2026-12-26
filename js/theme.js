// Copyright (c) 2026 Imagery Business Systems, LLC.
// The theme menu. The choice is kept in this browser only; "base" follows the computer.
(function () {
  var root = document.documentElement, names = ["base", "light", "dark", "colorful"], saved = "base";
  function apply(name) { if (name === "base") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", name); }
  try { saved = localStorage.getItem("imagery-site-theme") || "base"; } catch (e) { /* storage is off: Base */ }
  if (names.indexOf(saved) < 0) saved = "base";
  apply(saved);
  document.addEventListener("DOMContentLoaded", function () {
    var menu = document.getElementById("theme");
    if (!menu) return;   // a page without the menu, such as 404.html
    menu.value = saved; menu.parentElement.hidden = false;
    menu.addEventListener("change", function () { apply(menu.value); try { localStorage.setItem("imagery-site-theme", menu.value); } catch (e) { /* not kept */ } });
  });
})();
