import pytest
import rhystic_math as rm
from rhystic_math.ai.core import execute


def panel():
    return dict(decisions=[1, 1, 4, 8, 8, 12], features_known=[1, 0, 3, 8, 6, 10],
                labels_known=[2, 8, 7, 10, 13, 15], cutoff=8, stop=12, gap=1)


def test_delayed_labels_and_panel_boundaries():
    expected = {"train": [0], "test": [3, 4], "excluded": [1, 2, 5]}
    assert rm.point_in_time_split(**panel()) == expected
    assert execute("point_in_time_split", panel())["result"] == expected


@pytest.mark.parametrize("field,value", [
    ("decisions", [1, 1, 9, 8, 8, 12]), ("features_known", [1, 0, 5, 8, 6, 10]),
    ("labels_known", [2, 8, 7, 7, 13, 15]), ("features_known", [0]),
    ("labels_known", [2, 8, 7, 10, 13, 2**53]), ("stop", 8), ("gap", -1),
    ("cutoff", 1), ("gap", True), ("gap", .5), ("stop", float("nan")),
])
def test_invalid_timing(field, value):
    args = panel()
    args[field] = value
    with pytest.raises(ValueError):
        rm.point_in_time_split(**args)
