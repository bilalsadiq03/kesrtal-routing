# Submission form — Kestrel Home Variant B

## Expected score
**Expected accuracy: approximately 96.11%** on the hidden test set.

## Why
A chronological validation trained on records before 1 May 2026 and evaluated on 1,438 later CRM requests the uncalibrated Linear SVM achieved 96.24% accuracy and 96.05% macro F1. The calibrated Linear SVM used for final predictions achieved 96.11% accuracy and 95.93% macro F1. The hidden test set is also CRM and follows the validation period, but its labels are unknown; the expected score is an estimate, not a measured test result.

## Model and target
- Model: calibrated Linear SVM with word and character TF-IDF plus channel, product family, warranty status and source.
- Target: intake-time `team_label` (the initial bot queue), not `resolution_log.final_team`.
- Label normalization: `Installations` → `Installs & Demo`; `Consumables` → `Filters & Consumables`.
- Human review: API flags predictions below 0.65 confidence.

## AI tools used
- ChatGPT: planning, data-analysis assistance, code drafting/review and written deliverables.
- scikit-learn: local model training and evaluation.
- No paid model API used by the product.

## Cost
- Paid inference/API cost: ₹0.
- Local development cost: existing computer and open-source Python packages; no separate infrastructure spend measured.
- Production hosting/maintenance cost: not yet measured; must be priced before rollout.

## What was tried and discarded
- TF-IDF + Logistic Regression: 95.55% validation accuracy.
- CRM-only Logistic Regression: 95.13%.
- Linear SVM: 96.24%; strongest uncalibrated validation model.
- Calibrated Linear SVM: 96.11%; selected for the API because it provides confidence estimates.
- Final resolution team and transfer outcomes were not used as prediction features because they occur after initial routing.

## Limitations / decisions
- No hidden test labels are available, so test accuracy cannot be verified.
- Validation is a chronological CRM-only holdout, not a random split.
- Confidence is not a guarantee; low-confidence predictions are flagged for human review.
- The supplied pack did not contain a separate submission-form template. This form was created from the deliverable requirements.
- Operations policy and internal customer data must remain private; repository should be shared privately with the engagement team.
