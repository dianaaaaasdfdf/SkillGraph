"""Read UTF-8 course text from the pilot inbox and record reviewable excerpts."""

import re, hashlib
from engine import RULES


def screen(s3, bucket, prefix, evidence):
    ids = {e["course_id"] for e in evidence}
    proposals = []
    for page in s3.get_paginator("list_objects_v2").paginate(
        Bucket=bucket, Prefix=prefix
    ):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            if key == prefix:
                continue
            code = key[len(prefix) :].removesuffix(".txt")
            if code not in ids or not key.endswith(".txt") or obj["Size"] > 2000000:
                proposals.append(dict(key=key, status="check_filename_or_format"))
                continue
            body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
            text = " ".join(body.decode("utf-8-sig").split())
            hits = []
            for rule in RULES:
                hit = re.search(rule["regex"], text, re.I)
                if hit:
                    hits.append(
                        dict(
                            skill=rule["name"],
                            excerpt=text[max(0, hit.start() - 75) : hit.end() + 75],
                        )
                    )
            proposals.append(
                dict(
                    key=key,
                    status="requires_review",
                    sha256=hashlib.sha256(body).hexdigest(),
                    hits=hits,
                )
            )
    return proposals
