# Ideas

## Candidates

1. Length-controlled test of the positive feedback loop (Figure 4). Score a 20-token human segment S after r copies of S and, as a control, after r copies of a different 20-token segment, r from 0 to 5. Mechanism: copying from context, not context length, raises the probability.
2. Adaptive versus fixed truncation at matched size. Compare nucleus p 0.95 with top-k where k equals the median nucleus set size measured on the development slice. Mechanism: the paper argues that the set must change size with the shape of the distribution; a fixed k of the same average size isolates that.
3. Onset of repetition in greedy text. For each greedy generation that loops, record the token position where the loop starts and the full-model probability of the first repeated token, to see whether loops begin at low-entropy positions.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself: Figure 4 of Holtzman et al. (2020) states candidate 1 qualitatively for one phrase, and its related-work section cites Welleck et al. (2020) for a training-time fix of repetition. Neither reports a length-matched control.

## Chosen hypothesis

Candidate 1, with the endpoint changed on 2026-12-05 after the development pilot (see PROTOCOL.md, Analysis plan). The first version compared the segment after 5 copies of itself with the segment after 5 copies of another segment. On the 20 development documents that difference was 3.69 nats per token (all 20 positive), and almost all of it was already there after one copy, so it measures plain copying and cannot speak to a loop that grows with each copy.

Hypothesis: in GPT-2 small, the repeat advantage grows with the number of copies. Growth G = (repeat at 5 copies minus control at 5 copies) minus (repeat at 1 copy minus control at 1 copy), in mean log probability per token of the segment, is greater than 0.10 nats per token.

Outcomes that can be told apart:

- Feedback loop: G above 0.10, with the 95% interval above 0.10.
- Copying only (one copy is enough, no further growth): the interval for G inside plus or minus 0.10.
- Saturation or decline: G below minus 0.10.

Mechanism check: the share of cohort documents whose repeat curve is non-decreasing from 1 to 5 copies.
