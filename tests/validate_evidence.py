"""Offline cross-checks of the actual exported aggregates, not new API calls."""

import csv, hashlib, json
from pathlib import Path
from datetime import datetime

base = Path(__file__).resolve().parents[1]
r = json.loads((base / "results/final_report.json").read_text())
e = json.loads((base / "results/run_history.json").read_text())
assert len(e["runs"]) == len(e["executions"]) == 5
assert sum(x["outcome"] == "SUCCEEDED" for x in e["runs"]) == 4
assert (
    sum(
        x["outcome"] == "SUCCEEDED" and x["scheduled_time"] is not None
        for x in e["runs"]
    )
    == 3
)
assert sum(x["outcome"] == "FAILED" for x in e["runs"]) == 1
assert r["input_rows"] == r["unique"] + r["duplicates"] + r["rejected"]
assert r["links"] == sum(x["ads"] for x in r["analytics"]["skill_demand"])
s = r["eurojobs"]
q = s["quality"]
a = s["analytics"]
assert s["athena_verified"] and s["status"] == "complete"
assert q["input_rows"] == q["unique_records"] + q["duplicates"] + q["rejected"]
assert q["canonical_skill_links"] == sum(x["ads"] for x in a["skill_demand"])
assert (
    q["records_with_mapped_tags"] <= q["records_with_provider_tags"] <= q["candidates"]
)
assert (
    sum(s["seniority_counts"].values())
    == sum(s["country_counts"].values())
    == a["candidate_ads"]
)
assert r["total_analytics_bytes"] == r["scanned_bytes"] + s["scanned_bytes"]
for stats in [r["analytics"], a, s["early_career"], s["eu_subset"]] + [
    x["data"] for x in r["segments"]["cohorts"]
]:
    assert (
        sum(x["ads"] for x in stats["skill_demand"] if x["technology"])
        == stats["technology_links"]
    )
    assert (
        sum(
            x["ads"]
            for x in stats["skill_demand"]
            if x["technology"] and x["documented"]
        )
        == stats["documented_technology_links"]
    )
    assert (
        round(100 * stats["documented_technology_links"] / stats["technology_links"], 2)
        == stats["documented_technology_pct"]
    )
    for x in stats["skill_demand"]:
        assert 0 <= x["ads"] <= stats["candidate_ads"]
        assert round(100 * x["ads"] / stats["candidate_ads"], 2) == x["demand_pct"]
    for x in stats["workshop_scenarios"]:
        if x["best"]:
            b = x["best"]
            assert b["hours"] <= x["budget"] and b["count"] in (1, 2)
            assert b["jobs"] <= stats["candidate_ads"]
            assert round(100 * b["jobs"] / stats["candidate_ads"], 2) == b["reach_pct"]
for fn, expected in [
    ("SkillGraph_course_skill_evidence_v2_verified.jsonl", r["syllabus_sha256"]),
    ("SkillGraph_esco_reference.jsonl", r["esco_sha256"]),
]:
    assert (
        hashlib.sha256((base / "reference" / fn).read_bytes()).hexdigest() == expected
    )
assert (
    hashlib.sha256((base / "results/dashboard.html").read_bytes()).hexdigest()
    == json.loads((base / "results/source_exports_provenance.json").read_text())[
        "original_sha256"
    ]["SkillGraph_Dashboard.html"]
)
print(
    "Actual export consistency, execution counts, metric formulas, scenario constraints and input/output hashes: PASS"
)
