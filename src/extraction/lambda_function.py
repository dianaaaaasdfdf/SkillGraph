"""SkillGraph v1: job-description skill extraction and course-evidence integration.

Standalone AWS Lambda function (Python 3.12, boto3 provided by Lambda).
Sources: S3 analytical jobs JSONL, verified course evidence JSONL, ESCO reference JSONL.
Outputs: analytical latest JSONL, audit report and run history.

Limitations: rules detect mentions, not mandatory requirements; initial sample is
preliminary title-matched jobs; manual quality review is essential.
"""

import html
import json
import os
import re
from datetime import datetime, timezone
from collections import Counter, defaultdict

import boto3

S3 = boto3.client('s3')
BUCKET = os.environ.get('SKILLGRAPH_BUCKET', 'skillgraph-lsda-2026')
JOBS_KEY = 'clean/jobs/analytics/jobs.jsonl'
COURSES_KEY = 'clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl'
ESCO_KEY = 'clean/esco/reference/SkillGraph_esco_reference.jsonl'

# Curated, inspectable rules. esco_label is an EXACT preferred label, not a loose
# substring match. None means technology tag pending verified ESCO mapping.
# Course phrases map to documented source evidence, not inferred course content.
# course_type=RELATED_TOPIC means only related evidence, not full proficiency.
RULES = [
    dict(name='Python', regex=r'\bpython\b', esco='Python (computer programming)', courses=['Python database handling'], course_type='RELATED_TOPIC'),
    dict(name='SQL', regex=r'\bsql\b', esco='SQL', courses=['SQL']),
    dict(name='Machine Learning', regex=r'\bmachine[\s-]+learning\b', esco='machine learning', courses=['machine learning']),
    dict(name='Databricks', regex=r'\bdatabricks\b', esco=None, courses=[]),
    dict(name='Apache Spark', regex=r'\b(?:apache[\s-]+spark|pyspark|spark[\s-]+(?:sql|streaming|mllib)|(?-i:Spark))\b', esco=None, courses=[]),
    dict(name='AWS', regex=r'\bAWS\b|\bAmazon Web Services\b', esco=None, courses=['AWS']),
    dict(name='Azure', regex=r'\b(?:microsoft\s+)?azure\b', esco=None, courses=[]),
    dict(name='dbt', regex=r'\bdbt\b|\bdata build tool\b', esco=None, courses=[]),
    dict(name='Airflow', regex=r'\b(?:apache\s+)?airflow\b', esco=None, courses=[]),
    dict(name='Docker', regex=r'\bdocker\b', esco=None, courses=[]),
    dict(name='Power BI', regex=r'\bpower\s*bi\b', esco=None, courses=['Power BI']),
    dict(name='Tableau', regex=r'\btableau\b', esco=None, courses=['Tableau']),
    dict(name='R Programming', regex=r'\bR\s+(?:programming|language|scripts?)\b|\bRStudio\b', esco='R', courses=['R']),
    dict(name='Scala', regex=r'\bscala\b', esco='Scala', courses=[]),
    dict(name='Deep Learning', regex=r'\bdeep[\s-]+learning\b', esco='deep learning', courses=[]),
    dict(name='Natural Language Processing', regex=r'\bnatural[\s-]+language[\s-]+processing\b|\bNLP\b', esco='natural language processing', courses=[]),
    dict(name='Data Mining', regex=r'\bdata[\s-]+mining\b', esco='data mining', courses=['data mining']),
    dict(name='Data Engineering', regex=r'\bdata[\s-]+engineering\b', esco='data engineering', courses=[]),
    dict(name='Snowflake', regex=r'\bsnowflake\b', esco=None, courses=[]),
    dict(name='BigQuery', regex=r'\bbigquery\b', esco=None, courses=[]),
    dict(name='PostgreSQL', regex=r'\bpostgres(?:ql)?\b', esco=None, courses=[]),
    dict(name='Kubernetes', regex=r'\bkubernetes\b|\bk8s\b', esco=None, courses=[]),
    dict(name='Git', regex=r'\bgit\b', esco=None, courses=[]),
    dict(name='Google Cloud', regex=r'\bGoogle Cloud(?: Platform)?\b|\bGCP\b', esco=None, courses=[]),
    dict(name='ETL or ELT', regex=r'\bETL\b|\bELT\b|\bextract[\s,]+transform[\s,]+load\b', esco=None, courses=[]),
    dict(name='Data Warehousing', regex=r'\bdata[\s-]+warehous(?:e|ing)\b', esco=None, courses=['data warehousing']),
    dict(name='Data Pipelines', regex=r'\bdata[\s-]+pipelines?\b', esco=None, courses=['data pipeline']),
    dict(name='Data Modeling', regex=r'\bdata[\s-]+model(?:l)?ing\b|\bdimensional[\s-]+model(?:l)?ing\b', esco=None, courses=['dimensional modelling'], course_type='RELATED_TOPIC'),
    dict(name='Data Visualization', regex=r'\bdata[\s-]+visuali[sz]ation\b|\bdata[\s-]+visuali[sz]ation\b|\bdata[\s-]+visualisation\b', esco=None, courses=['data visualisation']),
    dict(name='Time Series Forecasting', regex=r'\btime[\s-]+series\b|\bforecasting\b', esco=None, courses=['time-series forecasting'], course_type='RELATED_TOPIC'),
    dict(name='REST APIs', regex=r'\bREST(?:ful)?\s*APIs?\b|\bRESTful\b', esco=None, courses=['API ingestion / REST'], course_type='RELATED_TOPIC'),
    dict(name='Kafka', regex=r'\b(?:apache\s+)?kafka\b', esco=None, courses=[]),
    dict(name='Hadoop', regex=r'\bhadoop\b', esco=None, courses=[]),
    dict(name='TensorFlow', regex=r'\btensorflow\b', esco=None, courses=[]),
    dict(name='PyTorch', regex=r'\bpytorch\b', esco=None, courses=[]),
    dict(name='Looker', regex=r'\blooker\b', esco=None, courses=[]),
    dict(name='Terraform', regex=r'\bterraform\b', esco=None, courses=[]),
]


