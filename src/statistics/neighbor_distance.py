"""Matched target q-event predictors at one and two words back."""
from collections import Counter,defaultdict
from src.statistics.matched_prediction import BoundaryPredictor
MODELS=['CTX','A','R','AR']
def lag_examples(unitwindows,y_unit='y'):
 out=[]
 for wi,w in enumerate(unitwindows):
  if len(w)!=4 or any(not t for t in w):raise ValueError('Four nonempty unit sequences required')
  for j in [2,3]:out.append(dict(window_index=wi,position=j-1,x=w[j-1][-1],y=w[j][0],c=(min(3,len(w[j-1])),min(3,len(w[j])),j-1),a=w[j-1][-1]==y_unit,r=w[j-2][-1]==y_unit))
 return out

def flag(row,name):
 if name=='A':return (row['a'],)
 if name=='R':return (row['r'],)
 if name=='AR':return (row['a'],row['r'])
 raise ValueError('Unknown model')

class NeighborPredictor:
 def __init__(self,training,q_unit='q'):
  self.base=BoundaryPredictor(training);self.q_unit=q_unit;self.qid=self.base.ids.get(q_unit);self.cells={m:defaultdict(Counter) for m in MODELS[1:]}
  for e in training:
   for m in self.cells:self.cells[m][tuple(e['c']),flag(e,m)][self.base.ids[e['y']]]+=1
 def probabilities(self,target,row):
  p0=self.base.probabilities(target,row['c'],row['x'])['CTX'];out={'CTX':p0}
  if self.qid is None:return {m:p0 for m in MODELS}
  p=self.base.probabilities(self.qid,row['c'],row['x'])['CTX']
  for m in self.cells:
   v=self.cells[m].get((tuple(row['c']),flag(row,m)),{});z=(v.get(self.qid,0)+20*p)/(sum(v.values())+20);out[m]=z if target==self.qid else (1-z)*p0/(1-p)
  return out
 def snapshot(self):return dict(q_unit=self.q_unit,q_target_id=self.qid,base=self.base.snapshot(),cells={m:[dict(c=list(c),flags=list(f),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for (c,f),v in sorted(cc.items())] for m,cc in self.cells.items()})
