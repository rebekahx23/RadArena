#!/bin/zsh
# keeps at most 3 GPU jobs running; order = headline first
cd "${RADARENA_ROOT:-.}/runs/_scratch/adversary-vs-teacher"
ORDER=(visible_s1 random_s1 visible_s2 random_s2 matched_s1 matched_s2 adversary_s1 adversary_s2 abstain_s0)
pids=()
for a in $ORDER; do
  while true; do
    alive=(); for p in $pids; do kill -0 $p 2>/dev/null && alive+=($p); done; pids=($alive)
    [ ${#pids} -lt 3 ] && break; sleep 20
  done
  echo "$(TZ=America/Los_Angeles date +%H:%M:%S) launch $a"
  caffeinate -i uv run --project "${RADARENA_ROOT:-.}" --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec rep/spec_$a.json > rep/job_$a.log 2>&1 &
  pids+=($!); sleep 5
done
for p in $pids; do wait $p; done
echo "$(TZ=America/Los_Angeles date +%H:%M:%S) all done"
