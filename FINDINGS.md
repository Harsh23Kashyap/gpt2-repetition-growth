# Findings: does the repetition feedback loop grow with each copy in GPT-2 small?

Labels: actual local execution, separately implemented local validation, clean rerun. Model GPT-2 small (124M parameters), 30 documents from the WebText test split (lines 1000 onward), protocol locally frozen before the run.

## Primary result

Holtzman et al. (ICLR 2020, Figure 4) show for one phrase that each repetition makes the next one more likely. We tested this across 30 documents with context length held fixed. Growth G is the gain in the log probability of a 20-token segment S from 1 to 5 earlier copies of S, minus the same change when the 1 to 5 earlier copies are of a different 20-token segment from the same document.

- Mean G: 1.345 nats per token (SD 0.473, n 30), 95% interval 1.176 to 1.514. The registered target was a lower bound above 0.10, so the target was met.
- G was above 0 in 29 of 30 documents (exact two-sided binomial p 5.8e-8).

## Control beside it

The control is the same segment S after the same number of tokens of different text from the same document.

- Mean log probability of S, from 0 to 5 earlier copies of S: -3.693, -1.322, -0.427, -0.181, -0.097, -0.070.
- Same, with 0 to 5 copies of the other segment instead: -3.693, -3.777, -3.630, -3.714, -3.816, -3.870.
- The control stays flat while the repeat curve rises. At 5 copies the gap is 3.799 nats per token (positive in 30 of 30 documents). The single-copy gap is 2.454 of that, and the remaining 1.345 is the growth from copies 2 to 5.
- The repeat curve never fell from 1 to 5 copies in any of the 30 documents.

## Decoding check (secondary)

Repetition was flagged with the rule in metrics/repetition.py of the paper's repository (commit 0acfd2d), with completions of up to 100 tokens.

| Method | Repeating / n | Wilson 95% | Paper, Table 1 (GPT-2 Large, 5,000 texts) |
|---|---|---|---|
| Greedy | 21 / 30 | 0.521 to 0.833 | 73.66% |
| Pure sampling | 0 / 30 | 0 to 0.114 | 0.22% |
| Nucleus p 0.95 | 0 / 30 | 0 to 0.114 | 0.36% |
| Human text | 0 / 30 | 0 to 0.114 | 0.28% |

The ordering matches the paper: greedy far above the other three. With 30 texts per method, the three near-zero rates cannot be told apart.

## What failed

- The released generations linked from the repository returned HTTP 404 on 2026-12-05, so the baseline was a fresh run on 20 development documents and not a replay of the paper's outputs.
- The first endpoint, the gap at 5 copies alone, turned out on the development slice to be mostly single-copy copying (2.50 of 3.69 nats). It was replaced by G before the seal.
- The first sealed evaluation was started by a test after sealing and stopped by hand after 13 documents with no scores written. It is kept in results/aborted-eval-attempt-1 and described in AMENDMENT-1.md. The run was resealed with no change to the cohort, endpoint or analysis.

## Checks

- A validator written from the raw output files, the protocol and the paper's repetition script, without importing the run code, passed 48 of 48 checks and rejected 6 of 6 planted corruptions.
- A clean rerun in a fresh model cache reproduced every document's G exactly (largest difference 0.0, tolerance 1e-4) and the same tokens for every method in 30 of 30 documents.

## Limits

- One model (GPT-2 small, not GPT-2 Large as in the paper), one segment length (20 tokens of human text), up to 5 copies, 30 documents.
- Segments are taken from human text, not from phrases the model generated itself.
- Completions were cut to 100 tokens (the paper used 200) to fit the time available, which may lower repetition rates.

## Unrun

- Top-k 40, top-k 40 with t 0.7, beam search, stochastic beam search, Self-BLEU, Zipf coefficient and HUSE from Table 1.
- 200-token completions as in the paper.
- GPT-2 Large, other segment lengths and more than 5 copies.
- A literature search for later quantitative work on the feedback loop.
