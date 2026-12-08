"""
Step 5: Monte Carlo. 1000 fake ideal-gas experiments (every bug crosses at the real k), 200 s at each N
from 2 to 14. The band is where an ideal gas lands (k ± 1 std); the dots are the real data.
Output: results/monte_carlo.csv, monte_carlo.png, monte_carlo_paths.png
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from urn import RESULTS, DT, load_logs, count_k, pooled_fraction

rng = np.random.default_rng(1)  # fixed seed so results repeat


def simulate_run(N, k, run_time):
    """Fake crossing log: N bugs, each crossing independently at rate k."""
    time, n_left, rows = 0, N, []
    while True:
        time += rng.exponential(1 / (N * k))  # wait for the next crossing
        if time > run_time:
            break
        if rng.random() < n_left / N:  # the bug that crossed was on the left
            n_left -= 1
            rows.append([time, "R"])
        else:
            n_left += 1
            rows.append([time, "L"])

    if len(rows) < 2:  # rarely almost nothing crosses; try again
        return simulate_run(N, k, run_time)
    return pd.DataFrame(rows, columns=["time", "direction"])


def k_by_N(logs):
    """Counting k for each N."""
    Ns = sorted({N for N, log in logs})
    return pd.Series([count_k([(n, log) for n, log in logs if n == N]) for N in Ns], index=Ns)


logs = list(load_logs().values())
k_all = count_k(logs)

# 1000 fake experiments: a 200 s ideal-gas run at every N from 2 to 14
Ns = range(2, 15)
fakes = pd.DataFrame([[count_k([(N, simulate_run(N, k_all, 200))]) for N in Ns] for _ in range(1000)], columns=Ns)
band = fakes.std()

result = pd.DataFrame({"k": k_by_N(logs), "band": band})  # k is empty where there's no real data
result.to_csv(RESULTS / "monte_carlo.csv", index_label="N")

plt.fill_between(Ns, k_all - band, k_all + band, color="gray", alpha=0.3, label="ideal gas (±1 std)")
plt.axhline(k_all, color="gray")
plt.plot(result.index, result["k"], "o", label="real data")
plt.ylim(0, 0.08)
plt.xlabel("N")
plt.ylabel("k (1/s)")
plt.legend()
plt.savefig(RESULTS / "monte_carlo.png")

# Paths: 50 fake experiments (all runs pooled) for 130 s, real data in black
plt.figure()
for i in range(50):
    fake_logs = [(N, simulate_run(N, k_all, 130)) for N, log in logs]
    fraction = pooled_fraction(fake_logs, 130)
    plt.plot(np.arange(len(fraction)) * DT, fraction, color="tab:blue", lw=0.4, alpha=0.4,
             label="50 simulated ideal-gas experiments" if i == 0 else None)

fraction = pooled_fraction(logs, min(log["time"].iloc[-1] for N, log in logs))
plt.plot(np.arange(len(fraction)) * DT, fraction, "k", lw=2, label="real data, all 18 runs pooled")
plt.xlabel("time since release (s)")
plt.ylabel("fraction of all bugs on the left")
leg = plt.legend(loc="upper right")
for line in leg.get_lines():  # thicker, solid samples in the legend only
    line.set_linewidth(2)
    line.set_alpha(1)
plt.savefig(RESULTS / "monte_carlo_paths.png", dpi=200)
