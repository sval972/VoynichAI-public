"""Freeze exact first-candidate panel and code BEFORE any new pixels."""
import sys,gzip,json,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1130_physical_io import load,sha,write
def main():
    for p,h in load('results/E1130/selection_manifest.json')['bindings'].items():assert sha(p)==h,p
    assert load('results/E1130/selection_audit.json')['audit']=='PASS'
    x=json.load(gzip.open(R/'results/E1130/selection/selection.json.gz','rt'));assert x['history_candidates'][0]=='f78r'
    page=next(p for p in x['pages'] if p['page']=='f78r');assert page['ready'] and page['image']['url']=='https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg'
    assert load('data/metadata/folio_split.json')['f78']['split']=='train'
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_physical_form_review.py'));assert tests.wasSuccessful()
    out=R/'results/E1130/physical';out.mkdir(exist_ok=False)
    loci={p['identity'][side]['locus'] for p in page['selected_pairs'] for side in 'ab'}
    panel=dict(page='f78r',image=page['image'],pairs=page['selected_pairs'],lines=[r for r in x['frame'] if r['locus'] in loci],source_history='data/metadata/E1130_f78r_source_history.json',no_pristine_claim=True)
    write('results/E1130/physical/panel.json',panel)
    paths=['experiments/E1130_F78R_PHYSICAL_PROTOCOL.md','data/metadata/E1130_f78r_source_history.json','results/E1130/selection_manifest.json','results/E1130/physical/panel.json','data/metadata/folio_split.json','data/metadata/yale_canvases.json','src/statistics/physical_form_review.py','tests/test_physical_form_review.py','tools/E1130_physical_io.py','tools/prepare_E1130_physical.py','tools/fetch_E1130_physical.py','tools/crop_E1130_physical.py','tools/audit_E1130_physical.py']
    write('data/metadata/E1130_physical_preregistration.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_any_pixels=True,tests=tests.testsRun,request_cap=2,response_byte_cap=30000000,timeout_seconds=45,crops_per_slot=2,total_crop_cap=16,artifact_cap_bytes=67108864,bindings={p:sha(p) for p in paths}))
    print('Frozen f78r / four pairs / eight endpoints; no pixels yet')
if __name__=='__main__':main()
