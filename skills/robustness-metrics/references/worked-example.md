# Worked computation

Load when computing metrics from a performance matrix. This example — from Hashimoto et al. [-@hashimoto-1982](bibliography.md#^hashimoto-1982) — is a **cost (minimization)** problem with four designs D1–D4 and four future demand conditions q1–q4, each with probability `p` and a least-cost design cost `L(q)` for that future. It shows how different metrics rank the *same* alternatives differently.

| Future | p | D1 | D2 | D3 | D4 | L(q) |
|---|---|---|---|---|---|---|
| q1 | 0.10 | 60 | 90 | 110 | 75 | 60 |
| q2 | 0.20 | 55 | 30 | 35 | 50 | 30 |
| q3 | 0.50 | 50 | 30 | 20 | 35 | 20 |
| q4 | 0.20 | 55 | 35 | 35 | 25 | 25 |

Because this is minimization, "best" means *lowest cost* and the operators invert (maximin minimizes the worst-case cost, etc.).

- **Maximin** (identity / worst-case / identity): worst-case cost per design is D1 = 60, D2 = 90, D3 = 110, D4 = 75. Minimizing the worst case selects **D1**.
- **Maximax** (identity / best-case / identity): best-case (lowest) cost is D1 = 50, D2 = 30, D3 = 20, D4 = 25. The optimist picks the lowest best-case: **D3**.
- **Expected value** (identity / all / mean, probability-weighted): D1 = 53, D2 = 37, D3 = 35, D4 = 40. Minimizing expected cost selects **D3**.
- **Savage minimax regret** (regret-from-best / worst-case / identity): regret = cost − L(q). The regret matrix is D1 {0, 25, 30, 30}, D2 {30, 0, 10, 10}, D3 {50, 5, 0, 10}, D4 {15, 20, 15, 0}; maximum regret per design is D1 = 30, D2 = 30, D3 = 50, D4 = 20. Minimizing the maximum regret selects **D4**.
- **Hashimoto β-satisficing** (probability-weighted fraction of futures with cost ≤ (1+β)·L(q)): at a tight tolerance β = 20% the values are D1 = 0.10, D2 = 0.20, D3 = 0.70, D4 = 0.20 → **D3** is most robust; at β = 50% they become D1 = 0.10, D2 = 1.00, D3 = 0.90, D4 = 0.30 → **D2** is most robust.

On this single 4×4 matrix, five metrics nominate **four different designs** — D1 (maximin), D3 (maximax, expected value, tight-tolerance satisficing), D4 (minimax regret), and D2 (loose-tolerance satisficing). The most-robust design is not a property of the data; it is a joint property of the data *and the metric*. The satisficing recommendation also flips with the tolerance β — risk attitude and robustness criterion are inseparable.

## Executable verification

These values were verified by direct computation on 2026-07-02 with the snippet below (all assertions pass).

```python
cost = {"D1": [60, 55, 50, 55], "D2": [90, 30, 30, 35],
        "D3": [110, 35, 20, 35], "D4": [75, 50, 35, 25]}
p = [0.10, 0.20, 0.50, 0.20]
L = [60, 30, 20, 25]
designs = list(cost)

# Maximin / maximax: minimize worst-case / best-case cost
worst = {d: max(cost[d]) for d in designs}
best = {d: min(cost[d]) for d in designs}
assert worst == {"D1": 60, "D2": 90, "D3": 110, "D4": 75}
assert min(worst, key=worst.get) == "D1"          # maximin
assert best == {"D1": 50, "D2": 30, "D3": 20, "D4": 25}
assert min(best, key=best.get) == "D3"            # maximax

# Expected (probability-weighted) cost
ev = {d: round(sum(p[i] * cost[d][i] for i in range(4)), 4) for d in designs}
assert ev == {"D1": 53.0, "D2": 37.0, "D3": 35.0, "D4": 40.0}
assert min(ev, key=ev.get) == "D3"

# Savage minimax regret: minimize the maximum (cost - L)
regret = {d: [cost[d][i] - L[i] for i in range(4)] for d in designs}
max_regret = {d: max(regret[d]) for d in designs}
assert max_regret == {"D1": 30, "D2": 30, "D3": 50, "D4": 20}
assert min(max_regret, key=max_regret.get) == "D4"

# Hashimoto beta-satisficing: prob-weighted fraction with cost <= (1+beta)*L
def beta_robustness(beta):
    return {d: round(sum(p[i] for i in range(4)
                         if cost[d][i] <= (1 + beta) * L[i]), 4) for d in designs}
assert beta_robustness(0.20) == {"D1": 0.10, "D2": 0.20, "D3": 0.70, "D4": 0.20}
assert beta_robustness(0.50) == {"D1": 0.10, "D2": 1.00, "D3": 0.90, "D4": 0.30}
print("all assertions passed")
```
