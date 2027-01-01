from collections import Counter, defaultdict
from itertools import combinations
from datetime import datetime, timezone
#dictinoary of eligible ads
def stats(jobs, job_links, course_links, scenarios):
    eligible = {x["job_id"]: x for x in jobs if x["candidate_flag"]}
    pairs = {(x["job_id"], x["skill_name"]) for x in job_links}#set of unique ads-skill pairs
    documented = {x["skill_name"] for x in course_links} #skills included in syllabus
    tech = set(
        (
            "Python SQL|Apache Spark|Databricks|AWS|Azure|dbt|Airflow|Docker|Power BI|Tableau|Git|Snowflake|BigQuery|Google Cloud|Kubernetes|PyTorch|TensorFlow|Terraform|Kafka|Hadoop|PostgreSQL|Scala|Looker|R Programming"
        )
        .replace("Python SQL", "Python|SQL")
        .split("|")
    )
    counts = Counter(s for _, s in pairs) #distinct ads-skill pair for each skill
    n = len(eligible) #all eligible ads
    pct = lambda num, den: round(100 * num / den, 2) if den else None
    rank = [
        dict(
            skill=s,
            ads=a,
            demand_pct=pct(a, n),
            technology=s in tech,
            documented=s in documented,
            evidence_courses=len(
                {x["course_id"] for x in course_links if x["skill_name"] == s}
            ),
        )
        for s, a in sorted(counts.items(), key=lambda p: (-p[1], p[0]))
    ]
    all_tech = sum(counts[s] for s in tech) #tecnhology related ads-skill
    covered = sum(counts[s] for s in tech & documented) #both in docs and in tecnhology catalogue
    job_skills = defaultdict(set) #skill by job id
    for job, s in pairs:
        job_skills[job].add(s)
    co = Counter(
        pair
        for skills in job_skills.values()
        for pair in combinations(sorted(skills & tech), 2) #pairs of technology
    )
    cooccurrence = [
        dict(a=a, b=b, both=cnt, jaccard_pct=pct(cnt, counts[a] + counts[b] - cnt)) #jaccard similiarity:
        for (a, b), cnt in sorted(co.items(), key=lambda x: (-x[1], x[0]))
    ]
    loc = Counter(
        (str(x.get("location") or "Unknown").strip() or "Unknown")
        for x in eligible.values()
    )
    scenarios = [
        dict(
            x,
            best=(
                dict(
                    x["best"],
                    reach_pct=pct(x["best"]["jobs"], n),
                    ads_per_hour=round(x["best"]["jobs"] / x["best"]["hours"], 2),
                )
                if x["best"]
                else None
            ),
        )
        for x in scenarios
    ]
    return dict(
        candidate_ads=n,
        detection_pct=pct(len(job_skills), n),
        technology_links=all_tech,
        documented_technology_links=covered,
        documented_technology_pct=pct(covered, all_tech),
        technology_review_pct=pct(all_tech - covered, all_tech),
        skill_demand=rank,
        location_labels=loc,
        cooccurrence=cooccurrence,
        workshop_scenarios=scenarios, )
#compares demand shares between 2 snapshots
def change(previous, current):
    """Compare two snapshots. A change in share is not a forecast."""
    prev = {x["skill"]: x["demand_pct"] for x in previous["skill_demand"]}
    cur = {x["skill"]: x["demand_pct"] for x in current["skill_demand"]}
    return [
        dict(
            skill=s,
            previous_pct=prev.get(s, 0),
            current_pct=cur.get(s, 0),
            change_pp=round(cur.get(s, 0) - prev.get(s, 0), 2),
        )
        for s in sorted(
            prev.keys() | cur.keys(),
            key=lambda s: (-abs(cur.get(s, 0) - prev.get(s, 0)), s),
        )
    ]
