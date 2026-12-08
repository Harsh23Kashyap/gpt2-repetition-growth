"""Decode the saved token ids of every evaluation completion into text with the GPT-2 tokenizer, once.

Run with the package environment (it needs the tokenizers library): environment/.venv/bin/python website/build/decode_texts.py
Writes website/build/texts.json with the sha256 of each source file so project_data.py can refuse stale text.
Email addresses in the decoded text are replaced with [email removed] before anything is written; the
token ids, repetition flags and every number are untouched. The count of replacements is kept in texts.json.
"""
import hashlib
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
from degen_lib import MODEL_DIR  # noqa: E402
from transformers import GPT2TokenizerFast  # noqa: E402

METHODS = ["greedy", "pure", "nucleus0.95", "human"]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
REDACTED = "[email removed]"


def main():
    tok = GPT2TokenizerFast.from_pretrained(MODEL_DIR)
    out = {"sources": {}, "texts": {}, "emails_removed": []}
    for m in METHODS:
        rel = f"results/eval/decode-{m}.jsonl"
        path = os.path.join(PKG, rel)
        out["sources"][rel] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        for line in open(path):
            row = json.loads(line)
            text, n = EMAIL.subn(REDACTED, tok.decode(row["tokens"]))
            if n:
                out["emails_removed"].append({"line": row["line"], "method": m, "count": n})
            out["texts"].setdefault(str(row["line"]), {})[m] = {"text": text, "repeats": bool(row["repeats"])}
    with open(os.path.join(os.path.dirname(__file__), "texts.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("decoded", len(out["texts"]), "documents;", sum(e["count"] for e in out["emails_removed"]), "email addresses removed")


if __name__ == "__main__":
    main()
