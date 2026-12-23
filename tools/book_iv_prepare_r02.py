"""Prepare fixed, pre-draw resources for E2388, using only previously exposed historical inputs."""
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
import numpy as np
from tools.book_iv_library_r02 import ROOT, read_catalog
from tools.book_iv_source_pilot import OUT, library, digest
from tools.second_sign_calibration import reference,sources,TABLES
from experiments.E2388_r02.generator import encoded

STORE=Path("tmp/e2388_r02_static")


def main():
    STORE.mkdir(parents=True,exist_ok=True)
    geometry=json.loads((OUT/"mask.json").read_bytes())
    prior=json.loads((OUT/"development_truth.json").read_bytes())
    ordered=sorted((r for r in geometry if r["split"]=="validation"),key=lambda r:digest(f"mask|{r['side']}|{r['line']}"))
    best=sorted(ordered,key=lambda r:-r["length"])[:12]
    assert [r["mask"] for r in prior if r["family"]=="present_gen"]==best+[r for r in ordered if r not in best][:12]
    ref,two,three,_=reference()
    pool=[[p.witness,p.address,p.words] for p in library()]
    static={"pool":pool,"prior":[{k:r[k] for k in ("address","family","mask")} for r in prior],
            "geometry":geometry,"refs":list(sources()[0]),"tables":[m.tolist() for m in (ref,two,three)]}
    pins={}
    for key,obj in static.items():
        data=encoded(obj)
        (STORE/(key+".json")).write_bytes(data)
        pins[key]=sha256(data).hexdigest()
    assert sha256((ROOT/"catalog.jsonl").read_bytes()).hexdigest()==json.loads((ROOT/"catalog_manifest.json").read_bytes())["sha256"]
    inputs=[OUT/"mask.json",OUT/"development_truth.json",TABLES,Path("tools/second_sign_calibration.py"),
            Path("tools/book_iv_source_pilot.py"),Path("tools/fontenay_opportunities.py"),
            Path("data/raw/campaign_known_inputs/pg227.txt"),Path("results/preparation/20261123_ittb/train2/body.bin"),
            Path("literature/sources/psautierims/PsautierIMS-w.xml"),Path("tools/book_iv_library_r02.py"),
            *[Path(f"results/E055/v1/Latin_{b}_tokens.jsonl.gz") for b in ("GEN","EXO","LEV")]]
    archived=subprocess.check_output(["git","show","10d1ae9cd0:tools/second_sign_calibration.py"])
    assert archived==Path("tools/second_sign_calibration.py").read_bytes()
    m=dict(python=platform.python_version(),numpy=np.__version__,prepared=pins,
           input_files={p.as_posix() if not p.is_absolute() else p.relative_to(Path.cwd()).as_posix():sha256(p.read_bytes()).hexdigest() for p in inputs},
           catalog=json.loads((ROOT/"catalog_manifest.json").read_bytes())["sha256"],
           counts=dict(fit_masks=sum(r["split"]=="train" for r in geometry),test_masks=24,
                       max_train=max(len(r["mask"]) for r in geometry if r["split"]=="train"),
                       max_test=max(len(r["mask"]["mask"]) for r in prior)))
    dest=ROOT/"resources.json"
    if dest.exists() and dest.read_bytes()!=encoded(m):
        raise ValueError("Pre-draw resource pins changed")
    dest.write_bytes(encoded(m))
    print(m["counts"],m["python"],m["numpy"])


if __name__=="__main__":
    main()
