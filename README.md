# Quant Null Bench

> **"Every backtest result measured against luck."**
>
> A lightweight, zero-dependency Python toolkit for sanity-checking trading strategies against **random-entry null baselines**, **look-ahead leakage**, and **out-of-sample data snooping**.

---

## Why This Exists

Backtesting makes it dangerously easy to fool yourself:
- High win-rate exits look profitable even with **random entries**.
- Subtle indexing bugs leak future bar highs/lows into today's signal.
- Re-opening an out-of-sample period repeatedly turns it into another training set.

`quant-null-bench` implements three mechanical reality checks used across my quantitative research workflows:

1. **Random-Entry Null Control (`null_entry_pvalue`)** — Holds trade durations and exit distribution constant, shuffles entry timing `N` times across the series, and computes the empirical p-value of your strategy's mean `R` (or win rate) vs pure timing luck.
2. **Look-Ahead Canary (`check_causal_invariance`)** — Verifies that appending/mutating future bars `> t` never changes feature/signal values at `<= t`.
3. **One-Shot Holdout Ledger (`HoldoutLock`)** — Records an append-only SHA-256 hash before an out-of-sample window is opened, refusing a second evaluation of the same key.

---

## Quick Start

```bash
python -m quant_null_bench
pytest -q
```

### Example Output

```text
[1] Causal Canary (clean indicator): PASS (0 future-leak mismatches)
[2] Causal Canary (leaky indicator): FAIL (detected mutation at t <= 49 when bar 50+ changed)
[3] Null Control (random timing, n=500): mean_R=+0.02 vs null_p95=+0.14 -> p=0.412 (NOT BETTER THAN LUCK)
[4] Holdout Lock: sealed -> opened once (sha256 logged) -> second open BLOCKED
```

---

## Author

Built by **DM ([Septoff21](https://github.com/Septoff21))** · Interactive Profile: **[septoff21.github.io](https://septoff21.github.io/)**
