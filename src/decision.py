from itertools import combinations
MODULES = {
    "Lakehouse Engineering": (5, ["Databricks", "Apache Spark", "Azure"]),
    "Analytics Engineering": (4, ["dbt", "Git", "Airflow"]),
    "Platform Engineering": (3, ["Docker", "Kubernetes", "Terraform"]),
    "Cloud Data Warehouses": (3, ["Snowflake", "BigQuery", "Google Cloud"]),
    "ML Development Tools": (4, ["PyTorch", "Docker", "Git"]),
    "Streaming Technologies": (3, ["Kafka", "Scala", "Apache Spark"]),
}
def options():
    for k in (1, 2):#one or 2 workshops
        for names in combinations(MODULES, k):
            yield " + ".join(names), sum(MODULES[n][0] for n in names), set().union(
                *(MODULES[n][1] for n in names)
            ), k 
            #generates every disticnt comb and 2 workshop =21
def optimize(pairs):#identify review-linked skills addressed by selected portfolio
    choices = []
    for name, h, skills, k in options():
        matched = {(job, s) for job, s in pairs if s in skills}
        jobs = {job for job, s in matched} #unique ads
        if jobs:
            choices.append(
                dict(
                    workshops=name, hours=h, links=len(matched), jobs=len(jobs), count=k
                )
            )
    out = []
    for b in [5, 6, 7, 8, 9, 12]: # 6 possible hour budgets
        feasible = [x for x in choices if x["hours"] <= b]
        single = max((x["jobs"] for x in feasible if x["count"] == 1), default=0)
        for a, z in [("jobs", "links"), ("links", "jobs")]:
            best = min(
                feasible,
                key=lambda x: (-x[a], -x[z], x["hours"], x["workshops"]),
                default=None,
            )
            out.append(
                dict(
                    budget=b,
                    objective=a,
                    best=best,
                    best_single_jobs=single,
                    net_jobs_vs_best_single=best["jobs"] - single if best else 0,
                )
            )
    return out
