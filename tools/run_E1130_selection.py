"""First registered derived-TRAIN panel selection; no image access."""
import sys,time,json,gzip,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1130_inputs import verify,packed_sources,load,sha
from src.statistics.physical_word_pairs import select
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    start=time.monotonic();reg=load('data/metadata/E1130_selection_preregistration.json');manifest=load('results/E1122/manifest.json')
    verify(reg);verify(manifest)
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_physical_word_pairs.py'));assert tests.wasSuccessful()
    paths=['src/statistics/physical_word_pairs.py','tools/E1130_inputs.py','tools/E1130_selection_oracle.py','tools/run_E1130_selection.py','tools/audit_E1130_selection.py','tests/test_physical_word_pairs.py']
    write('data/metadata/E1130_selection_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_selection=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1130/selection';out.mkdir(parents=True,exist_ok=False)
    write('results/E1130/selection/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,image_access=False))
    try:
        result=select(packed_sources(manifest),load('data/metadata/folio_split.json'),load('data/metadata/yale_canvases.json'))
        data=gzip.compress(json.dumps(result,separators=(',',':')).encode(),mtime=0)
        assert len(data)<reg['output_cap_bytes'] and time.monotonic()-start<reg['phase_seconds']
        with (out/'selection.json.gz').open('xb') as f:f.write(data)
        write('results/E1130/selection/complete.json',dict(complete=True,seconds=time.monotonic()-start,bytes=len(data),outcome=result['outcome'],history_candidates=result['history_candidates'],paired_ordinary_loci=result['paired_ordinary_loci'],exclusion_counts=result['exclusion_counts'],pages=len(result['pages']),ready_pages=sum(p['ready'] for p in result['pages'])))
        write('results/E1130/selection_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.iterdir() if p.is_file()}))
        print(json.dumps(load('results/E1130/selection/complete.json')),flush=True)
    except BaseException as e:
        write('results/E1130/selection/FAILED.json',dict(error=type(e).__name__,message=str(e),seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
