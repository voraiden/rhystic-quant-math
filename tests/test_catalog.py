import pytest
import rhystic_math as rm
from rhystic_math.catalog import RESEARCH_DIVISIONS, _INDEX
from rhystic_math.ai.registry import registry


def test_research_divisions_are_a_partition():
    assert len(RESEARCH_DIVISIONS) == 12
    names = []
    for group in RESEARCH_DIVISIONS.values():
        assert group
        for name, fn in group.items():
            names.append(name)
            assert fn is getattr(rm, name)
    assert len(names) == len(set(names))
    assert set(names) == {row["name"] for row in registry()}
    assert _INDEX.keys() <= set(names)
    with pytest.raises(TypeError):
        group["override"] = None
