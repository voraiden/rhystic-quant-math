"""Reproduce the frozen historical evaluation in 5ea2e6d. No external download."""
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
from scipy.stats import norm
import statsmodels
import statsmodels.api as sm

import rhystic_math as rm


def forecast(observed: np.ndarray) -> tuple[float,float]:
    x, y = observed[:-1], observed[1:]
    a,b,_ = rm.ols_fit(x,y)
    ref = sm.OLS(y,sm.add_constant(x)).fit()
    np.testing.assert_allclose([a,b],ref.params,rtol=0,atol=1e-10)
    return a+b*observed[-1], observed[-1]


def evaluate() -> dict:
    data = sm.datasets.macrodata.load_pandas().data
    ids = data.year.to_numpy()*4 + data.quarter.to_numpy()-1
    if not np.array_equal(ids,1959*4+np.arange(203)) or not data.quarter.between(1,4).all():
        raise ValueError("changed or missing quarterly index")
    rates = data.tbilrate.to_numpy(dtype="<f8")
    if not np.isfinite(rates).all():
        raise ValueError("nonfinite rate")
    rows = []
    for t in range(163,203):
        ar, carry = forecast(rates[:t])
        rows.append(dict(quarter=f"{int(ids[t]//4)}Q{int(ids[t]%4)+1}",
                         ar=float(ar), carry=float(carry), actual=float(rates[t])))
    errors = np.array([[r["ar"]-r["actual"],r["carry"]-r["actual"]] for r in rows])
    loss = np.abs(errors)
    diff = loss[:,0]-loss[:,1]
    se = rm.newey_west_se(np.ones(len(diff)),diff,4,False)["se"][0]
    ref = sm.OLS(diff,np.ones(len(diff))).fit(cov_type="HAC", cov_kwds={"maxlags":4,"use_correction":False})
    np.testing.assert_allclose(se,ref.bse[0],rtol=1e-10,atol=1e-14)
    ci = diff.mean() + np.array([-1.,1.])*norm.ppf(.975)*se
    return dict(design="5ea2e6d", python=platform.python_version(), statsmodels=statsmodels.__version__,
                numpy=np.__version__, series_sha256=hashlib.sha256(rates.tobytes()).hexdigest(),
                units="annual percentage points", methods=["AR(1)","persistence"],
                mae=loss.mean(axis=0).tolist(), rmse=np.sqrt((errors**2).mean(axis=0)).tolist(),
                delta_mae=float(diff.mean()), hac_se=se, ci95=ci.tolist(),
                improvement_supported=bool(ci[1]<0), observations=rows)


if __name__ == "__main__":
    report = evaluate()
    path = Path(__file__).with_name("results.json")
    if path.exists():
        recorded = json.loads(path.read_text(encoding="utf8"))
        if report["series_sha256"] != recorded["series_sha256"]:
            raise ValueError("dataset changed since the evaluation")
        np.testing.assert_allclose(report["ci95"],recorded["ci95"],atol=1e-10,rtol=0)
    else:
        path.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")
    print({k:v for k,v in report.items() if k!="observations"})
