# Reproducible notebooks

Install the project with development extras and use that environment as the Python kernel in Jupyter or a notebook editor. Start from the repository root or this directory. Run each notebook from the first cell. No downloads or credentials are needed once dependencies are installed.

- [Historical rate forecast audit](forecast-audit.ipynb) checks the vintage and errors of the frozen rate forecast.
- [Signal decay and trading friction](signal-and-costs.ipynb) replays simulated rankings, spread costs, allocation and option hedging.

Tests execute the Python cells in order. Notebook outputs are cleared to keep machine-specific content out of source control. Research protocols and frozen results remain in [research](../research/README.md).
