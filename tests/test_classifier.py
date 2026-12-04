import unittest

from src.classifier import classify_ticket


class ClassifierTests(unittest.TestCase):
    def classify(self, message: str):
        return classify_ticket({"ticket_id": "TEST-001", "message": message})

    def test_security_takes_priority(self):
        result = self.classify("I did not authorise this outgoing transaction.")
        self.assertEqual(result["predicted_category"], "Security")
        self.assertEqual(result["predicted_priority"], "P1")
        self.assertEqual(result["predicted_escalation"], "Security")
        self.assertTrue(result["human_review"])

    def test_pending_transaction(self):
        result = self.classify("My ETH transfer is pending for three hours.")
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P2")

    def test_empty_message_is_rejected(self):
        with self.assertRaises(ValueError):
            self.classify("   ")


if __name__ == "__main__":
    unittest.main()
