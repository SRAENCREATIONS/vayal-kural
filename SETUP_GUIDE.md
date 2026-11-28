# Vayal Kural (வயல் குரல்): setup guide

This guide is in plain language. It explains what was built, and the steps **you**
need to do yourself. Those are the steps that need your own sign-in, keys, or
decisions. I never type passwords or keys for you.

---

## 1. What Vayal Kural is made of

Think of it as three parts working together:

| Part | What it does | Where it lives |
|---|---|---|
| **The voice** (ElevenLabs agent "Vayal Kural - farmer helpline (pilot)") | Talks to the farmer in Tamil using the Ishwari voice. Gemini 3.8 Flash is its brain. | Your ElevenLabs account |
| **The helper server** | When the voice needs a fact (spray advice, a price, a deadline) it asks this server, and the server also saves call records. | Render (free plan, like your restaurant server) |
| **The Google Sheet** | The "office register". The officer approves sprays here, someone types prices here, and every call and callback request lands here. | Your Google Drive |

How one call flows:

```
Farmer speaks ─► ElevenLabs voice (Gemini) ─► helper server ─► Google Sheet
                         ▲                          │
                         └──── exact answer ◄───────┘
```

### The safety lock (important)

The voice **cannot** invent a spray or a dose. It can only read out a row from the
**Advisories** tab that an officer has marked `approved = YES`. If no approved row
fits, the voice says "I'm not sure" and books an officer callback. Right now
**every row is set to NO**. Until an officer approves rows, every pest question
goes to an officer. That is safe, and it is the intended starting point.

---

## 2. One-time setup (your part), step by step

You will need: your Google account, your ElevenLabs login, and about one hour.

### Step A: Make up one secret phrase

Make up a long password-like phrase that only the three parts will know, for
example 30 random letters and numbers. Write it down somewhere safe. Below it is
called **YOUR-SECRET**. You will paste it in three places. Don't share it in chat.

### Step B: Create the Google Sheet

1. Go to sheets.google.com and create a blank sheet named **Vayal Kural Pilot**.
2. Click **Extensions → Apps Script**. Delete what's there and paste in all of
   `sheet/Code.gs` from this project. Click **Save**.
3. In Apps Script, click the gear icon (**Project Settings**). Under **Script
   properties**, add:
   - `VAYAL_SECRET` = YOUR-SECRET
   - `OFFICER_EMAIL` = the agriculture officer's email (separate several with commas)
4. Go back to the Sheet and reload it. A **Vayal Kural** menu appears. Click
   **Vayal Kural → Create missing tabs**. Google will ask you to allow the
   script. Allow it, because it is your own script.
5. Fill the **Advisories** tab: open the **Advisories** tab, then click **File →
   Import → Upload** and choose `sheet/starter_tabs/Advisories.csv`. Pick
   **Replace current sheet**. This loads the 18 draft entries.
   (Optionally do the same for `Deadlines.csv`.)
6. Publish the script: in Apps Script click **Deploy → New deployment → type: Web
   app**. Set **Execute as: Me** and **Who has access: Anyone**. Click
   **Deploy** and copy the **Web app URL**. Below it is called **SHEET-URL**.
   ("Anyone" is safe here, because the script refuses anything without YOUR-SECRET.)
7. Test the email: click **Vayal Kural → Send test email to officer**.

### Step C: Get the free government price key (Agmarknet)

1. Go to **data.gov.in**, sign up for free, and sign in.
2. Open **My Account**, then **API key**, and copy your key. Below it is called
   **PRICE-KEY**.
   (Without it, prices only come from the **Prices_Manual** tab.)

### Step D: Put the server on Render (free)

(We planned Google Cloud Run first, but Google refused to set up billing, so we
moved to Render, the same place as your restaurant server.)

The code is in your **private** GitHub repository
`https://github.com/SRAENCREATIONS/vayal-kural`.

1. Sign in at **dashboard.render.com**.
2. Click **New + → Blueprint**. Pick the `vayal-kural` repository. If you don't
   see it, click **Configure GitHub** and allow Render to see it.
3. Render reads the `render.yaml` file and shows a service called **vayal-kural**.
   It asks for three values. Type them in yourself:
   `VAYAL_SECRET` = YOUR-SECRET, `SHEET_URL` = SHEET-URL, `DATA_GOV_API_KEY` = PRICE-KEY.
   (If you don't have the Sheet or price key yet, you can fill these in later under
   **Environment** on the service page. Until `SHEET_URL` is set, nothing gets saved.)
4. Click **Apply**. After a few minutes the service shows **Live** with an address
   like `https://vayal-kural-xxxx.onrender.com`. Send me that address (it is not
   secret) and I'll point the voice's tools at it.

Free Render servers "sleep" after about 15 minutes with no calls. The next call
then waits about 30–50 seconds while the server wakes up. A paid Render plan
removes this; I'll never buy one without asking you.

