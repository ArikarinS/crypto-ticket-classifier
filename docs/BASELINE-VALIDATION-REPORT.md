# Classifier v2 Validation and v3.1 Refinement Report

**Project:** Crypto Ticket Classifier  
**Current classifier:** baseline_rules_v3_1  
**Evaluation date:** 5 December 2026  
**Data:** Synthetic scenarios only

## Background

The initial v2 rule-based baseline was evaluated against a separate 20-ticket dataset with new wording and scenarios. It achieved only 4/20 exact matches (20.0%). The exercise revealed narrow keyword coverage, weak handling of paraphrases, and errors in category, priority, sentiment and escalation decisions.

The v2 results are retained here as historical evidence of the initial validation failure. The 20-ticket set has since been inspected and used during rule refinement. It is now called the **tuning dataset**, not an independent holdout.

## Classifier v2 initial validation

| Metric | Agreement |
|---|---:|
| Exact match across all five fields | 4/20 (20.0%) |
| Category | 7/20 (35.0%) |
| Priority | 5/20 (25.0%) |
| Sentiment | 12/20 (60.0%) |
| Escalation | 6/20 (30.0%) |
| Human-review flag | 14/20 (70.0%) |

## Classifier v3 first refinement

The first v3 implementation introduced word-boundary phrase matching, broader paraphrase coverage, separate issue-category and routing decisions, plus improved security and wallet terminology.

Its first evaluation on the tuning set achieved 17/20 exact matches (85.0%). The development set temporarily declined because the revised rules changed the interpretation of several previously memorised examples. The remaining errors were reviewed before the v3.1 refinement.

## Classifier v3.1 results after tuning

The v3.1 refinement addressed the remaining observed issues:

- Transaction state takes precedence over fee-topic mentions when the customer describes a confirmed, failed or reverted transaction.
- Unknown token permissions accompanied by language such as "I don't remember approving it" take the security path.
- Recovery-word disclosure into an imitation support page is recognised as a security case.
- Explicit loss statements are negative, while "I haven't lost funds" is not treated as negative sentiment.
- Word-boundary matching prevents "sent" from matching inside "absent".

GitHub Actions run with the development and tuning evaluations: https://github.com/ArikarinS/crypto-ticket-classifier/actions/runs/47443723787

| Dataset | Exact-match agreement |
|---|---:|
| Development set (30 examples) | 30/30 (100%) |
| Tuning set (20 examples) | 20/20 (100%) |

The workflow completed 32 automated tests successfully.

## Held-out challenge evaluation completed

The frozen v3.1 classifier was evaluated once against a separately authored 20-ticket synthetic challenge set. The source file `src/classifier.py` was not changed.

- Exact-match agreement: **7/20 (35.0%)**
- Category agreement: 11/20 (55.0%)
- Priority agreement: 9/20 (45.0%)
- Sentiment agreement: 16/20 (80.0%)
- Escalation agreement: 11/20 (55.0%)
- Human-review agreement: 13/20 (65.0%)

The challenge set was curated with awareness of the keyword-rule approach; it is not a blind or representative random sample. The result is a diagnostic snapshot, not production accuracy. See [the full held-out challenge report](INDEPENDENT-HOLDOUT-REPORT.md) and [the protocol](INDEPENDENT-HOLDOUT-PROTOCOL.md).

## Interpretation and limitations

The 100% development and tuning scores are not independent estimates: the development dataset was used during implementation, and the tuning dataset was inspected and used for rule refinement. The held-out challenge result demonstrates that the baseline is still brittle when wording and scenarios differ from the earlier examples.

All datasets are small, synthetic and manually labelled. Rule-based classification may still fail on unanticipated wording, ambiguous messages, context or complex negation. None of these results should be presented as production performance or evidence of live AI deployment.

