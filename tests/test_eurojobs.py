import unittest
from eurojobs import fetch_pages, prepare, analyse
from analytics import stats


class Test(unittest.TestCase):
    def test_mapping_dedup(self):
        a = {
            "id": "1",
            "title": "Junior Data Analyst",
            "company_name": "A",
            "location": "Budapest",
            "country": "HU",
            "seniority": "junior",
            "skills": ["spark", "python", "gcp", "python", "unknown"],
        }
        b = {"id": "2", "title": "Project Manager", "skills": ["sql"]}
        r = [
            {"search": "data analyst", "response": {"data": [a, b]}},
            {"search": "data engineer", "response": {"data": [a]}},
        ]
        jobs, links, q = prepare(r, [])
        self.assertEqual(
            (
                q["input_rows"],
                q["unique_records"],
                q["duplicates"],
                q["candidates"],
                q["canonical_skill_links"],
            ),
            (3, 2, 1, 1, 3),
        )
        self.assertEqual(
            {x["skill_name"] for x in links}, {"Apache Spark", "Python", "Google Cloud"}
        )
        out = analyse(
            [],
            {"skill_demand": []},
            jobs,
            links,
            [],
            q,
            r,
            [],
            {(x["job_id"], x["skill_name"]) for x in links},
        )
        self.assertEqual(
            (
                out["status"],
                out["explicit_early_career_count"],
                out["eu_country_count"],
            ),
            ("complete", 1, 1),
        )

    def test_partial(self):
        def fetch(url):
            if "engineer" in url:
                raise RuntimeError("unavailable")
            return {"data": []}

        p, e = fetch_pages(fetch=fetch, sleep=lambda x: None)
        self.assertEqual((len(p), len(e)), (2, 1))


if __name__ == "__main__":
    unittest.main()
