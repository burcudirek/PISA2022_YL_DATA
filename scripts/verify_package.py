#!/usr/bin/env python3
"""Verify checked-in file integrity, notebook syntax, and key data dimensions."""
from pathlib import Path
import hashlib, re, nbformat, pandas as pd
r=Path(__file__).resolve().parents[1]
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
for line in (r/'SHA256SUMS.txt').read_text().splitlines():
    if not line:continue
    d,p=line.split('  ',1)
    assert digest(r/p)==d,p
for folder in ['00_Original_Notebooks','03_Notebooks']:
    files=sorted((r/folder).glob('*.ipynb'))
    assert len(files)==12, folder
    for p in files:
        n=nbformat.read(p,as_version=4); nbformat.validate(n)
        if folder=='03_Notebooks':
            for c in n.cells:
                if c.cell_type=='code':compile(c.source,p.name,'exec')
d=pd.read_parquet(r/'02_Processed_Data/04_Science_Extension/PISA2022_TUR_analysis_ready_science.parquet')
assert d.shape==(7250,111)
assert d.CNTSTUID.nunique()==7250 and d.CNTSCHID.nunique()==196
assert {'W_FSTUWT',*[f'W_FSTURWT{i}' for i in range(1,81)],*[f'PV{i}SCIE' for i in range(1,11)]}.issubset(d.columns)
import numpy as np
for p in sorted((r/'02_Processed_Data').rglob('*.parquet')):
    a=pd.read_parquet(p)
    dtype={c:'string' for c in a if not pd.api.types.is_numeric_dtype(a[c])}
    b=pd.read_csv(p.with_suffix('.csv'),dtype=dtype,low_memory=False)
    assert a.shape==b.shape and list(a.columns)==list(b.columns)
    for c in a:
        if pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]):
            np.testing.assert_allclose(a[c],b[c],rtol=1e-8,atol=1e-8,equal_nan=True)
        else:
            assert a[c].astype('string').fillna('').eq(b[c].astype('string').fillna('')).all(),(p,c)
print("PASS: SHA-256, 24 notebook files, portable syntax, science data dimensions and weights/PVs")
