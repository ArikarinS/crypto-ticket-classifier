"""Explainable rule-based classifier for synthetic crypto support tickets.

Classifier v3.1 uses word-boundary phrase matching and separates issue category
from priority, escalation, sentiment and human-review decisions. It is not AI.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "tickets.json"

SECURITY_TERMS = (
    "unauthorised", "unauthorized", "did not authorise", "did not authorize",
    "phishing", "suspicious website", "fake website", "imitation support page",
    "connect my wallet", "stolen tokens", "unrecognised transaction",
    "unrecognized transaction", "unrecognised approval", "unrecognized approval",
    "unfamiliar token permission", "token approval i do not recognise",
    "token approval i don't recognise", "approval i do not recognise",
)
SECRET_TERMS = (
    "recovery phrase", "recovery words", "seed phrase", "seed words",
    "recovery word", "seed word", "private key", "secret phrase",
)
SECRET_DISCLOSURE_VERBS = (
    "enter", "share", "provide", "type", "submit", "send", "give",
    "disclose", "reveal", "input", "asked me to", "asked me for",
    "asking me to", "asking me for", "typed", "entered", "shared",
)
SUSPICIOUS_ACTION_TERMS = (
    "connect my wallet", "connect the wallet", "connect wallet",
    "sign a message", "approve a message", "approve a transaction",
    "sign this message", "receive a refund", "unlock my wallet",
    "unlock my account",
)
UNKNOWN_APPROVAL_TERMS = (
    "token approval", "token permission", "spending permission",
    "wallet permission", "approval in my wallet", "new permission",
)
UNRECOGNISED_TERMS = (
    "do not recognise", "don't recognise", "dont recognise",
    "do not recognize", "don't recognize", "dont recognize",
    "not recognise", "not recognize", "unrecognised", "unrecognized",
    "unfamiliar", "did not approve", "didn't approve",
    "don't remember approving", "do not remember approving",
    "don't recall approving", "do not recall approving",
    "never approved", "not something i approved",
)

NETWORK_TERMS = (
    "network", "blockchain network", "chain id", "chain selection",
    "wrong chain", "wrong network", "network mismatch", "arbitrum",
    "polygon", "ethereum mainnet", "priority fee", "network fee",
    "gas fee", "selected base", "on base", "on ethereum instead",
    "on polygon instead", "on arbitrum instead",
)
NETWORK_MISMATCH_TERMS = (
    "wrong network", "network mismatch", "wrong chain", "chain selection",
    "recipient was expecting", "instead of ethereum mainnet",
    "selected polygon instead", "selected base", "on ethereum instead",
    "on polygon instead", "on arbitrum instead", "sent on ethereum instead",
    "sent on polygon instead", "sent on arbitrum instead",
)
NETWORK_FEE_TERMS = (
    "network fee", "gas fee", "priority fee", "fee higher",
    "fees higher", "network fees", "gas fees",
)

TRANSACTION_TERMS = (
    "transaction", "transfer", "txid", "transaction id", "transaction hash",
    "transaction reference", "reference number for a transfer",
    "waiting to confirm", "waiting for confirmation", "reverted",
    "transaction failed", "transfer failed", "failed transaction",
)
TRANSACTION_STATUS_TERMS = (
    "confirmed", "pending", "failed", "reverted", "waiting to confirm",
    "waiting for confirmation", "still confirming", "was sent", "has been sent",
)
TRANSACTION_URGENT_TERMS = (
    "pending", "waiting to confirm", "waiting for confirmation",
    "still confirming", "reverted", "failed", "failure", "not received",
    "wrong address", "incorrect address", "wrong recipient",
    "address with a typo", "mistyped address", "typo in the address",
    "sent to the wrong", "sent it to the wrong",
)

ACCOUNT_TERMS = (
    "log in", "login", "sign in", "sign-in", "account", "profile",
    "verification email", "authenticator", "two-factor", "2fa",
    "contacted support", "message to support", "message to the support",
    "fourth message", "third message", "second message", "account registration",
)
ACCOUNT_LOCKOUT_TERMS = (
    "account has been locked", "account is locked", "profile is locked",
    "profile locked", "locked out", "account lockout", "failed login attempts",
    "unsuccessful sign-in attempts", "unsuccessful sign in attempts",
    "too many login attempts", "too many sign-in attempts",
)
REPEATED_CONTACT_TERMS = (
    "contacted support twice", "contacted support three times",
    "contacted support four times", "third message", "fourth message",
    "fourth time", "third time", "again and again", "repeatedly contacted",
    "multiple times", "nobody has resolved", "nobody has given me an update",
    "still unresolved", "still not resolved", "issue is still unresolved",
    "fourth message to support",
)

WALLET_TERMS = (
    "wallet", "balance", "restore", "reinstall", "app crashes",
    "crashes", "crash", "swap screen", "hardware wallet", "ledger",
    "device isn't detected", "device is not detected", "not detected",
    "not refreshing", "hasn't refreshed", "has not refreshed",
    "not sync", "syncing", "synchronising", "synchronizing",
    "activity is outdated", "activity hasn't refreshed", "activity has not refreshed",
    "asset list", "token is absent", "tokens are absent", "liquidity provider",
    "swap quote", "quote screen", "desktop app", "desktop application",
    "portfolio screen", "closes immediately", "displayed activity",
)

NEGATIVE_TERMS = (
    "frustrating", "frustrated", "empty", "crashes", "crash", "stolen", "lost",
    "did not", "cannot", "can't", "unable", "nobody", "not resolved",
    "failed", "failure", "too low", "will not connect", "won't connect",
    "not syncing", "not sync", "outdated", "accidentally shared",
    "wrong address", "incorrect address", "wrong recipient",
    "not detected", "isn't detected", "is not detected", "unavailable",
    "closes immediately", "never arrived", "didn't arrive", "can't complete",
    "cannot complete", "not recognised", "not recognized",
    "not recognise", "not recognize", "typo in the address",
    "mistyped address", "profile is locked", "account is locked",
    "locked out", "fake website", "page that looked like official",
    "typed my seed words", "typed my seed phrase", "entered my seed words",
    "address with a typo", "with a typo", "don't remember approving",
    "do not remember approving", "don't recall approving",
    "do not recall approving", "unfamiliar token permission",
    "unrecognised token permission", "unrecognized token permission",
)
POSITIVE_TERMS = (
    "thank you", "thanks", "everything is fine", "all working now",
    "issue resolved", "problem resolved",
)
NEGATED_LOSS_TERMS = (
    "haven't lost", "have not lost", "hasn't lost", "has not lost",
    "didn't lose", "did not lose", "not lost", "no funds lost",
)


def normalise(text: str) -> str:
    """Normalise apostrophes and whitespace for predictable phrase matching."""
    text = text.casefold().replace("’", "'").replace("‘", "'")
    return " ".join(text.split())


def contains_phrase(text: str, phrase: str) -> bool:
    """Match a phrase at word boundaries; 'sent' cannot match inside 'absent'."""
    escaped = re.escape(normalise(phrase)).replace(r"\ ", r"\s+")
    pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
    return re.search(pattern, text) is not None


def contains_any(text: str, phrases: tuple[str, ...]) -> bool:
    """Return True when any whole-word phrase appears."""
    return any(contains_phrase(text, phrase) for phrase in phrases)


def is_security_risk(text: str) -> bool:
    """Detect credential disclosure, suspicious wallet actions or unknown approvals."""
    explicit_risk = contains_any(text, SECURITY_TERMS)
    secret_disclosure = (
        contains_any(text, SECRET_TERMS)
        and contains_any(text, SECRET_DISCLOSURE_VERBS)
    )
    fake_site_secret_entry = (
        contains_any(text, ("fake website", "imitation support page", "page that looked like official"))
        and contains_any(text, SECRET_TERMS)
        and contains_any(text, ("typed", "entered", "shared", "input"))
    )
    suspicious_wallet_action = (
        contains_any(text, SUSPICIOUS_ACTION_TERMS)
        and contains_any(text, ("stranger", "someone", "person", "website", "link", "refund"))
    )
    unknown_approval = (
        contains_any(text, UNKNOWN_APPROVAL_TERMS)
        and contains_any(text, UNRECOGNISED_TERMS)
    )
    return (
        explicit_risk
        or secret_disclosure
        or fake_site_secret_entry
        or suspicious_wallet_action
        or unknown_approval
    )


def detect_category(text: str) -> str:
    """Identify the issue domain independently from urgency and routing."""
    if is_security_risk(text):
        return "Security"

    network_mismatch = contains_any(text, NETWORK_MISMATCH_TERMS)
    if network_mismatch:
        return "Network"

    has_transaction_context = contains_any(text, TRANSACTION_TERMS) or contains_any(
        text, ("swap", "sent funds", "sent coins", "sent usdc", "tokens were sent")
    )
    explicit_transaction_status = (
        has_transaction_context
        and contains_any(text, TRANSACTION_STATUS_TERMS)
    )
    if explicit_transaction_status:
        return "Transaction"

    network_fee_question = contains_any(text, NETWORK_FEE_TERMS)
    if network_fee_question:
        return "Network"

    has_network_context = contains_any(text, NETWORK_TERMS)
    if has_network_context and contains_any(
        text, ("selected", "sent on", "recipient", "expecting", "network")
    ):
        return "Network"

    if contains_any(text, ACCOUNT_TERMS):
        return "Account"

    if contains_any(text, WALLET_TERMS):
        return "Wallet"

    if contains_any(text, TRANSACTION_TERMS):
        return "Transaction"

    return "Other"


def detect_sentiment(text: str) -> str:
    """Use cautious phrase rules; negate explicit loss reassurance."""
    sentiment_text = text
    if contains_any(text, NEGATED_LOSS_TERMS):
        sentiment_text = re.sub(
            r"\b(?:haven't|have not|hasn't|has not|didn't|did not|not)\s+lost\b",
            "lossnegated",
            sentiment_text,
        )
        sentiment_text = sentiment_text.replace("no funds lost", "lossnegated")

    if contains_any(sentiment_text, NEGATIVE_TERMS):
        return "Negative"
    if contains_any(sentiment_text, POSITIVE_TERMS):
        return "Positive"
    return "Neutral"


def classify_ticket(ticket: dict[str, Any]) -> dict[str, Any]:
    """Classify category, then apply separate priority and routing policies."""
    message = str(ticket.get("message", "")).strip()
    if not message:
        raise ValueError("Ticket message cannot be empty.")

    text = normalise(message)
    category = detect_category(text)
    sentiment = detect_sentiment(text)

    security_risk = category == "Security"
    network_mismatch = contains_any(text, NETWORK_MISMATCH_TERMS)
    network_fee_question = category == "Network" and contains_any(text, NETWORK_FEE_TERMS)
    transaction_urgent = category == "Transaction" and contains_any(
        text, TRANSACTION_URGENT_TERMS
    )
    account_lockout = category == "Account" and contains_any(text, ACCOUNT_LOCKOUT_TERMS)
    repeated_contact = category == "Account" and contains_any(text, REPEATED_CONTACT_TERMS)
    wallet_restore = category == "Wallet" and contains_any(
        text, ("restore", "reinstall", "empty", "missing assets")
    )
    wallet_application_crash = category == "Wallet" and contains_any(
        text, ("crash", "crashes", "closes immediately")
    )

    if security_risk:
        priority = "P1"
    elif network_mismatch or transaction_urgent or account_lockout or repeated_contact or wallet_restore:
        priority = "P2"
    elif category in ("Network", "Wallet", "Account"):
        priority = "P3"
    else:
        priority = "P4"

    if security_risk:
        escalation = "Security"
    elif network_mismatch:
        escalation = "Operations"
    elif transaction_urgent:
        escalation = "Engineering"
    elif category == "Account":
        escalation = "Operations"
    elif category == "Wallet":
        escalation = "Operations" if wallet_restore else "Engineering"
    else:
        escalation = "None"

    if security_risk or network_mismatch or transaction_urgent or account_lockout or repeated_contact or wallet_restore:
        human_review = True
    elif category == "Network" and network_fee_question:
        human_review = False
    elif category == "Wallet":
        human_review = not wallet_application_crash
    elif category == "Account":
        human_review = False
    else:
        human_review = False

    if security_risk:
        reason = "Potential credential exposure, suspicious wallet action or unrecognised approval."
    elif network_mismatch:
        reason = "Network or chain-selection mismatch requires operational review."
    elif network_fee_question:
        reason = "Informational network-fee question; no escalation trigger detected."
    elif transaction_urgent:
        reason = "Pending, failed, reverted or potentially misdirected transaction needs investigation."
    elif category == "Transaction":
        reason = "Routine transaction status or transfer guidance requested."
    elif account_lockout:
        reason = "Account lockout requires operational review."
    elif repeated_contact:
        reason = "Repeated unresolved support contact requires follow-up."
    elif category == "Account":
        reason = "Account access or verification issue reported."
    elif wallet_restore:
        reason = "Wallet restoration or missing-assets issue requires careful review."
    elif category == "Wallet":
        reason = "Wallet, device, synchronisation or application issue reported."
    else:
        reason = "No specific routing rule matched; manual triage may be needed."

    return {
        "ticket_id": ticket.get("ticket_id", "UNKNOWN"),
        "predicted_category": category,
        "predicted_priority": priority,
        "predicted_sentiment": sentiment,
        "predicted_escalation": escalation,
        "human_review": human_review,
        "reason": reason,
        "classifier": "baseline_rules_v3_1",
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
            f"{result['ticket_id']} | {result['predicted_category']} | "
            f"{result['predicted_priority']} | {result['predicted_sentiment']} | "
            f"{result['predicted_escalation']} | Human review: {result['human_review']}"
        )


if __name__ == "__main__":
    main()
