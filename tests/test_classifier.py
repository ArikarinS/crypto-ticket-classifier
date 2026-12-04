import unittest

from src.classifier import classify_ticket, load_tickets
from src.evaluate import evaluate_tickets


class ClassifierTests(unittest.TestCase):
    def classify(self, message: str):
        return classify_ticket({"ticket_id": "TEST-001", "message": message})

    def test_security_takes_priority(self):
        result = self.classify("I did not authorise this outgoing transaction.")
        self.assertEqual(result["predicted_category"], "Security")
        self.assertEqual(result["predicted_priority"], "P1")
        self.assertEqual(result["predicted_escalation"], "Security")
        self.assertTrue(result["human_review"])

    def test_secret_disclosure_request_is_security(self):
        result = self.classify("An email asks me to enter my recovery phrase.")
        self.assertEqual(result["predicted_category"], "Security")

    def test_possession_of_recovery_phrase_is_not_automatically_security(self):
        result = self.classify(
            "I cannot restore my wallet. I still have my recovery phrase."
        )
        self.assertEqual(result["predicted_category"], "Wallet")

    def test_pending_transaction(self):
        result = self.classify("My ETH transfer is pending for three hours.")
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_escalation"], "Engineering")

    def test_empty_message_is_rejected(self):
        with self.assertRaises(ValueError):
            self.classify("   ")

    def test_dataset_schema_and_unique_ids(self):
        tickets = load_tickets()
        self.assertEqual(len(tickets), 30)
        ids = [ticket["ticket_id"] for ticket in tickets]
        self.assertEqual(len(ids), len(set(ids)))

        required = {
            "ticket_id",
            "message",
            "expected_category",
            "expected_priority",
            "expected_sentiment",
            "expected_escalation",
            "human_review",
            "scenario",
        }
        for ticket in tickets:
            self.assertTrue(required.issubset(ticket))
            self.assertTrue(ticket["message"].strip())
            self.assertIsInstance(ticket["human_review"], bool)

    def test_evaluation_reports_metrics_and_mismatches(self):
        report = evaluate_tickets(load_tickets())
        self.assertEqual(report["dataset_size"], 30)
        self.assertIn("category", report["field_metrics"])
        self.assertIn("category_confusion_matrix", report)
        self.assertGreaterEqual(report["mismatch_count"], 0)
        self.assertEqual(
            report["exact_match"]["total_tickets"],
            report["dataset_size"],
        )


if __name__ == "__main__":
    unittest.main()
