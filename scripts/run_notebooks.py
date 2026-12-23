#!/usr/bin/env python3
"""Execute portable notebooks in a separate workspace; never overwrite reference files."""
import argparse, json, os, shutil, sys, time
from pathlib import Path
import nbformat
from nbclient import NotebookClient

REPO=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument("--mode", choices=["full","processed","python","synthesis"], default="processed",
                help="full: NB01–12, including raw OECD input and R; processed: NB02–07,09–12 with saved science extension and NB08 QC; python: processed without NB06 (saved NB06 results); synthesis: NB07,12 from saved results")
ap.add_argument("--engine", choices=["jupyter","cells"], default="jupyter", help="Jupyter kernel (default) or execute plain Python cells without a kernel; latter does not capture notebook display outputs.")
ap.add_argument("--stages", nargs="+", type=int, help="Explicit notebook numbers; reference prerequisites retained. Use only for targeted tests.")
ap.add_argument("--workdir", type=Path, default=None, help="New/empty output directory (default: runs/<timestamp>)")
args=ap.parse_args()
work=(args.workdir or REPO/"runs"/time.strftime("%Y%m%d-%H%M%S")).resolve()
if work==REPO or (work.exists() and any(work.iterdir())):
    sys.exit("Choose a new or empty --workdir; the repository is immutable.")
work.mkdir(parents=True, exist_ok=True)
stages=args.stages or {"full":list(range(1,13)), "processed":[2,3,4,5,6,7,9,10,11,12], "python":[2,3,4,5,7,9,10,11,12], "synthesis":[7,12]}[args.mode]
if not all(1 <= i <= 12 for i in stages) or stages!=sorted(set(stages)):
    sys.exit("Stages must be unique, ascending numbers 1–12.")
if 6 in stages and not shutil.which("Rscript"):
    sys.exit("NB06 needs Rscript + WeMix. Install them or use --mode python.")
for folder in ["02_Processed_Data","04_Outputs","03_Notebooks","01_Raw_OECD"]:
    shutil.copytree(REPO/folder,work/folder)
if args.mode=="full" and args.stages is None:
    # No precomputed results: retain only directories. NB01 and NB08 rebuild inputs.
    for folder in ["02_Processed_Data","04_Outputs"]:
        for p in (work/folder).rglob("*"):
            if p.is_file(): p.unlink()
else:
    # Remove existing output files from requested stages (not prerequisite stages).
    for i in stages:
        for p in (work/"04_Outputs").rglob(f"NB{i:02d}_*"):
            if p.is_file():p.unlink()
for raw in (["STU_QQQ_SPSS.zip","SCH_QQQ_SPSS.zip"] if 1 in stages else ["STU_QQQ_SPSS.zip"] if 8 in stages else []):
    if not (work/"01_Raw_OECD"/"01_Data_Files"/raw).exists():
        sys.exit(f"Missing raw archive {raw}. See 01_Raw_OECD/01_Data_Files/README.md.")
os.environ["PISA_PROJECT_ROOT"]=str(work)
os.environ["MPLBACKEND"]="Agg"
# Keep small repeated matrix operations efficient and deterministic across machines.
for k in ["OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"]:os.environ[k]="1"
log=[]
for i in stages:
    p=next((work/"03_Notebooks").glob(f"*NB{i:02d}_*.ipynb"))
    nb=nbformat.read(p,as_version=4)
    t=time.monotonic()
    print(f"NB{i:02d}: running",flush=True)
    try:
        if args.engine=="jupyter":
            NotebookClient(nb, timeout=3600, kernel_name="python3", resources={"metadata":{"path":str(work)}}).execute()
        else:
            from IPython.display import display
            import traceback
            ns={"__name__":"__main__","display":display}
            old_cwd=Path.cwd()
            try:
                os.chdir(work)
                for idx,cell in enumerate(nb.cells):
                    if cell.cell_type=="code":
                        print(f"NB{i:02d} cell {idx}",flush=True)
                        exec(compile(cell.source, f"{p.name}:cell_{idx}", "exec"), ns)
            finally:
                os.chdir(old_cwd)
                import matplotlib.pyplot as plt
                plt.close("all")
        status="PASS"
    except Exception as e:
        status="FAIL"
        print(str(e),file=sys.stderr,flush=True)
    nbformat.write(nb,p)
    log.append({"notebook":i,"status":status,"seconds":round(time.monotonic()-t,2)})
    (work/"run_log.json").write_text(json.dumps(log,indent=2),encoding="utf-8")
    print(f"NB{i:02d}: {status} ({log[-1]['seconds']} s)",flush=True)
    if status!="PASS":sys.exit(1)
print("Run directory:",work)
