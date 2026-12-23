"""Paired comparison on validated records. Standard library only, no IO."""
from collections import defaultdict
from itertools import combinations
from fractions import Fraction as F
from random import Random

def need(v):
    if not v:raise ValueError('invalid comparison')

def measure(M,words,letters,photo):
    # M is the immutable eligibility projection of one entire matching locus.
    # Return only bounding x endpoints independently keyed to admitted offsets.
    result={}
    if not any(v[0]=='usable' for v in M.values()):return result
    offsets=[]
    for j,w in enumerate(sorted(words,key=lambda z:int(z['word'])),1):
        need(int(w['word'])==j)
        ll=sorted(letters[w['word_id']],key=lambda x:int(x['letter']))
        need([x['eva'] for x in ll]==w['reading'].split())
        for i,l in enumerate(ll,1):
            need(int(l['letter'])==i)
            offsets.extend([(j,i,w,l)]*len(l['eva']))
    for pos,(why,cls,pic,trust) in M.items():
        if why!='usable':continue
        need(0<pos<len(offsets))
        j,i,w,l=offsets[pos-1]
        k,h,v,r=offsets[pos]
        need((j,i)!=(k,h) and (j==k)==(cls=='within'))
        need(pic==photo and all(z['image']==pic for z in (w,l,v,r)))
        need((l['trust'],r['trust'])==trust)
        result[pos]=[int(l['x1']),int(r['x0']),int(w['box_x1']),int(v['box_x0'])]
    return result

def metric(row):
    x,y,u,v=row['ends']
    need(all(type(k)==int and k>=0 for k in (x,y,u,v)) and min(x,u)>0)
    return y-x,0 if row['cls']=='within' else v-u

def credit(x,y):return int(x>y)*2+int(x==y)
def avg(S):
    out=[]
    for j in range(2):
        out.append(sum(F(sum(z[j] for z in vals),2*len(vals)) for vals in S.values())/len(S))
    return [*out,out[0]-out[1]]
def numbers(v):return [float(x) for x in v]

def report(records):
    groups=defaultdict(list)
    seen=set()
    meta={}
    for a in records:
        k=a['line'],a['offset']
        need(k not in seen and a['line'].startswith(a['face']+'.') and a['offset']>0)
        seen.add(k)
        need(a['reason']=='usable' and a['pic'] and a['cls'] in ('within','between'))
        need(a['kept'] in (0,1) and len(a['trust'])==2)
        need(meta.setdefault(a['face'],(a['sheet'],a['split']))==(a['sheet'],a['split']))
        groups[a['face'],a['pic'],a['cls']].append((a,metric(a)))
    tables=defaultdict(lambda:defaultdict(list))
    for g in groups.values():
        for (a,x),(b,y) in combinations(g,2):
            if a['kept']==b['kept'] or a['line']==b['line']:continue
            if not a['kept']:a,b,x,y=b,a,y,x
            z=(credit(x[0],y[0]),credit(x[1],y[1]))
            for key in ['all','class/'+a['cls'],'split/'+a['split'],'trust/'+'/'.join([*a['trust'],*b['trust']])]:
                tables[key][a['sheet']].append(z)
    def summary(S):
        return dict(sheets=len(S),pairs=sum(map(len,S.values())),credits=numbers(avg(S)),
            ties=[sum(v[i]==1 for L in S.values() for v in L) for i in (0,1)])
    stats={k:summary(t) for k,t in tables.items()}
    S=tables['all']
    names=sorted(S)
    need(len(names)>=2)
    by={h:avg({h:S[h]}) for h in names}
    drop={h:avg({j:S[j] for j in names if j!=h}) for h in names}
    full=avg(S)
    gates=[full[0]>=F(65,100),full[2]>=F(5,100),min(x[0] for x in drop.values())>F(1,2),
           min(x[2] for x in drop.values())>0]
    rng=Random(24172026)
    draws=[]
    for _ in range(2000):
        picked=[by[names[rng.randrange(len(names))]] for _ in names]
        draws.append([sum(v)/len(names) for v in zip(*picked)])
    ranges=[numbers([sorted(col)[i] for i in (50,1949)]) for col in zip(*draws)]
    return dict(stats=stats,by_sheet={k:summary({k:S[k]}) for k in names},
        omissions={k:numbers(v) for k,v in drop.items()},gates=gates,passed=all(gates),ranges=ranges)
