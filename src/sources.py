"""Public course discovery. No credentials, cookies or automated login."""

import re, json, time, io, hashlib
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener, Request
from html.parser import HTMLParser
from pathlib import Path
from engine import RULES

CODES = ["ADIN%03dNABB" % n for n in (14, 12, 17, 10, 13, 15, 5, 3, 11)]
BASE = "https://www.uni-corvinus.hu/subjects/"


def allowed(url):
    u = urlsplit(url)
    return u.scheme == "https" and u.netloc in (
        "www.uni-corvinus.hu",
        "uni-corvinus.hu",
    )


class Redirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError("external redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    if not allowed(url):
        raise ValueError("unapproved host")
    with build_opener(Redirect()).open(
        Request(url, headers={"User-Agent": "SkillGraph academic syllabus check"}),
        timeout=7,
    ) as f:
        data = f.read(8000001)
        if len(data) > 8000000:
            raise ValueError("oversize")
        return data


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.text = []
        self.attrs = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a":
            self.current = [a.get("href") or "", ""]
        for k, v in attrs:
            if v and (k.startswith("data-") or k == "value") and ".pdf" in v.lower():
                self.attrs.append(v)

    def handle_data(self, d):
        self.text.append(d)
        if self.current:
            self.current[1] += d

    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            self.links.append(self.current)
            self.current = None


def candidates(url, html):
    parser = Links()
    parser.feed(html)
    links = [
        h
        for h, t in parser.links
        if re.search(r"detailed\s+course\s+syllabus\s+sheet\s+eng", t, re.I)
    ]
    urls = [
        urljoin(url, h) for h in links if h and not h.startswith(("#", "javascript:"))
    ]
    return list(dict.fromkeys(x for x in urls if allowed(x) and x != url))


def registry():
    return json.loads(Path(__file__).with_name("source_registry.json").read_text())


def extract_registered(code, body):
    from zipfile import ZipFile
    from xml.etree import ElementTree as ET
    from pypdf import PdfReader

    r = registry()[code]
    ext = Path(r["filename"]).suffix
    if len(body) > 8000000:
        raise ValueError("oversize")
    if ext == ".pdf":
        doc = PdfReader(io.BytesIO(body))
        if len(doc.pages) > 100:
            raise ValueError("too many pages")
        blocks = [" ".join((p.extract_text() or "").split()) for p in doc.pages]
        kind = "page"
    elif ext == ".docx":
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        with ZipFile(io.BytesIO(body)) as z:
            if z.getinfo("word/document.xml").file_size > 8000000:
                raise ValueError("oversize xml")
            xml = ET.fromstring(z.read("word/document.xml"))
        blocks = [
            " ".join(t.text or "" for t in p.findall(".//w:t", ns))
            for p in xml.findall(".//w:p", ns)
        ]
        kind = "paragraph"
    elif ext == ".md":
        blocks = [x for x in body.decode("utf-8-sig").splitlines() if x.strip()]
        kind = "line"
    else:
        raise ValueError("format")
    text = " ".join(blocks)
    digest = hashlib.sha256(body).hexdigest()
    normalize = lambda v: re.sub(r"[^a-z0-9]+", " ", v.casefold()).strip()
    title = normalize(r["course_name"]).split(" project course")[0]
    if len(text) < 300 or not (
        digest == r["original_sha256"]
        or code in text.upper()
        or title in normalize(text)
    ):
        raise ValueError("document identity not confirmed")
    hits = []
    for rule in RULES:
        for i, block in enumerate(blocks, 1):
            m = re.search(rule["regex"], block, re.I)
            if m:
                hits.append(
                    dict(
                        skill=rule["name"],
                        page=i if kind == "page" else None,
                        location_type=kind,
                        location_number=i,
                        excerpt=block[max(0, m.start() - 80) : m.end() + 80],
                    )
                )
                break
    return dict(
        code=code,
        sha256=digest,
        hits=hits,
        status="review",
        source_type="private_document",
        document_type=r["source_type"],
        filename=r["filename"],
    )


def extract_pdf(code, body):
    from pypdf import PdfReader

    if not body.startswith(b"%PDF-"):
        raise ValueError("not pdf")
    doc = PdfReader(io.BytesIO(body))
    if len(doc.pages) > 50:
        raise ValueError("large document")
    pages = [" ".join((p.extract_text() or "").split()) for p in doc.pages]
    text = " ".join(pages)
    if (
        code not in text.upper()
        or len(text) < 300
        or not re.search(r"course|syllabus|learning outcomes", text, re.I)
    ):
        raise ValueError("course or text not verified")
    hits = []
    for rule in RULES:
        for i, page in enumerate(pages, 1):
            m = re.search(rule["regex"], page, re.I)
            if m:
                hits.append(
                    dict(
                        skill=rule["name"],
                        page=i,
                        excerpt=page[max(0, m.start() - 80) : m.end() + 80],
                    )
                )
                break
    return dict(
        code=code,
        sha256=hashlib.sha256(body).hexdigest(),
        hits=hits,
        periods=sorted(set(re.findall(r"20[12]\d[/–-](?:20)?\d\d", text))),
        status="review",
    )


def discover(code, save=None):
    url = BASE + code + "/?lang=en"
    pins = json.loads(Path(__file__).with_name("public_urls.json").read_text())
    row = dict(code=code, status="page_unavailable")
    try:
        if code in pins:
            urls = [pins[code]]
        else:
            html = fetch(url).decode("utf8", "replace")
            if code not in html.upper():
                return dict(row, status="course_unconfirmed")
            urls = candidates(url, html)
    except Exception as e:
        return dict(row, reason=type(e).__name__)
    row.update(
        status="syllabus_link_unavailable" if not urls else "pdf_unconfirmed",
        links=len(urls),
    )
    for link in urls[:2]:
        try:
            body = fetch(link)
            out = extract_pdf(code, body)
        except Exception as e:
            row["reason"] = type(e).__name__
            continue
        if save:
            save(out, body)
        return dict(out, source=link)
    return row


def scan(save=None):
    rows = []
    for code in CODES:
        rows.append(discover(code, save))
        time.sleep(1)
    return rows


def enrich(s3, bucket, root, put, path, evidence, meta):
    def save(row, body):
        key = (
            root
            + "document-versions/"
            + row["code"]
            + "/"
            + row["sha256"]
            + Path(row.get("filename", "source.pdf")).suffix
        )
        try:
            put(key, body)
        except Exception as exc:
            if (
                getattr(exc, "response", {}).get("Error", {}).get("Code")
                != "PreconditionFailed"
            ):
                raise
            row["version"] = "seen_before"
        else:
            row["version"] = "first_seen"

    rows = scan(save)
    found = {row["code"] for row in rows if row["status"] == "review"}
    prefix = root + "syllabus-documents/"
    names = {r["filename"]: code for code, r in registry().items()}
    public_status = {row["code"]: row["status"] for row in rows}
    for page in s3.get_paginator("list_objects_v2").paginate(
        Bucket=bucket, Prefix=prefix
    ):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            code = names.get(key[len(prefix) :])
            if not code or code in found or obj.get("Size", 0) > 8000000:
                continue
            raw = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
            try:
                item = extract_registered(code, raw)
            except Exception:
                for row in rows:
                    if row["code"] == code:
                        row["private_document_status"] = "rejected"
                continue
            save(item, raw)
            item["source"] = "s3://" + bucket + "/" + key
            item["public_status"] = public_status[code]
            rows = [row for row in rows if row["code"] != code] + [item]
            found.add(code)
    put(path + "sources.json", rows)
    good = [x for x in rows if x["status"] == "review"]
    meta.update(
        public_pdfs=sum(x.get("source_type") != "private_document" for x in good),
        private_documents=sum(x.get("source_type") == "private_document" for x in good),
        sources_checked=len(rows),
        source_status=(
            "complete"
            if len(good) == len(CODES)
            else "partial" if good else "unavailable"
        ),
    )
    approved = []
    for page in s3.get_paginator("list_objects_v2").paginate(
        Bucket=bucket, Prefix=root + "approved/"
    ):
        for item in page.get("Contents", []):
            key = item["Key"]
            if not key.endswith(".json"):
                continue
            approval = json.load(s3.get_object(Bucket=bucket, Key=key)["Body"])
            for row in good:
                if (
                    row["code"] != approval["code"]
                    or row["sha256"] != approval["sha256"]
                ):
                    continue
                for hit in row["hits"]:
                    if hit["skill"] in approval["skills"]:
                        approved.append(
                            dict(
                                course_id=row["code"],
                                skill_phrase=hit["skill"],
                                evidence_source=row["source"],
                                evidence_page=hit["page"],
                                evidence_section=str(
                                    hit.get("location_number") or hit.get("page")
                                ),
                                include_for_coverage=True,
                                sha256=row["sha256"],
                            )
                        )
    put(path + "approved.json", approved)
    evidence.extend(approved)
    meta["approved_added"] = len(approved)
    return {hit["skill"] for row in good for hit in row["hits"]}


if __name__ == "__main__":
    import sys

    if "--local" in sys.argv:
        for code, r in registry().items():
            try:
                item = extract_registered(
                    code,
                    (
                        Path(__file__).parent / "registered_documents" / r["filename"]
                    ).read_bytes(),
                )
                print(
                    code,
                    item["document_type"],
                    "OK",
                    len(item["hits"]),
                    "detected skill mentions",
                )
            except Exception as e:
                print(code, "FAILED", type(e).__name__, str(e))
    else:
        for r in scan():
            print(
                r["code"],
                r["status"],
                r.get("reason", ""),
                r.get("periods", []),
                "skill candidates",
                len(r.get("hits", [])),
            )
