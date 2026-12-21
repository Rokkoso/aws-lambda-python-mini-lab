import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from transfer_processor import lambda_handler


class TransferProcessorTests(unittest.TestCase):
    def test_valid_transfer(self):
        result = lambda_handler({
            "transfer_id": "t-1",
            "source_account": "CL123456",
            "target_account": "CL987654",
            "amount": "100.50",
        }, None)
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertEqual(result["amount"], "100.50")

    def test_reject_same_account(self):
        result = lambda_handler({
            "source_account": "CL123456",
            "target_account": "CL123456",
            "amount": "100",
        }, None)
        self.assertEqual(result["status"], "REJECTED")

    def test_reject_negative_amount(self):
        result = lambda_handler({
            "source_account": "CL123456",
            "target_account": "CL987654",
            "amount": "-1",
        }, None)
        self.assertEqual(result["status"], "REJECTED")


if __name__ == "__main__":
    unittest.main()