def read_jsonl(key):
    raw = S3.get_object(Bucket=BUCKET, Key=key)['Body'].read().decode('utf-8-sig')
    return [json.loads(line) for line in raw.split('\n') if line.strip()]


def write_jsonl(key, rows):
    body = '\n'.join(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in rows) + ('\n' if rows else '')
    S3.put_object(Bucket=BUCKET, Key=key, Body=body.encode('utf-8'), ContentType='application/x-ndjson')


def write_json(key, value):
    body = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
    S3.put_object(Bucket=BUCKET, Key=key, Body=body.encode('utf-8'), ContentType='application/json')


def clean_html(text):
    # Basic HTML removal: human review remains necessary for text from complex pages.
    text = re.sub(r'(?is)<(?:script|style)\b[^>]*>.*?</(?:script|style)>', ' ', str(text or ''))
    text = re.sub(r'(?s)<[^>]*>', ' ', text)
    return re.sub(r'\s+', ' ', html.unescape(text)).strip()


def esco_lookup(esco_rows):
    by_label = defaultdict(set)
    for row in esco_rows:
        uri = row.get('conceptUri')
        label = row.get('preferredLabel')
        if uri and label:
            by_label[label.strip().casefold()].add(uri)
    # Ambiguous labels should NEVER be assigned to an arbitrary ESCO concept.
    return {label: next(iter(uris)) for label, uris in by_label.items() if len(uris) == 1}


