"""Historical twins. Only anonymous arrays enter the relative-key reader."""
from collections import Counter
import gzip,json,random,time
from itertools import combinations,islice
from pathlib import Path
import numpy as np
from src.corpus.control_views import normalize
from tools.cross_book_pair_keys import distance,profile,seed,solve,swap_gains
from tools.run_anonymous_language_controls import project,SOURCES


def books(lang,name,limit):
    key={'Arabic':'AR_LETTERS','Latin':'LA_EXPANDED'}[lang]
    if name=='MED':
        with gzip.open(SOURCES[name],'rt',encoding='utf8') as f:
            words=[]
            for i,line in enumerate(f):
                r=json.loads(line);p=r['projection']
                assert r['accepted_sequence_index']==i and p['status']=='ACCEPTED'
                words.append(normalize(p['projected_word'],lang)[key])
                if len(words)==limit:break
    elif name=='ITTB':
        words=project(Path(SOURCES[name]).read_bytes(),name,False)[0][:limit]
    else:
        with gzip.open(f'results/E055/v1/{lang}_{name}_tokens.jsonl.gz','rt',encoding='utf8') as f:
            words=list(islice((t['outputs'][key] for line in f for t in json.loads(line)['tokens'] if t['eligible']),limit))
    assert len(words)==limit and all(words)
    return words


def transform(words,key):return [tuple(key.get(c,c) for c in w) for w in words]


def fit(a,b,av,bv,pair):
    # Alphabet and candidate support are learned only on fit. Validation-only
    # types are ignored by the profile, and retain identity when grading bags.
    ca,cb=(Counter(x for w in rows for x in w) for rows in (a,b))
    alphabet=sorted(ca.keys()|cb.keys());n=len(alphabet);identity=list(range(n))
    x,y,xv,yv=[profile(words,alphabet,False,'') for words in (b,a,bv,av)]
    g=swap_gains(x,y,identity,pair)
    options=[(float(g[i,j]),i,j) for i,j in combinations(range(n),2)
             if min(ca[alphabet[i]],ca[alphabet[j]],cb[alphabet[i]],cb[alphabet[j]])>=5]
    proposed=None;ties=[]
    if options:
        best=max(t[0] for t in options)
        ties=[(i,j) for s,i,j in options if abs(s-best)<=1e-12]
        if len(ties)==1 and best>1e-12:
            i,j=ties[0];p=identity.copy();p[i],p[j]=p[j],p[i];proposed=p
    # The unrestricted comparison starts from sorted fitting frequencies
    # independently in each alphabet. Convert its result back to shared IDs.
    ranks=[[alphabet.index(c) for c in sorted(alphabet,key=lambda k:(-freq[k],k))] for freq in (cb,ca)]
    loss,keys=solve(*[(v[0][:,r],v[1][:,r][:,:,r]) for v,r in zip((x,y),ranks)],pair)
    full=None
    if len(keys)==1 and loss+1e-12<distance(x,y,identity,pair):
        full=identity.copy()
        for i,j in enumerate(keys[0]):full[ranks[0][i]]=ranks[1][j]
    out={}
    for variant,p in [('swap',proposed),('unrestricted',full)]:
        mapping={} if p is None else {alphabet[i]:alphabet[j] for i,j in enumerate(p) if i!=j}
        out[variant]=(mapping,0.0 if p is None else distance(xv,yv,identity,pair)-distance(xv,yv,p,pair),
                      len(ties) if variant=='swap' else len(keys),len(options))
    return out


def challenge(lang,block,a,b,kind):
    rng=random.Random(seed('relative-20261204/'+lang+'/'+str(block)))
    # Independent opaque IDs, consistent between A/B and across matched twins.
    salt='relative-20261204/id/'+lang+'/'+str(block)+'/'
    code={c:seed(salt+c) for c in set(''.join(a+b))}
    assert len(set(code.values()))==len(code)
    aa,bb=transform(a,code),transform(b,code)
    counts=Counter(c for w in aa[:350] for c in w)
    common=sorted(counts,key=lambda c:(-counts[c],c))[:10]
    i,j=min(combinations(common,2),key=lambda ij:(abs(counts[ij[0]]-counts[ij[1]])/(counts[ij[0]]+counts[ij[1]]),sorted(ij)))
    truth={}
    if kind=='swap':truth={i:j,j:i}
    if kind in ('permuted','full'):
        stock=common if kind=='permuted' else sorted({x for w in aa[:350]+bb[:1000] for x in w})
        shuffled=stock.copy()
        while any(x==y for x,y in zip(stock,shuffled)):rng.shuffle(shuffled)
        truth=dict(zip(stock,shuffled))
    bobs=transform(bb,truth)
    out={}
    for method,pairs in [('freq',False),('pairs',True)]:
        calls=fit(aa[:350],bobs[:1000],aa[350:],bobs[1000:],pairs)
        for variant,(mapping,gain,tied,eligible) in calls.items():
            inverse={v:k for k,v in truth.items()}
            seen=set(b[:1000])
            correct=[Counter(x)==Counter(y) for x,y in zip(transform(bobs[1000:],mapping),bb[1000:])]
            base=[Counter(x)==Counter(y) for x,y in zip(bobs[1000:],bb[1000:])]
            new=[i for i,w in enumerate(b[1000:]) if w not in seen]
            unseen_types={b[1000+i]:i for i in new}
            out[method+'/'+variant]=dict(proposed=bool(mapping),gain=gain,exact=mapping==inverse,
                changed=len(mapping),mapping=sorted(mapping.items()),truth=sorted(inverse.items()),tied=tied,
                eligible_pairs=eligible,correct=sum(correct),base=sum(base),new=len(new),
                new_correct=sum(correct[i] for i in new),new_base=sum(base[i] for i in new),
                new_types=len(unseen_types),new_type_correct=sum(correct[i] for i in unseen_types.values()),
                new_type_base=sum(base[i] for i in unseen_types.values()))
    return out


def main():
    start=time.process_time();allrows=[]
    for lang,external in [('Arabic','MED'),('Latin','ITTB')]:
        cache={name:books(lang,name,n*6) for name,n in [('GEN',800),('EXO',1750),('NUM',800),('DEU',1750),(external,1750)]}
        thresholds={}
        for phase,ref,target in [('cal','GEN','EXO'),('same','NUM','DEU'),('genre','NUM',external)]:
            for i in range(6):
                for kind in (['unchanged'] if phase=='cal' else ['unchanged','swap','permuted','full']):
                    assert time.process_time()-start<240
                    score=challenge(lang,i,cache[ref][800*i:800*(i+1)],cache[target][1750*i:1750*(i+1)],kind)
                    for method,r in score.items():
                        if phase=='cal':thresholds[method]=max(thresholds.get(method,0),r['gain'])
                        else:
                            r['threshold']=thresholds[method]
                            r['released']=r['proposed'] and r['gain']>thresholds[method]+1e-12
                        allrows.append(dict(language=lang,phase=phase,block=i,kind=kind,reader=method,**r))
    Path('results/preparation/relative_key_challenge.json').write_text(json.dumps(allrows,indent=2)+'\n')
    print(len(allrows),'panel scores',round(time.process_time()-start,1),'CPU seconds')

if __name__=='__main__':main()
