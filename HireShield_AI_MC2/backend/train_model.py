"""
Train a TF-IDF + Logistic Regression classifier.

CSV format: text,label
label must be 0 (genuine) or 1 (scam/suspicious).
Use EMSCAD plus at least 150 team-labelled Indian job messages.
Keep a held-out test set separate; do not report the demo sample as proof of target performance.
"""
import argparse, csv, json
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import joblib

def load_csv(path):
    texts, labels = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            text = row.get("text", "").strip()
            label = row.get("label", "").strip()
            if text and label in {"0", "1"}:
                texts.append(text); labels.append(int(label))
    if len(texts) < 20 or len(set(labels)) < 2:
        raise ValueError("Need at least 20 labelled rows and both classes (0 and 1).")
    return texts, labels

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/job_messages.csv")
    p.add_argument("--indian-data", default="data/indian_job_messages.csv")
    args = p.parse_args()
    texts, labels = load_csv(args.data)
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1,2), max_features=30000, stop_words="english")),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    metrics = {
        "test_rows": len(y_test),
        "accuracy": round(accuracy_score(y_test, pred), 4),
        "precision": round(precision_score(y_test, pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, pred, zero_division=0), 4),
        "confusion_matrix": confusion_matrix(y_test, pred).tolist(),
        "classification_report": classification_report(y_test, pred, zero_division=0, output_dict=True)
    }
    out = Path("models"); out.mkdir(exist_ok=True)
    joblib.dump(model, out / "offer_model.joblib")
    (out / "evaluation.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("HELD-OUT TEST METRICS")
    print(json.dumps(metrics, indent=2))

    if Path(args.indian_data).exists():
        itexts, ilabels = load_csv(args.indian_data)
        ipred = model.predict(itexts)
        indian = {
            "test_rows": len(ilabels),
            "accuracy": round(accuracy_score(ilabels, ipred), 4),
            "precision": round(precision_score(ilabels, ipred, zero_division=0), 4),
            "recall": round(recall_score(ilabels, ipred, zero_division=0), 4),
            "f1": round(f1_score(ilabels, ipred, zero_division=0), 4)
        }
        (out / "indian_evaluation.json").write_text(json.dumps(indian, indent=2), encoding="utf-8")
        print("INDIAN-ONLY EVALUATION")
        print(json.dumps(indian, indent=2))

if __name__ == "__main__":
    main()
