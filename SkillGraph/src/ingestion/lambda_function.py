
import json
import hashlib
import time
import boto3
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from botocore.exceptions import ClientError

# SKILLGRAPH - AWS DATA INGESTION PIPELINE

BUCKET = "skillgraph-lsda-2026"
API_URL = "https://www.arbeitnow.com/api/job-board-api?page=1"
MAX_PAGES = 5

MASTER_KEY = "clean/jobs/jobs_master.json"
CANDIDATES_KEY = "clean/jobs/job_candidates_latest.json"

s3 = boto3.client("s3")

KEYWORDS = [
    "data analyst", "data engineer", "data engineering",
    "data scientist", "data science", "data analytics",
    "analytics engineer", "business intelligence",
    "bi analyst", "bi developer",
    "machine learning engineer", "ml engineer",
    "data architect", "data platform"
]


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def run_id():
    return datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )


def save_s3(key, data):
    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=json.dumps(
            data, ensure_ascii=False
        ).encode("utf-8"),
        ContentType="application/json"
    )


def read_s3(key, allow_missing=False):
    try:
        response = s3.get_object(
            Bucket=BUCKET, Key=key
        )
        return json.loads(
            response["Body"].read().decode("utf-8")
        )

    except ClientError as error:
        code = error.response["Error"]["Code"]

        if allow_missing and code in ("NoSuchKey", "404"):
            return {}

        raise


def fetch_live_jobs():
    pages = []
    url = API_URL

    for page_number in range(1, MAX_PAGES + 1):
        if not url:
            break

        request = Request(
            url,
            headers={"User-Agent": "SkillGraph/1.0"}
        )

        with urlopen(request, timeout=20) as response:
            payload = json.load(response)

        jobs = payload.get("data")

        if not isinstance(jobs, list):
            raise ValueError("Invalid API response")

        pages.append(payload)

        print(
            f"Page {page_number}: {len(jobs)} jobs"
        )

        next_url = (payload.get("links") or {}).get("next")

        url = urljoin(API_URL, next_url) if next_url else None

        if url and page_number < MAX_PAGES:
            time.sleep(1)

    if not pages:
        raise ValueError("No pages downloaded")

    return {
        "source": "Arbeitnow",
        "retrieved_at": timestamp(),
        "pages": pages
    }


def job_hash(job):
    fields = {
        key: job.get(key)
        for key in [
            "title", "company_name", "location",
            "description", "url"
        ]
    }

    content = json.dumps(
        fields, sort_keys=True, ensure_ascii=False
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def is_candidate(job):
    title = (job.get("title") or "").lower()

    return any(
        keyword in title for keyword in KEYWORDS
    )


def export_analytical_jobs(master):
    rows = []

    for job_id, record in sorted(master.items()):
        job = record["job"]

        rows.append({
            "job_id": job_id,
            "title": job.get("title") or "",
            "company_name": job.get("company_name") or "",
            "location": job.get("location") or "",
            "description": job.get("description") or "",
            "url": job.get("url") or "",
            "created_at": str(job.get("created_at") or ""),
            "first_seen": record.get("first_seen") or "",
            "last_seen": record.get("last_seen") or "",
            "candidate_flag": is_candidate(job)
        })

    body = "\n".join(
        json.dumps(row, ensure_ascii=False)
        for row in rows
    ) + "\n"

    s3.put_object(
        Bucket=BUCKET,
        Key="clean/jobs/analytics/jobs.jsonl",
        Body=body.encode("utf-8"),
        ContentType="application/x-ndjson"
    )

    print("Analytical job records exported:", len(rows))
    return len(rows)


# A single shared lock prevents two LIVE ingestion invocations from
# reading and overwriting the same S3 master concurrently.
# Replay does not acquire this lock: it cannot modify production datasets.
LIVE_LOCK_KEY = "locks/skillgraph_ingestion_live.lock"


def acquire_live_lock(current_run, context):
    owner = getattr(context, "aws_request_id", current_run)
    payload = {
        "run_id": current_run,
        "owner": owner,
        "created_at": timestamp(),
        "note": "Delete this lock manually only after verifying no live ingestion is running."
    }
    try:
        s3.put_object(
            Bucket=BUCKET, Key=LIVE_LOCK_KEY,
            Body=json.dumps(payload).encode("utf-8"),
            ContentType="application/json",
            IfNoneMatch="*"
        )
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") in (
            "PreconditionFailed", "ConditionalRequestConflict", "412", "409"
        ):
            raise RuntimeError(
                "Another SkillGraph live ingestion has the S3 lock. "
                "This run was blocked before changing any data. "
                "If a prior run timed out, verify it has stopped before removing "
                f"s3://{BUCKET}/{LIVE_LOCK_KEY}."
            ) from error
        raise
    print("LIVE INGESTION LOCK ACQUIRED:", LIVE_LOCK_KEY)