def extract(jobs, evidence, esco_rows):
    esco = esco_lookup(esco_rows)
    patterns = [(r, re.compile(r['regex'], re.IGNORECASE)) for r in RULES]
    for r in RULES:
        if r['esco'] and r['esco'].casefold() not in esco:
            raise ValueError('ESCO preferredLabel missing or ambiguous: ' + r['esco'])

    candidate_jobs = [j for j in jobs if str(j.get('candidate_flag', '')).lower() == 'true']
    job_matches = []
    missing_jobs = []
    counts = Counter()
    for job in candidate_jobs:
        description = clean_html(job.get('description'))
        matched = 0
        for rule, pattern in patterns:
            hit = pattern.search(description)
            if not hit:
                continue
            matched += 1
            counts[rule['name']] += 1
            start, end = hit.span()
            snippet = description[max(0, start-75):min(len(description), end+85)]
            uri = esco.get(rule['esco'].casefold()) if rule['esco'] else None
            job_matches.append({
                'job_id': str(job['job_id']),
                'title': str(job.get('title') or ''),
                'location': str(job.get('location') or ''),
                'skill_name': rule['name'],
                'matched_text': hit.group(0),
                'evidence_snippet': snippet,
                'esco_uri': uri,
                'mapping_status': 'ESCO_MAPPED' if uri else 'TECHNOLOGY_TAG',
                'source_field': 'description',
                'extraction_method': 'RULE_BASED_V1_1',
            })
        if matched == 0:
            missing_jobs.append({'job_id': str(job['job_id']), 'title': str(job.get('title') or '')})

    included = [e for e in evidence if str(e.get('include_for_coverage', False)).lower() == 'true']
    course_matches = []
    for rule in RULES:
        phrase_set = {x.strip().casefold() for x in rule['courses']}
        uri = esco.get(rule['esco'].casefold()) if rule['esco'] else None
        for e in included:
            phrase = str(e.get('skill_phrase') or '').strip()
            if phrase.casefold() not in phrase_set:
                continue
            course_matches.append({
                'course_id': str(e['course_id']),
                'course_name': str(e.get('course_name') or ''),
                'skill_name': rule['name'],
                'skill_phrase': phrase,
                'evidence_source': str(e.get('evidence_source') or ''),
                'evidence_page': str(e.get('evidence_page') or ''),
                'course_evidence_type': rule.get('course_type', 'DIRECT_TOPIC'),
                'esco_uri': uri,
                'mapping_status': 'ESCO_MAPPED' if uri else 'TECHNOLOGY_TAG',
            })

    report = {
        'pipeline_version': 'skillgraph-rule-based-v1.1',
        'candidate_jobs': len(candidate_jobs),
        'source_job_records': len(jobs),
        'jobs_with_skills': len(candidate_jobs) - len(missing_jobs),
        'jobs_without_skills': len(missing_jobs),
        'extraction_coverage_pct': round(100.0 * (len(candidate_jobs) - len(missing_jobs)) / max(1, len(candidate_jobs)), 1),
        'job_skill_links': len(job_matches),
        'course_skill_evidence_links': len(course_matches),
        'skill_rules': len(RULES),
        'esco_mapped_rules': sum(1 for r in RULES if r['esco']),
        'job_counts_by_skill': dict(counts.most_common()),
        'sample_jobs_without_skills': missing_jobs[:15],
        'sample_job_matches_for_review': job_matches[:20],
        'interpretation_warning': 'Mentions do not establish mandatory requirements, accuracy, sample representativeness, or a curriculum gap.'
    }
    return job_matches, course_matches, report


def lambda_handler(event, context):
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    jobs = read_jsonl(JOBS_KEY)
    evidence = read_jsonl(COURSES_KEY)
    esco = read_jsonl(ESCO_KEY)
    job_rows, course_rows, report = extract(jobs, evidence, esco)
    report['run_id'] = run_id
    report['input_keys'] = {'jobs': JOBS_KEY, 'courses': COURSES_KEY, 'esco': ESCO_KEY}

    write_jsonl('curated/job_skills/latest/job_skill_matches.jsonl', job_rows)
    write_jsonl('curated/course_skills/latest/course_skill_matches.jsonl', course_rows)
    write_json('quality/skill_extraction/latest/report.json', report)
    write_json('runs/skill_extraction/report_' + run_id + '.json', report)
    print(json.dumps({k: report[k] for k in [
        'candidate_jobs', 'jobs_with_skills', 'extraction_coverage_pct',
        'job_skill_links', 'course_skill_evidence_links', 'skill_rules'
    ]}))
    return {
        'status': 'success',
        'run_id': run_id,
        'candidate_jobs': report['candidate_jobs'],
        'jobs_with_skills': report['jobs_with_skills'],
        'job_skill_links': report['job_skill_links'],
        'course_skill_evidence_links': report['course_skill_evidence_links'],
        'report_s3_key': 'quality/skill_extraction/latest/report.json',
    }
