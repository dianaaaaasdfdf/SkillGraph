import os, json, time, re, hashlib
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from collections import Counter
import engine
from decision import optimize
BUCKET = "skillgraph-lsda-2026"
DB = "skillgraph_db"
ROOT = "skillgraph_pilot_v4/"
COURSE = (
    "clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl"
)
ESCO = "clean/esco/reference/SkillGraph_esco_reference.jsonl"
def utc():
    return datetime.now(timezone.utc).isoformat()
def clean(rows): #cleans arbeitnow jobs ads
    jobs = {}
    rejected = duplicates = 0
    for r in rows:
        if (
            not isinstance(r, dict)
            or not all(
                isinstance(r.get(k), str) and r[k].strip()
                for k in ("title", "description", "slug")
            )
            or not engine.clean_html(r["description"])
        ):
            rejected += 1
            continue
        key = "arbeitnow:" + r["slug"].strip() #source specific identifier
        if key in jobs:
            duplicates += 1
            continue
        jobs[key] = dict(
            r,
            job_id=key,
            candidate_flag=any(k in r["title"].casefold() for k in engine.KEYWORDS),
        )
    return list(jobs.values()), dict(
        input_rows=len(rows), unique=len(jobs), rejected=rejected, duplicates=duplicates
    )
def collect(): #arbeittnow api calls
    pages = []
    for p in range(1, 6):
        url = "https://www.arbeitnow.com/api/job-board-api?page=" + str(p)
        with urlopen(
            Request(
                url, headers={"User-Agent": "SkillGraph university research pilot"}
            ),
            timeout=15,
        ) as response:
            data = json.load(response)
        if not isinstance(data.get("data"), list) or not data["data"]:
            raise ValueError("Missing or empty job page")
        pages.append(data)
        if not data.get("links", {}).get("next") or p == 5:
            break
        time.sleep(1)
    return pages # results 1500-54-323
#one item-skill relationship within one batch and record type is grain
DDL = """CREATE EXTERNAL TABLE IF NOT EXISTS skillgraph_db.sg_pilot_v4
(kind string, item_id string, skill string)
PARTITIONED BY (batch string)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://skillgraph-lsda-2026/skillgraph_pilot_v4/facts/'
TBLPROPERTIES ('projection.enabled'='true','projection.batch.type'='injected',
'storage.location.template'='s3://skillgraph-lsda-2026/skillgraph_pilot_v4/facts/${batch}/')"""
SQL = """WITH j AS (SELECT item_id,skill FROM sg_pilot_v4 WHERE batch='{batch}' AND kind='job'),
c AS (SELECT DISTINCT skill FROM sg_pilot_v4 WHERE batch='{batch}' AND kind='course')
SELECT j.item_id,j.skill FROM j LEFT JOIN c ON j.skill=c.skill WHERE c.skill IS NULL"""
def query(ath, sql):
    q = ath.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={"Database": DB},
        ResultConfiguration={
            "OutputLocation": "s3://" + BUCKET + "/" + ROOT + "queries/"
        },
    )["QueryExecutionId"]
    for _ in range(60):
        time.sleep(1)
        info = ath.get_query_execution(QueryExecutionId=q)["QueryExecution"]
        state = info["Status"]["State"]
        if state == "SUCCEEDED":
            return q, info["Statistics"].get("DataScannedInBytes", 0)
        if state in ("FAILED", "CANCELLED"):
            raise RuntimeError("Athena " + state + " " + q)
    ath.stop_query_execution(QueryExecutionId=q)
    raise TimeoutError(q)

