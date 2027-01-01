# Rhystic Math research API v1

The twelve domains in `rhystic_math.catalog.RESEARCH_DIVISIONS` classify existing methods. The original ten Python module paths remain compatible. A classification does not establish completeness. Signal research includes delayed rank correlation with HAC uncertainty. Full strategy validation and signal studies remain open. [Constrained allocation](../derivations/constrained_rebalance.md) supports long-only caps and a one-way turnover budget.

```python
from rhystic_math.catalog import RESEARCH_DIVISIONS
risk = RESEARCH_DIVISIONS["Risk Mathematics"]
assert risk["effective_number_of_assets"]([1, 1]) == 2
```

Engine should pin an exact tested revision and resolve callables through the catalog. Data must provide point-in-time observations with timezone, availability, units, adjustments and universe history. Align using availability before the decision and label end before the training cutoff. Reject incomplete metadata. Use decimal returns, period-matched rates and covariances, and explicit annualization. Terminal should report inputs, warnings, uncertainty and version alongside results. A failed call must never become a zero forecast. These are integration conventions. No external service enforces them yet.

## Point-in-time samples

Supply integer UTC ticks in a single unit, such as milliseconds. Use a later availability time for revised or delayed releases. Every feature must be known by the associated decision, even on evaluation rows. The cutoff is the first possible evaluation decision. A label exactly at the training cutoff is withheld.

```python
from rhystic_math import point_in_time_split
split = point_in_time_split(
    decisions=[1, 1, 4, 8, 8, 12], features_known=[1, 0, 3, 8, 6, 10],
    labels_known=[2, 8, 7, 10, 13, 15], cutoff=8, stop=12, gap=1,
)
assert split == {"train": [0], "test": [3, 4], "excluded": [1, 2, 5]}
```

[TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) supplies an independent regular-clock baseline. A row-count gap alone cannot represent a variable publication delay. Fit scalers and selectors only on training indices and withhold test labels until scoring. A caller can still introduce bias by misdating features, fixing the universe from end-of-period membership, or tuning against these scores.
