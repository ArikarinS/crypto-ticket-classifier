"""Evaluate the rule-based baseline against synthetic reference labels.

Metrics describe agreement with synthetic portfolio datasets, not production
or real-world performance.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from src.classifier import DATA_PATH, classify_ticket, load_tickets

LABEL_FIELDS = {
    "category": ("expected_category", "predicted_category"),
    "priority": ("expected_priority", "predicted_priority"),
    "sentiment": ("expected_sentiment", "predicted_sentiment"),
    "escalation": ("expected_escalation", "predicted_escalation"),
    "human_review": ("human_review", "human_review"),
}


def evaluate_tickets(tickets: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate per-field agreement and category confusion matrix."""
    if not tickets:
        raise ValueError("Cannot evaluate an empty ticket dataset.")

    metrics: dict[str, Any] = {}
    mismatches: list[dict[str, Any]] = []
    exact_matches = 0
    category_counts: dict[str, Counter[str]] = defaultdict(Counter)
    categories = sorted(
        {str(ticket["expected_category"]) for ticket in tickets}
        | {classify_ticket(ticket)["predicted_category"] for ticket in tickets}
    )

    for ticket in tickets:
        prediction = classify_ticket(ticket)
        ticket_match = True

        for field, (expected_key, predicted_key) in LABEL_FIELDS.items():
            expected = ticket[expected_key]
            predicted = prediction[predicted_key]
            if expected != predicted:
                ticket_match = False
                mismatches.append(
                    {
                        "ticket_id": ticket.get("ticket_id", "UNKNOWN"),
                        "field": field,
                        "expected": expected,
                        "predicted": predicted,
                    }
                )

        if ticket_match:
            exact_matches += 1

        category_counts[str(ticket["expected_category"])][
            prediction["predicted_category"]
        ] += 1

    for field, (expected_key, predicted_key) in LABEL_FIELDS.items():
        correct = sum(
            1
            for ticket in tickets
            if ticket[expected_key] == classify_ticket(ticket)[predicted_key]
        )
        metrics[field] = {
            "correct": correct,
            "total": len(tickets),
            "accuracy": round(correct / len(tickets), 4),
        }

    confusion_matrix = {
        actual: {
            predicted: category_counts[actual][predicted]
            for predicted in categories
        }
        for actual in categories
    }

    return {
        "classifier": "baseline_rules_v2",
        "dataset_size": len(tickets),
        "exact_match": {
            "correct_tickets": exact_matches,
            "total_tickets": len(tickets),
            "accuracy": round(exact_matches / len(tickets), 4),
        },
        "field_metrics": metrics,
        "category_confusion_matrix": {
            "labels": categories,
            "rows_are": "reference_category",
            "columns_are": "predicted_category",
            "counts": confusion_matrix,
        },
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "limitations": [
            "The datasets are synthetic and small.",
            "Reference labels are manually authored for portfolio evaluation.",
            "Results measure agreement with these fixtures only.",
            "Keyword rules may fail on paraphrases, context, negation and ambiguity.",
            "No production or customer data is used.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DATA_PATH,
        help="JSON dataset to evaluate (defaults to data/tickets.json).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path for saving the JSON evaluation report.",
    )
    args = parser.parse_args()

    report = evaluate_tickets(load_tickets(args.dataset))
    print(f"Dataset: {args.dataset}")
    print(f"Baseline evaluation: {report['dataset_size']} synthetic tickets")
    print(
        "Exact-match agreement: "
        f"{report['exact_match']['correct_tickets']}/"
        f"{report['exact_match']['total_tickets']} "
        f"({report['exact_match']['accuracy']:.1%})"
    )
    print("\\nPer-field agreement:")
    for field, result in report["field_metrics"].items():
        print(
            f"- {field}: {result['correct']}/{result['total']} "
            f"({result['accuracy']:.1%})"
        )
    print(f"Field mismatches: {report['mismatch_count']}")

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, indent=2) + "\\n",
            encoding="utf-8",
        )
        print(f"\\nReport saved to: {args.output}")


if __name__ == "__main__":
    main()
