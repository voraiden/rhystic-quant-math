"""Supplemental registry for the structured Python API. See docs/derivatives-v1.md."""
# output, domain, reference, complexity
ENTRIES = {
    "finite_difference": ("premium per unit","flat rates, exercise and cash event grid","Reisinger and Witte", "O(time * space * policies)"),
    "trinomial": ("premium per unit","geometric diffusion","two-step CRR","O(steps^2)"),
    "least_squares_mc": ("premium per unit","regular exercise dates","Longstaff and Schwartz","O(paths * dates * basis^2)"),
    "tick_value": ("currency", "positive decimal tick and multiplier", "CME standard", "O(1)"),
    "settlement": ("currency and ticks", "on-grid prices, integer contracts", "CME standard", "O(1)"),
    "continuous": ("price, currency and capital return", "published time by contract panels", "self-financing roll", "O(TC + T^2)"),
    "carry_curve": ("prices and annual rates", "positive spot, increasing maturities", "cost of carry", "O(T)"),
    "price": ("premium per unit", "European", "Black, BSM, Bachelier", "O(1)"),
    "implied": ("annual volatility", "European, feasible premium", "Brent", "O(iterations)"),
    "greeks": ("per unit derivatives", "positive time and volatility", "Black, BSM, Bachelier", "O(1)"),
    "surface": ("annual fractional volatility", "flat forward call grid", "Gatheral and Jacquier node conditions", "O(nodes * iterations)"),
    "payoff": ("currency", "nonnegative spot, common European expiry", "piecewise linearity", "O(legs * (spots + legs))"),
    "reprice": ("currency and scaled sensitivities", "European scenarios through first expiry", "full revaluation", "O(legs * scenarios)"),
    "target_contracts": ("whole contracts", "positive equity and unit risk", "volatility and collateral bounds", "O(1)"),
    "futures_risk": ("currency and capital return", "linear futures, additive margin", "linear shock", "O(contracts)"),
}