def handler(event, context):
    import boto3
    s3 = boto3.client("s3")
    ath = boto3.client("athena")
    batch = context.aws_request_id #uses the unique Lambda request ID as my batch ID
    assert re.fullmatch("[a-z0-9-]+", batch)
    path = ROOT + "runs/" + batch + "/" #separate storage prefix for each run
    def put(key, obj):
        body = (
            obj
            if isinstance(obj, bytes)
            else json.dumps(obj, ensure_ascii=False).encode()
        )
        s3.put_object(
            Bucket=BUCKET,
            Key=key,
            Body=body,
            IfNoneMatch="*",
            ContentType=(
                "text/html; charset=utf-8"
                if key.endswith(".html")
                else (
                    "application/json"
                    if key.endswith(".json")
                    else "application/octet-stream"
                )
            ),
        )
    meta = dict(
        batch=batch,
        start=utc(),
        trigger=event.get("trigger", "manual"),
        scheduled_time=event.get("scheduled_time"),
        delivery=event.get("delivery"),
    )
    put(path + "start.json", meta)
    try:
        if event.get("test_failure"):
            raise ValueError("Controlled failure")
        pages = collect()
        put(path + "raw.json", pages)
        jobs, counts = clean([x for page in pages for x in page["data"]])
        meta.update(counts, pages=len(pages))
        if not jobs or counts["rejected"] / counts["input_rows"] > 0.05:
            raise ValueError("Quality threshold")
        def ref(key, name):
            body = s3.get_object(Bucket=BUCKET, Key=key)["Body"].read()
            meta[name + "_sha256"] = hashlib.sha256(body).hexdigest()
            put(path + name + ".jsonl", body)
            return [
                json.loads(x)
                for x in body.decode("utf-8-sig").splitlines()
                if x.strip()
            ]
        evidence = ref(COURSE, "syllabus")
        esco = ref(ESCO, "esco")
        if len(evidence) < 71 or len(esco) < 13939:
            raise ValueError("Check reference shrinkage")
        from sources import enrich
        possible = enrich(s3, BUCKET, ROOT, put, path, evidence, meta)
        j, c, quality = engine.extract(jobs, evidence, esco ) #skill extraction and data integration
        if not j or not c:
            raise ValueError("No matches")
        put(path + "quality.json", quality)
        put(path + "job_matches.json", j)
        put(path + "course_matches.json", c)
        from eurojobs import fetch_pages, prepare, analyse
        #reconcilation check again sql and python
        extra_pages, extra_errors = fetch_pages()
        put(path + "eurojobs_raw.json", extra_pages)
        extra_jobs, extra_links, extra_counts = prepare(extra_pages, esco)
        put(path + "eurojobs_normalized.json", extra_jobs)
        put(path + "eurojobs_skill_links.json", extra_links)
        facts = [
            dict(kind=k, item_id=x[idcol], skill=x["skill_name"])
            for k, rows, idcol in [("job", j, "job_id"), ("course", c, "course_id")]
            for x in rows
        ]
        facts.extend(
            dict(kind="secondary_job", item_id=x["job_id"], skill=x["skill_name"])
            for x in extra_links
        )
        put(
            ROOT + "facts/" + batch + "/rows.jsonl",
            ("\n".join(map(json.dumps, facts)) + "\n").encode(),
        )
        query(ath, DDL)
        q, scanned = query(ath, SQL.format(batch=batch))
        rows = [
            tuple(d["VarCharValue"] for d in row["Data"])
            for page in ath.get_paginator("get_query_results").paginate(
                QueryExecutionId=q
            )
            for row in page["ResultSet"]["Rows"]
        ][1:]
        documented = {x["skill_name"] for x in c}
        expected = {
            (x["job_id"], x["skill_name"])
            for x in j
            if x["skill_name"] not in documented
        }
        if set(rows) != expected or len(rows) != len(expected):
            raise ValueError("Athena mismatch")
        meta["if_all_document_mentions_confirmed"] = optimize(
            [(job, s) for job, s in rows if s not in possible]
        )
        meta.update(
            query=q,
            scanned_bytes=scanned,
            candidates=quality["candidate_jobs"],
            detected=quality["jobs_with_skills"],
            links=len(j),
            review_links=len(rows),
            review_counts=Counter(s for _, s in rows),
            scenarios=optimize(rows),
            finished=utc(),
        )
        from analytics import stats, change

        secondary_expected = {
            (x["job_id"], x["skill_name"])
            for x in extra_links
            if x["skill_name"] not in documented
        }
        secondary_verified = False
        secondary_scan = 0
        secondary_q = None
        if extra_pages:
            try:
                secondary_q, secondary_scan = query(
                    ath,
                    SQL.format(batch=batch).replace(
                        "kind='job'", "kind='secondary_job'"
                    ),
                )
                secondary_rows = [
                    tuple(d["VarCharValue"] for d in row["Data"])
                    for page in ath.get_paginator("get_query_results").paginate(
                        QueryExecutionId=secondary_q
                    )
                    for row in page["ResultSet"]["Rows"]
                ][1:]
                if set(secondary_rows) != secondary_expected or len(
                    secondary_rows
                ) != len(secondary_expected):
                    raise ValueError("Secondary Athena reconciliation mismatch")
                secondary_verified = True
            except Exception as exc:
                extra_errors.append(
                    dict(search="Athena reconciliation", error=type(exc).__name__)
                )
        meta["method"] = "fresh_api_sample_v4"
        metrics = stats(jobs, j, c, meta["scenarios"])
        meta["analytics"] = metrics
        if secondary_verified or not extra_pages:
            meta["eurojobs"] = analyse(
                jobs,
                metrics,
                extra_jobs,
                extra_links,
                c,
                extra_counts,
                extra_pages,
                extra_errors,
                secondary_expected,
            )
        else:
            meta["eurojobs"] = dict(
                status="analysis_failed",
                source="EuroJobs.ai",
                errors=extra_errors,
                quality=extra_counts,
            )
        meta["eurojobs"]["athena_verified"] = secondary_verified
        meta["eurojobs"]["query"] = secondary_q
        meta["eurojobs"]["scanned_bytes"] = secondary_scan
        meta["eurojobs_status"] = meta["eurojobs"]["status"]
        meta["eurojobs_candidates"] = extra_counts["candidates"]
        meta["eurojobs_early_career"] = meta["eurojobs"].get(
            "explicit_early_career_count"
        )
        meta["total_analytics_bytes"] = scanned + secondary_scan
        detected_pairs = {
            (x["job_id"], x["skill_name"]) for x in j if x["skill_name"] in possible
        }
        meta["automatic_document_mention_analysis"] = {
            "matched_advert_skill_pairs": len(detected_pairs),
            "ads_with_document_mention": len({job for job, skill in detected_pairs}),
            "detected_skill_names": sorted(possible),
            "interpretation": "Mentions in readable course materials, including introductions and prerequisites; not verified learning outcomes",
        }

        prior = []
        for pg in s3.get_paginator("list_objects_v2").paginate(
            Bucket=BUCKET, Prefix=ROOT + "runs/"
        ):
            for obj in pg.get("Contents", []):
                if (
                    obj["Key"].endswith("/success.json")
                    and obj["Key"] != path + "success.json"
                ):
                    prior.append(obj)
        if prior:
            newest = max(prior, key=lambda x: x["LastModified"])
            old = json.load(s3.get_object(Bucket=BUCKET, Key=newest["Key"])["Body"])
            if (
                old.get("method") == meta["method"]
                and old.get("pages") == meta["pages"]
                and old.get("start", "") < meta["start"]
            ):
                meta["snapshot_change"] = dict(
                    previous_batch=old["batch"],
                    previous_started=old["start"],
                    changes=change(old["analytics"], metrics),
                )
        from segments import segment_analysis
        from reporting import dashboard

        meta["release"] = "v4-multisource-dashboard"
        meta["segments"] = segment_analysis(jobs, j, c)
        meta["finished"] = utc()
        meta["dashboard_key"] = path + "dashboard.html"
        put(meta["dashboard_key"], dashboard(meta))
        put(path + "success.json", meta)
        return dict(
            batch=batch, report=path + "success.json", candidates=meta["candidates"]
        )
    except Exception as e:
        put(path + "failure.json", dict(meta, finished=utc(), error=type(e).__name__))
        raise
