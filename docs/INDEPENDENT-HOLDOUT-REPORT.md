# Held-out Challenge Set v1 Results

**Project:** Crypto Ticket Classifier  
**Evaluation date:** 5 December 2026  
**Baseline:** `baseline_rules_v3_1`  
**Dataset:** 20 synthetic tickets  
**Classifier source SHA:** `819572bcec73d61f4c21f8955a65e0fe34336e85`

## Result

<badge>35% exact-match agreement</badge>

The frozen classifier matched all five reference fields on **7 of 20 tickets**. There were **40 field-level mismatches** across the five classification fields.

| Metric | Agreement |
|---|---:|
| Exact match across all five fields | 7/20 (35%) |
| Category | 11/20 (55%) |
| Priority | 9/20 (45%) |
| Sentiment | 16/20 (80%) |
| Escalation | 11/20 (55%) |
| Human-review flag | 13/20 (65%) |

## Category agreement

| Reference category | Correct | Total | Agreement |
|---|---:|---:|---:|
| Security | 2 | 4 | 50% |
| Transaction | 1 | 4 | 25% |
| Network | 1 | 4 | 25% |
| Wallet | 4 | 4 | 100% |
| Account | 2 | 3 | 67% |
| Other | 1 | 1 | 100% |

## Main error patterns

### Security

Two of four security examples were classified correctly. The classifier missed a support-impersonation request phrased as a request to paste a "12-word backup" and an outgoing transfer the customer said they did not initiate. These examples were classified as Wallet and Transaction respectively, which also caused priority and routing errors. One missed security case was not flagged for human review.

### Transaction

Only one of four transaction examples received the correct category. The classifier struggled with withdrawal and payment wording, a payment waiting in the mempool, and a routine request for a withdrawal hash. A transfer that was categorised correctly still missed priority, sentiment and routing fields when the wording described an unintended destination without the rules' known phrases.

### Network

Only one of four network examples received the correct category. Alternative chain names, execution-cost wording and an RPC endpoint timeout were classified as Other. A chain-selection issue received the Network category but was not elevated to the expected priority or Operations review path.

### Account

Two of three account examples were categorised correctly. A lockout described through incorrect passwords and a missing reset link was classified as Other, so its priority, escalation and review flag were also missed.

### Wallet

All four wallet examples were assigned the Wallet category. The restoration case still exposed weaknesses: "restoring from backup" with assets not appearing did not activate the intended higher priority and Operations route, and sentiment was labelled Neutral instead of Negative.

## Interpretation

The strongest field was sentiment at 80%. Priority was weakest at 45%. Category, escalation and human-review agreement were each below 60-65%, indicating that the rules do not yet generalise consistently to unfamiliar wording.

The earlier 100% scores on the development and tuning sets should not be compared as though they were independent estimates. The development cases were used during implementation; the tuning cases were reviewed and used to refine v3.1. The new challenge result shows the importance of keeping a separate set out of rule development.

## Limitations and test-set caveat

All 20 examples are synthetic and manually labelled. The set was separately authored and held back from development and tuning, but it was curated with awareness of the v3.1 keyword-rule approach to probe gaps in the baseline. It is not a blind, random or statistically representative sample of real customer tickets. The 35% figure is agreement with these specific reference labels only; it is not production accuracy or a claim about real customer outcomes.

The classifier source was not changed for this evaluation. The result is intended as a diagnostic snapshot. Do not tune against this same set and then report a revised score as independent. Once rules are improved using these findings, create a new untouched challenge set for the next evaluation.

## CI evidence

- GitHub Actions run: https://github.com/ArikarinS/crypto-ticket-classifier/actions/runs/47443723787
- The run completed successfully with 32 automated tests passing.
- The workflow artifact contains the full JSON reports for the development, tuning and holdout datasets.

