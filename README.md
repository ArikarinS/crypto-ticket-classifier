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

- 30 synthetic development scenarios in `data/tickets.json`.
- 20 separate validation scenarios with new wording in `data/validation_tickets.json`.
- Explainable keyword-based baseline v2 in `src/classifier.py`.
- Evaluation script with per-field agreement, exact-match agreement and category confusion matrix in `src/evaluate.py`.
- Unit and regression tests in `tests/test_classifier.py`.
- GitHub Actions workflow for automated testing and separate development/validation reports.

The current classifier is **rule-based**. It does not yet use an AI model or external API.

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

Evaluate the separate validation dataset:

```bash
python -m src.evaluate --dataset data/validation_tickets.json --output reports/validation-evaluation.json
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Development Roadmap

- [x] Create 30 synthetic development tickets
- [x] Implement explainable rule-based classifier
- [x] Add initial priority and escalation logic
- [x] Add per-field evaluation and category confusion matrix
- [x] Refine the baseline using development examples
- [x] Create a separate 20-ticket validation set
- [ ] Review validation errors without tuning against individual validation messages
- [ ] Add further paraphrase and edge-case coverage
- [ ] Integrate an AI classification model
- [ ] Add human-review controls
- [ ] Create an interactive dashboard
- [ ] Document comparative evaluation results

## Evaluation Discipline

The 30-ticket development dataset was used while refining the baseline rules. The separate validation dataset is intended to estimate how well those rules handle different wording and scenarios. Validation results will be reported separately and should not be used to claim production accuracy. If the rules are changed after reviewing validation errors, a new unseen test set will be needed for an independent assessment.

## Responsible AI and Security

This project uses synthetic support scenarios and is intended for educational and portfolio purposes.

- Never request or process seed phrases or private keys.
- Never expose passwords, credentials or confidential customer information.
- Treat security-related classifications as recommendations requiring human review.
- Do not automatically execute wallet transactions or security actions.
- Verify technical guidance against relevant official documentation.

## Scope and Limitations

This is a portfolio prototype, not a production support system. The baseline uses keyword rules and may misclassify ambiguous language, paraphrases, negation or mixed-intent messages. Reference labels are manually authored for synthetic scenarios. Evaluation results measure agreement with the specified fixtures only and must not be interpreted as production accuracy, customer outcomes or evidence of live AI deployment.

## Author

**Sameeya Ranjan**

Crypto Support & Operations | Technical Support | Customer Success | Support QA

- GitHub: https://github.com/ArikarinS
- LinkedIn: https://www.linkedin.com/in/sameeya-ranjan/
