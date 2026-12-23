"""Additional numerical qualification around the unused-mass branch boundary."""
from fractions import Fraction as F
from itertools import product
from math import log
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1530_math as core
from tools.E1530_cost import base
records=[]
for power in range(2,17):
    eps=F(1,10**power);B=[1-2*eps,eps,eps];words=['a','b','c'];K=[[F() for _ in words] for _ in words]
    for i in range(3):
        for j in range(3):
            if i!=j:K[i][j]=F(1,2)*min(1,B[j]/B[i])
        K[i][i]=1-sum(K[i])
    class Finite:
        alphabet=tuple(words)
        def word_log(self,w):return log(float(B[words.index(w)]))
        def stay(self,w):return float(K[words.index(w)][words.index(w)])
        def change(self,w,j,c):return self.word_log(c)-self.word_log(w)
    parents=[core.Depletion(Finite(),a) for a in (False,True)];maxerror=0.
    for ids in [(0,1,2,0)*4,(0,)*16,(0,1)*8,(1,0,2,1)*4]:
        exact=[]
        for n in range(1,len(ids)+1):
            total=F()
            for u in range(3):
                value=B[u];seen=set()
                for w in ids[:n]:
                    den=sum(K[u][v] for v in range(3) if v not in seen);q=B[w] if not den else B[w]/2+(K[u][w]/(2*den) if w not in seen else 0);value*=q;seen.add(w)
                total+=value
            exact.append(log(float(total)))
        ws=[words[i] for i in ids]
        for p in parents:maxerror=max(maxerror,max(abs(a-b) for a,b in zip(p.prefixes(ws)[1:],exact,strict=True)))
    records.append(dict(epsilon_power=power,maximum_log_error=maxerror,direct_remaining_calls=[p.direct_remaining_calls for p in parents]))
result=dict(source_reads=0,status='PASS' if max(r['maximum_log_error'] for r in records)<=1e-8 else 'FAIL',records=records,threshold=1e-8);base.write('results/E1530/near_mass_qualification.json',result);print(json.dumps(result))
