# Decision memo — Kestrel Home service-request routing

**To:** Ritu Deshpande, Head of D2C Operations  
**Subject:** Recommendation on replacing the routing bot  
**Date:** 6 December 2026

## Decision

Do not switch off the existing routing bot immediately. The offline evidence supports moving to a controlled, human-supervised pilot of a locally hosted classifier. The prototype uses only intake-time request fields and does not require a paid model API.

## The number

On a chronological holdout of 1,438 CRM requests from May–June 2026, a word/character text model with structured request fields achieved **96.24% accuracy** (macro F1 **96.05%**) before calibration. The calibrated version achieved **96.11% accuracy** (macro F1 **95.93%**). This is above the 90% target on this holdout, but it is not a guarantee of performance on the hidden July–September requests or future live traffic.

## The rupees

The current vendor licence is **₹3,20,000 per year**, or approximately **₹26,667 per month**. The policy values each transfer at ₹305 and an average extra customer contact after a misroute at ₹260. These figures indicate why routing quality matters; they are not savings proven by this model. Hosting, maintenance, monitoring, human review and any integration costs must be measured before calculating net savings.

## What to do next week

1. Run the model in shadow mode alongside the current bot; do not change live routing initially.
2. Have the service desk review predictions, especially low-confidence cases and Billing, Warranty, and consumables edge cases.
3. Compare predicted queues with actual first queues, final teams, transfer counts and customer contacts. Report accuracy by team and source.
4. Ask Finance to confirm monthly hosting/support costs and measure the cost of human review.
5. Only consider a phased cutover after a sufficiently large live sample sustains the target and operations signs off. Keep a rollback path.

**Bottom line:** The offline result justifies a pilot, not immediate retirement of the current bot.
