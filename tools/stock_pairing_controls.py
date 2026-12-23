"""Anonymous external books projected on two frozen structural masks."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
import math
import random
import sys
import numpy as np
from tools.pairing_sheet_mask import OUT


def key(value):
    return sha256(str(value).encode()).digest()


def cuts(w):
    for a in range(1,min(3,len(w)-2)+1):
        for b in range(max(a+1,len(w)-3), min(a+6,len(w)-1)+1):
            yield w[:a], w[a:b], w[b:]


class Readers:
    def __init__(self, train):
        counts=Counter(train)
        self.letters=Counter("".join(train))
        self.alphabet=len(self.letters)+1
        self.dist=defaultdict(list)
        self.context=defaultdict(Counter)
        self.lengths=Counter(map(len, train))
        pieces=[{} for _ in range(3)]
        paths=[]
        repeats=[]
        starts=[]
        for w,n in sorted(counts.items()):
            record="^^"+w+"$"
            for i,c in enumerate(record[2:]):
                self.context[len(w),i,record[i:i+2]][c]+=n
            self.dist[len(w)].append([ord(x) for x in w])
            choices=list(cuts(w))
            if choices:
                starts.append(len(paths))
                for row in choices:
                    paths.append([book.setdefault(s,len(book)) for book,s in zip(pieces,row)])
                repeats.append(n)
        self.dist={k:np.array(x) for k,x in self.dist.items()}
        self.probs=[{} for _ in range(3)]
        if not paths:
            return
        rows=np.array(paths)
        lens=np.diff([*starts,len(paths)])
        weights=np.repeat(np.array(repeats)/lens,lens)
        for i in range(5):
            p=[np.bincount(rows[:,j],weights) for j in range(3)]
            p=[v/v.sum() for v in p]
            if i<4:
                mass=np.prod([v[rows[:,j]] for j,v in enumerate(p)],axis=0)
                weights=mass*np.repeat(repeats/np.add.reduceat(mass,starts),lens)
        self.probs=[{s:v[k] for s,k in book.items()} for book,v in zip(pieces,p)]

    def scores(self,w):
        p,m,s=self.probs
        stock=sum(p.get(a,0)*m.get(b,0)*s.get(c,0) for a,b,c in cuts(w))
        size=self.alphabet
        back=2**(-len(w))*math.prod((1+self.letters[c])/(self.letters.total()+size) for c in w)
        spelling=math.log(.99*stock+.01*back)
        tri=0.
        rec="^^"+w+"$"
        for i,c in enumerate(rec[2:]):
            t=self.context.get((len(w),i,rec[i:i+2]),{})
            tri+=math.log((1+t.get(c,0))/(sum(t.values())+size+1))
        arr=self.dist.get(len(w))
        near=-len(w) if arr is None else -int(np.count_nonzero(arr!=[ord(c) for c in w],axis=1).min())
        return spelling,tri,near


def generator(seed, local=False):
    rng=random.Random(seed)
    pool=list(map("".join,product("pqrsuv","abcd")))
    end=list(map("".join,product("abcd","tuvwxy")))
    middles=["z"]+[c+"aba"+c for c in "efghijklmn"]
    oracle=Counter(a+b+c for a,b,c in product(pool,middles,end))
    def draw():
        middle=rng.choice(middles)
        if local and len(middle)>1:
            middle=middle[:-1]+rng.choice("efghijklmn")
        return rng.choice(pool)+middle+rng.choice(end)
    return draw,oracle


def project(frame, provider):
    books={w:defaultdict(list) for w in ("IT","ZL")}
    for sheet,meta in frame.items():
        for side,loc,it,zl in meta["lines"]:
            for rank in range(max(it,zl)):
                word=provider(meta["fit"])
                for w,n in (("IT",it),("ZL",zl)):
                    if rank<n:
                        books[w][sheet].append((f"{side}/{loc}/{rank}",word))
    return books


def offers(books, frame):
    train=[w for s,rows in books.items() if frame[s]["fit"] for _,w in rows]
    known=set(train)
    pending=[]
    totals=Counter()
    sheet_sizes={}
    for sheet,meta in frame.items():
        if meta["fit"]:continue
        buckets=defaultdict(list)
        sheet_sizes[sheet]=len(books[sheet])
        for loc,w in books[sheet]:
            totals["slots"]+=1
            if len(w)>=3:
                cut=len(w)//2
                buckets[(len(w),w[cut-1])].append((key(loc),loc,w))
        for (length,_),rows in buckets.items():
            seq=sorted(rows)
            cut=length//2
            for l,r in zip(seq[::2],seq[1::2]):
                a,b=l[2],r[2]
                words=(a,b,a[:cut]+b[cut:],b[:cut]+a[cut:])
                totals["paired_slots"]+=2
                if len(set(words))==4 and known.isdisjoint(words):
                    pending.append((key((l[1],r[1])),sheet,words))
    used=set()
    ready=[]
    for _,sheet,words in sorted(pending):
        if used.isdisjoint(words):
            used.update(words)
            ready.append((sheet,words))
    return train,ready,dict(totals),sheet_sizes


def compare(values):
    delta=values[0]+values[1]-values[2]-values[3]
    return 1 if delta>1e-9 else 0 if delta < -1e-9 else .5


def evaluate(book,frame,oracle,seed):
    train,ready,totals,sizes=offers(book,frame)
    reader=Readers(train)
    rng=random.Random(seed+87001)
    panels=defaultdict(list)
    oracle_cells=Counter()
    for sheet,words in ready:
        if oracle:
            x,y=oracle[words[0]]*oracle[words[1]],oracle[words[2]]*oracle[words[3]]
            oracle_cells["win" if x>y else "tie" if x==y else "loss"]+=1
        scores=[compare(v) for v in zip(*(reader.scores(w) for w in words))]
        panels[sheet].append((scores,rng.randrange(2)))
    def decision(flip):
        hits=[0.,0.,0.]
        ties=[0,0,0]
        by_sheet={}
        sheet_offers={}
        sheet_correct={}
        sheet_ties={}
        for s,rows in panels.items():
            arr=np.array([1.-np.array(v) if flip and f else v for v,f in rows])
            hits+=arr.sum(axis=0)
            ties+=np.sum(arr==.5,axis=0)
            by_sheet[s]=arr.mean(axis=0).tolist()
            sheet_offers[s]=len(rows)
            sheet_correct[s]=arr.sum(axis=0).tolist()
            sheet_ties[s]=np.sum(arr==.5,axis=0).tolist()
        acc=np.array(hits)/max(1,len(ready))
        leave_one_out={}
        for s,n in sheet_offers.items():
            remaining=len(ready)-n
            reduced=(np.array(hits)-sheet_correct[s])/remaining if remaining else None
            leave_one_out[s]=dict(offers=remaining,sheets=len(panels)-1,
                                  accuracy=reduced.tolist() if remaining else None,
                                  gain=float(reduced[0]-max(reduced[1:])) if remaining else None)
        return dict(equivalent_correct=list(hits),ties=[int(v) for v in ties],accuracy=acc.tolist(),
                    sheet_offers=sheet_offers,sheet_correct=sheet_correct,sheet_ties=sheet_ties,
                    leave_one_out=leave_one_out,
                    sheet_accuracy=by_sheet,pass_gate=bool(len(ready)>=60 and len(panels)>=6 and
                    acc[0]>=.6 and acc[0]-max(acc[1:])>=.05-1e-12))
    return dict(**totals,train=len(train),offers=len(ready),unused=totals["slots"]-2*len(ready),
                sheets=len(panels),held_by_sheet=sizes,oracle=dict(oracle_cells),
                observed=decision(False),swapped_null=decision(True))


def historical(frame):
    from tools.forward_column_controls import words
    from tools.fontenay_pair_text import charters, codebook
    latin=words("Vitruvius")
    docs=charters()
    alphabet=codebook(docs)
    names=sorted(docs,key=key)
    for kind in ("technical","charters"):
        if kind=="technical":
            segments=(latin[:len(latin)//2],latin[len(latin)//2:])
        else:
            segments=tuple(["".join(alphabet[c] for c in dip) for name in subset
                            for _,dip,_,_ in docs[name][0]] for subset in (names[:44],names[44:]))
        readers={k:iter(seq) for k,seq in zip((True,False),segments)}
        books=project(frame,lambda fit:next(readers[fit]))
        yield kind,{w:evaluate(b,frame,None,400) for w,b in books.items()}


def main(stage):
    assert stage in {"development","challenge","context"}
    frame=json.loads((OUT/"mask.json").read_bytes())
    result={}
    if stage=="context":
        result=dict(historical(frame))
    else:
        for seed in (range(100,104) if stage=="development" else range(200,220)):
            result[seed]={}
            for kind in ("stock","local"):
                draw,oracle=generator(seed,kind=="local")
                books=project(frame,lambda _:draw())
                result[seed][kind]={w:evaluate(b,frame,oracle if kind=="stock" else None,seed)
                                    for w,b in books.items()}
    (OUT/(stage+".json")).write_text(json.dumps(result,sort_keys=True)+"\n",encoding="utf8")


if __name__=="__main__": main(sys.argv[1])
