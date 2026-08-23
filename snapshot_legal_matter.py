"""Nightly legal-tech snapshot with a visible deadline decision."""
import base64
import json
import uuid
from datetime import date, timedelta
from typing import Any
from infrai_client import InfraiClient

def follow_up_status(due_on: date, today: date) -> str:
    return "follow_up" if due_on <= today else "monitor"

def snapshot_document(matter: dict[str, Any], signed_document: str, today: date) -> dict[str, Any]:
    return {"matter_id": matter["matter_id"], "client": matter["client"], "intake": matter["intake"],
            "signed_document": signed_document, "deadline": matter["deadline"].isoformat(),
            "deadline_status": follow_up_status(matter["deadline"], today)}

def run_nightly_snapshot(client: InfraiClient, matter: dict[str, Any], signed_document: str, today: date) -> dict[str, Any]:
    bucket = f"legal-matter-snapshots-{uuid.uuid4().hex[:16]}"
    client.create_bucket(bucket)
    result = snapshot_document(matter, signed_document, today)
    key = f"{today.isoformat()}/{matter['matter_id']}.json"
    encoded = base64.b64encode(json.dumps(result, sort_keys=True).encode()).decode("ascii")
    client.put_object(bucket, key, encoded)
    result["object_key"] = key
    result["bucket"] = bucket
    result["signed_download"] = client.presign_download(bucket, key)
    result["stored_objects"] = client.list_objects(bucket)
    result["stored"] = bool(client.head_object(bucket, key).get("found"))
    return result

def example_matter() -> dict[str, Any]:
    return {"matter_id": "matter-1042", "client": "Northwind Foods", "intake": "Lease renewal review",
            "deadline": date.today() + timedelta(days=2)}

if __name__ == "__main__":
    print(json.dumps(run_nightly_snapshot(InfraiClient(), example_matter(), "signed/lease-renewal.pdf", date.today()), default=str, indent=2))
