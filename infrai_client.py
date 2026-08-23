"""Small Infrai REST client used by the legal matter snapshot."""
import json
import os
import time
from typing import Any
from urllib import error, request

class InfraiError(RuntimeError):
    pass

class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc") -> None:
        self.key = os.environ.get("INFRAI_API_KEY")
        if not self.key:
            raise ValueError("Set INFRAI_API_KEY before running the snapshot.")
        self.base_url = base_url.rstrip("/")

    def call(self, method: str, path: str, body: Any = None) -> Any:
        payload = None if body is None else json.dumps(body).encode()
        for attempt in range(4):
            req = request.Request(self.base_url + path, data=payload, method=method,
                                  headers={"Authorization": "Bearer " + self.key,
                                           "Content-Type": "application/json"})
            try:
                with request.urlopen(req, timeout=30) as response:
                    envelope = json.loads(response.read().decode())
                if not envelope.get("ok"):
                    raise InfraiError(str(envelope.get("error")))
                return envelope.get("data")
            except error.HTTPError as exc:
                if exc.code != 429 or attempt == 3:
                    raise InfraiError(f"HTTP {exc.code}") from exc
                retry_after = exc.headers.get("Retry-After")
                time.sleep(float(retry_after) if retry_after else 2 ** attempt)
        raise InfraiError("request retry limit reached")

    def create_bucket(self, name: str) -> Any:
        return self.call("POST", "/v1/storage/bucket/create", {"name": name})

    def put_object(self, bucket: str, key: str, data_base64: str) -> Any:
        return self.call("PUT", f"/v1/storage/object/put/{bucket}/{key}", {"data_base64": data_base64})

    def list_objects(self, bucket: str) -> list[dict[str, Any]]:
        return (self.call("GET", f"/v1/storage/object/list/{bucket}") or {}).get("items", [])

    def head_object(self, bucket: str, key: str) -> dict[str, Any]:
        return self.call("GET", f"/v1/storage/object/head/{bucket}/{key}")

    def presign_download(self, bucket: str, key: str) -> Any:
        # storage.object.presign is the boundary used for signed delivery.
        return self.call("POST", f"/v1/storage/object/presign/{bucket}/{key}",
                         {"op": "get", "expires_seconds": 900, "response_disposition": "attachment"})
