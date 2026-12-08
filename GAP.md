# Gap

## Demonstrated

Holtzman et al. (ICLR 2020, arXiv 1904.09751 v2) show on 5,000 conditional generations from GPT-2 Large (762M), with contexts from held-out WebText, that maximization decoding degenerates: 73.66% of greedy generations and 28.94% of beam search (b 16) generations end in a repetition loop, against 0.28% of human text (Table 1). Nucleus sampling at p 0.95 brings repetition (0.36%), perplexity (13.13 against 12.38 for human text), Self-BLEU4 and the Zipf coefficient close to human values, and gets the best HUSE score (0.97). Assumption: statistics of the generated text stand in for quality, and HUSE (200 generations per method, 20 annotators each) covers coherence.

The paper also explains why greedy text repeats: Figure 4 (final.tex line 179) shows one phrase whose probability rises each time it is repeated, and the caption says the effect held "for the vast majority of phrases we tested". No count, phrase sample or control is reported for that claim.

## Reproducible here

On a CPU laptop with GPT-2 small (124M): the repetition column of Table 1 for greedy, pure sampling, nucleus p 0.95 and human text, on 20 development documents with up to 100 new tokens. HUSE needs human annotators and is not reproducible here. Beam search and the other top-k and temperature settings are left out for time.

## Weakness

The positive feedback explanation rests on one plotted example and an unquantified sentence. A rise in a phrase's probability after it has been repeated could come from the repetition itself, or simply from a longer context (more tokens before the phrase lower the model's uncertainty in general). The paper does not separate the two.

## Prior work

The paper itself states the effect qualitatively (Figure 4). It cites Welleck et al. (2020), "Neural text generation with unlikelihood training", which treats repetition at training time. No literature search was run at quick depth, so later quantitative work on the feedback loop may exist and is not checked.

## Outcomes

- Useful: on a fixed evaluation cohort, the advantage of a human segment after copies of itself over the same segment after copies of a different segment (same prefix length) grows from 1 copy to 5 copies by more than 0.10 nats per token, with a 95% interval above 0.10.
- Tie: the interval for the growth sits inside plus or minus 0.10 nats per token, meaning one copy explains the effect and there is no loop that strengthens with each copy.
- Failure: growth below minus 0.10.
