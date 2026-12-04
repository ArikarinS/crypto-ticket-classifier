# Crypto Ticket Classifier

A practical project exploring AI-assisted classification and triage of non-custodial crypto wallet support tickets.

The goal is to help support teams organise incoming requests, identify potential risks, and route tickets for appropriate human review.

## Project Objectives

- Categorise incoming crypto wallet support tickets.
- Identify ticket priority and urgency.
- Detect potential security-related incidents.
- Recommend appropriate escalation queues.
- Generate classification explanations.
- Evaluate results against human-reviewed labels.

## Classification Framework

| Field | Planned values |
|---|---|
| Category | Transaction, Wallet, Network, Security, Account, Other |
| Priority | P1, P2, P3, P4 |
| Sentiment | Negative, Neutral, Positive |
| Escalation | Security, Engineering, Operations, None |
| Human review | Required / Not required |

## Current Implementation

- Synthetic ticket fixtures in `data/tickets.json`.
- Explainable keyword-based baseline in `src/classifier.py`.
- Initial regression and unit tests in `tests/test_classifier.py`.
- GitHub Actions workflow for running the Python test suite.

The current classifier is rule-based. It does **not** yet use an AI model or external API.

### Initial CI validation

The GitHub Actions workflow passed on 4 December 2026: **6 tests passed**, including a regression check comparing the baseline output with the 12 synthetic reference tickets. This is agreement with the current hand-labelled fixtures, not a claim of real-world classification accuracy or model performance.

## Development Roadmap

- [x] Create initial synthetic crypto support ticket dataset
- [x] Implement baseline rule-based classifier
- [x] Add initial priority and escalation logic
- [x] Verify the test suite in GitHub Actions
- [ ] Improve the dataset and edge-case coverage
- [ ] Integrate an AI classification model
- [ ] Add human-review controls
- [ ] Build a broader evaluation framework
- [ ] Create a simple interactive dashboard
- [ ] Document limitations and test results

## Run Locally

Requires Python 3.10 or later.

```bash
python -m src.classifier
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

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

This is a portfolio prototype, not a production support system. The current baseline uses keyword rules and may misclassify ambiguous language. Agreement with the small synthetic fixture set is not a measure of general-world accuracy. Classification accuracy, model performance and operational impact will be reported only after appropriately designed testing.

## Author

**Sameeya Ranjan**

Crypto Support & Operations | Technical Support | Customer Success | Support QA

- GitHub: https://github.com/ArikarinS
- LinkedIn: https://www.linkedin.com/in/sameeya-ranjan/
