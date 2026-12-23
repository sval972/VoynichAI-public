"""Synthetic keys on previously licensed external words. Native input is sheet sizes only."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, log
from pathlib import Path
import json, random, time
from tools.cross_book_pair_keys import seed
from tools.relative_key_challenge import books


@lru_cache(32768)
def coefficients(n,k,m):
    return tuple(comb(m,j)*comb(n-m,k-j) if 0<=k-j<=n-m else 0
                 for j in range(min(k,m)+1))


def tail(groups):
    # Sufficient statistics (sites, label-A count, high-count, A-and-high).
    denominator=1
    for n,k,m,t in groups:denominator*=comb(n,k)
    bits=denominator.bit_length()
    packed=1
    for n,k,m,t in groups:
        polynomial=sum(v<<(bits*j) for j,v in enumerate(coefficients(n,k,m)))
        packed*=polynomial
    cut=sum(t for n,k,m,t in groups)
    lower=0;mask=(1<<bits)-1
    for j in range(cut):
        lower+=packed&mask
        packed>>=bits
    return Fraction(denominator-lower,denominator),Fraction(1,denominator)


def holm(pvalues):
    rejected=set()
    for rank,k in enumerate(sorted(pvalues,key=pvalues.get)):
        if pvalues[k]*(len(pvalues)-rank)>Fraction(1,20):break
        rejected.add(k)
    return rejected


def fixtures():
    blocks=[(4,2,2),(5,2,3)]
    outcomes=Counter()
    for left,right in product(*(combinations(range(n),k) for n,k,m in blocks)):
        outcomes[(sum(i<2 for i in left),sum(i<3 for i in right))]+=1
    for (a,b) in outcomes:
        truth=Fraction(sum(n for t,n in outcomes.items() if sum(t)>=a+b),sum(outcomes.values()))
        assert tail([(4,2,2,a),(5,2,3,b)])[0]==truth
    # Joint dependent tests of three fixed regions on the very same labels.
    false=0
    for selected in combinations(range(8),4):
        ps=[tail([(8,4,4,len(set(selected)&set(region)))])[0] for region in
            [(0,1,2,3),(1,2,3,4),(4,5,6,7)]]
        false+=bool(holm(dict(enumerate(ps))))
    assert Fraction(false,70)<=Fraction(1,20)
    return dict(assignments=sum(outcomes.values()),joint_null=70,false_family=false)


def render(words,sizes,slate,kind,rng,namespace):
    ids={c:seed(namespace+c) for c in set(''.join(words))}
    alias={c:seed(namespace+'/alias/'+c) for c in slate}
    probs=dict(zip(slate,[.5,.08,.02]))
    pos=0;serial=0;locs=defaultdict(list)
    for sheet,n in enumerate(sizes):
        counts=Counter()
        for w in words[pos:pos+n]:
            out=[]
            for i,c in enumerate(w):
                use=False
                if c in alias:
                    if kind=='independent':use=rng.random()<probs[c]
                    if kind=='context':use=i==len(w)-1
                    if kind=='cycle':use=counts[c]%2==1
                    counts[c]+=1
                out.append(alias[c] if use else ids[c])
            for i,c in enumerate(out):
                role=(i==0)+2*(i+1==len(out))
                locs[c].append((serial,sheet,role,out[i-1] if i else -1,
                                out[i+1] if i+1<len(out) else -2,c))
                serial+=1
        pos+=n
    assert pos==len(words)
    return locs


def features(records,a,b):
    last=-1;parity=0;out=[]
    # Substituting the marker at neighboring positions gives exactly the
    # features computed by first collapsing the entire stream.
    for _,sheet,pos,l,r,c in sorted(records[a]+records[b]):
        if sheet!=last:parity=0;last=sheet
        out.append((sheet,c==a,(pos,0 if l in (a,b) else l,
                                0 if r in (a,b) else r,parity)))
        parity^=1
    return out


def one_pair(train,test,a,b):
    rows=features(train,a,b);held=features(test,a,b)
    totals=Counter(yes for _,yes,_ in rows)
    counts=[defaultdict(Counter) for _ in range(4)]
    for _,yes,vec in rows:
        for i,v in enumerate(vec):counts[i][v][yes]+=1
    weights=[{v:log((f[True]+1)/(f[False]+1)*(totals[False]+2)/(totals[True]+2))
              for v,f in group.items()} for group in counts]
    evidence=[defaultdict(lambda:[0,0,0,0]) for _ in range(2)]
    correct=[0,0,0];matched_features=0
    for sheet,yes,vec in held:
        scores=[w.get(v,0.) for w,v in zip(weights,vec)]
        matched_features+=vec[1] in weights[1] and vec[2] in weights[2]
        for i,binary in enumerate([sum(scores)>1e-12,scores[0]>1e-12]):
            g=evidence[i][sheet];g[0]+=1;g[1]+=yes;g[2]+=binary;g[3]+=yes and binary
            correct[i]+=yes==binary
        correct[2]+=yes==(totals[True]>totals[False])
    values=[tail(list(by.values())) for by in evidence]
    return [v[0] for v in values],values[0][1],correct,len(held),sum(0<k<n for n,k,_,_ in evidence[0].values()),matched_features


def clique(edges,vertices):
    best=()
    for start in vertices:
        chosen=[start]
        for v in sorted(vertices,key=lambda x:-sum(x in e for e in edges)):
            if v!=start and all(tuple(sorted((v,w))) in edges for w in chosen):chosen.append(v)
        if len(chosen)>len(best):best=tuple(chosen)
    return best


def simulate(language,layout,words,sz,common,kind,rep,observed_slate=False):
    ns=f'homophone/{language}/{layout}/{rep}/'
    rng=random.Random(seed(ns+kind))
    stems=[common[i] for i in [0,2,9]]
    train,test=[render(text,sizes,stems,kind,rng,ns) for text,sizes in zip(words,sz)]
    base={seed(ns+c):j for j,c in enumerate(common)}
    true_pairs=[]
    for c in stems:
        a=seed(ns+c);b=seed(ns+'/alias/'+c);base[b]=base[a]
        true_pairs.append(tuple(sorted((a,b))))
    if observed_slate:
        freq=sorted(((len(occ),handle) for handle,occ in train.items()),reverse=True)
        cutoff=freq[13][0] if len(freq)>13 else 0
        v=sorted(handle for n,handle in freq[:13] if n>cutoff)
        for c in set(''.join(words[0])):
            h=seed(ns+c)
            if h not in base:base[h]=len(base)
    else:v=sorted(base)
    ps=[{},{}];details={}
    for e in combinations(v,2):
        p,res,counts,n,blocks,seen=one_pair(train,test,*e)
        for family,prob in zip(ps,p):family[e]=prob
        details[e]=dict(res=res,counts=counts,n=n,blocks=blocks,seen=seen)
    table=[]
    for pv in ps:
        edges=holm(pv);cl=clique(edges,v)
        table.append(dict(reject=len(edges),true_rejected=[p in edges for p in true_pairs],
            # The bijection arm has only ten occupied values; unused slate
            # entries are never supporting evidence of distinctness.
            clique=[v.index(x) for x in cl],clique_distinct=len({base[x] for x in cl}),
            distinct_rejected=sum(base[a]!=base[b] for a,b in edges),
            edges=[[v.index(a),v.index(b)] for a,b in sorted(edges)]))
    out=dict(language=language,layout=layout,arm=kind,rep=rep,methods=table,
        tested=len(details),true_enrolled=[p in details for p in true_pairs],
        distinct_trials=sum(base[a]!=base[b] for a,b in details),
        analyzable=sum(d['blocks']>0 for d in details.values()),
        potentially_resolved=sum(d['res']<=Fraction(1,20*len(details)) for d in details.values()),
        sheet_range=[min(d['blocks'] for d in details.values()),max(d['blocks'] for d in details.values())],
        pair_opportunities=sum(d['n'] for d in details.values()),repeated_neighbor_margins=sum(d['seen'] for d in details.values()),
        correct=[sum(d['counts'][i] for d in details.values()) for i in range(3)],
        aliases=[dict(n=details[p]['n'],sheets=details[p]['blocks'],p=[float(t[p]) for t in ps]) if p in details else None for p in true_pairs])
    return out


def main():
    start=time.process_time();checks=fixtures()
    volume=json.loads(Path('results/preparation/relative_key_volume.json').read_bytes())['IT'];out=[]
    for lang in ('Arabic','Latin'):
        for ly,titles in [('A',('GEN','EXO')),('B',('NUM','DEU'))]:
            sizes=volume[ly]['sheet_words']
            sz=[[sizes[k] for k in sorted(sizes)[s::2]] for s in [0,1]]
            words=[books(lang,name,sum(s)) for name,s in zip(titles,sz)]
            count=Counter(''.join(words[0]));common=sorted(count,key=lambda c:(-count[c],c))[:10]
            for kind in ('independent','bijection','context','cycle'):
                for rep in range(12 if kind=='independent' else 1):
                    out.append(simulate(lang,ly,words,sz,common,kind,rep))
                    assert time.process_time()-start<480
    dest=Path('results/preparation/homophone_exchangeability.json')
    dest.write_text(json.dumps(dict(controls=checks,rows=out),indent=2)+'\n')
    print(checks,len(out),'panels',round(time.process_time()-start,2),'CPU seconds')


if __name__=='__main__':main()
