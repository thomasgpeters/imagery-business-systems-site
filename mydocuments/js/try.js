// Copyright (c) 2026 Imagery Business Systems, LLC.
// "Try it": where MyDocuments would file a name. The rules are the ones it starts with (database/starter_rules.sql in the
// MyDocuments repository): the highest priority wins, and under 0.8 it asks you to look. Nothing leaves this page.
(function () {
  "use strict";
  // folder, priority, how sure, words in the name, or file types
  var rules = [
    ["Screenshots/{year}", 60, 95, "screenshot,screen shot"],
    ["Finance/Invoices/{year}", 50, 90, "invoice"],
    ["Finance/Receipts/{year}", 50, 90, "receipt"],
    ["Finance/Tax/{year}", 50, 85, "tax return,tax form,1099,w-2"],
    ["Contracts/{year}", 50, 85, "contract,agreement,statement of work"],
    ["Finance/Statements/{year}", 40, 85, "statement"],
    ["Reports/{year}", 30, 80, "report"],
    ["Spreadsheets/{year}", 20, 80, null, "xlsx,xls,csv,numbers,ods", "a spreadsheet"],
    ["Presentations/{year}", 20, 80, null, "pptx,ppt,key,odp", "a presentation"],
    ["Photos/{year}/{month}", 20, 80, null, "jpg,jpeg,png,heic,heif,gif,webp,tif,tiff,dng", "a picture"],
    ["Videos/{year}", 20, 90, null, "mp4,mov,m4v,avi,mkv,webm", "a video"],
    ["Audio/{year}", 20, 90, null, "mp3,m4a,wav,aac,flac,aiff", "a sound file"],
    ["Installers", 20, 90, null, "dmg,pkg,exe,msi,deb,rpm", "an installer"],
    ["Archives/{year}", 20, 80, null, "zip,7z,rar,tar,gz,tgz", "a compressed archive"],
    ["Documents/{year}", 10, 50, null, "pdf,docx,doc,pages,txt,rtf,odt,md", "a text document"]
  ];
  function suggest(name, when) {
    var low = name.toLowerCase(), dot = name.lastIndexOf("."), type = dot > 0 ? low.slice(dot + 1) : "", hit = null, why = "";
    rules.forEach(function (r) {
      var word = r[3] && r[3].split(",").find(function (one) { return low.indexOf(one) >= 0; });
      if (!word && !(r[4] && r[4].split(",").indexOf(type) >= 0)) return;
      if (hit && hit[1] >= r[1]) return;
      hit = r; why = word ? "Its name says \u201c" + word + "\u201d." : "Its type says it is " + r[5] + ".";
    });
    if (!hit) return { place: "Unsorted", sure: 0, why: "None of the starting rules knows this one, so it asks you." };
    return { place: hit[0].replace("{year}", when.getFullYear()).replace("{month}", String(when.getMonth() + 1).padStart(2, "0")),
             sure: hit[2], why: why + (hit[2] < 80 ? " It isn't sure enough, so it asks you to look first." : "") };
  }
  var box = document.getElementById("try-box"), input = document.getElementById("try-name");
  if (!box) return;
  function show(when) {
    var name = input.value.trim(), out = box.querySelector(".try-out");
    out.hidden = !name;
    if (!name) return;
    var s = suggest(name, when || new Date());
    out.querySelector(".place").textContent = s.place.split("/").join(" / ");
    out.querySelector(".meter i").style.width = s.sure + "%";
    out.querySelector(".sure").textContent = s.sure ? s.sure + "% sure" : "Not sure";
    out.querySelector(".why").textContent = s.why;
    out.classList.toggle("ask", s.sure < 80);
  }
  input.addEventListener("input", function () { show(); });
  box.querySelectorAll("[data-name]").forEach(function (b) { b.addEventListener("click", function () { input.value = b.dataset.name; show(); }); });
  ["dragover", "dragleave", "drop"].forEach(function (kind) {
    box.addEventListener(kind, function (event) {
      event.preventDefault(); box.classList.toggle("over", kind === "dragover");
      var file = kind === "drop" && event.dataTransfer.files[0];
      if (file) { input.value = file.name; show(new Date(file.lastModified)); }       // the name and the date only: the file is not opened
    });
  });
  box.hidden = false; show();
})();
