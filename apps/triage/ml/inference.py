import pickle
import json
from pathlib import Path

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"
MODEL_PATH    = ARTIFACTS_DIR / "triage_model.pkl"
META_PATH     = ARTIFACTS_DIR / "triage_meta.json"

RECOMMENDATIONS = {
    "low":      "Your symptoms appear mild. Rest, stay hydrated, and monitor for changes. Visit a dispensary or health centre if symptoms persist beyond 48 hours.",
    "medium":   "Your symptoms require medical attention. Visit a health centre or county hospital within 24 hours. Do not ignore worsening symptoms.",
    "high":     "Your symptoms are serious. Seek care at a county or referral hospital as soon as possible. Do not delay.",
    "critical": "EMERGENCY – go to the nearest emergency facility immediately. Call for help now.",
}

FACILITY_LEVEL_MAP = {
    "low":      "dispensary",
    "medium":   "health_center",
    "high":     "county_hospital",
    "critical": "referral_hospital",
}

# Module-level cache — model loaded once at startup, not per request
_model_cache = None


def get_model():
    global _model_cache
    if _model_cache is None:
        if not MODEL_PATH.exists():
            return None
        with open(MODEL_PATH, "rb") as f:
            _model_cache = pickle.load(f)
    return _model_cache


def assess_symptoms(symptoms_text: str) -> dict:
    """
    Run triage inference.
    Returns urgency, confidence, recommendation, facility_level.
    Falls back to keyword rules if model is not trained yet.
    """
    model = get_model()

    if model:
        urgency    = model.predict([symptoms_text])[0]
        proba      = model.predict_proba([symptoms_text])[0]
        classes    = list(model.classes_)
        confidence = float(proba[classes.index(urgency)])
    else:
        urgency, confidence = _keyword_fallback(symptoms_text)

    return {
        "urgency":        urgency,
        "confidence":     confidence,
        "recommendation": RECOMMENDATIONS[urgency],
        "facility_level": FACILITY_LEVEL_MAP[urgency],
    }


def get_model_meta() -> dict:
    if META_PATH.exists():
        with open(META_PATH) as f:
            return json.load(f)
    return {"status": "Model not trained yet. Run: python manage.py train_triage_model"}


def invalidate_model_cache():
    """Call this after retraining to force reload on next request."""
    global _model_cache
    _model_cache = None


def _keyword_fallback(text: str) -> tuple:
    """
    Rule-based fallback when model artifact is missing.
    Used during first-time setup before training.
    """
    t = text.lower()
    critical_keywords = [
        "unconscious", "not breathing", "severe bleeding", "bluish lips",
        "cardiac arrest", "no pulse", "stroke", "anaphylaxis", "overdose",
        "drowning", "collapsed", "not responding", "airway obstruction",
    ]
    high_keywords = [
        "chest pain", "difficulty breathing", "seizure", "severe headache",
        "high fever confusion", "vomiting blood", "deep laceration",
        "fracture", "severe burn", "severe abdominal",
    ]
    medium_keywords = [
        "fever", "vomiting", "diarrhea", "moderate pain", "persistent cough",
        "urinary", "infection", "dehydration", "swollen", "rash with fever",
    ]
    if any(k in t for k in critical_keywords):
        return "critical", 0.88
    if any(k in t for k in high_keywords):
        return "high", 0.80
    if any(k in t for k in medium_keywords):
        return "medium", 0.72
    return "low", 0.75
