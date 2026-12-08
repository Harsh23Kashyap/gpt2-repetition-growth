# validate

- validate_eval.py: recomputes every reported number from the raw JSONL in results/eval, using only the standard library and nothing from src/ or scripts/. It also plants 6 corruptions and checks each is rejected. `python3 validate/validate_eval.py --out "$(mktemp -d)/validation.json"` prints `"passed": true`. With `--compare results/rerun-1` it compares a rerun against the first run by the tolerances in PROTOCOL.md.
- rerun.sh: the clean rerun (fresh model cache, offline, no bytecode). It uses absolute paths from the machine it was written on; edit P before running it elsewhere.
