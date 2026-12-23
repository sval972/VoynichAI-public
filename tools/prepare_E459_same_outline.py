from pathlib import Path
from fractions import Fraction as F
import sys,json,math,subprocess,time
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E456_exact_frame_chain import compose
from tools.E443_fixed_projection import edge_matrix,project
from tools.E439_display_coordinates import display_points,repeat_rgb
from src.imaging.annotation_geometry import display_box
p=load('data/metadata/E459_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E459/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E456_exact_frame_chain','tests.test_E443_fixed_projection','tests.test_E439_display_coordinates','tests.test_annotation_geometry'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 30 tests' in q.stderr
matrices=[json.loads(Path(v).read_text(encoding='utf8'),parse_float=F)['original_source_to_target_affine_matrix'] for v in p['matrix_paths']]
center=compose(matrices[2],compose(matrices[1],matrices[0]));edge=edge_matrix(center)
r=next(r for r in load('results/E438/v1/mapped_records.json') if r['id']==1);assert r['source_index']==0;points=project(r['source_vertices_fraction'],edge);margin=p['institutional_margin'];bounds=[min(v[0] for v in points)-margin,min(v[1] for v in points)-margin,max(v[0] for v in points)+margin,max(v[1] for v in points)+margin];plan=display_box(bounds,p['institutional_size']);permit=not plan['clipping_applied'] and not plan['empty_display']
dump(o/'projection_plan.json',dict(selected_id=1,source_index=0,source_vertices_fraction=r['source_vertices_fraction'],center_matrix_fraction=[[str(v) for v in row] for row in center],edge_matrix_fraction=[[str(v) for v in row] for row in edge],projected_vertices_fraction=[[str(v) for v in row] for row in points],envelope_plus_margin_fraction=[str(v) for v in bounds],plan=plan,author_pixel_convention='UNKNOWN_EDGE_CONVENTION_FIXED',E456_refusal_preserved=True,E458_new_pixel_evidence=True))
frames=load('results/E456/v1/working_frames.json');so=frames[0]['original_size'];sw=frames[0]['working_size'];to=frames[1]['original_size'];tw=frames[1]['working_size'];down=compose(matrices[2],matrices[1]);box=p['reference_local_box'];x0,y0,x1,y1=box
with np.load('results/E456/v1/fitted_candidate.npz',allow_pickle=False) as z:a={k:z[k].copy() for k in ['matched_source','matched_target','matrix','fit_indices','check_indices']}
local={}
for subset in ['fit_indices','check_indices']:
    rows=[]
    for idx in a[subset]:
        x,y=map(float,a['matched_source'][idx]);sx=(x+.5)*so[0]/sw[0];sy=(y+.5)*so[1]/sw[1]
        if x0<=sx<x1 and y0<=sy<y1:
            u,v=a['matched_target'][idx];m=a['matrix'];dx=m[0,0]*x+m[0,1]*y+m[0,2]-u;dy=m[1,0]*x+m[1,1]*y+m[1,2]-v;ox=float(dx)*to[0]/tw[0];oy=float(dy)*to[1]/tw[1];ix=float(down[0][0])*ox+float(down[0][1])*oy;iy=float(down[1][0])*ox+float(down[1][1])*oy
            rows.append(dict(pair_index=int(idx),source_original_edge_position=[sx,sy],target_working_residual=[float(dx),float(dy)],institutional_residual=[ix,iy],institutional_distance=math.hypot(ix,iy)))
    local[subset]=dict(count=len(rows),distinct_source_positions=len(set(tuple(v['source_original_edge_position']) for v in rows)),records=rows)
with np.load('results/E458/v1/selection.npz',allow_pickle=False) as z:sel={k:z[k].copy() for k in z.files}
local['pixel_selection_arrays']={k:list(v.shape) for k,v in sel.items()}
patches=sel['centers'];near=[]
for i,patch in enumerate(patches):
    px,py=map(float,patch);sx=(px+.5)*so[0]/sw[0];sy=(py+.5)*so[1]/sw[1]
    if x0<=sx<x1 and y0<=sy<y1:near.append(i)
local['E458_patch_centers_in_context']=near;local['coverage_not_calibrated_uncertainty']=True;dump(o/'local_coverage.json',local)
display=None
if permit:
    box=plan['clipped_integer_box'];dp=display_points([[str(v) for v in pt] for pt in points],box,p['display_scale'])
    with Image.open(p['source_path']) as im:im.load();assert im.mode=='RGB' and list(im.size)==p['institutional_size'];crop=im.crop(box)
    cp=o/'institutional_original_context.png';crop.save(cp);rep=repeat_rgb(np.asarray(crop),p['display_scale']);right=Image.fromarray(rep.copy());ImageDraw.Draw(right).line(dp+[dp[0]],fill=tuple(p['line_color']),width=p['line_width']);canvas=np.concatenate([rep,np.asarray(right)],axis=1);dg=o/'institutional_same_outline_diagnostic.png';Image.fromarray(canvas).save(dg);display=dict(box=box,original_crop=cp.as_posix(),diagnostic=dg.as_posix(),closed_display_vertices=[list(v) for v in dp]+[list(dp[0])])
dump(o/'display_binding.json',dict(all_views_permitted=permit,display=display,source_sha256=sha(p['source_path'])));dump(o/'summary.json',dict(status='pass_preparation',all_views_permitted=permit,manual_views=0,local_fit_count=local['fit_indices']['count'],local_check_count=local['check_indices']['count'],local_pixel_patch_count=len(near),body_seconds=time.monotonic()-start,no_native_label_truth=True));print(load(o/'summary.json'))
