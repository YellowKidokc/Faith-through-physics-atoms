from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib import request

from validate_record import validate

HERE = Path(__file__).resolve().parents[1]

def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def build_request(source: Path, model: str):
    source_bytes = source.read_bytes()
    prompt = (HERE / "prompts" / "ONE_COMBINED_DRAFT_CALL.md").read_text(encoding="utf-8")
    schema = json.loads((HERE / "schemas" / "unified_record.schema.json").read_text(encoding="utf-8"))
    registry = json.loads((HERE / "registry" / "category_registry.json").read_text(encoding="utf-8"))
    user_packet = {
        "source": {"path": str(source), "sha256": sha_bytes(source_bytes), "text": source_bytes.decode("utf-8-sig", errors="replace")},
        "category_registry": registry,
        "output_schema": schema,
    }
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps(user_packet, ensure_ascii=False)},
        ],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }

def main():
    parser = argparse.ArgumentParser(description="Prepare or send one combined C-P-E-L-F-H draft call")
    parser.add_argument("source", type=Path)
    parser.add_argument("--model", default=os.getenv("CPELFH_MODEL", ""))
    parser.add_argument("--endpoint", default=os.getenv("CPELFH_API_ENDPOINT", ""))
    parser.add_argument("--api-key-env", default="CPELFH_API_KEY")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("PREPARED_REQUEST.json"))
    args = parser.parse_args()
    if not args.model:
        raise SystemExit("Set --model or CPELFH_MODEL; no model is guessed.")
    body = build_request(args.source, args.model)
    args.output.write_text(json.dumps(body, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.dry_run:
        print(json.dumps({"status": "DRY_RUN", "request": str(args.output), "request_sha256": sha_bytes(args.output.read_bytes()), "provider_calls": 0}, indent=2))
        return
    if not args.endpoint:
        raise SystemExit("Set --endpoint or CPELFH_API_ENDPOINT.")
    key = os.getenv(args.api_key_env)
    if not key:
        raise SystemExit(f"Missing API key environment variable: {args.api_key_env}")
    req = request.Request(args.endpoint, data=json.dumps(body).encode("utf-8"), headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
    with request.urlopen(req, timeout=180) as response:
        result = response.read()
    raw_path = args.output.with_name(args.output.stem + ".raw-response.json")
    raw_path.write_bytes(result)
    try:
        envelope = json.loads(result.decode("utf-8"))
        content = envelope["choices"][0]["message"]["content"]
        candidate = json.loads(content)
        validation = validate(candidate)
    except Exception as exc:
        failure_path = args.output.with_name(args.output.stem + ".validation-failure.json")
        failure = {
            "status": "REJECTED",
            "reason": str(exc),
            "raw_response": str(raw_path),
            "raw_response_sha256": sha_bytes(result),
            "validated_at": datetime.now(timezone.utc).isoformat(),
        }
        failure_path.write_text(json.dumps(failure, indent=2), encoding="utf-8")
        raise SystemExit(f"Response rejected; see {failure_path}: {exc}")
    candidate_path = args.output.with_name(args.output.stem + ".validated-record.json")
    candidate_path.write_text(json.dumps(candidate, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    receipt_path = args.output.with_name(args.output.stem + ".validation-receipt.json")
    receipt = {
        "status": "VALIDATED_CANDIDATE_NOT_CANON",
        "request": str(args.output),
        "request_sha256": sha_bytes(args.output.read_bytes()),
        "raw_response": str(raw_path),
        "raw_response_sha256": sha_bytes(result),
        "validated_record": str(candidate_path),
        "validated_record_sha256": sha_bytes(candidate_path.read_bytes()),
        "validation": validation,
        "validated_at": datetime.now(timezone.utc).isoformat(),
    }
    receipt_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt, indent=2))

if __name__ == "__main__":
    main()

