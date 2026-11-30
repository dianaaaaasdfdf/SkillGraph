#!/usr/bin/env python3
"""Summarize a *human-labelled* SkillGraph job-skill sample; no AWS needed.

Usage: python src/quality/summarize_manual_review.py annotated.csv
Does not estimate population-wide precision or recall.
"""
import csv
import sys
from collections import Counter, defaultdict

VALID = {'TRUE_MENTION', 'FALSE_POSITIVE', 'UNCERTAIN'}
CONTEXT = {'REQUIRED', 'PREFERRED', 'GENERAL_CONTEXT', 'UNCLEAR', 'NOT_APPLICABLE'}


def main(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit('CSV has no rows. Export the Athena sample first.')
    must_have = {'job_id', 'skill_name', 'review_stratum', 'mention_label', 'mention_context'}
    if not must_have.issubset(rows[0].keys()):
        raise SystemExit('Missing CSV columns: ' + ', '.join(sorted(must_have - set(rows[0].keys()))))
    seen = set()
    by_stratum = defaultdict(Counter)
    ctx_counts = Counter()
    unlabeled = 0
    for i, row in enumerate(rows, 2):
        key = (row['job_id'], row['skill_name'])
        if key in seen:
            raise SystemExit(f'Duplicate job-skill link on CSV line {i}: {key}')
        seen.add(key)
        label = (row.get('mention_label') or '').strip().upper()
        context = (row.get('mention_context') or '').strip().upper()
        if not label:
            unlabeled += 1
            continue
        if label not in VALID:
            raise SystemExit(f'Invalid mention_label on CSV line {i}: {label}')
        if context and context not in CONTEXT:
            raise SystemExit(f'Invalid mention_context on CSV line {i}: {context}')
        if label == 'TRUE_MENTION' and not context:
            raise SystemExit(f'mention_context required for TRUE_MENTION on line {i}')
        by_stratum[row['review_stratum']][label] += 1
        if label == 'TRUE_MENTION':
            ctx_counts[context] += 1
    print(f'Sampled links in file: {len(rows)}; labelled: {len(rows)-unlabeled}; not yet labelled: {unlabeled}')
    for group, counts in sorted(by_stratum.items()):
        tp = counts['TRUE_MENTION']; fp = counts['FALSE_POSITIVE']; unknown = counts['UNCERTAIN']
        rate = f'{tp/(tp+fp):.1%}' if tp+fp else 'not calculable'
        print(f'{group}: true={tp}, false={fp}, uncertain={unknown}, sample mention validity={rate}')
    overall = Counter()
    for counts in by_stratum.values():
        overall.update(counts)
    denom = overall['TRUE_MENTION'] + overall['FALSE_POSITIVE']
    print(f'Overall *sample* mention validity (unweighted, excluding uncertain): '
          f"{overall['TRUE_MENTION']}/{denom} = "
          f"{overall['TRUE_MENTION']/denom:.1%}" if denom else 'Overall sample validity not calculable')
    print('Context among true mentions:', dict(sorted(ctx_counts.items())))
    print('Note: The stratified sample is unweighted; do NOT call this population precision or recall.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python summarize_manual_review.py annotated.csv')
    main(sys.argv[1])
