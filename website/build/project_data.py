"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import re

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
TEXTS = os.path.join(os.path.dirname(__file__), "texts.json")
CLAIM_IDS = ["C1", "C2", "C4", "C5", "C7"]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def growth(rep, ctl):
    return (rep[5] - ctl[5]) - (rep[1] - ctl[1])


def build_cases(validation):
    texts = json.load(open(TEXTS))
    for rel, digest in texts["sources"].items():
        assert validation["inputs"].get(rel) == digest, f"texts.json was decoded from a different {rel}"
    cases = []
    for line in open(os.path.join(PKG, "results", "eval", "reinforce-all.jsonl")):
        row = json.loads(line)
        key = str(row["line"])
        t = texts["texts"][key]
        cases.append({
            "id": f"webtext-test-{key}",
            "opening": " ".join(t["human"]["text"].split()[:9]),
            "repeat": [round(v, 3) for v in row["repeat"]],
            "control": [round(v, 3) for v in row["control"]],
            "growth": round(growth(row["repeat"], row["control"]), 3),
            "completions": {m: t[m] for m in ("greedy", "pure", "nucleus0.95", "human")},
        })
    return cases


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    validation = json.load(open(os.path.join(PKG, "results", "eval-validation.json")))
    rec = validation["recomputed"]
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "case_claim_ids": CLAIM_IDS,
        "cohort": {"mean_repeat": [round(v, 3) for v in rec["mean_repeat_by_r"]], "mean_control": [round(v, 3) for v in rec["mean_control_by_r"]], "growth_mean": round(rec["growth_mean"], 3), "n": rec["n"]},
        "cases": build_cases(validation),
        "emails_removed": json.load(open(TEXTS)).get("emails_removed", []),
    }
    assert not EMAIL.search(json.dumps(data["cases"])), "an email address is left in the case text; rerun decode_texts.py"
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
