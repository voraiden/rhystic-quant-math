"""Branded plot template. Writes assets/brand/templates/plot-sample.png (synthetic data)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import rhystic_math as rm

ROOT = Path(__file__).resolve().parent.parent

plt.style.use(ROOT / "brand" / "rhystic.mplstyle")
paths = rm.simulate_gbm(s0=100.0, mu=0.05, sigma=0.2, t=1.0, n_steps=252, n_paths=3, seed=2026)

fig, ax = plt.subplots()
for i, path in enumerate(np.atleast_2d(paths)):
    ax.plot(path, label=f"path {i + 1}")
ax.set_title("Geometric Brownian motion (synthetic, seed 2026)")
ax.set_xlabel("trading day")
ax.set_ylabel("price")
ax.legend(loc="upper left")
logo = fig.add_axes((0.86, 0.86, 0.11, 0.13))
logo.imshow(plt.imread(ROOT / "assets" / "brand" / "rhystic-emblem.png"))
logo.axis("off")
fig.savefig(ROOT / "assets" / "brand" / "templates" / "plot-sample.png")
