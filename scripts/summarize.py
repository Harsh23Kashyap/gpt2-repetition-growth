"""Summarize a run directory: repetition fraction per method and the self-reinforcement endpoint."""
import json
import math
import os
import sys

import numpy as np
from scipy.stats import binomtest


def load(path):
    with open(path) as f:
        return [json.loads(x) for x in f if x.strip()]


def wilson(k, n, z=1.96):
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def main(run_dir):
    out = {"repetition": {}, "reinforce": None}
    for name in sorted(os.listdir(run_dir)):
        if name.startswith("decode-") and name.endswith(".jsonl"):
            rows = load(os.path.join(run_dir, name))
            k, n = sum(r["repeats"] for r in rows), len(rows)
            lens = [len(r["tokens"]) for r in rows]
            out["repetition"][name[7:-6]] = {"n": n, "repeating": k, "fraction": round(k / n, 4), "wilson95": wilson(k, n),
                                             "mean_len": round(float(np.mean(lens)), 1)}
    path = os.path.join(run_dir, "reinforce-all.jsonl")
    if os.path.exists(path):
        rows = load(path)
        rep = np.array([r["repeat"] for r in rows])
        ctl = np.array([r["control"] for r in rows])
        delta = rep[:, -1] - ctl[:, -1]
        rise = rep[:, -1] - rep[:, 0]
        growth = (rep[:, -1] - ctl[:, -1]) - (rep[:, 1] - ctl[:, 1])
        gsd = float(growth.std(ddof=1)) if len(growth) > 1 else math.nan
        ghalf = 1.96 * gsd / math.sqrt(len(growth))
        n = len(delta)
        sd = float(delta.std(ddof=1)) if n > 1 else math.nan
        out["reinforce"] = {
            "n": n,
            "mean_repeat_by_r": [round(float(x), 4) for x in rep.mean(0)],
            "mean_control_by_r": [round(float(x), 4) for x in ctl.mean(0)],
            "delta_mean": round(float(delta.mean()), 4), "delta_sd": round(sd, 4),
            "delta_ci95": [round(float(delta.mean() - 1.96 * sd / math.sqrt(n)), 4), round(float(delta.mean() + 1.96 * sd / math.sqrt(n)), 4)],
            "delta_positive": int((delta > 0).sum()),
            "rise_mean": round(float(rise.mean()), 4),
            "growth_mean": round(float(growth.mean()), 4), "growth_sd": round(gsd, 4),
            "growth_ci95": [round(float(growth.mean() - ghalf), 4), round(float(growth.mean() + ghalf), 4)],
            "growth_positive": int((growth > 0).sum()),
            "growth_sign_test_p": round(float(binomtest(int((growth > 0).sum()), n, 0.5).pvalue), 6),
            "monotone_r1_to_r5": int(sum(all(r["repeat"][j + 1] >= r["repeat"][j] for j in range(1, len(r["repeat"]) - 1)) for r in rows)),
        }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
