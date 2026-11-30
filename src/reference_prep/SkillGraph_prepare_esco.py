"""SkillGraph ESCO reference preparation and auditable syllabus matching.

Requires Python 3.10+ (standard library only).

Example:
  py SkillGraph_prepare_esco.py --esco skills_en.csv \
      --evidence SkillGraph_course_skill_evidence_v2_verified.jsonl \
      --output-dir outputs

All generated matches are candidates requiring human review; no semantic
match is represented as an approved mapping.
"""
import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import defaultdict, Counter
from pathlib import Path

# Related concepts are suggestions ONLY, not automatically accepted synonyms.
# Labels below have been checked against the user-provided ESCO CSV.
RELATED_SUGGESTIONS = {
    "cloud architecture": "design cloud architecture",
    "data cleaning": "perform data cleansing",
    "data preparation / cleaning": "perform data cleansing",
    "data warehousing": "data warehouse",
    "data quality": "data quality assessment",
    "data visualisation": "data visualisation software",
    "data extraction / collection": "data extraction, transformation and loading tools",
    "data transformation / cleaning": "data extraction, transformation and loading tools",
    "dimensional modelling": "create data models",
    "entity relationship modeling": "design database scheme",
    "large-scale data processing": "analyse big data",
    "querying": "use query languages",
    "data protection / ethics": "data protection",
    "Python database handling": "Python (computer programming)",
}
VENDOR_LABELS = {"power bi", "tableau", "aws", "dax", "apache parquet", "pandas", "power platform"}


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", str(text or "")).casefold().strip().split())


def tokens(text):
    return {w for w in re.findall(r"[a-z0-9]+", normalize(text)) if len(w) > 2 and w not in STOP_WORDS}


def load_esco(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        needed = {"conceptUri", "preferredLabel", "altLabels", "skillType"}
        if not needed.issubset(reader.fieldnames or []):
            raise ValueError(f"ESCO CSV missing columns: {needed - set(reader.fieldnames or [])}")
        by_uri = {}
        source_rows = 0
        for row in reader:
            source_rows += 1
            uri = (row.get("conceptUri") or "").strip()
            if not uri:
                continue
            if uri not in by_uri:
                by_uri[uri] = {
                    "conceptUri": uri,
                    "preferredLabel": (row.get("preferredLabel") or "").strip(),
                    "altLabels": sorted({a.strip() for a in (row.get("altLabels") or "").splitlines() if a.strip()}),
                    "skillType": (row.get("skillType") or "").strip(),
                    "reuseLevel": (row.get("reuseLevel") or "").strip(),
                    "status": (row.get("status") or "").strip(),
                    "description": (row.get("description") or "").strip(),
                }
        return source_rows, by_uri


def load_evidence(path):
    records=[]
    with path.open(encoding="utf-8") as fh:
        for line_no,line in enumerate(fh, 1):
            if line.strip():
                value=json.loads(line)
                if not value.get("skill_phrase"):
                    raise ValueError(f"Missing skill_phrase at evidence line {line_no}")
                records.append(value)
    return records


def prepare(esco_path, evidence_path, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    total, by_uri = load_esco(esco_path)
    evidence = load_evidence(evidence_path)

    exact_pref=defaultdict(set)
    exact_alias=defaultdict(set)

    for uri, record in by_uri.items():
        pref=normalize(record["preferredLabel"])
        if pref:
            exact_pref[pref].add(uri)
        for alt in record["altLabels"]:
            norm=normalize(alt)
            if norm:
                exact_alias[norm].add(uri)

    ref_path=output_dir / "SkillGraph_esco_reference.jsonl"
    with ref_path.open("w", encoding="utf-8", newline="\n") as out:
        for uri in sorted(by_uri):
            out.write(json.dumps(by_uri[uri], ensure_ascii=False) + "\n")

    course_ids=defaultdict(set)
    all_phrases=set()
    for row in evidence:
        p=str(row["skill_phrase"]).strip()
        all_phrases.add(p)
        course_ids[p].add(row.get("course_id", ""))

    results=[]
    for phrase in sorted(all_phrases, key=str.casefold):
        norm=normalize(phrase)
        # Preferred-label exact matches take precedence over synonym matches.
        exact_uris=sorted(exact_pref.get(norm, []))
        method="exact_preferred_label" if exact_uris else "none"
        if not exact_uris:
            exact_uris=sorted(exact_alias.get(norm, []))
            if exact_uris:
                method="exact_alt_label"
        suggestions=[]
        if exact_uris:
            for uri in exact_uris[:3]:
                r=by_uri[uri]
                suggestions.append((uri, r["preferredLabel"], 1.0))
        else:
            # Suggestions are manually chosen RELATED concepts; avoid dangerous
            # string-similarity matches such as 'data cleaning' -> 'cleaning equipment'.
            suggested_label = RELATED_SUGGESTIONS.get(phrase)
            if suggested_label:
                possible = sorted(exact_pref.get(normalize(suggested_label), []))
                if len(possible) == 1:
                    uri = possible[0]
                    suggestions.append((uri, by_uri[uri]["preferredLabel"], ""))
                    method = "related_concept_review"
        note = (
            "Exact ESCO label; verify meaning and approve before using"
            if method.startswith("exact_") else
            "Related ESCO concept, NOT established as equivalent; manual review required"
            if method == "related_concept_review" else
            "Vendor/tool label is not an exact ESCO label; retain vendor tag separately"
            if norm in VENDOR_LABELS else
            "No exact ESCO match; leave unmapped pending manual review"
        )

        first=suggestions[0] if suggestions else ("","",0)
        results.append({
            "skill_phrase":phrase,
            "course_ids":"; ".join(sorted(course_ids[phrase])),
            "match_method":method,
            "candidate_uri":first[0],
            "candidate_label":first[1],
            "candidate_score":first[2],
            "other_suggestions":" | ".join(f"{label} [{uri}]" for uri,label,_ in suggestions[1:]),
            "review_decision":"REVIEW_REQUIRED",
            "review_notes":note,
        })

    mapping_path=output_dir / "SkillGraph_esco_mapping_review.csv"
    with mapping_path.open("w",encoding="utf-8-sig",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    manifest={
        "dataset":"ESCO English skills — user-uploaded export",
        "source_filename":esco_path.name,
        "source_sha256":hashlib.sha256(esco_path.read_bytes()).hexdigest(),
        "esco_version":"Not independently established by the CSV; record the selected version from your ESCO ZIP/download metadata",
        "source_rows":total,
        "unique_concept_uris":len(by_uri),
        "duplicate_uri_rows":total-len(by_uri),
        "course_evidence_rows":len(evidence),
        "distinct_course_phrases":len(all_phrases),
        "match_methods":dict(Counter(r["match_method"] for r in results)),
        "important_note":"Only exact labels and manually identified related-concept review suggestions appear. No fuzzy matches are automatically assigned. All candidate links require review, including exact matches. Vendor tools absent from ESCO remain separately tagged."
    }
    manifest_path=output_dir / "SkillGraph_esco_import_manifest.json"
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
    print("Outputs:",ref_path,mapping_path,manifest_path,sep="\n- ")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--esco",type=Path,default=Path("skills_en.csv"))
    ap.add_argument("--evidence",type=Path,default=Path("SkillGraph_course_skill_evidence_v2_verified.jsonl"))
    ap.add_argument("--output-dir",type=Path,default=Path("outputs"))
    args=ap.parse_args()
    prepare(args.esco,args.evidence,args.output_dir)
