"""API Lambda: validates the HTTP envelope and invokes the processor Lambda."""
import json
import logging
import os
import uuid

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def _invoke_processor(payload):
    processor_name = os.getenv("PROCESSOR_FUNCTION_NAME")
    if not processor_name:
        # Local mode: invoke the second handler without AWS credentials.
        from transfer_processor import lambda_handler
        return lambda_handler(payload, None)

    import boto3
    client = boto3.client("lambda")
    response = client.invoke(
        FunctionName=processor_name,
        InvocationType="RequestResponse",
        Payload=json.dumps(payload).encode("utf-8"),
    )
    if response.get("FunctionError"):
        raise RuntimeError("Processor Lambda reported an execution error")
    return json.loads(response["Payload"].read().decode("utf-8"))


def lambda_handler(event, context):
    request_id = getattr(context, "aws_request_id", str(uuid.uuid4()))
    try:
        raw_body = event.get("body") or "{}"
        body = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
        if not isinstance(body, dict):
            return _response(400, {
                "error": "Request body must be a JSON object",
                "request_id": request_id,
            })

        required = ("source_account", "target_account", "amount")
        missing = [field for field in required if field not in body]
        if missing:
            return _response(400, {
                "error": "Missing required fields",
                "fields": missing,
                "request_id": request_id,
            })

        payload = {
            "transfer_id": str(uuid.uuid4()),
            "source_account": body["source_account"],
            "target_account": body["target_account"],
            "amount": body["amount"],
            "currency": body.get("currency", "CLP"),
        }
        result = _invoke_processor(payload)
        status_code = 201 if result.get("status") == "ACCEPTED" else 422
        logger.info(json.dumps({
            "event": "api_request_completed",
            "request_id": request_id,
            "transfer_id": payload["transfer_id"],
            "processor_status": result.get("status"),
        }))
        return _response(status_code, {**result, "request_id": request_id})
    except json.JSONDecodeError:
        return _response(400, {
            "error": "Body must contain valid JSON",
            "request_id": request_id,
        })
    except Exception:
        logger.exception("Processor invocation failed: %s", request_id)
        return _response(502, {
            "error": "Transfer processor is temporarily unavailable",
            "request_id": request_id,
        })
