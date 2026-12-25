# py-ats-resume-studio

[![CI](https://github.com/MIshaqButt/py-ats-resume-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/MIshaqButt/py-ats-resume-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0EA5E9.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB.svg)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-0-10B981.svg)](pyproject.toml)

Open-source **ATS Resume Scorer & Quantified Bullet Optimizer** comparing CVs against job descriptions with **zero external dependencies**, a **Python 3.10+ CLI**, and a **single-file dark-mode studio UI** (`ui/index.html`).

> **Day 14/14 — Grand Finale** of the [Multi-Language Open-Source Shipping Sprint](https://mishaqbutt-portfolio.vercel.app) by [@MIshaqButt](https://github.com/MIshaqButt).

---

## Architecture

```mermaid
flowchart LR
    CV["Resume Text / Markdown"] --> S["ATS Scoring Engine"]
    JD["Job Description"] --> S
    S --> KW["Keyword Match (55%)<br/>Matched vs Missing"]
    S --> IM["Quantified Impact (25%)<br/>Metrics + Action Verbs"]
    S --> SC["Section Check (20%)<br/>Summary/Exp/Skills/Edu/Projects"]
    KW --> OUT["0–100 Score + Rewrite Tips<br/>(Markdown / JSON / Studio UI)"]
    IM --> OUT
    SC --> OUT
```

---

## Quick Start

```bash
git clone https://github.com/MIshaqButt/py-ats-resume-studio.git
cd py-ats-resume-studio

# Run demo ATS analysis immediately
PYTHONPATH=src python3 -m ats_resume_studio.cli --demo

# Score your own resume against any job description
PYTHONPATH=src python3 -m ats_resume_studio.cli --resume my_cv.md --jd job.txt

# Or open the interactive dark-mode Studio UI directly
open ui/index.html
```

---

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © [Muhammad Ishaq Butt](https://mishaqbutt-portfolio.vercel.app)
