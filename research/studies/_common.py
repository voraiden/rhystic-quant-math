"""Shared record-keeping for the studies: one run writes results.json, figures and README.md."""

import json
import platform
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy

import rhystic_math

ROOT = Path(__file__).resolve().parents[2]
plt.style.use(str(ROOT / "brand" / "rhystic.mplstyle"))
# Deep Blue is too faint for a data line on Midnight, so the fourth series reuses Orbital Blue, dash-dotted.
plt.rcParams["axes.prop_cycle"] = plt.cycler(color=["#638DDF", "#F1F4F9", "#C4CCD8", "#638DDF"],
                                             linestyle=["-", "--", ":", "-."])


def ticks(axis, values):
    """Label a log x-axis at the sampled values only."""
    axis.set_xticks(values, [str(v) for v in values])
    axis.minorticks_off()


def table(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                     + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows])


def figure(fig, folder: Path, name: str) -> str:
    fig.tight_layout()
    fig.savefig(folder / name, metadata={"Software": None})
    plt.close(fig)
    return f"![{name[:-4].replace('-', ' ')}]({name})"


def publish(script: str, *, title, question, hypothesis, assumptions, seed, methodology, tables, figures,
            findings, limitations, results):
    folder = Path(script).resolve().parent
    versions = {"rhystic_math": rhystic_math.__version__, "python": platform.python_version(),
                "numpy": np.__version__, "scipy": scipy.__version__, "matplotlib": matplotlib.__version__}
    (folder / "results.json").write_text(json.dumps(
        {"seed": seed, "versions": versions, "results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")
    command = f"python research/studies/{folder.name}/run.py"
    sections = [
        f"# {title}",
        "**Status: draft study.** Produced with AI assistance (Claude), not reviewed by a person, not peer reviewed.",
        "**Data: synthetic.** Every number below comes from the simulation in [run.py](run.py); no market data is used.",
        f"## Question\n{question}", f"## Hypothesis (stated before the run)\n{hypothesis}",
        "## Assumptions\n" + "\n".join(f"- {a}" for a in assumptions),
        f"## Methodology\n{methodology}\n\nRandom seed: {seed}.",
        "## Results\n" + "\n\n".join([*tables, *figures]),
        "## Findings\n" + "\n".join(f"- {f}" for f in findings),
        "## Limitations\n" + "\n".join(f"- {x}" for x in limitations),
        f"## Reproduce\n```powershell\npip install -e \".[dev,research]\"\n{command}\n```\n"
        + "Software: " + ", ".join(f"{k} {v}" for k, v in versions.items()) + f" ({sys.platform}).",
    ]
    (folder / "README.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {folder.name}")
