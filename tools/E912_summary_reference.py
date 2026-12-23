"""B finite inventory: enumerate filled children and each removed bit."""
def summarize(raw,w,h):
 size=2**(w*h)
 if type(raw)!=bytes or len(raw)!=size*4:raise ValueError('extent')
 # At most one length>=3 maximal run on each4-wide row (qualification3-wide).
 if any(x<0 or x>max(0,h-2)for x in raw):raise ValueError('range')
 result=[]
 for col,(depth,conn)in enumerate([(2,4),(2,8),(3,4),(3,8)]):
  values=list(raw[col::4]);distribution=[]
  for score in sorted(set(values)):
   masks=[m for m,v in enumerate(values)if v==score]
   distribution.append(dict(score=score,count=len(masks),first_mask=masks[0]))
  inc=dec=eq=0;smallest=None
  for child in range(size):
   for position in range(w*h):
    if not(child>>position)&1:continue
    parent=child^(1<<position);before=values[parent];after=values[child]
    if after>before:inc+=1
    elif after<before:
     dec+=1
     if smallest is None or(parent,position)<(smallest['A'],smallest['bit']):smallest=dict(A=parent,bit=position,B=child,A_score=before,B_score=after)
    else:eq+=1
  high=max(values);low=min(values);shortcut=values[0]==0 and values[-1]==0 and high>0
  result.append(dict(condition=[depth,conn],edge_counts=dict(increase=inc,decrease=dec,equal=eq),first_decrease=smallest,
   completion_support=distribution,minimum=low,maximum=high,first_maximum_mask=values.index(high),
   empty_score=values[0],full_score=values[-1],endpoint_shortcut_fails=shortcut))
 return dict(width=w,height=h,masks=size,conditions=result,
  primary_prediction_pass=all(x['first_decrease']is not None and x['endpoint_shortcut_fails']for x in result))
