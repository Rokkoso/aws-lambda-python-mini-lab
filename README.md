# AWS Lambda + Python | Mini LAB

Two Python Lambdas demonstrating API Gateway integration, Lambda-to-Lambda invocation,
business validation, structured logs, error handling and unit tests.

> Interview/demo only. This simulates transfer validation; it does not access balances or move money.

## Architecture

API Gateway -> transfer-api (Lambda 01) -> transfer-processor (Lambda 02)

The API function validates the HTTP request and synchronously invokes the processor.
Locally, it calls the processor handler directly, so no AWS account or credentials are required.
In AWS, it uses boto3 and the PROCESSOR_FUNCTION_NAME environment variable.

## Run on macOS

Python 3.11 or 3.12 recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 local_runner.py
```

Expected: HTTP 201 and JSON with status ACCEPTED.

## Unit tests

```bash
python3 -m unittest discover -s tests -v
```

## Negative test

Change amount in local_runner.py to -10 and rerun. Expected HTTP 422 / REJECTED.

## Deploy manually with AWS SAM

Prerequisites: AWS CLI configured, AWS SAM CLI installed, and an authorized AWS account.

```bash
sam validate --lint
sam build
sam deploy --guided
```

Call the API URL returned by the stack:

```bash
curl -X POST "YOUR_API_URL" \
  -H "Content-Type: application/json" \
  -d '{"source_account":"CL123456","target_account":"CL987654","amount":"12500.50","currency":"CLP"}'
```

Delete the stack after the exercise to avoid ongoing charges:

```bash
sam delete
```

## GitHub Actions

Workflow: .github/workflows/lambda-ci-cd.yml

- Push to main and pull requests: Ruff, unit tests on Python 3.11/3.12, SAM validation and build.
- Manual workflow_dispatch: optional deployment to AWS and HTTP smoke test.
- AWS authentication uses GitHub OIDC; no long-lived AWS keys are stored in GitHub.
- The default pipeline does not deploy or incur AWS runtime costs.

For optional deployment, configure repository variable AWS_REGION and secret AWS_ROLE_TO_ASSUME.
The IAM role trust policy must restrict the GitHub OIDC subject to this repository and main branch,
and grant only the deployment permissions required by SAM/CloudFormation.

## Engineering decisions

- Separation of concerns: HTTP/API handling is separate from business rules.
- Synchronous invocation: selected because the API needs an immediate decision.
- Least privilege: API Lambda can invoke only the processor Lambda.
- Configuration: target function name is injected through an environment variable.
- Observability: structured logs include request and transfer identifiers without account numbers.
- Error handling: invalid input returns 4xx; downstream invocation failure returns 502.
- Testing: business rules run locally without AWS.

## Production hardening

1. Durable idempotency (for example DynamoDB conditional writes).
2. API authentication/authorization and encryption.
3. Secrets Manager or Parameter Store for sensitive configuration.
4. CloudWatch metrics/alarms and X-Ray tracing.
5. Bounded retries, timeouts, throttling and DLQ where appropriate.
6. Contract, integration, load and security testing with controlled CI/CD promotion.
7. Real payments require ledger, balance, audit, reconciliation and compliance controls.

## Interview summary

"I separated the HTTP adapter from the business capability. The API Lambda validates the contract
and orchestrates the processor. Synchronous invocation fits an immediate response requirement.
I restricted IAM permissions to the target function, externalized configuration, added structured
logs and tested business rules locally. For long-running or decoupled work, I would evaluate
SQS or EventBridge, with idempotency, retries and a DLQ."
