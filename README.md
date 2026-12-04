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
- Explainable keyword-based classifier v3.1 in `src/classifier.py`.
- Evaluation script with per-field agreement, exact-match agreement and a category confusion matrix in `src/evaluate.py`.
- 31 unit and regression tests in `tests/test_classifier.py`.
- GitHub Actions workflow for automated tests and separate development/tuning reports.

The current classifier is **rule-based**. It does not yet use an AI model or external API.

## Latest Baseline Results

The latest GitHub Actions run completed **31 automated tests successfully**.

| Dataset | Exact-match agreement |
|---|---:|
| Development set (30 tickets) | 30/30 (100%) |
| Tuning set (20 tickets) | 20/20 (100%) |

**Important evaluation limitation:** the development dataset was used while implementing and refining the classifier. The 20-ticket dataset was initially created as a validation set, but its errors were subsequently inspected and used to refine v3.1. It has therefore been renamed as a tuning set. Neither score is an independent estimate of how the classifier performs on unseen messages.

The next evaluation milestone is to freeze v3.1 and create a fresh, unseen holdout dataset. Its results should be reported separately and should not be used to tune the same classifier.

[View the latest successful GitHub Actions run](https://github.com/ArikarinS/crypto-ticket-classifier/actions/runs/47442330947)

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
- [ ] Freeze v3.1 and create an independent unseen holdout dataset
- [ ] Review holdout results without tuning against those same examples
- [ ] Build a more detailed evaluation dashboard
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
