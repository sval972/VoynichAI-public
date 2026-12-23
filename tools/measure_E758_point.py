"""Entire fixed TRAIN detail, unchanged instrument; no hint-based selection."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import hashlib,json,sys,time
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.spatial_components import measure
from src.corpus.retained_point_probe import admit_metadata,evaluate_point
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def dump(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
for name in ['E758_preregistration.json','E758_annotation_freeze.json','E758_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p
assert load('results/E758/v1/gate_qualification.json')['success']
selected=admit_metadata(load('data/metadata/folio_split.json'),load('results/E034/v1/mapping.json'),load('results/E034/v1/regions.json'))
annotation=load('results/E758/v1/annotation_observations.json');assert annotation['P1']=='PASS_LOCALIZATION_ONLY_SINGLE_OBSERVER'
out=root/'results/E758/v1/measurements';out.mkdir(exist_ok=False);start=time.perf_counter()
source=selected['P2_detail']['path']
with Image.open(root/source) as im:lum=im.convert('L');w,h=lum.size;raw=lum.tobytes()
assert (w,h)==(275,120)
gray=[list(raw[y*w:(y+1)*w]) for y in range(h)]
lp='results/E758/v1/measurements/detail_L.bin'
with (root/lp).open('xb') as f:f.write(raw)
artifacts=[lp];cases={};gates={}
for t in [128,64,192]:
    m=measure(gray,t) # Only pixels/threshold, never labels or hints.
    mp=f'results/E758/v1/measurements/T{t}_mask.bin'
    with (root/mp).open('xb') as f:f.write(bytes(int(v<t) for v in raw))
    artifacts.append(mp);m.update(mask_path=mp,mask_sha256=sha(mp));cases[str(t)]=m
    gates[str(t)]=evaluate_point(m,annotation)
r=dict(utc=datetime.now(timezone.utc).isoformat(),source=source,source_sha256=sha(source),source_origin=annotation['source_origin'],
       source_role='native TRAIN image re-exposure, not heldout',L_path=lp,L_sha256=sha(lp),thresholds=[128,64,192],
       measurements=cases,point_function='UNKNOWN',entire_detail_used=True,new_crop_or_threshold_tuning=False)
rp='results/E758/v1/point_measurements.json';dump(rp,r);artifacts.append(rp)
s=dict(utc=datetime.now(timezone.utc).isoformat(),P1=annotation['P1'],
       P2='PASS_SUPPLIED_POINT_GEOMETRY_ONLY' if gates['128']['pass_all'] else 'FAIL_PRIMARY_TRANSFER_GATE',
       P3='PASS_BOTH_SENSITIVITIES_ONLY' if all(gates[str(t)]['pass_all'] for t in [64,192]) else 'FAIL_SENSITIVITY_TRANSFER_GATE',
       stable_all_three=all(g['pass_all'] for g in gates.values()),gates=gates,threshold_cases=3,views=2,
       point_function='UNKNOWN',no_language_key_or_meaning=True,no_protected_body=True,seconds=time.perf_counter()-start)
sp='results/E758/v1/point_summary.json';dump(sp,s);artifacts.append(sp)
dump('results/E758/v1/measurement_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,
     hashes={p:sha(p) for p in artifacts},artifact_bytes=sum((root/p).stat().st_size for p in artifacts)))
print(json.dumps(s))
