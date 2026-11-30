"""Vayal Kural backend - the tools the ElevenLabs voice agent calls.

Safety design: the agent never makes up a spray or dose. It can only read out
advice rows that an agriculture officer has marked approved = YES in the
Advisories tab of the Google Sheet. Anything else -> officer callback.
"""
import os
import re
from datetime import date, datetime, timedelta, timezone

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

import prices
from sheet import make_sheet

IST = timezone(timedelta(hours=5, minutes=30))
SUPPORTED_CROPS = ["paddy", "coconut", "banana", "turmeric", "tomato", "onion"]
CROP_TA = {"paddy": "நெல்", "coconut": "தென்னை", "banana": "வாழை",
           "turmeric": "மஞ்சள்", "tomato": "தக்காளி", "onion": "வெங்காயம்"}
DEADLINE_WINDOW_DAYS = 21

app = FastAPI(title="Vayal Kural")
sheet = make_sheet()


def today_ist() -> date:
    override = os.environ.get("FAKE_TODAY")  # for tests only
    return date.fromisoformat(override) if override else datetime.now(IST).date()


def now_ist_str() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")


def check_secret(x_vayal_secret: str | None = Header(default=None)):
    expected = os.environ.get("VAYAL_SECRET", "")
    if expected and x_vayal_secret != expected:
        raise HTTPException(status_code=401, detail="bad secret")


def phone10(p: str | None) -> str:
    digits = re.sub(r"\D", "", p or "")
    return digits[-10:] if len(digits) >= 10 else digits


def is_yes(v: str | None) -> bool:
    return (v or "").strip().upper() in {"YES", "Y", "TRUE", "ஆம்"}


def norm_crop(c: str | None) -> str:
    c = (c or "").strip().lower()
    for key, ta in CROP_TA.items():
        if c in (key, ta) or (key == "paddy" and c in ("rice", "nel")) or (key == "onion" and "onion" in c):
            return key
    return c


def upcoming_deadlines(crop: str | None, district: str | None) -> list[dict]:
    t = today_ist()
    out = []
    crops = {norm_crop(x) for x in re.split(r"[,;/]", crop or "") if x.strip()}
    for r in sheet.read("Deadlines"):
        if not is_yes(r.get("approved")) or not r.get("last_date"):
            continue
        try:
            d = date.fromisoformat(r["last_date"].strip())
        except ValueError:
            continue
        days_left = (d - t).days
        if not 0 <= days_left <= DEADLINE_WINDOW_DAYS:
            continue
        rc, rd = norm_crop(r.get("crop")), (r.get("district") or "").strip().lower()
        if crops and rc not in ("", "all") and rc not in crops:
            continue
        if district and rd not in ("", "all") and rd != district.strip().lower():
            continue
        out.append({"scheme_ta": r.get("scheme_ta"), "scheme_en": r.get("scheme_en"),
                    "last_date": d.isoformat(), "days_left": days_left,
                    "details_ta": r.get("details_ta"), "source_url": r.get("source_url")})
    return sorted(out, key=lambda x: x["days_left"])


# ---------------- request bodies ----------------
class ContextIn(BaseModel):
    farmer_phone: str | None = None

class CropIn(BaseModel):
    crop: str

class AdviceIn(BaseModel):
    problem_id: str

class PriceIn(BaseModel):
    market: str
    commodity: str

class DeadlineIn(BaseModel):
    crop: str | None = None
    district: str | None = None

class CallbackIn(BaseModel):
    name: str
    phone: str
    village: str
    problem: str
    district: str | None = ""
    crop: str | None = ""
    reason: str | None = ""
    conversation_id: str | None = ""

class LogIn(BaseModel):
    conversation_id: str | None = ""
    farmer_phone: str | None = ""
    farmer_name: str | None = ""
    district: str | None = ""
    topic: str | None = ""
    crop: str | None = ""
    problem_id: str | None = ""
    advice_given: str | None = "NO"
    market: str | None = ""
    commodity: str | None = ""
    price_told: str | None = ""
    agent_unsure: str | None = "NO"
    escalated: str | None = "NO"
    helped: str | None = "NO_ANSWER"
    farmer_comment: str | None = ""


# ---------------- tools ----------------
@app.get("/")
def home():
    return {"service": "Vayal Kural helper server", "status": "running",
            "note": "This server answers the Vayal Kural voice agent. It is not a website.",
            "today": today_ist().isoformat()}


@app.get("/health")
def health():
    return {"ok": True, "today": today_ist().isoformat()}


@app.post("/tools/get_caller_context", dependencies=[Depends(check_secret)])
def get_caller_context(body: ContextIn):
    t = today_ist()
    p = phone10(body.farmer_phone)
    farmer = None
    if p:
        for r in sheet.read("Farmers"):
            if phone10(r.get("phone")) == p:
                farmer = {k: r.get(k, "") for k in ("name", "village", "district", "crops")}
                break
    previous_calls = sum(1 for r in sheet.read("Calls") if p and phone10(r.get("farmer_phone")) == p)
    return {
        "today": t.isoformat(), "weekday": t.strftime("%A"),
        "farmer_registered": farmer is not None, "farmer": farmer,
        "previous_calls": previous_calls,
        "supported_crops": [{"crop": c, "tamil": CROP_TA[c]} for c in SUPPORTED_CROPS],
        "upcoming_deadlines": upcoming_deadlines(farmer["crops"], farmer["district"]) if farmer else [],
    }


