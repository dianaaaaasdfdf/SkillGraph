# Verified course inputs

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../../reference/README.md).


These are the small JSONL exports that were actually prepared from documented Corvinus programme/course materials and used in the SkillGraph analysis. The exported files retain course source, syllabus evidence and inclusion flags. They are **not automatically generated on each pipeline run**.

- `SkillGraph_courses_v2_verified.jsonl`: 9 course records.
- `SkillGraph_course_skill_evidence_v2_verified.jsonl`: 71 topic-evidence records.

The latest extractor reads the course evidence from S3 at:
`clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl`.

A separate original syllabus manifest is stored under `data/manifests/`. Not all classes are guaranteed to have equally detailed sources; see the `source_quality` and `include_for_coverage` fields before interpreting missing evidence.

The ESCO reference (13,939 unique concepts) is stored separately under `data/esco/` and `reference/`. To prepare it from the official European Commission download, use `src/reference_prep/SkillGraph_prepare_esco.py`. The release version is not independently verified.
