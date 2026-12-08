# Baseline fidelity

Written 2026-12-05 before the baseline ran. Results are appended under Verdict.

## Reported

Holtzman et al., ICLR 2020 (arXiv 1904.09751 v2), Table 1, column "Repetition %": the share of 5,000 conditional generations (GPT-2 Large, 762M parameters, up to 200 tokens, contexts from held-out WebText) that end in a repeating loop.

- Greedy: 73.66%
- Top-k 40 with t 0.7: 8.86%
- Top-k 40: 0.78%
- Nucleus p 0.95: 0.36%
- Human text: 0.28%
- Pure sampling: 0.22%

The released generations linked from the repository README (Google Drive file 1add49ypQLPC8ddGAbLcQVVfXnwAXkkMz) returned HTTP 404 on 2026-12-05, so a released-output replay is not possible. The baseline is a small fresh run instead.

## Ours

- Model GPT-2 small (124M parameters, revision 607a30d) instead of GPT-2 Large.
- Development slice: the first 20 usable documents of webtext.test.jsonl from line 0 (usable = non-empty first paragraph and at least 40 tokens after it). 20 completions per method instead of 5,000.
- Context: first paragraph cut to 40 tokens. The paper used first paragraphs of 1 to 40 tokens; our cut keeps paragraphs longer than 40 tokens instead of dropping them.
- Up to 100 new tokens (the paper used 200), stopping at the end-of-text token. "Human" is the next 100 tokens of the same document. The cut was made before the run after one timing probe: under the shared machine load on 2026-12-05 (load average about 64 on 14 cores) a 200-token completion took 20 to 34 s.
- Repetition rule: the one in metrics/repetition.py of the degen repository at 0acfd2d (the generation ends in a phrase of 3 or more tokens repeated at least twice, or any phrase repeated more than 50 times), reimplemented. The Figure 9 caption describes repetition differently; Table 1 is compared with the script's rule.
- Methods run: greedy, pure sampling, nucleus p 0.95, plus human text. Top-k 40, top-k 40 with t 0.7, beam search, stochastic beam search, top-k 640 and sampling with t 0.9 are left out to save time.
- One seed per completion: 1000 times the method index plus the document index.

## Tolerance

Stated before running. With 20 completions per method only large gaps can be resolved, so the check is on the ordering at the two ends:

1. Greedy repetition fraction at least 0.40 (8 of 20 or more).
2. Nucleus p 0.95 repetition fraction at most 0.10 (2 of 20 or fewer).
3. Greedy minus nucleus at least 0.30.
4. Pure sampling and human text each at most 0.10.

Top-k 40 with t 0.7 is not run: telling 8.86% from 0.36% needs far more than 20 completions.

If 1 to 4 hold, the pipeline reproduces the reported ordering at this scale. If any fails, the discrepancy is recorded here and the protocol design is changed before the seal.

## Verdict

Filled 2026-12-05 after the run (actual local execution, results/baseline-dev, one gzip receipt per method in results/baseline-dev/receipts, per-document progress in results/baseline-dev/progress.jsonl).

| Method | Repeating / n | Fraction | Wilson 95% | Mean length (tokens) | Paper, Table 1 |
|---|---|---|---|---|---|
| Greedy | 14 / 20 | 0.70 | 0.48 to 0.85 | 95.2 | 73.66% |
| Pure sampling | 0 / 20 | 0.00 | 0.00 to 0.16 | 95.8 | 0.22% |
| Nucleus p 0.95 | 0 / 20 | 0.00 | 0.00 to 0.16 | 86.2 | 0.36% |
| Human | 0 / 20 | 0.00 | 0.00 to 0.16 | 97.4 | 0.28% |

Checks against the tolerance: 1 greedy 0.70, at least 0.40: pass. 2 nucleus 0.00, at most 0.10: pass. 3 greedy minus nucleus 0.70, at least 0.30: pass. 4 pure and human 0.00 each, at most 0.10: pass.

Verdict: within tolerance. The pipeline reproduces the reported ordering at the two ends (greedy far above nucleus, pure sampling and human text) with GPT-2 small, 20 documents and 100-token completions. The greedy fraction (0.70) is close to the paper's 0.7366, but with n 20 the interval runs from 0.48 to 0.85, so this is agreement in ordering, not in the exact value. Wall time: greedy 229 s, pure 207 s, nucleus 242 s, human 6 s.

Discriminating power for the decoding replication at the evaluation size of 30: if greedy stays near 0.70 (21 of 30, Wilson 0.52 to 0.83) and nucleus near 0 (0 of 30, Wilson 0.00 to 0.11), the intervals do not overlap, so 30 documents can show the ordering.
