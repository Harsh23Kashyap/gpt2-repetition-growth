#!/bin/sh
# Clean rerun: same locked venv, bytecode and HF caches off, offline, new output directory.
set -e
P=.
O=$P/results/rerun-1
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HOME=$(mktemp -d) TORCHINDUCTOR_CACHE_DIR=$(mktemp -d)
for job in reinforce:all decode:greedy decode:pure decode:nucleus0.95 decode:human; do
  k=${job%%:*}; m=${job#*:}
  extra=""; [ "$k" = decode ] && extra="--method $m"
  $P/environment/.venv/bin/python -B $P/scripts/generate.py --start 1000 --n 30 --kind $k --max-new 100 --out $O/$k-$m.jsonl --progress $O/progress.jsonl $extra
done
echo RERUN_DONE
