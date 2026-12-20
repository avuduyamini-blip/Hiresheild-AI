import re, json, time
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE / "models" / "offer_model.joblib"

RULES = [
    ("registration_fee", r"\b(registration fee|processing fee|security deposit|pay .*?(?:fee|deposit)|training fee)\b", "Requests a registration, processing, training fee or deposit."),
    ("urgency", r"\b(urgent|immediately|today only|within \d+ hours|limited slots|act now|last chance)\b", "Uses pressure or urgency to make you act quickly."),
    ("personal_email", r"\b[\w.+-]+@(gmail\.com|yahoo\.com|outlook\.com|hotmail\.com|rediffmail\.com)\b", "Recruiter uses a personal/free email address rather than a company domain."),
    ("unrealistic_pay", r"\b(earn|salary|pay|income).{0,35}(?:\₹|rs\.?|inr)?\s?\d{2,3}(?:,\d{3})*(?:\s?lakh|\s?lakhs|\s?lpa)?\b", "Pay claim may be unusually high or lacks a credible role/experience context."),
    ("no_company_address", r"\b(no office address|address will be shared later|work from home.*no office|location not disclosed)\b", "Company office/location details are missing or withheld."),
    ("telegram_only", r"\b(telegram only|contact only on telegram|whatsapp only|message us on telegram)\b", "Recruitment communication is restricted to a messaging app."),
    ("personal_data", r"\b(send|share|upload).{0,30}(aadhaar|pan card|bank details|otp|password)\b", "Requests sensitive identity, banking or account information."),
    ("guaranteed_job", r"\b(100% guaranteed job|guaranteed placement|job guaranteed without interview)\b", "Promises a guaranteed job or placement without a normal selection process."),
    ("suspicious_link", r"\b(bit\.ly|tinyurl\.com|t\.me/|wa\.me/)\b", "Contains a shortened or messaging-platform link that should be checked carefully."),
]
WEIGHTS = {
    "registration_fee": 28, "urgency": 12, "personal_email": 18,
    "unrealistic_pay": 14, "no_company_address": 12, "telegram_only": 15,
    "personal_data": 22, "guaranteed_job": 18, "suspicious_link": 8
}

def _model_result(text):
    if not MODEL_PATH.exists():
        return None
    try:
        import joblib
        model = joblib.load(MODEL_PATH)
        pred = int(model.predict([text])[0])
        confidence = float(max(model.predict_proba([text])[0]))
        vectorizer = model.named_steps["tfidf"]
        clf = model.named_steps["clf"]
        vec = vectorizer.transform([text])
        names = vectorizer.get_feature_names_out()
        row = vec.tocsr()
        contributions = []
        for idx, value in zip(row.indices, row.data):
            contributions.append((names[idx], float(value * clf.coef_[0][idx])))
        contributions.sort(key=lambda x: abs(x[1]), reverse=True)
        return {"prediction": "suspicious" if pred else "genuine", "confidence": round(confidence, 3),
                "top_features": [w for w, _ in contributions[:5]]}
    except Exception:
        return None

def analyze_offer(text, url=""):
    started = time.perf_counter()
    combined = (text or "") + "\n" + (url or "")
    lower = combined.lower()
    flags = []
    score = 0
    for key, pattern, explanation in RULES:
        match = re.search(pattern, lower, re.I)
        if match:
            score += WEIGHTS[key]
            flags.append({"type": key, "matched_text": match.group(0), "explanation": explanation})
    score = min(score, 100)

    model = _model_result(combined)
    if model:
        # The transparent rule score remains visible; model prediction is shown separately.
        model_prediction = model["prediction"]
        features = model["top_features"]
    else:
        model_prediction = "not trained"
        words = re.findall(r"[a-zA-Z]{4,}", lower)
        feature_counts = {}
        for word in words:
            feature_counts[word] = feature_counts.get(word, 0) + 1
        features = [w for w, _ in sorted(feature_counts.items(), key=lambda x: x[1], reverse=True)[:5]]

    if score >= 60:
        verdict = "fake"
    elif score >= 25:
        verdict = "suspicious"
    else:
        verdict = "genuine"

    second_opinion = None
    if 40 <= score <= 60:
        # Transparent local fallback. Configure a real LLM provider before describing this as an LLM opinion.
        second_opinion = {
            "status": "local_fallback",
            "message": "Borderline case: manual verification is recommended. No external LLM is configured.",
            "logged": True
        }

    elapsed = round((time.perf_counter() - started) * 1000, 2)
    return {
        "verdict": verdict, "risk_score": score, "red_flags": flags,
        "advice": ("Do not pay money or share OTP/bank details. Verify the company through its official website and report suspicious activity."
                   if verdict != "genuine" else
                   "No listed red flags were detected. This does not prove the offer is genuine; verify it independently."),
        "report_links": [
            {"label": "National Cyber Crime Reporting Portal", "url": "https://cybercrime.gov.in/"},
            {"label": "Cyber fraud helpline: 1930", "url": "tel:1930"}
        ],
        "model": {"prediction": model_prediction, "confidence": model["confidence"] if model else None,
                  "top_features": features, "trained_model_loaded": bool(model)},
        "second_opinion": second_opinion,
        "processing_ms": elapsed,
        "note": "Risk score is a screening signal, not a legal finding or guarantee."
    }
