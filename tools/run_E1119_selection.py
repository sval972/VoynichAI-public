"""E1119 selection phase only; no image/network API is present."""
import gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.space_pressure_selection import select
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    start=time.monotonic();reg=load('data/metadata/E1119_selection_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_space_pressure_selection.py'));assert tests.wasSuccessful()
    code=['src/statistics/space_pressure_selection.py','tests/test_space_pressure_selection.py','tools/run_E1119_selection.py','tools/audit_E1119_selection.py']
    write('data/metadata/E1119_selection_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_selection=True,tests=tests.testsRun,bindings={p:sha(p) for p in code}))
    (R/'results/E1119').mkdir(exist_ok=False)
    with gzip.open(R/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as f:records=[(i,json.loads(line)) for i,line in enumerate(f)]
    value=select(records,load('data/metadata/folio_split.json'),load('data/metadata/yale_canvases.json'))
    write('results/E1119/selection.json',value)
    assert time.monotonic()-start<reg['phase_seconds']
    assert (R/'results/E1119/selection.json').stat().st_size<reg['output_cap_bytes']
    write('results/E1119/selection_complete.json',dict(seconds=time.monotonic()-start,outcome=value['outcome'],image_access=False,retrieval_registered=False))
    write('results/E1119/selection_output_freeze.json',dict(bindings={p:sha(p) for p in ('results/E1119/selection.json','results/E1119/selection_complete.json')}))
    print(value['outcome'],value['history_candidates'],value['candidate_pairs'],'candidate pairs',round(time.monotonic()-start,3))
if __name__=='__main__':main()
