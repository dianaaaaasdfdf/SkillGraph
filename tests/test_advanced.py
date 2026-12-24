import unittest, json
from segments import segment_analysis, location_signal, title_segment
from reporting import dashboard
from analytics import stats
from decision import optimize


class Tests(unittest.TestCase):
    def test_geo(self):
        self.assertEqual(location_signal("London"), "UK cue")
        self.assertEqual(location_signal("Berlin, Germany"), "EU cue")
        self.assertEqual(location_signal("Remote job"), "Unknown/remote")
        self.assertEqual(location_signal("Bern, Schweiz"), "Swiss cue")
        self.assertEqual(location_signal("Berlin / London"), "Mixed location cues")

    def test_cohorts_dashboard(self):
        jobs = [
            {
                "job_id": "a",
                "title": "Junior data analyst",
                "location": "Budapest",
                "candidate_flag": True,
            },
            {
                "job_id": "b",
                "title": "Senior data engineer",
                "location": "London",
                "candidate_flag": True,
            },
            {
                "job_id": "c",
                "title": "Data scientist",
                "location": "Unknown",
                "candidate_flag": True,
            },
        ]
        links = [
            {"job_id": "a", "skill_name": "SQL"},
            {"job_id": "b", "skill_name": "dbt"},
        ]
        c = [{"course_id": "s", "skill_name": "SQL"}]
        out = segment_analysis(jobs, links, c)
        self.assertEqual([x["advertisements"] for x in out["cohorts"]], [3, 2, 1, 1])
        self.assertIsNone(out["cohorts"][2]["data"]["workshop_scenarios"][0]["best"])
        r = dict(
            analytics=stats(jobs, links, c, optimize([("b", "dbt")])),
            segments=out,
            start="2026-01-01T00:00:00+00:00",
            finished="2026-01-01T00:00:05+00:00",
            trigger="manual",
            unique=3,
        )
        h = dashboard(r).decode()
        self.assertIn("SkillGraph", h)
        self.assertIn("Explicit entry-level", h)


if __name__ == "__main__":
    unittest.main()
