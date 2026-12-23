"""Local Irish IDT TRAIN calibration, exact ratios, no corpus excerpts exported."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from irish_train_prefix import TRAIN, DIGEST, barrier, norm, V, base as oldstrip
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import prod, comb, log2, log1p, log
from functools import lru_cache
import json
from hashlib import sha256

OUT=TRAIN.parents[3]/'reports'/'irish_discovery'
POOLS='NA'


def inputs(raw,annotate=False):
    sources={p:[] for p in POOLS}
    text={p:{} for p in POOLS}
    tags={p:{} for p in POOLS}
    for i,sentence in enumerate(raw.decode().rstrip('\n').split('\n\n'),906):
        sid,txt,*body=sentence.splitlines()
        assert sid=='# sent_id = '+str(i) and txt.startswith('# text = ') and body
        p='N' if i<=2924 else 'A'
        text[p][i]=norm(txt[9:])
        joined=''
        prev=None
        for j,r in enumerate(body,1):
            fields=r.split('\t')
            assert len(fields)==10 and fields[0]==str(j)
            w,misc=fields[1],fields[9]
            joined+=w
            space='SpaceAfter=No' not in misc.split('|')
            if space and j<len(body):
                joined+=' '
            w=norm(w)
            if barrier(w,misc):
                prev=None
                continue
            if annotate:
                tags[p][i,j]=(w,norm(fields[2]),fields[5])
            if prev is not None:
                sources[p].append((i,j,prev,w))
            prev=w if space else None
        assert joined==txt[9:]
    return sources,text,tags


def get(annotate=False):
    raw=TRAIN.read_bytes()
    assert sha256(raw).hexdigest()==DIGEST
    data,txt,tags=inputs(raw,annotate)
    assert [len(txt[p]) for p in POOLS]==[2019,1986]
    assert sum(map(len,data.values()))==74618
    return data,txt,tags


# Slots hold (sentence,position,literal left,stripped left,right base,mark).
def slots(data,c,filtered=False):
    for i,j,l,r in data:
        if filtered:
            assert c=='h'
            a,b=oldstrip(l),oldstrip(r)
            if b[0] not in V:
                continue
        else:
            a,b=l.removeprefix(c),r.removeprefix(c)
            if not b:
                continue
        assert not b.startswith(c) or filtered or r!=b
        yield i,j,l,a,b,int(r!=b)


def choose(rows,mode):
    if mode=='all':
        return rows
    assert mode=='unique'
    freq=Counter((a,b) for _,_,_,a,b,_ in rows)
    return [r for r in rows if freq[r[3:5]]==1]


def cells(rows):
    out=defaultdict(list)
    for r in rows:
        out[r[4]].append(r)
    return dict(out)


def cat(r,whole):
    return r[3] if whole else r[2][-1]


def fit(bank,whole=False):
    totals=Counter()
    contrib={}
    for b,row in bank.items():
        n=len(row)
        m=sum(t[-1] for t in row)
        if 0<m<n:
            s=Counter()
            for t in row:
                s[cat(t,whole)]+=n*t[-1]-m
            contrib[b]={a:F(z,n) for a,z in s.items() if z}
            totals.update(contrib[b])
    return totals,contrib


def rules(totals,subtract):
    gains={k:x-subtract.get(k,0) for k,x in totals.items() if x>subtract.get(k,0)}
    value=max(gains.values(),default=0)
    best=sorted(k for k,x in gains.items() if x==value)
    return frozenset(gains),frozenset(best if len(best)==1 else ()),best


@lru_cache(None)
def odds(n,m,y,t):
    a=max(0,m+y-n)
    b=min(m,y)
    assert a<=t<=b
    if a==b:
        return F(1)
    return F(comb(n,m)<<t,sum((comb(y,j)*comb(n-y,m-j))<<j for j in range(a,b+1)))


def bit(r):
    if r==1:
        return 0
    return round(log1p(float(r-1))/log(2) if F(1,2)<r<2 else
                 log2(r.numerator)-log2(r.denominator),9)


def digest(r):
    return sha256((hex(r.numerator)+'/'+hex(r.denominator)).encode()).hexdigest()


def stats(row,cue,whole=False):
    n=len(row)
    m=y=t=0
    for x in row:
        h=x[-1]
        m+=h
        if cat(x,whole) in cue:
            y+=1
            t+=h
    return n,m,y,t


def summarize(configs):
    ratios=[odds(*x) for x in configs]
    rr=prod(ratios,start=F(1))
    mx=max([F(1)]+ratios)
    return dict(slots=sum(x[0] for x in configs),marks=sum(x[1] for x in configs),
                bases=len(configs),variable=sum(0<m<n and 0<y<n for n,m,y,t in configs),
                positive=sum(x>1 for x in ratios),negative=sum(x<1 for x in ratios),
                zero=ratios.count(1),gain=bit(rr),largest=bit(mx),reduced=bit(rr/mx),
                reduced_positive=rr>mx,exact=digest(rr)),rr


def held(rows):
    bank=cells(rows)
    totals,cont=fit(bank)
    allset,single,wins=rules(totals,{})
    rules_by_base={b:rules(totals,x) for b,x in cont.items()}
    for j,name in enumerate(('set','single')):
        configs=[]
        ties=blank=0
        for b,row in bank.items():
            r=rules_by_base.get(b,(allset,single,wins))
            ties+=int(len(r[2])>1)
            blank+=int(not r[j])
            configs.append(stats(row,r[j]))
        summary,rr=summarize(configs)
        summary.update(fitted=sorted([allset,single][j]),maxima=wins,
                       tied_maxima=ties,abstentions=blank)
        yield name,(summary,rr,sorted(x for x in configs if odds(*x)>1))


def ranked(results):
    values={c:r[1] for c,r in results.items()}
    order=sorted(values,key=lambda c:(-values[c],c))
    top=[c for c in order if values[c]==values[order[0]]]
    winner=top[0] if len(top)==1 and values[top[0]]>1 else None
    detail={}
    for c in order:
        summary,r,positive=results[c]
        detail[c]=dict(summary,first=1+sum(x>r for x in values.values()),
                       last=sum(x>=r for x in values.values()))
    return dict(n=len(order),positive=sum(x>1 for x in values.values()),zero=sum(x==1 for x in values.values()),
                winner=winner,order=order,details=detail)


def nominate(data):
    initials=sorted({r[0] for _,_,_,r in data if len(r)>=2})
    result={}
    for mode in ('unique','all'):
        arms={'set':{},'single':{}}
        for c in initials:
            rows=choose(list(slots(data,c)),mode)
            for name,r in held(rows):
                arms[name][c]=r
        for name,a in arms.items():
            result[mode+'_'+name]=ranked(a)
        if mode=='unique':
            winner=result['unique_set']['winner']
            result['positive_cells']={c:a[2] for c,a in arms['set'].items() if c in ('h',winner)}
    return result


def exposure(data,txt):
    a,b=[Counter(txt[p].values()) for p in POOLS]
    common=set(a)&set(b)
    meta={'common_types':len(common),'common_pairs':sum(a[k]*b[k] for k in common)}
    for p,z in zip(POOLS,[a,b]):
        meta[p]=dict(sentences=z.total(),distinct=len(z),repeated=sum(x>1 for x in z.values()),
                     duplicate_occurrences=sum(x for x in z.values() if x>1),
                     duplicate_pairs=sum(comb(x,2) for x in z.values()),
                     cross=sum(z[k] for k in common),slots=len(data[p]))
    return meta


def release(name,obj):
    OUT.mkdir(parents=True,exist_ok=True)
    s=(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=1)+'\n').encode()
    path=OUT/(name+'.json')
    if path.exists():
        assert path.read_bytes()==s
    else:
        with path.open('xb') as f:
            f.write(s)
    print(name,sha256(s).hexdigest(),len(s))


def read(name):
    return json.loads((OUT/(name+'.json')).read_bytes())


def score(rows,cue,whole=False):
    return summarize([stats(v,cue,whole) for v in cells(rows).values()])[0]


def influence(rows,cue,whole):
    # Remove one predecessor category, changing only affected base terms.
    loss=defaultdict(lambda:F(1))
    freq=Counter()
    total=F(1)
    for row in cells(rows).values():
        n,m,y,t=stats(row,cue,whole)
        orig=odds(n,m,y,t)
        total*=orig
        parts=defaultdict(list)
        for x in row:
            parts[x[3]].append(x)
        for a,v in parts.items():
            freq[a]+=len(v)
            j,k,h,u=stats(v,cue,whole)
            loss[a]*=orig/odds(n-j,m-k,y-h,t-u)
    if not loss:
        return {}
    maximum=max(freq.values())
    common=[total/loss[a] for a in freq if freq[a]==maximum]
    return dict(max_slots=maximum,ties=len(common),after_top=[bit(min(common)),bit(max(common))],
                worst=bit(total/max(loss.values())),all_positive=total>max(loss.values()))


def transfer(data,txt,records):
    out={}
    for d,r in ('NA','AN'):
        doc=set(txt[d].values())
        allowed={i for i,s in txt[r].items() if s not in doc}
        primary=records[d]['unique_set']['winner']
        nominations={x['winner'] for x in records[d].values() if 'winner' in x}
        for c in sorted((nominations|{'h'})-{None}):
            for filtered in ([False,True] if c=='h' else [False]):
                train=list(slots(data[d],c,filtered))
                test=list(slots(data[r],c,filtered))
                b0={x[4] for x in train}
                l0={x[2] for x in train}
                k0={x[3] for x in train}
                for mode in ('unique','all'):
                    trainkeep=choose(train,mode)
                    traincells=cells(trainkeep)
                    cs,cl,maxima=rules(fit(traincells)[0],{})
                    testkeep=choose(test,mode)
                    specs={'set':cs,'single':cl}
                    if c=='h':
                        specs.update(vowels=V,word=rules(fit(traincells,True)[0],{})[0])
                    if not filtered:
                        for name,fx in [('set',cs),('single',cl)]:
                            assert sorted(fx)==records[d][mode+'_'+name]['details'][c]['fitted']
                    sub=dict(full=testkeep,seen=[x for x in testkeep if x[4] in b0],
                             new=[x for x in testkeep if x[4] not in b0],
                             unduplicated=[x for x in testkeep if x[0] in allowed])
                    recomputed=choose([x for x in test if x[0] in allowed],mode)
                    if recomputed!=sub['unduplicated']:
                        sub['recount']=recomputed
                    for key,idx,pool in [('literal',2,l0),('stripped',3,k0)]:
                        sub[key]=[x for x in testkeep if x[idx] not in pool]
                        sub[key+'_new']=[x for x in sub[key] if x[4] not in b0]
                    for name,cue in specs.items():
                        whole=name=='word'
                        metrics={k:score(v,cue,whole) for k,v in sub.items()}
                        if c=='h' and name in ('set','word'):
                            metrics['drop']=influence(testkeep,cue,whole)
                        metrics.update(fit_slots=len(trainkeep),fit_eligible=len(train),
                                       receiver_eligible=len(test),cue_count=len(cue),
                                       cue=None if whole else sorted(cue),maxima=maxima,
                                       primary_nominee=c==primary)
                        out['/'.join([d,c,'vowel' if filtered else 'open',mode,name])]=metrics
    return out


if __name__=='__main__':
    assert __debug__
    data,txt,_=get()
    if sys.argv[1:]==['donors']:
        # Both committed to the same aggregate before any comparison.
        both={p:nominate(data[p]) for p in POOLS}
        release('donors',dict(**both,coverage=exposure(data,txt)))
    elif sys.argv[1:]==['transfer']:
        release('transfer',transfer(data,txt,read('donors')))
    else:
        raise ValueError('specify donors or transfer')
