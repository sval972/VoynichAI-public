"""Unexecuted independent forward length reference; no reverse/source imports."""
from collections import Counter,defaultdict
import numpy as np

def forward_lengths(word_counts,bound):
 alphabet=tuple(sorted(set(''.join(word_counts))));A=len(alphabet);cols={c:i for i,c in enumerate(alphabet)};counts=defaultdict(Counter)
 for w,n in word_counts.items():
  seq=(None,None,*w,None)
  for j in range(2,len(seq)):counts[seq[j-2:j]][seq[j]]+=n
 def row(ctx):
  ct=counts.get(ctx,{});den=10*sum(ct.values())+A+1;out=np.array([(10*ct.get(c,0)+1)/den for c in (*alphabet,None)],dtype=np.float64)
  assert np.all(out>0) and abs(float(out.sum())-1)<=1e-12
  return out
 initial=row((None,None));after_first=np.stack([row((None,c)) for c in alphabet]);interior=np.stack([row((a,b)) for a in alphabet for b in alphabet]).reshape(A,A,A+1);probabilities={0:float(initial[-1])};survival={};mass=initial[:-1].copy()
 for k in range(1,bound+1):
  stop=float(np.sum(mass*after_first[:,-1])) if k==1 else float(np.sum(mass*interior[:,:,-1]));probabilities[k]=stop;survival[k]=float(mass.sum());assert stop>0 and 0<=stop<=survival[k]+1e-12
  if k==bound:break
  nextmass=mass[:,None]*after_first[:,:-1] if k==1 else np.einsum('ij,ijk->jk',mass,interior[:,:,:-1],optimize=False)
  assert abs(float(nextmass.sum())-(survival[k]-stop))<=1e-12;mass=nextmass
 return dict(alphabet=alphabet,length_probabilities=probabilities,surviving_prefix_mass=survival,one_character_word_probabilities={c:float(initial[i]*after_first[i,-1]) for i,c in enumerate(alphabet)},required_contexts=1+A+A*A,all_complete_rows_validated=True,arithmetic='NUMPY_BINARY64_FORWARD_APPROXIMATE_NOT_EXACT')

def one_marker_reference(word_counts,units,bound,background,observation):
 assert isinstance(observation,str) and (not observation or len(observation)==1 and observation in units)
 src=forward_lengths(word_counts,bound);M=len(units)
 if not observation:return dict(evidence=src['length_probabilities'][0],length_posterior={0:1.},chosen_rules=(),chosen_background=(0.,)*(M*bound),chosen_literals=0.,context_counts={},source_forward=src)
 ui=units.index(observation);bg={k:src['length_probabilities'][k]*float(background/(1+M*k*background)) for k in range(1,bound+1)};literal=src['one_character_word_probabilities'].get(observation,0.)*float(1/(1+M*background));total=sum(bg.values())+literal;assert total>0;mom=[0.]*(M*bound);lengths={};contexts={}
 for k,term in bg.items():
  mom[ui*bound+k-1]=term/total;lengths[k]=(term+(literal if k==1 else 0.))/total;contexts[k,()]=lengths[k]
 return dict(evidence=total,length_posterior=lengths,chosen_rules=(),chosen_background=tuple(mom),chosen_literals=literal/total,context_counts=contexts,source_forward=src,literal_collision_included=bool(literal),background_mass_by_length=bg,literal_mass=literal)