@app.post("/tools/list_problems", dependencies=[Depends(check_secret)])
def list_problems(body: CropIn):
    crop = norm_crop(body.crop)
    if crop not in SUPPORTED_CROPS:
        return {"crop_supported": False, "crop": body.crop,
                "instruction": "This crop is not covered in the pilot. Say so and offer an officer callback."}
    rows = [r for r in sheet.read("Advisories") if norm_crop(r.get("crop")) == crop and is_yes(r.get("approved"))]
    return {
        "crop_supported": True, "crop": crop, "crop_tamil": CROP_TA[crop],
        "problems": [{"problem_id": r["id"], "name_tamil": r.get("problem_ta"), "name_english": r.get("problem_en"),
                      "symptoms_tamil": r.get("symptoms_ta"), "keywords": r.get("keywords")} for r in rows],
        "instruction": ("Match the farmer's description to ONE of these problems only if the symptoms clearly fit. "
                        "Read the symptoms back and get a clear yes before calling get_advice. "
                        "If nothing clearly fits, or the list is empty, say you are not sure and offer an officer callback."),
    }


@app.post("/tools/get_advice", dependencies=[Depends(check_secret)])
def get_advice(body: AdviceIn):
    for r in sheet.read("Advisories"):
        if r.get("id", "").strip().upper() == body.problem_id.strip().upper():
            if not is_yes(r.get("approved")) or not (r.get("advice_ta") or r.get("dose_spoken_ta")):
                break
            dose = (r.get("dose_spoken_ta") or "").strip()
            parts = [r.get("advice_ta") or ""]
            if dose:
                parts += [f"மருந்து அளவு: {dose}", f"மறுபடியும் சொல்றேன், கவனமா கேளுங்க: {dose}"]
            parts += [r.get("safety_ta") or "",
                      "இது தமிழ்நாடு வேளாண்மைப் பல்கலைக்கழகப் பரிந்துரையின் படி. உரிமம் பெற்ற கடையில் மட்டும் வாங்கி, "
                      "லேபிளைப் படித்துப் பயன்படுத்துங்கள்."]
            return {
                "found": True, "problem_id": r["id"], "name_tamil": r.get("problem_ta"),
                "say_this": " ".join(p.strip() for p in parts if p.strip()),
                "dose_exact": r.get("dose_exact"), "dose_per_10L_tank": r.get("dose_per_10L_tank"),
                "source": r.get("source_url"),
                "instruction": ("Speak say_this COMPLETELY, word for word, in one turn - it already contains the "
                                "advice, the dose said twice, and the safety advice. Do not shorten it, do not change, "
                                "round or convert any number, and do not add any product."),
            }
    return {"found": False, "problem_id": body.problem_id,
            "instruction": "No approved advice. Tell the farmer you are not sure and offer an officer callback. Never suggest any product or dose."}


@app.post("/tools/get_market_price", dependencies=[Depends(check_secret)])
def get_market_price(body: PriceIn):
    return prices.get_price(sheet.read("Prices_Manual"), body.market, body.commodity, today_ist())


@app.post("/tools/get_deadlines", dependencies=[Depends(check_secret)])
def get_deadlines(body: DeadlineIn):
    items = upcoming_deadlines(body.crop, body.district)
    return {"today": today_ist().isoformat(), "window_days": DEADLINE_WINDOW_DAYS, "deadlines": items,
            "instruction": "If the list is empty, say no deadline is on record for the next three weeks and suggest checking with the local agriculture office. Never guess a date."}


@app.post("/tools/request_officer_callback", dependencies=[Depends(check_secret)])
def request_officer_callback(body: CallbackIn):
    sheet.append("Callbacks", {
        "timestamp": now_ist_str(), "conversation_id": body.conversation_id, "name": body.name,
        "phone": body.phone, "village": body.village, "district": body.district, "crop": body.crop,
        "problem": body.problem, "reason": body.reason, "status": "NEW", "officer_notes": "",
    })
    return {"saved": True, "say": "வேளாண் அலுவலர் உங்களைத் திரும்ப அழைப்பார் என்று சொல்லுங்கள். குறிப்பிட்ட நேரம் வாக்குறுதி கொடுக்காதீர்கள்."}


@app.post("/tools/log_call", dependencies=[Depends(check_secret)])
def log_call(body: LogIn):
    p = phone10(body.farmer_phone)
    repeat = p and any(phone10(r.get("farmer_phone")) == p for r in sheet.read("Calls", fresh=True))
    row = body.model_dump()
    row.update({"timestamp": now_ist_str(), "is_repeat_caller": "YES" if repeat else "NO",
                "crop": norm_crop(body.crop) if body.crop else ""})
    sheet.append("Calls", row)
    return {"saved": True}


@app.get("/admin/reminders", dependencies=[Depends(check_secret)])
def reminders(days: int = 7):
    """Farmers with an approved deadline in the next `days` days - for outbound reminder calls."""
    out = []
    for f in sheet.read("Farmers"):
        for d in upcoming_deadlines(f.get("crops"), f.get("district")):
            if d["days_left"] <= days:
                out.append({"phone_number": f.get("phone"), "name": f.get("name"),
                            "scheme_tamil": d["scheme_ta"], "last_date": d["last_date"],
                            "days_left": d["days_left"], "details_tamil": d["details_ta"]})
    return {"today": today_ist().isoformat(), "count": len(out), "recipients": out}
