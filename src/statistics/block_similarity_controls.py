"""Source-free bag-of-terms similarity controls; no semantic interpretation."""
import numpy as np

def counts(documents,vocabulary):
    if len(set(vocabulary))!=len(vocabulary):raise ValueError('duplicate vocabulary')
    rank={a:i for i,a in enumerate(vocabulary)}
    result=np.zeros((len(documents),len(vocabulary)),dtype=float)
    for i,d in enumerate(documents):
        for a in d:
            if a not in rank:raise ValueError('unknown term')
            result[i,rank[a]]+=1
    return result

def weights(matrix,method):
    x=np.asarray(matrix,dtype=float)
    if x.ndim!=2 or not x.shape[0] or not x.shape[1] or np.any(x<0) or not np.all(np.isfinite(x)):raise ValueError('invalid counts')
    if method=='TF':return x.copy()
    if method=='TFIDF':
        df=(x>0).sum(axis=0);w=np.zeros(x.shape[1]);used=df>0;w[used]=np.log(x.shape[0]/df[used]);return x*w
    if method=='LE':
        if x.shape[0]<2:raise ValueError('entropy requires multiple documents')
        total=x.sum(axis=0);p=np.divide(x,total,out=np.zeros_like(x),where=total>0);terms=np.zeros_like(x);positive=p>0;terms[positive]=p[positive]*np.log(p[positive]);return np.log1p(x)*(1+terms.sum(axis=0)/np.log(x.shape[0]))
    raise ValueError('unknown weighting')

def reduced_coordinates(matrix,rank):
    x=np.asarray(matrix,dtype=float)
    if x.ndim!=2 or not x.size or not np.all(np.isfinite(x)) or isinstance(rank,bool) or not isinstance(rank,int) or not 1<=rank<=min(x.shape):raise ValueError('invalid rank or matrix')
    u,s,_=np.linalg.svd(x,full_matrices=False);return u[:,:rank]*s[:rank],s

def cosine_matrix(coordinates,relative_zero=1e-12):
    x=np.asarray(coordinates,dtype=float)
    if x.ndim!=2 or not x.size or not np.all(np.isfinite(x)) or relative_zero<0:raise ValueError('invalid coordinates')
    norm=np.linalg.norm(x,axis=1);cut=relative_zero*max(norm.max(),1.);valid=norm>cut
    result=[]
    for i in range(len(x)):
        result.append([float(np.dot(x[i],x[j])/(norm[i]*norm[j])) if valid[i] and valid[j] else None for j in range(len(x))])
    return result
