"""Controlled full-length generator fixture. Reject data opens outside the practice allowlist."""
import json
import os
from pathlib import Path
from random import Random
import sys

from src.statistics.campaign_books import ordered_pages
from tools.monitored_study_pass import run
from tools.phase1_b3_books import calculate
from tools.phase1_fitted_setting_support import stages

DEST=Path("tmp/b3_full_synthetic_v1")
SETTINGS={k:v[0] for k,v in stages().items()}|{"delete":"matched"}


def guard(dest):
    base=Path.cwd().resolve()
    writable=dest.resolve()
    exact={base/p for p in ("results/E2242/producer_definitions.json","results/E026/v1/manifest.json",
           "results/E026/v1/primary_19/conf.properties","data/raw/E008_sources/STA-Eva_def.bit",
           "data/raw/E008_sources/STA-EvaT_def.bit","data/raw/LR007_naibbe/v2_sources/07_naibbe_v2.py",
           "data/raw/LR007_naibbe/v2_sources/10_references__naibbe_tables.csv")}
    dirs=[base/p for p in ("results/E2359/calibration_design","data/processed/E026/v1/primary",
                           "data/processed/E2359/timm")]
    def check_access(event,args):
        if event!="open" or not isinstance(args[0],(str,bytes)):return
        p=Path(os.fsdecode(args[0])).resolve()
        if not p.is_relative_to(base) or p.is_relative_to(writable):return
        if p.suffix in (".py",".pyc") and any(p.is_relative_to(base/q) for q in ("src","tools")):return
        if p in exact or any(p.is_relative_to(d) for d in dirs):return
        raise PermissionError("synthetic data allowlist denied "+str(p.relative_to(base)))
    sys.addaudithook(check_access)


def exercise(family,seed,dest=DEST):
    guard(dest)
    rng=Random(241395)
    # A small invented lexicon, including possible terminal contractions and
    # individually drawn nonce words, supplies every page with surplus source.
    vocab=[a+b+c for a in ("ma","li","cu","se","pr","mo") for b in ("t","n","l","r")
           for c in ("us","um","a","er","ur","o")]
    stocks={p["page"]:[rng.choice(vocab) if rng.random()>.12 else
                       "".join(rng.choices("acilmnoprstux",k=rng.randint(3,9))) for _ in range(800)]
            for p in ordered_pages()} if family not in ("grille","timm") else {}
    name=family+"_"+str(seed)
    dest.mkdir(parents=True,exist_ok=True)
    return run(dest,name,lambda:calculate(family,SETTINGS[family],seed,stocks,dest/(name+"_java"),True),
               cpu_cap=120)


if __name__=="__main__":
    family,=sys.argv[1:]
    if family=="batch":
        import subprocess
        consumed=0
        for f in ("plain","abbreviate","delete","coordinate","naibbe","grille","timm"):
            base=DEST/(f+"_241395")
            if not base.with_suffix(".started").exists():
                if consumed+120+(60 if f=="timm" else 0)>900:raise RuntimeError("aggregate cap")
                subprocess.run([sys.executable,"-B","-m","tools.phase1_b3_practice",f],check=True,timeout=240)
            consumed+=json.loads(base.with_suffix(".resources.json").read_bytes())["cpu_seconds"]
            row=json.loads(base.with_suffix(".json").read_bytes())
            consumed+=row["details"].get("java",{}).get("cpu_seconds",0)
            assert consumed<900 and sum(p.stat().st_size for p in DEST.rglob("*") if p.is_file())<=64*1024**2
            print(f,round(consumed,2),flush=True)
        sys.exit()
    assert family in SETTINGS
    exercise(family,241395)
