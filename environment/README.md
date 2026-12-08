# Environment

Setup on a fresh macOS or Linux machine with uv installed:

```
cd environment
uv sync --frozen
```

This creates environment/.venv from uv.lock (Python 3.12, CPU torch 2.5.1).

Inputs live outside the package in the shared cache at <workspace>/cache. On a new machine, download them and check the sha256 values listed in FEASIBILITY.md:

```
C=../../../cache
mkdir -p $C/datasets/gpt-2-output-dataset $C/models/openai-community-gpt2@607a30d783dfa663caf39e06633721c8d4cfcd7e
curl -L -o $C/datasets/gpt-2-output-dataset/webtext.test.jsonl https://openaipublic.azureedge.net/gpt-2/output-dataset/v1/webtext.test.jsonl
cd $C/models/openai-community-gpt2@607a30d783dfa663caf39e06633721c8d4cfcd7e
for f in config.json generation_config.json tokenizer.json tokenizer_config.json vocab.json merges.txt model.safetensors; do
  curl -L -o $f https://huggingface.co/openai-community/gpt2/resolve/607a30d783dfa663caf39e06633721c8d4cfcd7e/$f
done
shasum -a 256 *
```

Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
