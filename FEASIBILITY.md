# Feasibility

Checked 2026-12-05 on the shared Apple laptop (14 cores, CPU only).

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 managed by uv.
- Pinned in environment/pyproject.toml and locked in environment/uv.lock: torch 2.5.1, transformers 4.46.3, safetensors 0.4.5, huggingface_hub 0.26.2, numpy 1.26.4, scipy 1.13.1, pytest 8.3.3.
- Install commands used: `cd environment && uv lock && uv sync` (finished with exit code 0).

## Inputs (shared cache, outside the package)

| Input | Source | Revision | sha256 |
|---|---|---|---|
| webtext.test.jsonl (13,478,245 bytes) | https://openaipublic.azureedge.net/gpt-2/output-dataset/v1/webtext.test.jsonl | v1 | 934921a11915ffee16ecba791777dafa66cea5fe9cd2ecceb9776a41b1717f4c |
| GPT-2 small model.safetensors (548,105,171 bytes) | https://huggingface.co/openai-community/gpt2 | 607a30d783dfa663caf39e06633721c8d4cfcd7e | 248dfc3911869ec493c76e65bf2fcf7f615828b0254c12b473182f0f81d3a707 |
| config.json | same | same | 0daed7749b4f02b8f76240d5444551d7b08712dab4d0adb8239c56ba823bb7b4 |
| tokenizer.json | same | same | 8414cab924d8b9b33013f0d221c5862f365ee9be39c5c2bfae8a5a9e970478a6 |
| vocab.json | same | same | 196139668be63f3b5d6574427317ae82f612a97c5d1cdaf36ed2256dbf636783 |
| merges.txt | same | same | 1ce1664773c50f3e0cc8842619a93edc4624525b728b188a9e0be33b7726adc5 |

Only safetensors weights were downloaded; no pickle files, no remote code.

## Preflight

- Unit tests: `environment/.venv/bin/python -m pytest -q tests` gave 9 passed.
- Timing probe (actual local execution, 4 torch threads, machine load average about 64 on 14 cores): one greedy completion of 49 tokens took 7.69 s including warm-up; three pure-sampling completions of 87, 200 and 200 tokens took 10.58, 19.6 and 34.11 s; one self-reinforcement measure (12 forward passes over prefixes up to 140 tokens) took 12.43 s.
- Consequence: completions were cut from 200 to 100 tokens and the decoding methods from 5 to 3 before any baseline ran.
- The released generations linked from the degen README (Google Drive) returned HTTP 404, so no released-output replay is possible.
