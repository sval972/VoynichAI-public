"""Independent rational-pair projection and scalar local geometry audit."""
from pathlib import Path
from decimal import Decimal
from math import gcd,floor,ceil,hypot
from functools import cmp_to_key
import sys,json
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E443_preregistration.json');f=load('data/metadata/E443_pre_view_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E443/v1');assert not (o/'independent_high_resolution_audit.json').exists()
def norm(n,d):
    assert d!=0
    if d<0:n,d=-n,-d
    g=gcd(n,d);return n//g,d//g
def num(v):
    assert type(v) in [str,int]
    if type(v) is str and '/' in v:n,d=v.split('/');return norm(int(n),int(d))
    t=Decimal(v).as_tuple();assert type(t.exponent) is int;n=int(''.join(map(str,t.digits)) or '0')*(-1 if t.sign else 1);return norm(n*10**max(t.exponent,0),10**max(-t.exponent,0))
def add(a,b):return norm(a[0]*b[1]+b[0]*a[1],a[1]*b[1])
def mul(a,b):return norm(a[0]*b[0],a[1]*b[1])
def sub(a,b):return add(a,(-b[0],b[1]))
def text(a):return str(a[0]) if a[1]==1 else str(a[0])+'/'+str(a[1])
def cmp(a,b):return (a[0]*b[1]>b[0]*a[1])-(a[0]*b[1]<b[0]*a[1])
def project(point,m):
    x,y=map(num,point);return [add(add(mul(row[0],x),mul(row[1],y)),row[2]) for row in m]
