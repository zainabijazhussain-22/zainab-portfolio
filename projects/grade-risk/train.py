"""Can we spot students at risk of failing maths before the final exam?

Run:  python train.py
Compares three models with a baseline, then writes output/results.json and output/model.json
(model.json holds the coefficients used by the calculator on the portfolio website).
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).parent
PASS_MARK = 10  # grades run from 0 to 20
HABITS = ["failures", "absences", "studytime", "goout"]
FEATURE_SETS = {
    "habits only": HABITS,
    "habits + first period grade": HABITS + ["G1"],
    "habits + both period grades": HABITS + ["G1", "G2"],
}


def load(path=HERE / "data" / "student-mat.csv"):
    data = pd.read_csv(path, sep=None, engine="python")
    data["at_risk"] = (data["G3"] < PASS_MARK).astype(int)
    return data


def make_model():
    # class_weight="balanced" makes a missed at-risk student cost more than a false alarm
    return make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced"))


def evaluate(model, x, y):
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    chance = cross_val_predict(model, x, y, cv=folds, method="predict_proba")[:, 1]
    guess = (chance >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, guess).ravel()
    return {
        "accuracy": round(accuracy_score(y, guess), 3),
        "recall": round(recall_score(y, guess), 3),
        "precision": round(precision_score(y, guess, zero_division=0), 3),
        "roc_auc": round(roc_auc_score(y, chance), 3),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def run(data):
    y = data["at_risk"]
    results = {"baseline (always pass)": evaluate(DummyClassifier(strategy="most_frequent"), data[HABITS], y)}
    for name, columns in FEATURE_SETS.items():
        results[name] = evaluate(make_model(), data[columns], y)
    return results


def export(data, columns):
    model = make_model().fit(data[columns], data["at_risk"])
    scaler, logistic = model[0], model[1]
    return {
        "features": columns,
        "mean": [round(float(v), 5) for v in scaler.mean_],
        "scale": [round(float(v), 5) for v in scaler.scale_],
        "coef": [round(float(v), 5) for v in logistic.coef_[0]],
        "intercept": round(float(logistic.intercept_[0]), 5),
    }


if __name__ == "__main__":
    data = load()
    zero = data[data["G3"] == 0]
    report = {
        "students": len(data),
        "at_risk": int(data["at_risk"].sum()),
        "final_grade_zero": len(zero),
        "final_grade_zero_with_no_absences": int((zero["absences"] == 0).sum()),
        "models_5_fold": run(data),
        "check_without_zero_finals": run(data[data["G3"] > 0]),
    }
    out = HERE / "output"
    out.mkdir(exist_ok=True)
    (out / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    (out / "model.json").write_text(json.dumps(export(data, FEATURE_SETS["habits + first period grade"]), indent=2) + "\n")
    print(json.dumps(report, indent=2))
