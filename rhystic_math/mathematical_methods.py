"""Division II: Mathematical Methods.

Linear algebra, calculus and optimisation.
"""

from ._inherited.level03_linear_algebra import (
    covariance_matrix,
    covariance_from_vols_corr,
    is_positive_semidefinite,
    eigen_decomposition,
    pca_explained_variance,
    pca_components,
    condition_number,
)
from ._inherited.level04_calculus_optimization import (
    taylor_approx,
    sqrt_taylor,
    gradient_descent,
    max_stable_learning_rate,
    gd_converges,
    lagrange_max_product,
    equality_constrained_quadratic,
    jensen_gap,
)

NUMERAL = "II"
TITLE = "Mathematical Methods"
__all__ = [
    "covariance_matrix",
    "covariance_from_vols_corr",
    "is_positive_semidefinite",
    "eigen_decomposition",
    "pca_explained_variance",
    "pca_components",
    "condition_number",
    "taylor_approx",
    "sqrt_taylor",
    "gradient_descent",
    "max_stable_learning_rate",
    "gd_converges",
    "lagrange_max_product",
    "equality_constrained_quadratic",
    "jensen_gap",
]
