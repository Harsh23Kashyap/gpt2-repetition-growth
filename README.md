# Repetition growth in GPT-2 small

A small reproduction and extension of Holtzman et al., The Curious Case of Neural Text Degeneration (ICLR 2020, arXiv 1904.09751), with a static website that shows the measurements document by document.

## Question

The paper's Figure 4 shows, for one phrase, that each repetition makes the next one more likely. Does that hold across documents, and is it more than the effect of a single earlier copy?

## Finding

Growth G is the gain in the log probability of a 20-token segment from 1 to 5 earlier copies of it, minus the same change when the earlier copies are of a different 20-token segment from the same document (the control).

- GPT-2 small, 30 documents from the WebText test split: mean G 1.345 nats per token (SD 0.473), 95% interval 1.176 to 1.514. G was above 0 in 29 of 30 documents. The registered target (interval lower bound above 0.10) was met.
- Control: the mean log probability of the segment after 0 to 5 copies of other text stayed between -3.870 and -3.630, while after copies of itself it rose from -3.693 to -0.070.
- Of the 3.799 nats per token gap at 5 copies, 2.454 comes from the first copy and 1.345 from copies 2 to 5.
- Decoding check: greedy decoding ended in a repetition loop in 21 of 30 completions; pure sampling, nucleus p 0.95 and human text in 0 of 30 each. The paper's Table 1 (GPT-2 Large, 5,000 texts) reports 73.66%, 0.22%, 0.36% and 0.28%.

FINDINGS.md has the full numbers. CLAIMS.md and claims.json trace every displayed claim to its evidence.

## What was done

- Reproduced: the repetition rates of greedy, pure and nucleus decoding against human text, on a fresh run (the released generations returned HTTP 404 on 2026-12-05).
- Extended and measured: the growth of the repetition loop from 1 to 5 copies against a same-length control, under a protocol frozen before the evaluation run (PROTOCOL.md, AMENDMENT-1.md).
- Checked: a validator written separately from the run code (48 of 48 checks, 6 of 6 planted corruptions rejected) and a clean rerun that matched every document exactly.
- Application: website/ lets a reader pick a document, step through the copy ladder, compare it with the 30-document mean, read four saved completions with loops marked, and export a case as JSON.

## Run it

From this folder, with uv and Python 3.12:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 validate/validate_eval.py --out "$(mktemp -d)/validation.json"
```

The model and data are downloaded into a cache outside this folder; environment/README.md lists the URLs and the sha256 values are in FEASIBILITY.md. The evaluation itself (`environment/.venv/bin/python scripts/run_stage.py eval`) takes about 20 to 30 minutes on a laptop CPU. validate/rerun.sh is the clean rerun; `python3 validate/validate_eval.py --compare results/rerun-1` compares it with the first run.

Website:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

Set SITE_BASE to the path the host serves the site under before building (default `./`).

## Evidence labels

actual local execution (evaluation and baseline), locally frozen (protocol), separately implemented local validation (validate/), clean rerun (results/rerun.json), locally QA checked (website), awaiting deployment (hosted site).

## Limits

- One model, GPT-2 small (124M parameters), not GPT-2 Large as in the paper; 30 documents; 20-token segments; up to 5 copies.
- The repeated segments are human text placed in the context, not phrases the model generated itself.
- Completions were cut at 100 tokens (the paper used 200), which may lower repetition rates. With 30 texts per method the three near-zero rates cannot be told apart.
- Top-k, beam search, Self-BLEU, Zipf and HUSE from Table 1 were not run.

## Licenses and credits

Our code and text are under the MIT license (LICENSE). Data, model and upstream sources are listed in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The paper's repository is GPL-3.0; its repetition rule was read and reimplemented, and no file from it is copied here.

This is independent work done with AI assistance and checked by hand. It is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
