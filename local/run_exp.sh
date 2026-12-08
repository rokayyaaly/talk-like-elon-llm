#!/usr/bin/env bash
# usage: bash run_exp.sh <name> [train.py args...]   -> trains, prints a short summary, exits non-zero on failure
set -o pipefail
export PYTHONIOENCODING=utf-8 HF_HUB_DISABLE_SYMLINKS_WARNING=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY="${PYTHON:-python}"   # set PYTHON to your env's python, e.g. PYTHON=~/miniconda3/envs/gemma-gpu/python.exe
name=$1; shift
mkdir -p "$HOME/elon-runs/$name"
"$PY" train.py --name "$name" "$@" > "$HOME/elon-runs/$name/train.log" 2>&1
code=$?
grep -E "^train |val loss|saved" "$HOME/elon-runs/$name/train.log"
[ $code -ne 0 ] && { echo "FAILED ($name, exit $code):"; grep -E "Error|error:" "$HOME/elon-runs/$name/train.log" | tail -3; }
exit $code
