"""Transparent baseline classifier for synthetic crypto support tickets.

This prototype uses explicit keyword rules; it is not an AI model.
Security-related classifications always require human review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "tickets.json"

SECURITY_TERMS = (
    "unauthorised", "unauthorized", "did not authorise",
    "did not authorize", "phishing", "suspicious website",
    "connect my wallet", "stolen tokens",
)
CREDENTIAL_TERMS = ("recovery phrase", "seed phrase", "private key")
CREDENTIAL_REQUEST_TERMS = (
    "enter", "share", "provide", "type", "submit", "give me",
    "asking me for", "asking me to",
)
TRANSACTION_TERMS = (
    "transaction", "transfer", "pending", "transaction id", "txid",
    "gas fee", "network fee", "sent ", "recipient",
)
TRANSACTION_URGENT_TERMS = (
    "pending", "lost", "not received", "failed", "failure", "reverted",
    "wrong address", "incorrect address", "wrong recipient",
)
NETWORK_TERMS = (
    "wrong network", "arbitrum", "ethereum mainnet", "network mismatch",
    "wrong chain", "chain id", "chain selection",
)
NETWORK_MISMATCH_TERMS = (
    "wrong network", "network mismatch", "wrong chain", "chain selection",
    "recipient was expecting", "instead of ethereum mainnet",
    "selected polygon instead",
)
NETWORK_FEE_INFO_TERMS = (
    "network fee", "gas fee", "fee higher", "fees higher",
)
WALLET_TERMS = (
    "wallet", "balance", "restore", "reinstall", "app crashes",
    "crashes", "crash", "swap screen",
)
ACCOUNT_TERMS = (
    "log in", "login", "account", "contacted support", "support twice",
)
ACCOUNT_LOCKOUT_TERMS = (
    "account has been locked", "account is locked", "locked out",
    "account lockout", "failed login attempts",
)
NEGATIVE_TERMS = (
    "frustrating", "lost", "empty", "crashes", "crash", "stolen",
    "did not", "cannot", "can't", "unable", "nobody", "not resolved",
    "failed", "failure", "too low", "will not connect", "won't connect",
    "not syncing", "outdated", "accidentally shared", "wrong address",
    "incorrect address", "wrong recipient",
)
POSITIVE_TERMS = (
    "thank you", "thanks", "everything is fine", "resolved",
)


def contains_any(text: str, terms: tuple[str, ...]) -> bool:
    """Return True when any phrase appears in normalised text."""
    return any(term in text for term in terms)


def is_security_risk(text: str) -> bool:
    """Detect explicit security indicators or requests for wallet secrets."""
    explicit_risk = contains_any(text, SECURITY_TERMS)
    credential_mentioned = contains_any(text, CREDENTIAL_TERMS)
    credential_requested = contains_any(text, CREDENTIAL_REQUEST_TERMS)
    return explicit_risk or (credential_mentioned and credential_requested)


def classify_ticket(ticket: dict[str, Any]) -> dict[str, Any]:
    """Classify one ticket with explainable keyword rules."""
    message = str(ticket.get("message", "")).strip()
    text = message.lower()

    if not message:
        raise ValueError("Ticket message cannot be empty.")

    # Security takes precedence, but merely possessing a recovery phrase
    # must not be confused with being asked to disclose it.
    if is_security_risk(text):
        category = "Security"
        priority = "P1"
        escalation = "Security"
        reason = "Potential credential exposure or unrecognised activity."
        human_review = True

    elif contains_any(text, NETWORK_TERMS):
        category = "Network"
        network_mismatch = contains_any(text, NETWORK_MISMATCH_TERMS)
        fee_information_request = contains_any(text, NETWORK_FEE_INFO_TERMS)

        if network_mismatch:
            priority = "P2"
            escalation = "Operations"
            reason = "Network selection or recipient-chain mismatch needs review."
            human_review = True
        elif fee_information_request:
            priority = "P3"
            escalation = "None"
            reason = "Informational network-fee question; no escalation trigger detected."
            human_review = False
        else:
            priority = "P3"
            escalation = "Operations"
            reason = "Network-related issue needs initial operational assessment."
            human_review = True

    elif contains_any(text, TRANSACTION_TERMS):
        urgent = contains_any(text, TRANSACTION_URGENT_TERMS)
        category = "Transaction"
        priority = "P2" if urgent else "P4"
        escalation = "Engineering" if urgent else "None"
        reason = (
            "Failed, pending or potentially misdirected transaction needs investigation."
            if urgent
            else "Transaction status or transfer guidance requested."
        )
        human_review = urgent

    elif contains_any(text, ACCOUNT_TERMS):
        category = "Account"
        account_lockout = contains_any(text, ACCOUNT_LOCKOUT_TERMS)
        repeated_contact = contains_any(text, ("twice", "nobody", "not resolved"))
        priority = "P2" if account_lockout or repeated_contact else "P3"
        escalation = "Operations"
        reason = (
            "Account lockout or repeated unresolved support contact needs review."
            if account_lockout or repeated_contact
            else "Account access or support question reported."
        )
        human_review = account_lockout or repeated_contact

    elif contains_any(text, WALLET_TERMS):
        category = "Wallet"
        restoration_issue = contains_any(text, ("restore", "reinstall", "empty"))
        application_crash = contains_any(text, ("crash", "crashes"))
        priority = "P2" if restoration_issue else "P3"
        escalation = "Operations" if restoration_issue else "Engineering"
        reason = "Wallet display, restoration or application behaviour reported."
        human_review = not application_crash or restoration_issue

    else:
        category = "Other"
        priority = "P4"
        escalation = "None"
        reason = "No specific routing rule matched; manual triage may be needed."
        human_review = True

    if contains_any(text, NEGATIVE_TERMS):
        sentiment = "Negative"
    elif contains_any(text, POSITIVE_TERMS):
        sentiment = "Positive"
    else:
        sentiment = "Neutral"

    return {
        "ticket_id": ticket.get("ticket_id", "UNKNOWN"),
        "predicted_category": category,
        "predicted_priority": priority,
        "predicted_sentiment": sentiment,
        "predicted_escalation": escalation,
        "human_review": human_review,
        "reason": reason,
        "classifier": "baseline_rules_v2",
    }


def load_tickets(path: Path = DATA_PATH) -> list[dict[str, Any]]:
    """Load the JSON dataset and validate its top-level structure."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Dataset not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Dataset contains invalid JSON: {exc}") from exc

    if not isinstance(data, list):
        raise ValueError("Dataset must contain a JSON array.")
    return data


def main() -> None:
    tickets = load_tickets()
    print(f"Loaded {len(tickets)} synthetic tickets.\n")

    for ticket in tickets:
        result = classify_ticket(ticket)
        print(
            f"{result['ticket_id']} | "
            f"{result['predicted_category']} | "
            f"{result['predicted_priority']} | "
            f"{result['predicted_sentiment']} | "
            f"{result['predicted_escalation']} | "
            f"Human review: {result['human_review']}"
        )


if __name__ == "__main__":
    main()
