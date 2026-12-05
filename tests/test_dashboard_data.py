import unittest
from pathlib import Path

from src.classifier import load_tickets
from src.dashboard_data import build_dataset_metrics, build_ticket_records


class DashboardDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.tickets = load_tickets(root / "data" / "holdout_v1.json")
        cls.records = build_ticket_records(cls.tickets)
        cls.metrics = build_dataset_metrics(cls.tickets)

    def test_dashboard_returns_one_record_per_input_ticket(self):
        self.assertEqual(len(self.records), len(self.tickets))
        self.assertEqual(
            {record["ticket_id"] for record in self.records},
            {ticket["ticket_id"] for ticket in self.tickets},
        )

    def test_dashboard_exact_match_count_agrees_with_evaluator(self):
        dashboard_exact = sum(record["exact_match"] for record in self.records)
        self.assertEqual(
            dashboard_exact,
            self.metrics["exact_match"]["correct_tickets"],
        )
        self.assertEqual(dashboard_exact, 7)

    def test_dashboard_field_counts_agree_with_evaluator(self):
        for field in ("category", "priority", "sentiment", "escalation", "human_review"):
            dashboard_correct = sum(
                record[f"expected_{field}"] == record[f"predicted_{field}"]
                for record in self.records
            )
            self.assertEqual(
                dashboard_correct,
                self.metrics["field_metrics"][field]["correct"],
            )

    def test_mismatch_fields_identify_only_disagreements(self):
        for record in self.records:
            expected_mismatches = [
                field
                for field in ("category", "priority", "sentiment", "escalation", "human_review")
                if record[f"expected_{field}"] != record[f"predicted_{field}"]
            ]
            actual_mismatches = (
                record["mismatch_fields"].split(", ")
                if record["mismatch_fields"]
                else []
            )
            self.assertEqual(actual_mismatches, expected_mismatches)
            self.assertEqual(record["exact_match"], not expected_mismatches)


if __name__ == "__main__":
    unittest.main()
