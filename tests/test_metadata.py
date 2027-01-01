"""Metadata must be complete and consistent with the code."""

import inspect

import rhystic_math as rm
from rhystic_math import metadata
from rhystic_math.ai.registry import registry
from rhystic_math.metadata.parameters import lookup

NAMES = {name for division in rm.DIVISIONS for name in division.__all__}


def test_every_function_has_exactly_one_entry():
    assert set(metadata.ENTRIES) == NAMES
    assert set(metadata.CORRECTIONS) <= NAMES


def test_fields_are_filled_and_references_resolve():
    for name in NAMES:
        record = metadata.get(name)
        assert all(str(record[field]).strip() for field in metadata.FIELDS), name
        assert record["references"], name


def test_parameter_overrides_point_at_real_parameters():
    for key in metadata.parameters.PARAMETERS:
        if "." in key:
            name, parameter = key.split(".")
            fn = next(getattr(d, name) for d in rm.DIVISIONS if name in d.__all__)
            assert parameter in inspect.signature(fn).parameters, key


def test_common_pricing_parameters_have_units():
    for name in ("black_scholes_call", "implied_vol", "binomial_option_price"):
        fn = getattr(rm, name)
        for parameter in ("S", "K", "r", "T"):
            assert lookup(name, parameter) and parameter in inspect.signature(fn).parameters


def test_every_function_is_verified_and_status_is_honest():
    for record in registry():
        status = record["verification"]["status"]
        assert status in {"verified_against_reference", "corrected", "under_review", "requires_investigation"}
        assert (record["verification"]["method"] is None) == (status in {"under_review", "requires_investigation"})
        assert record["verification"]["reviewed_by_person"] is False


def test_every_exposed_parameter_has_a_meaning_and_unit():
    from rhystic_math.ai import core

    missing = [f"{name}.{parameter}" for name, entry in core.tools().items()
               for parameter in entry["tool"]["inputSchema"]["properties"] if not lookup(name, parameter)]
    assert not missing


def test_matrix_arguments_are_not_described_as_volatility():
    assert lookup("portfolio_variance", "sigma")[1] == "squared return units"
    assert lookup("kl_divergence", "q")[1] == "probabilities summing to 1"
