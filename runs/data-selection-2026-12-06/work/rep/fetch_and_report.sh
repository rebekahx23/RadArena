#!/bin/zsh
cd "${RADARENA_ROOT:-.}/runs/_scratch/adversary-vs-teacher/rep"
M="uv run --project "${RADARENA_ROOT:-.}" --with modal==1.7.0 modal"
new=0
for log in job_*.log; do
  n=${log#job_}; n=${n%.log}
  if grep -q "eval ${n}_ev4" $log && [ ! -f rows/eval_${n}_ev4.jsonl ]; then
    for s in v5 ev4; do uv run --project "${RADARENA_ROOT:-.}" --with modal==1.7.0 modal volume get --force radarena-teacher-out rep_$n/eval_${n}_$s.jsonl rows/ >/dev/null 2>&1; done
    uv run --project "${RADARENA_ROOT:-.}" --with modal==1.7.0 modal volume get --force radarena-teacher-out rep_$n/$n/train_log.json rows/train_log_$n.json >/dev/null 2>&1
    echo "fetched $n"; new=1
  fi
done
done_runs=$(ls rows/eval_*_v5.jsonl | wc -l | tr -d ' ')
[ -f status_lock ] || echo "Partial: $done_runs eval v5 runs finished as of $(TZ=America/Los_Angeles date +%H:%M) PT." > status.txt
uv run --project "${RADARENA_ROOT:-.}" --with modal==1.7.0 modal run cpu_modal.py > cpu_last.log 2>&1; python3 spend_rep.py >/dev/null; python3 make_report.py