raw=json.loads(Path('results/E442/v1/original_frame_candidate.json').read_bytes(),parse_float=str);center=[[num(v) for v in row] for row in raw['original_source_to_target_affine_matrix']];edge=[[r[0],r[1],add(r[2],sub((1,2),mul((1,2),add(r[0],r[1]))))] for r in center];projection=load(o/'projection_plan.json');assert projection['fitted_pixel_center_matrix_fraction']==[[text(v) for v in r] for r in center] and projection['applied_pixel_edge_matrix_fraction']==[[text(v) for v in r] for r in edge];assert projection['center_to_edge_convention_shift_fraction']==[text(sub(edge[i][2],center[i][2])) for i in range(2)]
r=next(r for r in load('results/E438/v1/mapped_records.json') if r['id']==1);assert r['source_index']==0;points=[project(q,edge) for q in r['mapped_vertices_fraction']];assert projection['projected_candidate_vertices_fraction']==[[text(v) for v in q] for q in points];x0,y0,x1,y1=p['viewer_context_box'];corners=[project(q,edge) for q in [[x0,y0],[x1,y0],[x1,y1],[x0,y1]]];xs=sorted([q[0] for q in corners],key=cmp_to_key(cmp));ys=sorted([q[1] for q in corners],key=cmp_to_key(cmp));bounds=[xs[0],ys[0],xs[-1],ys[-1]];unclipped=[v[0]//v[1] if i<2 else -((-v[0])//v[1]) for i,v in enumerate(bounds)];w,h=p['institutional_size'];clipped=[max(0,unclipped[0]),max(0,unclipped[1]),min(w,unclipped[2]),min(h,unclipped[3])];empty=clipped[2]<=clipped[0] or clipped[3]<=clipped[1];contained=cmp((0,1),bounds[0])<=0 and cmp(bounds[0],bounds[2])<0 and cmp(bounds[2],(w,1))<=0 and cmp((0,1),bounds[1])<=0 and cmp(bounds[1],bounds[3])<0 and cmp(bounds[3],(h,1))<=0;expected_plan=dict(source_context_box=p['viewer_context_box'],projected_edge_corners_fraction=[[text(v) for v in q] for q in corners],projected_edge_envelope_fraction=list(map(text,bounds)),projected_context_contained=contained,unclipped_integer_box=unclipped,clipped_integer_box=None if empty else clipped,clipping_applied=clipped!=unclipped,empty_display=empty);assert projection['plan']==expected_plan
frames=load('results/E442/v1/working_frames.json')
with np.load('results/E442/v1/fitted_candidate.npz',allow_pickle=False) as n:a=n['matched_source'];target=n['matched_target'];matrix=n['matrix'];ci=n['check_indices']
local=[];so=frames[0]['original_size'];sw=frames[0]['working_size'];to=frames[1]['original_size'];tw=frames[1]['working_size']
for idx in ci:
    x,y=map(float,a[idx]);sx=(x+.5)*so[0]/sw[0];sy=(y+.5)*so[1]/sw[1]
    if x0<=sx<x1 and y0<=sy<y1:
        u,v=map(float,target[idx]);dx=(float(matrix[0,0])*x+float(matrix[0,1])*y+float(matrix[0,2])-u)*to[0]/tw[0];dy=(float(matrix[1,0])*x+float(matrix[1,1])*y+float(matrix[1,2])-v)*to[1]/tw[1];local.append(dict(pair_index=int(idx),source_original_edge_position=[sx,sy],institutional_residual_vector=[dx,dy],institutional_residual_distance=hypot(dx,dy)))
actual=load(o/'local_geometric_checks.json');assert len(local)==actual['count']==len(actual['records'])
for a,b in zip(local,actual['records']):
    assert a['pair_index']==b['pair_index'];assert all(abs(x-y)<=1e-10 for field in ['source_original_edge_position','institutional_residual_vector'] for x,y in zip(a[field],b[field]));assert abs(a['institutional_residual_distance']-b['institutional_residual_distance'])<=1e-10
dist=sorted(r['institutional_residual_distance'] for r in local)
def quantile(q):
    if not dist:return None
    pos=(len(dist)-1)*q;lo=floor(pos);hi=ceil(pos);return dist[lo]+(dist[hi]-dist[lo])*(pos-lo)
med=quantile(.5);q95=quantile(.95);mx=max(dist) if dist else None
for field,v in [('median_institutional_pixels',med),('p95_institutional_pixels',q95),('max_institutional_pixels',mx)]:assert actual[field] is None if v is None else abs(actual[field]-v)<=1e-10
localpass=len(dist)>=3 and med<=1 and q95<=3;status='SUPPORTED_MATCHED_POINT_DIAGNOSTIC' if localpass else ('UNKNOWN_SPARSE' if len(dist)<3 else 'FAIL_DIAGNOSTIC');assert actual['P2']==status;permit=contained and not empty;b=load(o/'display_binding.json');assert b['all_views_permitted']==permit;views=load('data/metadata/E443_view_receipts.json');obs=load('data/metadata/E443_visual_observations_v1.json')
if permit:
    display=b['display'];box=clipped;l,t,r,bottom=box;assert display['fixed_box']==box
    with Image.open(p['source_path']) as im:im.load();assert im.mode=='RGB' and list(im.size)==[w,h];pixels=np.asarray(im).copy()
    with Image.open(display['original_crop']['path']) as im:assert im.mode=='RGB';crop=np.asarray(im).copy()
    assert np.array_equal(crop,pixels[t:bottom,l:r]) and sha(display['original_crop']['path'])==display['original_crop']['sha256'];k=p['display_scale'];dp=[]
    for pt in points:
        q=[]
        for v,origin in zip(pt,[l,t]):
            localnum=sub(v,(origin,1));numerator,den=localnum;q.append((2*numerator*k+den)//(2*den))
        dp.append(q)
    closed=dp+[dp[0]];assert display['diagnostic']['closed_display_vertices']==closed;ch,cw=crop.shape[:2];repeat=np.empty((ch*k,cw*k,3),dtype=np.uint8)
    for dy in range(k):
        for dx in range(k):repeat[dy::k,dx::k]=crop
    right=Image.fromarray(repeat.copy());ImageDraw.Draw(right).line([tuple(q) for q in closed],fill=tuple(p['line_color']),width=p['line_width']);expected=np.concatenate([repeat,np.asarray(right)],axis=1)
    with Image.open(display['diagnostic']['path']) as im:assert im.mode=='RGB';plot=np.asarray(im).copy()
    assert np.array_equal(expected,plot) and sha(display['diagnostic']['path'])==display['diagnostic']['sha256'];assert len(views)==2 and [v['path'] for v in views]==[display['original_crop']['path'],display['diagnostic']['path']]
else:assert not views and b['display'] is None
assert all(v['requested_detail']=='original' and sha(v['path'])==v['sha256'] for v in views);assert obs['same_primed_observer'] and not obs['new_transcription_or_semantic_assignment'];assert obs['candidate_mark_association'] in ['HANDWRITING','ILLUSTRATION','UNKNOWN'] and obs['outline_to_ink_correspondence'] in ['SUPPORTED','CONTRADICTED','UNKNOWN'];assert obs['physical_script_unit_sound_meaning_or_original_camera_truth']=='UNKNOWN';assert 'Ran 26 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');g=load('logs/storage_resume_2026_10_03/E443_HIGH_RESOLUTION_PREPARATION_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train';verify_bindings(f['bindings']);dump(o/'independent_high_resolution_audit.json',dict(status='pass',P1='PASS_EXACT_RATIONAL_PAIR_PROJECTION_PIXEL_DISPLAY' if permit else 'FAIL_OR_UNKNOWN',P2=status,P3=dict(association=obs['candidate_mark_association'],outline=obs['outline_to_ink_correspondence']),P4='PASS_INDEPENDENT_GEOMETRY_LOCAL_CHECKS_PIXELS_AND_SCOPE',local_check_points=len(local),institutional_context_box=clipped,manual_views=len(views),shared_Pillow_decoder_line_renderer_explicit=True,visual_judgment_not_independently_verified=True,physical_unit_or_language_truth='UNKNOWN'));print(load(o/'independent_high_resolution_audit.json'))
