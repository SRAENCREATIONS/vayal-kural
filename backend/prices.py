"""Mandi prices: first the hand-typed Prices_Manual tab, then the government
Agmarknet feed on data.gov.in. Prices are never guessed: if neither source
has a price, the answer says so."""
import os
import time
from datetime import date

import httpx

AGMARK_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
_cache: dict[str, tuple[float, list[dict]]] = {}
FEED_CACHE_SECONDS = 1800

# Words a caller may use -> words that appear in Agmarknet commodity names
COMMODITY_ALIASES = {
    "paddy": ["paddy"], "rice": ["paddy", "rice"], "nel": ["paddy"],
    "coconut": ["coconut"], "copra": ["copra"],
    "banana": ["banana"], "turmeric": ["turmeric"],
    "tomato": ["tomato"], "onion": ["onion"], "small onion": ["onion"],
}


def _norm(s: str) -> str:
    return " ".join((s or "").lower().replace("-", " ").split())


def _commodity_words(commodity: str) -> list[str]:
    c = _norm(commodity)
    return COMMODITY_ALIASES.get(c, [c])


def manual_price(rows: list[dict], market: str, commodity: str, today: date) -> dict | None:
    words = _commodity_words(commodity)
    m = _norm(market)
    best = None
    for r in rows:
        if _norm(r.get("market")) != m:
            continue
        if not any(w in _norm(r.get("commodity")) for w in words):
            continue
        if not r.get("modal_price") and not r.get("max_price"):
            continue
        if r.get("date", "") > today.isoformat():
            continue
        if best is None or r.get("date", "") > best.get("date", ""):
            best = r
    if not best:
        return None
    return {
        "source": "Vayal Kural team price sheet",
        "date": best.get("date"), "market": best.get("market"), "commodity": best.get("commodity"),
        "variety": best.get("variety", ""), "unit": best.get("unit") or "per quintal",
        "min_price": best.get("min_price", ""), "max_price": best.get("max_price", ""),
        "modal_price": best.get("modal_price", ""),
        "is_today": best.get("date") == today.isoformat(),
    }


def _feed_rows() -> list[dict]:
    key = os.environ.get("DATA_GOV_API_KEY", "").strip()
    if not key:
        return []
    hit = _cache.get("tn")
    if hit and time.time() - hit[0] < FEED_CACHE_SECONDS:
        return hit[1]
    params = {"api-key": key, "format": "json", "limit": 2000, "filters[state.keyword]": "Tamil Nadu"}
    r = httpx.get(AGMARK_URL, params=params, timeout=20)
    r.raise_for_status()
    records = r.json().get("records", [])
    _cache["tn"] = (time.time(), records)
    return records


def _feed_date_iso(d: str) -> str:
    # Agmarknet gives dd/mm/yyyy
    try:
        dd, mm, yy = d.split("/")
        return f"{yy}-{mm}-{dd}"
    except ValueError:
        return d or ""


def feed_price(market: str, commodity: str, today: date) -> dict | None:
    try:
        rows = _feed_rows()
    except Exception:
        return None
    words = _commodity_words(commodity)
    m = _norm(market)
    matches = [r for r in rows
               if m and m in _norm(r.get("market"))
               and any(w in _norm(r.get("commodity")) for w in words)]
    if not matches:
        return None
    best = max(matches, key=lambda r: _feed_date_iso(r.get("arrival_date", "")))
    d = _feed_date_iso(best.get("arrival_date", ""))
    return {
        "source": "Government Agmarknet (data.gov.in)",
        "date": d, "market": best.get("market"), "commodity": best.get("commodity"),
        "variety": best.get("variety", ""), "unit": "per quintal (100 kg)",
        "min_price": best.get("min_price", ""), "max_price": best.get("max_price", ""),
        "modal_price": best.get("modal_price", ""),
        "is_today": d == today.isoformat(),
    }


def get_price(manual_rows: list[dict], market: str, commodity: str, today: date) -> dict:
    found = manual_price(manual_rows, market, commodity, today)
    if not (found and found["is_today"]):
        feed = feed_price(market, commodity, today)
        if feed and (not found or feed["date"] > (found.get("date") or "")):
            found = feed
    if not found:
        return {"found": False, "market": market, "commodity": commodity,
                "say": "இந்தச் சந்தைக்கு இந்தப் பொருளின் விலை இப்போது கிடைக்கவில்லை. விலையை ஊகித்துச் சொல்லாதே."}
    found["found"] = True
    found["say_date_rule"] = ("Always say the date of this price. If is_today is false, clearly tell the "
                              "farmer this is the latest available price, not today's.")
    return found
