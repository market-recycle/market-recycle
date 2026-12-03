"""Provisional stream indexes (methodology 1.1 draft).

Each stream index compares its inputs with their level in the base month:
    I_t = base_value * sum_k w_k * (X_k,t / X_k,base)
Census inputs are three-month value/quantity totals. A quarter's settlement value is the
simple average of its three monthly values. Provisional values may be revised until the
methodology takes effect; after that, published values are never changed.

Run: python -m index.streams   writes site/data/streams.json
"""
import json
import os
import statistics

from marketdata import census, months, store

from .inputs import ROOT, path

SITE_DATA = os.path.join(ROOT, "site", "data")


def load_cfg():
    with open(os.path.join(ROOT, "config", "streams.json"), encoding="utf-8") as fh:
        return json.load(fh)


def input_series(name, window):
    """Monthly level of a named input (None where incomplete)."""
    if name == "sbr_import":
        data = (store.load(path("census_400219x_imports.json")) or {}).get("months", {})
        return lambda m: census.unit_value(data, m, window)
    if name == "br_import":
        data = (store.load(path("census_4002200000_imports.json")) or {}).get("months", {})
        return lambda m: census.unit_value(data, m, window)
    if name in ("tsr20", "rss3", "brent", "wti"):
        wb = (store.load(path("worldbank_monthly.json")) or {}).get(name, {}).get("months", {})
        return lambda m: wb.get(m)
    raise KeyError(name)


def quarter(m):
    y, mo = m.split("-")
    return f"{y}-Q{(int(mo) - 1) // 3 + 1}"


def compute(cfg=None):
    cfg = cfg or load_cfg()
    base, window = cfg["base_month"], cfg["census_window_months"]
    out = []
    for ix in cfg["indexes"]:
        fns = {k: input_series(k, window) for k in ix["inputs"]}
        base_lv = {k: f(base) for k, f in fns.items()}
        monthly = []
        for m in months.span(cfg["first_month"], months.add(months.current(), -1)):
            parts = []
            for k, w in ix["inputs"].items():
                v = fns[k](m)
                if v is None or not base_lv[k]:
                    parts = None
                    break
                parts.append(w * v / base_lv[k])
            if parts is not None:
                monthly.append([m, round(cfg["base_value"] * sum(parts), 2)])
        byq = {}
        for m, v in monthly:
            byq.setdefault(quarter(m), []).append(v)
        quarterly = [[q, round(statistics.fmean(vs), 2)] for q, vs in byq.items() if len(vs) == 3]
        latest = monthly[-1] if monthly else None
        prev = monthly[-2] if len(monthly) > 1 else None
        out.append({
            "id": ix["id"], "name": ix["name"], "short_name": ix["short_name"], "streams": ix["streams"],
            "inputs": ix["inputs"], "input_notes": ix["input_notes"],
            "latest": latest and {"month": latest[0], "value": latest[1],
                                  "change_pct": round((latest[1] / prev[1] - 1) * 100, 2) if prev else None},
            "latest_quarter": quarterly[-1] if quarterly else None,
            "monthly": monthly, "quarterly": quarterly,
        })
    return {"status": cfg["status"], "methodology_version": cfg["methodology_version"],
            "base_month": base, "base_value": cfg["base_value"], "indexes": out,
            "in_development": cfg["in_development"], "contract_terms": cfg["contract_terms"]}


if __name__ == "__main__":
    rec = compute()
    os.makedirs(SITE_DATA, exist_ok=True)
    store.save(os.path.join(SITE_DATA, "streams.json"), rec)
    for ix in rec["indexes"]:
        print(ix["short_name"], ix["latest"], ix["latest_quarter"])
