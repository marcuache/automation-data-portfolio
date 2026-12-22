"""
Local simulator/tester for the n8n Lead Intake & CRM Routing webhook.
Usage:
  python test_webhook.py --url http://localhost:5678/webhook-test/lead-intake
"""

import argparse
import json
import urllib.error
import urllib.request


SAMPLE_PAYLOADS = [
    {
        "label": "Valid High-Priority Lead",
        "data": {
            "full_name": "Sarah Jenkins",
            "email": "Sarah.Jenkins@AcmeHealth.com",
            "company": "Acme Health",
            "monthly_budget": 3500,
        },
    },
    {
        "label": "Invalid Lead (Bad Email)",
        "data": {
            "full_name": "Test User",
            "email": "not-an-email",
            "company": "Demo Corp",
            "monthly_budget": 500,
        },
    },
]


def send_payload(url: str, payload: dict) -> tuple[int, str]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Test n8n Lead Intake Webhook")
    parser.add_argument(
        "--url",
        default="http://localhost:5678/webhook-test/lead-intake",
        help="n8n webhook endpoint URL",
    )
    args = parser.parse_args()

    for item in SAMPLE_PAYLOADS:
        print(f"Sending: {item['label']} ...")
        try:
            code, resp = send_payload(args.url, item["data"])
            print(f"  -> HTTP {code}: {resp}")
        except urllib.error.URLError as exc:
            print(f"  -> Connection failed ({exc.reason}). Is n8n running at {args.url}?")


if __name__ == "__main__":
    main()
