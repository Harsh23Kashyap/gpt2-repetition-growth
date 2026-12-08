"""Decoding, repetition metric and the self-reinforcement measure for the scaled degeneration study.

Decoding rules follow Section 3 and 4 of Holtzman et al. (ICLR 2020, arXiv 1904.09751); the
repetition rule follows metrics/repetition.py in github.com/ari-holtzman/degen at 0acfd2d.
Written fresh for this package, no upstream code copied.
"""
import json
import math

import torch
import torch.nn.functional as F

CACHE = "../../cache"
MODEL_DIR = f"{CACHE}/models/openai-community-gpt2@607a30d783dfa663caf39e06633721c8d4cfcd7e"
WEBTEXT = f"{CACHE}/datasets/gpt-2-output-dataset/webtext.test.jsonl"

METHODS = {
    "greedy": {"greedy": True},
    "pure": {},
    "topk40": {"k": 40},
    "topk40_t0.7": {"k": 40, "t": 0.7},
    "nucleus0.95": {"p": 0.95},
}
DEV_START, DEV_N = 0, 20
EVAL_START = 1000
CTX_MAX = 40
GEN_MAX = 200
DEV_GEN_MAX = 100
BASELINE_METHODS = ["greedy", "pure", "nucleus0.95"]
SEG_LEN = 20
REPEATS = 5


def load_model():
    from transformers import GPT2LMHeadModel, GPT2TokenizerFast
    tok = GPT2TokenizerFast.from_pretrained(MODEL_DIR)
    model = GPT2LMHeadModel.from_pretrained(MODEL_DIR, use_safetensors=True)
    model.eval()
    return tok, model


def load_documents(tok, start, n, path=WEBTEXT):
    """Context = first paragraph cut to CTX_MAX tokens; human = the next GEN_MAX tokens of the same document.

    Documents are taken in file order from line `start`; a document is skipped when its first
    paragraph is empty or the remainder has fewer than 2 * SEG_LEN tokens.
    """
    docs = []
    with open(path) as f:
        for line_no, line in enumerate(f):
            if line_no < start:
                continue
            text = json.loads(line)["text"]
            first, _, rest = text.partition("\n")
            ctx = tok.encode(first)[:CTX_MAX]
            human = tok.encode(rest.lstrip("\n"))[:GEN_MAX]
            if not ctx or len(human) < 2 * SEG_LEN:
                continue
            docs.append({"line": line_no, "context": ctx, "human": human})
            if len(docs) == n:
                break
    return docs


def filter_probs(logits, greedy=False, k=None, t=None, p=None):
    if t is not None:
        logits = logits / t
    probs = F.softmax(logits, dim=-1)
    if greedy:
        out = torch.zeros_like(probs)
        out[probs.argmax()] = 1.0
        return out
    if k is not None:
        kth = torch.topk(probs, k).values[-1]
        probs = torch.where(probs < kth, torch.zeros_like(probs), probs)
    if p is not None:
        sorted_p, idx = torch.sort(probs, descending=True)
        cum = torch.cumsum(sorted_p, dim=-1)
        drop = cum > p
        drop[1:] = drop[:-1].clone()
        drop[0] = False
        sorted_p = torch.where(drop, torch.zeros_like(sorted_p), sorted_p)
        probs = torch.zeros_like(probs).scatter(0, idx, sorted_p)
    return probs / probs.sum()


@torch.no_grad()
def generate(model, context, eos, method, seed, max_new=GEN_MAX):
    """One continuation with a KV cache. Returns tokens and the full-model log probability of each."""
    gen = torch.Generator().manual_seed(seed)
    ids = torch.tensor([context])
    out = model(ids, use_cache=True)
    past, logits = out.past_key_values, out.logits[0, -1]
    tokens, logps = [], []
    for _ in range(max_new):
        probs = filter_probs(logits, **METHODS[method])
        nxt = int(torch.multinomial(probs, 1, generator=gen)) if not METHODS[method].get("greedy") else int(probs.argmax())
        tokens.append(nxt)
        logps.append(float(F.log_softmax(logits, dim=-1)[nxt]))
        if nxt == eos:
            break
        out = model(torch.tensor([[nxt]]), past_key_values=past, use_cache=True)
        past, logits = out.past_key_values, out.logits[0, -1]
    return tokens, logps


def repetition(tokens, eos=None, max_n=90):
    """Same rule as degen metrics/repetition.py: the generation ends in a phrase of length >= 3
    repeated at least twice, or any phrase repeated more than 50 times."""
    gen = list(tokens)
    if gen and eos is not None and gen[-1] == eos:
        gen.pop()
    rev = gen[::-1]
    best_n, best_r = 0, 1
    for n in range(1, max_n + 1):
        r = 1
        while len(rev[n * r:n * (r + 1)]) == n and rev[n * r:n * (r + 1)] == rev[:n]:
            r += 1
        if r > best_r:
            best_n, best_r = n, r
    return best_r > 1 and (best_n >= 3 or best_r > 50)


@torch.no_grad()
def segment_logprob(model, prefix, segment):
    """Mean log probability per token of `segment` given `prefix`."""
    ids = torch.tensor([prefix + segment])
    logp = F.log_softmax(model(ids).logits[0], dim=-1)
    start = len(prefix)
    vals = [float(logp[start + i - 1, segment[i]]) for i in range(len(segment))]
    return sum(vals) / len(vals)


def self_reinforcement(model, doc, repeats=REPEATS, seg_len=SEG_LEN):
    """Target S = first seg_len human tokens; control filler S2 = the next seg_len human tokens.

    repeat_r: log p(S | context + S * r); control_r: log p(S | context + S2 * r), same prefix length.
    """
    ctx, s, s2 = doc["context"], doc["human"][:seg_len], doc["human"][seg_len:2 * seg_len]
    rep = [segment_logprob(model, ctx + s * r, s) for r in range(repeats + 1)]
    ctl = [segment_logprob(model, ctx + s2 * r, s) for r in range(repeats + 1)]
    return {"line": doc["line"], "repeat": rep, "control": ctl}


def summarize_repetition(rows):
    n = len(rows)
    k = sum(1 for r in rows if r["repeats"])
    return {"n": n, "repeating": k, "fraction": k / n if n else math.nan}
