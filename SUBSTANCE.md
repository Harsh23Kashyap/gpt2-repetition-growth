# Substance

## What an expert learns

In GPT-2 small, a repeated 20-token segment keeps getting more probable with each copy from 1 to 5 (mean growth 1.345 nats per token beyond a same-length control, 29 of 30 documents), so the feedback loop the paper shows for one phrase holds across documents and is not only a single-copy effect.

## Strongest objection

The segments are human text inserted into the context, not phrases the model generated itself, and the test uses GPT-2 small rather than the paper's GPT-2 Large. A loop seen in forced copies of human text may differ in size from the loop that forms during greedy decoding with a larger model.

## Auditor verdict


Accept (auditor, 2026-12-05). Every claim traces to results/eval-validation.json, results/rerun.json, PROTOCOL.md or BASELINE_FIDELITY.md, and the strongest objection above is stated on the site and in FINDINGS.md as the main limit. Not thin: 30 documents, a matched control, a sealed protocol, an independent validator and an exact rerun. A privacy finding in the site data (an email address in one generated completion) was fixed by redaction and the public-release scan now passes (see AUDIT.md).
