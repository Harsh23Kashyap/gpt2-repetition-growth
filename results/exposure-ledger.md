# Exposure ledger

What has been looked at before the seal, so later readers can judge which choices were made after seeing data.

| Date | Data | Rows | What was seen | Purpose |
|---|---|---|---|---|
| 2026-12-05 | webtext.test.jsonl lines 0 to 2 | 3 documents | one greedy and three pure-sampling completions, one self-reinforcement curve for line 0 | timing probe and smoke test |
| 2026-12-05 | webtext.test.jsonl lines 0 to 22 | 20 documents | self-reinforcement curves (results/pilot-dev) | development pilot for the discriminating-power check; led to the endpoint change recorded in PROTOCOL.md |
| 2026-12-05 | webtext.test.jsonl lines 0 to 22 | 20 documents | greedy, pure, nucleus 0.95 and human repetition flags (results/baseline-dev) | baseline fidelity check |
| 2026-12-05 | webtext.test.jsonl lines 1000 to 1014 | 13 documents | nothing: an accidental eval start wrote timings only and an empty output file (AMENDMENT-1.md) | none; kept in results/aborted-eval-attempt-1 |
