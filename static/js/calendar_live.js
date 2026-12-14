// Reception pages: keep "waiting N min" badges current and draw the current-time line on today's
// calendar. Optional: without JavaScript the page shows the values as rendered by the server.
(function () {
  "use strict";
  var wrap = document.querySelector(".cal-wrap[data-now]");
  // Server clock minus browser clock, so a wrong PC clock does not move the line.
  var skew = wrap ? Number(wrap.dataset.now) * 1000 - Date.now() : 0;
  var line = null;

  function now() { return Date.now() + skew; }

  function updateWaits() {
    document.querySelectorAll(".wait[data-arrived]").forEach(function (el) {
      var minutes = Math.max(0, Math.floor((now() / 1000 - Number(el.dataset.arrived)) / 60));
      el.textContent = el.dataset.tpl.replace("__M__", String(minutes));
    });
  }

  function updateLine() {
    if (!wrap) { return; }
    var step = Number(wrap.dataset.step) * 60000;
    var t = now();
    var rows = wrap.querySelectorAll("tbody tr[data-t]");
    var found = null;
    rows.forEach(function (tr) {
      var start = Number(tr.dataset.t) * 1000;
      var inside = start <= t && t < start + step;
      tr.classList.toggle("now", inside);
      if (inside) { found = { tr: tr, frac: (t - start) / step }; }
    });
    if (!found) { if (line) { line.hidden = true; } return; }
    if (!line) {
      line = document.createElement("div");
      line.className = "now-line";
      line.setAttribute("aria-hidden", "true");
      wrap.appendChild(line);
    }
    var table = wrap.querySelector("table");
    var timeCol = wrap.querySelector("tbody .cal-time");
    var top = found.tr.getBoundingClientRect().top - wrap.getBoundingClientRect().top + wrap.scrollTop;
    line.style.top = Math.round(top + found.frac * found.tr.offsetHeight) + "px";
    line.style.width = (table.scrollWidth - timeCol.offsetWidth) + "px";
    line.hidden = false;
  }

  function tick() { updateWaits(); updateLine(); }
  document.addEventListener("DOMContentLoaded", function () {
    tick();
    window.setInterval(tick, 30000);
    window.addEventListener("resize", updateLine);
  });
}());
