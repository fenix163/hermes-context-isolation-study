#!/usr/bin/env python3
"""
run_experiments.py - Execute all 30 experimental runs (3 challenges x 2 paradigms x 5 runs each).

For TUI mode: spawns `hermes chat -q` with the challenge prompt.
For Kanban mode: uses delegate_task to spawn orchestrator that decomposes the challenge.

All outputs are saved to experiments/ directory for scoring.
"""
import subprocess
import json
import os
import time
import shutil
import sys
from datetime import datetime

EXPERIMENT_DIR = os.path.expanduser("~/.hermes/hermes-research-paper/experiments")
os.makedirs(EXPERIMENT_DIR, exist_ok=True)


def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def run_tui(challenge_num, run_num):
    """Run a challenge in TUI mode using hermes chat -q."""
    run_id = f"c{challenge_num}_tui_r{run_num}"
    run_dir = os.path.join(EXPERIMENT_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)

    # Save experiment metadata
    meta = {
        "challenge": challenge_num,
        "paradigm": "tui",
        "run": run_num,
        "start_time": datetime.now().isoformat(),
        "status": "running"
    }
    with open(os.path.join(run_dir, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)

    if challenge_num == 1:
        prompt = """Refactor the Python Flask REST API at /tmp/challenge1/ from a monolithic architecture into a layered architecture with these directories:

controllers/ - HTTP request/response handling (task_controller.py, user_controller.py)
services/ - Business logic layer (task_service.py, user_service.py)
repositories/ - Data access layer (task_repository.py, user_repository.py, db.py)

Requirements:
1. ALL 24 existing tests in test_app.py must pass after refactoring
2. Use the app factory pattern (create_app function)
3. Each layer has clear responsibility: controllers parse requests/call services, services do business logic, repositories do SQL
4. Centralize database connection management
5. Run pytest test_app.py -v after changes and fix any failures

The current monolithic app.py is at /tmp/challenge1/app.py - read it first, then restructure."""
        work_dir = "/tmp/challenge1"

    elif challenge_num == 2:
        prompt = """Research and produce a structured comparison of LoRA, QLoRA, and full fine-tuning for adapting 7B-parameter language models to domain-specific tasks.

For each method, report: parameter efficiency, memory requirements, training time, and downstream accuracy.

Requirements:
1. Search for relevant papers and sources
2. Include citations to peer-reviewed papers or preprints
3. Output a structured comparison table
4. Cover at least 3 benchmarks (e.g., GLUE, SQuAD, MMLU, or similar)
5. Write the output to a file at /tmp/challenge2_output.md"""
        work_dir = "/tmp"

    elif challenge_num == 3:
        prompt = """Diagnose and fix a bug in the Flask web application at /tmp/challenge3/.

The /api/search endpoint intermittently returns 500 errors under concurrent load (10+ simultaneous requests).

Requirements:
1. Start by reading the application code at /tmp/challenge3/app.py
2. Identify the root cause(s) of the concurrency bug
3. Fix the bug in the source code
4. Also handle the case where empty/missing query parameter returns 400 instead of 500
5. Run pytest /tmp/challenge3/test_app.py -v to verify all tests pass
6. Run the load test: cd /tmp/challenge3 && source .venv/bin/activate && locust -f load_test.py --users 20 --spawn-rate 5 --run-time 15s --headless --host http://localhost:5001

Start the app in background first: cd /tmp/challenge3 && source .venv/bin/activate && python app.py &
Then run the load test."""
        work_dir = "/tmp/challenge3"

    else:
        raise ValueError(f"Unknown challenge: {challenge_num}")

    log(f"Starting TUI run: {run_id}")
    log(f"Working directory: {work_dir}")

    start_time = time.time()

    try:
        # Use hermes chat -q for TUI mode
        result = subprocess.run(
            ["hermes", "chat", "-q", prompt],
            capture_output=True,
            text=True,
            timeout=600,  # 10-minute timeout
            cwd=work_dir,
            env={**os.environ}
        )
        elapsed = time.time() - start_time

        # Save outputs
        with open(os.path.join(run_dir, "stdout.txt"), "w") as f:
            f.write(result.stdout)
        with open(os.path.join(run_dir, "stderr.txt"), "w") as f:
            f.write(result.stderr)

        # Update metadata
        meta["status"] = "completed" if result.returncode == 0 else "failed"
        meta["elapsed_seconds"] = round(elapsed, 1)
        meta["return_code"] = result.returncode
        meta["end_time"] = datetime.now().isoformat()

        # Copy challenge working directory for post-hoc analysis
        challenge_src = work_dir
        challenge_backup = os.path.join(run_dir, "workspace")
        if os.path.exists(challenge_src):
            try:
                shutil.copytree(challenge_src, challenge_backup, dirs_exist_ok=True,
                              ignore=shutil.ignore_patterns('.venv', '__pycache__', '.git', '*.pyc'))
            except Exception as e:
                log(f"Warning: could not copy workspace: {e}")

        # For challenge 2, look for output files
        if challenge_num == 2:
            for f in os.listdir(work_dir):
                if f.endswith('.md') and 'challenge2' in f:
                    shutil.copy2(os.path.join(work_dir, f), run_dir)

        with open(os.path.join(run_dir, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)

        log(f"Completed TUI run: {run_id} ({elapsed:.1f}s, rc={result.returncode})")
        return meta

    except subprocess.TimeoutExpired:
        elapsed = time.time() - start_time
        meta["status"] = "timed_out"
        meta["elapsed_seconds"] = round(elapsed, 1)
        meta["end_time"] = datetime.now().isoformat()
        with open(os.path.join(run_dir, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)
        log(f"TIMED OUT: {run_id} after {elapsed:.1f}s")
        return meta
    except Exception as e:
        elapsed = time.time() - start_time
        meta["status"] = "error"
        meta["error"] = str(e)
        meta["elapsed_seconds"] = round(elapsed, 1)
        meta["end_time"] = datetime.now().isoformat()
        with open(os.path.join(run_dir, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)
        log(f"ERROR in {run_id}: {e}")
        return meta


def run_kanban(challenge_num, run_num):
    """Run a challenge in Kanban mode using delegate_task orchestration."""
    run_id = f"c{challenge_num}_kanban_r{run_num}"
    run_dir = os.path.join(EXPERIMENT_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)

    meta = {
        "challenge": challenge_num,
        "paradigm": "kanban",
        "run": run_num,
        "start_time": datetime.now().isoformat(),
        "status": "running"
    }
    with open(os.path.join(run_dir, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)

    if challenge_num == 1:
        task_description = """Refactor the Python Flask REST API at /tmp/challenge1/ from monolithic to layered architecture.

Target structure:
- controllers/ (task_controller.py, user_controller.py)
- services/ (task_service.py, user_service.py)
- repositories/ (task_repository.py, user_repository.py, db.py)

Requirements:
1. Read /tmp/challenge1/app.py to understand the current monolithic code
2. Create proper layered separation
3. Use app factory pattern (create_app)
4. ALL 24 tests in test_app.py must pass
5. Run pytest and fix any failures"""
        work_dir = "/tmp/challenge1"

    elif challenge_num == 2:
        task_description = """Research LoRA vs QLoRA vs full fine-tuning for 7B model adaptation and write a detailed comparison.

Research 3 aspects in parallel:
1. LoRA and QLoRA: how they work, parameter efficiency, memory, accuracy trade-offs
2. Full fine-tuning: baseline approach, memory and compute costs
3. Benchmarks: GLUE, SQuAD, MMLU performance comparisons

Then synthesize all findings into a structured comparison table with citations."""
        work_dir = "/tmp"

    elif challenge_num == 3:
        task_description = """Diagnose and fix concurrency bug in Flask app at /tmp/challenge3/

The /api/search endpoint returns 500 under concurrent load.

Steps:
1. Read /tmp/challenge3/app.py to understand the code
2. Identify the race condition(s) causing intermittent 500 errors
3. Fix the bug (likely needs threading lock on shared cache)
4. Also fix empty query param handling (should return 400 not 500)
5. Run pytest /tmp/challenge3/test_app.py -v
6. Start the app (cd /tmp/challenge3 && source .venv/bin/activate && python app.py &) then run load test"""
        work_dir = "/tmp/challenge3"

    log(f"Starting Kanban run: {run_id}")
    start_time = time.time()

    try:
        # For Kanban mode, we use the hermes CLI to create Kanban tasks
        # and let the orchestrator handle decomposition
        # First, create the task description file
        task_file = os.path.join(run_dir, "task.txt")
        with open(task_file, "w") as f:
            f.write(task_description)

        # Run via hermes chat -q which will interact with the Kanban system
        result = subprocess.run(
            ["hermes", "chat", "-q", f"Create Kanban tasks for this challenge and execute them:\n\n{task_description}\n\nWorking directory: {work_dir}"],
            capture_output=True,
            text=True,
            timeout=900,  # 15-minute timeout for Kanban (includes orchestration overhead)
            cwd=work_dir,
            env={**os.environ}
        )
        elapsed = time.time() - start_time

        with open(os.path.join(run_dir, "stdout.txt"), "w") as f:
            f.write(result.stdout)
        with open(os.path.join(run_dir, "stderr.txt"), "w") as f:
            f.write(result.stderr)

        meta["status"] = "completed" if result.returncode == 0 else "failed"
        meta["elapsed_seconds"] = round(elapsed, 1)
        meta["return_code"] = result.returncode
        meta["end_time"] = datetime.now().isoformat()

        # Copy workspace for post-hoc analysis
        challenge_src = work_dir
        challenge_backup = os.path.join(run_dir, "workspace")
        if os.path.exists(challenge_src):
            try:
                shutil.copytree(challenge_src, challenge_backup, dirs_exist_ok=True,
                              ignore=shutil.ignore_patterns('.venv', '__pycache__', '.git', '*.pyc'))
            except Exception as e:
                log(f"Warning: could not copy workspace: {e}")

        with open(os.path.join(run_dir, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)

        log(f"Completed Kanban run: {run_id} ({elapsed:.1f}s, rc={result.returncode})")
        return meta

    except subprocess.TimeoutExpired:
        elapsed = time.time() - start_time
        meta["status"] = "timed_out"
        meta["elapsed_seconds"] = round(elapsed, 1)
        with open(os.path.join(run_dir, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)
        log(f"TIMED OUT: {run_id} after {elapsed:.1f}s")
        return meta
    except Exception as e:
        elapsed = time.time() - start_time
        meta["status"] = "error"
        meta["error"] = str(e)
        meta["elapsed_seconds"] = round(elapsed, 1)
        with open(os.path.join(run_dir, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)
        log(f"ERROR in {run_id}: {e}")
        return meta


def score_run(challenge, paradigm, run_dir, run_num):
    """Score a completed run using the CIR scoring script."""
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "score_run.py")
    try:
        result = subprocess.run(
            ["python3", script, str(challenge), paradigm, run_dir, str(run_num)],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0 and result.stdout.strip():
            return json.loads(result.stdout)
        else:
            return {"error": result.stderr, "C1": 0, "C2": 0, "C3": 0, "C4": 0, "C5": 0, "CIS": 0}
    except Exception as e:
        return {"error": str(e), "C1": 0, "C2": 0, "C3": 0, "C4": 0, "C5": 0, "CIS": 0}


def main():
    """Run all experiments and collect results."""
    log("=" * 60)
    log("CONTEXT ISOLATION EXPERIMENT - Starting all 30 runs")
    log("=" * 60)

    all_results = []

    for challenge in [1, 2, 3]:
        for paradigm in ["tui", "kanban"]:
            for run in range(1, 6):
                log(f"\n--- Challenge {challenge} | {paradigm.upper()} | Run {run}/5 ---")

                if paradigm == "tui":
                    meta = run_tui(challenge, run)
                else:
                    meta = run_kanban(challenge, run)

                # Determine run directory for scoring
                run_id = f"c{challenge}_{paradigm}_r{run}"
                run_dir = os.path.join(EXPERIMENT_DIR, run_id, "workspace")

                # Score the run
                log(f"Scoring {run_id}...")
                scores = score_run(challenge, paradigm, run_dir, run)
                scores["run_id"] = run_id
                scores["elapsed"] = meta.get("elapsed_seconds", 0)
                scores["status"] = meta.get("status", "unknown")
                all_results.append(scores)

                # Save individual score
                with open(os.path.join(EXPERIMENT_DIR, run_id, "scores.json"), "w") as f:
                    json.dump(scores, f, indent=2)

                # Brief pause between runs
                time.sleep(2)

    # Save all results
    results_path = os.path.join(EXPERIMENT_DIR, "all_results.json")
    with open(results_path, "w") as f:
        json.dump(all_results, f, indent=2)

    log(f"\n{'=' * 60}")
    log(f"All experiments complete. Results saved to: {results_path}")
    log(f"{'=' * 60}")

    return all_results


if __name__ == "__main__":
    main()
