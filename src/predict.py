import argparse

import joblib
import pandas as pd

FEATURES = ["request_text", "channel", "product_family", "warranty_status", "source"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/test_unlabelled.csv")
    ap.add_argument("--sample", default="data/sample_submission.csv")
    ap.add_argument("--model", default="models/routing_model.joblib")
    ap.add_argument("--output", default="predictions.csv")
    a = ap.parse_args()
    df = pd.read_csv(a.input)
    sample = pd.read_csv(a.sample)
    model = joblib.load(a.model)
    pred = model.predict(df[FEATURES])
    out = sample[["request_id"]].merge(
        pd.DataFrame({"request_id": df.request_id, "team": pred}),
        on="request_id",
        how="left",
    )
    if out.team.isna().any():
        raise ValueError("Some request IDs were not predicted")
    out.to_csv(a.output, index=False)
    print(f"Wrote {len(out)} predictions to {a.output}")


if __name__ == "__main__":
    main()
