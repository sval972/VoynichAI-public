from pathlib import Path
from fractions import Fraction as F
import sys,json,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E459_preregistration.json');f=load('data/metadata/E459_pre_view_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E459/v1');assert not (o/'independent_projection_audit.json').exists();check_guard('E459_OUTLINE_PREPARATION')
def full(rows):return [[F(v) for v in r] for r in rows]+[[F(0),F(0),F(1)]]
def product(a,b):return [[sum((a[i][k]*b[k][j] for k in range(3)),F(0)) for j in range(3)] for i in range(3)]
def point(m,q):return [sum((m[i][j]*F(q[j]) for j in range(2)),m[i][2]) for i in range(2)]
ms=[full(json.loads(Path(v).read_text(encoding='utf8'),parse_float=str)['original_source_to_target_affine_matrix']) for v in p['matrix_paths']];center=product(product(ms[2],ms[1]),ms[0]);edge=product(product([[F(1),F(0),F(1,2)],[F(0),F(1),F(1,2)],[F(0),F(0),F(1)]],center),[[F(1),F(0),F(-1,2)],[F(0),F(1),F(-1,2)],[F(0),F(0),F(1)]])
plan=load(o/'projection_plan.json');assert plan['center_matrix_fraction']==[[str(v) for v in r] for r in center[:2]];assert plan['edge_matrix_fraction']==[[str(v) for v in r] for r in edge[:2]]
r=next(v for v in load('results/E438/v1/mapped_records.json') if v['id']==1);assert r['source_index']==0 and plan['source_vertices_fraction']==r['source_vertices_fraction'];points=[point(edge,q) for q in r['source_vertices_fraction']];assert plan['projected_vertices_fraction']==[[str(v) for v in pt] for pt in points];pad=p['institutional_margin'];bounds=[min(pt[0] for pt in points)-pad,min(pt[1] for pt in points)-pad,max(pt[0] for pt in points)+pad,max(pt[1] for pt in points)+pad];assert plan['envelope_plus_margin_fraction']==list(map(str,bounds));box=[math.floor(bounds[0]),math.floor(bounds[1]),math.ceil(bounds[2]),math.ceil(bounds[3])];w,h=p['institutional_size'];clipped=[max(0,box[0]),max(0,box[1]),min(w,box[2]),min(h,box[3])];permit=box==clipped and clipped[2]>clipped[0] and clipped[3]>clipped[1];assert plan['plan']['unclipped_integer_box']==box and plan['plan']['clipped_integer_box']==clipped
frames=load('results/E456/v1/working_frames.json');so=frames[0]['original_size'];sw=frames[0]['working_size'];to=frames[1]['original_size'];tw=frames[1]['working_size'];down=product(ms[2],ms[1]);x0,y0,x1,y1=p['reference_local_box'];actual=load(o/'local_coverage.json')
with np.load('results/E456/v1/fitted_candidate.npz',allow_pickle=False) as z:
    source=z['matched_source'];target=z['matched_target'];m=z['matrix']
    for subset in ['fit_indices','check_indices']:
        rows=[]
        for idx in z[subset]:
            x,y=map(float,source[idx]);sx=(x+.5)*so[0]/sw[0];sy=(y+.5)*so[1]/sw[1]
            if x0<=sx<x1 and y0<=sy<y1:
                u,v=map(float,target[idx]);dx=float(m[0,0])*x+float(m[0,1])*y+float(m[0,2])-u;dy=float(m[1,0])*x+float(m[1,1])*y+float(m[1,2])-v;ox=dx*to[0]/tw[0];oy=dy*to[1]/tw[1];iv=[float(down[i][0])*ox+float(down[i][1])*oy for i in [0,1]];rows.append(dict(pair_index=int(idx),source_original_edge_position=[sx,sy],target_working_residual=[dx,dy],institutional_residual=iv,institutional_distance=math.hypot(*iv)))
        assert actual[subset]['count']==len(rows) and actual[subset]['distinct_source_positions']==len(set(tuple(v['source_original_edge_position']) for v in rows))
        for a,b in zip(rows,actual[subset]['records']):
            assert a['pair_index']==b['pair_index']
            for key in ['source_original_edge_position','target_working_residual','institutional_residual']:assert all(abs(x-y)<=1e-10 for x,y in zip(a[key],b[key]))
            assert abs(a['institutional_distance']-b['institutional_distance'])<=1e-10
with np.load('results/E458/v1/selection.npz',allow_pickle=False) as z:
    near=[i for i,(x,y) in enumerate(z['centers']) if x0<=(int(x)+.5)*so[0]/sw[0]<x1 and y0<=(int(y)+.5)*so[1]/sw[1]<y1]
assert actual['E458_patch_centers_in_context']==near;b=load(o/'display_binding.json');assert b['all_views_permitted']==permit and b['source_sha256']==sha(p['source_path'])
if permit:
    d=b['display'];assert d['box']==box;l,t,right,bottom=box
    with Image.open(p['source_path']) as im:im.load();assert im.mode=='RGB' and list(im.size)==[w,h];raw=np.asarray(im)
    with Image.open(d['original_crop']) as im:crop=np.asarray(im);assert im.mode=='RGB' and np.array_equal(crop,raw[t:bottom,l:right])
    k=p['display_scale'];dp=[[math.floor((v-origin)*k+F(1,2)) for v,origin in zip(pt,[l,t])] for pt in points];assert d['closed_display_vertices']==dp+[dp[0]];ch,cw=crop.shape[:2];repeat=np.empty((ch*k,cw*k,3),dtype=np.uint8)
    for dy in range(k):
        for dx in range(k):repeat[dy::k,dx::k]=crop
    outlined=Image.fromarray(repeat.copy());ImageDraw.Draw(outlined).line([tuple(v) for v in dp+[dp[0]]],fill=tuple(p['line_color']),width=p['line_width']);expected=np.concatenate([repeat,np.asarray(outlined)],axis=1)
    with Image.open(d['diagnostic']) as im:assert im.mode=='RGB' and np.array_equal(np.asarray(im),expected)
assert 'Ran 30 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train';verify_bindings(f['bindings']);dump(o/'independent_projection_audit.json',dict(status='pass',P1='PASS_INDEPENDENT_RATIONAL_CHAIN_VERTICES_CROP_PIXELS',P2='COVERAGE_DIAGNOSTIC_ONLY',local_fit_count=actual['fit_indices']['count'],local_check_count=actual['check_indices']['count'],E458_local_patch_centers=len(near),context_box=box,all_views_permitted=permit,visual_views_so_far=0,physical_unit_truth=False,E456_primary_refusal_preserved=True,shared_decoder_and_renderer=True));print(load(o/'independent_projection_audit.json'))
