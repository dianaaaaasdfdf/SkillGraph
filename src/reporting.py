from html import escape
from datetime import datetime
import json
#html dashboard bc json format is confusing for stakeholders
def dashboard(report):
    a = report["analytics"]
    m = report["segments"]
    esc = lambda x: escape(str(x), quote=True)
    pct = lambda x: "n/a" if x is None else str(x) + "%"
    runtime = (
        datetime.fromisoformat(report["finished"])
        - datetime.fromisoformat(report["start"])
    ).total_seconds()
    t = [
        '<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SkillGraph | Curriculum intelligence</title><style>',
        "body{font:15px/1.5 system-ui,sans-serif;color:#142c39;background:#f4f7f8;margin:0}main{max-width:1180px;margin:auto;padding:28px}h1{font-size:36px;margin:0 0 4px}h2{font-size:21px;margin:26px 0 8px}p{margin:8px 0;color:#52636e}.header{border-bottom:2px solid #0d6874;padding-bottom:18px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0}.card{background:white;border:1px solid #d5e0e3;padding:18px;border-radius:8px}.big{font-size:28px;font-weight:700;color:#0b6570}.panel{background:white;border:1px solid #d5e0e3;border-radius:8px;padding:20px;margin:16px 0;overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px}td,th{text-align:left;padding:9px;border-bottom:1px solid #e1e9eb;vertical-align:top}th{background:#edf5f5}select{font:inherit;padding:8px;border:1px solid #88a6ac;border-radius:5px}.bar{height:9px;border-radius:3px;background:#dfeaec;width:100%;min-width:50px}.fill{height:100%;background:#137b88;border-radius:3px}.warn{color:#8a4c10}.small{font-size:12px} @media(max-width:600px){main{padding:14px}h1{font-size:27px}}</style></head><body><main>",
        '<div class="header"><h1>SkillGraph</h1><p>Curriculum intelligence | Corvinus Data Science in Business | Observed market sample</p>',
        f'<p class="small">Run {esc(report["start"])} UTC · Trigger {esc(report["trigger"])} · Processing time {runtime:.1f} s</p></div>',
    ]
    #headers,rows-->html table
    def table(headers, rows):
        return (
            "<table><thead><tr>"
            + "".join("<th>" + esc(x) + "</th>" for x in headers)
            + "</tr></thead><tbody>"
            + "".join(
                "<tr>" + "".join("<td>" + esc(c) + "</td>" for c in row) + "</tr>"
                for row in rows
            )
            + "</tbody></table>"
        )
    cards = [
        ("Unique job ads", report["unique"]),
        ("Data role candidates", a["candidate_ads"]),
        ("Detection coverage", pct(a["detection_pct"])),
        ("Technology evidence coverage", pct(a["documented_technology_pct"])),
        ("Requires curriculum review", pct(a["technology_review_pct"])),
        ("Private course documents", report.get("private_documents", 0)),
    ]
    t.append(
        '<div class="cards">'
        + "".join(
            f'<div class="card"><div>{esc(k)}</div><div class="big">{esc(v)}</div></div>'
            for k, v in cards
        )
        + "</div>"
    )
    t.append(
        '<div class="panel"><h2>Scope and data quality</h2>'
        + table(
            ["Metric", "Value"],
            [
                (k, report.get(k))
                for k in (
                    "input_rows",
                    "duplicates",
                    "rejected",
                    "public_pdfs",
                    "private_documents",
                    "source_status",
                    "scanned_bytes",
                )
            ],
        )
        + table(
            ["Seniority indicator", "Advertisements"], m["seniority_counts"].items()
        )
        + table(["Geography signal", "Advertisements"], m["geography_signals"].items())
        + f'<p class="warn">{esc(m["limitations"])}</p></div>'
    )
    t.append(
        '<div class="panel"><h2>Skill demand and curriculum evidence</h2><label for="segment">Market segment </label><select id="segment"></select><p id="segment-note"></p><table><thead><tr><th>Skill</th><th>Advertisements</th><th>Share</th><th></th><th>Documented evidence</th></tr></thead><tbody id="demand"></tbody></table></div>'
    )
    t.append(
        '<div class="panel"><h2>Teaching budget scenarios</h2><p>At most two workshops; ranked by distinct advertisements, then distinct job-skill links, then fewer hours. Hours are planning assumptions.</p><div id="workshop"></div></div>'
    )
    t.append(
        '<div class="panel"><h2>Technology co-occurrence</h2>'
        + table(
            ["Technology A", "Technology B", "Both ads", "Jaccard overlap (%)"],
            [
                (x["a"], x["b"], x["both"], x["jaccard_pct"])
                for x in a["cooccurrence"][:12]
            ],
        )
        + "</div>"
    )
    secondary = report.get("eurojobs")
    if secondary:
        t.append(
            '<div class="panel"><h2>Independent source comparison</h2><p>Source: <a href="https://eurojobs.ai">EuroJobs.ai</a> | Employer-board feed. Provider skill tags mapped to SkillGraph labels; no pooled market shares.</p>'
            + table(
                [
                    "Status",
                    "Relevant ads",
                    "Mapped tag ads",
                    "Entry-level / junior / intern",
                    "EU country code",
                    "Athena validated",
                ],
                [
                    [
                        secondary["status"],
                        secondary["quality"]["candidates"],
                        secondary["quality"]["records_with_mapped_tags"],
                        secondary.get("explicit_early_career_count", "n/a"),
                        secondary.get("eu_country_count", "n/a"),
                        secondary.get("athena_verified"),
                    ]
                ],
            )
        )
        if secondary.get("comparison"):
            t.append(
                table(
                    [
                        "Skill",
                        "Arbeitnow ads",
                        "Arbeitnow share %",
                        "EuroJobs ads",
                        "EuroJobs share %",
                    ],
                    [
                        (
                            x["skill"],
                            x["arbeitnow_ads"],
                            x["arbeitnow_pct"],
                            x["eurojobs_ads"],
                            x["eurojobs_pct"],
                        )
                        for x in secondary["comparison"][:20]
                    ],
                )
            )
            t.append(
                "<h3>EuroJobs provider seniority</h3>"
                + table(["Level", "Ads"], secondary["seniority_counts"].items())
            )
            t.append(
                "<h3>Second source workshop sensitivity</h3>"
                + table(
                    ["Budget", "Portfolio", "Ads reached"],
                    [
                        (
                            x["budget"],
                            (
                                x["best"]["workshops"]
                                if x["best"]
                                else "No targeted matches"
                            ),
                            x["best"]["jobs"] if x["best"] else 0,
                        )
                        for x in secondary["analytics"]["workshop_scenarios"]
                        if x["objective"] == "jobs"
                    ],
                )
            )
        t.append(
            "<p>Different query populations and extraction methods. The comparisons are descriptive and may include cross-source overlap.</p></div>"
        )
    changes = report.get("snapshot_change", {}).get("changes", [])
    if changes:
        t.append(
            '<div class="panel"><h2>Changes in observed demand share</h2><p>Comparable sampling method, prior successful run. Percentage point change is descriptive, not a population trend.</p>'
            + table(
                ["Skill", "Prior %", "Current %", "Change (pp)"],
                [
                    (x["skill"], x["previous_pct"], x["current_pct"], x["change_pp"])
                    for x in changes[:12]
                ],
            )
            + "</div>"
        )
    t.append(
        "<p>Evidence coverage measures documented mentions, not learning outcomes. Curriculum documents may include prerequisites and instructor profiles. Source availability is partial where indicated. This private report is generated from AWS run data.</p>"
    )
    # Embed only non-sensitive aggregate rows. Protect script boundary.
    data = json.dumps(m["cohorts"], ensure_ascii=False).replace("<", "\\u003c")
    t.append('<script type="application/json" id="data">' + data + "</script>")
    t.append("""<script>
const rows=JSON.parse(document.getElementById("data").textContent),select=document.getElementById("segment");
function td(tr,s){const e=document.createElement("td");e.textContent=s;tr.appendChild(e);return e}
rows.forEach((r,i)=>{const o=document.createElement("option");o.value=i;o.textContent=r.cohort;select.append(o)});
function render(){const c=rows[+select.value||0],a=c.data,d=document.getElementById("demand"),w=document.getElementById("workshop");d.replaceChildren();w.replaceChildren();
document.getElementById("segment-note").textContent=c.advertisements+" sampled advertisements. "+(c.advertisements<10?"Small subgroup; interpret cautiously.":"Title and location cues are preliminary.");
a.skill_demand.slice(0,20).forEach(s=>{const tr=document.createElement("tr");td(tr,s.skill);td(tr,s.ads);td(tr,s.demand_pct+"%");let b=document.createElement("div");b.className="bar";let f=document.createElement("div");f.className="fill";f.style.width=Math.max(0,Math.min(100,s.demand_pct))+"%";b.append(f);td(tr,"").append(b);td(tr,s.documented?"Documented":"Review");d.append(tr)});
const table=document.createElement("table"),h=document.createElement("tr");["Budget","Portfolio","Hours","Distinct ads","Reach","Extra ads vs single"].forEach(x=>{const e=document.createElement("th");e.textContent=x;h.append(e)});table.append(h);
a.workshop_scenarios.filter(s=>s.objective==="jobs").forEach(s=>{const tr=document.createElement("tr"),b=s.best;[s.budget,b?b.workshops:"No targeted matches",b?b.hours:"-",b?b.jobs:0,b?b.reach_pct+"%":"-",s.net_jobs_vs_best_single].forEach(x=>td(tr,x));table.append(tr)});w.append(table)}
select.addEventListener("change",render);render();
</script></main></body></html>""")
    return "".join(t).encode("utf-8")