def release_live_lock():
    s3.delete_object(Bucket=BUCKET, Key=LIVE_LOCK_KEY)
    print("LIVE INGESTION LOCK RELEASED:", LIVE_LOCK_KEY)


def lambda_handler(event, context):
    event = event or {}
    current_run = run_id()
    current_time = timestamp()

    mode = event.get("mode", "live")

    print("=== SKILLGRAPH PIPELINE START ===")
    print("Mode:", mode)

    live_lock_acquired = False
    if mode == "live":
        acquire_live_lock(current_run, context)
        live_lock_acquired = True

    try:
        # 1. Load saved data or fetch live jobs
        if mode == "replay":
            raw_key = event.get("raw_key")

            if not raw_key or not raw_key.startswith("raw/jobs/"):
                raise ValueError("Valid raw_key required")

            batch = read_s3(raw_key)

        elif mode == "live":
            batch = fetch_live_jobs()

            raw_key = f"raw/jobs/batch_{current_run}.json"
            save_s3(raw_key, batch)

        else:
            raise ValueError("Unsupported mode")

        # 2. Validate and deduplicate the batch
        records = []
        unique = {}
        invalid = 0

        for page in batch["pages"]:
            jobs = page.get("data", [])

            if not isinstance(jobs, list):
                raise ValueError("Invalid jobs list")

            for job in jobs:
                records.append(job)

                job_id = job.get("slug") or job.get("url")

                if not job_id or not job.get("description"):
                    invalid += 1
                    continue

                unique["arbeitnow:" + str(job_id)] = job

        if not unique:
            raise ValueError("No valid jobs in batch")

        # 3. Load persistent S3 master dataset
        master = read_s3(MASTER_KEY, allow_missing=True)

        new = 0
        updated = 0
        unchanged = 0

        # 4. Detect new, updated and unchanged jobs
        for job_id, job in unique.items():
            fingerprint = job_hash(job)
            existing = master.get(job_id)

            if existing is None:
                new += 1

                master[job_id] = {
                    "job": job,
                    "hash": fingerprint,
                    "first_seen": current_time,
                    "last_seen": current_time
                }

            elif existing["hash"] != fingerprint:
                updated += 1

                existing["job"] = job
                existing["hash"] = fingerprint

                if mode == "live":
                    existing["last_seen"] = current_time

            else:
                unchanged += 1

                if mode == "live":
                    existing["last_seen"] = current_time

        # 5. Only LIVE mode may modify production state.
        # REPLAY is a read-only dry run. Historical batches must never roll back
        # newer job descriptions or timestamps in the persistent master file.
        if mode == "live":
            save_s3(MASTER_KEY, master)
        else:
            print("REPLAY DRY RUN: production master remains unchanged")

        # 6. Generate preliminary data-job candidates
        candidates = [
            record["job"]
            for record in master.values()
            if is_candidate(record["job"])
        ]

        if mode == "live":
            save_s3(CANDIDATES_KEY, candidates)
            export_analytical_jobs(master)
        else:
            print("REPLAY DRY RUN: production candidate/analytics files remain unchanged")

        # 7. Save execution report
        report = {
            "run_id": current_run,
            "timestamp": current_time,
            "mode": mode,
            "persisted_live_outputs": mode == "live",
            "status": "success",
            "raw_key": raw_key,
            "downloaded": len(records),
            "unique_in_batch": len(unique),
            "invalid_records": invalid,
            "new_jobs": new,
            "updated_jobs": updated,
            "unchanged_jobs": unchanged,
            "total_stored_jobs": len(master),
            "preliminary_data_job_candidates": len(candidates)
        }

        save_s3(
            f"runs/run_{current_run}.json",
            report
        )

        print(json.dumps(report, indent=2))
        print("=== SKILLGRAPH PIPELINE COMPLETED ===")

        return {
            "statusCode": 200,
            "body": json.dumps(report)
        }

    finally:
        if live_lock_acquired:
            release_live_lock()
