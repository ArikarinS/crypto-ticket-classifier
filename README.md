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
- Pure dashboard data helpers in `src/dashboard_data.py`.
- Interactive Streamlit evaluation dashboard in `app.py`.
- Dashboard dependencies in `requirements.txt`.
- 36 unit and regression tests across `tests/`.
- GitHub Actions workflow for syntax checks, tests and development, tuning and holdout evaluations.

The current classifier is **rule-based**. It does not yet use an AI model or external API.

## Live Dashboard

**Open the deployed application:** https://crypto-ticket-classifier.streamlit.app

The public dashboard is hosted on Streamlit Community Cloud and reads the synthetic datasets included in this repository. It is a portfolio demonstration; it does not connect to a live support platform or an AI model/API.

## Evaluation Results

The frozen v3.1 classifier completed a separate challenge evaluation.

| Dataset | Exact-match agreement | How to interpret it |
|---|---:|---|
| Development set (30 tickets) | 30/30 (100%) | Used during implementation |
| Tuning set (20 tickets) | 20/20 (100%) | Previously reviewed and used for rule refinement |
| Held-out challenge set v1 (20 tickets) | 7/20 (35%) | New wording and scenarios, kept out of tuning |

The 35% challenge-set result is the most useful diagnostic of the current rules' limitations, but the set was curated with awareness of the classifier's keyword-rule approach. It is not blind, random or statistically representative. The score measures agreement with these specific synthetic reference labels only, not production or general-world accuracy. The development and tuning scores are not independent estimates either.

### Held-out challenge set v1: field agreement

| Field | Agreement |
|---|---:|
| Category | 11/20 (55%) |
| Priority | 9/20 (45%) |
| Sentiment | 16/20 (80%) |
| Escalation | 11/20 (55%) |
| Human review | 13/20 (65%) |

- [Read the held-out challenge report](docs/INDEPENDENT-HOLDOUT-REPORT.md)
- [Read the holdout protocol](docs/INDEPENDENT-HOLDOUT-PROTOCOL.md)
- [View the successful evaluation workflow](https://github.com/ArikarinS/crypto-ticket-classifier/actions/runs/47444024263)

## Interactive Evaluation Dashboard

The dashboard compares reference labels against the output of the frozen rule-based classifier. It includes:

- Dataset selector for development, tuning and held-out challenge v1.
- Exact-match and per-field agreement metrics.
- Category confusion matrix.
- Ticket table with reference and predicted values.
- Filters for mismatches, reference category, predicted priority and expected human review.
- Ticket inspector with message, field-by-field comparison and classifier explanation.
- CSV export of the filtered ticket results.

### Run locally

Requires Python 3.10 or later.

1. Clone this repository and open a terminal in the repository folder.
2. Create and activate a virtual environment (recommended).
3. Install the dashboard dependencies:

```bash
python -m pip install -r requirements.txt
```

4. Launch the dashboard:

```bash
streamlit run app.py
```

Streamlit will print a local URL in the terminal, usually `http://localhost:8501`.

The dashboard calculates predictions locally from the repository's JSON files. It does not call an AI service, send ticket text to an external API, connect to a ticketing platform or store customer data.

## Run the classifier and tests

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
- [x] Build an interactive evaluation dashboard and test its data helpers
- [ ] Improve rule coverage using a separate development set, not the held-out challenge set
- [ ] Create a new untouched challenge set before evaluating any revised classifier
- [ ] Integrate an AI classification model
- [ ] Compare AI model and rule-based baseline
- [ ] Add human-review controls

## Technology

- Python
- JSON
- Streamlit
- pandas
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
