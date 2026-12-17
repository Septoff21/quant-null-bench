"""Lightweight statistical sanity checks for trading strategy evaluation."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Callable, Sequence


def null_entry_benchmark(
    bar_returns: Sequence[float],
    strategy_r: Sequence[float],
    hold_bars: int = 4,
    trials: int = 500,
    seed: int = 42,
) -> dict[str, float]:
    """Compare a strategy's mean R against N random-entry trials of equal trade count."""
    if not strategy_r:
        raise ValueError("strategy_r cannot be empty")
    n_trades = len(strategy_r)
    max_start = len(bar_returns) - max(1, hold_bars)
    if max_start <= 0:
        raise ValueError("bar_returns too short for hold_bars")

    rng = random.Random(seed)
    obs_mean = sum(strategy_r) / n_trades
    null_means: list[float] = []
    for _ in range(trials):
        total = 0.0
        for _ in range(n_trades):
            idx = rng.randrange(0, max_start)
            total += sum(bar_returns[idx : idx + hold_bars])
        null_means.append(total / n_trades)

    null_means.sort()
    beaten = sum(1 for m in null_means if m >= obs_mean)
    p_value = (beaten + 1) / (trials + 1)
    p95 = null_means[min(trials - 1, int(0.95 * trials))]
    return {"obs_mean": round(obs_mean, 4), "null_p95": round(p95, 4), "p_value": round(p_value, 4)}


def check_causal_invariance(
    series: Sequence[float],
    signal_fn: Callable[[Sequence[float]], Sequence[float | None]],
    cutoff: int,
) -> bool:
    """Return True iff signals at indices <= cutoff remain identical when future bars > cutoff change."""
    if cutoff < 1 or cutoff >= len(series) - 1:
        raise ValueError("cutoff must sit strictly inside series")
    base = list(signal_fn(series))[: cutoff + 1]
    perturbed = list(series[: cutoff + 1]) + [x * 3.7 + 100.0 for x in series[cutoff + 1 :]]
    after = list(signal_fn(perturbed))[: cutoff + 1]
    return base == after


class HoldoutLock:
    """Append-only file ledger ensuring an out-of-sample dataset key can be opened only once."""

    def __init__(self, ledger_path: str | Path) -> None:
        self.path = Path(ledger_path)

    def open_once(self, key: str, note: str = "") -> str:
        existing = set()
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    existing.add(json.loads(line)["key"])
        if key in existing:
            raise RuntimeError(f"Holdout key '{key}' already opened; second look refused")
        digest = hashlib.sha256(f"{key}|{note}".encode("utf-8")).hexdigest()[:16]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"key": key, "sha256": digest, "note": note}) + "\n")
        return digest
