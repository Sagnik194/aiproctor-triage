# AiProctor Triage

An evidence-first coding assessment review prototype. It compares submissions for a problem, optionally checks for identical failed-test patterns, and can ask an LLM to turn those measurements into a short reviewer brief.

**It does not determine whether a candidate cheated.** Similar code and shared test failures can happen for innocent reasons. Every output is a lead for a qualified human to review and verify.

## Why this project

Many assessment “AI detectors” guess from variable names, comments, or formatting. Those signals are weak and can unfairly flag careful human-written code. This project avoids AI-authorship scoring. It reports observable pairwise similarities and, if provided, identical failed test IDs. The optional LLM summarizes those facts and their caveats; it does not receive raw source code and must not issue a verdict.

## Features

- AST-normalized token overlap and structural similarity for Python submissions.
- Optional comparison of non-empty, identical sets of failed test IDs.
- JSON evidence output that can be reviewed or archived by a separate system.
- Optional Groq-generated reviewer brief with caveats and follow-up questions.
- Synthetic demo data only; no real student submissions are included.

## How the evidence works

The scanner normalizes variable names in parsed Python tokens, computes token-set overlap, and compares AST structure. It reports measurements rather than a “cheating probability.” If `outputs.json` is present, it reports pairs with exactly the same failed test IDs. It does not execute untrusted submissions.

These signals are **not proof**. Short programming exercises have a small number of natural solutions; copied starter code, public references, language conventions, or shared instruction can all produce overlap. Similarity thresholds should be chosen only after reviewing representative examples, including known-independent solutions.

## Requirements and install

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).


git clone https://github.com/Sagnik194/aiproctor-triage.git
cd aiproctor-triage
uv sync

Copy `.env.example` to `.env` and set `GROQ_API_KEY` only if you want the optional reviewer brief. The analysis works without an API key.

## Run the synthetic example

Print measurements as JSON:

`uv run app.py --problem-dir data/demo/two_sum`

Ask the LLM to summarize evidence for one pseudonymous candidate:

`uv run app.py --problem-dir data/demo/two_sum --candidate learner_a`

The second command sends the candidate label and evidence measurements to Groq. It does not send source code. Use pseudonymous IDs and synthetic or authorized data; never send real student identifiers or submissions to a third-party model without appropriate approval and safeguards.

## Bring your own problem

Create a directory with a `submissions` folder and one `.py` file per submission. The file name (without extension) is the pseudonymous candidate ID. Optionally include `outputs.json`:

```text
my_problem/
├── problem.md
├── outputs.json
└── submissions/
    ├── candidate_001.py
    └── candidate_002.py
```

`outputs.json` maps candidate IDs to test IDs and pass/fail booleans:

```json
{
  "candidate_001": {"basic": true, "duplicate_values": false},
  "candidate_002": {"basic": true, "duplicate_values": false}
}
```

Run `uv run app.py --problem-dir ./my_problem`. Failed test names should be stable, non-sensitive identifiers. The tool only compares the supplied result records; it does not execute code or validate the test harness.

## Output fields

- `token_similarity`: Jaccard overlap of normalized token counts, from 0 to 1.
- `structure_similarity`: similarity of Python AST serializations, from 0 to 1.
- `shared_tokens`: count of overlapping normalized tokens.
- `same_failed_outputs`: pairs with an identical, non-empty set of failed test IDs.
- Optional LLM report: summary, observations, caveats, reviewer questions, and an explicit `HUMAN REVIEW REQUIRED` marker.

No single number should be used as a decision threshold without validation. The prototype does not estimate false-positive rates, perform demographic fairness analysis, or establish ground truth.

## Responsible use and limits

- **Not an automated decision system.** Do not use its output to reject, penalize, or accuse a student. A reviewer must inspect evidence, hear the candidate’s explanation, and consider alternative explanations.
- **No AI-authorship detection.** Style-based AI detectors are excluded because they are unreliable.
- **Privacy first.** Use synthetic or pseudonymous inputs. The optional model request transmits the candidate label and derived metrics to Groq. Add consent, access controls, retention limits, and a data-processing review before any real use.
- **Not production-ready.** There is no web UI, authentication, audit log, threshold calibration, fairness study, or secure execution sandbox. Submitted code is parsed only; it is never executed.
- **Evaluation needed.** Build a consented evaluation set with known independent solutions and known copied or shared-error examples. Measure false-positive and false-negative rates before relying on any signals.

## Source note

This is a fresh implementation of an evidence-first assessment review idea, inspired by [AiProctor in Padho with Pratyush](https://github.com/perryvegehan/padho_with_pratyush_Ai_Enginner/tree/main/week5/aiproctor). It does not copy that repository’s code.
