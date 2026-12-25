from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import re

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "of", "on", "or", "our", "that", "the", "to", "will", "with",
    "you", "your", "we", "their", "this", "using", "work", "team", "years", "year",
    "experience", "strong", "ability", "build", "role", "looking", "across", "high",
}

REQUIRED_SECTIONS = ("summary", "experience", "skills", "education", "projects")

STRONG_ACTION_VERBS = {
    "architected",
    "automated",
    "built",
    "delivered",
    "designed",
    "engineered",
    "improved",
    "increased",
    "launched",
    "led",
    "optimized",
    "reduced",
    "scaled",
    "shipped",
}

TOKEN_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9+.#-]*")
METRIC_RE = re.compile(r"(\d+(?:\.\d+)?\s*(?:%|x|\+|ms|s|k|m|b)\b|\$\d+[\d,]*|\b\d{2,}\b)", re.I)


@dataclass(frozen=True)
class BulletTip:
    original: str
    has_metric: bool
    has_action_verb: bool
    suggestion: str


@dataclass(frozen=True)
class AtsReport:
    overall_score: int
    keyword_score: int
    section_score: int
    impact_score: int
    matched_keywords: list[str]
    missing_keywords: list[str]
    present_sections: list[str]
    missing_sections: list[str]
    bullet_tips: list[BulletTip]


def extract_keywords(text: str, limit: int = 25) -> list[str]:
    counts: dict[str, int] = {}
    for raw in TOKEN_RE.findall(text.lower()):
        cleaned = raw.strip(".-")
        if len(cleaned) < 2 or cleaned in STOPWORDS or cleaned.isdigit():
            continue
        counts[cleaned] = counts.get(cleaned, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [word for word, _ in ranked[:limit]]


def extract_bullets(resume_text: str) -> list[str]:
    bullets: list[str] = []
    for line in resume_text.splitlines():
        stripped = line.strip()
        if stripped.startswith(("-", "•", "*")) and len(stripped) > 8:
            bullets.append(stripped.lstrip("-•* ").strip())
    return bullets


def score_resume(resume_text: str, job_description: str) -> AtsReport:
    jd_keywords = extract_keywords(job_description, limit=24)
    resume_lower = resume_text.lower()
    resume_tokens = {
        tok.strip(".-") for tok in TOKEN_RE.findall(resume_lower) if len(tok) >= 2
    }

    matched = [kw for kw in jd_keywords if kw in resume_tokens or kw in resume_lower]
    missing = [kw for kw in jd_keywords if kw not in matched]

    keyword_score = (
        round((len(matched) / len(jd_keywords)) * 100) if jd_keywords else 100
    )

    present_sections = [s for s in REQUIRED_SECTIONS if s in resume_lower]
    missing_sections = [s for s in REQUIRED_SECTIONS if s not in resume_lower]
    section_score = round((len(present_sections) / len(REQUIRED_SECTIONS)) * 100)

    bullets = extract_bullets(resume_text)
    bullet_tips: list[BulletTip] = []
    impact_hits = 0

    for bullet in bullets:
        first_word = bullet.split()[0].lower().strip(",.:;")
        has_metric = bool(METRIC_RE.search(bullet))
        has_verb = first_word in STRONG_ACTION_VERBS
        if has_metric:
            impact_hits += 1

        if not has_metric and not has_verb:
            tip = "Start with a strong action verb (e.g., Shipped, Architected, Reduced) and add a measurable outcome (%, $, ms, or user count)."
        elif not has_metric:
            tip = "Good action verb — quantify the result with a concrete metric (e.g., 'reducing latency by 35%' or 'serving 50K+ users')."
        elif not has_verb:
            tip = "Great metric — open the bullet with a strong action verb to boost recruiter scan speed."
        else:
            tip = "Strong quantified impact bullet!"

        bullet_tips.append(
            BulletTip(
                original=bullet,
                has_metric=has_metric,
                has_action_verb=has_verb,
                suggestion=tip,
            )
        )

    impact_score = round((impact_hits / len(bullets)) * 100) if bullets else 0
    overall_score = max(
        0,
        min(
            100,
            round(keyword_score * 0.55 + impact_score * 0.25 + section_score * 0.20),
        ),
    )

    return AtsReport(
        overall_score=overall_score,
        keyword_score=keyword_score,
        section_score=section_score,
        impact_score=impact_score,
        matched_keywords=matched,
        missing_keywords=missing,
        present_sections=present_sections,
        missing_sections=missing_sections,
        bullet_tips=bullet_tips,
    )


def render_markdown_report(report: AtsReport) -> str:
    lines = [
        "# ATS Resume Studio Report",
        "",
        f"- **Overall ATS Score:** **{report.overall_score} / 100**",
        f"- **Keyword Match:** {report.keyword_score} / 100",
        f"- **Quantified Impact:** {report.impact_score} / 100",
        f"- **Section Completeness:** {report.section_score} / 100",
        "",
        f"## Matched Keywords ({len(report.matched_keywords)})",
        ", ".join(f"`{kw}`" for kw in report.matched_keywords) or "_None_",
        "",
        f"## Missing Keywords ({len(report.missing_keywords)})",
        ", ".join(f"`{kw}`" for kw in report.missing_keywords) or "_None — great match!_",
        "",
        "## Bullet Optimization Tips",
    ]
    for tip in report.bullet_tips:
        status = "OK" if tip.has_metric and tip.has_action_verb else "IMPROVE"
        lines.append(f"- **[{status}]** {tip.original}\n  - _{tip.suggestion}_")
    return "\n".join(lines).strip() + "\n"


def report_to_json(report: AtsReport) -> str:
    return json.dumps(asdict(report), indent=2) + "\n"
