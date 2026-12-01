"""U.S. Energy Information Administration: daily Brent and WTI spot prices ($/barrel), and
weekly or monthly on-highway No. 2 diesel retail prices ($/gallon).

Source attribution required: "U.S. Energy Information Administration (EIA)".
"""
from . import net

URL = "https://api.eia.gov/v2/petroleum/pri/spt/data/"
SERIES = {"brent": "RBRTE", "wti": "RWTC"}


def fetch_daily(api_key, start):
    params = {
        "api_key": api_key,
        "frequency": "daily",
        "data[0]": "value",
        "facets[series][]": list(SERIES.values()),
        "start": start,
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "length": 5000,
    }
    return parse(net.get_json(URL, params))


def parse(payload):
    by_code = {v: k for k, v in SERIES.items()}
    out = {k: {} for k in SERIES}
    for row in payload.get("response", {}).get("data", []):
        key = by_code.get(row.get("series"))
        try:
            value = float(row.get("value"))
        except (TypeError, ValueError):
            continue
        if key:
            out[key][row["period"]] = value
    return out


DIESEL_URL = "https://api.eia.gov/v2/petroleum/pri/gnd/data/"
# On-highway No. 2 diesel, retail, $/gallon: U.S. average, Lower Atlantic (PADD 1C: the Carolinas,
# Georgia, Florida, Virginia, West Virginia) and Gulf Coast (PADD 3, which includes Texas).
DIESEL_SERIES = {"us": "EMD_EPD2D_PTE_NUS_DPG", "lower_atlantic": "EMD_EPD2D_PTE_R1Z_DPG", "gulf_coast": "EMD_EPD2D_PTE_R30_DPG"}


def fetch_diesel(api_key, start, frequency="weekly"):
    """Diesel prices by region. Weekly periods are dates (YYYY-MM-DD), monthly are YYYY-MM."""
    params = {
        "api_key": api_key,
        "frequency": frequency,
        "data[0]": "value",
        "facets[series][]": list(DIESEL_SERIES.values()),
        "start": start if frequency == "weekly" else start[:7],
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "length": 5000,
    }
    payload = net.get_json(DIESEL_URL, params)
    by_code = {v: k for k, v in DIESEL_SERIES.items()}
    out = {k: {} for k in DIESEL_SERIES}
    for row in payload.get("response", {}).get("data", []):
        key = by_code.get(row.get("series"))
        try:
            value = float(row.get("value"))
        except (TypeError, ValueError):
            continue
        if key:
            out[key][row["period"]] = value
    return out
