"""Separate scalar-form frame mapping and integral-image morphology audit."""
import math
from pathlib import Path
import numpy as np
from tools.run_positional_inventory import load

def rectangular_morphology(mask,rx,ry,erosion=False):
    padded=np.pad(mask.astype(np.int64),((ry,ry),(rx,rx)),constant_values=0)
    integral=np.pad(padded.cumsum(axis=0).cumsum(axis=1),((1,0),(1,0)),constant_values=0);kx,ky=2*rx+1,2*ry+1
    counts=integral[ky:,kx:]-integral[:-ky,kx:]-integral[ky:,:-kx]+integral[:-ky,:-kx]
    return counts==kx*ky if erosion else counts>0

def sample_support(rx,ry,support):
    ix=np.floor(rx+.5).astype(np.int64);iy=np.floor(ry+.5).astype(np.int64);valid=(ix>=0)&(iy>=0)&(ix<support.shape[1])&(iy<support.shape[0]);out=np.zeros(ix.shape,dtype=bool);out[valid]=support[iy[valid],ix[valid]];return out

def audit_masks(p,frames,out):
    support=np.load(p['reference_support_source'],allow_pickle=False);m=load(p['nominal_reference_center_map'])['matrix_estimated_float'];a,b,tx=m[0];c,d,ty=m[1];det=a*d-b*c;sw,sh=frames[0]['working_size'];tw,th=frames[1]['working_size'];box=p['target_context']['box'];wo,ho=box[2]-box[0],box[3]-box[1]
    sx=(np.arange(sw)+.5)*support.shape[1]/sw-.5;sy=(np.arange(sh)+.5)*support.shape[0]/sh-.5;sxx,syy=np.meshgrid(sx,sy);source_raw=sample_support(sxx,syy,support)
    ux=(np.arange(tw)+.5)*wo/tw-.5+box[0];uy=(np.arange(th)+.5)*ho/th-.5+box[1];u,v=np.meshgrid(ux,uy);x=(d*(u-tx)-b*(v-ty))/det;y=(-c*(u-tx)+a*(v-ty))/det;target_raw=sample_support(x,y,support)
    rx=math.ceil(p['target_margin_original_pixels']*tw/wo);ry=math.ceil(p['target_margin_original_pixels']*th/ho);source_final=rectangular_morphology(source_raw,4,4,True);target_final=rectangular_morphology(target_raw,rx,ry,False)
    expected={'source_raw_support':source_raw,'target_raw_nominal_support':target_raw,'source_mask':source_final,'target_mask':target_final}
    for key,array in expected.items():assert np.array_equal(array,np.load(out/(key+'.npy'),allow_pickle=False)),key
    receipt=load(out/'eligibility_geometry.json');assert receipt['source_erosion_radius_working']==4 and receipt['target_dilation_radius_working']==[rx,ry]
    return dict(status='pass_all_mask_pixels',mask_pixels_checked=sum(v.size for v in expected.values()),source_eligible_pixels=int(source_final.sum()),target_eligible_pixels=int(target_final.sum()),independent_integral_image_morphology=True,scalar_form_frame_mapping_separate_from_matrix_inverse=True,nominal_support_not_physical_glyph_truth=True)
