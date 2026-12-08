# src

degen_lib.py holds the shared pieces: loading GPT-2 small and the WebText test split from the cache, the token filters for greedy, top-k and nucleus decoding, the decoding loop, the repetition flag reimplemented from metrics/repetition.py of the paper's repository (commit 0acfd2d), and the copy ladder with its control.
