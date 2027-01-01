import re
from collections import Counter
from analytics import stats
from decision import optimize
#2 levels and countries EU
SENIOR = re.compile(
    r"\b(senior|sr\.?|lead|principal|staff|director|manager|head)\b", re.I
)
ENTRY = re.compile(
    r"\b(junior|jr\.?|graduate|intern|internship|trainee|entry[ -]level|werkstudent|praktikant)\b",
    re.I,
)
EU = r"austria|österreich|belgium|belgië|bulgaria|croatia|cyprus|czechia|czech republic|denmark|estonia|finland|france|germany|deutschland|greece|hungary|magyarország|ireland|italy|latvia|lithuania|luxembourg|malta|netherlands|nederland|poland|portugal|romania|slovakia|slovenia|spain|sweden|berlin|munich|münchen|hamburg|frankfurt|amsterdam|rotterdam|paris|lille|lyon|budapest|vienna|wien|prague|warsaw|krakow|madrid|barcelona"
UK = r"united kingdom|uk|england|scotland|wales|london|bristol|manchester|edinburgh"
CH = r"switzerland|schweiz|suisse|zürich|zurich|bern|winterthur|basel|geneva|genève|lausanne"
OTHER = r"norway|oslo|iceland|liechtenstein|united states|usa|canada|toronto|india|australia|singapore|dubai"
#boolean result after checking for compl location
def has(text, pattern):
    return bool(re.search(r"(?<!\w)(?:" + pattern + r")(?!\w)", text, re.I))
# classification
def location_signal(text):
    text = str(text or "")
    if not text.strip() or text.strip().lower() in (
        "unknown",
        "remote",
        "remote job",
        "worldwide",
    ):
        return "Unknown/remote"
    hits = [
        name
        for name, pattern in [
            ("EU cue", EU),
            ("UK cue", UK),
            ("Swiss cue", CH),
            ("Other country cue", OTHER),
        ]
        if has(text, pattern)
    ]
    if not hits:
        return "Unclassified location"
    return hits[0] if len(hits) == 1 else "Mixed location cues"
#checks for explicit senior
def title_segment(title):
    if SENIOR.search(title) and ENTRY.search(title):
        return "Conflicting indicators"
    if SENIOR.search(title):
        return "Senior/leadership"
    if ENTRY.search(title):
        return "Explicit entry-level"
    return "Unspecified"
#assign roles
def role(title):
    t = title.lower()
    if re.search(r"scientist|data science", t):
        return "Data Science"
    if re.search(r"machine learning|ml engineer", t):
        return "Machine Learning"
    if re.search(r"engineer|architect|data platform", t):
        return "Data Engineering"
    if re.search(r"analyst|analytics|business intelligence|bi developer", t):
        return "Analytics and BI"
    return "Other data roles"
#4 analysis population
def segment_analysis(jobs, links, courses):
    eligible = [j for j in jobs if j["candidate_flag"]]
    statuses = {j["job_id"]: title_segment(j["title"]) for j in eligible}
    geos = {j["job_id"]: location_signal(j.get("location")) for j in eligible}
    roles = Counter(role(j["title"]) for j in eligible)
    documented = {c["skill_name"] for c in courses}
    cohorts = {
        "All data roles": eligible,
        "Excluding senior titles": [
            j
            for j in eligible
            if statuses[j["job_id"]] in ("Unspecified", "Explicit entry-level")
        ],
        "Explicit entry-level": [
            j for j in eligible if statuses[j["job_id"]] == "Explicit entry-level"
        ],
        "EU location cue": [j for j in eligible if geos[j["job_id"]] == "EU cue"],
    }
    results = []
    for name, pop in cohorts.items():
        ids = {j["job_id"] for j in pop}
        subset = [x for x in links if x["job_id"] in ids]
        pairs = {
            (x["job_id"], x["skill_name"])
            for x in subset
            if x["skill_name"] not in documented
        }
        a = stats(pop, subset, courses, optimize(pairs))
        results.append(dict(cohort=name, advertisements=len(ids), data=a))
    return dict(
        seniority_counts=Counter(statuses.values()),
        role_counts=roles,
        geography_signals=Counter(geos.values()),
        cohorts=results,
        limitations="English title cues and selected place aliases; neither graduate suitability nor eligibility or country are verified. Explicit entry-level samples may be small.",
    )
