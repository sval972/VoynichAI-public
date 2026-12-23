"""Distinct <=32class prefix contract; unchanged recursion/pruned path lower bounds."""
import numpy as np

def prefix_beam_export32(logits,beam_size=32,blank=0):
 a=np.asarray(logits,dtype=float)
 if a.ndim!=2 or not 1<=a.shape[1]<=32 or a.shape[0]>512 or not np.all(np.isfinite(a)):raise ValueError('finite T<=512,C1..32logits required')
 if not isinstance(beam_size,(int,np.integer)) or not 1<=beam_size<=256:raise ValueError('beam1..256required')
 if not isinstance(blank,(int,np.integer)) or not 0<=blank<a.shape[1]:raise ValueError('invalid blank')
 if len(a):
  top=a.max(axis=1,keepdims=True);logp=a-top-np.log(np.exp(a-top).sum(axis=1,keepdims=True))
 else:logp=a.copy()
 frontier={():[0.,-np.inf]};pruned=0
 for row in logp:
  following={}
  def add(prefix,ending,mass):
   if mass==-np.inf:return
   current=following.setdefault(prefix,[-np.inf,-np.inf]);current[ending]=float(np.logaddexp(current[ending],mass))
  for prefix,(pb,pn) in frontier.items():
   total=float(np.logaddexp(pb,pn));add(prefix,0,total+row[blank])
   for label in range(a.shape[1]):
    if label==blank:continue
    if prefix and prefix[-1]==label:
     add(prefix,1,pn+row[label]);add(prefix+(label,),1,pb+row[label])
    else:add(prefix+(label,),1,total+row[label])
  ranked=sorted(following,key=lambda prefix:(-float(np.logaddexp(*following[prefix])),prefix))
  if len(ranked)>beam_size:pruned+=1
  frontier={prefix:following[prefix] for prefix in ranked[:beam_size]}
 ranked=sorted(frontier,key=lambda prefix:(-float(np.logaddexp(*frontier[prefix])),prefix));hypotheses=[dict(labels=list(prefix),stored_log_probability=float(np.logaddexp(*frontier[prefix]))) for prefix in ranked];total=-np.inf
 for h in hypotheses:total=float(np.logaddexp(total,h['stored_log_probability']))
 return dict(labels=hypotheses[0]['labels'],stored_log_probability=hypotheses[0]['stored_log_probability'],hypotheses=hypotheses,retained_log_mass=total,pruned_frames=pruned,probabilities_are_pruned_lower_bounds=pruned>0,beam_size=int(beam_size))
