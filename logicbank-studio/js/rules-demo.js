// Copyright (c) 2026 Imagery Business Systems, LLC.
// "Change an order": four rules on made-up data, worked out in this page the way LogicBank works them out when an order is saved.
(function () {
  "use strict";
  var box = document.getElementById("rules-demo");
  if (!box) return;
  var limit = 1000, orders = [{ item: "Coffee, 1 kg", price: 40, count: 10, shipped: false }, { item: "Tea, 1 kg", price: 25, count: 8, shipped: false }];
  function balance(list) { return list.reduce(function (sum, o) { return sum + (o.shipped ? 0 : o.price * o.count); }, 0); }
  function money(n) { return n.toLocaleString("en-US"); }
  function draw(changed, refused) {
    box.querySelectorAll("[data-order]").forEach(function (row, i) {
      var o = orders[i];
      row.querySelector(".count").textContent = o.count; row.querySelector(".total").textContent = money(o.price * o.count);
      row.querySelector("input").checked = o.shipped; row.querySelector("[data-step='-1']").disabled = o.count < 2;
    });
    var now = balance(orders);
    box.querySelector(".balance").textContent = money(now);
    box.querySelector(".gauge i").style.width = Math.min(100, now / limit * 100) + "%";
    box.querySelectorAll("[data-rule]").forEach(function (li) {
      li.classList.remove("ran", "no"); void li.offsetWidth;                          // so the same rule can light up twice
      if (changed.indexOf(li.dataset.rule) >= 0) li.classList.add(refused && li.dataset.rule === "limit" ? "no" : "ran");
    });
    var say = box.querySelector(".say-so");
    say.classList.toggle("no", !!refused);
    say.textContent = refused ? "Not saved: the balance would be " + money(refused) + ", over the credit limit of " + money(limit) + ". Everything stays as it was."
      : changed.length ? "Saved. " + changed.length + " rules ran, in the right order." : "Add to an order, or mark one as shipped.";
  }
  function attempt(i, change, ran) {
    var next = orders.map(function (o) { return Object.assign({}, o); });
    change(next[i]);
    var after = balance(next);
    if (after > limit) { draw(ran, after); return; }                                   // refused: nothing is kept
    orders = next; draw(ran);
  }
  box.querySelectorAll("[data-order]").forEach(function (row, i) {
    row.querySelectorAll("[data-step]").forEach(function (b) {
      b.addEventListener("click", function () {
        attempt(i, function (o) { o.count += Number(b.dataset.step); }, orders[i].shipped ? ["amount", "total"] : ["amount", "total", "balance", "limit"]);
      });
    });
    row.querySelector("input").addEventListener("change", function () { attempt(i, function (o) { o.shipped = !o.shipped; }, ["balance", "limit"]); });
  });
  box.hidden = false; draw([]);
})();
