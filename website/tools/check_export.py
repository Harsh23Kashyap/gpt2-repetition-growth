"""Check an exported case record against the bundled data.json: provenance, claim ids and every value.

Usage: python3 website/tools/check_export.py record.json [data.json]
Exit 0 when the record matches; exit 1 with the reasons otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    rec = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(
        p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own data_sha256")
    if rec.get("schema") != 1:
        problems.append("schema is not 1")
    if rec.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the bundled data")
    if rec.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in the data")
    case = next((c for c in data["cases"] if c["id"] == rec.get("case_id")), None)
    if case is None:
        problems.append(f"unknown case_id {rec.get('case_id')}")
    else:
        for key in ("growth", "repeat", "control"):
            if rec.get(key) != case[key]:
                problems.append(f"{key} differs from the case in data.json")
        flags = {m: v["repeats"] for m, v in case["completions"].items()}
        if rec.get("loop_flags") != flags:
            problems.append("loop_flags differ from the case in data.json")
        if rec.get("method_shown") not in flags:
            problems.append("method_shown is not one of the saved decoders")
        g = (case["repeat"][5] - case["control"][5]) - (case["repeat"][1] - case["control"][1])
        if abs(g - case["growth"]) > 2e-3:
            problems.append("growth does not follow from the rounded curves")
    if rec.get("cohort_growth_mean") != data["cohort"]["growth_mean"]:
        problems.append("cohort_growth_mean differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", rec.get("case_id"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
