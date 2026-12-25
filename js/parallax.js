// Copyright (c) 2026 Imagery Business Systems, LLC.
// Depth while scrolling: the picture of a .photo section stays behind while the page moves over it.
//   <section class="photo" data-depth="0.9"><img class="photo-back" ...> ... </section>
// data-depth: 0 the picture moves with the page, 1 it stands still. Without this script, or with "reduce motion" on, it is an ordinary picture.
(function () {
  var still = matchMedia("(prefers-reduced-motion: reduce)"), waiting = false, sections = [];
  function draw() {
    waiting = false;
    sections.forEach(function (s) {
      var box = s.getBoundingClientRect(), back = s.querySelector(".photo-back");
      if (still.matches) { back.style.transform = ""; return; }
      if (box.bottom < 0 || box.top > innerHeight) return;
      // never so far up that the section's lower edge shows
      back.style.transform = "translate3d(0," + Math.max(-box.top * s.dataset.depth, box.height - back.offsetHeight).toFixed(1) + "px,0)";
    });
  }
  function ask() { if (!waiting) { waiting = true; requestAnimationFrame(draw); } }
  document.addEventListener("DOMContentLoaded", function () {
    sections = Array.prototype.slice.call(document.querySelectorAll(".photo[data-depth]"));
    if (!sections.length) return;
    addEventListener("scroll", ask, { passive: true }); addEventListener("resize", ask); still.addEventListener("change", ask);
    ask();
  });
})();
