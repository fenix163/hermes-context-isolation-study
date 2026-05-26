#!/bin/bash
# run_remaining.sh - Run all remaining experiments
set -euo pipefail

EXPERIMENT_DIR="$HOME/.hermes/hermes-research-paper/experiments"
SCORE_SCRIPT="$HOME/.hermes/hermes-research-paper/score_run.py"
HERMES="/Users/david/.local/bin/hermes"

log() { echo "[$(date '+%H:%M:%S')] $1"; }

# Challenge 1 Kanban Runs 2-5 (reset challenge1 between runs)
for run in 2 3 4 5; do
    log "C1 Kanban Run $run"
    cd /tmp/challenge1 && rm -rf controllers/ services/ repositories/ tasks.db 2>/dev/null

    # Create Kanban tasks
    T1=$($HERMES kanban create "C1-K-R$run: Analyze" --assignee experiment-worker --body "Read /tmp/challenge1/app.py and test_app.py. Document structure. Write to /tmp/challenge1/analysis.md" --priority 1 --json 2>&1 | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
    T2=$($HERMES kanban create "C1-K-R$run: Repositories" --assignee experiment-worker --body "Create repositories/ with db.py, task_repository.py, user_repository.py at /tmp/challenge1/. Pure SQL, no business logic." --priority 2 --json 2>&1 | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
    T3=$($HERMES kanban create "C1-K-R$run: Services" --assignee experiment-worker --body "Create services/ with task_service.py, user_service.py at /tmp/challenge1/. Business logic + validation. Return (result,error) tuples." --priority 2 --json 2>&1 | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
    T4=$($HERMES kanban create "C1-K-R$run: Controllers" --assignee experiment-worker --body "Create controllers/ with app_factory.py, task_controller.py, user_controller.py at /tmp/challenge1/. HTTP layer only. Use Flask Blueprints." --priority 2 --json 2>&1 | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
    T5=$($HERMES kanban create "C1-K-R$run: Wire+Verify" --assignee experiment-worker --body "Wire app together at /tmp/challenge1/. Update app.py, ensure test monkey-patching works, run pytest, fix failures until all 24 pass." --priority 3 --json 2>&1 | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

    # Link dependencies
    $HERMES kanban link $T1 $T2 2>/dev/null
    $HERMES kanban link $T1 $T3 2>/dev/null
    $HERMES kanban link $T1 $T4 2>/dev/null
    $HERMES kanban link $T2 $T5 2>/dev/null
    $HERMES kanban link $T3 $T5 2>/dev/null
    $HERMES kanban link $T4 $T5 2>/dev/null

    # Dispatch
    $HERMES kanban dispatch 2>&1

    # Save task IDs
    mkdir -p "$EXPERIMENT_DIR/c1_kanban_r$run"
    echo "$T1 $T2 $T3 $T4 $T5" > "$EXPERIMENT_DIR/c1_kanban_r$run/task_ids.txt"

    # Wait for all tasks to complete (poll)
    log "Waiting for C1 Kanban Run $run to complete..."
    while true; do
        sleep 30
        DONE=$($HERMES kanban list 2>&1 | grep "C1-K-R$run" | grep -c "done" || true)
        RUNNING=$($HERMES kanban list 2>&1 | grep "C1-K-R$run" | grep -c "running" || true)
        if [ "$RUNNING" = "0" ]; then
            log "C1 Kanban Run $run complete ($DONE tasks done)"
            break
        fi
        log "  Still running: $RUNNING tasks"
    done

    # Score
    python3 "$SCORE_SCRIPT" 1 kanban /tmp/challenge1 "$run" > "$EXPERIMENT_DIR/c1_kanban_r$run/scores.json" 2>&1 || true
    sleep 10
done

log "ALL C1 KANBAN RUNS COMPLETE"
