"""Proper frozen-component span mixtures with causal source histories."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import fsum,log2
from random import Random
import numpy as np
from tools import E2194 as original

MODELS=original.MODELS
PANELS=original.PANELS
DRAWS=19

def log_sum(values,audit=False):
    if audit:
        peak=max(values)
        return peak+log2(fsum(2**(x-peak) for x in values))
    return float(np.logaddexp2.reduce(values))

def draw_independent(length,pool,law,onset,persistence,bounded,rng):
    address=None
    a=b=law.start
    result=[]
    for _ in range(length):
        if address is None and pool and rng.random()<onset:
            address=rng.randrange(len(pool))
        if address is None:
            pick=rng.choices(range(len(law.alphabet)),weights=law.p[a,b],k=1)[0]
        else:
            char,following=pool[address]
            pick=law.index[char]
            following=following and address+1<len(pool)
            if following and bounded:
                following=char!=" " and pool[address+1][0]!=" "
            address=address+1 if following and rng.random()<persistence else None
        result.append(law.alphabet[pick])
        a,b=b,pick
    return "".join(result)

def group_record(records,laws,parameters,stock,seed,audit,budget):
    assert len(laws)==len(parameters)==5
    weights=np.full((3,5),-log2(5))
    sums={p:np.zeros(3) for p in PANELS}
    sizes=Counter()
    census=Counter(lines=len(records),symbols=0,words=0,no_pool=0,truncated=0,
                   available_addresses=0,kept_addresses=0)
    past=defaultdict(list)
    proof=[]
    for record in records:
        text=record["text"]
        history=past[record["page"]]
        pool=original.span.make_pool(history)
        available=sum(map(len,history))
        increments=np.empty((3,5,len(text)))
        for j,(law,params) in enumerate(zip(laws,parameters,strict=True)):
            q=law.path(text)
            increments[0,j]=np.log2(q)
            for mi,model in enumerate(MODELS[1:],1):
                fit=params[model]
                increments[mi,j],_=original.span.filter_line(text,q,pool,law.alphabet,
                    fit["onset"],fit["persistence"],model=="BOUNDED",audit)
        cursor=0
        for word in text.split(" "):
            stop=cursor+len(word)+(cursor+len(word)<len(text))
            values=[]
            for mi in range(3):
                before=log_sum(weights[mi],audit)
                weights[mi]+=increments[mi,:,cursor:stop].sum(axis=1)
                values.append(log_sum(weights[mi],audit)-before)
            label="UNFAMILIAR" if word not in stock else "FAMILIAR"
            sums[label]+=values
            sizes[label]+=1
            sums["FULL"]+=values
            sizes["FULL"]+=stop-cursor
            cursor=stop
        assert cursor==len(text)
        census.update(symbols=len(text),words=len(text.split(" ")),no_pool=not pool,
            truncated=available>512,available_addresses=available,kept_addresses=len(pool))
        proof.append([record["locus"],record["page"],record["source_index"],len(text),
                      sha256(original.encode(pool)).hexdigest(),available])
        history.append(text)
        budget()
    component=weights+log2(5)
    full=[log_sum(row,audit)-log2(5) for row in component]
    assert max(abs(a-b) for a,b in zip(full,sums["FULL"],strict=True))<1e-9
    assert np.max(np.abs(sums["FULL"]-sums["FAMILIAR"]-sums["UNFAMILIAR"]))<1e-9
    actual=original.moments([record["text"] for record in records],stock)
    generated={model:[] for model in MODELS}
    choices=[]
    drawer=draw_independent if audit else original.span.draw_line
    for draw in range(DRAWS):
        selected=Random(seed+draw).randrange(5)
        choices.append(selected)
        law,params=laws[selected],parameters[selected]
        for mi,model in enumerate(MODELS):
            rng=Random(seed+100000*(mi+1)+draw)
            history=defaultdict(list)
            output=[]
            for record in records:
                pool=original.span.make_pool(history[record["page"]]) if mi else []
                fit=params.get(model,dict(onset=.125,persistence=.5))
                text=drawer(len(record["text"]),pool,law,fit["onset"],fit["persistence"],
                            model=="BOUNDED",rng)
                assert len(text)==len(record["text"])
                history[record["page"]].append(text)
                output.append(text)
                budget()
            generated[model].append(dict(moments=original.moments(output,stock),
                sha256=sha256(original.encode(output)).hexdigest()))
    return dict(counts=dict(census),panels={p:dict(n=sizes[p],sums=list(sums[p])) for p in PANELS},
        component_full_bits=component.tolist(),causal_source_sha256=sha256(original.encode(proof)).hexdigest(),
        observed=actual,generation=dict(seed=seed,draws=DRAWS,component_choices=choices,models=generated))
