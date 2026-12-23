"""Small log-domain CTC core for whole-line export supervision; no glyph truth."""
import numpy as np

def collapse(path,blank=0):
 out=[];last=None
 for k in path:
  if k!=last and k!=blank:out.append(int(k))
  last=k
 return out

def greedy_decode(logits,blank=0):
 a=np.asarray(logits)
 if a.ndim!=2 or not np.all(np.isfinite(a)):raise ValueError('finite two-dimensional logits required')
 return collapse(np.argmax(a,axis=1),blank)

def edit_distance(a,b):
 previous=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  current=[i]
  for j,y in enumerate(b,1):current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(x!=y)))
  previous=current
 return previous[-1]

def loss_gradient(logits,target,blank=0):
 a=np.asarray(logits,dtype=np.float64)
 if a.ndim!=2 or a.shape[1]<1 or not np.all(np.isfinite(a)):raise ValueError('finite T by C logits required')
 T,C=a.shape
 if not isinstance(blank,(int,np.integer)) or not 0<=blank<C:raise ValueError('invalid blank')
 target=list(target)
 if any(not isinstance(k,(int,np.integer)) or not 0<=k<C or k==blank for k in target):raise ValueError('invalid target label')
 minimum=len(target)+sum(x==y for x,y in zip(target,target[1:]))
 if T<minimum:raise ValueError('infeasible target/time length')
 if T==0:return 0.,np.zeros_like(a)
 maximum=a.max(axis=1,keepdims=True);logp=a-maximum-np.log(np.exp(a-maximum).sum(axis=1,keepdims=True));p=np.exp(logp)
 expanded=np.full(2*len(target)+1,blank,dtype=np.int64);expanded[1::2]=target;S=len(expanded);emission=logp[:,expanded]
 skip=np.zeros(S,dtype=bool)
 if S>2:skip[2:]=(expanded[2:]!=blank)&(expanded[2:]!=expanded[:-2])
 alpha=np.full((T,S),-np.inf);alpha[0,0]=emission[0,0]
 if S>1:alpha[0,1]=emission[0,1]
 for t in range(1,T):
  previous=alpha[t-1];one=np.concatenate(([-np.inf],previous[:-1]));two=np.full(S,-np.inf)
  if S>2:two[2:]=previous[:-2]
  two[~skip]=-np.inf;alpha[t]=emission[t]+np.logaddexp(np.logaddexp(previous,one),two)
 total=alpha[-1,-1] if S==1 else np.logaddexp(alpha[-1,-1],alpha[-1,-2]);assert np.isfinite(total)
 beta=np.full((T,S),-np.inf);beta[-1,-1]=0
 if S>1:beta[-1,-2]=0
 for t in range(T-2,-1,-1):
  following=beta[t+1]+emission[t+1];one=np.concatenate((following[1:],[-np.inf]));two=np.full(S,-np.inf)
  if S>2:two[:-2]=np.where(skip[2:],following[2:],-np.inf)
  beta[t]=np.logaddexp(np.logaddexp(following,one),two)
 posterior=np.zeros((T,C));states=np.exp(alpha+beta-total)
 for s,k in enumerate(expanded):posterior[:,k]+=states[:,s]
 assert np.allclose(posterior.sum(axis=1),1,atol=2e-8,rtol=2e-8)
 return float(-total),p-posterior
