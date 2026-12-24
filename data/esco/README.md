# ESCO reference: transparent, reproducible input

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../../reference/README.md).


These two files are an **official European Commission ESCO-derived reference** used in SkillGraph.

- `skills_en.csv` — original supplied English skills CSV; the preparation script expects its original header names.
- `SkillGraph_esco_reference.jsonl` — generated and deduplicated skill-concept reference used by the extraction Lambda; **13,939 concept URIs**.

The import manifest is in `../manifests/SkillGraph_esco_import_manifest.json`. Recreate the JSONL locally with:

```bash
python src/reference_prep/SkillGraph_prepare_esco.py \
  --esco data/esco/skills_en.csv \
  --evidence data/verified_course_inputs/SkillGraph_course_skill_evidence_v2_verified.jsonl \
  --output-dir /tmp/skillgraph_esco_output
```

Run the command **from the repository root**. Compare the generated reference count (13,939) to the original. The project source was identified as ESCO **v1.2.1** in its import records; retain the original download source and version metadata when reusing.

**Attribution and reuse:** ESCO is developed by the European Commission. Source and release downloads: https://esco.ec.europa.eu/en/use-esco/download . European Commission reuse policy: https://esco.ec.europa.eu/en/use-esco/download/privacy-statement . The source reference file is included for reproducibility, not claimed as original work.
