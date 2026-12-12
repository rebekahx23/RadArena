#!/bin/zsh
cd "${RADARENA_ROOT:-.}/runs/_scratch/adversary-vs-teacher"
ORDER=(random_s2 visible_s3 random_s3 visible_s4 random_s4 matched_s1 matched_s2 matched_s3 adversary_s1 adversary_s2 abstain_s0)
for a in $ORDER; do
  while [ $(pgrep -f "caffeinate -i uv run.*teacher_lora_modal.py::job" | wc -l) -ge $(cat rep/max_gpu) ]; do sleep 20; done
  [ -f rep/stop_queue ] && { echo "stop flag"; exit 0; }
  echo "$(TZ=America/Los_Angeles date +%H:%M:%S) launch $a"
  caffeinate -i uv run --project "${RADARENA_ROOT:-.}" --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec rep/spec_$a.json > rep/job_$a.log 2>&1 &
  sleep 15
done
wait
echo "$(TZ=America/Los_Angeles date +%H:%M:%S) all launched jobs done"
