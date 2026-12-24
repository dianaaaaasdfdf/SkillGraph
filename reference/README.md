# Reference datasets

I used two reference files in the final analysis:

| File | Content |
|---|---|
| `SkillGraph_esco_reference.jsonl` | 13,939 unique ESCO skill concepts in English |
| `SkillGraph_course_skill_evidence_v2_verified.jsonl` | 71 selected course evidence records, with skill labels, course IDs, filenames and page or section references |

The ESCO classification was developed by the European Commission (DG Employment, Social Affairs and Inclusion). The source is available from the [official ESCO download page](https://esco.ec.europa.eu/en/use-esco/download), subject to its applicable reuse terms. The English export was previously identified as version 1.2.1, although I could not independently establish its version from the CSV alone. The import manifest records the reference preparation details. Its JSONL hash matches the reference used in the final AWS execution.

The course evidence provides the selected baseline for measuring documented skill coverage. Some entries describe related course topics rather than explicit tool mastery. These records are metadata, not copies of full syllabuses. Their file hash also matches the final run.

I kept the eight original authorised course documents, full raw job descriptions and December private text excerpts outside the public repository. The November preliminary review includes selected short job-description excerpts in [results/manual_review](../results/manual_review/) as historical quality-check evidence. To reproduce the course extraction, authorised documents can be registered using the names in [source_registry.json](../src/source_registry.json) and uploaded to private S3 storage as described in the [implementation guide](../docs/04_implementation.md).
