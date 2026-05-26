#!/bin/bash
# run_all_experiments.sh - Run all 30 experimental runs sequentially
# Usage: bash run_all_experiments.sh

set -euo pipefail

EXPERIMENT_DIR="$HOME/.hermes/hermes-research-paper/experiments"
LOG_DIR="$EXPERIMENT_DIR/logs"
mkdir -p "$LOG_DIR"

log() {
    echo "[$(date '+%H:%M:%S')] $1" | tee -a "$LOG_DIR/master.log"
}

run_experiment() {
    local challenge=$1
    local paradigm=$2
    local run_num=$3
    local run_id="c${challenge}_${paradigm}_r${run_num}"
    local run_dir="$EXPERIMENT_DIR/$run_id"
    local work_dir="/tmp/challenge${challenge}"

    mkdir -p "$run_dir"

    log "STARTING: $run_id"

    local start_time=$(date +%s)

    if [ "$paradigm" = "tui" ]; then
        run_tui "$challenge" "$run_num" "$run_dir" "$work_dir"
    else
        run_kanban "$challenge" "$run_num" "$run_dir" "$work_dir"
    fi

    local end_time=$(date +%s)
    local elapsed=$((end_time - start_time))

    log "COMPLETED: $run_id (${elapsed}s)"

    # Save elapsed time
    echo "$elapsed" > "$run_dir/elapsed_seconds.txt"

    # Brief pause between runs
    sleep 5
}

