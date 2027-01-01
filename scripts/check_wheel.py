"""Run with python -I after installing the built distribution."""
import importlib.metadata as md
from pathlib import Path
import rhystic_math as rm
from rhystic_math.ai.core import execute
from rhystic_math.catalog import RESEARCH_DIVISIONS


def main() -> None:
    dist = md.distribution("rhystic-math")
    assert dist.metadata["License-Expression"] == "LicenseRef-Proprietary AND MIT"
    assert dist.version == rm.__version__
    assert Path(rm.__file__).resolve() == Path(dist.locate_file("rhystic_math/__init__.py")).resolve()
    assert len(RESEARCH_DIVISIONS) == 12
    for item in ("LICENSE","NOTICE","THIRD_PARTY_NOTICES.md","assets/brand/NOTICE.md",
                 "PROVENANCE.md","ATTRIBUTION.md","licenses/Inter.txt","licenses/JetBrainsMono.txt"):
        assert any(str(path).endswith(".dist-info/licenses/"+item) for path in dist.files), item
    args = dict(decisions=[1,2,3], features_known=[0,1,2], labels_known=[2,4,5], cutoff=3, stop=4)
    assert execute("point_in_time_split", args)["result"] == rm.point_in_time_split(**args)
    print("Installed distribution, notices, catalog and shared API verified")


if __name__ == "__main__":
    main()
