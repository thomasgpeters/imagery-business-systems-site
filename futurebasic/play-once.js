// Copyright (c) 2026 Imagery Business Systems, LLC.
// A <video data-play-once> starts by itself one time: after the visitor has scrolled, when most of it has been on the screen for
// half a second (a link that scrolls past it does not start it).
// It never loops; at the end it stays on its last picture, and its own controls play it again. Browsers let a video
// start by itself only without sound, so the page mutes it. Whoever asked for less motion presses play.
(function () {
  "use strict";
  var videos = document.querySelectorAll("video[data-play-once]");
  if (!videos.length || !("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  function start() {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var video = entry.target;
        clearTimeout(video.playOnceTimer);
        if (entry.intersectionRatio < 0.6) return;
        video.playOnceTimer = setTimeout(function () {
          seen.unobserve(video);
          var playing = video.play();
          if (playing) playing.catch(function () { /* the browser said no: the controls are there */ });
        }, 500);
      });
    }, { threshold: 0.6 });
    videos.forEach(function (video) {
      if (video.played.length) return;                                              // the visitor was first
      seen.observe(video);
      video.addEventListener("play", function () { clearTimeout(video.playOnceTimer); seen.unobserve(video); }, { once: true });
    });
  }
  window.addEventListener("scroll", start, { once: true, passive: true });
})();
