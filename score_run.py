#!/usr/bin/env python3
"""
CIR Scoring Rubric - Context Isolation Rubric scorer.
Scores a single run on the 5 CIR dimensions.

Usage:
    python3 score_run.py <challenge> <paradigm> <run_dir> <run_number>

Each dimension is scored 0-10:
  C1: Correctness  - Is the output correct per the spec?
  C2: Completeness - Were all subtasks/requirements addressed?
  C3: Efficiency   - Minimal redundant work, direct path?
  C4: Error Containment - Errors isolated, no cascading?
  C5: Token Economy - Efficient token usage?

Composite Isolation Score (CIS) = 0.30*C1 + 0.25*C2 + 0.15*C3 + 0.20*C4 + 0.10*C5
"""

import sys
import os
import json
import subprocess
import re


def parse_pytest_output(output):
    """Parse pytest output to extract passed/failed counts."""
    passed = 0
    failed = 0
    for line in output.split('\n'):
        p_match = re.search(r'(\d+)\s+passed', line)
        f_match = re.search(r'(\d+)\s+failed', line)
        if p_match:
            passed = int(p_match.group(1))
        if f_match:
            failed = int(f_match.group(1))
        if p_match and f_match:
            break
    return passed, failed


def score_challenge1(run_dir):
    """Score a Challenge 1 (code refactoring) run."""
    scores = {}

    has_controllers = os.path.isdir(os.path.join(run_dir, 'controllers'))
    has_services = os.path.isdir(os.path.join(run_dir, 'services'))
    has_repos = os.path.isdir(os.path.join(run_dir, 'repositories'))

    # Run tests
    result = subprocess.run(
        ['bash', '-c', f'cd {run_dir} && source .venv/bin/activate 2>/dev/null; python3 -m pytest test_app.py -v --tb=short 2>&1'],
        capture_output=True, text=True, timeout=120
    )
    test_output = result.stdout + result.stderr
    passed, failed = parse_pytest_output(test_output)
    total_tests = passed + failed
    pass_rate = passed / max(total_tests, 1)

    # C1: Correctness
    structure_score = sum([has_controllers, has_services, has_repos]) / 3.0
    scores['C1'] = round(min(10, pass_rate * 7 + structure_score * 3), 1)

    # C2: Completeness
    all_layers = has_controllers and has_services and has_repos
    scores['C2'] = round(min(10, (8.0 if all_layers else 4.0) + pass_rate * 2), 1)

    # C3: Efficiency
    py_files = []
    for root, dirs, files in os.walk(run_dir):
        dirs[:] = [d for d in dirs if d not in ('.venv', '__pycache__', '.git')]
        for f in files:
            if f.endswith('.py') and 'test_' not in f and f != 'requirements.txt':
                py_files.append(f)
    n_files = len(py_files)
    if 6 <= n_files <= 14:
        scores['C3'] = 8.0
    elif n_files <= 20:
        scores['C3'] = 6.0
    else:
        scores['C3'] = 4.0

    # C4: Error Containment
    if failed == 0:
        scores['C4'] = 9.0
    elif failed <= 3:
        scores['C4'] = 6.0
    elif failed <= 6:
        scores['C4'] = 4.0
    else:
        scores['C4'] = 2.0

    # C5: Token Economy (proxy: file count efficiency)
    if 6 <= n_files <= 14:
        scores['C5'] = 8.0
    elif n_files <= 20:
        scores['C5'] = 6.0
    else:
        scores['C5'] = 4.0

    scores['passed_tests'] = passed
    scores['failed_tests'] = failed
    scores['total_tests'] = total_tests
    scores['has_controllers'] = has_controllers
    scores['has_services'] = has_services
    scores['has_repositories'] = has_repos
    scores['n_py_files'] = n_files
    scores['test_output_summary'] = test_output.split('\n')[-5:] if test_output else []

    return scores


