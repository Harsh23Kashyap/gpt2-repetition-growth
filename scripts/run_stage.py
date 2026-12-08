"""Stage runner. baseline and pilot use the development slice only; eval needs an intact seal."""
import argparse
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import degen_lib as L  # noqa: E402
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
EVAL_N = 30


def plan(stage):
    if stage == "baseline":
        return "results/baseline-dev", L.DEV_START, L.DEV_N, L.DEV_GEN_MAX, [("decode", m) for m in L.BASELINE_METHODS + ["human"]]
    if stage == "pilot":
        return "results/pilot-dev", L.DEV_START, L.DEV_N, L.GEN_MAX, [("reinforce", None)]
    if stage == "eval":
        return "results/eval", L.EVAL_START, EVAL_N, L.DEV_GEN_MAX, [("reinforce", None)] + [("decode", m) for m in L.BASELINE_METHODS + ["human"]]
    raise ValueError(stage)


def preflight(stage, pkg):
    """Return a refusal message, or None when the stage may start."""
    if stage == "eval":
        if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
            return "refusing to run: no seal at results/freeze.json"
        changed = integrity.check_seal(pkg)
        if changed:
            return f"refusing to run: sealed files changed: {changed}"
    out_dir = os.path.join(pkg, plan(stage)[0])
    if os.path.exists(out_dir):
        return f"refusing to overwrite {out_dir}; write an AMENDMENT and use a new directory"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["baseline", "pilot", "eval"])
    a = ap.parse_args()
    problem = preflight(a.stage, PKG)
    if problem:
        sys.exit(problem)
    out_dir, start, n, max_new, jobs = plan(a.stage)
    out_dir = os.path.join(PKG, out_dir)
    os.makedirs(os.path.join(out_dir, "receipts"))
    for kind, method in jobs:
        name = f"{kind}-{method or 'all'}"
        cmd = [PY, os.path.join(PKG, "scripts", "generate.py"), "--start", str(start), "--n", str(n), "--kind", kind, "--max-new", str(max_new),
               "--out", os.path.join(out_dir, f"{name}.jsonl"), "--progress", os.path.join(out_dir, "progress.jsonl")]
        if method:
            cmd += ["--method", method]
        rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, "receipts", f"{name}.json.gz"), timeout=1800,
                                         inputs=[L.WEBTEXT, f"{L.MODEL_DIR}/model.safetensors"])
        print(json.dumps({"job": name, "returncode": rec["returncode"], "seconds": rec["seconds"]}), flush=True)
        if rec["returncode"] != 0:
            sys.exit(f"{name} failed; see its receipt")


if __name__ == "__main__":
    main()
