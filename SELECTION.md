# Paper selection

Express depth: 2 candidates shortlisted, the first one that passed the feasibility gate was taken. No wider survey was run. Checked 2026-12-05.

Gate: CPU-only Apple laptop, free tools, pip code, public data, primary experiment plus its clean rerun under about 30 minutes, at a scale where the effect still shows.

## Candidate 1: The Curious Case of Neural Text Degeneration

- Venue and year: ICLR 2020 (arXiv 1904.09751 v2)
- Authors: Ari Holtzman (first author; University of Washington Paul G. Allen School and Allen Institute for AI), Jan Buys (University of Washington and University of Cape Town), Li Du (University of Washington), Maxwell Forbes (University of Washington and Allen Institute for AI), Yejin Choi (University of Washington and Allen Institute for AI). Affiliations as printed in the arXiv source, file final.tex.
- Open access: https://arxiv.org/abs/1904.09751
- Code: https://github.com/ari-holtzman/degen at commit 0acfd2d0ba8484e24e9c5241f75f34be15ef2609, license GPL-3.0 (LICENSE file read). Pip only: torch, transformers, numpy, scipy, nltk, tqdm, spacy.
- Data: WebText held-out split from https://github.com/openai/gpt-2-output-dataset, MIT license (LICENSE file read); webtext.test.jsonl is 13,478,245 bytes. Model: GPT-2 small, https://huggingface.co/openai-community/gpt2, MIT license per its model card, safetensors weights (kept in the shared cache).
- Feasibility gate:
  - Authorship: pass, first author.
  - Access: pass, arXiv PDF and LaTeX source.
  - Artifact: pass, licensed code with the decoding loop and the repetition, Zipf, Self-BLEU and perplexity metric scripts.
  - Data: pass, public and licensed.
  - Compute fit: pass by estimate, not yet measured. The paper used GPT-2 Large (762M parameters) and 5,000 completions of up to 200 tokens per method. The scaled version is GPT-2 small (124M), about 5 decoding methods (greedy, pure sampling, top-k 40, top-k 40 with t 0.7, nucleus p 0.95), about 50 short completions per method. This is a small decoding experiment, not hundreds of local LLM completions; the stage that writes the protocol must time one batch first and cut the count if one run would pass 15 minutes.
  - Scale: pass by expectation. The reported gaps are large (Table 1: greedy repetition 73.66% against human 0.28% and nucleus 0.36%; greedy perplexity 1.50 against human 12.38 and nucleus 13.13), so the ordering should show at 50 completions per method with a smaller model. This is a hypothesis to test, not a result.
- Substance scores: scientific value 26/30, centrality 25/25 (his best-known paper, named on his official page), headroom 14/20, scale invariance 12/15, application and fit 9/10. Total 86/100.

## Candidate 2: Surface Form Competition: Why the Highest Probability Answer Isn't Always Right

- Venue and year: EMNLP 2021 (arXiv 2104.08315)
- Authors: Ari Holtzman and Peter West (equal contribution), with Vered Shwartz, Yejin Choi and Luke Zettlemoyer. Affiliations not verified at this depth because the first candidate passed.
- Code: https://github.com/peterwestuw/surface-form-competition. No LICENSE file at the root of either the main or master branch (raw fetch on 2026-12-05 returned nothing), so the code could be used only in private/.
- Feasibility gate: not completed. Stopped once candidate 1 passed.
- Substance scores: not scored.

## Chosen paper

Chosen paper: The Curious Case of Neural Text Degeneration (arXiv 1904.09751 v2, ICLR 2020).

Why it won: it passed the gate first, it is the paper his official page names, its code is GPL-3.0 and pip-installable, its data and model are public under MIT, and its main claim (maximization decoding repeats itself, and truncating the tail with top-p brings the statistics close to human text) is a decoding experiment that a small model on a CPU can test. Expected limits at this scale: a 124M model instead of 762M, about 50 instead of 5,000 completions per method, and no HUSE score because it needs human annotation.
