"""Historical controls for cycles across a guaranteed two-word fragment boundary."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
import random
import sys
import numpy as np
from tools.opaque_triplet_controls import select, OUT, words

DEST=OUT/"cross_pair"
MODES=("cycle","noisy","pair2","pair3","independent","ordinary","copy")


def rng_for(seed,domain):
    return random.Random(sha256(f"cross-pair/{seed}/{domain}".encode()).digest())


def material(text,masks,seed):
    """Choose passages from spelling-blind length distances; every cycle regime reuses them."""
    rng=rng_for(seed,"passages")
    by_part={}
    differences=[]
    for part in ("train","validation"):
        pages=[]
        for panel in masks[part]:
            page=[]
            for row in panel["lines"]:
                n=max(map(len,row.values()))
                goal=[max((v[j] if j<len(v) else 0) for v in row.values()) for j in range(n)]
                starts=rng.sample(range(len(text)-n),12)
                def loss(i):
                    return sum(abs(len(text[i+j])-v) for j,v in enumerate(goal) if v)
                start=min(starts,key=loss)
                differences.extend(abs(len(text[start+j])-v) for j,v in enumerate(goal) if v)
                page.append(text[start:start+n])
            pages.append(page)
        by_part[part]=pages
    return by_part,[sum(differences),len(differences)]


def scramble_indices(n,size,rng):
    offset=rng.randrange(size)
    blocks=[list(range(offset))[:n]] if offset else []
    blocks += [list(range(i,min(n,i+size))) for i in range(offset,n,size)]
    rng.shuffle(blocks)
    return [i for block in blocks for i in block]


def make(latent,letters,target,ids,trip,seed,mode):
    # Generate chunks in a concealed random order, then put them back at the
    # original word locations. This is a permutation of intact cyclic chunks.
    rng=rng_for(seed,"render-"+mode)
    cursor=seed%3
    out={}
    for part,pages in latent.items():
        book=[]
        for page in pages:
            rendered=[]
            motif=[line[i:i+2] for line in page for i in range(0,len(line)-1,2)]
            motifs=rng.sample(motif,3) if len(motif)>=3 else []
            step=0
            for original in page:
                line=list(original)
                if mode=="copy" and motifs:
                    for i in range(0,len(line)-1,2):
                        line[i:i+2]=motifs[step%3] if rng.random()<.75 else rng.choice(motif)
                        step+=1
                slots=[None]*len(line)
                order=scramble_indices(len(line),int(mode[-1]),rng) if mode.startswith("pair") else range(len(line))
                for i in order:
                    w=[]
                    for c in line[i]:
                        v=ids[c]
                        if c==target and mode not in ("ordinary","copy"):
                            if mode=="independent" or (mode=="noisy" and rng.random()<.20):
                                cursor=rng.randrange(3)
                            else:
                                cursor=(cursor+1)%3
                            v=trip[cursor]
                        w.append(v)
                    slots[i]=w
                rendered.append(slots)
            book.append(rendered)
        out[part]=book
    return out


def events(page,trip):
    for line in page:
        last=None
        history=Counter()
        seen=0
        for j,word in enumerate(line):
            if not word:
                last=None
                history.clear()
                seen=0
                continue
            for i,c in enumerate(word):
                if c in trip:
                    if last is not None and j-last[0]>=2:
                        gap=j-last[0]-1
                        role=(i==0,i==len(word)-1)
                        # Every feature is known before the new member except the
                        # supplied physical target length and role, common to all.
                        strata=(min(gap,3),min(len(word)//3,3),min(len(line[last[0]])//3,3),
                                min(3,6*sum(history[v] for v in trip)//max(1,seen)))
                        yield last[1],c,[("copy",tuple(line[j-1]),tuple(word[:i]),strata[0]),
                            ("context",strata,role),("gap-role",strata[0],role),("role",role),("all",)]
                    last=j,c
                history[c]+=1
                seen+=1


def score(train,held,trip):
    freq=defaultdict(Counter)
    for page in train:
        for _,v,keys in events(page,trip):
            for k in keys:freq[k][v]+=1
    counts=[]
    for page in held:
        scores=np.zeros(5)
        n=0
        for prev,v,keys in events(page,trip):
            n+=1
            scores[0]+=v==trip[(trip.index(prev)+1)%3]
            for i,start in enumerate((4,3,1,0),1):
                pred=set(trip)
                for key in keys[start:]:
                    f=freq[key]
                    if f.total()>=4:
                        pred={c for c in trip if f[c]==max(f.values())}
                        break
                scores[i]+=(v in pred)/len(pred)
        counts.append([n,*scores.tolist()])
    usable=[r for r in counts if r[0]>=3]
    supported=len(usable)>=5 and sum(r[0] for r in usable)>=18
    accept=False
    if supported:
        rates=np.asarray([np.asarray(r[1:])/r[0] for r in usable])
        def gain(x):
            avg=x.mean(axis=0)
            return avg[0]-max(avg[1:])
        accept=bool(rates[:,0].mean()>=.65 and gain(rates)>=.10 and
                    min(gain(np.delete(rates,i,axis=0)) for i in range(len(rates)))>0)
    return dict(n=[r[0] for r in counts],scores=counts,enough=supported,passed=accept)


def run(n):
    masks=json.loads((OUT/"masks.json").read_bytes())
    texts={s:words(s) for s in ("Vitruvius","Caesar","Tacitus","Virgil")}
    DEST.mkdir(exist_ok=True)
    for j in range(n):
        seed=9287100+j
        path=DEST/f"{seed}.json"
        if path.exists():continue
        name=list(texts)[j%4]
        text=texts[name]
        freq=Counter("".join(text))
        rng=rng_for(seed,"key")
        pool=rng.sample(range(1000),len(freq)+2)
        ids=dict(zip(sorted(freq),pool))
        target=rng.choice(sorted(c for c,nc in freq.items() if .04<=nc/freq.total()<=.12))
        trip=[ids[target],*pool[-2:]]
        latent,length_error=material(text,masks,seed)
        rows=[]
        for mode in MODES:
            book=make(latent,freq,target,ids,trip,seed,mode)
            for wit in ("IT","ZL"):
                arms={part:[[[word if val and len(r["IT"])==len(r["ZL"]) else [] for word,val in zip(line,r[wit])]
                       for line,r in zip(page,frame["lines"])] for page,frame in zip(pages,masks[part])]
                      for part,pages in book.items()}
                chosen=select(arms["train"])
                result=score(arms["train"],arms["validation"],chosen) if chosen else dict(n=[],scores=[],enough=False,passed=False)
                recovered=any(tuple(trip[k:]+trip[:k])==chosen for k in range(3))
                rows.append(dict(mode=mode,wit=wit,chosen=chosen,recovered=recovered,**result))
        raw=json.dumps(dict(seed=seed,source=name,length_error=length_error,rows=rows),separators=(",",":")).encode()
        path.with_suffix(".tmp").write_bytes(raw)
        path.with_suffix(".tmp").replace(path)


if __name__=="__main__":run(int(sys.argv[1]))
