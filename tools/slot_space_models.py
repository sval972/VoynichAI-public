"""Single-string decisions. Only callers outside these functions know the intervention."""
from collections import Counter
from hashlib import sha256
from math import exp, fsum, log
import re

SLOTS=('qsd','oy','lr','kptf','SC','KPTF','eEB','sd','oa','iJU','dlrmn','y')
MULTI=dict(ckh='K',cfh='F',cth='T',cph='P',ch='C',sh='S',eee='B',ee='E',iii='U',ii='J')
TOKEN=re.compile('|'.join(MULTI)+'|.')

def convert(eva):
    units=[]
    offsets=[0]
    for m in TOKEN.finditer(eva):
        s=m[0]
        units.append(MULTI.get(s,s) if s not in set('chgvxujbz') else '?')
        offsets.append(m.end())
    return ''.join(units),offsets

def prefix(s):
    i=0
    for choices in SLOTS:
        if i<len(s) and s[i] in choices:i+=1
    return i

def slot_reader(eva):
    s,offsets=convert(eva)
    if not s or any(c not in ''.join(SLOTS) for c in s):return None,[]
    i=prefix(s)
    alternatives=[offsets[j] for j in range(2,len(s)-1) if prefix(s[:j])==j and prefix(s[j:])==len(s)-j]
    if i==len(s):return 0,alternatives
    if 1<i<len(s)-1 and prefix(s[i:])==len(s)-i:return offsets[i],alternatives
    return None,alternatives

class Rivals:
    def __init__(self,lines,audit=False):
        from tools import E1898 as prior, E1876 as edge
        rows=[dict(word=w,locus=l,i=i,role=0) for l,ws in lines.items() for i,w in enumerate(ws)]
        self.law=prior.fusion.Law(rows,audit)
        self.prob=prior.inverse.spelling_mass(self.law,audit)
        self.masses=prior.masses
        self.stock={r['word'] for r in rows}
        self.widths=Counter(map(len,(r['word'] for r in rows)))
        self.edge=edge.cell_ratios(edge.joins.paired_counts(rows,self.law.shared.convert),self.law.shared.size,audit)

    def predict(self,s):
        n=len(s)
        js=[j for j in range(1,n) if j in self.widths and n-j in self.widths]
        if not js:return {m:(0.,None) for m in ('SPELL','EDGE','LENGTH')}
        encoded=self.law.shared.convert(s)
        whole,(_,spell,_)=self.masses(s,self.law,self.prob)
        length={j:self.widths[j]*self.widths[n-j] for j in js}
        normal=fsum(length.values())
        laws=dict(SPELL={j:spell[j]/whole for j in js},LENGTH={j:v/normal for j,v in length.items()},
            EDGE={j:exp(self.edge[encoded[j-1],encoded[j]][1])*v/normal for j,v in length.items()})
        # Length is identical across arms. Conditional split odds from width alone
        # use empirical convolution relative to the single-word width probability.
        widths_mass=normal/(sum(self.widths.values())*(self.widths[n] or 0.5))
        out={}
        for name,scores in laws.items():
            best=max(scores.values())
            winners=[j for j,v in scores.items() if abs(v-best)<=best*1e-12]
            strength=fsum(scores.values())*(widths_mass if name!='SPELL' else 1.)
            out[name]=(float(format(strength,'.11g')),winners[0] if len(winners)==1 else None)
        return out
