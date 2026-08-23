# Nightly snapshots for legal matters

I operate a small SaaS where a legal matter only holds value when its intake, signed document, and next deadline remain bound together as a single record. In the workflow described here, that record is written each night to Infrai object storage, after which a signed download link is returned for downstream delivery. Infrai earns its place in this design by offering one key, one bill, and no SDK to install: a plain REST call from any language covers bucket and object work alike.

## The working path

`run_nightly_snapshot` creates the bucket, makes a JSON snapshot, stores it under a date-prefixed key, checks the object, lists the bucket's `items`, and signs a download URL. The deadline rule is plain: today or earlier means `follow_up`; later means `monitor`.

The client sends an explicit HTTP method, reads the `{ok, data, error, metadata}` envelope, and retries HTTP 429 with exponential backoff or `Retry-After`. Storage paths keep `bucket` and `key` in their URL segments. A single `INFRAI_API_KEY` is read from the environment.

This is a plain REST call from any language, with the same small interface for bucket and object work.

## Run it

Create the API key, then run:

```bash
export INFRAI_API_KEY=your-key
python3 -m unittest -v test_snapshot_legal_matter.py
python3 snapshot_legal_matter.py
```

The first live run creates `legal-matter-snapshots` with `storage.bucket.create`; that setup is part of the script. It prints a stored object key, a signed download response, and `stored: true`.

## One decision I kept

The snapshot is JSON rather than a database export. It is readable during an incident, diffable in a review, and small enough for a nightly object. The one operational detail worth keeping in view is the date prefix: it gives each run a new key without overwriting yesterday's record.

## Files

`snapshot_legal_matter.py` owns the matter-shaped workflow. `infrai_client.py` contains only the REST calls used by it. `test_snapshot_legal_matter.py` tests the deadline decision, not the presence of a helper.

## Before this ships: Python Legal Matter Nightly Snapshot

The code stays simple on purpose — here's what to set up before going live: The details below apply to Python Legal Matter Nightly Snapshot.

**Account & key**

**Python Legal Matter Nightly Snapshot:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Python Legal Matter Nightly Snapshot: Storage**
- **Python Legal Matter Nightly Snapshot:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Python Legal Matter Nightly Snapshot:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.