import unittest

from src.classifier import classify_ticket, load_tickets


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

    def test_empty_message_is_rejected(self):
        with self.assertRaises(ValueError):
            self.classify("   ")

    def test_dataset_matches_reference_labels(self):
        tickets = load_tickets()
        self.assertEqual(len(tickets), 12)

        fields = {
            "expected_category": "predicted_category",
            "expected_priority": "predicted_priority",
            "expected_sentiment": "predicted_sentiment",
            "expected_escalation": "predicted_escalation",
            "human_review": "human_review",
        }

        mismatches = []
        for ticket in tickets:
            prediction = classify_ticket(ticket)
            for expected_field, predicted_field in fields.items():
                expected = ticket[expected_field]
                actual = prediction[predicted_field]
                if expected != actual:
                    mismatches.append(
                        f"{ticket['ticket_id']} {expected_field}: "
                        f"expected {expected!r}, got {actual!r}"
                    )

        self.assertEqual(mismatches, [], "\\n".join(mismatches))


if __name__ == "__main__":
    unittest.main()
