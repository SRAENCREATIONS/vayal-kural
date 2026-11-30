"""Run:  cd backend && python -m pytest -q"""
import csv
import importlib
import os
import shutil
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
STARTER = BACKEND.parent / "sheet" / "starter_tabs"
sys.path.insert(0, str(BACKEND))


def _write(folder, tab, rows):
    with open(folder / f"{tab}.csv", newline="", encoding="utf-8-sig") as f:
        header = next(csv.reader(f))
    with open(folder / f"{tab}.csv", "a", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=header)
        for r in rows:
            w.writerow({k: r.get(k, "") for k in header})


def _approve(folder, ids):
    p = folder / "Advisories.csv"
    with open(p, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
        header = list(rows[0].keys())
    for r in rows:
        if r["id"] in ids:
            r["approved"] = "YES"
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    for f in STARTER.glob("*.csv"):
        shutil.copy(f, tmp_path / f.name)
    monkeypatch.setenv("LOCAL_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("FAKE_TODAY", "2026-12-01")
    monkeypatch.setenv("VAYAL_SECRET", "test-secret")
    monkeypatch.delenv("SHEET_URL", raising=False)
    monkeypatch.delenv("DATA_GOV_API_KEY", raising=False)
    import main
    importlib.reload(main)
    from fastapi.testclient import TestClient
    c = TestClient(main.app, headers={"X-Vayal-Secret": "test-secret"})
    c.data = tmp_path
    return c


def test_secret_required(client):
    from fastapi.testclient import TestClient
    import main
    r = TestClient(main.app).post("/tools/list_problems", json={"crop": "paddy"})
    assert r.status_code == 401


def test_unapproved_advice_is_never_given(client):
    # Starter data: everything approved=NO
    r = client.post("/tools/list_problems", json={"crop": "paddy"}).json()
    assert r["crop_supported"] and r["problems"] == []
    r = client.post("/tools/get_advice", json={"problem_id": "PADDY-STEMBORER"}).json()
    assert r["found"] is False
    assert "say_this" not in r and "dose_exact" not in r


def test_approved_advice_is_read_exactly(client):
    _approve(client.data, {"TOMATO-EARLYBLIGHT"})
    r = client.post("/tools/list_problems", json={"crop": "தக்காளி"}).json()
    assert [p["problem_id"] for p in r["problems"]] == ["TOMATO-EARLYBLIGHT"]
    a = client.post("/tools/get_advice", json={"problem_id": "tomato-earlyblight"}).json()
    assert a["found"] and a["say_this"].count("இரண்டு கிராம்") == 2  # dose said twice
    assert "கையுறை" in a["say_this"]  # safety advice included
    assert a["dose_exact"].startswith("Mancozeb 75% WP @ 2 g per litre")


def test_unsupported_crop(client):
    r = client.post("/tools/list_problems", json={"crop": "sugarcane"}).json()
    assert r["crop_supported"] is False


def test_price_manual_then_missing(client):
    _write(client.data, "Prices_Manual", [{"date": "2026-12-01", "market": "Oddanchatram", "commodity": "Tomato",
                                           "unit": "per kg", "min_price": "18", "max_price": "26", "modal_price": "22"}])
    r = client.post("/tools/get_market_price", json={"market": "oddanchatram", "commodity": "tomato"}).json()
    assert r["found"] and r["modal_price"] == "22" and r["is_today"]
    r = client.post("/tools/get_market_price", json={"market": "Erode", "commodity": "turmeric"}).json()
    assert r["found"] is False


def test_old_manual_price_is_flagged_not_today(client):
    _write(client.data, "Prices_Manual", [{"date": "2026-11-28", "market": "Erode", "commodity": "Turmeric",
                                           "unit": "per quintal", "modal_price": "13500"}])
    r = client.post("/tools/get_market_price", json={"market": "Erode", "commodity": "turmeric"}).json()
    assert r["found"] and r["is_today"] is False and r["date"] == "2026-11-28"


def test_context_deadlines_and_repeat_caller(client):
    _write(client.data, "Farmers", [{"phone": "+91 98765 43210", "name": "Murugan", "village": "Orathanadu",
                                     "district": "Thanjavur", "crops": "paddy, coconut"}])
    _write(client.data, "Deadlines", [
        {"id": "D1", "scheme_ta": "பயிர் காப்பீடு", "crop": "paddy", "district": "Thanjavur",
         "last_date": "2026-12-10", "approved": "YES"},
        {"id": "D2", "scheme_ta": "வேறு", "crop": "banana", "district": "all", "last_date": "2026-12-05", "approved": "YES"},
        {"id": "D3", "scheme_ta": "தொலைவு", "crop": "paddy", "district": "all", "last_date": "2027-03-01", "approved": "YES"},
    ])
    ctx = client.post("/tools/get_caller_context", json={"farmer_phone": "9876543210"}).json()
    assert ctx["farmer"]["name"] == "Murugan" and ctx["previous_calls"] == 0
    # 0 = the real PMFBY Samba deadline (2026-12-01) in the starter data; 9 = this test's row
    assert [d["days_left"] for d in ctx["upcoming_deadlines"]] == [0, 9]
    client.post("/tools/log_call", json={"farmer_phone": "+919876543210", "topic": "pest", "helped": "YES"})
    client.post("/tools/log_call", json={"farmer_phone": "9876543210", "topic": "price", "helped": "NO"})
    calls = list(csv.DictReader(open(client.data / "Calls.csv", encoding="utf-8-sig")))
    assert [c["is_repeat_caller"] for c in calls] == ["NO", "YES"]
    rem = client.get("/admin/reminders?days=10").json()
    assert rem["count"] == 2 and [r["days_left"] for r in rem["recipients"]] == [0, 9]


def test_callback_saved(client):
    r = client.post("/tools/request_officer_callback", json={
        "name": "Selvi", "phone": "9000000000", "village": "Gobi", "district": "Erode",
        "crop": "turmeric", "problem": "leaves turning white", "reason": "not in list"}).json()
    assert r["saved"]
    rows = list(csv.DictReader(open(client.data / "Callbacks.csv", encoding="utf-8-sig")))
    assert rows[0]["status"] == "NEW" and rows[0]["village"] == "Gobi"


def test_agmarknet_feed_used_when_no_manual_price(client, monkeypatch):
    import prices
    from datetime import date
    monkeypatch.setattr(prices, "_feed_rows", lambda: [
        {"state": "Tamil Nadu", "district": "Erode", "market": "Erode", "commodity": "Turmeric",
         "variety": "Finger", "arrival_date": "30/11/2026", "min_price": "12000", "max_price": "14000", "modal_price": "13000"},
        {"state": "Tamil Nadu", "district": "Erode", "market": "Erode", "commodity": "Turmeric",
         "variety": "Finger", "arrival_date": "01/12/2026", "min_price": "12500", "max_price": "14500", "modal_price": "13600"},
    ])
    r = prices.get_price([], "Erode", "turmeric", date(2026, 12, 1))
    assert r["found"] and r["modal_price"] == "13600" and r["is_today"] and "Agmarknet" in r["source"]
