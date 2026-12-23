"""Independent scalar ROI selection/sampling/centered correlation/gates."""
from pathlib import Path
import math,statistics,re
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import local_path
def median(v):return statistics.median(v) if v else None
def close(a,b):
    assert (a is None)==(b is None)
    if a is not None:assert abs(a-b)<=1e-10,(a,b)
def audit(folder):
    o=Path(folder);s=load(o/'case_input.json');m=load(o/'metrics.json')
    with Image.open(local_path(s['source_path'])) as im:assert im.mode=='L';source=np.asarray(im).copy()
    with Image.open(local_path(s['target_path'])) as im:assert im.mode=='L';target=np.asarray(im).copy()
    mask=np.load(local_path(s['support_path']),allow_pickle=False);assert mask.dtype==bool and mask.shape==source.shape;x0,y0,x1,y1=s['box'];centers=[]
    for y in range(16,source.shape[0]-15,16):
        for x in range(16,source.shape[1]-15,16):
            if x-16>=x0 and x+16<=x1 and y-16>=y0 and y+16<=y1 and sum(bool(mask[py,px]) for py in range(y-16,y+16) for px in range(x-16,x+16))>=512:centers.append([x,y])
    with np.load(o/'selection.npz',allow_pickle=False) as z:selection={k:z[k].copy() for k in z.files}
    assert selection['centers'].tolist()==centers and selection['cellids'].tolist()==[0]*len(centers)
    for i,(x,y) in enumerate(centers):
        assert selection['weights'][i].tolist()==[bool(mask[py,px]) for py in range(y-16,y+16) for px in range(x-16,x+16)]
        assert selection['reference_samples'][i].tolist()==[int(source[py,px]) for py in range(y-16,y+16) for px in range(x-16,x+16)]
    poses={};samples_count=0;corr_count=0;maximum=0.
    for key,a in s['poses'].items():
        assert re.fullmatch('[a-zA-Z0-9_]+',key)
        with np.load(o/('pose_'+key+'.npz'),allow_pickle=False) as z:rows={k:z[k].copy() for k in z.files}
        scores=[];defineds=[]
        for i,(x,y) in enumerate(centers):
            values=[];valid=[]
            for py in range(y-16,y+16):
                for px in range(x-16,x+16):
                    u=a[0][0]*px+a[0][1]*py+a[0][2];v=a[1][0]*px+a[1][1]*py+a[1][2];inside=0<=u<=target.shape[1]-1 and 0<=v<=target.shape[0]-1;value=0.
                    if inside:
                        left,top=math.floor(u),math.floor(v);right,bottom=min(left+1,target.shape[1]-1),min(top+1,target.shape[0]-1);fx,fy=u-left,v-top;value=(1-fx)*(1-fy)*int(target[top,left])+fx*(1-fy)*int(target[top,right])+(1-fx)*fy*int(target[bottom,left])+fx*fy*int(target[bottom,right])
                    values.append(value);valid.append(inside)
            assert rows['target_valid'][i].tolist()==valid;err=max(abs(v-float(w)) for v,w in zip(values,rows['target_samples'][i]));assert err<=1e-10;maximum=max(maximum,err);samples_count+=1024
            active=[j for j,yes in enumerate(selection['weights'][i]) if yes];av=[float(selection['reference_samples'][i,j]) for j in active];bv=[values[j] for j in active];am=math.fsum(av)/len(av);bm=math.fsum(bv)/len(bv);da=[v-am for v in av];db=[v-bm for v in bv];aa=math.fsum(v*v for v in da);bb=math.fsum(v*v for v in db);ok=all(valid[j] for j in active) and aa>1e-12 and bb>1e-12;score=max(-1.,min(1.,math.fsum(v*w for v,w in zip(da,db))/math.sqrt(aa*bb))) if ok else -1.;close(score,float(rows['patch_scores'][i]));assert ok==bool(rows['patch_defined'][i]);scores.append(score);defineds.append(ok);corr_count+=1
        poses[key]=dict(scores=scores,defined=defineds);metrics=m['poses'][key];close(median(scores),metrics['median_cell_score']);close(sum(defineds)/len(defineds) if defineds else 0,metrics['defined_fraction'])
    ca=poses['candidate'];wa=poses['wrong_shift64'];n=len(centers);cs=median(ca['scores']);ws=median(wa['scores']);gap=median([v-w for v,w in zip(ca['scores'],wa['scores'])]);af=sum(ca['defined'])/n if n else 0.;bf=sum(wa['defined'])/n if n else 0.;gates=dict(at_least2_patches=n>=2,candidate_defined90=af>=.9,wrong_defined90=bf>=.9,candidate_score60=cs is not None and cs>=.6,paired_gap30=gap is not None and gap>=.3);status='SUPPORTED_LOCAL_IMAGE_AGREEMENT' if all(gates.values()) else ('UNKNOWN_SPARSE' if n<2 else 'REFUSE_LOCAL_IMAGE_AGREEMENT');assert m['status']==status and m['gates']==gates and m['patches']==n
    for key,v in dict(candidate_score=cs,wrong_score=ws,paired_gap=gap,candidate_defined_fraction=af,wrong_defined_fraction=bf).items():close(v,m[key])
    if 'nominal_published' in poses:close(median([v-w for v,w in zip(ca['scores'],poses['nominal_published']['scores'])]),m['candidate_minus_nominal_paired_score'])
    return dict(status='pass',decision=status,patches=n,scalar_samples=samples_count,scalar_correlations=corr_count,max_sample_discrepancy=maximum)
