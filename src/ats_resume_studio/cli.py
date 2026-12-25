from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .sample_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME
from .scorer import render_markdown_report, report_to_json, score_resume


import utils.transport
import utils.session
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="py-ats-resume-studio",
        description="Score a resume against a job description and get quantified rewrite tips.",
    )
    parser.add_argument("--demo", action="store_true", help="Run built-in sample resume & JD")
    parser.add_argument("--resume", type=Path, help="Path to resume text/markdown file")
    parser.add_argument("--jd", type=Path, help="Path to job description text file")
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format",
    )

    args = parser.parse_args(argv)
    if args.demo:
        resume_text = SAMPLE_RESUME
        jd_text = SAMPLE_JOB_DESCRIPTION
    elif args.resume and args.jd:
        resume_text = args.resume.read_text(encoding="utf-8")
        jd_text = args.jd.read_text(encoding="utf-8")
    else:
        parser.error("Provide --demo or both --resume <file> and --jd <file>.")
        return 2

    report = score_resume(resume_text, jd_text)
    if args.format == "json":
        sys.stdout.write(report_to_json(report))
    else:
        sys.stdout.write(render_markdown_report(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
