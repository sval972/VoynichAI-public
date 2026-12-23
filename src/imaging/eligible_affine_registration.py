"""Select eligible candidates BEFORE cap; unchanged descriptor/matching/fit gates."""
import numpy as np
import cv2
from src.imaging.affine_frame_registration import PARAMETERS,SEED,mutual_matches,cells
from src.imaging.feature_support_coverage import membership

def select_candidates(records,mask,maximum=3000):
    if records.ndim!=2 or records.shape[1]!=7 or not np.isfinite(records).all() or type(maximum) is not int or maximum<=0:raise ValueError('Finite seven-column candidate records and positive integer cap required')
    inside,_=membership(records[:,:2],mask)
    return np.asarray(sorted(np.flatnonzero(inside).tolist(),key=lambda i:(-records[i,4],records[i,5],records[i,0],records[i,1],records[i,2],records[i,3],records[i,6],i))[:maximum],dtype=np.int64)

def eroded_support(mask,radius=4):
    if mask.dtype!=bool or mask.ndim!=2 or type(radius) is not int or radius<0:raise ValueError('Boolean mask and nonnegative integer radius required')
    return cv2.erode(mask.astype(np.uint8),np.ones((2*radius+1,2*radius+1),dtype=np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0).astype(bool)

def features(image,mask):
    if image.dtype!=np.uint8 or image.ndim!=2 or min(image.shape)<=0 or mask.shape!=image.shape or mask.dtype!=bool:raise ValueError('uint8 gray and equal Boolean mask required')
    cv2.setNumThreads(1);cv2.setRNGSeed(SEED);params=dict(PARAMETERS);params['nfeatures']=0;detector=cv2.SIFT_create(**params);keys=detector.detect(image,None)
    records=np.asarray([[*k.pt,k.size,k.angle,k.response,k.octave,k.class_id] for k in keys],dtype=np.float64).reshape(-1,7);selected=select_candidates(records,mask)
    if len(selected):
        chosen,descriptors=detector.compute(image,[keys[i] for i in selected]);assert len(chosen)==len(selected);points=np.asarray([k.pt for k in chosen],dtype=np.float64).reshape(-1,2);assert np.array_equal(points,records[selected,:2])
    else:points=np.zeros((0,2),dtype=np.float64);descriptors=np.zeros((0,128),dtype=np.float32)
    return points,descriptors,records,selected

def prepare_pair(source,target,source_mask,target_mask):
    sp,sd,sr,si=features(source,source_mask);tp,td,tr,ti=features(target,target_mask);idx,dist=mutual_matches(sd,td);a=sp[idx[:,0]];b=tp[idx[:,1]];cell,fitmask=cells(a,[source.shape[1],source.shape[0]]);fi=np.flatnonzero(fitmask);ci=np.flatnonzero(~fitmask);matrix=None;inliers=np.zeros(len(fi),dtype=np.uint8)
    if len(fi)>=3:
        cv2.setRNGSeed(SEED);matrix,mask=cv2.estimateAffine2D(a[fi],b[fi],method=cv2.RANSAC,ransacReprojThreshold=3,maxIters=2000,confidence=.99,refineIters=10)
        if matrix is not None and mask is not None:inliers=mask.reshape(-1).astype(np.uint8)
    return dict(source_points=sp,source_descriptors=sd,target_points=tp,target_descriptors=td,match_indices=idx,match_distances=dist,matched_source=a,matched_target=b,source_cells=cell,fit_indices=fi,check_indices=ci,fit_inliers=inliers,matrix=np.zeros((0,3),dtype=np.float64) if matrix is None else matrix,source_all_candidate_records=sr,source_selected_candidate_indices=si,target_all_candidate_records=tr,target_selected_candidate_indices=ti)