### Step E: Give ElevenLabs the secret

1. In ElevenLabs, open **Agents → Settings → Secrets**, click **Add secret**,
   name it `vayal_secret`, and paste YOUR-SECRET.
2. Tell me when it's done. I'll make each tool send that secret as the
   `X-Vayal-Secret` header. (I don't type the secret myself.)

### Step F: Test in the browser

Open the agent in ElevenLabs and click **Test AI agent**. Try these:
- "என் தக்காளி இலையில வளையம் வளையமா பழுப்பு புள்ளி" (tomato early blight).
  Until it's approved, the agent should say it's not sure and offer a callback.
  Check that a row appears in the **Callbacks** tab and the officer gets an email.
- "ஈரோடு மஞ்சள் விலை என்ன?" (Erode turmeric price). It should give a price with a date.
- At the end, it must ask **"இந்த அழைப்பு உங்களுக்கு உதவியா இருந்துச்சா?"**,
  and a row should appear in the **Calls** tab.

---

## 3. The officer's job: approving advice

For each row in **Advisories**:
1. Open the `source_url` (TNAU page or bulletin) and check the product name and
   dose **word for word**. Read `officer_notes`: some entries are per hectare,
   or have a known mismatch between TNAU sources.
2. Fix `dose_exact`, `dose_spoken_ta` (what the voice says) and, if possible,
   fill in `dose_per_10L_tank` (most farmers use a 10-litre sprayer). The voice
   is not allowed to do maths, so if this is empty it won't give a per-tank amount.
3. Set `approved` = **YES**, and fill in `approved_by` and `approved_on`.
   Changes reach the voice within about 2 minutes.
4. To stop an entry, set `approved` back to **NO**.

Why the officer must check: TNAU's website could not be opened from the build
computer, so the draft was written from TNAU text that search results quoted.
Some of that text was clearly jumbled, so a human check is required before any
dose goes to a farmer.

To add a new problem, add a row with a new `id` (e.g. `BANANA-BUNCHYTOP`), the
crop in English (`paddy`, `coconut`, `banana`, `turmeric`, `tomato` or `onion`), and
all the Tamil fields.

## 4. Daily and weekly jobs

| Who | When | What |
|---|---|---|
| Price volunteer | Each morning | Add today's prices to **Prices_Manual** (date as `2026-12-01`, market, commodity, unit, min, max, modal). The voice prefers these over the government feed. |
| Officer | 2–3 times a day | Check **Callbacks** (and email). Call the farmer back, then set `status` to DONE and add notes. |
| Pilot lead | When a notice comes out | Add deadlines to **Deadlines** with `last_date` and `approved` = YES. The voice mentions any deadline due in the next 3 weeks for that farmer's crop and district. |
| Pilot lead | Week 1 | Fill **Farmers** with the 50 farmers (phone, name, village, district, crops). The voice then greets them by name and spots repeat callers. |
| Pilot team | Weekly | Phone a sample of callers and fill **Followups**: did they follow the advice, trust score 1–5, crop loss avoided (₹), price realised, input cost saved. One call can't measure these, so a follow-up is needed. |

## 5. What gets measured, and where

- **Repeat use**: the **Calls** tab, `is_repeat_caller` column (filled in automatically).
- **"Did this help?"**: **Calls → helped**, and ElevenLabs also stores it per call
  (Agent → Analysis → `did_this_help`).
- **Safety checks**: ElevenLabs scores every call on "No invented pesticide or
  dose", "Read back and confirmed" and "Asked 'Did this help?'". Look in the call
  history for any call marked failed.
- **Trust, crop loss avoided, price realised, input cost saved**: the **Followups** tab.

## 6. Outbound reminder calls (later)

These need the Indian +91 phone number first (Twilio business KYC). After that:
1. Open `https://<server address>/admin/reminders?days=7` with the secret
   header. It lists which farmers have a deadline in the next 7 days.
2. Use ElevenLabs **Batch calling** with that list, filling in `reminder_scheme`,
   `reminder_last_date` and `reminder_details` for each farmer. The agent already
   knows to read these out first.
Each outbound call costs money (Twilio + ElevenLabs minutes). I'll ask before
starting any batch.

## 7. Phone number (later)

When the +91 number is ready in Twilio, it gets connected in ElevenLabs →
**Phone numbers → Import from Twilio** and assigned to this agent. Tell me when
you're there and I'll guide you through it.

## 8. Files in this project

- `backend/`: the helper server (Python). `tests/` holds the automatic checks
  (`python -m pytest -q`).
- `sheet/Code.gs`: the script you paste into the Google Sheet.
- `sheet/starter_tabs/`: the starting rows for each tab. Run
  `build_starter_tabs.py` to rebuild them.
- `agent/system_prompt.md`: a copy of the instructions the voice follows.
