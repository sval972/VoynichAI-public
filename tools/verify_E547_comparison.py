from pathlib import Path
from io import BytesIO
import sys,base64,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E547_preregistration.json');verify_bindings(p['bindings']);stage=sys.argv[1];assert stage in ['qualification','pair'];verify_bindings(load(f'data/metadata/E547_{stage}_output_binding.json')['bindings'])
def audit(left,right,saved):
    height,width=left.shape[:2];assert right.shape[:2]==(height,width);ys=range(8,height-8,8);xs=range(8,width-8,8)
    def pixel(a,y,x):
        value=a[y,x]
        return float(value) if a.ndim==2 else (77*int(value[0])+150*int(value[1])+29*int(value[2]))/256
    original=[pixel(left,y,x) for y in ys for x in xs];mx=math.fsum(original)/len(original);vx=math.fsum((v-mx)**2 for v in original);results=[]
    for record in saved['rows']:
        name=record['candidate'];values=[]
        for y in ys:
            for x in xs:
                yy,xx=y,x
                if name in ['MIRROR_X','ROTATE_180']:xx=width-1-x
                if name in ['MIRROR_Y','ROTATE_180']:yy=height-1-y
                if name=='SHIFT_X_PLUS':xx+=8
                if name=='SHIFT_X_MINUS':xx-=8
                if name=='SHIFT_Y_PLUS':yy+=8
                if name=='SHIFT_Y_MINUS':yy-=8
                values.append(pixel(right,yy,xx))
        my=math.fsum(values)/len(values);vy=math.fsum((v-my)**2 for v in values);corr=math.fsum((a-mx)*(b-my) for a,b in zip(original,values))/math.sqrt(vx*vy) if vx and vy else None;mae=math.fsum(abs(a-b) for a,b in zip(original,values))/len(values);assert record['sampled_pixels']==len(values) and math.isclose(record['mean_absolute_difference'],mae,abs_tol=1e-8)
        if corr is None:assert record['correlation'] is None
        else:assert math.isclose(record['correlation'],corr,abs_tol=1e-9)
        results.append(corr)
    exact=left.shape==right.shape and np.array_equal(left,right);assert exact==saved['exact_same_mode_and_pixels'];margin=results[0]-max(results[1:]) if all(r is not None for r in results) else None;wanted=margin is not None and results[0]>=.98 and margin>=.02;assert wanted==saved['limited_spatial_diagnostic'];return len(original)*len(results)
checked=0
if stage=='qualification':
    rows=load('results/E547/qualification/known_source_controls.json');assert len(rows)==4
    for row in rows:
        with Image.open(row['source_path']) as image:left=np.asarray(image).copy()
        with Image.open(BytesIO(base64.b64decode(row['JPEG_quality90_base64']))) as image:right=np.asarray(image).copy()
        checked+=audit(left,right,row['positive']);checked+=audit(left,np.roll(right,8,axis=0),row['shift_negative'])
    summary=load('results/E547/qualification/summary.json');assert summary['native_P2_interpretation_allowed']==all(r['positive']['limited_spatial_diagnostic'] and not r['shift_negative']['limited_spatial_diagnostic'] for r in rows);output=Path('results/E547/qualification/independent_comparison_audit.json')
else:
    inputs=load('data/metadata/E547_pair_input_binding.json');verify_bindings(inputs['bindings']);saved=load('results/E547/native_pair/pair_comparison.json');assert saved['status']=='pass_computation_not_semantic_validation'
    with Image.open(inputs['selected_path']) as image:image.seek(0);image.load();left=np.asarray(image).copy()
    with Image.open(inputs['primary_path']) as image:image.load();right=np.asarray(image).copy()
    checked+=audit(left,right,saved['metrics']);output=Path('results/E547/native_pair/independent_comparison_audit.json')
dump(output,dict(status='pass',stage=stage,fixed_grid_candidate_points_checked=checked,no_production_comparison_import=True,independent_scalar_fsum_arithmetic=True,shared_Pillow_decoders_disclosed=True,no_new_manual_views=True))
