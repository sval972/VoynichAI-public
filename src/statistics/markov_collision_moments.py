"""E052 exact finite-length moments evaluated in float64, including EOS."""
import math
import numpy as np

def tables(q):
 a=list(q.alphabet);n=len(a);first=np.asarray(q.distribution('^^'),dtype=float);one=np.asarray([q.distribution('^'+c) for c in a],dtype=float);two=np.asarray([[q.distribution(b+c) for c in a] for b in a],dtype=float)
 if first.shape!=(n+1,) or one.shape!=(n,n+1) or two.shape!=(n,n,n+1):raise ValueError('Invalid table shape')
 for t in [first,one,two]:
  if not np.all(np.isfinite(t)) or np.any(t<0) or np.max(np.abs(t.sum(axis=-1)-1))>1e-12:raise ValueError('Invalid probability rows')
 if first[-1]!=0 or np.min(one[:,-1])<=0 or np.min(two[:,:,-1])<=0:raise ValueError('Invalid EOS rows')
 return a,first,one,two

def length_moments(q,max_length):
 if not isinstance(max_length,int) or max_length<1:raise ValueError('Positive integer length required')
 a,first,one,two=tables(q);n=len(a);p=two[:,:,:-1];eos=two[:,:,-1];results=[];cumulative=0.
 def save(length,w,z,moment,stop):
  nonlocal cumulative
  cumulative+=z;survival=float(w)-z
  if z<=0 or not all(math.isfinite(x) for x in [w,z,moment,stop]):raise ArithmeticError('Invalid finite length mass')
  expected=moment/z
  if expected< -1e-10 or expected>length*(length-1)/2+1e-10 or abs(cumulative+survival-1)>1e-10:raise ArithmeticError('Moment/mass check failed')
  results.append(dict(length=length,prefix_mass=float(w),length_mass=z,collision_mass=moment,expected_pairs=expected,cumulative_length_mass=cumulative,continuation_mass=survival,mass_total=cumulative+survival))
 w1=first[:-1];save(1,float(w1.sum()),float(w1@one[:,-1]),0.,0.)
 if max_length>=2:
  w=w1[:,None]*one[:,:-1];eye=np.eye(n);f=w[:,:,None]*(eye[:,None,:]+eye[None,:,:]);g=w*eye
  for length in range(2,max_length+1):
   save(length,float(w.sum()),float(np.sum(w*eos)),float(np.sum(g*eos)),0.)
   if length<max_length:
    wn=np.einsum('ab,abc->bc',w,p);gn=np.einsum('ab,abc->bc',g,p)+np.einsum('abc,abc->bc',f,p);fn=np.einsum('abd,abc->bcd',f,p,optimize=True);fn[:,np.arange(n),np.arange(n)]+=wn;w,f,g=wn,fn,gn
 return dict(alphabet=a,first=first.tolist(),one=one.tolist(),two=two.tolist(),moments=results)

def summarize(rows):
 fs=[]
 for group in sorted({r['folio_group'] for r in rows}):
  rr=[r for r in rows if r['folio_group']==group];n=len(rr);obs=sum(r['observed_pairs'] for r in rr);expected=math.fsum(r['expected_pairs'] for r in rr);fs.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=n,observed_pairs=obs,expected_pairs=expected,observed_per_token=obs/n,expected_per_token=expected/n,residual=(obs-expected)/n))
 def avg(key):return math.fsum(f[key] for f in fs)/len(fs)
 vals=[f['residual'] for f in fs];loo=[math.fsum(vals[:i]+vals[i+1:])/(len(vals)-1) for i in range(len(vals))];folds={str(k):math.fsum(f['residual'] for f in fs if f['fold']==k)/sum(f['fold']==k for f in fs) for k in sorted({f['fold'] for f in fs})};n=len(rows)
 return dict(tokens=n,physical_groups=len(fs),primary=dict(observed_per_token=avg('observed_per_token'),expected_per_token=avg('expected_per_token'),residual=avg('residual')),pooled=dict(observed_per_token=sum(r['observed_pairs'] for r in rows)/n,expected_per_token=math.fsum(r['expected_pairs'] for r in rows)/n,residual=math.fsum(r['observed_pairs']-r['expected_pairs'] for r in rows)/n),positive_folios=sum(x>0 for x in vals),negative_folios=sum(x<0 for x in vals),zero_folios=sum(x==0 for x in vals),fold_residuals=folds,leave_one_out_min=min(loo),leave_one_out_max=max(loo),folios=fs)
