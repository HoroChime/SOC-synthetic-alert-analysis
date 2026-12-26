#!/usr/bin/env python3
"""Run validation cases and write observed results to evidence/. Run from anywhere."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = [
    # id, name, input, expected exit code, expected text in console output, description
    ("T01", "Normal input", "data/working/practice-data-working.csv", 0, ["valid=24 rejected=0"],
     "exit 0; 24 valid, 0 rejected"),
    ("T02", "Missing or empty input", "tests/inputs/empty.csv", 1, ["input file is empty"],
     "exit 1; 'input file is empty'; no output written"),
    ("T03", "Constraint violation", "tests/inputs/constraint_violation.csv", 2,
     ["valid=1 rejected=2", "invalid severity: critical", "duplicate alert_id: TEST-0001"],
     "exit 2; 1 valid; bad severity and duplicate ID rejected"),
    ("T04", "Missing field value", "tests/inputs/missing_value.csv", 2,
     ["valid=1 rejected=1", "missing asset"], "exit 2; row rejected, value not filled in"),
    ("T05", "Header only", "tests/inputs/header_only.csv", 1, ["no records"],
     "exit 1; 'no records'; no output written"),
    ("T06", "Input file not found", "tests/inputs/does_not_exist.csv", 1, ["not found"],
     "exit 1; 'not found'; no output written"),
]


def main():
    evidence = ROOT / "evidence"
    evidence.mkdir(exist_ok=True)
    results = []
    for test_id, name, source, code, needles, expected in CASES:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            run = subprocess.run(
                [sys.executable, "src/analyze_alerts.py", source, "--out", str(out)],
                cwd=ROOT, capture_output=True, text=True)
            console = run.stdout + run.stderr
            files = sorted(p.name for p in out.glob("*")) if out.exists() else []
        passed = run.returncode == code and all(n in console for n in needles)
        if code == 1:
            passed = passed and not files
        log = f"evidence/{test_id}.log"
        (ROOT / log).write_text(
            f"$ python src/analyze_alerts.py {source} --out <temp>\n{console}"
            f"exit_code={run.returncode}\nfiles_written={files}\n", encoding="utf-8")
        observed = f"exit {run.returncode}; {' / '.join(console.strip().splitlines())}; {len(files)} files"
        results.append({"test_id": test_id, "test_case": name, "expected": expected,
                        "observed": observed, "pass_fail": "PASS" if passed else "FAIL",
                        "evidence": log})
        print(test_id, "PASS" if passed else "FAIL", name)
    with (evidence / "validation-template.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    return 0 if all(r["pass_fail"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
