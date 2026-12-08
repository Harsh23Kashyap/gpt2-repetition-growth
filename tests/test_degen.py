import os
import sys

import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import degen_lib as L  # noqa: E402


def test_repetition_flags_three_token_loop():
    assert L.repetition([9, 1, 2, 3, 1, 2, 3])


def test_repetition_ignores_short_phrase_repeated_few_times():
    assert not L.repetition([5, 6, 7, 7, 7])


def test_repetition_flags_single_token_over_fifty():
    assert L.repetition([4] * 52)


def test_repetition_drops_trailing_eos():
    assert L.repetition([1, 2, 3, 1, 2, 3, 99], eos=99)
    assert not L.repetition([1, 2, 3, 4, 5, 99], eos=99)


def test_nucleus_keeps_token_that_crosses_p():
    logits = torch.log(torch.tensor([0.5, 0.3, 0.15, 0.05]))
    probs = L.filter_probs(logits, p=0.6)
    assert torch.allclose(probs, torch.tensor([0.625, 0.375, 0.0, 0.0]))


def test_topk_keeps_k_tokens():
    logits = torch.log(torch.tensor([0.4, 0.3, 0.2, 0.1]))
    assert int((L.filter_probs(logits, k=2) > 0).sum()) == 2


def test_greedy_is_one_hot():
    probs = L.filter_probs(torch.tensor([0.1, 2.0, 0.3]), greedy=True)
    assert probs.tolist() == [0.0, 1.0, 0.0]


def _runner():
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run_stage
    return run_stage


def _fake_pkg(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("sealed text\n")
    return str(tmp_path)


def test_eval_refuses_without_seal(tmp_path):
    msg = _runner().preflight("eval", _fake_pkg(tmp_path))
    assert msg and "no seal" in msg


def test_eval_refuses_when_sealed_file_changed(tmp_path):
    from prt import integrity
    pkg = _fake_pkg(tmp_path)
    integrity.seal(pkg, ["PROTOCOL.md"])
    assert _runner().preflight("eval", pkg) is None
    (tmp_path / "PROTOCOL.md").write_text("edited\n")
    msg = _runner().preflight("eval", pkg)
    assert msg and "changed: PROTOCOL.md" in msg


def test_refuses_to_overwrite_existing_run(tmp_path):
    pkg = _fake_pkg(tmp_path)
    (tmp_path / "results" / "baseline-dev").mkdir()
    msg = _runner().preflight("baseline", pkg)
    assert msg and "refusing to overwrite" in msg
