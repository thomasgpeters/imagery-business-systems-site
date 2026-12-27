// Copyright (c) 2026 Imagery Business Systems, LLC.
// The form of the Imagery sites: "Get in touch", and the question before a download. The master copy
// is in imagery-business-systems-site (tools/copy_contact_form.py). What it sends is emailed to us (License Server, docs/WEBSITE_FORMS.md).
//   <script src="js/contact.js" data-product="LogicBank Studio" defer></script>
//   <button data-contact>            opens the form; data-contact="Imagery ECM" chooses another product, data-message="..." fills the comment
//   <a href="....dmg">               asks first, then downloads. The download never depends on the form.
(function () {
  var tag = document.currentScript, server = tag.dataset.server || "https://license.imagery-business-systems.com/contact";
  var products = ["Fleet Dispatcher", "Imagery Service Center", "BuildForce", "App Builder for FutureBasic", "LogicBank Studio",
                  "MyDocuments", "Imagery ECM", "Imagery BPM", "Imagery MCP", "Visual Control Plane", "API-in-a-Box", "FileMaker solutions", "Data transformation"];
  var box, form, file = "", sent = false;

  function el(name, props, children) {
    var e = document.createElement(name);
    Object.keys(props || {}).forEach(function (k) { if (k in e) e[k] = props[k]; else e.setAttribute(k, props[k]); });
    (children || []).forEach(function (c) { e.append(c); });
    return e;
  }
  function field(label, input, hint) {
    input.id = "contact-" + input.name;
    return el("div", { className: "contact-field" }, [el("label", { htmlFor: input.id }, [label].concat(hint ? [el("small", {}, [" " + hint])] : [])), input]);
  }
  function build() {
    var choice = el("select", { name: "product", required: true }, [el("option", { value: "" }, ["Please choose"])]
      .concat(products.concat("Something else").map(function (p) { return el("option", { value: p }, [p]); })));
    form = el("form", { noValidate: true }, [
      el("h2", { id: "contact-title" }), el("p", { className: "contact-intro" }),
      el("div", { className: "contact-pair" }, [
        field("Name", el("input", { name: "name", type: "text", required: true, maxLength: 100, autocomplete: "name" })),
        field("Job title", el("input", { name: "title", type: "text", maxLength: 100, autocomplete: "organization-title" }), "optional")]),
      field("Email", el("input", { name: "email", type: "email", required: true, maxLength: 200, autocomplete: "email" })),
      field("I'm interested in", choice),
      field("Comment", el("textarea", { name: "comment", rows: 3, maxLength: 4000 }), "optional"),
      el("label", { className: "contact-check" }, [el("input", { name: "updates", type: "checkbox" }), "Email me when there is a new version"]),
      el("div", { className: "contact-extra", "aria-hidden": "true" }, [el("input", { name: "leave_empty", type: "text", tabIndex: -1, autocomplete: "off" })]),
      el("p", { className: "contact-note" }, ["This is emailed to Imagery Business Systems. We use it to answer you, and we don't add you to a mailing list you didn't ask for."]),
      el("p", { className: "contact-status", role: "alert" }),
      el("div", { className: "contact-buttons" }, [
        el("button", { type: "submit", className: "contact-main" }),
        el("button", { type: "button", className: "contact-skip" })])
    ]);
    box = el("dialog", { className: "contact", "aria-labelledby": "contact-title" }, [form]);
    document.body.append(box);
    box.addEventListener("click", function (e) { if (e.target === box && !file) box.close(); });
    form.querySelector(".contact-skip").addEventListener("click", function () { box.close(); if (file) download(); });
    form.addEventListener("submit", send);
    form.addEventListener("input", function (e) { if (e.target.hasAttribute("aria-invalid")) { e.target.removeAttribute("aria-invalid"); say(""); } });
  }
  function part(name) { return form.querySelector("." + name); }
  function download() { location.href = file; }

  function open(product, message, link) {
    if (!box) build();
    var old = box.querySelector(".contact-done");
    if (old) old.remove();
    form.hidden = false; file = link || "";
    form.elements.product.value = product || tag.dataset.product || "";
    if (message) form.elements.comment.value = message;
    form.querySelector("h2").textContent = file ? "Before you download" : "Get in touch";
    part("contact-intro").textContent = file ? "Tell us who you are and what you'd like to do with it. You can also skip this." : "Write to us, and we'll answer by email.";
    form.querySelector('label[for="contact-comment"] small').hidden = !file;
    form.elements.comment.required = !file;
    part("contact-main").textContent = file ? "Send and download" : "Send";
    part("contact-skip").textContent = file ? "Just download" : "Cancel";
    say("");
    box.showModal();
  }
  function say(text) { part("contact-status").textContent = text; }
  function done(title, text) {
    form.hidden = true;
    var close = el("button", { type: "button", className: "contact-main" }, ["Close"]);
    close.addEventListener("click", function () { box.close(); });
    var lines = el("p", {}, [text]);
    if (file) lines.append(" If it doesn't start, ", el("a", { href: file, "data-direct": "" }, ["download it here"]), ".");
    box.append(el("div", { className: "contact-done", role: "status" }, [el("h2", {}, [title]), lines, close]));
    close.focus();
  }
  function send(event) {
    event.preventDefault();
    var f = form.elements, main = part("contact-main"), wrong = Array.prototype.filter.call(f, function (e) { return e.willValidate && !e.checkValidity(); })[0];
    Array.prototype.forEach.call(f, function (e) { if (e.name) e.removeAttribute("aria-invalid"); });
    if (wrong || !f.name.value.trim()) {
      wrong = wrong || f.name;
      say({ name: "Please enter your name.", email: "Please check the email address.", product: "Please choose what you're interested in.", comment: "Please write a message." }[wrong.name] || "Please check the form.");
      wrong.setAttribute("aria-invalid", "true"); wrong.focus();
      return;
    }
    var stop = new AbortController(), timer = setTimeout(function () { stop.abort(); }, 10000), refused = "";
    say(""); main.disabled = true;
    fetch(server, { method: "POST", signal: stop.signal, headers: { "Content-Type": "application/json" }, body: JSON.stringify({
      name: f.name.value, title: f.title.value, email: f.email.value, product: f.product.value, comment: f.comment.value,
      updates: f.updates.checked, leave_empty: f.leave_empty.value, download: !!file, page: location.origin + location.pathname }) })
      .then(function (r) { return r.json().then(function (a) { if (r.status === 400) refused = a.error; if (!r.ok) throw new Error(a.error); }); })
      .then(function () {
        sent = true; form.reset();
        if (file) { done("Thank you", "Your download is starting."); download(); }
        else done("Thank you", "Your message is on its way to us. We'll answer by email.");
      }, function () {
        if (refused) say(refused);
        else if (file) { done("Your download is starting", "Your details could not be sent, but you don't need them for the download."); download(); }
        else say("The message could not be sent. What you wrote is still here: please try again later.");
      })
      .then(function () { clearTimeout(timer); main.disabled = false; });
  }

  document.addEventListener("click", function (event) {
    if (event.ctrlKey || event.metaKey || event.shiftKey || !window.HTMLDialogElement) return;
    var ask = event.target.closest("[data-contact]"), link = event.target.closest('a[href$=".dmg"]:not([data-direct])');
    if (ask) { event.preventDefault(); open(ask.dataset.contact, ask.dataset.message); }
    else if (link && !sent) { event.preventDefault(); open("", "", link.href); }
  });
})();
