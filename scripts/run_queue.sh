#!/usr/bin/env bash
# Train configs one after another; resumes from a checkpoint if a previous run was interrupted.
# Usage: bash scripts/run_queue.sh CONFIG_NAME [CONFIG_NAME ...]
cd "$(dirname "$0")/.."
PY=.venv/Scripts/python; [ -x "$PY" ] || PY=.venv/bin/python
for n in "$@"; do
  [ -f "models/$n.pt" ] && { echo "skip $n (done)"; continue; }
  if [ -f "runs/$n/weights/last.pt" ]; then flag=--resume; else flag=; fi
  OMP_NUM_THREADS=${OMP_NUM_THREADS:-6} TQDM_DISABLE=1 "$PY" -u scripts/train.py "configs/$n.yaml" $flag > "runs_$n.log" 2>&1 || echo "FAILED $n"
done
