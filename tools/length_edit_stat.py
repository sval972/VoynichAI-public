"""Exact local edit partition. Words are strings of already encoded indivisible units."""
from fractions import Fraction
from itertools import combinations
import numpy as np

CLASSES=("repeat","one_edit","block_edit","remainder")
COLS=("observed_count","observed_gap_sum","reference_count","reference_gap_sum","composition","within")

def kind(x,y):
    if x==y:return 0
    if len(x)==len(y):
        return 1 if sum(a!=b for a,b in zip(x,y))==1 else 3
    small,large=sorted((x,y),key=len)
    i=0
    while i<len(small) and small[i]==large[i]:i+=1
    if small[i:]==large[i+len(large)-len(small):]:
        return 1 if len(large)-len(small)==1 else 2
    return 3

def halves(line):
    middle=line[2:-1];i=len(middle)//2
    return middle[:i],middle[i:]

def stratum(parts,exact):
    words=sum(parts,[])
    edges=[(a,b) for part in parts for a,b in zip(part,part[1:])]
    table=[[0]*6 for _ in CLASSES]
    if not edges:return table,0
    rate=(Fraction if exact else lambda a,b:a/b)(len(edges)*2,len(words)*(len(words)-1))
    gaps=set()
    for a,b in combinations(words,2):
        c=kind(a,b);gap=abs(len(a)-len(b))
        table[c][2]+=1;table[c][3]+=gap
        if c==3:gaps.add(gap)
    for a,b in edges:
        row=table[kind(a,b)];row[0]+=1;row[1]+=abs(len(a)-len(b))
    for row in table:
        n,s,q,t=row[:4]
        if not q:
            assert not n
            continue
        mean=Fraction(t,q) if exact else t/q
        row[2],row[3]=q*rate,t*rate
        row[4]=(row[2]-n)*mean
        row[5]=n*mean-s
    if exact:assert sum(r[4]+r[5] for r in table)==sum(r[3]-r[1] for r in table)
    return table,table[3][0] if len(gaps)>1 else 0

def add(a,b):
    for i,row in enumerate(b):
        for j,num in enumerate(row):a[i][j]+=num

def summarize(sheet_rows,support):
    sheets=sorted(sheet_rows)
    values=np.array([float(sheet_rows[s][3][5])/sum(row[0] for row in sheet_rows[s]) for s in sheets])
    draws=np.random.default_rng(2392000).integers(0,len(sheets),(2000,len(sheets)))
    low,high=np.quantile(values[draws].mean(axis=1),[.025,.975])
    loo={s:float((values.sum()-v)/(len(values)-1)) for s,v in zip(sheets,values)}
    adequate=sum(support.values())>=120 and sum(n>0 for n in support.values())>=15
    return dict(mean=float(values.mean()),low=float(low),high=float(high),leave_one_out=loo,
                support_edges=sum(support.values()),support_sheets=sum(n>0 for n in support.values()),
                adequate=adequate,admit=bool(adequate and values.mean()>=.05 and low>0 and min(loo.values())>0))
