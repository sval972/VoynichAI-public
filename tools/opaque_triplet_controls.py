"""Learn one oriented triplet without its sign names or key. Historical/simulated input only."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import difflib
import json
import math
import random
import re
import sys
import numpy as np

from tools.cycle_incidence_layout import OUT
from tools.forward_column_controls import words

SRC=Path("literature/sources/cycle_triplet")


def select(pages):
    # At each sign occurrence, record the most recent position of every sign
    # in this continuous run. In a restricted triple the latest one is its
    # predecessor. Count only when the predecessor belongs to an earlier word.
    flat=[v for page in pages for line in page for word in line for v in word]
    ids=sorted(k for k,n in Counter(flat).items() if n>=4)
    if len(ids)<3:return None
    index={v:i for i,v in enumerate(ids)}
    tab=[[] for _ in ids]; prior_words=[[] for _ in ids]
    for page in pages:
        for line in page:
            pos=0; last=np.full(len(ids),-1); owner=last.copy()
            for j,word in enumerate(line):
                if not word:
                    last.fill(-1);owner.fill(-1)
                for v in word:
                    if v in index:
                        i=index[v];tab[i].append(last.copy());prior_words[i].append((owner>=0)&(owner!=j))
                        last[i]=pos;owner[i]=j
                    pos+=1
    size=len(ids);cross=np.zeros((size,size,size),dtype=int);same=cross.copy()
    for b in range(size):
        s=np.array(tab[b]);outside=np.array(prior_words[b])
        for a in range(size):
            sel=(s[:,a]>s[:,b])&outside[:,a]
            cross[a,b,:]=(s[sel]<s[sel,a,None]).sum(axis=0)
        lower=(s<s[:,b,None])&outside[:,b,None]
        same[b]=lower.astype(np.int32).T@lower.astype(np.int32)
    triples=np.array(list(combinations(range(size),3)));a,b,c=triples.T
    fw=cross[a,b,c]+cross[b,c,a]+cross[c,a,b]
    rev=cross[b,a,c]+cross[c,b,a]+cross[a,c,b]
    n=fw+rev+same[a,b,c]+same[b,c,a]+same[c,a,b]
    hits=np.maximum(fw,rev); safe=np.maximum(n,1)
    # One-sided Wilson lower limit used only to rank candidates with different support.
    p=hits/safe;z=1.645
    rank=(p+z*z/(2*safe)-z*np.sqrt(p*(1-p)/safe+z*z/(4*safe**2)))/(1+z*z/safe)
    rank[(n<18)|(fw==rev)]=-1
    j=int(rank.argmax())
    if rank[j]<0 or np.count_nonzero(np.isclose(rank,rank[j],rtol=0,atol=1e-12))!=1:return None
    x,y,z=(ids[i] for i in triples[j]);return (x,y,z) if fw[j]>rev[j] else (x,z,y)


def events(page,trip):
    for line in page:
        last=None;prevj=-1;previous=()
        for j,word in enumerate(line):
            if not word:
                last=None;previous=()
            for i,v in enumerate(word):
                if v in trip:
                    if last is not None and j!=prevj:
                        yield last,v,(i==0,i==len(word)-1),tuple(word[:i]),previous
                    last=v;prevj=j
            previous=tuple(word)


def evaluate(train,test,trip):
    models=defaultdict(Counter)
    def contexts(role,prefix,prev):
        return [("copy",prev,prefix),("local",prev[-1:],prefix[-1:],role),("role",role),("all",)]
    for page in train:
        for _,v,r,p,w in events(page,trip):
            for k in contexts(r,p,w):models[k][v]+=1
    def predict(keys):
        for k in keys:
            f=models[k]
            if f.total()>=4:
                m=max(f.values());return {s for s in trip if f[s]==m}
        return set(trip)
    rows=[]
    for page in test:
        tally=np.zeros(4);n=0
        for prev,v,r,p,w in events(page,trip):
            keys=contexts(r,p,w)
            tally[0]+=v==trip[(trip.index(prev)+1)%3]
            for i,ks in enumerate((keys[-1:],keys[-2:],keys),1):
                guesses=predict(ks);tally[i]+=(v in guesses)/len(guesses)
            n+=1
        rows.append([n,*tally.tolist()])
    arr=np.asarray([r for r in rows if r[0]>=3])
    if not len(arr):return dict(rows=rows,pass_gate=False)
    rates=arr[:,1:]/arr[:,:1];mean=rates.mean(axis=0)
    def gain(mu):return float(mu[0]-max(mu[1:]))
    omissions=[gain(np.delete(rates,i,axis=0).mean(axis=0)) for i in range(len(rates))] if len(rates)>1 else []
    return dict(rows=rows,means=mean.tolist(),gain=gain(mean),minimum_omission=min(omissions,default=None),
                pass_gate=bool(len(arr)>=5 and arr[:,0].sum()>=18 and mean[0]>=.65 and gain(mean)>=.1
                               and min(omissions,default=0)>0))


def z408():
    raw=(SRC/"Ciphers.java.txt").read_text(encoding="utf8")
    cipher=json.loads(re.search(r'new Cipher\("Z408: Zodiac killer.s solved 408 cipher",("(?:\\.|[^"\\])*")',raw)[1])
    plain=re.search(r'String Z408_SOLUTION = "([a-z]+)"',raw)[1]
    assert len(cipher)==len(plain)==408
    # Coauthor's sign identifiers, checked against the independent figure's
    # letter cells and the exact two seven-sign E cycles at the opening.
    groups={"a":"8GSl","b":"V","c":"e","d":"fz","e":"+6ENWZp","f":"JQ","g":"R","h":")M",
        "i":"9PUk","k":"/","l":"#%B","m":"q","n":"(DO^","o":"!TXd","p":"=",
        "r":"\\rt","s":"7@FK","t":"5HIL","u":"Y","v":"c","w":"A","x":"j","y":"_"}
    key={s:k for k,ss in groups.items() for s in ss}
    assert "".join(key[c] for c in cipher[:390])==plain[:390]
    assert "".join(c for c in cipher[:119] if key[c]=="e")[:14]=="ZpW+6NE"*2
    article=(SRC/"article.html").read_text(encoding="utf8")
    span=article[article.index("I like killing"):].split("<cite",1)[0]
    tokens=re.findall("[a-z]+",re.sub(r"\[[^\]]*\]","",re.sub("<[^>]*>","",span)).lower())
    match=difflib.SequenceMatcher(None,"".join(tokens),plain,autojunk=False)
    align={a+i:b+i for a,b,n in match.get_matching_blocks() for i in range(n)}
    mapping=dict(zip(sorted(key),random.Random(2601).sample(range(1000),len(key))))
    parts=[[[]] for _ in range(3)];offset=0
    for word in tokens:
        places=[align.get(i,-1) for i in range(offset,offset+len(word))];offset+=len(word)
        if min(places)<0 or places!=list(range(places[0],places[0]+len(word))) or max(places)>=390 or places[0]//136!=places[-1]//136:
            for part in parts:part[0].append([])
            continue
        parts[places[0]//136][0].append([mapping[cipher[i]] for i in places])
    trip=select(parts[:2]);rev={v:key[k] for k,v in mapping.items()}
    return dict(verified_positions=390,excluded_tail=18,alphabet=len(key),
        readable=[sum(map(len,p[0])) for p in parts],decision="unique" if trip else "abstain",
        same_value=bool(trip and len({rev[i] for i in trip})==1),
        values=[rev[i] for i in trip] if trip else [],test=evaluate(parts[:2],parts[2:],trip) if trip else None)


def trial(text,masks,wit,seed,mode):
    rng=random.Random(seed);letters=sorted(set("".join(text)))
    digits=rng.sample(range(1000),len(letters)+2)
    code=dict(zip(letters,digits));rates=Counter("".join(text))
    chosen=rng.choice([k for k in letters if .04<=rates[k]/rates.total()<=.12]);trip=[code[chosen],*digits[-2:]]
    cols={};offset=rng.randrange(len(text));prev=0
    for part in ("train","validation"):
        pages=[]
        for panel in masks[part]:
            page=[]
            for row in panel["lines"]:
                line=[]
                for _ in range(max(len(row[w]) for w in ("IT","ZL"))):
                    word=text[offset%len(text)];offset+=1
                    rendered=[]
                    for c in word:
                        v=code[c]
                        if c==chosen and mode not in {"ordinary","local_copy"}:
                            prev=(rng.randrange(3) if mode=="independent" or
                                  (mode=="noisy" and rng.random()<.20) else (prev+1)%3)
                            v=trip[prev]
                        rendered.append(v)
                    line.append(rendered)
                if mode=="pairs":
                    # Reuse the complete neighboring word pairs from this line
                    # in a different order. Retain the original missing positions.
                    start=0
                    for end in range(len(line)+1):
                        if end==len(line) or not line[end]:
                            blocks=[line[i:min(i+2,end)] for i in range(start,end,2)]
                            rng.shuffle(blocks);line[start:end]=[a for b in blocks for a in b];start=end+1
                page.append(line)
            if mode=="local_copy":
                # Three nearby two-word passages form a reusable copying
                # template for this sheet. No letter has substitution variants.
                pairs=[line[k:k+2] for line in page for k in range(0,len(line)-1,2)]
                if len(pairs)>=3:
                    motif=rng.sample(pairs,3); cursor=0
                    for line in page:
                        for k in range(0,len(line)-1,2):
                            line[k:k+2]=motif[cursor] if rng.random()<.75 else rng.choice(pairs)
                            cursor=(cursor+1)%3
            # Project the same latent sign stream through both witness layouts.
            # Unequal slot totals leave the physical ordinal correspondence
            # uncertain; conservatively reset and omit that entire affected line.
            pages.append([[word if size and len(row["IT"])==len(row["ZL"]) else []
                           for word,size in zip(line,row[wit])] for line,row in zip(page,panel["lines"])])
        cols[part]=pages
    inferred=select(cols["train"]); correct=bool(inferred and any(tuple(trip[i:]+trip[:i])==inferred for i in range(3)))
    result=evaluate(cols["train"],cols["validation"],inferred) if inferred else {"pass_gate":False}
    return dict(chosen=inferred,recovered=correct,passed=result["pass_gate"],
                gain=result.get("gain"),support=sum(r[0] for r in result.get("rows",[])))


def run(stage,n):
    masks=json.loads((OUT/"masks.json").read_bytes())
    corpus={k:words(k) for k in ("Vitruvius","Caesar","Tacitus","Virgil")}
    rows=[]
    for i in range(n):
        name=list(corpus)[i%len(corpus)]
        for mode in ("cycle","noisy","independent","ordinary","pairs","local_copy"):
            seed=(6702000 if stage=="challenge" else 32000)+i
            for wit in ("IT","ZL"):
                rows.append(dict(work=name,seed=seed,mode=mode,wit=wit,**trial(corpus[name],masks,wit,seed,mode)))
        if (i+1)%5==0 or i==n-1:
            (OUT/(stage+".json")).write_text(json.dumps(rows,separators=(",",":"))+"\n")
    print({(m,w):(sum(r["passed"] and r["recovered"] for r in rows if (r["mode"],r["wit"])==(m,w)),
        sum(r["passed"] for r in rows if (r["mode"],r["wit"])==(m,w))) for m in
        ("cycle","noisy","independent","ordinary","pairs","local_copy") for w in ("IT","ZL")})


if __name__=="__main__":
    if sys.argv[1]=="z408":
        result=z408();(OUT/"z408.json").write_text(json.dumps(result,indent=2)+"\n");print(result)
    else:run(sys.argv[1],int(sys.argv[2]))
