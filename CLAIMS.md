# Claims

Every sentence and number that will appear on the site or in the email. Evidence pointers are JSON pointers into the named file.

## C1

Across 30 WebText documents, the log probability GPT-2 small gives a 20-token segment grew by a mean of 1.345 nats per token from 1 to 5 earlier copies, beyond the change seen with copies of other text (95% interval 1.176 to 1.514).

- Label: actual local execution
- Evidence: results/eval-validation.json#/recomputed/growth_mean; results/eval-validation.json#/recomputed/growth_ci95; results/eval-validation.json#/recomputed/n
- Display values: 30, 20, 1.345, 1, 5, 95%, 1.176, 1.514

## C2

Growth was above 0 in 29 of 30 documents (exact two-sided binomial p 5.8e-8).

- Label: actual local execution
- Evidence: results/eval-validation.json#/recomputed/growth_positive; results/eval-validation.json#/recomputed/growth_sign_test_p
- Display values: 29, 30, 0, 5.8e-8

## C3

The registered target, a 95% interval lower bound above 0.10 nats per token, was met.

- Label: locally frozen
- Evidence: PROTOCOL.md; results/freeze.json; results/eval-validation.json#/recomputed/target_met
- Display values: 95%, 0.10

## C4

Mean log probability of the segment after 0 to 5 earlier copies of itself: -3.693, -1.322, -0.427, -0.181, -0.097, -0.070; after 0 to 5 copies of other text: -3.693, -3.777, -3.630, -3.714, -3.816, -3.870.

- Label: actual local execution
- Evidence: results/eval-validation.json#/recomputed/mean_repeat_by_r; results/eval-validation.json#/recomputed/mean_control_by_r
- Display values: 0, 5, -3.693, -1.322, -0.427, -0.181, -0.097, -0.070, -3.777, -3.630, -3.714, -3.816, -3.870

## C5

At 5 copies the gap over the control is 3.799 nats per token, positive in 30 of 30 documents; the single-copy gap is 2.454 of that.

- Label: actual local execution
- Evidence: results/eval-validation.json#/recomputed/delta_mean; results/eval-validation.json#/recomputed/delta_positive; results/eval-validation.json#/recomputed/mean_repeat_by_r/1; results/eval-validation.json#/recomputed/mean_control_by_r/1
- Display values: 5, 3.799, 30, 2.454

## C6

The repeat curve never fell from 1 to 5 copies in any of the 30 documents.

- Label: actual local execution
- Evidence: results/eval-validation.json#/recomputed/monotone_r1_to_r5
- Display values: 1, 5, 30

## C7

Greedy decoding ended in a repetition loop in 21 of 30 completions (Wilson 95% 0.521 to 0.833); pure sampling, nucleus p 0.95 and human text each in 0 of 30 (0 to 0.114). The paper's Table 1, with GPT-2 Large and 5,000 texts, reports 73.66%, 0.22%, 0.36% and 0.28%.

- Label: actual local execution
- Evidence: results/eval-validation.json#/recomputed/repetition/greedy; results/eval-validation.json#/recomputed/repetition/pure; results/eval-validation.json#/recomputed/repetition/nucleus0.95; results/eval-validation.json#/recomputed/repetition/human; BASELINE_FIDELITY.md
- Display values: 21, 30, 95%, 0.521, 0.833, 0.95, 0, 0.114, 1, 5,000, 73.66%, 0.22%, 0.36%, 0.28%

## C8

A separately written validator passed 48 of 48 checks and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/eval-validation.json#/checks; results/eval-validation.json#/corruption_tests
- Display values: 48, 6

## C9

A clean rerun reproduced every document's growth exactly (largest difference 0.0, tolerance 1e-4) and the same tokens for every method in 30 of 30 documents.

- Label: clean rerun
- Evidence: results/rerun.json#/detail/max_abs_diff_G; results/rerun.json#/detail/greedy_identical_token_sequences; results/rerun.json#/tolerances
- Display values: 0.0, 1e-4, 30

## C10

The released generations linked from the paper's repository returned HTTP 404 on 2026-12-05, so the baseline was a fresh run on 20 development documents.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md
- Display values: 404, 2026-12-05, 20

## C11

Only GPT-2 small, 20-token human segments, up to 5 copies and 100-token completions were tested; GPT-2 Large, 200-token completions, top-k, beam search, Self-BLEU, Zipf and HUSE are unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 2, 20, 5, 100, 200
