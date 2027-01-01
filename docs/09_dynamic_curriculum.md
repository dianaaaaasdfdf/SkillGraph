# Dynamic curriculum registration — validated 29 December 2026

The original 24 December analytical snapshot, CSV files, dashboard and source checksums remain unchanged. The later AWS test demonstrates curriculum extensibility; it is not a replacement labour-market sample.

## Add a course without redeploying

In the private project S3 bucket, under the existing root `skillgraph_pilot_v4/`:

1. Upload an authorized, readable syllabus as `syllabus-documents/<COURSE_CODE>.pdf` (DOCX and Markdown also supported).
2. Upload `course-registry/<COURSE_CODE>.json` with the actual code, title and matching filename. Illustrative example:

```json
{"code":"TEST900","course_name":"Example Course","filename":"TEST900.pdf"}
```

3. Let the next scheduled workflow run (or execute `python src/pilot.py one-test` while the lab is available).
4. Inspect the batch's `course_registry.json` and `sources.json` for validated identity, detected skills, evidence snippets and SHA-256. A course is not automatically approved.
5. A reviewer approves only evidenced skills by storing `approved/<COURSE_CODE>.json` with the course code, current document SHA-256 and canonical skills. The next successful run includes the approved course-skill facts. Duplicate canonical course-skill pairs, including curated baseline pairs, are skipped.

New registrations cannot replace packaged course codes and are private-document inputs, not new public scraping targets. Supported course codes are 2–40 uppercase ASCII letters/digits/underscores/hyphens, beginning with a letter/digit. The pilot allows up to 20 extra registrations per run and documents must be under the configured 8,000,000-byte limit (PDFs up to 100 pages). Changed document content invalidates its prior hash-bound approval; independent curated baseline evidence remains separate.

## Live validation

The following results are transcribed from the 29 December CloudShell run manifests supplied during validation, not from a new independent AWS query. All four executions were one-time scheduler tests; continuous daily execution has not been demonstrated.

| UTC start | Purpose | Private documents | Approved additions | Outcome |
|---|---|---:|---:|---|
| 13:18:59 | Post-cleanup baseline | 8 | 0 | Succeeded |
| 13:41:29 | Upgrade regression test | 8 | 0 | Succeeded |
| 13:51:06 | Onboard new course | 9 | 0 | Succeeded |
| 13:57:58 | Integrate reviewed skill | 9 | 1 | Succeeded |

The new registered subject was Machine Learning in Practice I. The pipeline detected two skills; the reviewer approved Machine Learning and withheld Python because the detected evidence was a reading reference. No Lambda redeployment or Python edits were required between the onboarding and approval runs. Public PDF retrieval remained at zero, with partial overall source status. The final execution returned 45 primary candidates, 235 primary skill links, 300 secondary candidates and 27 explicit early-career secondary candidates. Approval did not change the reported primary workshop recommendation.

## Reproducibility and boundaries

The update affects `src/sources.py` and adds eight offline tests, for 23 tests in the December 29 version. The optional TXT inbox and its dedicated test were removed on 1 January 2027, leaving 22 current unit tests; dynamic registrations and approval handling are unchanged. The deployed update's local source SHA-256 is `7e726ac50dbebfa140e2fe150b7b8a387acb0b8ad4b9468b009ae2b73173290e`. Original December 24 checksums describe that earlier snapshot, not this new version. Run `PYTHONPATH=src python -m unittest discover -s tests -v` from the repository root.

Do not upload actual private syllabuses, private run artifacts, approval metadata or credentials to public GitHub. Programme-specific role and skill configurations would still need adaptation for a different degree; multi-programme analytics is a proposed extension.
