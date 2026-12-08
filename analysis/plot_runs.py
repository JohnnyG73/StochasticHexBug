"""Step 1: fraction of bugs on the left vs time, every run, one panel per N. Output: results/runs.png"""

import matplotlib.pyplot as plt
from urn import RESULTS, load_logs, n_left_from_log

logs = load_logs()
Ns = sorted({N for N, log in logs.values()})

fig, axes = plt.subplots(1, len(Ns), figsize=(3.2 * len(Ns), 4.4), sharey=True)
for ax, N in zip(axes, Ns):
    runs = sorted((int(name.split("run")[1]), log) for name, (n, log) in logs.items() if n == N)
    for run, log in runs:
        times, n_left = n_left_from_log(log, N)
        ax.step(times, n_left / N, where="post", lw=1.2, label=f"Run {run}")
    ax.axhline(0.5, color="gray", ls=":", lw=1)
    ax.set_title(f"N = {N}")
    ax.set_xlabel("time since release (s)")
    ax.set_ylim(-0.05, 1.05)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False)

axes[0].set_ylabel("fraction of bugs on the left, $n_L/N$")
fig.tight_layout()
fig.subplots_adjust(bottom=0.42)
fig.savefig(RESULTS / "runs.png", dpi=200, bbox_inches="tight")
