#!/usr/bin/env python3
"""Compare regenerated CSV outputs against the supplied original Drive snapshots."""
import argparse, json, math, sys
from pathlib import Path
import pandas as pd
import numpy as np
REPO=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument("run_directory",type=Path)
ap.add_argument("--stages",type=int,nargs="+",default=list(range(1,13)))
ap.add_argument("--rtol",type=float,default=1e-6)
ap.add_argument("--atol",type=float,default=1e-8)
a=ap.parse_args()
records=[]
for p in sorted((REPO/"04_Outputs").rglob("*.csv")):
    if not any(p.name.startswith(f"NB{i:02d}_") for i in a.stages):continue
    rel=p.relative_to(REPO); q=a.run_directory/rel
    if not q.exists():
        records.append((str(rel),"MISSING"));continue
    try:
        x,y=pd.read_csv(p),pd.read_csv(q)
        if x.shape!=y.shape or list(x.columns)!=list(y.columns):raise AssertionError("shape/columns differ")
        for k in x:
            if pd.api.types.is_numeric_dtype(x[k]) and pd.api.types.is_numeric_dtype(y[k]):
                np.testing.assert_allclose(x[k],y[k],rtol=a.rtol,atol=a.atol,equal_nan=True,err_msg=k)
            else:
                pd.testing.assert_series_equal(x[k].fillna("").astype(str),y[k].fillna("").astype(str),check_names=False)
        status="MATCH"
    except Exception as e:
        status="DIFFERENT: "+str(e).splitlines()[0][:200]
    records.append((str(rel),status))
for p,s in records:print(s,p)
print(f"Matched {sum(s=='MATCH' for p,s in records)}/{len(records)} CSV files")
sys.exit(0 if all(s=="MATCH" for p,s in records) else 1)
