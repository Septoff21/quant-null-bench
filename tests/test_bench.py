from quant_null_bench import HoldoutLock, check_causal_invariance, null_entry_benchmark
import pytest


def test_causal_canary_detects_lookahead():
    series = [float(i) for i in range(20)]
    clean = lambda xs: [xs[i] - xs[i - 1] if i > 0 else None for i in range(len(xs))]
    leaky = lambda xs: [xs[i + 1] - xs[i] if i + 1 < len(xs) else None for i in range(len(xs))]
    assert check_causal_invariance(series, clean, cutoff=10) is True
    assert check_causal_invariance(series, leaky, cutoff=10) is False


def test_null_entry_benchmark_flags_random_luck():
    bars = [0.01 * ((i % 5) - 2) for i in range(200)]
    trades = [0.0 for _ in range(30)]
    out = null_entry_benchmark(bars, trades, hold_bars=3, trials=200, seed=1)
    assert 0.0 < out["p_value"] <= 1.0


def test_holdout_lock_refuses_second_open(tmp_path):
    lock = HoldoutLock(tmp_path / "ledger.jsonl")
    digest = lock.open_once("v1_confirm", "initial check")
    assert len(digest) == 16
    with pytest.raises(RuntimeError):
        lock.open_once("v1_confirm", "sneaky second check")
