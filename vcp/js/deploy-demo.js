// Copyright (c) 2026 Imagery Business Systems, LLC.
// "Press Deploy": the steps of one deployment, slowed down. A picture of what VCP does; nothing is deployed.
(function () {
  "use strict";
  var box = document.getElementById("deploy-demo");
  if (!box) return;
  var button = box.querySelector("button"), log = box.querySelector(".log"), running = false;
  var still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // the part, what it does, how it looks after
  var steps = [
    ["all", "Fetching the source from Git", "work"], ["web", "Building the frontend images", "work"],
    ["api", "Creating the API from the schema, and building its image", "work"],
    ["db", "Starting the database", "work"], ["db", "Loading the schema, the seed data and the patches", "work"], ["db", "The database is healthy", "ok"],
    ["api", "Starting the API, now that the database answers", "work"], ["api", "The API is healthy", "ok"],
    ["web", "Starting the frontends, now that the API answers", "work"], ["web", "Every part is healthy. Open the application", "ok"]
  ];
  function paint(part, look) {
    box.querySelectorAll("[data-part]").forEach(function (n) {
      if (part !== "all" && n.dataset.part !== part) return;
      n.className = "part " + look; n.querySelector("small").textContent = look === "ok" ? "healthy" : look === "work" ? "working" : "waiting";
    });
  }
  function step(i) {
    if (i === steps.length) { running = false; button.disabled = false; button.textContent = "Deploy again"; return; }
    if (i === 1) paint("all", "");
    paint(steps[i][0], steps[i][2]);
    if (steps[i][0] === "web" && i === 1) paint("api", "");
    var li = document.createElement("li"); li.textContent = steps[i][1]; if (steps[i][2] === "ok") li.className = "ok"; log.appendChild(li);
    setTimeout(function () { step(i + 1); }, still ? 0 : 900);
  }
  button.addEventListener("click", function () {
    if (running) return;
    running = true; button.disabled = true; button.textContent = "Deploying"; log.textContent = ""; paint("all", ""); step(0);
  });
  box.hidden = false;
})();
