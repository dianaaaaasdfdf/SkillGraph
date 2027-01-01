import json, re, time
from collections import Counter
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from engine import RULES, KEYWORDS, esco_lookup
from decision import optimize
from analytics import stats

QUERIES = ("data analyst", "data engineer", "data scientist")
EU = set(
    "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
)
def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").casefold()).strip()
ALIASES = {norm(r["name"]): r["name"] for r in RULES}
ALIASES.update(
    {
        "spark": "Apache Spark",
        "pyspark": "Apache Spark",
        "gcp": "Google Cloud",
        "google cloud platform": "Google Cloud",
        "powerbi": "Power BI",
        "postgres": "PostgreSQL",
        "k8s": "Kubernetes",
        "amazon web services": "AWS",
        "microsoft azure": "Azure",
        "r": "R Programming",
        "etl": "ETL or ELT",
        "elt": "ETL or ELT",
        "nlp": "Natural Language Processing",
        "ml": "Machine Learning",
        "data modelling": "Data Modeling",
        "data visualisation": "Data Visualization",
        "rest api": "REST APIs",
    }
)
#100 sample for each search terms
def fetch_pages(fetch=None, sleep=time.sleep):
    def default(url):
        with urlopen(
            Request(
                url,
                headers={
                    "User-Agent": "SkillGraph academic research; once daily",
                    "Accept": "application/json",
                },
            ),
            timeout=20,
        ) as f:
            return json.load(f)
    fetch = fetch or default
    pages = []
    errors = []
    for i, term in enumerate(QUERIES):
        if i:
            sleep(8)
        try:
            url = "https://eurojobs.ai/api/v1/jobs?" + urlencode(
                {"q": term, "per_page": 100}
            )
            payload = fetch(url)
            if not isinstance(payload.get("data"), list):
                raise ValueError("invalid feed")
            pages.append({"search": term, "response": payload})
        except Exception as exc:
            errors.append(
                {
                    "search": term,
                    "error": type(exc).__name__,
                    "http_status": getattr(exc, "code", None),
                }
            )
    return pages, errors
def prepare(pages, esco_rows): #checking for valid id and title
    seen = {}
    input_count = duplicates = invalid = 0
    for page in pages:
        for x in page["response"]["data"]:
            input_count += 1
            if (
                not isinstance(x, dict)
                or not str(x.get("id") or "").strip()
                or not str(x.get("title") or "").strip()
            ):
                invalid += 1
                continue
            key = str(x["id"])
            if key in seen:
                duplicates += 1
                continue #not double counting
            seen[key] = x
    uri_by_label = esco_lookup(esco_rows)
    rule_by_name = {r["name"]: r for r in RULES}
    candidates = []
    links = []
    unmapped = Counter()
    empty = 0
    supplied = 0
    for key, x in seen.items():
        title = str(x["title"])
        if not any(k in title.casefold() for k in KEYWORDS):
            continue
        row = dict(
            job_id="eurojobs:" + key,
            title=title,
            company_name=str(x.get("company_name") or ""),
            location=str(x.get("location") or ""),
            country=str(x.get("country") or "").upper(),
            seniority=str(x.get("seniority") or "unspecified").lower(),
            candidate_flag=True,
            source="EuroJobs.ai",
        )
        candidates.append(row)
        names = set()
        tags = x.get("skills")
        if not isinstance(tags, list):
            tags = []
        if tags:
            supplied += 1
        for tag in tags:
            if not isinstance(tag, str):
                continue
            name = ALIASES.get(norm(tag))
            if name:
                names.add(name)
            else:
                unmapped[norm(tag)] += 1
        if not names:
            empty += 1
        for name in sorted(names):
            label = rule_by_name[name]["esco"]
            uri = uri_by_label.get(label.casefold()) if label else None
            links.append(
                dict(
                    job_id=row["job_id"],
                    skill_name=name,
                    esco_uri=uri,
                    mapping_status="ESCO_MAPPED" if uri else "TECHNOLOGY_TAG",
                    source_field="provider_skill_tags",
                )
            )
    return (
        candidates,
        links,
        dict(
            input_rows=input_count,
            unique_records=len(seen),
            duplicates=duplicates,
            rejected=invalid,
            candidates=len(candidates),
            records_with_provider_tags=supplied,
            records_with_mapped_tags=len(candidates) - empty,
            canonical_skill_links=len(links),
            unmapped_tags=dict(unmapped.most_common(30)), #most frequently unmapped labels example:llm
        ),
    )
