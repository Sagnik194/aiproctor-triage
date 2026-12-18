# Evidence-Based Coding Review Assistant

A Python tool for comparing coding-assessment submissions and preparing evidence for human review. It calculates normalized token and AST similarity, and can compare supplied failed-test records. It never executes submitted code.

## Features
- Pairwise token and structure similarity for Python files.
- Optional matching of identical failed test IDs from supplied JSON.
- Optional Groq-generated neutral reviewer brief.
- Synthetic example; results are leads for a human reviewer, never a misconduct verdict.

## Setup
Requires Python 3.11+.

```bash
git clone https://github.com/Sagnik194/aiproctor-triage.git
cd aiproctor-triage
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

The existing analyzer is at `app.py/app.py`. From the repository root, run:

```bash
python app.py/app.py --problem-dir data/demo/two_sum
```

For an optional LLM brief, set `GROQ_API_KEY` and run:

```bash
python app.py/app.py --problem-dir data/demo/two_sum --candidate learner_a
```

## Input format
Provide a problem directory with `submissions/*.py`. Optionally include `outputs.json` mapping pseudonymous submission names to test IDs and pass/fail booleans. This tool does not execute submissions or validate the test harness.

## Limits and responsible use
Similarity and shared failures are not proof of misconduct; common exercises, starter code, references, and shared instruction can explain overlap. Do not infer AI authorship from style or use this tool to automatically penalize candidates. Use synthetic or authorized, pseudonymous data and require qualified human review. The prototype has no authentication, audit trail, calibration, or fairness evaluation.
