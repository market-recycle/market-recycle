(function () {
  "use strict";
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const qLabel = q => q.replace("-Q", " Q").replace(/^(\d{4}) (Q\d)$/, "$2 $1");
  function fact(term, value) { const d = el("div"); d.append(el("dt", null, term), el("dd", null, value)); return d; }
  function pct(v) { return v == null ? "—" : (v >= 0 ? "Up " : "Down ") + Math.abs(v).toFixed(1) + "%"; }

  function render(rec) {
    const ix = rec.indexes[0], fig = $("figure"), facts = $("facts");
    fig.innerHTML = ""; facts.innerHTML = "";
    const stamp = el("p", "stamp", "Provisional"); stamp.appendChild(el("small", null, "methodology " + rec.methodology_version.replace("-draft", " draft")));
    fig.append(stamp, el("p", "figure-month", ix.name + ", " + monthLabel(ix.latest.month)), el("p", "figure-value", ix.latest.value.toFixed(1)));
    if (ix.latest.change_pct != null) {
      const c = el("p", "figure-change"), s = el("span", ix.latest.change_pct >= 0 ? "up" : "down", pct(ix.latest.change_pct));
      c.append(s, document.createTextNode(" from the previous month")); fig.append(c);
    }
    fig.append(el("p", "figure-change muted", "Provisional values may be revised until the methodology takes effect. They are not yet meant for settling agreements."));
    facts.append(
      fact("Covers", ix.streams.join(" and ")),
      fact("Latest quarter", ix.latest_quarter ? qLabel(ix.latest_quarter[0]) + ": " + ix.latest_quarter[1].toFixed(1) : "—"),
      fact("Base", monthLabel(rec.base_month) + " = " + rec.base_value),
      fact("Methodology", "Version " + rec.methodology_version.replace("-draft", " (draft)"))
    );
    $("chart-section").hidden = false;
    lineChart($("chart"), ix.monthly.map(([x, y]) => ({ x, y })), { label: ix.name + " by month", format: y => y.toFixed(1), baseline: rec.base_value });

    const qb = $("quarters"); qb.innerHTML = "";
    const q = ix.quarterly;
    for (let i = q.length - 1; i >= Math.max(0, q.length - 8); i--) {
      const tr = el("tr"), ch = i > 0 ? (q[i][1] / q[i - 1][1] - 1) * 100 : null;
      tr.append(el("td", null, qLabel(q[i][0])), el("td", "num", q[i][1].toFixed(2)),
        el("td", "num", ch == null ? "—" : (ch >= 0 ? "+" : "−") + Math.abs(ch).toFixed(1) + "%"));
      qb.appendChild(tr);
    }
    const sb = $("streams"); sb.innerHTML = "";
    rec.indexes.forEach(x => x.streams.forEach(s => { const tr = el("tr"); tr.append(el("td", null, s), el("td", null, x.short_name), el("td", null, "Provisional")); sb.appendChild(tr); }));
    rec.in_development.forEach(d => { const tr = el("tr"); tr.append(el("td", null, d.stream), el("td", "muted", "—"), el("td", "muted", "In development")); sb.appendChild(tr); });
  }

  fetch("/data/streams.json", { cache: "no-cache" })
    .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(render)
    .catch(() => { $("figure").innerHTML = "<p class='figure-pending'>The index data couldn't be loaded. Refresh the page to try again.</p>"; });
})();
