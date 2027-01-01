"""The mathematical boundary: every public function, not only the AI interfaces, rejects bad input."""

import doctest
import inspect

import numpy as np
import pytest

import rhystic_math as rm
from rhystic_math import boundary
from rhystic_math.errors import DomainError, InputError, NumericalError, NumericalWarning, RhysticError

FUNCTIONS = {name: getattr(d, name) for d in rm.DIVISIONS for name in d.__all__}


def _example_calls():
    """The first successful call of each function in its own docstring."""
    calls = {}

    def recorder(name, fn):
        def run(*args, **kwargs):
            result = fn(*args, **kwargs)
            calls.setdefault(name, (args, kwargs))
            return result
        return run

    recorders = {name: recorder(name, fn) for name, fn in FUNCTIONS.items()}
    for name, fn in FUNCTIONS.items():
        module = __import__(fn.__module__, fromlist=["_"])
        globs = {**vars(module), **recorders, "np": np}
        for test in doctest.DocTestFinder().find(fn, name, globs=globs, module=False):
            doctest.DocTestRunner().run(test, out=lambda text: None)
    return calls


CALLS = _example_calls()


def test_every_function_has_a_usable_example():
    assert set(CALLS) == set(FUNCTIONS)


def test_every_function_is_guarded_on_every_import_path():
    for name, fn in FUNCTIONS.items():
        assert fn.__rhystic_guarded__
        assert getattr(__import__(fn.__module__, fromlist=["_"]), name) is fn


@pytest.mark.parametrize("name", sorted(FUNCTIONS))
def test_non_finite_numbers_are_rejected_everywhere(name):
    args, kwargs = CALLS[name]
    signature = inspect.signature(FUNCTIONS[name])
    bound = signature.bind(*args, **kwargs)
    bound.apply_defaults()
    for parameter, value in bound.arguments.items():
        if value is None or isinstance(value, (str, bool)) or callable(value):
            continue
        variadic = signature.parameters[parameter].kind == inspect.Parameter.VAR_POSITIONAL
        for bad in (float("nan"), float("inf")):
            array = np.array(value, dtype=float)
            if array.size == 0:
                continue
            array.flat[0] = bad
            arguments = dict(bound.arguments)
            arguments[parameter] = array.tolist()
            call = inspect.BoundArguments(signature, arguments)
            if variadic:
                arguments[parameter] = tuple(arguments[parameter])
            with pytest.raises(InputError):
                FUNCTIONS[name](*call.args, **call.kwargs)


def test_errors_are_structured_and_still_value_errors():
    with pytest.raises(ValueError) as caught:
        rm.black_scholes_call(100, 100, 0.05, -0.2, 1)
    assert isinstance(caught.value, DomainError)
    assert caught.value.as_dict()["code"] == "domain"
    assert caught.value.function == "black_scholes_call"


INVALID = {
    "text number": lambda: rm.black_scholes_call("100", 100, 0.05, 0.2, 1),
    "complex": lambda: rm.expected_sum([1j]),
    "ragged matrix": lambda: rm.eigen_decomposition([[1, 0], [0]]),
    "generator": lambda: rm.expected_sum(x for x in [1.0]),
    "masked": lambda: rm.expected_sum(np.ma.array([1.0, 2.0], mask=[False, True])),
    "fractional count": lambda: rm.fit_gaussian_hmm([0.1, -0.1] * 30, 2.5),
    "fractional paths": lambda: rm.simulate_gbm(100, 0.05, 0.2, 1, 10.5),
    "fractional stake": lambda: rm.gamblers_ruin_unfair(2.5, 10, 0.4),
    "negative seed": lambda: rm.simulate_random_walk(5, 1, 0.0, -1),
    "negative price": lambda: rm.vwap([-100, 101], [1, 1]),
    "negative bid": lambda: rm.weighted_mid(-1, 100, 1, 1),
    "negative strike": lambda: rm.put_from_call(5, 100, -100, 0.05, 1),
    "impossible moments": lambda: rm.min_track_record_length(0.1, 0.0, skew=0.0, kurtosis=0.5),
    "indefinite shrinkage": lambda: rm.shrink_covariance([[1, 2], [2, 1]], [[1, 0], [0, 1]], 0.5),
    "survival flag": lambda: rm.survivorship_bias([0.1, -0.1], [2, 0]),
}


@pytest.mark.parametrize("case", sorted(INVALID))
def test_invalid_input(case):
    with pytest.raises(RhysticError):
        INVALID[case]()


def test_integral_floats_are_accepted():
    assert rm.simulate_random_walk(5.0, 2.0, seed=1.0).shape == (2, 6)


@pytest.mark.filterwarnings("ignore:overflow:RuntimeWarning")
def test_overflow_is_an_error_not_infinity():
    with pytest.raises(NumericalError):
        rm.gbm_terminal_price(100, 1000, 0.2, 10, 0.0)
    with pytest.raises(NumericalError):
        rm.expected_sum([1e308, 1e308])


def test_infinity_is_allowed_where_it_is_the_answer():
    assert rm.condition_number([[1, 1], [1, 1]]) == float("inf")
    assert rm.kl_divergence([0.5, 0.5], [1.0, 0.0]) == float("inf")


def test_ill_conditioning_warns():
    with pytest.warns(NumericalWarning):
        rm.min_variance_weights([[1.0, 0.0], [0.0, 1e-10]])


def test_declared_rules_name_real_parameters():
    for table in (boundary.CONSTRAINTS, boundary.INTEGER_FOR, boundary.PSD_PARAMETERS):
        for name, parameters in table.items():
            assert set(parameters) <= set(inspect.signature(FUNCTIONS[name]).parameters), name
