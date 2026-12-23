from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.E190_pixel_geometry_helpers import dataset,input_tensor
from src.imaging.local_pixel_reader import LocalReader,ctc_objective,optimizer,update
from src.imaging.local_pixel_replay import functional
from tools.run_positional_inventory import dump,sha
configure(torch);rows=dataset();B={z['id']:z for z in rows};saved=np.load('results/E190/v1/generated_rows.npz',allow_pickle=False);layouts=[]
for row in rows:
 id=row['id'];a=row['X'];b=saved[id+'_X'];c=b.copy();k=b.copy(order='K');np.testing.assert_array_equal(a,b);np.testing.assert_array_equal(a,k);t=input_tensor('coarse',row);u=torch.tensor(c,dtype=torch.float32,device='cuda');v=torch.tensor(k,dtype=torch.float32,device='cuda');assert t.stride()==v.stride();layouts.append(dict(id=id,numpy_original_strides=list(a.strides),saved_strides=list(b.strides),old_copy_strides=list(c.strides),preserved_copy_strides=list(k.strides),GPU_original_stride=list(t.stride()),GPU_old_copy_stride=list(u.stride()),GPU_preserved_copy_stride=list(v.stride())))
m=LocalReader('coarse').cuda();a=optimizer(m.parameters());order=np.random.default_rng(186004).permutation(24).tolist()
for i in order:
 real=B[f'FIT_{i:03d}'];blank=B[f"EMPTY_white_{len(real['X']):03d}"]
 for row in (real,blank):update(m,a,input_tensor('coarse',row),row['target'])
row=B['FIT_variable_003'];t=input_tensor('coarse',row);u=torch.tensor(saved[row['id']+'_X'].copy(),dtype=torch.float32,device='cuda');v=torch.tensor(saved[row['id']+'_X'].copy(order='K'),dtype=torch.float32,device='cuda');z=m(t);y=m(u);x=m(v);P=dict(m.named_parameters());w=functional('coarse',v,P);losses=[float(ctc_objective(q,row['target']).detach()) for q in (z,y,x,w)];out=dict(status='layout_difference_demonstrated',rows=len(layouts),differing_tensor_layouts=sum(z['GPU_original_stride']!=z['GPU_old_copy_stride'] for z in layouts),fixed_tensor_layouts_match_all=True,original_loss=losses[0],old_C_copy_loss=losses[1],preserved_K_copy_loss=losses[2],functional_preserved_loss=losses[3],original_vs_C_max_logit_difference=float(torch.max(torch.abs(z-y)).detach()),original_vs_K_bit_exact=torch.equal(z,x),original_vs_functional_K_bit_exact=torch.equal(z,w),all_layouts=layouts,script_sha256=sha(__file__),original_verifier_fail_retained=True);assert losses[0]==losses[2]==losses[3] and losses[0]!=losses[1];dump(Path('logs/research_continuation_to_5pct/E190_tensor_layout_diagnosis_v1.json'),out);print({k:v for k,v in out.items() if k!='all_layouts'})
