"""Deterministic source-side construction. Importing the module cannot draw or release anything."""
from collections import defaultdict
import hashlib
import hmac
import json
import random

from .core import ALPHABET, TABLE, spans
from .decision import overlap_flags


def encoded(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",",":"))+"\n").encode()


def keyed(seed, *purpose):
    return hmac.digest(seed, encoded(purpose), "sha256")


def index(seed, n, *purpose):
    if n <= 0:
        raise ValueError("Empty sampling frame")
    return int.from_bytes(keyed(seed,*purpose),"big") % n


def choose(seed, pool, used, masks, *purpose):
    ordered=sorted(pool,key=lambda p:keyed(seed,*purpose,p.address))
    selection=[]
    for p in ordered:
        if p.body in used or len(p.body)<len(masks[len(selection)]['mask']):
            continue
        used.add(p.body)
        selection.append(p)
        if len(selection)==len(masks):
            return selection
    raise ValueError("Insufficient unique verses; no substitution")


def build(seed, records, prior, geometry, reference_works, markov, catalog):
    """Pure source-side constructor. In operation the sole real seed stays private."""
    past={g["address"] for g in prior}
    used={p.body for p in records if p.address in past}
    options=defaultdict(list)
    for p in records:
        if p.witness in {"GEN","EXO","LEV"} and p.address not in past and len(p.body)>=16:
            chapter=int(p.address.split(".")[1])
            if chapter>=17:
                options[p.witness].append(p)
            elif p.witness!="LEV":
                options["fit"].append(p)
    phases={k:{} for k in ("train","prefix","oracle","future","truth")}
    train=[r for r in geometry if r["split"]=="train"]
    masks=[r["mask"] for r in prior if r["family"]=="present_gen"]
    assert (len(train),len(masks))==(127,24)
    for book in ("GEN","EXO"):
        rank=sorted(ALPHABET,key=lambda c:keyed(seed,book,"alphabet",c))
        rename=dict(zip(rank,ALPHABET,strict=True))
        block=keyed(seed,book,"opaque-block").hex()
        phases["oracle"][block]={s:c for c,s in rename.items()}

        def generate(clear, family, row, wrong=False):
            table=TABLE["iii" if wrong else "iv"]
            return "".join(rename[table[index(seed,len(table),book,"column",family,row,j)][ALPHABET.index(c)]]
                           for j,c in enumerate(clear))

        fitting=choose(seed,options["fit"],used,train,book,"fit")
        fit_bodies=[p.body for p in fitting]
        fit_lines=[]
        for i,(p,m) in enumerate(zip(fitting,train,strict=True)):
            mask=m["mask"]
            assert len(p.body)>=len(mask)
            offset=index(seed,len(p.body)-len(mask)+1,book,"offset","fit",i)
            signs=generate(p.body[offset:offset+len(mask)],"fit",i)
            fit_lines.append([s if ok=="1" else None for s,ok in zip(signs,mask,strict=True)])
        phases["train"][block]=fit_lines
        for name in ("prefix","future","truth"):
            phases[name][block]={}
        for kind in ("present","absent","wrong","artificial"):
            selected=([None]*24 if kind=="artificial" else
                      choose(seed,options["LEV" if kind=="absent" else book],used,masks,book,kind))
            for i,(p,mask) in enumerate(zip(selected,masks,strict=True)):
                length=len(mask["mask"])
                if p is None:
                    rng=random.Random(int.from_bytes(keyed(seed,book,kind,"chain",i),"big"))
                    clear="ar"
                    while len(clear)<length:
                        a,b=map(ALPHABET.index,clear[-2:])
                        clear+=rng.choices(ALPHABET,weights=markov[a,b],k=1)[0]
                    clear=clear[:length]
                    offset=0
                else:
                    assert len(p.body)>=length
                    offset=index(seed,len(p.body)-length+1,book,"offset",kind,i)
                    clear=p.body[offset:offset+length]
                signs=generate(clear,kind,i,wrong=kind=="wrong")
                start,n=mask["start"],mask["length"]
                end=start+n
                cut=start+max(0,n-3)
                raw=clear[start:end]
                offer=keyed(seed,book,"opaque-offer",kind,i).hex()
                phases["prefix"][block][offer]=dict(prefix=signs[start:cut],future_slots=end-cut)
                phases["future"][block][offer]=signs[cut:end]
                address=p.witness+"/"+p.address if p else None
                location=(p.witness,address,offset+start) if p else None
                phases["truth"][block][offer]=dict(book=book,kind=kind,address=address,
                            location=list(location) if location else None, plaintext_stretch=raw,
                            flags=overlap_flags(raw,reference_works,fit_bodies,catalog,location),
                            truth=clear[cut:end],spans=sorted(spans(p.words,offset+cut,end-cut)) if p else [])
    return phases
