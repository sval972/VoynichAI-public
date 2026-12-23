"""E1125 frozen causal rows and finite-state >=3word selection probability."""
from math import log2,fsum
from fractions import Fraction as F
import numpy as np
from src.statistics.productive_q_words import StoppedUnits,START,EOS

class FrozenRows:
    def __init__(self,snapshot):
        lm=StoppedUnits.__new__(StoppedUnits);self.lm=lm;lm.alphabet=tuple(snapshot['alphabet']);lm.options=(*lm.alphabet,EOS)
        lm.forbidden=snapshot['forbidden_first'];lm.total=snapshot['total'];lm.cache={};lm.initialcache={};lm.cdfcache={};lm.pcache={}
        lm.c0={r['role']:r['counts'].copy() for r in snapshot['c0']};lm.c1={(r['role'],r['previous']):r['counts'].copy() for r in snapshot['c1']}
        lm.c2={(r['role'],tuple(r['context'])):r['counts'].copy() for r in snapshot['c2']}
        if lm.forbidden!=' ' or ' ' not in lm.alphabet:raise ValueError('Frozen CONT separator support required')
        self.glyphs=tuple(u for u in lm.alphabet if u!=' ');us,ps=lm.initial('LINE');self.first=dict(zip(us,ps));self.cache={}
    def row(self,context):
        context=tuple(context)
        if context not in self.cache:
            raw=dict(zip(self.lm.options,self.lm.row('LINE',context)));allowed=self.glyphs if context[-1]==' ' else self.lm.options;z=sum(raw[u] for u in allowed)
            self.cache[context]={u:raw[u]/z for u in allowed}
        return self.cache[context]

def selection(snapshot):
    law=FrozenRows(snapshot);gs=law.glyphs;states=[(a,b) for a in (START,' ',*gs) for b in gs];index={s:i for i,s in enumerate(states)};n=len(states)
    q=np.zeros((n,n));r=np.zeros((n,len(gs)));space=np.empty(n)
    for i,state in enumerate(states):
        row=law.row(state);space[i]=float(row[' ']);after=law.row((state[-1],' '))
        for j,u in enumerate(gs):q[i,index[state[-1],u]]=float(row[u]);r[i,j]=float(row[' ']*after[u])
    solved=np.linalg.solve(np.eye(n)-q,np.column_stack((space,r)));h1=solved[:,0];h2=solved[:,1:]@h1[[index[' ',u] for u in gs]]
    residual=max(float(np.max(np.abs(h1-space-q@h1))),float(np.max(np.abs(h2-r@h1[[index[' ',u] for u in gs]]-q@h2))))
    if residual>1e-11 or np.min(h2)<-1e-11 or np.max(h1)>1+1e-11 or np.max(h2-h1)>1e-11:raise ArithmeticError('Transient probability equations failed')
    p=fsum(float(law.first[u])*h2[index[START,u]] for u in gs)
    if not 0<p<1:raise ArithmeticError('Nontrivial common eligibility event required')
    return dict(probability=p,log2_probability=log2(p),states=states,h1=h1.tolist(),h2=h2.tolist(),max_equation_residual=residual,states_count=n,new_fit=False)

def reset_selection(rho):
    rho=F(rho)
    if not 0<rho<1:raise ValueError('Proper frozen geometric count law required')
    p=(1-rho)**2
    return dict(probability_exact=str(p),probability=float(p),log2_probability=log2(p.numerator)-log2(p.denominator),new_fit=False)

def adjusted_score(old_full_bits,reset,continuous,actual_words):
    if actual_words<3:raise ValueError('Original >=3word support violation; no exclusion/repair')
    losses={m:old_full_bits[m]+v['log2_probability'] for m,v in (('RESET',reset),('CONTINUOUS',continuous))}
    full=old_full_bits['RESET']-old_full_bits['CONTINUOUS'];correction=reset['log2_probability']-continuous['log2_probability'];conditional=losses['RESET']-losses['CONTINUOUS']
    if abs(conditional-full-correction)>1e-9:raise ArithmeticError('Eligibility score accounting failed')
    return dict(old_full_losses_bits=old_full_bits,conditional_losses_bits=losses,gains_bits=dict(full=full,selection=correction,conditional=conditional),accounting_residual=conditional-full-correction)
