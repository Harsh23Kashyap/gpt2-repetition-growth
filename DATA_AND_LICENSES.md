# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/ sources) | this project | 2026-12-05 | MIT (LICENSE) | yes |
| WebText test split (webtext.test.jsonl) | https://github.com/openai/gpt-2-output-dataset | v1 file, 13,478,245 bytes; sha256 in FEASIBILITY.md | MIT | no, downloaded to the cache; results/ holds token ids for 20 development and 30 evaluation documents; website/ shows decoded text for the 30 evaluation documents |
| GPT-2 small | https://huggingface.co/openai-community/gpt2 | commit 607a30d783dfa663caf39e06633721c8d4cfcd7e | MIT | no, about 548 MB, downloaded to the cache |
| Model completions and scores in results/ | produced here with GPT-2 small | 2026-12-05 | MIT, as outputs of MIT model and data | yes |
| Paper | https://arxiv.org/abs/1904.09751 | v2 | arXiv distribution license | no, cited only |
| degen repository | https://github.com/ari-holtzman/degen | 0acfd2d0ba8484e24e9c5241f75f34be15ef2609 | GPL-3.0 | no; the repetition rule was reimplemented, no file copied |
| Python and npm dependencies | environment/uv.lock, website/package-lock.json | pinned in the lock files | each package's own license | no, installed from the lock files |
