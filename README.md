# Kestrel Home — Service-Request Routing (Variant B)

A local, no-paid-API service-request routing prototype. It predicts the **initial queue label** (`team_label`) from intake-time fields using a calibrated TF-IDF + Linear SVM model.

## Quick start (Python 3.10+)

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs

Health check: `GET /health`. Prediction: `POST /predict`.

Example JSON:
```json
{
  "request_text": "Water purifier is leaking from the bottom",
  "channel": "chat",
  "product_family": "Water Purifier",
  "warranty_status": "in_warranty",
  "source": "crm"
}
```

If the model artifact is absent, the service still starts and `/health` reports `model_loaded: false`; `/predict` returns a clear unavailable response. No external API key is required.

## Reproduce training and predictions

```bash
python src/train.py
python src/predict.py
```

The training script uses a chronological holdout for evaluation (train before 2026-05-01; validate on CRM requests from May–June 2026), then fits the calibrated model on all labelled requests. It writes the model and evaluation report. `src/predict.py` writes `predictions.csv` in the sample submission order.

## Data and modelling decisions

- Target is `team_label`, i.e. the queue assigned by the bot at intake. `resolution_log.first_team` exactly matches it. `final_team` is the team that closed the request and is not the requested prediction target.
- Historical aliases are normalized: `Installations` → `Installs & Demo`; `Consumables` → `Filters & Consumables`.
- Features are request text (word and character TF-IDF) plus channel, product family, warranty status and source.
- Request ID, timestamp, final team, transfer count and resolution timestamp are excluded from model features. The latter fields are unavailable at intake or are post-routing outcomes.
- Test rows are all CRM, so validation is restricted to CRM rows from the most recent labelled period.
- The operations policy says Billing applies only when the payment itself is the problem. A mention of payment alone is not sufficient. Spare parts/consumables are distinct from faults.
- The API returns a calibrated model confidence and text/policy cues. Confidence is not a guarantee of correctness; low confidence is flagged for human review.

## Evidence

Temporal CRM validation contained 1,438 records, with 9,384 earlier training records.
- Linear SVM accuracy: **96.24%**, macro F1: **96.05%**
- Calibrated SVM accuracy: **96.11%**, macro F1: **95.93%**

The calibrated model made 56 errors on the 1,438-request holdout (3.89%). At a 0.65 confidence threshold, 96.31% of cases remain eligible for automatic recommendation; accuracy among those cases was 97.47% on this holdout. See `reports/evaluation.json`, `reports/classification_report.json`, `reports/confusion_matrix.csv`, and `reports/failure_examples.csv`. The validation score is not a verified test score; hidden outcomes are unavailable. The expected score is an estimate based on the held-out temporal CRM sample.

## Business economics

The current licence costs ₹3,20,000/year (₹26,667/month). Policy assumptions: ₹305 per transfer and ₹260 average extra customer contact per misrouted request. These figures are cost inputs, not realized savings. Hosting, maintenance, monitoring, human review and any integration costs must be measured before calculating net savings.

## Privacy

The supplied data is internal operational/customer data. Do not publish the data files, repository, predictions, or model publicly. Share only with the engagement team through an approved private channel. This repository is intended for a private submission.
