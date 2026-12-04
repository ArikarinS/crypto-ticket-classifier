import unittest
from pathlib import Path

from src.classifier import classify_ticket, contains_phrase, load_tickets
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

    def test_recovery_words_paraphrase_is_security(self):
        result = self.classify("A person asked me to send my twelve recovery words.")
        self.assertEqual(result["predicted_category"], "Security")
        self.assertTrue(result["human_review"])

    def test_fake_site_seed_words_entry_is_security(self):
        result = self.classify("I typed my seed words into a fake website.")
        self.assertEqual(result["predicted_category"], "Security")
        self.assertEqual(result["predicted_sentiment"], "Negative")

    def test_unfamiliar_token_permission_is_security(self):
        result = self.classify("A new token permission appeared that I don't recognise.")
        self.assertEqual(result["predicted_category"], "Security")

    def test_suspicious_wallet_connection_is_security(self):
        result = self.classify("A stranger asked me to connect my wallet and sign a message to receive a refund.")
        self.assertEqual(result["predicted_category"], "Security")

    def test_possession_of_recovery_phrase_is_not_automatically_security(self):
        result = self.classify("I cannot restore my wallet. I still have my recovery phrase.")
        self.assertEqual(result["predicted_category"], "Wallet")

    def test_waiting_to_confirm_is_urgent_transaction(self):
        result = self.classify("My ETH transfer is still waiting to confirm after an hour.")
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_escalation"], "Engineering")

    def test_reverted_swap_is_transaction(self):
        result = self.classify("The explorer marks my swap as reverted after I submitted it.")
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P2")

    def test_wrong_recipient_typo_is_urgent(self):
        result = self.classify("I sent coins to an address with a typo, and the transfer confirmed.")
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_sentiment"], "Negative")

    def test_informational_priority_fee_is_not_escalated(self):
        result = self.classify("Could you explain what a priority fee is before I send?")
        self.assertEqual(result["predicted_category"], "Network")
        self.assertEqual(result["predicted_priority"], "P3")
        self.assertEqual(result["predicted_escalation"], "None")
        self.assertFalse(result["human_review"])

    def test_network_selection_base_is_network_issue(self):
        result = self.classify("I selected Base, but my tokens were sent on Ethereum instead.")
        self.assertEqual(result["predicted_category"], "Network")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_escalation"], "Operations")

    def test_absent_does_not_match_sent(self):
        self.assertFalse(contains_phrase("usdc is absent from my asset list", "sent"))
        result = self.classify("USDC is absent from my asset list.")
        self.assertEqual(result["predicted_category"], "Wallet")

    def test_hardware_wallet_not_detected_is_wallet_issue(self):
        result = self.classify("My Ledger device isn't detected when connected to the desktop app.")
        self.assertEqual(result["predicted_category"], "Wallet")
        self.assertEqual(result["predicted_sentiment"], "Negative")
        self.assertTrue(result["human_review"])

    def test_stale_activity_is_wallet_issue(self):
        result = self.classify("The app's activity hasn't refreshed since this morning.")
        self.assertEqual(result["predicted_category"], "Wallet")
        self.assertEqual(result["predicted_priority"], "P3")

    def test_account_profile_lockout_is_high_priority(self):
        result = self.classify("My profile is locked after too many unsuccessful sign-in attempts.")
        self.assertEqual(result["predicted_category"], "Account")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertTrue(result["human_review"])

    def test_repeated_fourth_support_message_is_escalated(self):
        result = self.classify("This is my fourth message to support, and nobody has resolved the issue.")
        self.assertEqual(result["predicted_category"], "Account")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_escalation"], "Operations")

    def test_swap_liquidity_provider_unavailable_is_wallet_issue(self):
        result = self.classify("The swap quote screen says liquidity provider unavailable every time I try.")
        self.assertEqual(result["predicted_category"], "Wallet")
        self.assertEqual(result["predicted_sentiment"], "Negative")
        self.assertTrue(result["human_review"])

    def test_not_lost_negation_is_not_negative(self):
        result = self.classify("The balance is stale, but I haven't lost any funds.")
        self.assertEqual(result["predicted_sentiment"], "Neutral")

    def test_wallet_sync_issue(self):
        result = self.classify("My wallet is not syncing with the Ethereum node.")
        self.assertEqual(result["predicted_category"], "Wallet")
        self.assertEqual(result["predicted_sentiment"], "Negative")

    def test_failed_transaction_with_gas_context_stays_transaction(self):
        result = self.classify("My ETH transaction failed because the gas fee was too low.")
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P2")
        self.assertEqual(result["predicted_escalation"], "Engineering")
        self.assertTrue(result["human_review"])

    def test_confirmed_transaction_with_network_fee_context_stays_transaction(self):
        result = self.classify(
            "Thank you for explaining how network fees work. The transaction is now confirmed."
        )
        self.assertEqual(result["predicted_category"], "Transaction")
        self.assertEqual(result["predicted_priority"], "P4")
        self.assertEqual(result["predicted_escalation"], "None")

    def test_unknown_approval_without_recognition_is_security(self):
        result = self.classify(
            "A new token permission appeared, and I don't remember approving it."
        )
        self.assertEqual(result["predicted_category"], "Security")
        self.assertEqual(result["predicted_priority"], "P1")
        self.assertTrue(result["human_review"])

    def test_unfamiliar_token_permission_is_negative(self):
        result = self.classify(
            "A new token permission appeared, and I don't remember approving it."
        )
        self.assertEqual(result["predicted_sentiment"], "Negative")

    def test_unusual_seed_word_entry_is_negative(self):
        result = self.classify(
            "I typed my seed words into a page that looked like official wallet support."
        )
        self.assertEqual(result["predicted_category"], "Security")
        self.assertEqual(result["predicted_sentiment"], "Negative")

    def test_loss_statement_is_negative_but_negated_loss_is_neutral(self):
        self.assertEqual(self.classify("I am worried my funds are lost.")["predicted_sentiment"], "Negative")
        self.assertEqual(self.classify("I haven't lost any funds.")["predicted_sentiment"], "Neutral")

    def test_absent_asset_is_wallet_not_transaction(self):
        result = self.classify("USDC is absent from my asset list.")
        self.assertEqual(result["predicted_category"], "Wallet")

    def test_empty_message_is_rejected(self):
        with self.assertRaises(ValueError):
            self.classify("   ")

    def test_dataset_schema_and_unique_ids(self):
        tickets = load_tickets()
        self.assertEqual(len(tickets), 30)
        ids = [ticket["ticket_id"] for ticket in tickets]
        self.assertEqual(len(ids), len(set(ids)))
        required = {
            "ticket_id", "message", "expected_category", "expected_priority",
            "expected_sentiment", "expected_escalation", "human_review", "scenario",
        }
        for ticket in tickets:
            self.assertTrue(required.issubset(ticket))
            self.assertTrue(ticket["message"].strip())
            self.assertIsInstance(ticket["human_review"], bool)

    def test_tuning_dataset_is_separate_and_has_unique_ids(self):
        path = Path(__file__).resolve().parents[1] / "data" / "validation_tickets.json"
        tickets = load_tickets(path)
        self.assertEqual(len(tickets), 20)
        ids = [ticket["ticket_id"] for ticket in tickets]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(ticket_id.startswith("VAL-") for ticket_id in ids))

    def test_evaluation_reports_metrics_and_mismatches(self):
        report = evaluate_tickets(load_tickets())
        self.assertEqual(report["dataset_size"], 30)
        self.assertEqual(report["classifier"], "baseline_rules_v3_1")
        self.assertIn("category", report["field_metrics"])
        self.assertIn("category_confusion_matrix", report)
        self.assertGreaterEqual(report["mismatch_count"], 0)
        self.assertEqual(report["exact_match"]["total_tickets"], report["dataset_size"])


    def test_independent_holdout_dataset_is_separate_and_well_formed(self):
        root = Path(__file__).resolve().parents[1]
        holdout = load_tickets(root / "data" / "holdout_v1.json")
        development = load_tickets()
        tuning = load_tickets(root / "data" / "tuning_tickets.json")

        self.assertEqual(len(holdout), 20)
        holdout_ids = [ticket["ticket_id"] for ticket in holdout]
        self.assertEqual(len(holdout_ids), len(set(holdout_ids)))
        self.assertTrue(all(ticket_id.startswith("HOLD-") for ticket_id in holdout_ids))

        existing_ids = {
            ticket["ticket_id"] for ticket in development + tuning
        }
        self.assertTrue(existing_ids.isdisjoint(holdout_ids))

        required = {
            "ticket_id", "message", "expected_category", "expected_priority",
            "expected_sentiment", "expected_escalation", "human_review", "scenario",
        }
        for ticket in holdout:
            self.assertTrue(required.issubset(ticket))
            self.assertTrue(ticket["message"].strip())
            self.assertIsInstance(ticket["human_review"], bool)


if __name__ == "__main__":
    unittest.main()
