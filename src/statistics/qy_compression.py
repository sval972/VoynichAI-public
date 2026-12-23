"""Fixed literal q/y restriction of E017's proper initial-unit predictor."""
from collections import Counter,defaultdict
from src.statistics.matched_prediction import BoundaryPredictor

class QYModel:
 def __init__(self,training,y_unit='y',q_unit='q'):
  self.base=BoundaryPredictor(training);self.y_unit=y_unit;self.q_unit=q_unit;self.qid=self.base.ids.get(q_unit);self.counts=defaultdict(Counter)
  for e in training:self.counts[e['x']==y_unit,tuple(e['c'])][self.base.ids[e['y']]]+=1
 def probabilities(self,target,c,x):
  base=self.base.probabilities(target,c,x);cell=self.counts.get((x==self.y_unit,tuple(c)),{});N=sum(cell.values());yend=(cell.get(target,0)+20*base['CTX'])/(N+20)
  if self.qid is None:qy=base['CTX']
  else:
   p=self.base.probabilities(self.qid,c,x)['CTX'];r=(cell.get(self.qid,0)+20*p)/(N+20);qy=r if target==self.qid else (1-r)*base['CTX']/(1-p)
  return dict(CTX=base['CTX'],EDGE=base['EDGE'],YEND=yend,QY=qy)
 def snapshot(self):
  return dict(y_unit=self.y_unit,q_unit=self.q_unit,q_target_id=self.qid,base=self.base.snapshot(),binary_cells=[dict(b=b,c=list(c),n=sum(v.values()),outcomes=[[k,n] for k,n in sorted(v.items())]) for (b,c),v in sorted(self.counts.items())])

def from_snapshot(snapshot):
 rows=[]
 for e in snapshot['edges']:
  for target,count in e['outcomes']:
   if target==0:raise ValueError('Unknown target cannot occur in fitted vocabulary counts')
   rows.extend(dict(x=e['x'],c=e['c'],y=snapshot['vocabulary'][target-1]) for _ in range(count))
 return rows
