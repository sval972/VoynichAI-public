from pathlib import Path
import sys,time,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E357_ink_components import gray_pixel,components,retain_counts
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();reg=load('data/metadata/E357_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
q=load('results/E357/qualification_v1/validation.json');assert q['status']=='pass' and q['registration_sha256']==sha('data/metadata/E357_preregistration.json')
check_guard('E357_components_qualification_v1')
R=Path('results/E357/v1');assert not R.exists();R.mkdir(parents=True);records=[]
for source in sorted({w['source'] for w in reg['windows']}):
    with Image.open(source) as full:
        for w in [w for w in reg['windows'] if w['source']==source]:
            x0,y0,x1,y1=w['box'];assert 0<=x0<x1<=full.width and 0<=y0<y1<=full.height
            width,height=x1-x0,y1-y0;assert width*height<=reg['max_pixels']
            with full.crop(w['box']).convert('RGB') as region:gray=bytes(gray_pixel(p) for p in region.getdata())
            for threshold in reg['thresholds']:
                mask=bytes(v<=threshold for v in gray)
                for connectivity in reg['connectivities']:
                    c=components(mask,width,height,connectivity,reg['max_pixels'],reg['max_foreground'],reg['max_components']);r=dict(window=w,threshold=threshold,connectivity=connectivity,gray_sha256=hashlib.sha256(gray).hexdigest(),mask_sha256=hashlib.sha256(mask).hexdigest(),**retain_counts(c,reg['min_area']))
                    r['count_matches_reference']=None if w['reference_length'] is None else r['filtered_component_count']==w['reference_length']
                    records.append(r);dump(R/f'{w["id"]}_t{threshold}_c{connectivity}.json',r)
            assert time.perf_counter()-start<=reg['source_seconds_cap']
    dump(R/('source_checkpoint_'+Path(source).stem+'.json'),dict(source=source,source_sha256=sha(source),complete_windows=[w['id'] for w in reg['windows'] if w['source']==source],completed_records=len(records),seconds=time.perf_counter()-start))
primary=[r for r in records if r['connectivity']==reg['primary_connectivity']]
def robust_mismatch(role):
    ids=[w['id'] for w in reg['windows'] if w['role']==role and w['reference_length'] is not None]
    return [i for i in ids if all(not r['count_matches_reference'] for r in primary if r['window']['id']==i)]
ink=robust_mismatch('historical_ink');key=robust_mismatch('printed_key')
summary=[dict(id=r['window']['id'],role=r['window']['role'],reference_length=r['window']['reference_length'],threshold=r['threshold'],connectivity=r['connectivity'],all_count=r['all_component_count'],filtered_count=r['filtered_component_count'],small_count=r['small_component_count'],count_matches_reference=r['count_matches_reference']) for r in records]
dump(R/'counts.json',summary);dump(R/'predictions.json',dict(G1='PASS',G2='PASS',G3='PASS' if ink else 'FAIL',G4='PASS' if key else 'FAIL',robust_ink_mismatch_windows=ink,robust_printed_mismatch_windows=key,records=len(records),windows=len(reg['windows']),primary_connectivity=8,all_thresholds_and_sensitivity_retained=True,not_glyph_count_or_decipherment=True,seconds=time.perf_counter()-start))
print(dict(records=len(records),ink_robust_mismatches=ink,key_robust_mismatches=key,seconds=time.perf_counter()-start))
