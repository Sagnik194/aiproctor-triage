"""Evidence-first assessment triage. Similarity is a lead for a human, never a verdict."""
import argparse
import ast
import json
import os
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

TOKEN = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|\d+|[^\s\w]", re.ASCII)


def normalized_tokens(source: str) -> list[str]:
    """Parse Python, remove comments, normalize variable references and literals."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return TOKEN.findall(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            node.id = "ID"
        elif isinstance(node, ast.arg):
            node.arg = "ARG"
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                node.value = "STR"
            elif isinstance(node.value, (int, float)):
                node.value = "NUM"
    return TOKEN.findall(ast.unparse(tree))


def shape(source: str) -> str:
    try:
        return ast.dump(ast.parse(source), annotate_fields=False, include_attributes=False)
    except SyntaxError:
        return " ".join(TOKEN.findall(source))


def compare(source_a: str, source_b: str) -> dict:
    a, b = Counter(normalized_tokens(source_a)), Counter(normalized_tokens(source_b))
    shared = sum((a & b).values())
    union = sum((a | b).values())
    return {"token_similarity": round(shared / union, 3) if union else 0.0,
            "structure_similarity": round(SequenceMatcher(None, shape(source_a), shape(source_b)).ratio(), 3),
            "shared_tokens": shared}


def failed_test_matches(outputs: dict[str, dict[str, bool]]) -> list[dict]:
    failed = {name: tuple(sorted(test for test, passed in result.items() if not passed))
              for name, result in outputs.items()}
    names = sorted(failed)
    return [{"left": left, "right": right, "same_failed_tests": list(failed[left])}
            for i, left in enumerate(names) for right in names[i + 1:]
            if failed[left] and failed[left] == failed[right]]


def scan(problem_dir: Path) -> dict:
    files = sorted((problem_dir / "submissions").glob("*.py"))
    submissions = {path.stem: path.read_text(encoding="utf-8") for path in files}
    if len(submissions) < 2:
        raise SystemExit("Provide at least two Python files in submissions/")
    names = sorted(submissions)
    pairs = [{"left": left, "right": right, **compare(submissions[left], submissions[right])}
             for i, left in enumerate(names) for right in names[i + 1:]]
    pairs.sort(key=lambda row: (row["token_similarity"], row["structure_similarity"]), reverse=True)
    output_path = problem_dir / "outputs.json"
    outputs = json.loads(output_path.read_text(encoding="utf-8")) if output_path.exists() else {}
    return {"problem": problem_dir.name, "submission_count": len(submissions),
            "similarity_pairs": pairs, "same_failed_outputs": failed_test_matches(outputs)}


def reviewer_brief(candidate: str, evidence: dict) -> dict:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise SystemExit("Set GROQ_API_KEY to enable the optional LLM reviewer brief")
    from groq import Groq
    payload = {"candidate_label": candidate, "evidence": evidence}
    response = Groq(api_key=key).chat.completions.create(
        model=os.getenv("AIPROCTOR_MODEL", "openai/gpt-oss-20b"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": (
                "Write a neutral evidence brief for a human reviewer of a coding assessment. "
                "Never decide or imply whether someone cheated. Similarity and shared wrong "
                "outputs are not proof: common exercises, starter code, references, and shared "
                "instruction can explain overlap. Do not infer AI authorship from code style. "
                "Use only supplied measurements. Return JSON keys summary, observations, caveats, "
                "reviewer_questions. Keep questions general; do not invent code details.")},
            {"role": "user", "content": json.dumps(payload)},
        ],
    )
    report = json.loads(response.choices[0].message.content or "{}")
    report["decision"] = "HUMAN REVIEW REQUIRED"
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare submissions and prepare human-review evidence")
    parser.add_argument("--problem-dir", type=Path, default=Path("data/demo/two_sum"))
    parser.add_argument("--candidate", help="pseudonymous candidate label; generates an optional LLM brief")
    args = parser.parse_args()
    evidence = scan(args.problem_dir)
    output = reviewer_brief(args.candidate, evidence) if args.candidate else evidence
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
