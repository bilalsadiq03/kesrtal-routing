# Evaluation artifacts

- `evaluation.json`: validation design, overall scores, per-class metrics and confusion matrix.
- `classification_report.json`: precision, recall, F1 and support by class.
- `confusion_matrix.csv` / `.png`: class-level error distribution.
- `failure_examples.csv`: first 50 held-out misclassifications, for manual review. Keep this file private because it contains request text.
- `validation_summary.txt`: compact metric summary.

The held-out predictions are from the calibrated model. The uncalibrated Linear SVM is separately reported as the top accuracy result.
