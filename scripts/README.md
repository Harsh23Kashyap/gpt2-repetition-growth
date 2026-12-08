# scripts

- generate.py: scores the copy ladder (`--kind reinforce`) or decodes completions (`--kind decode --method greedy|pure|nucleus0.95|human`) for a slice of documents, writing JSONL.
- run_stage.py: runs a whole stage (`baseline`, `pilot` or `eval`) and writes receipts with exit codes and input sha256 values.
- summarize.py: turns a stage folder into the summary JSON, for example `environment/.venv/bin/python scripts/summarize.py results/eval`.
