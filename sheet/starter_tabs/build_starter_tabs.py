"""Builds the starter CSV files that you import into the Vayal Kural Google Sheet.

Run:  python build_starter_tabs.py
It writes one CSV per Sheet tab next to this file.

IMPORTANT - every advisory row starts with approved = NO.
The text was taken from TNAU (Tamil Nadu Agricultural University) pages and
pest-forecast bulletins, as quoted by web search, because the TNAU website
itself could not be opened from the build computer. An agriculture officer
must open each source_url, check the product and dose word for word, fill in
the per-tank dose, and only then change approved to YES.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent

NOV25 = "https://agritech.tnau.ac.in/crop_protection/pdf/2025/04.CPPS-Pest_Forecast_report-_November%202025.pdf"
JUN25 = "https://agritech.tnau.ac.in/crop_protection/pdf/2025/05.%20Pest%20Forecast%20report-%20June%202025.pdf"
APR25 = "https://agritech.tnau.ac.in/crop_protection/pdf/2025/05.%20Pest%20Forecast-April%202025.pdf"
NOV24 = "http://www.agritech.tnau.ac.in/crop_protection/pdf/2024/Pest%20Forecast%20Report%20November%202024.pdf"
APR23 = "http://www.agritech.tnau.ac.in/crop_protection/pdf/2023/CPPS-PSR%20Report-April%202023%20(1).pdf"
MAY23 = "http://www.agritech.tnau.ac.in/crop_protection/pdf/2023/CPPS-PSR%20-May%202023.pdf"
NOV22 = "http://www.agritech.tnau.ac.in/crop_protection/pdf/2022/PSR%20-Report%20%20Nov.%20-%20Final.pdf"
RICE_LF = "https://agritech.tnau.ac.in/crop_protection/rice/crop_prot_crop_insectpest%20_cereals_paddy_m5.html"
PADDY_AAS = "https://agritech.tnau.ac.in/govt_schemes_services/aas/paddy.html"
COCO = "https://agritech.tnau.ac.in/horticulture/horti_pcrops_coconut_pest_dis_mgnt.html"
COCO_RPW = "https://agritech.tnau.ac.in/crop_protection/coconut/crop_prot_crop_insect_oil_coconut_3.html"
TURM = "https://agritech.tnau.ac.in/horticulture/horti_spice%20crops_turmeric.html"

ADVISORY_COLS = [
    "id", "crop", "problem_en", "problem_ta", "symptoms_ta", "keywords",
    "advice_ta", "dose_exact", "dose_spoken_ta", "dose_per_10L_tank",
    "safety_ta", "source_url", "officer_notes", "approved", "approved_by", "approved_on",
]

SAFETY = ("தெளிக்கும்போது கையுறை, முகக்கவசம் அணியுங்கள். காற்று எதிர்த்திசையில் தெளிக்காதீர்கள். "
          "தெளித்த பிறகு கை, முகம் நன்றாகக் கழுவுங்கள். குழந்தைகள், கால்நடைகள் அருகில் வர விடாதீர்கள்.")

A = []
def adv(**kw):
    row = {c: "" for c in ADVISORY_COLS}
    row.update(kw)
    row.setdefault("safety_ta", SAFETY)
    if not row["safety_ta"]:
        row["safety_ta"] = SAFETY
    row["approved"] = "NO"
    A.append(row)

# ---------------- Paddy ----------------
adv(id="PADDY-STEMBORER", crop="paddy", problem_en="Yellow stem borer", problem_ta="தண்டு துளைப்பான்",
    symptoms_ta="நடுக்குருத்து காய்ந்து போகும் (டெட் ஹார்ட்). கதிர் வெளிவந்த பின் வெள்ளையாக, மணி இல்லாமல் இருக்கும் (வெண்கதிர்). இழுத்தால் எளிதாக வந்துவிடும்.",
    keywords="stem borer, dead heart, white ear, தண்டு துளைப்பான், குருத்து காய்தல், வெண்கதிர்",
    advice_ta="நாற்று நடும் முன் நாற்றின் நுனியைக் கிள்ளி விடுங்கள். வயலில் தெரியும் முட்டைக் குவியல்களை எடுத்து அழியுங்கள். விளக்குப் பொறி, இனக்கவர்ச்சிப் பொறி வையுங்கள். சேதம் பொருளாதாரச் சேத நிலையைத் தாண்டினால் மட்டும் மருந்து தெளியுங்கள்.",
    dose_exact="Flubendiamide 20% WG @ 50 g/acre OR Cartap hydrochloride 50% SP @ 400 g/acre",
    dose_spoken_ta="ஒரு ஏக்கருக்கு ஃப்ளூபென்டியமைடு இருபது சதவீதம் WG, ஐம்பது கிராம். அல்லது, ஒரு ஏக்கருக்கு கார்டாப் ஹைட்ரோகுளோரைடு ஐம்பது சதவீதம் SP, நானூறு கிராம்.",
    source_url=NOV25, officer_notes="Check against Nov 2025 CPPS forecast; fill water per acre and per-10L-tank dose.")

adv(id="PADDY-LEAFFOLDER", crop="paddy", problem_en="Leaf folder", problem_ta="இலை சுருட்டுப் புழு",
    symptoms_ta="இலைகள் நீளவாக்கில் சுருண்டு இருக்கும். உள்ளே பச்சைப் புழு இருக்கும். இலையில் வெள்ளைக் கோடுகள், சுரண்டிய தடம் தெரியும்.",
    keywords="leaf folder, leaf roller, rolled leaf, இலை சுருட்டுப் புழு, இலை சுருண்டு, வெள்ளைக் கோடு",
    advice_ta="தூர் கட்டும் பருவத்தில் பத்து சதவீத இலைகளுக்கு மேல் சேதம் இருந்தால் மட்டும் மருந்து தெளியுங்கள். இரண்டாவது தெளிப்பு தேவைப்பட்டால், அதே மருந்தை மீண்டும் பயன்படுத்தாதீர்கள்.",
    dose_exact="Flubendiamide 20% WG @ 50 g/acre",
    dose_spoken_ta="ஒரு ஏக்கருக்கு ஃப்ளூபென்டியமைடு இருபது சதவீதம் WG, ஐம்பது கிராம்.",
    source_url=RICE_LF + " ; " + NOV24,
    officer_notes="Threshold 10% leaf damage (vegetative). TNAU sources differ on chlorantraniliprole 18.5 SC (60 g/ac vs 50 ml/ac) so it was left out. Confirm.")

adv(id="PADDY-BPH", crop="paddy", problem_en="Brown planthopper", problem_ta="புகையான் (பழுப்புத் தத்துப்பூச்சி)",
    symptoms_ta="பயிரின் அடிப்பகுதியில் பழுப்பு நிறப் பூச்சிகள் கூட்டமாக இருக்கும். வயலில் வட்ட வட்டமாகப் பயிர் காய்ந்து எரிந்தது போல் தெரியும் (ஹாப்பர் பர்ன்).",
    keywords="brown planthopper, BPH, hopper burn, புகையான், தத்துப்பூச்சி, வட்டமாகக் காய்தல்",
    advice_ta="வயலில் தண்ணீரை வடித்து விடுங்கள், கட்டுப்பாடான பாசனம் செய்யுங்கள். அதிக யூரியா இடுவதைத் தவிருங்கள். மருந்தைப் பயிரின் அடிப்பகுதியை நோக்கித் தெளியுங்கள்.",
    dose_exact="Buprofezin 25 SC @ 800 ml/ha OR Pymetrozine 50% WG @ 300 g/ha (per HECTARE)",
    dose_spoken_ta="ஒரு ஹெக்டேருக்கு, அதாவது சுமார் இரண்டரை ஏக்கருக்கு, புப்ரோஃபெசின் இருபத்தைந்து SC, எண்ணூறு மில்லி. அல்லது ஒரு ஹெக்டேருக்கு பைமெட்ரோசின் ஐம்பது சதவீதம் WG, முன்னூறு கிராம்.",
    source_url=PADDY_AAS + " ; " + NOV24,
    officer_notes="Doses are per hectare in source. Officer: give per-acre and per-10L-tank figures before approving.")

adv(id="PADDY-BLAST", crop="paddy", problem_en="Rice blast", problem_ta="குலை நோய் (பிளாஸ்ட்)",
    symptoms_ta="இலைகளில் கண் வடிவ (படகு வடிவ) புள்ளிகள், நடுவில் சாம்பல் நிறம், ஓரம் பழுப்பு. கதிரின் கழுத்துப் பகுதி கருத்து, கதிர் முறிந்து தொங்கும்.",
    keywords="blast, neck blast, eye spot, குலை நோய், கழுத்து அழுகல், கண் வடிவப் புள்ளி",
    advice_ta="அதிக தழைச்சத்து (யூரியா) இடுவதைத் தவிருங்கள். நோய் தெரிந்தவுடன் கீழே உள்ள மருந்துகளில் ஏதாவது ஒன்றைத் தெளியுங்கள்.",
    dose_exact="Tricyclazole 75 WP @ 500 g/ha OR Azoxystrobin 25 SC @ 500 ml/ha OR Carbendazim 50 WP @ 500 g/ha (per HECTARE)",
    dose_spoken_ta="ஒரு ஹெக்டேருக்கு, அதாவது சுமார் இரண்டரை ஏக்கருக்கு, ட்ரைசைக்ளசோல் எழுபத்தைந்து WP, ஐநூறு கிராம். அல்லது அசாக்ஸிஸ்ட்ரோபின் இருபத்தைந்து SC, ஐநூறு மில்லி. அல்லது கார்பென்டசிம் ஐம்பது WP, ஐநூறு கிராம்.",
    source_url=NOV24, officer_notes="Per hectare in source. Give per-acre / per-tank before approving.")

adv(id="PADDY-BLB", crop="paddy", problem_en="Bacterial leaf blight", problem_ta="பாக்டீரியா இலைக் கருகல் நோய்",
    symptoms_ta="இலையின் நுனியிலிருந்து ஓரங்கள் வழியாக மஞ்சள், பின் வைக்கோல் நிறமாகக் காய்ந்து அலை அலையாகக் கீழே இறங்கும்.",
    keywords="bacterial leaf blight, BLB, leaf tip drying, இலைக் கருகல், நுனி காய்தல், ஓரம் காய்தல்",
    advice_ta="", dose_exact="", dose_spoken_ta="",
    source_url=NOV24, officer_notes="No TNAU dose was captured. Officer must write the advice (and dose if any) from the current TNAU bulletin, or leave unapproved so calls are escalated.")

# ---------------- Coconut ----------------
adv(id="COCONUT-RHINO", crop="coconut", problem_en="Rhinoceros beetle", problem_ta="காண்டாமிருக வண்டு",
    symptoms_ta="விரியாத குருத்து ஓலைகளில் துளைகள். ஓலை விரிந்ததும் கத்தரியால் வெட்டியது போல முக்கோண (V) வடிவ வெட்டுகள் தெரியும். குருத்தில் சக்கை வெளியே தள்ளியிருக்கும்.",
    keywords="rhinoceros beetle, V cut leaves, காண்டாமிருக வண்டு, ஓலை வெட்டு, குருத்து துளை",
    advice_ta="தோப்பில் உள்ள இறந்த தென்னை மரங்களை வெட்டி எரித்து விடுங்கள். எருக்குழிகளில் இருக்கும் புழுக்களையும் வண்டுகளையும் சேகரித்து அழியுங்கள். இரண்டு ஹெக்டேருக்கு ஒரு ரைனோலூர் இனக்கவர்ச்சிப் பொறி வையுங்கள்.",
    dose_exact="No chemical. Rhinolure pheromone trap @ 1 per 2 ha; sanitation.",
    dose_spoken_ta="இதற்கு மருந்து தெளிப்பு இல்லை. இரண்டு ஹெக்டேருக்கு, அதாவது சுமார் ஐந்து ஏக்கருக்கு, ஒரு ரைனோலூர் பொறி.",
    source_url=COCO, officer_notes="Non-chemical only. TNAU says chemical methods only for severe outbreaks - escalate those.")

adv(id="COCONUT-RPW", crop="coconut", problem_en="Red palm weevil", problem_ta="சிவப்புக் கூன் வண்டு",
    symptoms_ta="தண்டில் சிறு துளைகள், அதிலிருந்து பழுப்பு நிறப் பிசுபிசுப்பான திரவம் வடியும். துளையில் மென்ற நார்ச் சக்கை. குருத்து வாடி மஞ்சளாகும்.",
    keywords="red palm weevil, oozing trunk, சிவப்புக் கூன் வண்டு, தண்டில் துளை, திரவம் வடிதல்",
    advice_ta="வாடிய, பாதிக்கப்பட்ட மரங்களை வெட்டி எரியுங்கள். மரத்தின் தண்டில் காயம் படாமல் பாருங்கள், காயம் வழியாகத்தான் வண்டு முட்டையிடும். காண்டாமிருக வண்டைக் கட்டுப்படுத்துங்கள். மண் பானையில் வெல்லப்பாகு அல்லது கள் வைத்துப் பொறி வைக்கலாம்.",
    dose_exact="No chemical in captured text. Sanitation, avoid stem injury, molasses/toddy pot traps, pheromone traps.",
    dose_spoken_ta="இதற்கு இப்போது மருந்து அளவு சொல்வதில்லை. மரம் அதிகம் பாதிக்கப்பட்டிருந்தால் வேளாண் அலுவலரை அழைக்கச் சொல்கிறேன்.",
    source_url=COCO + " ; " + COCO_RPW, officer_notes="Trunk injection / root feeding doses not captured; affected palms should be escalated.")

adv(id="COCONUT-MITE", crop="coconut", problem_en="Eriophyid mite", problem_ta="எரியோஃபைட் சிலந்திப் பூச்சி (குரும்பை சிலந்தி)",
    symptoms_ta="இளம் காய்களின் காம்புப் பகுதியில் முக்கோண வடிவ மஞ்சள் திட்டுகள், பின் பழுப்பாகி வெடிப்பு. காய்கள் சிறுத்து, உருக்குலைந்து விழும்.",
    keywords="eriophyid mite, nut cracking, brown nuts, சிலந்தி, குரும்பை, காய் வெடிப்பு",
    advice_ta="ஒவ்வொரு மரத்துக்கும் ஆண்டுக்கு சரியான உரம் இடுங்கள். கூடுதல் பொட்டாஷ் மரத்தின் எதிர்ப்புச் சக்தியைக் கூட்டும். வேப்பம் புண்ணாக்கு, தொழு உரம் இடுங்கள்.",
    dose_exact="Per palm per year: Urea 1.3 kg, Super phosphate 2.0 kg, Muriate of potash 3.5 kg; Neem cake 5 kg and organic manure 50 kg.",
    dose_spoken_ta="ஒரு மரத்துக்கு, ஒரு வருடத்துக்கு: யூரியா ஒன்று புள்ளி மூன்று கிலோ, சூப்பர் பாஸ்பேட் இரண்டு கிலோ, பொட்டாஷ் மூன்றரை கிலோ. வேப்பம் புண்ணாக்கு ஐந்து கிலோ, தொழு உரம் ஐம்பது கிலோ.",
    source_url=COCO, officer_notes="Nutrition-based management. Confirm split doses / timing.")

adv(id="COCONUT-WILT", crop="coconut", problem_en="Thanjavur wilt / basal stem rot", problem_ta="தஞ்சாவூர் வாடல் நோய் (அடித்தண்டு அழுகல்)",
    symptoms_ta="அடித்தண்டில் இருந்து சிவப்பு கலந்த பழுப்பு நிறத் திரவம் வடியும். வெளிப்புற ஓலைகள் மஞ்சளாகி வாடித் தொங்கும். அடிமரத்தில் காளான் (கானோடெர்மா) முளைக்கலாம்.",
    keywords="thanjavur wilt, basal stem rot, ganoderma, bleeding, வாடல் நோய், அடித்தண்டு அழுகல், சிவப்புத் திரவம்",
    advice_ta="பாதிக்கப்பட்ட மரத்தைச் சுற்றி தனியாகக் குழி வெட்டி நோய் பரவாமல் தடுங்கள். பாசன நீர் பாதிக்கப்பட்ட மரத்திலிருந்து மற்ற மரங்களுக்குப் பாயாமல் பாருங்கள்.",
    dose_exact="Soil drench 40 litres of 1% Bordeaux mixture per palm (if biocontrol agents are not applied)",
    dose_spoken_ta="ஒரு மரத்துக்கு, ஒரு சதவீத போர்டோ கலவை, நாற்பது லிட்டர், மரத்தைச் சுற்றி மண்ணில் ஊற்ற வேண்டும்.",
    source_url=NOV25, officer_notes="Confirm drench interval and how to prepare 1% Bordeaux mixture; consider escalating all wilt cases.")

# ---------------- Banana ----------------
adv(id="BANANA-PSW", crop="banana", problem_en="Pseudostem weevil", problem_ta="வாழைத் தண்டுக் கூன் வண்டு",
    symptoms_ta="தண்டில் சிறு துளைகள், அவற்றிலிருந்து பிசின் போன்ற திரவம் வடியும். தண்டு பலவீனமாகி ஒடிந்து விழும்.",
    keywords="pseudostem weevil, stem borer banana, தண்டுக் கூன் வண்டு, தண்டில் துளை, பிசின் வடிதல்",
    advice_ta="காய்ந்த இலைகளை அவ்வப்போது அகற்றித் தோட்டத்தைச் சுத்தமாக வையுங்கள். எட்டாவது மாதம் வரை பக்கக் கன்றுகளை அகற்றி அழியுங்கள். வாழைத் தண்டைச் சிறு துண்டுகளாக வெட்டி வைத்து வண்டுகளைக் கவர்ந்து அழியுங்கள். அதிகம் பாதித்த மரங்களை வேரோடு பிடுங்கி, துண்டாக்கி எரியுங்கள்.",
    dose_exact="No chemical in captured text. Sanitation, sucker removal, chopped pseudostem traps.",
    dose_spoken_ta="இதற்கு மருந்து தெளிப்பு சொல்லப்படவில்லை.",
    source_url=NOV25, officer_notes="Non-chemical. Add chemical option only if TNAU bulletin gives one.")

adv(id="BANANA-SIGATOKA", crop="banana", problem_en="Sigatoka leaf spot", problem_ta="இலைப்புள்ளி நோய் (சிகடோகா)",
    symptoms_ta="இலைகளில் மஞ்சள் நிறக் கோடுகள், பின் நடுவில் சாம்பல் நிறம் கொண்ட கருப்பு-பழுப்பு நீள்வட்டப் புள்ளிகள். இலை காய்ந்துவிடும்.",
    keywords="sigatoka, leaf spot, இலைப்புள்ளி, சிகடோகா, இலை காய்தல்",
    advice_ta="அதிகம் பாதித்த கீழ் இலைகள் ஒன்றிரண்டை வெட்டி, புதைத்து அல்லது எரித்து விடுங்கள். பிறகு கீழே உள்ள மருந்தை மாதம் ஒருமுறை தெளியுங்கள். பத்து லிட்டர் மருந்துக் கரைசலுக்கு ஐந்து மில்லி ஒட்டும் திரவம் சேருங்கள்.",
    dose_exact="Carbendazim 50 WP @ 500 g/ha OR Mancozeb 75 WP @ 1 kg/ha, monthly interval; add wetting agent 5 ml per 10 L",
    dose_spoken_ta="ஒரு ஹெக்டேருக்கு, அதாவது சுமார் இரண்டரை ஏக்கருக்கு, கார்பென்டசிம் ஐம்பது WP, ஐநூறு கிராம். அல்லது மேன்கோசெப் எழுபத்தைந்து WP, ஒரு கிலோ. மாதம் ஒருமுறை.",
    source_url=JUN25, officer_notes="Per hectare in source. Give per-acre / per-tank before approving.")

# ---------------- Turmeric ----------------
adv(id="TURMERIC-RHIZOMEROT", crop="turmeric", problem_en="Rhizome rot", problem_ta="கிழங்கு அழுகல் நோய்",
    symptoms_ta="இலைகளின் ஓரங்கள் மஞ்சளாகிக் காய்ந்து, செடி வாடும். அடிப்பகுதி மென்மையாகி அழுகும், கிழங்கு அழுகி துர்நாற்றம் வீசும்.",
    keywords="rhizome rot, soft rot, கிழங்கு அழுகல், அடி அழுகல், வாடல்",
    advice_ta="வயலில் நீர் தேங்காமல் வடிகால் வசதி செய்யுங்கள். நடவுக்கு முன் விதைக் கிழங்குகளை மருந்துக் கரைசலில் முப்பது நிமிடம் ஊற வையுங்கள். மண்ணில் ட்ரைக்கோடெர்மா, பேசில்லஸ் சப்டிலிஸ் போன்ற உயிர் உரங்களை இடுங்கள்.",
    dose_exact="Seed rhizome treatment: Copper oxychloride 0.3% for 30 minutes",
    dose_spoken_ta="விதைக் கிழங்கை, காப்பர் ஆக்ஸிகுளோரைடு பூஜ்யம் புள்ளி மூன்று சதவீதக் கரைசலில், முப்பது நிமிடம் ஊற வைக்க வேண்டும்.",
    source_url=TURM, officer_notes="0.3% = 3 g per litre - officer to confirm and state. Standing-crop drench dose not captured -> escalate standing-crop cases.")

adv(id="TURMERIC-SHOOTBORER", crop="turmeric", problem_en="Shoot borer", problem_ta="மஞ்சள் தண்டு துளைப்பான்",
    symptoms_ta="தண்டில் துளை, அதிலிருந்து சக்கை வெளியே வரும். நடுக்குருத்து காய்ந்துவிடும்.",
    keywords="shoot borer, dead heart turmeric, தண்டு துளைப்பான், குருத்து காய்தல்",
    advice_ta="காய்ந்த தண்டுகளை, காய்ந்த பகுதிக்கு நான்கு சென்டிமீட்டர் கீழே வெட்டி அழித்து விடுங்கள்.",
    dose_exact="No chemical in captured text. Prune withered shoots 4 cm below dried portion.",
    dose_spoken_ta="இதற்கு மருந்து சொல்லப்படவில்லை.",
    source_url=TURM, officer_notes="Non-chemical.")

# ---------------- Tomato ----------------
adv(id="TOMATO-FRUITBORER", crop="tomato", problem_en="Fruit borer", problem_ta="காய்ப்புழு",
    symptoms_ta="காய்களில் வட்டமான துளைகள், புழு பாதி உடல் உள்ளே பாதி வெளியே இருக்கும். காய்கள் அழுகும்.",
    keywords="fruit borer, helicoverpa, holes in fruit, காய்ப்புழு, காயில் துளை",
    advice_ta="ஒரு ஏக்கருக்கு ஐந்து இனக்கவர்ச்சிப் பொறிகள் வையுங்கள். துளையுள்ள காய்களைப் பறித்து அழியுங்கள். பின் கீழே உள்ள மருந்துகளில் ஏதாவது ஒன்றைத் தெளியுங்கள்.",
    dose_exact="Emamectin benzoate 5 SG @ 4 g per 10 L water OR Spinosad 45 SC @ 2.5 ml per 10 L water; pheromone traps 5/acre",
    dose_spoken_ta="பத்து லிட்டர் தண்ணீருக்கு எமாமெக்டின் பென்சோயேட் ஐந்து SG, நான்கு கிராம். அல்லது பத்து லிட்டர் தண்ணீருக்கு ஸ்பைனோசாட் நாற்பத்தைந்து SC, இரண்டரை மில்லி.",
    dose_per_10L_tank="Emamectin benzoate 5 SG 4 g OR Spinosad 45 SC 2.5 ml",
    source_url=NOV25 + " ; " + APR25, officer_notes="Confirm both doses.")

adv(id="TOMATO-LEAFCURL", crop="tomato", problem_en="Leaf curl virus (whitefly)", problem_ta="இலை சுருள் நோய் (வெள்ளை ஈ)",
    symptoms_ta="இலைகள் சிறுத்து, மேல்நோக்கிச் சுருண்டு, சுருக்கமாக இருக்கும். செடி வளராமல் குட்டையாகும். இலையின் அடியில் சிறு வெள்ளை ஈக்கள் பறக்கும்.",
    keywords="leaf curl, whitefly, இலை சுருள், வெள்ளை ஈ, இலை சுருங்குதல்",
    advice_ta="நோய் வந்த செடிகளைப் பிடுங்கி அழியுங்கள். ஒரு ஹெக்டேருக்கு பன்னிரண்டு மஞ்சள் ஒட்டுப் பொறிகள் வையுங்கள். பிறகு வெள்ளை ஈயைக் கட்டுப்படுத்த மருந்து தெளியுங்கள். வைரஸை மருந்து குணப்படுத்தாது, பரப்பும் ஈயை மட்டுமே கட்டுப்படுத்தும்.",
    dose_exact="Imidacloprid 17.8 SL @ 125 ml/ha OR Thiamethoxam 25% WG @ 150 g/ha (per HECTARE), after roguing diseased plants; yellow sticky traps 12/ha",
    dose_spoken_ta="ஒரு ஹெக்டேருக்கு, அதாவது சுமார் இரண்டரை ஏக்கருக்கு, இமிடாகுளோபிரிட் பதினேழு புள்ளி எட்டு SL, நூற்று இருபத்தைந்து மில்லி. அல்லது தயாமெதாக்சாம் இருபத்தைந்து சதவீதம் WG, நூற்று ஐம்பது கிராம்.",
    source_url=NOV25, officer_notes="Per hectare in source. Give per-acre / per-tank before approving.")

adv(id="TOMATO-EARLYBLIGHT", crop="tomato", problem_en="Early blight", problem_ta="முன் இலைக் கருகல் நோய்",
    symptoms_ta="கீழ் இலைகளில் பழுப்பு நிற வட்டப் புள்ளிகள், உள்ளே வளையம் வளையமாக (இலக்குப் பலகை போல) இருக்கும். புள்ளியைச் சுற்றி மஞ்சள் நிறம்.",
    keywords="early blight, target spot, alternaria, முன் இலைக் கருகல், வளையப் புள்ளி",
    advice_ta="பாதித்த கீழ் இலைகளை அகற்றி அழியுங்கள். பிறகு மருந்தை ஒரு வார இடைவெளியில் இரண்டு முறை தெளியுங்கள்.",
    dose_exact="Mancozeb 75% WP @ 2 g per litre of water, twice at weekly interval",
    dose_spoken_ta="ஒரு லிட்டர் தண்ணீருக்கு மேன்கோசெப் எழுபத்தைந்து சதவீதம் WP, இரண்டு கிராம். அதாவது பத்து லிட்டர் டேங்குக்கு இருபது கிராம். ஒரு வார இடைவெளியில் இரண்டு முறை.",
    dose_per_10L_tank="Mancozeb 75% WP 20 g",
    source_url=APR23, officer_notes="Per-tank value is 2 g/L x 10 L; confirm.")

# ---------------- Onion ----------------
adv(id="ONION-THRIPS", crop="onion", problem_en="Thrips", problem_ta="இலைப்பேன்",
    symptoms_ta="இலைகளில் வெள்ளி நிற அல்லது வெளிர் வெள்ளைத் திட்டுகள், கோடுகள். இலை நுனி காய்ந்து சுருளும். இலை இடுக்குகளில் மிகச் சிறிய பூச்சிகள்.",
    keywords="thrips, silvery leaves, இலைப்பேன், வெள்ளித் திட்டு, இலை நுனி காய்தல்",
    advice_ta="நீல நிற ஒட்டுப் பொறிகள் வையுங்கள். பிறகு மருந்து தெளியுங்கள்.",
    dose_exact="Fipronil 5% SC @ 1500-2000 ml/ha (per HECTARE)",
    dose_spoken_ta="ஒரு ஹெக்டேருக்கு, அதாவது சுமார் இரண்டரை ஏக்கருக்கு, ஃபிப்ரோனில் ஐந்து சதவீதம் SC, ஆயிரத்து ஐநூறு முதல் இரண்டாயிரம் மில்லி.",
    source_url=NOV22, officer_notes="Source is 2022 and gives this for thrips transmitting TSV. Confirm current recommendation; give per-acre / per-tank.")

adv(id="ONION-PURPLEBLOTCH", crop="onion", problem_en="Purple blotch", problem_ta="ஊதா கருகல் நோய்",
    symptoms_ta="இலைகளில் சிறு வெள்ளைப் புள்ளிகள், பின் பெரிதாகி நடுவில் ஊதா நிறம், ஓரம் மஞ்சள் நிறம் கொண்ட நீள்வட்டத் திட்டுகள். இலை ஒடிந்து விழும்.",
    keywords="purple blotch, alternaria porri, ஊதா கருகல், ஊதாப் புள்ளி",
    advice_ta="கீழே உள்ள மருந்துகளில் ஏதாவது ஒன்றைத் தெளியுங்கள்.",
    dose_exact="Mancozeb 75% WP @ 2 g/litre OR Copper oxychloride 50% WP @ 2.5 g/litre OR Tebuconazole 25.9% EC @ 1 ml/litre",
    dose_spoken_ta="ஒரு லிட்டர் தண்ணீருக்கு மேன்கோசெப் எழுபத்தைந்து சதவீதம், இரண்டு கிராம். அல்லது காப்பர் ஆக்ஸிகுளோரைடு, இரண்டரை கிராம். அல்லது டெபுகோனசோல், ஒரு மில்லி.",
    source_url=MAY23, officer_notes="Search text said Tebuconazole '1 g/lit' for an EC (liquid) - confirm unit (ml). Fill per-tank values.")

DEADLINE_COLS = ["id", "scheme_en", "scheme_ta", "crop", "district", "last_date", "details_ta", "source_url", "approved"]
DEADLINES = [
    # Original date 15 Nov 2026 (Thanjavur Collector); extended to 1 Dec 2026.
    # Extension confirmed by the project owner on 2026-11-29.
    {"id": "PMFBY-SAMBA-2026", "scheme_en": "PMFBY crop insurance - Samba/Thaladi paddy",
     "scheme_ta": "பிரதம மந்திரி பயிர் காப்பீடு - சம்பா/தாளடி நெல்", "crop": "paddy", "district": "Thanjavur",
     "last_date": "2026-12-01", "details_ta": "அருகிலுள்ள பொது சேவை மையம் அல்லது வங்கியில் பதிவு செய்யுங்கள். ஆதார், சிட்டா அடங்கல், வங்கிப் புத்தகம் கொண்டு செல்லுங்கள்.",
     "source_url": "https://www.superprep.io/current-affairs/tamil-nadu-extends-samba-paddy-crop-insurance-deadline-till-december-1-2026 (extension confirmed by project owner 2026-11-29)",
     "approved": "YES"},
]

PRICE_COLS = ["date", "market", "commodity", "variety", "unit", "min_price", "max_price", "modal_price", "entered_by"]
FARMER_COLS = ["phone", "name", "village", "district", "crops", "joined_on", "notes"]
CALL_COLS = ["timestamp", "conversation_id", "farmer_phone", "farmer_name", "district", "is_repeat_caller",
             "topic", "crop", "problem_id", "advice_given", "market", "commodity", "price_told",
             "agent_unsure", "escalated", "helped", "farmer_comment"]
CALLBACK_COLS = ["timestamp", "conversation_id", "name", "phone", "village", "district", "crop",
                 "problem", "reason", "status", "officer_notes"]
FOLLOWUP_COLS = ["date", "farmer_phone", "conversation_id", "followed_advice", "trusts_vayal_kural_1to5",
                 "crop_loss_avoided_rs", "price_realised_rs_per_unit", "input_cost_saved_rs", "notes", "entered_by"]


SEED = HERE.parents[1] / "backend" / "seed_data"  # copy the server uses until the Sheet is connected


def write(name, cols, rows):
    SEED.mkdir(parents=True, exist_ok=True)
    for folder in (HERE, SEED):
        with open(folder / f"{name}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow(r)


if __name__ == "__main__":
    write("Advisories", ADVISORY_COLS, A)
    write("Deadlines", DEADLINE_COLS, DEADLINES)
    write("Prices_Manual", PRICE_COLS, [])
    write("Farmers", FARMER_COLS, [])
    write("Calls", CALL_COLS, [])
    write("Callbacks", CALLBACK_COLS, [])
    write("Followups", FOLLOWUP_COLS, [])
    print(f"Wrote {len(A)} draft advisories (all approved=NO) and 6 other tabs.")
