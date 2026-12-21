"""Business Lambda: validates and simulates a bank transfer."""
import json
import logging
import re
from decimal import Decimal, InvalidOperation

logger = logging.getLogger()
logger.setLevel(logging.INFO)
ACCOUNT_RE = re.compile(r"^[A-Z0-9]{6,20}$")


def lambda_handler(event, context):
    request_id = getattr(context, "aws_request_id", "local-request")
    try:
        source = str(event.get("source_account", "")).strip().upper()
        target = str(event.get("target_account", "")).strip().upper()
        try:
            amount = Decimal(str(event.get("amount", "")))
        except (InvalidOperation, TypeError):
            raise ValueError("amount must be a valid number")

        if not ACCOUNT_RE.fullmatch(source):
            raise ValueError("source_account must contain 6-20 alphanumeric characters")
        if not ACCOUNT_RE.fullmatch(target):
            raise ValueError("target_account must contain 6-20 alphanumeric characters")
        if source == target:
            raise ValueError("source_account and target_account must be different")
        if not amount.is_finite() or amount <= 0 or amount > Decimal("10000000"):
            raise ValueError("amount must be greater than 0 and no more than 10000000")
        if amount.as_tuple().exponent < -2:
            raise ValueError("amount supports at most 2 decimal places")

        result = {
            "status": "ACCEPTED",
            "transfer_id": str(event.get("transfer_id", "unknown")),
            "amount": format(amount.quantize(Decimal("0.01")), ".2f"),
            "currency": str(event.get("currency", "CLP")).upper(),
            "message": "Transfer validated; no money has been moved.",
        }
        logger.info(json.dumps({
            "event": "transfer_processed",
            "request_id": request_id,
            "transfer_id": result["transfer_id"],
            "status": result["status"],
        }))
        return result
    except ValueError as exc:
        logger.warning(json.dumps({
            "event": "transfer_rejected",
            "request_id": request_id,
            "reason": str(exc),
        }))
        return {"status": "REJECTED", "error": str(exc)}
    except Exception:
        logger.exception("Unexpected transfer processor error: %s", request_id)
        raise
