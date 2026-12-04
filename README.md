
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

## Development Roadmap

- [ ] Create synthetic crypto support ticket dataset
- [ ] Implement baseline rule-based classifier
- [ ] Add priority and escalation logic
- [ ] Integrate an AI classification model
- [ ] Add human-review controls
- [ ] Build an evaluation and testing framework
- [ ] Create a simple interactive dashboard
- [ ] Document limitations and test results

## Technology

Planned:
- Python
- JSON
- Git and GitHub
- AI model/API integration
- Automated testing

## Responsible AI and Security

This project uses synthetic support scenarios and is intended for educational and portfolio purposes.

- Never request or process seed phrases or private keys.
- Never expose passwords, credentials or confidential customer information.
- Treat security-related classifications as recommendations requiring human review.
- Do not automatically execute wallet transactions or security actions.
- Verify technical guidance against relevant official documentation.

## Project Status

**Status:** Initial setup

Features listed in the roadmap are planned and should not be considered implemented until completed and tested.

## Scope and Limitations

This is a portfolio project, not a production support system. Classification accuracy, model performance and operational impact will be reported only after implementation and testing.

## Author

**Sameeya Ranjan**

Crypto Support & Operations | Technical Support | Customer Success | Support QA

- GitHub: https://github.com/ArikarinS
- LinkedIn: https://www.linkedin.com/in/sameeya-ranjan/
