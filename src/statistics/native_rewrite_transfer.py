"""Learn a spelling replacement in one reading from sign changes in another."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from src.statistics.triple_rank_substitutions import VIEWS

IDENTITY=("IDENTITY","","",False,False)
MODELS=("SIGN","BLIND","COPY","MEMORY")


def relation(a,b):
    if len(a)!=len(b):
        return None
    changes=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    if len(changes)!=1:
        return None
    i=changes[0]
    return a[i],b[i],(i==0,i==len(a)-1)


def recipe(a,b,audit=False):
    if a==b:
        return IDENTITY
    width=min(len(a),len(b))
    if audit:
        left,right=max(((i,j) for i in range(width+1) for j in range(width-i+1)
                        if a[:i]==b[:i] and a[len(a)-j:]==b[len(b)-j:]),key=lambda z:(sum(z),z[0]))
    else:
        left=0
        while left<width and a[left]==b[left]:
            left+=1
        right=0
        while right<width-left and a[-1-right]==b[-1-right]:
            right+=1
    return ("REPLACE",a[left:len(a)-right],b[left:len(b)-right],left==0,right==0)


def apply(word,op):
    kind,old,new,first,last=op
    if kind=="IDENTITY":
        return {word}
    result=set()
    for i in range(len(word)-len(old)+1):
        stop=i+len(old)
        if (i==0)==first and (stop==len(word))==last and word[i:stop]==old:
            answer=word[:i]+new+word[stop:]
            if answer:
                result.add(answer)
    return result


def donors(forms,audit):
    groups=defaultdict(list)
    if audit:
        for w in sorted(forms):
            groups[len(w)].append(w)
        for members in groups.values():
            for a,b in combinations(members,2):
                if relation(a,b) is not None:
                    yield a,b
    else:
        for w in sorted(forms):
            for i in range(len(w)):
                groups[i,w[:i],w[i+1:]].append(w)
        for members in groups.values():
            yield from combinations(members,2)


def majority(counts):
    winner,n=counts.most_common(1)[0]
    return winner if n*2>counts.total() else None


def fit(positions,view,audit):
    aligned=defaultdict(Counter)
    for triple in positions:
        aligned[triple[2]][triple[view]]+=1
    memory={w:majority(c) for w,c in aligned.items()}
    resolved={w:y for w,y in memory.items() if y is not None}
    sign=defaultdict(Counter)
    blind=defaultdict(Counter)
    pairs=0
    for a,b in donors(resolved,audit):
        for x,y in ((a,b),(b,a)):
            key=relation(x,y)
            op=recipe(resolved[x],resolved[y],audit)
            assert resolved[y] in apply(resolved[x],op)
            sign[key][op]+=1
            blind[key[2]][op]+=1
            pairs+=1
    return memory,sign,blind,pairs


def vote(anchor,recipes):
    tally=Counter()
    for op,n in recipes.items():
        options=apply(anchor,op)
        if not options:
            continue
        weight=Fraction(n,len(options))
        for word in options:
            tally[word]+=weight
    if not tally:
        return None
    top=max(tally.values())
    winners=[y for y,n in tally.items() if n==top]
    return winners[0] if len(winners)==1 else None


def word_id(word):
    return sha256(word.encode()).hexdigest() if word is not None else None


def evaluate(group,pages,view,audit=False):
    outside=(t for (g,p),lines in pages.items() if g!=group for line in lines for t in line)
    memory,sign,blind,donor_count=fit(outside,view,audit)

    @lru_cache(maxsize=None)
    def predict(source,target,anchor):
        # Only the supplied FSG pair and anchor transcription reach this routine.
        key=relation(source,target)
        return (vote(anchor,sign.get(key,{})),vote(anchor,blind.get(key[2],{})),
                anchor,memory.get(target))

    records=[]
    for (g,page),lines in sorted(pages.items()):
        if group!=g:continue
        for ordinal,line in enumerate(lines):
            for i,j in combinations(range(len(line)),2):
                a,b=line[i],line[j]
                if relation(a[2],b[2]) is None:continue
                alone=all(relation(a[k],b[k]) is None for k in (0,1))
                for origin,dest,x,y in ((i,j,a,b),(j,i,b,a)):
                    forecasts=predict(x[2],y[2],x[view])
                    records.append([page,ordinal,origin,dest,alone,y[2] not in memory,
                                    word_id(y[2]),word_id(y[view]),*[word_id(f) for f in forecasts]])
    return dict(training_types=len(memory),resolved_types=sum(y is not None for y in memory.values()),
                donor_count=donor_count,records=records)


def summarize(groups,which):
    by_group={}
    targets=set()
    for g,x in groups.items():
        records=[r for r in x["records"] if (which=="ALL" or r[4]) and (which!="ONLY_UNSEEN" or r[5])]
        targets.update(r[6] for r in records)
        by_group[g]=[len(records),*[sum(r[7]==r[8+i] for r in records) for i in range(4)],
                      *[sum(r[8+i] is None for r in records) for i in range(4)]]
    total=[sum(row[i] for row in by_group.values()) for i in range(9)]
    n=total[0]
    cases=[total]+[[a-b for a,b in zip(total,r)] for r in by_group.values() if r[0]<n]
    if not n:
        return dict(status="INSUFFICIENT_SUPPORT",count=0,groups=0,targets=0)
    def metrics(row):
        n,sign,blind,copy,memory=row[:5]
        return [Fraction(sign,n),Fraction(sign-blind,n),Fraction(sign-copy,n)]
    bounds=[list(map(float,(min(v),max(v)))) for v in zip(*(metrics(r) for r in cases))]
    support=n>=30 and sum(r[0]>0 for r in by_group.values())>=6 and len(targets)>=10
    if not support:status="INSUFFICIENT_SUPPORT"
    elif all(v[0]>t for v,t in zip(bounds,(.5,.1,.1))):status="SIGN_TRANSFER"
    elif bounds[0][1]<.5 or bounds[1][1]<=0 or bounds[2][1]<=0:status="REGISTERED_TRANSFER_CONTRADICTED"
    else:status="OPEN"
    return dict(status=status,count=n,groups=sum(r[0]>0 for r in by_group.values()),targets=len(targets),
                hits=total[1:5],abstentions=total[5:],rates=[h/n for h in total[1:5]],bounds=bounds)