def fingerprint(row): #mormalize comp name, job title, location
    fields = tuple(norm(row.get(k)) for k in ("company_name", "title", "location"))
    return fields if all(fields) else None
#complete, partial, unavailable status for sources
def analyse(
    primary_jobs,
    primary_stats,
    candidates,
    links,
    courses,
    counts,
    pages,
    errors,
    expected,
):
    called = [
        dict(
            search=p["search"],
            returned=len(p["response"]["data"]),
            reported_search_pool=p["response"].get("meta", {}).get("total"),
        )
        for p in pages
    ]
    status = "unavailable" if not pages else "partial" if errors else "complete"
    grade = dict(
        source="EuroJobs.ai",
        source_url="https://eurojobs.ai",
        status=status,
        searches=called,
        errors=errors,
        quality=counts,
        method="Provider skill tags mapped through exact canonical aliases; excludes unmatched tags. Shares use all title-filtered candidates.",
        limitation="Targeted query and bounded first pages; provider tags and primary description extraction differ. No pooled market shares.",
    )
    if not candidates:
        return grade
    analytics = stats(candidates, links, courses, optimize(expected))
    primary = {r["skill"]: r for r in primary_stats["skill_demand"]}
    second = {r["skill"]: r for r in analytics["skill_demand"]}
    comparison = [
        dict(
            skill=s,
            arbeitnow_ads=primary.get(s, {}).get("ads", 0),
            arbeitnow_pct=primary.get(s, {}).get("demand_pct", 0),
            eurojobs_ads=second.get(s, {}).get("ads", 0),
            eurojobs_pct=second.get(s, {}).get("demand_pct", 0),
        )
        for s in sorted(
            primary.keys() | second.keys(),
            key=lambda s: (
                -(primary.get(s, {}).get("ads", 0) + second.get(s, {}).get("ads", 0)),
                s,
            ),
        )
    ]
    a = {fingerprint(j) for j in primary_jobs if j["candidate_flag"]}
    b = {fingerprint(j) for j in candidates}
    a.discard(None)
    b.discard(None)
    by_level = Counter(j["seniority"] for j in candidates)
    early = [
        j
        for j in candidates
        if j["seniority"] in ("junior", "intern", "entry-level", "entry", "graduate")
    ]
    early_ids = {j["job_id"] for j in early}
    early_links = [x for x in links if x["job_id"] in early_ids]
    early_expected = {p for p in expected if p[0] in early_ids}
    eu = [j for j in candidates if j["country"] in EU]
    eu_ids = {j["job_id"] for j in eu}
    eu_links = [x for x in links if x["job_id"] in eu_ids]
    eu_expected = {p for p in expected if p[0] in eu_ids}
    grade.update(
        analytics=analytics,
        country_counts=Counter(j["country"] or "unknown" for j in candidates),
        seniority_counts=by_level,
        explicit_early_career_count=len(early),
        eu_country_count=len(eu),
        early_career=stats(early, early_links, courses, optimize(early_expected)),
        eu_subset=stats(eu, eu_links, courses, optimize(eu_expected)),
        comparison=comparison,
        possible_cross_source_overlaps=len(a & b),
        overlap_method="Exact normalized employer/title/location fingerprints. Potential overlaps only; separate sources are not pooled.",
    )
    return grade
