import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.svm import LinearSVC

FEATURES = ["request_text", "channel", "product_family", "warranty_status", "source"]
ALIASES = {"Installations": "Installs & Demo", "Consumables": "Filters & Consumables"}


def build_pipeline():
    text = FeatureUnion(
        [
            (
                "word",
                TfidfVectorizer(
                    ngram_range=(1, 2), min_df=2, max_features=100000, sublinear_tf=True
                ),
            ),
            (
                "char",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=2,
                    max_features=120000,
                    sublinear_tf=True,
                ),
            ),
        ]
    )
    prep = ColumnTransformer(
        [
            ("text", text, "request_text"),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                ["channel", "product_family", "warranty_status", "source"],
            ),
        ]
    )
    return Pipeline([("features", prep), ("classifier", LinearSVC(C=1.5))])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--models", default="models")
    ap.add_argument("--reports", default="reports")
    a = ap.parse_args()
    data = Path(a.data)
    models = Path(a.models)
    reports = Path(a.reports)
    models.mkdir(exist_ok=True, parents=True)
    reports.mkdir(exist_ok=True, parents=True)
    df = pd.read_csv(data / "train.csv")
    df["created_at_ist"] = pd.to_datetime(df.created_at_ist)
    df["target"] = df.team_label.replace(ALIASES)
    cutoff = pd.Timestamp("2026-05-01")
    tr = df[df.created_at_ist < cutoff]
    va = df[(df.created_at_ist >= cutoff) & (df.source == "crm")]
    base = build_pipeline().fit(tr[FEATURES], tr.target)
    bp = base.predict(va[FEATURES])
    calibrated = CalibratedClassifierCV(build_pipeline(), method="sigmoid", cv=3).fit(
        tr[FEATURES], tr.target
    )
    vp = calibrated.predict(va[FEATURES])
    labels = sorted(df.target.unique())
    report = classification_report(
        va.target, vp, labels=labels, output_dict=True, zero_division=0
    )
    result = {
        "validation_rows": len(va),
        "training_rows": len(tr),
        "linear_svm_accuracy": accuracy_score(va.target, bp),
        "linear_svm_macro_f1": f1_score(va.target, bp, average="macro"),
        "calibrated_svm_accuracy": accuracy_score(va.target, vp),
        "calibrated_svm_macro_f1": f1_score(va.target, vp, average="macro"),
        "per_class": report,
        "confusion_matrix": confusion_matrix(va.target, vp, labels=labels).tolist(),
        "labels": labels,
    }
    (reports / "evaluation.json").write_text(json.dumps(result, indent=2))
    final = CalibratedClassifierCV(build_pipeline(), method="sigmoid", cv=3).fit(
        df[FEATURES], df.target
    )
    joblib.dump(final, models / "routing_model.joblib")
    print(
        json.dumps(
            {k: v for k, v in result.items() if not isinstance(v, (dict, list))},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
