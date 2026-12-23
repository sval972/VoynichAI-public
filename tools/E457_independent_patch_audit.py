"""Separate scalar sampling, centered sums, patch selection and decision audit."""
from pathlib import Path
import math,statistics,re
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import local_path

def median(values):return statistics.median(values) if values else None
def close(a,b):
    assert (a is None)==(b is None)
    if a is not None:assert abs(a-b)<=1e-10,(a,b)

def audit_case(folder):
    r=Path(folder);spec=load(r/'case_input.json')
    with Image.open(local_path(spec['source_path'])) as im:assert im.mode=='L';source=np.asarray(im).copy()
    with Image.open(local_path(spec['target_path'])) as im:assert im.mode=='L';target=np.asarray(im).copy()
    support=np.load(local_path(spec['support_path']),allow_pickle=False);assert support.shape==source.shape and support.dtype==bool
    with np.load(r/'selection.npz',allow_pickle=False) as pack:selection={k:pack[k].copy() for k in pack.files}
    expected_centers=[];expected_cells=[];height,width=source.shape
    for y in range(16,height-15,16):
        for x in range(16,width-15,16):
            cellx,celly=math.floor(4*x/width),math.floor(4*y/height)
            if (cellx+celly)%2!=1:continue
            if any(math.floor(4*px/width)!=cellx for px in [x-16,x+15]) or any(math.floor(4*py/height)!=celly for py in [y-16,y+15]):continue
            if np.count_nonzero(support[y-16:y+16,x-16:x+16])>=512:expected_centers.append([x,y]);expected_cells.append(cellx+4*celly)
    assert selection['centers'].tolist()==expected_centers and selection['cellids'].tolist()==expected_cells
    for i,(x,y) in enumerate(expected_centers):
        assert np.array_equal(selection['weights'][i],support[y-16:y+16,x-16:x+16].reshape(-1));assert np.array_equal(selection['reference_samples'][i],source[y-16:y+16,x-16:x+16].reshape(-1))
    summary=load(r/'metrics.json');sample_checks=0;corr_checks=0;max_sample_error=0;pose_summaries={}
    for name,matrix in spec['poses'].items():
        assert re.fullmatch('[a-zA-Z0-9_]+',name);assert len(matrix)==2 and all(len(row)==3 for row in matrix) and all(math.isfinite(v) for row in matrix for v in row)
        with np.load(r/('pose_'+name+'.npz'),allow_pickle=False) as pack:arrays={k:pack[k].copy() for k in pack.files}
        assert arrays['target_samples'].shape==selection['reference_samples'].shape;score_rows=[];defined_rows=[]
        for i,(cx,cy) in enumerate(expected_centers):
            samples=[];valid=[]
            for py in range(cy-16,cy+16):
                for px in range(cx-16,cx+16):
                    x=matrix[0][0]*px+matrix[0][1]*py+matrix[0][2];y=matrix[1][0]*px+matrix[1][1]*py+matrix[1][2];inside=0<=x<=target.shape[1]-1 and 0<=y<=target.shape[0]-1
                    if inside:
                        ix,iy=math.floor(x),math.floor(y);nx,ny=min(ix+1,target.shape[1]-1),min(iy+1,target.shape[0]-1);fx,fy=x-ix,y-iy;value=(1-fx)*(1-fy)*int(target[iy,ix])+fx*(1-fy)*int(target[iy,nx])+(1-fx)*fy*int(target[ny,ix])+fx*fy*int(target[ny,nx])
                    else:value=0.
                    samples.append(value);valid.append(inside)
            assert valid==arrays['target_valid'][i].tolist();errors=[abs(x-float(y)) for x,y in zip(samples,arrays['target_samples'][i])];assert max(errors,default=0)<=1e-10;max_sample_error=max(max_sample_error,max(errors,default=0));sample_checks+=len(samples)
            active=[j for j,yes in enumerate(selection['weights'][i]) if yes];av=[float(selection['reference_samples'][i,j]) for j in active];bv=[samples[j] for j in active];am=math.fsum(av)/len(active);bm=math.fsum(bv)/len(active);da=[v-am for v in av];db=[v-bm for v in bv];aa=math.fsum(v*v for v in da);bb=math.fsum(v*v for v in db);defined=all(valid[j] for j in active) and aa>1e-12 and bb>1e-12;score=max(-1.,min(1.,math.fsum(x*y for x,y in zip(da,db))/math.sqrt(aa*bb))) if defined else -1.;assert bool(arrays['patch_defined'][i])==defined;close(score,float(arrays['patch_scores'][i]));score_rows.append(score);defined_rows.append(defined);corr_checks+=1
        cells=sorted(set(expected_cells));cell_values={str(c):median([v for v,g in zip(score_rows,expected_cells) if g==c]) for c in cells};metrics=summary['poses'][name]
        for cell,value in cell_values.items():close(value,metrics['cells'][cell])
        overall=median(list(cell_values.values()));fraction=sum(defined_rows)/len(defined_rows) if defined_rows else 0;close(overall,metrics['median_cell_score']);close(fraction,metrics['defined_fraction']);pose_summaries[name]=dict(cells=cell_values,median_cell_score=overall,defined_fraction=fraction)
    candidate=pose_summaries['candidate'];wrong=pose_summaries['wrong_shift64'];cells=sorted(set(expected_cells));gap=median([candidate['cells'][str(c)]-wrong['cells'][str(c)] for c in cells]);gates=dict(at_least20_fixed_patches=len(expected_centers)>=20,at_least6_odd_cells=len(cells)>=6,candidate_defined_fraction_at_least90pct=candidate['defined_fraction']>=.9,wrong_defined_fraction_at_least90pct=wrong['defined_fraction']>=.9,candidate_median_cell_score_at_least60pct=candidate['median_cell_score'] is not None and candidate['median_cell_score']>=.6,median_paired_cell_gap_at_least30pct=gap is not None and gap>=.3)
    assert gates==summary['gates'];assert summary['status']==('ACCEPT_PIXEL_AGREEMENT' if all(gates.values()) else 'REFUSE_PIXEL_AGREEMENT');assert summary['fixed_patches']==len(expected_centers) and summary['odd_cells']==len(cells);close(gap,summary['median_paired_cell_gap'])
    return dict(status='pass_independent_scalar_pixel_audit',case=spec['case'],scalar_target_samples=sample_checks,scalar_patch_correlations=corr_checks,max_sample_discrepancy=max_sample_error,decision=summary['status'],all_patch_records_retained=True,overlapping_samples_not_independent_data=True)
