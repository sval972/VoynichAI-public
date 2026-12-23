"""Phase-count certificates and jointly scored finite word-dictionary schedules."""
from collections import Counter,defaultdict
from itertools import combinations
from math import comb
import numpy as np
from src.statistics import phrase_code_exceptions as prior

KEYS=(1,2,4,8,16)


def material(layout,rows=None,stream=None,start=0):
    lines=[]
    offset=start
    for (g,p,k),n in layout:
        if stream is None:
            words=rows[g,p,k]
            joins=[True]*(n-1)
        else:
            tokens=stream[offset+1:offset+1+n]
            assert len(tokens)==n
            words=[t.word for t in tokens]
            joins=[a.sentence==b.sentence and a.index+1==b.index for a,b in zip(tokens,tokens[1:])]
        lines.append((g,offset+1,words,joins))
        offset+=n+1
    return lines


def windows(lines):
    groups={g:i for i,g in enumerate(sorted({r[0] for r in lines}))}
    types=[{}, {}, {}]
    tables=[[],[],[]]
    phrases=defaultdict(lambda:defaultdict(list))
    for i,(g,start,words,joins) in enumerate(lines):
        for j in range(len(words)):
            for width in (1,2,3):
                if j+width>len(words) or not all(joins[j:j+width-1]):
                    break
                w=tuple(words[j:j+width])
                t=types[width-1].setdefault(w,len(types[width-1]))
                tables[width-1].append((groups[g],t,i,j))
                if width==3:
                    phrases[w][g].append((i,j))
    return [np.array(t,dtype=np.int64).reshape((-1,4)) for t in tables],types,phrases


def balanced(n,k):
    q,r=divmod(n,k)
    return (k-r)*comb(q,2)+r*comb(q+1,2)


def phrase_floor(phrases,k):
    result=0
    for w,records in phrases.items():
        if len(records)<2 or len(set(w))<3:
            continue
        sizes=[len(items) for items in records.values()]
        total=balanced(sum(sizes),k)-sum(comb(n,2) for n in sizes)
        layers=sum(balanced(sum(n>=level for n in sizes),k) for level in range(1,max(sizes)+1))
        result+=max(total,layers)
    return result


def distinct(w,k):
    return len({(j%k,x) for j,x in enumerate(w)})==len(w)


def phase_edges(phrases,k):
    edges=[]
    for w,records in phrases.items():
        if not distinct(w,k):
            continue
        for g,h in combinations(sorted(records),2):
            for i,a in records[g]:
                for j,b in records[h]:
                    edges.append((i,j,(b-a)%k))
    return edges


def choose(n,k,edges):
    neighbors=defaultdict(list)
    for i,j,d in edges:
        neighbors[i].append((j,d))
        neighbors[j].append((i,-d))
    order=sorted(range(n),key=lambda i:(-len(neighbors[i]),i))
    colors=[None]*n
    def costs(i):
        out=[0]*k
        for j,d in neighbors[i]:
            if colors[j] is not None:
                out[(colors[j]+d)%k]+=1
        return out
    for i in order:
        loss=costs(i)
        colors[i]=loss.index(min(loss))
    for _ in range(5):
        moved=False
        for i in order:
            loss=costs(i)
            if min(loss)<loss[colors[i]]:
                colors[i]=loss.index(min(loss))
                moved=True
        if not moved: break
    return colors


