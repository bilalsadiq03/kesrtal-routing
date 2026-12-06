from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "routing_model.joblib"
app = FastAPI(title="Kestrel Home Smart Routing", version="1.0.0")
model = None


class RequestRecord(BaseModel):
    request_text: str = Field(min_length=2, max_length=5000)
    channel: str
    product_family: str
    warranty_status: str
    source: str = "crm"


@app.on_event("startup")
def load_model():
    global model
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.get("/")
def home():
    return FileResponse(ROOT / "app" / "static" / "index.html")


@app.post("/predict")
def predict(record: RequestRecord):
    if model is None:
        return {
            "error": "Model is not available. Run python src/train.py first.",
            "status": "unavailable",
        }
    row = pd.DataFrame([record.model_dump()])
    probabilities = model.predict_proba(row)[0]
    classes = list(model.classes_)
    best = int(probabilities.argmax())
    team = str(classes[best])
    confidence = float(probabilities[best])
    text = record.request_text.lower()
    reasons = []
    cue_map = {
        "Billing": [
            "emi conversion",
            "gst",
            "invoice",
            "double charge",
            "refund",
            "payment failed",
            "coupon",
        ],
        "Repairs": [
            "not working",
            "not turning on",
            "leak",
            "leaking",
            "noise",
            "error code",
            "burnt",
            "fault",
            "broken",
            "blank",
        ],
        "Filters & Consumables": [
            "filter",
            "candle",
            "membrane",
            "jar",
            "brush",
            "blade",
            "amc kit",
            "consumable",
            "spare",
        ],
        "Installs & Demo": [
            "install",
            "installation",
            "demo",
            "wall mount",
            "mounting",
            "technician come",
        ],
        "Returns & Replacement": [
            "return",
            "exchange",
            "replacement",
            "damaged",
            "scratched",
            "wrong item",
            "open box",
        ],
        "Warranty Claims": [
            "warranty",
            "shield",
            "claim status",
            "coverage",
            "warranty certificate",
        ],
        "Product Advice": [
            "which",
            "recommend",
            "how to use",
            "settings",
            "recipe",
            "difference between",
            "power consumption",
        ],
    }
    matched = [cue for cue in cue_map.get(team, []) if cue in text]
    if matched:
        reasons.append(
            "Request text contains routing cues: " + ", ".join(matched[:4]) + "."
        )
    reasons.append("Product category: " + record.product_family + ".")
    if team == "Billing":
        reasons.append(
            "Billing is intended for cases where the payment itself is the problem; a payment mention alone is not sufficient."
        )
    if team == "Repairs":
        reasons.append(
            "The operations policy assigns faults, breakdowns, error codes, noise and leaks to Repairs."
        )
    if team == "Filters & Consumables":
        reasons.append(
            "The operations policy assigns filters, candles, membranes, jars, brushes, blades and AMC kits to this team, but not product faults."
        )
    if not matched:
        reasons.append(
            "Recommendation is based on learned text and request-field patterns; no single team-specific keyword was decisive."
        )
    conflict_terms = [
        "leak",
        "leaking",
        "not working",
        "not turning on",
        "error code",
        "burnt smell",
        "loud noise",
        "broken",
    ]
    conflicts = (
        [term for term in conflict_terms if term in text] if team != "Repairs" else []
    )
    if conflicts:
        reasons.append(
            "Policy conflict: the request contains fault cues ("
            + ", ".join(conflicts[:3])
            + "), which the policy associates with Repairs. Please review before routing."
        )
    billing_terms = [
        "emi conversion",
        "gst invoice",
        "double charge",
        "refund",
        "invoice",
        "payment failed",
    ]
    if (
        team == "Billing"
        and any(
            x in text for x in ["paid by", "paid on", "payment done", "paid already"]
        )
        and not any(x in text for x in billing_terms)
    ):
        conflicts.append("payment mention without a clear payment issue")
        reasons.append(
            "Policy conflict: payment is mentioned, but no clear payment problem is stated. Please review."
        )
    return {
        "predicted_team": team,
        "confidence": round(confidence, 4),
        "requires_human_review": bool(confidence < 0.65 or conflicts),
        "reasons": reasons,
    }
