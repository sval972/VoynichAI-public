import time

class Censored(Exception):pass

class Budget:
 def __init__(self,caps,seconds=None):
  self.caps=caps;self.counts={};self.deadline=time.monotonic()+(max(0,caps['actor_seconds']-10)if seconds is None else seconds)
 def time(self):
  if time.monotonic()>=self.deadline:raise Censored('TIME')
 def tick(self,name,n=1):
  self.time();value=self.counts.get(name,0)+n
  if value>self.caps[name]:raise Censored(name)
  self.counts[name]=value
 def bound(self,name,value):
  self.time()
  if value>self.caps[name]:raise Censored(name)

def defaults():return dict(macro_candidate_cap=5000000,macro_edge_cap=1000000,NFA_state_cap=200000,NFA_arc_cap=2000000,product_state_cap=65536,subset_move_cap=1114112,ledger_cap=96*2**20,actor_seconds=300)
