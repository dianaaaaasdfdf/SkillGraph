"""Offline checks for the packaged SkillGraph university project (standard library)."""
from pathlib import Path
import csv, json, re

ROOT = Path(__file__).resolve().parents[1]

def csv_rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

skills = csv_rows("results/skill_demand_ranking_115jobs_20261129.csv")
plans = csv_rows("results/optimization_both_objectives_115jobs_20261129.csv")
assert len(skills) == 35, f"Expected 35 observed skills, got {len(skills)}"
assert len(plans) == 10
assert {int(x["budget_hours"]) for x in plans} == {8, 10, 12, 14, 16}
assert {x["objective"] for x in plans} == {"MAX_LINKS", "MAX_JOBS"}
assert next(int(x["jobs_mentioning_skill"]) for x in skills if x["skill_name"] == "Python") == 83
assert next(int(x["jobs_mentioning_skill"]) for x in skills if x["skill_name"] == "SQL") == 69
assert any(x["budget_hours"] == "12" and x["objective"] == "MAX_LINKS" and x["links_targeted"] == "199" and x["jobs_reached"] == "67" for x in plans)
for path, expected in [
    ("data/verified_course_inputs/SkillGraph_courses_v2_verified.jsonl", 9),
    ("data/verified_course_inputs/SkillGraph_course_skill_evidence_v2_verified.jsonl", 71),
    ("data/esco/SkillGraph_esco_reference.jsonl", 13939),
]:
    with (ROOT / path).open(encoding="utf-8-sig") as handle:
        count = sum(1 for line in handle if line.strip() and isinstance(json.loads(line), dict))
    assert count == expected, (path, count, expected)
for path in ROOT.rglob("*.json"):
    json.loads(path.read_text(encoding="utf-8"))
for path in ROOT.rglob("*.py"):
    compile(path.read_text(encoding="utf-8"), str(path), "exec")

# All Markdown local file paths must exist.
issues = []
pattern = re.compile(r"!?\[[^\]]+\]\(([^)]+)\)")
for markdown in ROOT.rglob("*.md"):
    for link in pattern.findall(markdown.read_text(encoding="utf-8")):
        if link.startswith(("https:", "http:", "mailto:", "#")) or "<" in link:
            continue
        rel = link.split("#", 1)[0].split("?", 1)[0]
        if rel and not (markdown.parent / rel).exists():
            issues.append(f"{markdown.relative_to(ROOT)}: {link}")
assert not issues, "Broken Markdown paths:\n" + "\n".join(issues)

print("PASS: final cohort, optimization, reference counts, JSON, Python syntax, Markdown links")
