# Crypto Ticket Classifier

A practical project exploring AI-assisted classification and triage of non-custodial crypto wallet support tickets.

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

- 30 synthetic crypto wallet support scenarios in `data/tickets.json`.
- Explainable keyword-based baseline in `src/classifier.py`.
- Evaluation script with per-field agreement, exact-match agreement and a category confusion matrix in `src/evaluate.py`.
- Unit and regression tests in `tests/test_classifier.py`.
- GitHub Actions workflow for automated Python tests.

The current classifier is rule-based. It does **not** yet use an AI model or external API.

## Run Locally

Requires Python 3.10 or later.

Run the classifier:

```bash
python -m src.classifier
```

Run the evaluation:

```bash
python -m src.evaluate
```

Save the evaluation report as JSON:

```bash
python -m src.evaluate --output reports/baseline-evaluation.json
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Development Roadmap

- [x] Create synthetic crypto support ticket dataset
- [x] Implement baseline rule-based classifier
- [x] Add initial priority and escalation logic
- [x] Expand dataset to 30 scenarios
- [x] Add per-field evaluation and category confusion matrix
- [ ] Review baseline errors and refine rules
- [ ] Add broader edge-case and paraphrase coverage
- [ ] Integrate an AI classification model
- [ ] Add human-review controls
- [ ] Create an interactive dashboard
- [ ] Document comparative evaluation results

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

This is a portfolio prototype, not a production support system. The baseline uses keyword rules and may misclassify ambiguous language or paraphrases. The reference labels are manually authored for these synthetic scenarios. Evaluation results measure agreement with this dataset only and must not be interpreted as production accuracy, customer outcomes or evidence of live AI deployment.

## Author

**Sameeya Ranjan**

Crypto Support & Operations | Technical Support | Customer Success | Support QA

- GitHub: https://github.com/ArikarinS
- LinkedIn: https://www.linkedin.com/in/sameeya-ranjan/
