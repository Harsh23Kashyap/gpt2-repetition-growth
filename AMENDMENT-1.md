# Amendment 1 (2026-12-05, before any evaluation result existed)

What happened: the first seal (now results/freeze-superseded-1.json, sealed 16:07) covered a test, test_eval_refuses_without_intact_seal, that called `scripts/run_stage.py eval` as a subprocess. Once the seal existed, that call passed the seal check and started the evaluation run during the post-seal test run. It was stopped by hand about 2 minutes later.

State of the aborted attempt, kept unchanged in results/aborted-eval-attempt-1: progress.jsonl lists 13 cohort documents (lines 1000 to 1014) with timings only; reinforce-all.jsonl is 0 bytes because the output had not been flushed; no receipt was written and no decoding job started. No endpoint value from the cohort was written to disk or seen.

Changes:

- scripts/run_stage.py: the seal and overwrite checks moved into `preflight(stage, pkg)`, same rules.
- tests/test_degen.py: the runner tests call `preflight` on a temporary package and never start a run.
- No change to PROTOCOL.md, the cohort rule, the endpoint or the analysis. The cohort stays at lines 1000 onward because no value from it was recorded.

The new seal at results/freeze.json covers PROTOCOL.md, this amendment, the code, the tests and the lockfiles.
