"""Measure only the five frozen printed controls after complete qualification."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import hashlib,json,sys,time
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.spatial_components import measure,evaluate
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def dump(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
for name in ['E757_preregistration.json','E757_annotation_freeze.json','E757_qualification_code_freeze.json','E757_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p
assert load('results/E757/v1/scientific_qualification.json')['patterns']==65536
assert load('results/E757/v1/unit_test_result.json')['success'] and load('results/E757/v1/gate_fixture_result.json')['success']
assert load('results/E757/v1/annotation_observations.json')['P1']=='PASS_SINGLE_OBSERVER_CROP_LOCALIZATION_ONLY'
plan=load('results/E757/v1/crop_plan_v1.json');out=root/'results/E757/v1/measurements';out.mkdir(exist_ok=False)
start=time.perf_counter();rows=[];artifacts=[];thresholds=[128,64,192]
for r in plan['rows']:
    number=r['row'];path=f'results/E757/v1/crops/row_{number:02d}.png'
    with Image.open(root/path) as im:
        lum=im.convert('L');w,h=lum.size;raw=lum.tobytes()
    gray=[list(raw[y*w:(y+1)*w]) for y in range(h)]
    lp=f'results/E757/v1/measurements/row_{number:02d}_L.bin'
    with (root/lp).open('xb') as f:f.write(raw)
    artifacts.append(lp);records={}
    for t in thresholds:
        # Hints/labels are not passed to this measurement.
        m=measure(gray,t)
        mp=f'results/E757/v1/measurements/row_{number:02d}_T{t}_mask.bin'
        with (root/mp).open('xb') as f:f.write(bytes(int(v<t) for v in raw))
        artifacts.append(mp);m.update(mask_path=mp,mask_sha256=sha(mp));records[str(t)]=m
    rows.append(dict(row=number,label=r['label'],crop_path=path,crop_sha256=sha(path),
                     source_origin=r['crop'][:2],L_path=lp,L_sha256=sha(lp),measurements=records))
result=dict(utc=datetime.now(timezone.utc).isoformat(),source_sha256=plan['source_sha256'],thresholds=thresholds,
            rows=rows,algorithm_inputs='Frozen crop L samples and threshold only; hints applied after measurement',
            control_role='primed documentary/TRAIN development, not blind evaluation')
rp='results/E757/v1/measurement_rows.json';dump(rp,result);artifacts.append(rp)
gates={str(t):evaluate(plan['rows'],[r['measurements'][str(t)] for r in rows]) for t in thresholds}
summary=dict(utc=datetime.now(timezone.utc).isoformat(),P1='PASS_SINGLE_OBSERVER_CROP_LOCALIZATION_ONLY',
             P2='PASS_PRINTED_CONTROL_ONLY' if gates['128']['pass_all'] else 'FAIL_PRINTED_CONTROL_GATE',
             P3='PASS_BOTH_SENSITIVITIES_PRINTED_CONTROL_ONLY' if all(gates[str(t)]['pass_all'] for t in [64,192]) else 'FAIL_SENSITIVITY_GATE',
             gates=gates,rows=5,threshold_cases=15,views=6,seconds=time.perf_counter()-start,
             no_native_or_protected_body=True,no_encoder_or_decipherment=True)
sp='results/E757/v1/measurement_summary.json';dump(sp,summary);artifacts.append(sp)
dump('results/E757/v1/measurement_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,
     source_sha256=plan['source_sha256'],hashes={p:sha(p) for p in artifacts},artifact_bytes=sum((root/p).stat().st_size for p in artifacts)))
print(json.dumps(summary))
