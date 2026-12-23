"""Independent integer-pair rational mapping, without producer geometry imports."""
from pathlib import Path
from decimal import Decimal
from math import gcd
from functools import cmp_to_key
import sys,json,csv
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E438_preregistration.json');f=load('data/metadata/E438_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E438/v1');assert not (o/'independent_map_audit.json').exists()
def norm(n,d):
    assert d!=0
    if d<0:n,d=-n,-d
    g=gcd(n,d);return n//g,d//g
def num(v):
    assert type(v) in [str,int];a=Decimal(v);assert a.is_finite();t=a.as_tuple();n=int(''.join(map(str,t.digits)) or '0')*(-1 if t.sign else 1);e=t.exponent
    return norm(n*10**max(e,0),10**max(-e,0))
def add(a,b):return norm(a[0]*b[1]+b[0]*a[1],a[1]*b[1])
def div(a,b):return norm(a[0]*b[1],a[1]*b[0])
def sub(a,b):return add(a,(-b[0],b[1]))
def txt(a):return str(a[0]) if a[1]==1 else str(a[0])+'/'+str(a[1])
def cmp(a,b):return (a[0]*b[1]>b[0]*a[1])-(a[0]*b[1]<b[0]*a[1])
def envelope(v):
    x=sorted([q[0] for q in v],key=cmp_to_key(cmp));y=sorted([q[1] for q in v],key=cmp_to_key(cmp));return [x[0],y[0],x[-1],y[-1]]
def inside(b,r):return cmp(r[0],b[0])<=0 and cmp(b[0],b[2])<0 and cmp(b[2],r[2])<=0 and cmp(r[1],b[1])<=0 and cmp(b[1],b[3])<0 and cmp(b[3],r[3])<=0
def display(b,w,h):
    u=[n//d if i<2 else -((-n)//d) for i,(n,d) in enumerate(b)];c=[max(0,u[0]),max(0,u[1]),min(w,u[2]),min(h,u[3])];empty=c[2]<=c[0] or c[3]<=c[1];return dict(unclipped_integer_box=u,clipped_integer_box=None if empty else c,clipping_applied=c!=u,empty_display=empty)
raw=Path('data/raw/E437_tracing_metadata/rosettes')
with (raw/'poly_transforms_f85v_86r.csv').open(newline='',encoding='utf8') as h:table=list(csv.reader(h))
assert table[0]==['paragraph','origin_x','origin_y','scale','offset_dx','offset_dy','role'];selected=[r for r in table[1:] if r[0].strip()=='1'];assert len(selected)==1;r=selected[0];ox,oy,s,dx,dy=[num(v) for v in r[1:6]];assert s[0]>0
d=json.loads((raw/'gallows/f85v_86r_P1.json').read_bytes(),parse_float=str);poly=json.loads(Path('data/raw/E436_TRAIN_frame/polygons.json').read_bytes(),parse_float=str);pr=next(r for r in poly['polygons'] if type(r.get('id')) is int and r['id']==1)
if pr.get('points'):rb=envelope([[num(v) for v in q] for q in pr['points']])
else:
    cx,cy,rx,ry=[num(pr[k]) for k in ['cx','cy','rxOuter','ryOuter']];rb=[sub(cx,rx),sub(cy,ry),add(cx,rx),add(cy,ry)]
rows=load(o/'mapped_records.json');summary=load(o/'summary.json');assert len(rows)==len(d['gallows'])==19;assert type(d['paraNum']) is int and d['paraNum']==1;w,h=p['image_size'];tw,th=d['imageWH'];imagebound=[(0,1),(0,1),(w,1),(h,1)];tracebound=[(0,1),(0,1),(tw,1),(th,1)];vertices=0
for i,(a,g) in enumerate(zip(rows,d['gallows'])):
    assert a['source_index']==i and a['id']==g['id'];points=[[num(v) for v in q] for q in g['polygon']];assert len(points)>=3 and all(len(q)==2 for q in points);mapped=[[add(add(ox,dx),div(q[0],s)),add(add(oy,dy),div(q[1],s))] for q in points];b=envelope(mapped);rawbox=envelope(points);assert cmp(b[0],b[2])<0 and cmp(b[1],b[3])<0
    assert a['status']=='pass_geometry' and a['source_vertices_fraction']==[[txt(v) for v in q] for q in points] and a['mapped_vertices_fraction']==[[txt(v) for v in q] for q in mapped];assert a['mapped_envelope_fraction']==list(map(txt,b)) and a['raw_envelope_fraction']==list(map(txt,rawbox));assert a['raw_trace_envelope_contained']==inside(rawbox,tracebound) and a['mapped_image_envelope_contained']==inside(b,imagebound) and a['mapped_region_envelope_contained']==inside(b,rb);assert all(a[k]==v for k,v in display(b,w,h).items());assert a['exact_roundtrip'];vertices+=len(points)
ids=[r['id'] for r in rows];assert all(type(v) is int for v in ids) and len(set(ids))==19;gate=tw==3600 and all(r['mapped_image_envelope_contained'] for r in rows);assert summary['Q2']==('PASS_DECLARED_FRAME_AND_IMAGE_ENVELOPES' if gate else 'FAIL_OR_UNKNOWN');assert summary['mapped_vertices']==vertices and summary['invalid_records']==0 and summary['declared_trace_image_size']==[tw,th]
for key,field in [('raw_trace_envelopes_contained','raw_trace_envelope_contained'),('mapped_image_envelopes_contained','mapped_image_envelope_contained'),('mapped_region_envelopes_contained','mapped_region_envelope_contained')]:assert summary[key]==sum(r[field] for r in rows)
expected_t=dict(region_id=1,origin_x=txt(ox),origin_y=txt(oy),scale=txt(s),offset_dx=txt(dx),offset_dy=txt(dy));assert summary['selected_numeric_transform']==expected_t
smallest=min(ids);a=next(r for r in rows if r['id']==smallest);b=[]
for v in a['mapped_envelope_fraction']:
    n,sep,den=v.partition('/');b.append(norm(int(n),int(den) if sep else 1))
exp=[add(v,(-39,1) if i<2 else (39,1)) for i,v in enumerate(b)];future=load(o/'fixed_future_view_plan.json');assert future['plan']==dict(selected_id=smallest,source_index=a['source_index'],margin=39,expanded_fraction=list(map(txt,exp)),**display(exp,w,h));assert future['no_view_performed'] and future['raw_image_sha256']==sha('data/raw/E436_TRAIN_frame/raw_candidate.jpg');assert 'Ran 23 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train';guard=load('logs/storage_resume_2026_10_03/E438_FIXED_TRACE_MAP_guard.json');assert guard['worker_returncode']==0 and not guard['storage_events'] and not guard['stop_reason'];verify_bindings(f['bindings'])
dump(o/'independent_map_audit.json',dict(status='pass',Q1='PASS_23_FIXTURES',Q2=summary['Q2'],Q3='PASS_INDEPENDENT_INTEGER_PAIR_ARITHMETIC',candidate_records=19,exact_vertices=vertices,smallest_id=smallest,original_source_hashes_unchanged=True,no_images_or_transcription_values_viewed=True,physical_alignment_unit_or_language_truth='UNKNOWN'));print(load(o/'independent_map_audit.json'))
