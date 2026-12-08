# Protocol: does the repetition feedback loop grow with each copy in GPT-2 small?

## Status at registration

UNRUN; locally frozen on 2026-12-05 with `python3 -m prt seal`. Before the seal only the development slice (webtext.test.jsonl lines 0 to 22, 20 usable documents) and the timing probe (lines 0 to 2) were looked at; see results/exposure-ledger.md. No evaluation-cohort document has been scored or decoded.

## Question

Holtzman et al. (ICLR 2020, arXiv 1904.09751 v2, Figure 4, final.tex line 179) say the probability of a repeated phrase "increases with each repetition, creating a positive feedback loop", shown for one phrase. Does that growth hold across documents once context length is held fixed, or does a single copy explain the effect?

## Hypothesis

Growth G is greater than 0.10 nats per token, where for each document

G = (repeat_5 minus control_5) minus (repeat_1 minus control_1)

and repeat_r is the mean per-token log probability GPT-2 small assigns to segment S after the context followed by r copies of S, and control_r is the same quantity after the context followed by r copies of a different segment S2 of the same length.

## Data

- Text: webtext.test.jsonl from https://github.com/openai/gpt-2-output-dataset (MIT), sha256 934921a11915ffee16ecba791777dafa66cea5fe9cd2ecceb9776a41b1717f4c.
- Model: GPT-2 small, https://huggingface.co/openai-community/gpt2 revision 607a30d783dfa663caf39e06633721c8d4cfcd7e (MIT), model.safetensors sha256 248dfc3911869ec493c76e65bf2fcf7f615828b0254c12b473182f0f81d3a707.
- Per document: context = first paragraph (text before the first newline), cut to 40 tokens. S = the first 20 tokens of the text after that paragraph; S2 = the next 20 tokens.

## Evaluation cohort

Rule fixed now: the first 30 usable documents of webtext.test.jsonl in file order from line 1000 (usable = non-empty first paragraph and at least 40 tokens after it). The development slice (from line 0, 20 usable documents, ending at line 22) does not overlap. Selection is in src/degen_lib.py, `load_documents`.

## Methods

For each cohort document and r from 0 to 5, one forward pass of GPT-2 small (float32, CPU) over context + S * r + S and one over context + S2 * r + S, reading the log probability of every token of the final S (src/degen_lib.py, `self_reinforcement`). No sampling, so no seed enters the primary endpoint.

Secondary decoding run on the same 30 documents: greedy, pure sampling and nucleus p 0.95, up to 100 new tokens each, plus the next 100 human tokens; repetition flagged with the rule of metrics/repetition.py in github.com/ari-holtzman/degen at 0acfd2d (reimplemented in `repetition`). Sampling seed per completion: 1000 times the method index plus the document index, with the index taken from the sorted method names followed by human (greedy 0, nucleus0.95 1, pure 2, human 5, which is not sampled).

## Control

The strongest equally informed control is the same target segment S after the same number of tokens of different text from the same document (r copies of S2). It matches prefix length, topic and source, and differs only in whether S itself was seen. Growth is measured against the control at both 1 and 5 copies, so a general context-length effect cancels.

## Primary endpoint

Mean of G over the 30 cohort documents, in nats per token, with a 95% interval of mean plus or minus 1.96 SD / sqrt(n). Numerical target: interval lower bound above 0.10.

## Analysis plan

- Independent unit: the document (30). Each document contributes one G; no clustering beyond that, since documents are separate web pages.
- Precision floor and cohort size: on the development slice G had mean 1.185 and SD 0.462 (19 of 20 positive). A 95% interval half-width of at most 0.20 nats needs n of at least (1.96 * 0.462 / 0.20)^2 = 21.3, so 22. 30 documents gives an expected half-width of 0.165 and leaves room if the SD on the cohort is up to 36% larger than on the development slice.
- Minimum detectable effect at n 30, alpha 0.05 two-sided, power 0.8, SD 0.462: 2.8 * 0.462 / sqrt(30) = 0.24 nats above the 0.10 margin.
- Sign count: the number of documents with G above 0 is reported with an exact binomial test against 0.5 (the discordant-pair floor: at least 21 of 30 positive for p below 0.05).
- Tie: the whole 95% interval within plus or minus 0.10. Failure: interval upper bound below minus 0.10. Anything else that misses the target is inconclusive.
- Design change before the seal (recorded here): the first endpoint was repeat_5 minus control_5. On the development slice it was 3.69 nats per token (SD 1.30, 20 of 20 positive), and repeat_1 minus control_1 already accounted for 2.50 of it, so that endpoint measured single-copy copying and could not separate it from a loop that grows with each copy. G removes the single-copy part.
- Analysis code: scripts/summarize.py reads the raw JSONL and reports G, its interval and the sign count.

## Secondary measures

- Mechanism check: the share of documents whose repeat curve is non-decreasing from 1 to 5 copies (repeat_1 at most repeat_2 at most ... repeat_5). On the development slice this was 20 of 20.
- repeat_1 minus control_1 (single-copy effect), and the mean repeat and control curves for r 0 to 5.
- Decoding replication: repetition fraction with Wilson 95% intervals for greedy, pure sampling, nucleus p 0.95 and human text on the 30 documents, compared with Table 1 of the paper (73.66%, 0.22%, 0.36%, 0.28%).

## Costs

CPU only. Development timings under a load average of about 64 on 14 cores: the self-reinforcement measure took 134 s for 20 documents, so about 3.5 minutes for 30; a 100-token completion took roughly 5 to 15 s, so 90 completions take roughly 10 to 25 minutes. No paid service, no network during the run.

## Rerun tolerance

The primary endpoint uses no sampling, so a clean rerun must reproduce each document's G within 1e-4 nats per token (float32 CPU arithmetic may differ in the last digits across thread counts). Secondary repetition counts for greedy must match exactly; for sampled methods, with the same seeds, torch version and thread count, they should match exactly, and a difference of up to 2 of 30 completions per method is accepted if thread scheduling changes the sampling.

## Failure handling

- A runner job that exits non-zero stops the stage; its receipt and partial JSONL are kept. A fix goes in AMENDMENT-1.md and the rerun writes to a new directory; results/eval is never overwritten (run_stage.py refuses).
- If fewer than 30 usable documents exist from line 1000 (not expected; the file has 5,000), the run uses all that exist and reports the count.
- If the seal check fails, the runner refuses to start.

## Validation scope

A separate validator, written by a different agent from the raw JSONL, this protocol and the paper, recomputes G, the interval, the sign count and the repetition flags without importing src/degen_lib.py or scripts/. Only GPT-2 small and 20-token human segments are covered; the result says nothing about GPT-2 Large, other segment lengths, sampled phrases or beam search.

## Unrun

- The evaluation run itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_stage.py eval`
- Its summary: `environment/.venv/bin/python scripts/summarize.py results/eval`
- Top-k 40, top-k 40 with t 0.7, beam search, stochastic beam search, Self-BLEU, Zipf and HUSE from Table 1.
- 200-token completions as in the paper (cut to 100 for time).
- Literature search for later quantitative work on the feedback loop.
