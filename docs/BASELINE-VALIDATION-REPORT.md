# Baseline Validation Report

**Project:** Crypto Ticket Classifier  
**Classifier:** baseline_rules_v2  
**Evaluation date:** 4 December 2026  
**Data:** Synthetic scenarios only

## Purpose

This report records an evaluation of the current keyword-based classifier on a separate 20-ticket dataset with new wording and scenarios. This dataset was not used to refine the baseline rules before the first evaluation run.

## Results

| Metric | Result |
|---|---:|
| Exact match across all five fields | 4/20 (20.0%) |
| Category agreement | 7/20 (35.0%) |
| Priority agreement | 5/20 (25.0%) |
| Sentiment agreement | 12/20 (60.0%) |
| Escalation agreement | 6/20 (30.0%) |
| Human-review agreement | 14/20 (70.0%) |

The latest GitHub Actions run completed 16 automated tests and generated both development and validation evaluation reports successfully.

Run: https://github.com/ArikarinS/crypto-ticket-classifier/actions/runs/47441526968

## Main error patterns

1. **Paraphrase coverage:** Terms such as "waiting to confirm", "reverted", "sign-in", and "not detected" were not consistently mapped to the intended issue categories or priorities.
2. **Security language:** "Recovery words", "seed words", and unfamiliar token permissions did not reliably trigger the security pathway.
3. **Wallet terminology:** Device connection, stale activity and desktop application problems were not always recognised as wallet/application issues.
4. **Priority and escalation:** Some high-impact transaction and account cases were treated as routine because the rules looked for narrow phrases.
5. **Sentiment and negation:** The simple keyword approach cannot reliably distinguish "I lost funds" from "I haven't lost funds".
6. **Substring matching defect:** The current phrase `sent ` can match within `absent`, potentially classifying an asset-display issue as a transaction.

## Interpretation

The 30-ticket development set achieved 100% exact-match agreement after the rules had been refined using those same examples. The separate validation set achieved only 20% exact-match agreement. This difference is evidence that the baseline has overfit the development fixtures and does not yet generalise well to unfamiliar phrasing.

The results are not a measure of production accuracy. The data is synthetic, small and manually labelled. The validation set has now been inspected and should be treated as an error-analysis set for subsequent development, not as an untouched final test set after rule changes.

## Next engineering steps

- Replace raw substring matching with whole-word/phrase matching.
- Separate issue-category detection from priority and escalation decisions.
- Add broader synonym and paraphrase coverage.
- Make negation handling more cautious.
- Keep security-related indicators on a human-reviewed path.
- Add a new unseen test set after the next development cycle.
