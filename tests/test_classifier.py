import unittest
from pathlib import Path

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

    def test_failed_transaction_requires_technical_review(self):
        result = self.classify(
            "My ETH transaction failed because the gas fee was too low."
        )
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_sentiment"], "Negative")
        self.assertEqual(result["predicted_escalation"], "Engineering")
        self.assertTrue(result["human_review"])

    def test_wrong_recipient_address_requires_review(self):
        result = self.classify(
            "I sent funds to the wrong address and the transaction is confirmed."
        )
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_sentiment"], "Negative")
        self.assertEqual(result["predicted_escalation"], "Engineering")
        self.assertTrue(result["human_review"])

    def test_account_lockout_is_high_priority(self):
        result = self.classify(
            "My account has been locked after several failed login attempts."
        )
        self.assertEqual(result["predicted_category"], "Account")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_escalation"], "Operations")
        self.assertTrue(result["human_review"])

    def test_informational_network_fee_question_is_not_escalated(self):
        result = self.classify(
            "Why is the Arbitrum network fee higher than I expected?"
        )
        self.assertEqual(result["predicted_category"], "Network")
        self.assertEqual(result["predicted_priority"], "P3")
        self.assertEqual(result["predicted_escalation"], "None")
        self.assertFalse(result["human_review"])

    def test_network_selection_mismatch_requires_review(self):
        result = self.classify(
            "I selected Polygon instead of Ethereum mainnet when sending tokens."
        )
        self.assertEqual(result["predicted_category"], "Network")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_escalation"], "Operations")
        self.assertTrue(result["human_review"])

    def test_hardware_wallet_connection_problem_is_negative(self):
        result = self.classify(
            "My Ledger hardware wallet will not connect to the desktop application."
        )
        self.assertEqual(result["predicted_sentiment"], "Negative")

    def test_wallet_sync_problem_is_negative(self):
        result = self.classify(
            "My wallet is not syncing and the displayed activity is outdated."
        )
        self.assertEqual(result["predicted_sentiment"], "Negative")

    def test_reported_seed_phrase_disclosure_is_negative(self):
        result = self.classify(
            "I accidentally shared my seed phrase on a fake website."
        )
        self.assertEqual(result["predicted_category"], "Security")
        self.assertEqual(result["predicted_sentiment"], "Negative")
        self.assertTrue(result["human_review"])

    def test_empty_message_is_rejected(self):
        with self.assertRaises(ValueError):
            self.classify("   ")

    def test_dataset_schema_and_unique_ids(self):
        tickets = load_tickets()
        self.assertEqual(len(tickets), 30)
        ids = [ticket["ticket_id"] for ticket in tickets]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(ticket["ticket_id"].startswith("CTC-") for ticket in tickets))

        required = {
            "ticket_id", "message", "expected_category", "expected_priority",
            "expected_sentiment", "expected_escalation", "human_review", "scenario",
        }
        for ticket in tickets:
            self.assertTrue(required.issubset(ticket))
            self.assertTrue(ticket["message"].strip())
            self.assertIsInstance(ticket["human_review"], bool)

    def test_validation_dataset_is_separate_and_has_unique_ids(self):
        path = Path(__file__).resolve().parents[1] / "data" / "validation_tickets.json"
        tickets = load_tickets(path)
        self.assertEqual(len(tickets), 20)
        ids = [ticket["ticket_id"] for ticket in tickets]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(ticket_id.startswith("VAL-") for ticket_id in ids))

    def test_evaluation_reports_metrics_and_mismatches(self):
        report = evaluate_tickets(load_tickets())
        self.assertEqual(report["dataset_size"], 30)
        self.assertEqual(report["classifier"], "baseline_rules_v2")
        self.assertIn("category", report["field_metrics"])
        self.assertIn("category_confusion_matrix", report)
        self.assertGreaterEqual(report["mismatch_count"], 0)
        self.assertEqual(
            report["exact_match"]["total_tickets"],
            report["dataset_size"],
        )


if __name__ == "__main__":
    unittest.main()
