"""Exact trusted E547 scalar audit function; no original top-level execution."""
import math
import numpy as np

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
