#!/bin/bash
# wait for the model's previous run to end, then run the memorization probe
k=$1; prev=$2
until [ -f $k/end_$prev ]; do sleep 10; done
date +%s > $k/start_memo
BAKEOFF_MODEL=$k uv run --with modal==1.7.0 modal run bakeoff_modal.py --jobs $k/jobs_memo.json --out $k/rows_memo.jsonl > logs/run_${k}_memo.log 2>&1
date +%s > $k/end_memo
