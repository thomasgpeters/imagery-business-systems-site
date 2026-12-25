// Copyright (c) 2026 Imagery Business Systems, LLC.
// The theme menu. The choice is kept in this browser only; "base" follows the computer.
(function () {
  var root = document.documentElement, names = ["base", "light", "dark", "colorful"], saved = "base";
  function apply(name) { if (name === "base") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", name); }
  try { saved = localStorage.getItem("mydocuments-site-theme") || "base"; } catch (e) { /* storage is off: Base */ }
  if (names.indexOf(saved) < 0) saved = "base";
  apply(saved);
  document.addEventListener("DOMContentLoaded", function () {
    var menu = document.getElementById("theme");
    menu.value = saved; menu.parentElement.hidden = false;
    menu.addEventListener("change", function () { apply(menu.value); try { localStorage.setItem("mydocuments-site-theme", menu.value); } catch (e) { /* not kept */ } });
  });
})();
