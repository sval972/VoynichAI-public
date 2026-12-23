"""Independent full derived-frame and panel reconstruction, no pixels."""
import sys,time,json,gzip
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1130_inputs import verify,packed_sources,load
from tools.E1130_selection_oracle import rebuild
def main():
    start=time.monotonic()
    for p in ('data/metadata/E1130_selection_preregistration.json','data/metadata/E1130_selection_code_freeze.json','results/E1122/manifest.json','results/E1130/selection_output_freeze.json'):verify(load(p))
    expected=rebuild(packed_sources(load('results/E1122/manifest.json')),load('data/metadata/folio_split.json'),load('data/metadata/yale_canvases.json'))
    with gzip.open(R/'results/E1130/selection/selection.json.gz','rt') as f:observed=json.load(f)
    assert expected==observed,'Complete independent frame, exclusions, allpairs, ranks, and greedy panels'
    result=dict(audit='PASS',seconds=time.monotonic()-start,independent_dynamic_edit=True,exact_complete_output=True,frame=len(expected['frame']),exclusions=len(expected['exclusions']),pairs=sum(len(p['candidate_pairs']) for p in expected['pages']),image_access=False)
    with (R/'results/E1130/selection_audit.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
