import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ats_resume_studio import (  # noqa: E402
    render_markdown_report,
    report_to_json,
    score_resume,
)
from ats_resume_studio.sample_data import (  # noqa: E402
    SAMPLE_JOB_DESCRIPTION,
    SAMPLE_RESUME,
)


class TestAtsResumeStudio(unittest.TestCase):
    def test_scores_sample_resume_and_identifies_gaps(self):
        report = score_resume(SAMPLE_RESUME, SAMPLE_JOB_DESCRIPTION)
        self.assertGreaterEqual(report.overall_score, 50)
        self.assertLessEqual(report.overall_score, 100)
        self.assertIn("flutter", report.matched_keywords)
        self.assertIn("kubernetes", report.missing_keywords)
        self.assertIn("graphql", report.missing_keywords)

    def test_bullet_optimizer_flags_unquantified_bullet(self):
        report = score_resume(SAMPLE_RESUME, SAMPLE_JOB_DESCRIPTION)
        weak = [b for b in report.bullet_tips if not b.has_metric]
        self.assertGreaterEqual(len(weak), 1)
        self.assertIn("measurable outcome", weak[0].suggestion.lower())

    def test_markdown_and_json_export(self):
        report = score_resume(SAMPLE_RESUME, SAMPLE_JOB_DESCRIPTION)
        md = render_markdown_report(report)
        self.assertIn("# ATS Resume Studio Report", md)
        parsed = json.loads(report_to_json(report))
        self.assertEqual(parsed["overall_score"], report.overall_score)


if __name__ == "__main__":
    unittest.main()
