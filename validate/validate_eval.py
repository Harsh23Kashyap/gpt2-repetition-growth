"""Independent validator for the sealed evaluation run.

Built only from the raw JSONL in a run directory, PROTOCOL.md and the repetition
rule in metrics/repetition.py of github.com/ari-holtzman/degen at 0acfd2d.
Imports nothing from src/ or scripts/.

Usage:
  python3 validate/validate_eval.py                       # validate results/eval, write results/eval-validation.json
  python3 validate/validate_eval.py --compare results/rerun-1   # compare a rerun, write results/rerun.json
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EOS = 50256  # GPT-2 <|endoftext|>, the SEP token the paper's repetition.py strips
METHODS = ["greedy", "pure", "nucleus0.95", "human"]
FILES = ["reinforce-all.jsonl"] + [f"decode-{m}.jsonl" for m in METHODS]
WEBTEXT_SHA = "934921a11915ffee16ecba791777dafa66cea5fe9cd2ecceb9776a41b1717f4c"
MODEL_SHA = "248dfc3911869ec493c76e65bf2fcf7f615828b0254c12b473182f0f81d3a707"
N, START, DEV_LAST, R = 30, 1000, 22, 6
TOL_G = 1e-4       # PROTOCOL.md rerun tolerance per document
TOL_REPORT = 6e-4  # reported summary values are rounded to 4 decimals


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(run):
    return {f: [json.loads(x) for x in open(os.path.join(run, f)) if x.strip()] for f in FILES}


def repeats(tokens, max_n=90):
    """metrics/repetition.py: longest-repeating suffix n-gram; flagged if repeated >1 and n>=3, or >50 times."""
    gen = list(tokens)
    if gen and gen[-1] == EOS:
        gen.pop(-1)
    rev = list(reversed(gen))
    last = [0] * max_n
    for n in range(1, max_n + 1):
        k = 1
        while len(rev[n * k:n * (k + 1)]) == n and rev[n * k:n * (k + 1)] == rev[:n]:
            k += 1
        last[n - 1] = k
    best = max(range(max_n), key=lambda x: last[x])
    return last[best] > 1 and (best + 1 >= 3 or last[best] > 50)


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def binom_two_sided(k, n):
    pk = [math.comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in pk if p <= pk[k] * (1 + 1e-12)))


def mean_sd(xs):
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def growth(row):
    rp, ct = row["repeat"], row["control"]
    return (rp[5] - ct[5]) - (rp[1] - ct[1])


def recompute(data):
    rows = data["reinforce-all.jsonl"]
    g = [growth(r) for r in rows]
    gm, gsd = mean_sd(g)
    half = 1.96 * gsd / math.sqrt(len(g))
    d = [r["repeat"][5] - r["control"][5] for r in rows]
    dm, dsd = mean_sd(d)
    pos = sum(x > 0 for x in g)
    out = {"n": len(g), "growth_mean": gm, "growth_sd": gsd, "growth_ci95": [gm - half, gm + half],
           "growth_positive": pos, "growth_sign_test_p": binom_two_sided(pos, len(g)),
           "delta_mean": dm, "delta_sd": dsd, "delta_positive": sum(x > 0 for x in d),
           "monotone_r1_to_r5": sum(all(r["repeat"][i] <= r["repeat"][i + 1] for i in range(1, 5)) for r in rows),
           "mean_repeat_by_r": [sum(r["repeat"][i] for r in rows) / len(rows) for i in range(R)],
           "mean_control_by_r": [sum(r["control"][i] for r in rows) / len(rows) for i in range(R)],
           "target_met": gm - half > 0.10, "per_doc_growth": g, "repetition": {}}
    for m in METHODS:
        rs = data[f"decode-{m}.jsonl"]
        k = sum(repeats(r["tokens"]) for r in rs)
        out["repetition"][m] = {"n": len(rs), "repeating": k, "wilson95": wilson(k, len(rs)),
                                "mean_len": sum(len(r["tokens"]) for r in rs) / len(rs)}
    return out


def content_checks(data, summary):
    """Every check that does not depend on file hashes; corruption tests run these alone."""
    c = []

    def chk(name, ok, detail=""):
        c.append({"name": name, "ok": bool(ok), "detail": detail})

    lines = {f: [r["line"] for r in data[f]] for f in FILES}
    ref = lines["reinforce-all.jsonl"]
    chk("cohort size is 30 in every file", all(len(v) == N for v in lines.values()), str({f: len(v) for f, v in lines.items()}))
    chk("same document lines in the same order in every file", all(v == ref for v in lines.values()))
    chk("lines strictly increasing (file order, no duplicates)", all(a < b for a, b in zip(ref, ref[1:])))
    chk("cohort starts at line 1000 and has no development-slice line (0 to 22)",
        bool(ref) and ref[0] == START and min(ref) > DEV_LAST, f"first {ref[:1]}, min {min(ref) if ref else None}")
    rows = data["reinforce-all.jsonl"]
    chk("6 repeat and 6 control values per document", all(len(r["repeat"]) == R and len(r["control"]) == R for r in rows))
    chk("identity: repeat_0 equals control_0 (same input)", all(r["repeat"][0] == r["control"][0] for r in rows))
    chk("all mean log probs finite and at most 0",
        all(math.isfinite(x) and x <= 0 for r in rows for x in r["repeat"] + r["control"]))
    for m in METHODS:
        rs = data[f"decode-{m}.jsonl"]
        chk(f"{m}: method field", all(r.get("method") == m for r in rs))
        chk(f"{m}: 1 to 100 tokens per completion", all(1 <= len(r["tokens"]) <= 100 for r in rs))
        if m == "human":
            chk("human: logps null, 40 to 100 tokens each (usable rule: at least 40 after the context)",
                all(r["logps"] is None and 40 <= len(r["tokens"]) <= 100 for r in rs))
        else:
            chk(f"{m}: one log prob per generated token, each at most 0",
                all(len(r["logps"]) == len(r["tokens"]) and all(x <= 0 for x in r["logps"]) for r in rs))
        bad = [r["line"] for r in rs if repeats(r["tokens"]) != r["repeats"]]
        chk(f"{m}: stored repetition flags equal the paper rule recomputed", not bad, f"mismatched lines {bad}")
    rec = recompute(data)
    s = summary["reinforce"]
    for key in ("growth_mean", "growth_sd", "delta_mean", "delta_sd"):
        chk(f"reported {key} recomputed", abs(rec[key] - s[key]) <= TOL_REPORT, f"{rec[key]:.6f} vs {s[key]}")
    chk("reported growth 95% interval recomputed",
        all(abs(a - b) <= TOL_REPORT for a, b in zip(rec["growth_ci95"], s["growth_ci95"])),
        f"{[round(x, 4) for x in rec['growth_ci95']]} vs {s['growth_ci95']}")
    for key in ("n", "growth_positive", "delta_positive", "monotone_r1_to_r5"):
        chk(f"reported count {key} recomputed", rec[key] == s[key], f"{rec[key]} vs {s[key]}")
    for key in ("mean_repeat_by_r", "mean_control_by_r"):
        chk(f"reported {key} recomputed", all(abs(a - b) <= TOL_REPORT for a, b in zip(rec[key], s[key])))
    for m in METHODS:
        sm, rm = summary["repetition"][m], rec["repetition"][m]
        chk(f"{m}: reported repeating count and n recomputed", (rm["repeating"], rm["n"]) == (sm["repeating"], sm["n"]),
            f"{rm['repeating']}/{rm['n']} vs {sm['repeating']}/{sm['n']}")
        chk(f"{m}: reported Wilson interval and mean length recomputed",
            all(abs(a - b) <= TOL_REPORT for a, b in zip(rm["wilson95"], sm["wilson95"]))
            and abs(rm["mean_len"] - sm["mean_len"]) <= 0.05)
    chk("sign test p below 0.05 with at least 21 of 30 positive (PROTOCOL floor)",
        rec["growth_positive"] >= 21 and rec["growth_sign_test_p"] < 0.05, f"p {rec['growth_sign_test_p']:.3g}")
    return c, rec


def receipt_checks(run):
    c = []
    for f in FILES:
        rp = os.path.join(run, "receipts", f.replace(".jsonl", ".json.gz"))
        if not os.path.exists(rp):
            c.append({"name": f"receipt for {f}", "ok": False, "detail": "missing"})
            continue
        r = json.load(gzip.open(rp))
        cmd = r["cmd"]
        hashes = sorted(r.get("input_sha256", {}).values())
        ok = (r["returncode"] == 0 and cmd[cmd.index("--start") + 1] == str(START) and cmd[cmd.index("--n") + 1] == str(N)
              and hashes == sorted([WEBTEXT_SHA, MODEL_SHA]))
        c.append({"name": f"receipt {f}: exit 0, start 1000, n 30, data and model sha256 as in PROTOCOL.md", "ok": ok})
    return c


def corruption_tests(data, summary):
    def rejected(mut):
        d = copy.deepcopy(data)
        mut(d)
        try:
            checks, _ = content_checks(d, summary)
        except Exception as e:  # a malformed record is also a rejection
            return True, f"raised {type(e).__name__}"
        failed = [x["name"] for x in checks if not x["ok"]]
        return bool(failed), "; ".join(failed[:3])

    def reorder(d):
        rs = d["reinforce-all.jsonl"]
        rs[0], rs[1] = rs[1], rs[0]

    def score(d):
        d["reinforce-all.jsonl"][3]["repeat"][5] -= 0.5

    def member(d):
        for f in FILES:
            d[f][-1]["line"] = 5

    def drop(d):
        for f in FILES:
            d[f].pop(7)

    def flip(d):
        r = d["decode-greedy.jsonl"][0]
        r["repeats"] = not r["repeats"]

    def swap_r(d):
        rp = d["reinforce-all.jsonl"][2]["repeat"]
        rp[1], rp[5] = rp[5], rp[1]

    out = []
    for name, fn in [("reorder two documents", reorder), ("change one repeat_5 score by 0.5", score),
                     ("replace a cohort document with a development-slice line", member), ("drop one document", drop),
                     ("flip one greedy repetition label", flip), ("swap repeat_1 and repeat_5 in one document", swap_r)]:
        ok, why = rejected(fn)
        out.append({"name": name, "rejected": ok, "detail": why})
    return out


def validate(run, summary_path, out_path):
    data = load(run)
    summary = json.load(open(summary_path))
    inputs = {os.path.relpath(os.path.join(run, f), PKG): sha(os.path.join(run, f)) for f in FILES}
    inputs[os.path.relpath(summary_path, PKG)] = sha(summary_path)
    checks, rec = content_checks(data, summary)
    checks += receipt_checks(run)
    ct = corruption_tests(data, summary)
    passed = all(x["ok"] for x in checks) and all(t["rejected"] for t in ct)
    rec.pop("per_doc_growth")
    record = {"validator": "validate/validate_eval.py", "inputs": inputs, "passed": passed, "checks": checks,
              "corruption_tests": ct, "recomputed": {"primary_endpoint": rec["growth_mean"], **rec}}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [x["name"] for x in checks if not x["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in ct), "of": len(ct)}))
    return passed


def compare(orig, new, out_path, commands):
    a, b = load(orig), load(new)
    diffs, compared = [], []
    la = [r["line"] for r in a["reinforce-all.jsonl"]]
    lb = [r["line"] for r in b["reinforce-all.jsonl"]]
    if la != lb:
        diffs.append({"field": "reinforce-all.jsonl lines", "original": la, "rerun": lb})
    ga = [growth(r) for r in a["reinforce-all.jsonl"]]
    gb = [growth(r) for r in b["reinforce-all.jsonl"]]
    worst = max((abs(x - y) for x, y in zip(ga, gb)), default=float("inf"))
    compared.append("reinforce-all.jsonl per-document G")
    if len(ga) != len(gb) or worst > TOL_G:
        diffs.append({"field": "per-document G", "max_abs_diff": worst, "tolerance": TOL_G})
    worst_raw = max(abs(x - y) for ra, rb in zip(a["reinforce-all.jsonl"], b["reinforce-all.jsonl"])
                    for x, y in zip(ra["repeat"] + ra["control"], rb["repeat"] + rb["control"]))
    ra, rb = recompute(a), recompute(b)
    detail = {"max_abs_diff_G": worst, "max_abs_diff_raw_curves": worst_raw,
              "growth_mean": [ra["growth_mean"], rb["growth_mean"]]}
    tol = {"per-document G": f"abs diff at most {TOL_G} nats per token", "greedy repeating count": "exact",
           "sampled and human repeating counts": "exact expected; up to 2 of 30 accepted"}
    for m in METHODS:
        ka, kb = ra["repetition"][m]["repeating"], rb["repetition"][m]["repeating"]
        compared.append(f"decode-{m}.jsonl repeating count")
        same_tokens = sum(x["tokens"] == y["tokens"] for x, y in zip(a[f"decode-{m}.jsonl"], b[f"decode-{m}.jsonl"]))
        detail[f"{m}_repeating"] = [ka, kb]
        detail[f"{m}_identical_token_sequences"] = f"{same_tokens}/{len(a[f'decode-{m}.jsonl'])}"
        limit = 0 if m in ("greedy", "human") else 2
        if abs(ka - kb) > limit or len(b[f"decode-{m}.jsonl"]) != N:
            diffs.append({"field": f"{m} repeating count", "original": ka, "rerun": kb, "allowed": limit})
    record = {"label": "clean rerun", "environment": "same locked environment/.venv (uv.lock, torch 2.5.1), no rebuild; "
              "PYTHONDONTWRITEBYTECODE=1, python -B, fresh empty HF_HOME, HF offline, 4 torch threads as in the run",
              "commands": commands, "rerun_dir": os.path.relpath(new, PKG), "compared": compared,
              "excluded_fields": ["progress.jsonl timings", "receipt seconds"], "tolerances": tol,
              "matched": not diffs, "differences": diffs, "detail": detail}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": not diffs, "differences": diffs, **detail}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.compare:
        cmd = ["cd ../../toolkit && python3 -m prt heavy -- /bin/sh "
               f"{PKG}/validate/rerun.sh", f"python3 validate/validate_eval.py --compare {a.compare}"]
        compare(os.path.join(PKG, "results", "eval"), os.path.join(PKG, a.compare),
                a.out or os.path.join(PKG, "results", "rerun.json"), cmd)
    else:
        ok = validate(os.path.join(PKG, "results", "eval"), os.path.join(PKG, "results", "eval-summary.json"),
                      a.out or os.path.join(PKG, "results", "eval-validation.json"))
        sys.exit(0 if ok else 1)
