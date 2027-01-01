# Installation

Requires Python 3.10 or newer.

```bash
pip install git+https://github.com/voraiden/rhystic-quant-math
```

For development:

```bash
git clone https://github.com/voraiden/rhystic-quant-math
cd rhystic-quant-math
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -q
```

`requirements-lock.txt` pins the verified Python 3.12 environment.

## Migrating from qtmath

| Old | New |
|---|---|
| `import qtmath as qm` | `import rhystic_math as rm` |
| `qm.risk.max_drawdown` | `rm.risk_analytics.max_drawdown` |
| `qtmath-check` | `rhystic-check` |
| `qtmath-mcp` | `rhystic-mcp` |

The old names keep working and refer to the same objects. The distribution was renamed from `quant-trading-math` to `rhystic-math`; if you have the old one installed, run `pip uninstall quant-trading-math` first, because both provide `qtmath`.
