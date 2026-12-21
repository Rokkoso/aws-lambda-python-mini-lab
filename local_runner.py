"""Run the API Lambda locally without AWS credentials."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from transfer_api import lambda_handler


if __name__ == "__main__":
    event = {
        "body": json.dumps({
            "source_account": "CL123456",
            "target_account": "CL987654",
            "amount": "12500.50",
            "currency": "CLP",
        })
    }
    response = lambda_handler(event, None)
    print(f"HTTP {response['statusCode']}")
    print(json.dumps(json.loads(response["body"]), indent=2, ensure_ascii=False))