def paircount(keys):
    _,n=np.unique(keys,return_counts=True)
    return int(np.sum(n*(n-1)//2))


def measure(tables,types,phases,k):
    phase=np.array(phases)
    stats=[]
    for width,(rows,vocab) in enumerate(zip(tables,types),1):
        g,t,line,j=rows.T
        opp=comb(len(rows),2)-paircount(g)
        if width==3:
            good=np.array([distinct(w,k) for w in vocab],dtype=bool)[t]
            g,t,line,j=g[good],t[good],line[good],j[good]
        labels=k*t+(phase[line]+j)%k
        stat=paircount(labels)-paircount(labels+(k*len(vocab)+1)*g)
        stats.append([stat,opp])
    return stats


def direct(lines,phases,k):
    group_counts=defaultdict(lambda:[Counter(),Counter(),Counter()])
    sizes=defaultdict(lambda:[0,0,0])
    for (g,offset,words,joins),phase in zip(lines,phases,strict=True):
        rendered=[((phase+j)%k,w) for j,w in enumerate(words)]
        for j in range(len(words)):
            for h in range(1,4):
                if j+h>len(words) or False in joins[j:j+h-1]:
                    break
                sizes[g][h-1]+=1
                key=tuple(rendered[j:j+h])
                if h<3 or len(set(key))==3:
                    group_counts[g][h-1][key]+=1
    scores=[]
    for h in range(3):
        seen=Counter()
        total=0
        length=0
        opp=0
        for g,cs in group_counts.items():
            total+=sum(n*seen[w] for w,n in cs[h].items())
            seen.update(cs[h])
            opp+=length*sizes[g][h]
            length+=sizes[g][h]
        scores.append([total,opp])
    return scores


def compatible(stats,target):
    margins=[]
    for (actual,op),(wanted,tar_op) in zip(stats[:2],target[:2]):
        a,b=actual*tar_op,wanted*op
        margins.append(bool(op and tar_op and 5*a>=4*b and 4*a<=5*b))
    return [*margins,stats[2][0]<=target[2][0]]


def sample(lines,target,audit):
    tables,types,phrases=windows(lines)
    original=sum(sum(len(a)*len(b) for a,b in combinations(records.values(),2)) for records in phrases.values())
    if original>prior.EVENT_CAP:
        return dict(status="CENSORED",events=original)
    max_groups=max((len(gs) for w,gs in phrases.items() if len(set(w))==3),default=1)
    floors=[phrase_floor(phrases,k) for k in range(1,max_groups+1)]
    minimum=next(k for k,f in enumerate(floors,1) if f<=target[2][0])
    results={}
    for k in KEYS:
        edges=phase_edges(phrases,k)
        policies=dict(RESET=[0]*len(lines),STREAM=[pos%k for g,pos,ws,joins in lines],FREE=choose(len(lines),k,edges))
        answers={}
        for policy,phases in policies.items():
            stats=measure(tables,types,phases,k)
            assert stats[2][0]==sum((phases[i]-phases[j])%k==d for i,j,d in edges)
            assert stats[2][0]>=phrase_floor(phrases,k)
            if audit:
                assert stats==direct(lines,phases,k)
            answers[policy]=dict(stats=stats,tests=compatible(stats,target))
        results[str(k)]=dict(answers=answers,free_phases=policies["FREE"])
    return dict(status="BOUNDED",minimum_phases=minimum,floors=floors,by_k=results)


def summarize(panels):
    valid=[p for p in panels if p["status"]=="BOUNDED"]
    n=len(panels)
    fixed={}
    phrase={}
    for k in KEYS:
        for name in ("RESET","STREAM","FREE"):
            vals=[p["by_k"][str(k)]["answers"][name]["tests"] for p in valid]
            fixed[f"{k}_{name}"]=sum(all(t) for t in vals)
            phrase[f"{k}_{name}"]=sum(t[2] for t in vals)
    minimum=[p["minimum_phases"] for p in valid]
    schedule=[key for key,v in fixed.items() if not key.endswith("FREE") and v>=.75*n] if n else []
    return dict(samples=n,bounded=len(valid),minimum_phases=minimum,joint=fixed,phrase_pass=phrase,
                status="INSUFFICIENT" if len(valid)<8 else "FIXED_SCHEDULE_COMPATIBLE" if schedule else "NO_TESTED_FIXED_SCHEDULE",
                certified_at_least_four=len(valid)>=8 and sum(k>=4 for k in minimum)>=.75*n,qualified_fixed=schedule)
