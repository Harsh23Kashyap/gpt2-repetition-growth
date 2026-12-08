"""Worker: decode or score one split and write a new JSONL file (never overwrites)."""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import torch  # noqa: E402

import degen_lib as L  # noqa: E402
from prt import integrity  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--kind", choices=["decode", "reinforce"], required=True)
    ap.add_argument("--method", choices=sorted(L.METHODS) + ["human"])
    ap.add_argument("--max-new", type=int, default=L.GEN_MAX)
    ap.add_argument("--out", required=True)
    ap.add_argument("--progress", required=True)
    a = ap.parse_args()
    torch.set_num_threads(4)
    tok, model = L.load_model()
    docs = L.load_documents(tok, a.start, a.n)
    method_index = (sorted(L.METHODS) + ["human"]).index(a.method) if a.method else 0
    with integrity.open_new(a.out) as f:
        for i, d in enumerate(docs):
            t0 = time.time()
            if a.kind == "reinforce":
                row = L.self_reinforcement(model, d)
            elif a.method == "human":
                row = {"line": d["line"], "tokens": d["human"][:a.max_new], "logps": None}
            else:
                toks, logps = L.generate(model, d["context"], tok.eos_token_id, a.method, seed=1000 * method_index + i,
                                        max_new=a.max_new)
                row = {"line": d["line"], "tokens": toks, "logps": logps}
            if a.kind == "decode":
                row["repeats"] = L.repetition(row["tokens"], tok.eos_token_id)
                row["method"] = a.method
            f.write(json.dumps(row) + "\n")
            integrity.append_progress(a.progress, {"i": i, "line": d["line"], "kind": a.kind, "method": a.method,
                                                   "seconds": round(time.time() - t0, 3)})
    print(json.dumps({"docs": len(docs), "out": a.out}))


if __name__ == "__main__":
    main()
