"""Pure data helpers for the Streamlit evaluation dashboard.

This module has no Streamlit or pandas dependency so its behaviour can be
covered by the standard-library unit test suite.
"""

from __future__ import annotations

from typing import Any

from src.classifier import classify_ticket
from src.evaluate import evaluate_tickets


FIELD_MAP = (
    ("category", "expected_category", "predicted_category"),
    ("priority", "expected_priority", "predicted_priority"),
    ("sentiment", "expected_sentiment", "predicted_sentiment"),
    ("escalation", "expected_escalation", "predicted_escalation"),
    ("human_review", "human_review", "human_review"),
)


def build_ticket_records(tickets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return one flat reference-versus-prediction record per ticket."""
    records: list[dict[str, Any]] = []

    for ticket in tickets:
        prediction = classify_ticket(ticket)
        mismatches: list[str] = []
        record: dict[str, Any] = {
            "ticket_id": ticket.get("ticket_id", "UNKNOWN"),
            "scenario": ticket.get("scenario", ""),
            "message": ticket.get("message", ""),
            "reason": prediction["reason"],
            "classifier": prediction["classifier"],
        }

        for field, expected_key, predicted_key in FIELD_MAP:
            expected = ticket[expected_key]
            predicted = prediction[predicted_key]
            record[f"expected_{field}"] = expected
            record[f"predicted_{field}"] = predicted
            if expected != predicted:
                mismatches.append(field)

        record["exact_match"] = not mismatches
        record["mismatch_count"] = len(mismatches)
        record["mismatch_fields"] = ", ".join(mismatches)
        records.append(record)

    return records


def build_dataset_metrics(tickets: list[dict[str, Any]]) -> dict[str, Any]:
    """Return the same evaluation metrics used by the command-line evaluator."""
    return evaluate_tickets(tickets)
