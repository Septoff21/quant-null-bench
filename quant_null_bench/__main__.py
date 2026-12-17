"""Demo runner for quant-null-bench."""
from __future__ import annotations

import random
import tempfile
from pathlib import Path

from . import HoldoutLock, check_causal_invariance, null_entry_benchmark


def _clean_momentum(xs):
    return [None if i == 0 else (1.0 if xs[i] > xs[i - 1] else -1.0) for i in range(len(xs))]


def _leaky_centered(xs):
    return [None if i == 0 or i + 1 >= len(xs) else (1.0 if xs[i + 1] > xs[i] else -1.0) for i in range(len(xs))]


def main() -> None:
    rng = random.Random(7)
    prices = [100.0]
    for _ in range(120):
        prices.append(prices[-1] + rng.uniform(-1.0, 1.0))
    rets = [prices[i] - prices[i - 1] for i in range(1, len(prices))]

    print("[1] Causal Canary (clean):", "PASS" if check_causal_invariance(prices, _clean_momentum, 60) else "FAIL")
    print("[2] Causal Canary (leaky):", "PASS" if check_causal_invariance(prices, _leaky_centered, 60) else "FAIL (leak caught)")

    sample_trades = [rng.uniform(-1.0, 1.05) for _ in range(40)]
    res = null_entry_benchmark(rets, sample_trades, hold_bars=4, trials=400)
    print(f"[3] Null Control: obs={res['obs_mean']} vs null_p95={res['null_p95']} (p={res['p_value']})")

    with tempfile.TemporaryDirectory() as tmp:
        lock = HoldoutLock(Path(tmp) / "holdout.jsonl")
        h = lock.open_once("gold_2026_confirm", "one-shot evaluation")
        print(f"[4] Holdout Lock: first open OK (sha={h})")
        try:
            lock.open_once("gold_2026_confirm")
        except RuntimeError as exc:
            print(f"[4] Holdout Lock: second open -> {exc}")


if __name__ == "__main__":
    main()
