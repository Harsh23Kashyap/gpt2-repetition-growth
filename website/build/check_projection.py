"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    rec = json.load(open(os.path.join(PKG, "results", "eval-validation.json")))["recomputed"]
    coh = data["cohort"]
    if coh["n"] != rec["n"] or abs(coh["growth_mean"] - rec["growth_mean"]) > 5e-4:
        problems.append("cohort n or growth mean differs from eval-validation.json")
    for a, b in ((coh["mean_repeat"], rec["mean_repeat_by_r"]), (coh["mean_control"], rec["mean_control_by_r"])):
        if len(a) != len(b) or any(abs(x - y) > 5e-4 for x, y in zip(a, b)):
            problems.append("cohort mean curve differs from eval-validation.json")
    raw = [json.loads(l) for l in open(os.path.join(PKG, "results", "eval", "reinforce-all.jsonl"))]
    if len(raw) != len(data["cases"]):
        problems.append("case count differs from reinforce-all.jsonl")
    decoded = {}
    for m in ("greedy", "pure", "nucleus0.95", "human"):
        for l in open(os.path.join(PKG, "results", "eval", f"decode-{m}.jsonl")):
            r = json.loads(l)
            decoded.setdefault(r["line"], {})[m] = bool(r["repeats"])
    for case, row in zip(data["cases"], raw):
        if case["id"] != f"webtext-test-{row['line']}":
            problems.append(f"case order differs at {case['id']}")
            continue
        g = (row["repeat"][5] - row["control"][5]) - (row["repeat"][1] - row["control"][1])
        if abs(case["growth"] - g) > 5e-4:
            problems.append(f"{case['id']}: growth differs")
        for k in ("repeat", "control"):
            if any(abs(x - y) > 5e-4 for x, y in zip(case[k], row[k])) or len(case[k]) != len(row[k]):
                problems.append(f"{case['id']}: {k} curve differs")
        for m, flag in decoded[row["line"]].items():
            if case["completions"][m]["repeats"] != flag:
                problems.append(f"{case['id']}: {m} repetition flag differs")
    if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", json.dumps(data)):
        problems.append("an email address is in data.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
