# Held-out Challenge Set v1 Protocol

**Project:** Crypto Ticket Classifier  
**Evaluation date:** 5 December 2026  
**Classifier:** `baseline_rules_v3_1`  
**Scope:** Synthetic portfolio evaluation only

## Frozen baseline

The challenge set is evaluated against the existing v3.1 rule-based classifier. The contents of `src/classifier.py` are frozen for this evaluation; its Git blob SHA at protocol creation is:

`819572bcec73d61f4c21f8955a65e0fe34336e85`

No classifier rule, threshold, priority policy or routing policy was changed for this run. Do not change the classifier and then re-score it against this same challenge set.

## Dataset separation and design caveat

- `data/holdout_v1.json` contains 20 newly authored synthetic scenarios.
- The wording and scenarios were authored separately from the 30-ticket development set and 20-ticket tuning set.
- The reference labels were recorded before the first classifier run against this dataset.
- The set was curated with awareness of the v3.1 keyword-rule approach to probe wording and scenarios not represented in the earlier sets. It is therefore a **held-out challenge set**, not a blind or randomly sampled test set and not a statistically representative sample of real customer tickets.
- Holdout examples must not be moved into the development or tuning sets after results are seen.
- If the classifier is changed in response to these results, this dataset becomes a diagnostic set. A new, untouched challenge set is required for another evaluation.

## Label rubric

Reference labels represent a manual support-triage judgement for these fictional examples:

- Suspected credential exposure, malicious approval or unauthorised wallet activity: Security, P1, Security escalation, human review required.
- Delayed, missing or incorrectly addressed value transfers: Transaction, P2, Engineering escalation, human review required. Routine reference or status-location questions use P4 and no escalation.
- Chain/network selection mismatch: Network, P2, Operations escalation, human review required. General cost or endpoint questions use P3 and no escalation.
- Wallet display, device or application issues: Wallet, P3, Engineering escalation, human review required. Restoration with missing assets is P2 and routed to Operations.
- Routine account access or verification queries: Account, P3, Operations, no additional review flag. Lockout is P2 and requires human review.
- General product-capability questions without a better fit: Other, P4, no escalation, no additional review flag.
- Sentiment is manually labelled from the customer's wording, not inferred from priority alone.

These labels are reference judgements for this synthetic exercise, not universal operational policy.

## Run procedure

1. Do not change `src/classifier.py` during the holdout run.
2. Evaluate the dataset once using `python -m src.evaluate --dataset data/holdout_v1.json --output reports/holdout-v1-evaluation.json`.
3. Preserve the complete per-field results, exact-match agreement, category confusion matrix and mismatch list. The GitHub Actions artifact contains the generated JSON report.
4. Report limitations plainly. These 20 synthetic examples are too small to establish production performance or general-world accuracy.

## Interpretation

The score measures agreement with the manually authored labels in this fixed synthetic challenge set only. It is not a production accuracy claim, does not establish statistical generalisation and does not demonstrate live AI use. The set is useful for surfacing rule gaps, not for estimating performance on a representative population.
