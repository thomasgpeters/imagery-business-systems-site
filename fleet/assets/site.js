// © 2026 Imagery Business Systems, LLC. Shared by the Imagery sites: the theme picker (kept in this browser only) and
// "Copy the link". No cookies, no tracking.
(function () {
  var root = document.documentElement;
  var pick = document.getElementById('theme');
  var saved = null;
  try { saved = localStorage.getItem('imagery-site-theme'); } catch (e) { /* storage off: the default theme stays */ }
  // The page's own default (data-theme on <html>) stands unless the visitor picked another; a light-default site follows a dark system.
  if (!saved && root.getAttribute('data-theme') === 'light' && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) saved = 'dark';
  if (saved) root.setAttribute('data-theme', saved);
  if (pick) {
    pick.value = root.getAttribute('data-theme');
    pick.addEventListener('change', function () {
      root.setAttribute('data-theme', pick.value);
      try { localStorage.setItem('imagery-site-theme', pick.value); } catch (e) { /* not kept: fine */ }
    });
  }
  var toggle = document.getElementById('menu-toggle');
  var links = document.getElementById('nav-links');
  if (toggle && links) {
    toggle.closest('.im-header').classList.add('has-menu');
    toggle.addEventListener('click', function () {
      var open = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
  // Pop-up messages: toast(title, text). The pins on a screenshot and their list items show their note this way.
  var box = null;
  function toast(title, text) {
    if (!box) { box = document.createElement('div'); box.className = 'im-toasts'; box.setAttribute('role', 'status'); box.setAttribute('aria-live', 'polite'); document.body.appendChild(box); }
    var t = document.createElement('div'); t.className = 'im-toast';
    var h = document.createElement('strong'); h.textContent = title; var p = document.createElement('span'); p.textContent = text;
    t.appendChild(h); t.appendChild(p); box.innerHTML = ''; box.appendChild(t);
    setTimeout(function () { if (t.parentNode) t.parentNode.removeChild(t); }, 6000);
  }
  window.imageryToast = toast;
  document.querySelectorAll('[data-note]').forEach(function (el) {
    el.addEventListener('click', function () { toast(el.getAttribute('data-title') || 'Note', el.getAttribute('data-note')); });
  });
  var hello = document.querySelector('[data-welcome]');
  if (hello) { setTimeout(function () { toast(hello.getAttribute('data-title') || '', hello.getAttribute('data-welcome')); }, 1500); }
  var copy = document.getElementById('copy-link');
  if (copy && navigator.clipboard) {
    copy.addEventListener('click', function () {
      navigator.clipboard.writeText(copy.getAttribute('data-url')).then(function () {
        copy.textContent = 'Link copied'; toast('Copied', 'The link to this page is on your clipboard.');
        setTimeout(function () { copy.textContent = 'Copy the link'; }, 2000);
      });
    });
  }
})();
