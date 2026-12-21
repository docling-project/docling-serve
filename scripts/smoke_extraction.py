"""Submit one extraction task to a running server and print its result.

Usage:
    python scripts/smoke_extraction.py http://localhost:5001 \
        https://example.com/invoice.pdf schema.json [--api-key KEY]
"""

import argparse
import json
import time
from pathlib import Path

import httpx


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("server")
    parser.add_argument("source_url")
    parser.add_argument("schema", type=Path)
    parser.add_argument("--api-key")
    parser.add_argument("--timeout", type=float, default=600.0)
    args = parser.parse_args()

    headers = {"X-Api-Key": args.api_key} if args.api_key else {}
    body = {
        "extraction_spec": {"json_schema": json.loads(args.schema.read_text())},
        "sources": [{"kind": "http", "url": args.source_url}],
    }
    with httpx.Client(base_url=args.server, headers=headers, timeout=60) as client:
        response = client.post("/v1/extract/source/async", json=body)
        response.raise_for_status()
        task_id = response.json()["task_id"]
        deadline = time.monotonic() + args.timeout
        while True:
            status = client.get(f"/v1/status/poll/{task_id}").json()
            if status["task_status"] in ("success", "partial_success", "failure"):
                break
            if time.monotonic() > deadline:
                raise SystemExit(f"Task {task_id} did not finish: {status}")
            time.sleep(2)
        result = client.get(f"/v1/result/{task_id}")
        print(json.dumps(result.json(), indent=2))


if __name__ == "__main__":
    main()
