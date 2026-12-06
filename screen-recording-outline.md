# 3-minute screen recording outline

**0:00–0:30 — What I tried**
- Show the data files and explain that the target is the initial `team_label`, not final resolution.
- Point out the two renamed teams and normalization to seven current queues.

**0:30–1:15 — What I changed**
- Show the chronological CRM validation design.
- Show the comparison: Logistic Regression 95.55%, Linear SVM 96.24%.
- Explain word and character TF-IDF plus intake-time categorical fields.
- Show the confusion matrix / per-team report.

**1:15–2:15 — Working product**
- Start `uvicorn app.main:app --port 8000`.
- Submit one example through the UI.
- Show team, confidence, reasons and human-review flag.
- Optionally show `/docs` and `/health`.

**2:15–2:45 — What I threw away**
- Explain why `final_team`, `transfers`, `resolved_at` and request IDs were excluded as leakage / unavailable-at-intake data.
- Mention Logistic Regression was retained as a benchmark, not the serving model.
- Explain why no paid LLM API was added: local model is cheaper, reproducible and sufficient for this task.

**2:45–3:00 — Next step**
- Recommend shadow mode and human review before switching off the vendor bot.
