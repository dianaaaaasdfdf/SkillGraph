import unittest, sys, types, json, io
from unittest.mock import patch
import pipeline as p
from decision import optimize, options


class Tests(unittest.TestCase):
    def test_dedup(self):
        a = dict(title="Data Scientist", description="SQL", slug="1")
        jobs, c = p.clean([a, a, {}, None])
        self.assertEqual((len(jobs), c["duplicates"], c["rejected"]), (1, 1, 2))

    def test_no_gain(self):
        self.assertIsNone(optimize([])[0]["best"])

    def test_overlap(self):
        self.assertEqual(len(list(options())), 21)
        r = optimize(
            [
                ("a", "Docker"),
                ("a", "Docker"),
                ("a", "Git"),
                ("b", "Terraform"),
                ("c", "PyTorch"),
            ]
        )[-2]
        self.assertEqual(
            (r["best"]["jobs"], r["best"]["links"], r["net_jobs_vs_best_single"]),
            (3, 4, 1),
        )

    def test_budget(self):
        r = optimize([("a", "Azure"), ("b", "dbt")])
        self.assertEqual([x["best"]["jobs"] for x in r[::2]], [1, 1, 1, 1, 2, 2])

    def test_course(self):
        ref = [
            dict(preferredLabel=r["esco"], conceptUri=r["esco"])
            for r in p.engine.RULES
            if r["esco"]
        ]
        e = [
            dict(skill_phrase="dbt", include_for_coverage=True, course_id="X"),
            dict(skill_phrase="Git", include_for_coverage=False, course_id="Y"),
        ]
        self.assertEqual(
            [x["skill_name"] for x in p.engine.extract([], e, ref)[1]], ["dbt"]
        )

    def test_failure_isolation(self):
        saved = {"previous/success.json": b"old"}
        fake = types.SimpleNamespace(
            put_object=lambda **k: saved.update({k["Key"]: k["Body"]})
        )
        with patch.dict(
            sys.modules, {"boto3": types.SimpleNamespace(client=lambda n: fake)}
        ):
            with self.assertRaises(ValueError):
                p.handler(
                    {"test_failure": True}, types.SimpleNamespace(aws_request_id="abc")
                )
        self.assertEqual(saved["previous/success.json"], b"old")
        self.assertIn(p.ROOT + "runs/abc/failure.json", saved)
        self.assertNotIn(p.ROOT + "runs/abc/success.json", saved)

    def test_inbox(self):
        fake = types.SimpleNamespace(
            get_paginator=lambda n: types.SimpleNamespace(
                paginate=lambda **k: [
                    {"Contents": [{"Key": "inbox/X.txt", "Size": 15}]}
                ]
            ),
            get_object=lambda **k: {"Body": io.BytesIO(b"Practice dbt")},
        )
        old = [dict(course_id="X")]
        self.assertEqual(
            p.screen(fake, "b", "inbox/", old)[0]["hits"][0]["skill"], "dbt"
        )
        self.assertEqual(old, [dict(course_id="X")])

    def test_discovery(self):
        import sources

        html = '<a href="/abc">Detailed Course Syllabus Sheet ENG</a><a href="https://other.invalid/example.pdf">ext</a>'
        self.assertEqual(
            sources.candidates(sources.BASE, html), ["https://www.uni-corvinus.hu/abc"]
        )

    def test_wrong_document(self):
        import sources

        with self.assertRaises(ValueError):
            sources.extract_pdf("ADIN005NABB", b"<html>Sign in</html>")

    def test_approval(self):
        import sources

        def run(digest):
            rows = [
                dict(
                    code="ADIN005NABB",
                    sha256="current",
                    status="review",
                    source="public",
                    hits=[dict(skill="dbt", page=3)],
                )
            ]
            fake = types.SimpleNamespace(
                get_paginator=lambda n: types.SimpleNamespace(
                    paginate=lambda **k: [{"Contents": [{"Key": "approved/test.json"}]}]
                ),
                get_object=lambda **k: {
                    "Body": io.BytesIO(
                        json.dumps(
                            dict(code="ADIN005NABB", skills=["dbt"], sha256=digest)
                        ).encode()
                    )
                },
            )
            evidence = []
            with patch.object(sources, "scan", return_value=rows):
                sources.enrich(fake, "b", "", lambda *args: None, "", evidence, {})
            return len(evidence)

        self.assertEqual((run("previous"), run("current")), (0, 1))

    def test_analytics(self):
        from analytics import stats, change

        j = [
            dict(job_id="a", candidate_flag=True),
            dict(job_id="b", candidate_flag=True),
        ]
        links = [dict(job_id="a", skill_name="dbt"), dict(job_id="a", skill_name="SQL")]
        c = [dict(course_id="x", skill_name="SQL")]
        r = stats(j, links, c, [])
        self.assertEqual(
            (
                r["technology_review_pct"],
                r["detection_pct"],
                r["cooccurrence"][0]["jaccard_pct"],
            ),
            (50.0, 50.0, 100.0),
        )
        self.assertEqual(change(r, r)[0]["change_pp"], 0)


if __name__ == "__main__":
    unittest.main()
