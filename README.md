# Evidence-Based Coding Review Assistant

An evidence-first coding assessment review prototype. It compares submissions for a problem, optionally checks for identical failed-test patterns, and can ask an LLM to turn those measurements into a short reviewer brief.

**It does not determine whether a candidate cheated.** Similar code and shared test failures can happen for innocent reasons. Every output is a lead for a qualified human to review and verify.

## Features
- AST-normalized token overlap and structural similarity for Python submissions.
- Optional comparison of identical, non-empty sets of failed test IDs.
- JSON evidence output for human review.
- Optional Groq-generated reviewer brief with caveats and follow-up questions.
- Synthetic demo data only; no real student submissions are included.

## How it works
The scanner normalizes variable names in parsed Python tokens, computes token overlap, and compares AST structure. If outputs.json is present, it reports pairs with exactly the same failed test IDs. It parses submitted Python but never executes it.

These signals are not proof. Short exercises can naturally produce similar solutions; starter code, public references, language conventions, and shared instruction can also explain overlap. The tool avoids AI-authorship scoring and does not produce a cheating probability.

## Requirements
Python 3.11+, uv, and optionally a Groq API key for LLM summaries.

## Install
~~~bash
git clone https://github.com/Sagnik194/aiproctor-triage.git
cd aiproctor-triage
uv sync
~~~
Copy .env.example to .env and set GROQ_API_KEY only if you want the optional reviewer brief. Basic analysis works without an API key.

## Run the synthetic example
Print JSON evidence:
~~~bash
uv run app.py --problem-dir data/demo/two_sum
~~~
Generate a neutral brief for one pseudonymous candidate:
~~~bash
uv run app.py --problem-dir data/demo/two_sum --candidate learner_a
~~~
The second command sends the candidate label and aggregate evidence to Groq, not source code. Use synthetic or authorized inputs and pseudonymous IDs.

## Bring your own problem
Create a folder with a submissions directory and one .py file per submission. Optionally include outputs.json with stable, non-sensitive test IDs and pass/fail booleans.
~~~text
my_problem/
├── problem.md
├── outputs.json
└── submissions/
    ├── candidate_001.py
    └── candidate_002.py
~~~
Run uv run app.py --problem-dir ./my_problem. The tool compares provided test-result records; it does not run code or validate the test harness.

## Output fields
- token_similarity: overlap of normalized token counts, from 0 to 1.
- structure_similarity: similarity of Python AST serializations, from 0 to 1.
- shared_tokens: count of overlapping normalized tokens.
- same_failed_outputs: pairs with an identical, non-empty set of failed test IDs.
- Optional LLM report: summary, observations, caveats, reviewer questions, and HUMAN REVIEW REQUIRED.

## Responsible use and limits
- Do not use this tool to reject, penalize, or accuse a student. A qualified reviewer must inspect evidence, hear the candidate’s explanation, and consider alternatives.
- Do not infer AI authorship from code style.
- Use synthetic or pseudonymous inputs. The optional request sends candidate labels and derived metrics to Groq. Add consent, access controls, retention limits, and a data-processing review before using real submissions.
- This prototype has no authentication, audit log, threshold calibration, fairness study, or secure execution sandbox.
- Evaluate false positives and false negatives on a consented dataset before relying on any signal.

## Source note
A fresh implementation inspired by the [AiProctor project in Padho with Pratyush](https://github.com/perryvegehan/padho_with_pratyush_Ai_Enginner/tree/main/week5/aiproctor). It does not copy that repository’s code.