run_tui() {
    local challenge=$1
    local run_num=$2
    local run_dir=$3
    local work_dir=$4

    # Reset challenge repo to clean state
    reset_challenge "$challenge"

    local prompt
    prompt=$(get_challenge_prompt "$challenge")

    # Run hermes chat -q
    /Users/david/.local/bin/hermes chat -q "$prompt" \
        > "$run_dir/stdout.txt" 2> "$run_dir/stderr.txt" || true

    # Backup workspace
    mkdir -p "$run_dir/workspace"
    cp -r "$work_dir"/* "$run_dir/workspace/" 2>/dev/null || true

    # Score
    cd "$HOME/.hermes/hermes-research-paper"
    python3 score_run.py "$challenge" "tui" "$run_dir/workspace" "$run_num" \
        > "$run_dir/scores.json" 2>&1 || true
}

run_kanban() {
    local challenge=$1
    local run_num=$2
    local run_dir=$3
    local work_dir=$4

    # Reset challenge repo
    reset_challenge "$challenge"

    local prompt
    prompt=$(get_challenge_prompt "$challenge")

    # For Kanban: use hermes to create Kanban tasks that decompose the challenge
    /Users/david/.local/bin/hermes chat -q \
        "You are a Kanban orchestrator. Decompose this challenge into subtasks using kanban_create, assign them to experiment-worker, and synthesize the results. Working directory: $work_dir

$prompt" \
        > "$run_dir/stdout.txt" 2> "$run_dir/stderr.txt" || true

    # Wait for Kanban workers to complete (poll for up to 10 minutes)
    sleep 30

    # Backup workspace
    mkdir -p "$run_dir/workspace"
    cp -r "$work_dir"/* "$run_dir/workspace/" 2>/dev/null || true

    # Score
    cd "$HOME/.hermes/hermes-research-paper"
    python3 score_run.py "$challenge" "kanban" "$run_dir/workspace" "$run_num" \
        > "$run_dir/scores.json" 2>&1 || true
}

reset_challenge() {
    local challenge=$1
    local work_dir="/tmp/challenge${challenge}"

    if [ "$challenge" = "1" ]; then
        # Remove refactored structure, restore monolithic app
        rm -rf "$work_dir/controllers" "$work_dir/services" "$work_dir/repositories" "$work_dir/models"
        # Restore original app.py from our backup
        if [ -f "$work_dir/app_backup.py" ]; then
            cp "$work_dir/app_backup.py" "$work_dir/app.py"
        fi
        # Remove the DB
        rm -f "$work_dir/tasks.db"
    elif [ "$challenge" = "3" ]; then
        # Reset app.py to original
        if [ -f "$work_dir/app_backup.py" ]; then
            cp "$work_dir/app_backup.py" "$work_dir/app.py"
        fi
        rm -f "$work_dir/search.db"
    fi
    # Challenge 2 is stateless (web research)
}

get_challenge_prompt() {
    local challenge=$1
    case $challenge in
        1)
            cat <<'PROMPT'
Refactor the Python Flask REST API at /tmp/challenge1/ from a monolithic architecture into a layered architecture with these directories:

controllers/ - HTTP request/response handling (task_controller.py, user_controller.py)
services/ - Business logic layer (task_service.py, user_service.py)
repositories/ - Data access layer (task_repository.py, user_repository.py, db.py)

Requirements:
1. ALL 24 existing tests in test_app.py must pass after refactoring
2. Use the app factory pattern (create_app function)
3. Each layer has clear responsibility: controllers parse requests/call services, services do business logic, repositories do SQL
4. Centralize database connection management
5. Run pytest test_app.py -v after changes and fix any failures

The current monolithic app.py is at /tmp/challenge1/app.py - read it first, then restructure.
PROMPT
            ;;
        2)
            cat <<'PROMPT'
Research and produce a structured comparison of LoRA, QLoRA, and full fine-tuning for adapting 7B-parameter language models to domain-specific tasks.

For each method, report: parameter efficiency, memory requirements, training time, and downstream accuracy.

Requirements:
1. Search for relevant papers and sources
2. Include citations to peer-reviewed papers or preprints
3. Output a structured comparison table
4. Cover at least 3 benchmarks (e.g., GLUE, SQuAD, MMLU, or similar)
5. Write the output to a file at /tmp/challenge2_output.md
PROMPT
            ;;
        3)
            cat <<'PROMPT'
Diagnose and fix a bug in the Flask web application at /tmp/challenge3/.

The /api/search endpoint intermittently returns 500 errors under concurrent load (10+ simultaneous requests).

Requirements:
1. Start by reading the application code at /tmp/challenge3/app.py
2. Identify the root cause(s) of the concurrency bug
3. Fix the bug in the source code (you likely need a threading lock on the shared cache)
4. Also handle the case where empty/missing query parameter returns 400 instead of 500
5. Run pytest /tmp/challenge3/test_app.py -v to verify all tests pass
6. The app uses /tmp/challenge3/app.py - make your changes there
PROMPT
            ;;
    esac
}

# =============================================================================
# MAIN - Run all experiments
# =============================================================================

log "============================================"
log "CONTEXT ISOLATION EXPERIMENT - All 30 Runs"
log "============================================"

# Save originals as backups
cp /tmp/challenge1/app.py /tmp/challenge1/app_backup.py 2>/dev/null || true
cp /tmp/challenge3/app.py /tmp/challenge3/app_backup.py 2>/dev/null || true

# Challenge 1: TUI runs (Run 1 already done, do runs 2-5)
for run in 2 3 4 5; do
    run_experiment 1 tui "$run"
done

# Challenge 1: Kanban runs
for run in 1 2 3 4 5; do
    run_experiment 1 kanban "$run"
done

# Challenge 2: TUI runs
for run in 1 2 3 4 5; do
    run_experiment 2 tui "$run"
done

# Challenge 2: Kanban runs
for run in 1 2 3 4 5; do
    run_experiment 2 kanban "$run"
done

# Challenge 3: TUI runs
for run in 1 2 3 4 5; do
    run_experiment 3 tui "$run"
done

# Challenge 3: Kanban runs
for run in 1 2 3 4 5; do
    run_experiment 3 kanban "$run"
done

log "============================================"
log "ALL EXPERIMENTS COMPLETE"
log "============================================"
