#!/usr/bin/env bash
# Resumable end-to-end finisher: train the four models (resuming interrupted runs), then evaluate,
# audit, report and draw figures. Safe to run repeatedly; a lock file prevents two copies.
# Usage: bash scripts/finish_all.sh      (progress in finish_all.log, completion stamp: FINISHED.txt)
cd "$(dirname "$0")/.."
PY=.venv/Scripts/python; [ -x "$PY" ] || PY=.venv/bin/python
LOCK=.finish_all.lock
if [ -f "$LOCK" ] && kill -0 "$(cat "$LOCK")" 2>/dev/null; then echo "already running (pid $(cat $LOCK))"; exit 0; fi
echo $$ > "$LOCK"
trap 'rm -f "$LOCK"' EXIT
log() { echo "[$(date +%F' '%T)] $*" | tee -a finish_all.log; }

training_running() {
  powershell -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | Where-Object { \$_.CommandLine -like '*scripts/train.py*' }).Count" 2>/dev/null | tr -d '\r'
}

M="B0_reconstructed_baseline E1_enhanced_input E2_night_aug E4_enhanced_night_aug"
log "start"
while [ "$(training_running)" != "0" ]; do sleep 60; done        # let any running training finish
missing=0; for n in $M; do [ -f "models/$n.pt" ] || missing=1; done
if [ $missing = 1 ]; then
  log "training (resuming where needed)"
  bash scripts/run_queue.sh B0_reconstructed_baseline E2_night_aug &
  bash scripts/run_queue.sh E1_enhanced_input E4_enhanced_night_aug &
  wait
fi
for n in $M; do [ -f "models/$n.pt" ] || { log "model $n missing after training; stopping"; exit 1; }; done

log "evaluate"
for n in $M; do "$PY" scripts/evaluate.py "configs/$n.yaml" >> finish_all.log 2>&1 && "$PY" scripts/error_analysis.py "$n" >> finish_all.log 2>&1 || { log "evaluate $n failed"; exit 1; }; done
"$PY" scripts/select_best.py $M >> finish_all.log 2>&1
"$PY" scripts/compare_models.py $M >> finish_all.log 2>&1
log "sweeps"
"$PY" scripts/darkness_sweep.py $M >> finish_all.log 2>&1
"$PY" scripts/darkness_sweep.py --heldout $M >> finish_all.log 2>&1
log "audit probes"
"$PY" audit/leakage_check.py >> finish_all.log 2>&1
"$PY" audit/instance_leakage.py test >> finish_all.log 2>&1
"$PY" audit/instance_leakage.py val >> finish_all.log 2>&1
"$PY" audit/cue_probe.py $M >> finish_all.log 2>&1
"$PY" -c "import pycocotools" 2>/dev/null && "$PY" audit/coco_crosscheck.py $M >> finish_all.log 2>&1
log "examples, report, figures"
rm -rf outputs/R1 && "$PY" scripts/infer.py --model R1_improved --source demo/examples --out outputs/R1 >> finish_all.log 2>&1
"$PY" scripts/make_report.py >> finish_all.log 2>&1
"$PY" scripts/make_figures.py >> finish_all.log 2>&1
"$PY" -m pytest -q tests >> finish_all.log 2>&1
date +%F' '%T > FINISHED.txt
log "done"
