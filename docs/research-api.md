# Rhystic Math research API v1

The twelve domains in `rhystic_math.catalog.RESEARCH_DIVISIONS` classify existing methods. The original ten Python module paths remain compatible. A classification does not establish completeness. Signal research currently has only three building blocks. Full strategy validation, signal studies and constrained allocation remain open.

```python
from rhystic_math.catalog import RESEARCH_DIVISIONS
risk = RESEARCH_DIVISIONS["Risk Mathematics"]
assert risk["effective_number_of_assets"]([1, 1]) == 2
```

Engine should pin an exact tested revision and resolve callables through the catalog. Data must provide point-in-time observations with timezone, availability, units, adjustments and universe history. Align using availability before the decision and label end before the training cutoff. Reject incomplete metadata. Use decimal returns, period-matched rates and covariances, and explicit annualization. Terminal should report inputs, warnings, uncertainty and version alongside results. A failed call must never become a zero forecast. These are integration conventions. No external service enforces them yet.
