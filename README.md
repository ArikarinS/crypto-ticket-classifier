# Crypto Ticket Classifier

A practical project exploring explainable classification and triage of non-custodial crypto wallet support tickets, with AI integration planned as a later development stage.

The goal is to help support teams organise incoming requests, identify potential risks, and route tickets for appropriate human review.

## Project Objectives

- Categorise incoming crypto wallet support tickets.
- Identify ticket priority and urgency.
- Detect potential security-related incidents.
- Recommend appropriate escalation queues.
- Generate classification explanations.
- Evaluate results against manually authored reference labels.

## Classification Framework

| Field | Values |
|---|---|
| Category | Transaction, Wallet, Network, Security, Account, Other |
| Priority | P1, P2, P3, P4 |
| Sentiment | Negative, Neutral, Positive |
| Escalation | Security, Engineering, Operations, None |
| Human review | Required / Not required |

## Current Implementation

- 30 synthetic development scenarios in `data/tickets.json`.
- 20 reviewed synthetic tuning scenarios in `data/tuning_tickets.json`.
- 20 separately authored synthetic challenge scenarios in `data/holdout_v1.json`.
- Explainable keyword-based classifier v3.1 in `src/classifier.py`.
- Evaluation script with per-field agreement, exact-match agreement and a category confusion matrix in `src/evaluate.py`.
- 32 unit and regression tests in `tests/test_classifier.py`.
- GitHub Actions workflow for automated tests and development, tuning and holdout evaluations.

The current classifier is **rule-based**. It does not yet use an AI model or external API.

## Evaluation Results

The latest successful GitHub Actions run completed **32 automated tests** and generated all three evaluation reports.

| Dataset | Exact-match agreement | How to interpret it |
|---|---:|---|
| Development set (30 tickets) | 30/30 (100%) | Used during implementation |
| Tuning set (20 tickets) | 20/20 (100%) | Previously reviewed and used for rule refinement |
| Held-out challenge set v1 (20 tickets) | 7/20 (35%) | New wording and scenarios, kept out of tuning |

The new challenge set is the more useful test of whether the rules handle unfamiliar examples. It produced **35% exact-match agreement**, despite the 100% results on the development and tuning sets.

### Held-out challenge set v1: field agreement

| Field | Agreement |
|---|---:|
| Category | 11/20 (55%) |
| Priority | 9/20 (45%) |
| Sentiment | 16/20 (80%) |
| Escalation | 11/20 (55%) |
| Human review | 13/20 (65%) |

**Important limitation:** this is a small, manually labelled synthetic challenge set. It was curated with awareness of the classifier's keyword-rule approach to probe unfamiliar wording; it is not a blind, randomly sampled or statistically representative dataset. The 35% result measures agreement with these reference labels only, not production or general-world accuracy. The development and tuning scores are not independent estimates either.

The classifier source was not changed for this evaluation. Its frozen v3.1 file is identified by Git blob SHA `819572bcec73d61f4c21f8955a65e0fe34336e85`. The holdout result and observed limitations are documented separately.

- [Read the held-out challenge report](docs/INDEPENDENT-HOLDOUT-REPORT.md)
- [Read the holdout protocol](docs/INDEPENDENT-HOLDOUT-PROTOCOL.md)
- [View the successful GitHub Actions run and evaluation artifact](https://github.com/ArikarinS/crypto-ticket-classifier/actions/runs/47443723787)

## Run Locally

Requires Python 3.10 or later.

Run the classifier:

```bash
python -m src.classifier
```

Evaluate the development dataset:

```bash
python -m src.evaluate
```

Evaluate the tuning dataset:

```bash
python -m src.evaluate --dataset data/tuning_tickets.json --output reports/tuning-evaluation.json
```

Evaluate the held-out challenge set:

```bash
python -m src.evaluate --dataset data/holdout_v1.json --output reports/holdout-v1-evaluation.json
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Development Roadmap

- [x] Create 30 synthetic development tickets
- [x] Implement explainable rule-based classifier
- [x] Separate category detection from priority, escalation and human-review policies
- [x] Add word-boundary phrase matching
- [x] Add regression coverage for security, transaction and sentiment edge cases
- [x] Create and analyse a 20-ticket tuning dataset
- [x] Add automated development and tuning evaluations
- [x] Freeze v3.1 and create a separate held-out challenge dataset
- [x] Run the frozen baseline once against the challenge set and publish the result
- [ ] Build a more detailed evaluation dashboard
- [ ] Improve rule coverage using a separate development set, not the held-out challenge set
- [ ] Create a new untouched challenge set before evaluating any revised classifier
- [ ] Integrate an AI classification model
- [ ] Compare AI model and rule-based baseline
- [ ] Add human-review controls

## Technology

- Python
- JSON
- Git and GitHub
- GitHub Actions

AI model/API integration is planned, not implemented.

## Responsible AI and Security

This project uses synthetic support scenarios and is intended for educational and portfolio purposes.

- Never request or process seed phrases or private keys.
- Never expose passwords, credentials or confidential customer information.
- Treat security-related classifications as recommendations requiring human review.
- Do not automatically execute wallet transactions or security actions.
- Verify technical guidance against relevant official documentation.

## Scope and Limitations

This is a portfolio prototype, not a production support system. The baseline uses deterministic phrase rules and may still misclassify unfamiliar language, ambiguous messages, complex negation or mixed-intent requests. Reference labels are manually authored for synthetic scenarios. No results in this repository should be interpreted as production accuracy, customer outcomes or evidence of live AI deployment.

## Author

**Sameeya Ranjan**

Crypto Support & Operations | Technical Support | Customer Success | Support QA

- GitHub: https://github.com/ArikarinS
- LinkedIn: https://www.linkedin.com/in/sameeya-ranjan/
