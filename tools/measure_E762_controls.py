from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import sys,json,hashlib,time,copy
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.photometric_split import select_threshold,transform
from src.corpus.spatial_components import measure,evaluate
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def dump(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,separators=(',',':'));f.write('\n')
for name in ['E762_preregistration.json','E762_code_freeze.json','E757_annotation_freeze.json','E757_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p
assert load('results/E762/v1/scientific_qualification.json')['status']=='PASS'
out=root/'results/E762/v1/measurements';out.mkdir(exist_ok=False)
plan=load('results/E757/v1/crop_plan_v1.json');conditions=['I0','I1','I2','I3','I4','C0','C1']
start=time.perf_counter();records=[];artifacts=[];hints={}
def store(path,content):
    with (root/path).open('xb') as f:f.write(content)
    artifacts.append(path)
for row in plan['rows']:
    n=row['row'];source=f'results/E757/v1/crops/row_{n:02d}.png'
    with Image.open(root/source) as im:
        lum=im.convert('L');w,h=lum.size;raw=lum.tobytes()
    gray=[list(raw[y*w:(y+1)*w]) for y in range(h)]
    # Evaluate only in explicit local/canvas coordinates, after measurement.
    hint=copy.deepcopy(row);x0,y0=row['crop'][:2];hint['crop']=[0,0,w,h]
    for key in ['body_hint','modifier_hint']:
        if hint[key] is not None:hint[key]=[v-(x0 if i%2==0 else y0) for i,v in enumerate(hint[key])]
    hints[n]=hint
    for cond in conditions:
        g=transform(gray,cond);width=len(g[0]);height=len(g);values=bytes(v for line in g for v in line)
        base=f'results/E762/v1/measurements/row_{n:02d}_{cond}';lp=base+'_L.bin';store(lp,values)
        selected=select_threshold(g);m=None;mask_path=None
        if selected['ready']:
            m=measure(g,selected['threshold']);mask_path=base+'_adaptive_mask.bin'
            store(mask_path,bytes(int(v<selected['threshold']) for v in values))
        fixed=None;fixed_mask=None
        if cond.startswith('I'):
            fixed=measure(g,128);fixed_mask=base+'_fixed128_mask.bin';store(fixed_mask,bytes(int(v<128) for v in values))
        records.append(dict(row=n,condition=cond,source_path=source,source_sha256=sha(source),
             coordinate_role='Derived control canvas; only left original rectangle maps to historical source',
             width=width,height=height,L_path=lp,L_sha256=sha(lp),selection=selected,adaptive=m,
             adaptive_mask_path=mask_path,fixed128=fixed,fixed128_mask_path=fixed_mask))
gates={};comparators={}
for cond in conditions:
    rows=[r for r in records if r['condition']==cond]
    if cond!='C0':gates[cond]=evaluate([hints[i] for i in range(1,6)],[r['adaptive'] for r in rows])
    if cond.startswith('I'):comparators[cond]=evaluate([hints[i] for i in range(1,6)],[r['fixed128'] for r in rows])
P1=all(gates[c]['pass_all'] for c in conditions[:5])
P2=all(not c['pass_row'] for c in comparators['I2']['rows'])
P3=all(r['selection']['threshold'] is None and r['adaptive'] is None for r in records if r['condition']=='C0') and all(not r['pass_row'] for r in gates['C1']['rows'])
summary=dict(utc=datetime.now(timezone.utc).isoformat(),P1='PASS' if P1 else 'FAIL',P2='PASS_DIAGNOSTIC' if P2 else 'FAIL',P3='PASS_EXPECTED_REFUSALS' if P3 else 'FAIL',
 adaptive_gates=gates,fixed128_gates=comparators,case_count=len(records),photometric_cases=25,constant_cases=5,neighbor_cases=5,
 thresholds={c:[r['selection']['threshold'] for r in records if r['condition']==c] for c in conditions},seconds=time.perf_counter()-start,
 views=0,native_protected_body_reads=0,geometry_or_function_claim=False)
dump('results/E762/v1/measurement_rows.json',dict(utc=datetime.now(timezone.utc).isoformat(),records=records,canvas_hints=hints));artifacts.append('results/E762/v1/measurement_rows.json')
dump('results/E762/v1/measurement_summary.json',summary);artifacts.append('results/E762/v1/measurement_summary.json')
dump('results/E762/v1/measurement_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,
 hashes={p:sha(p) for p in artifacts},artifact_bytes=sum((root/p).stat().st_size for p in artifacts)))
print(json.dumps(summary))
