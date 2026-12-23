"""Finer vertical bands on the frozen view; no new normalization/segmentation."""
import numpy as np
from src.imaging.line_ctc_control import features

def finer_features(gray,mask):
 mask=np.asarray(mask)
 if mask.dtype!=np.bool_:raise ValueError('Literal Boolean mask required')
 _,view=features(gray,mask)
 ink=1-view.astype(np.float64)/255
 if ink.shape[1]%2:ink=np.pad(ink,((0,0),(0,1)))
 T=ink.shape[1]//2;base=ink.reshape(16,2,T,2).mean(axis=(1,3)).T;padded=np.pad(base,((2,2),(0,0)));X=np.column_stack([padded[k:k+T] for k in range(5)]+[np.ones(T)])
 assert X.shape==(T,81)
 return X,view

def recover_coarse(X):
 X=np.asarray(X)
 if X.dtype!=np.float64 or X.ndim!=2 or not 1<=len(X)<=512 or X.shape[1]!=81 or not np.all(np.isfinite(X)) or not np.all(X[:,-1]==1):raise ValueError('Frozen finite fine feature dimensions/bias required')
 return np.column_stack([X[:,:80].reshape(len(X),5,8,2).mean(axis=3).reshape(len(X),40),np.ones(len(X))])

def parameter_count(inputs,hidden,classes=30):
 if type(inputs) is not int or type(hidden) is not int or type(classes) is not int or not 2<=inputs<=256 or not 1<=hidden<=128 or not 1<=classes<=30:raise ValueError('Bounded emission dimensions required')
 return inputs*hidden+(hidden+1)*classes
