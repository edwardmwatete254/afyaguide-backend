import os
import pickle
import json
import csv
from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import GradientBoostingClassifier, VotingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score, f1_score, classification_report
from sklearn.preprocessing import LabelEncoder
import numpy as np

DATA_PATH      = Path(__file__).parent / "data" / "training_samples.csv"
ARTIFACTS_DIR  = Path(__file__).parent / "artifacts"
MODEL_PATH     = ARTIFACTS_DIR / "triage_model.pkl"
META_PATH      = ARTIFACTS_DIR / "triage_meta.json"

RECOMMENDATIONS = {
    "low":      "Your symptoms appear mild. Rest, stay hydrated, and monitor for changes. Visit a dispensary or health centre if symptoms persist beyond 48 hours.",
    "medium":   "Your symptoms require medical attention. Visit a health centre or county hospital within 24 hours. Do not ignore worsening symptoms.",
    "high":     "Your symptoms are serious. Seek care at a county or referral hospital as soon as possible. Do not delay.",
    "critical": "EMERGENCY – call emergency services or go to the nearest emergency facility immediately. Do not wait.",
}

FACILITY_LEVELS = {
    "low":      "dispensary",
    "medium":   "health_center",
    "high":     "county_hospital",
    "critical": "referral_hospital",
}


def load_training_data():
    samples, labels = [], []
    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = row["symptoms_text"].strip()
            label = row["urgency"].strip()
            if text and label:
                samples.append(text)
                labels.append(label)
    return samples, labels


def build_pipeline():
    """
    Ensemble of three classifiers voted together:
    - Gradient Boosting  (handles complex symptom patterns)
    - Logistic Regression (strong linear baseline)
    - Random Forest       (robust to noise)
    All share the same TF-IDF feature extractor with word n-grams.
    """
    tfidf = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=1,
        max_features=5000,
        sublinear_tf=True,
        analyzer="word",
        strip_accents="unicode",
    )

    gb  = GradientBoostingClassifier(
        n_estimators=200, learning_rate=0.1,
        max_depth=4, random_state=42
    )
    lr  = LogisticRegression(
        max_iter=1000, C=1.5, random_state=42
    )
    rf  = RandomForestClassifier(
        n_estimators=200, max_depth=8, random_state=42
    )

    # Soft voting averages predicted probabilities
    ensemble = VotingClassifier(
        estimators=[("gb", gb), ("lr", lr), ("rf", rf)],
        voting="soft",
    )

    return Pipeline([
        ("tfidf", tfidf),
        ("clf",   ensemble),
    ])


def train_and_save_model():
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    X, y = load_training_data()

    # Stratified split preserves class balance in test set
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    # Evaluation
    y_pred      = pipeline.predict(X_test)
    accuracy    = accuracy_score(y_test, y_pred)
    f1_macro    = f1_score(y_test, y_pred, average="macro",    zero_division=0)
    f1_weighted = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    # Cross-validation on full dataset
    cv       = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(pipeline, X, y, cv=cv, scoring="accuracy")

    # Per-class report
    report = classification_report(
        y_test, y_pred, output_dict=True, zero_division=0
    )

    metrics = {
        "accuracy":         round(accuracy, 4),
        "f1_macro":         round(f1_macro, 4),
        "f1_weighted":      round(f1_weighted, 4),
        "cv_mean_accuracy": round(float(np.mean(cv_scores)), 4),
        "cv_std":           round(float(np.std(cv_scores)), 4),
        "dataset_size":     len(X),
        "train_size":       len(X_train),
        "test_size":        len(X_test),
        "classes":          list(pipeline.classes_),
        "per_class": {
            cls: {
                "precision": round(report[cls]["precision"], 3),
                "recall":    round(report[cls]["recall"],    3),
                "f1":        round(report[cls]["f1-score"],  3),
            }
            for cls in ["low", "medium", "high", "critical"]
            if cls in report
        },
    }

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(pipeline, f)
    with open(META_PATH, "w") as f:
        json.dump(metrics, f, indent=2)

    return metrics