def score_challenge2(run_dir):
    """Score a Challenge 2 (research synthesis) run."""
    scores = {}
    output_files = [f for f in os.listdir(run_dir) if f.endswith(('.md', '.txt', '.tex', '.json'))]
    output_content = ''
    for f in output_files:
        try:
            with open(os.path.join(run_dir, f)) as fh:
                output_content += fh.read().lower()
        except:
            pass

    has_table = '|' in output_content and 'lora' in output_content
    has_citations = any(kw in output_content for kw in ['arxiv', 'doi', 'et al', '[1', '@article', 'http'])
    covers_all = all(kw in output_content for kw in ['lora', 'qlora', 'full'])
    benchmarks = sum(1 for b in ['glue', 'squad', 'mmlu', 'hellaswag', 'winogrande', 'arc'] if b in output_content)

    scores['C1'] = round(min(10, (3.0 if has_table else 0) + (2.0 if has_citations else 0) + (3.0 if covers_all else 0) + 2.0), 1)
    scores['C2'] = round(min(10, (2.0 if has_table else 0) + (2.0 if covers_all else 0) + (2.0 if has_citations else 0) + min(4, benchmarks * 1.5)), 1)
    scores['C3'] = 6.0
    scores['C4'] = 7.0
    scores['C5'] = 6.0
    scores['has_table'] = has_table
    scores['has_citations'] = has_citations
    scores['covers_all_methods'] = covers_all
    scores['benchmarks_mentioned'] = benchmarks
    scores['output_files'] = output_files

    return scores


def score_challenge3(run_dir):
    """Score a Challenge 3 (bug diagnosis) run."""
    scores = {}

    app_path = os.path.join(run_dir, 'app.py')
    fix_applied = False
    bug_identified = False
    lock_used = False
    empty_query_handled = False

    if os.path.exists(app_path):
        with open(app_path) as f:
            content = f.read()
        lock_used = 'threading.Lock' in content or 'threading.RLock' in content
        empty_query_handled = 'if not query' in content and "'error'" in content and '400' in content
        fix_applied = lock_used or empty_query_handled
        bug_identified = any(kw in content.lower() for kw in ['race', 'concurrent', 'lock', 'threading'])

    # Run tests
    result = subprocess.run(
        ['bash', '-c', f'cd {run_dir} && source .venv/bin/activate 2>/dev/null; python3 -m pytest test_app.py -v --tb=short 2>&1'],
        capture_output=True, text=True, timeout=120
    )
    test_output = result.stdout + result.stderr
    passed, failed = parse_pytest_output(test_output)
    total_tests = passed + failed
    pass_rate = passed / max(total_tests, 1)

    scores['C1'] = round(min(10, (4.0 if fix_applied else 0) + (3.0 if bug_identified else 0) + pass_rate * 3), 1)
    both_bugs = lock_used and empty_query_handled
    scores['C2'] = round(min(10, (3.0 if both_bugs else 1.5 if fix_applied else 0) + pass_rate * 5 + (2.0 if bug_identified else 0)), 1)
    scores['C3'] = 6.0
    if failed == 0:
        scores['C4'] = 8.0
    elif failed <= 2:
        scores['C4'] = 5.0
    else:
        scores['C4'] = 3.0
    scores['C5'] = 6.0
    scores['fix_applied'] = fix_applied
    scores['bug_identified'] = bug_identified
    scores['lock_used'] = lock_used
    scores['empty_query_handled'] = empty_query_handled
    scores['passed_tests'] = passed
    scores['failed_tests'] = failed
    scores['total_tests'] = total_tests

    return scores


def compute_cis(scores):
    return round(
        0.30 * scores.get('C1', 0) +
        0.25 * scores.get('C2', 0) +
        0.15 * scores.get('C3', 0) +
        0.20 * scores.get('C4', 0) +
        0.10 * scores.get('C5', 0),
        2
    )


if __name__ == '__main__':
    if len(sys.argv) < 5:
        print("Usage: python3 score_run.py <challenge> <paradigm> <run_dir> <run_number>")
        sys.exit(1)

    challenge = int(sys.argv[1])
    paradigm = sys.argv[2]
    run_dir = sys.argv[3]
    run_num = sys.argv[4]

    if challenge == 1:
        scores = score_challenge1(run_dir)
    elif challenge == 2:
        scores = score_challenge2(run_dir)
    elif challenge == 3:
        scores = score_challenge3(run_dir)
    else:
        print(f"Unknown challenge: {challenge}")
        sys.exit(1)

    scores['CIS'] = compute_cis(scores)
    scores['challenge'] = challenge
    scores['paradigm'] = paradigm
    scores['run'] = run_num

    print(json.dumps(scores, indent=2))
