"""Strict E2389 certificate verification and order implications."""
from collections import Counter
from hashlib import sha256
import json
from tools.check_three_stock import replay


def digest(data):
    return sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()


def binding(name,counts):
    unit=name.rsplit("_",1)[1] if "_" in name else "literal"
    return dict(panel=name,unit=unit,types_sha256=digest(canonical(sorted(counts))),
                counts_sha256=digest(canonical(sorted(counts.items()))))


def strict(c,name,counts):
    assert __debug__ and type(name) is str and c["binding"]==binding(name,counts)
    assert type(c["words"]) is list and c["words"]==sorted(counts) and all(type(w) is str and w for w in counts)
    assert c["counts"]==[counts[w] for w in c["words"]] and all(type(n) is int and n>0 for n in c["counts"])
    assert type(c["upper"]) is int and c["upper"]>0
    assert len(c["stocks"])==3 and all(type(stock) is list and all(type(p) is str for p in stock)
                                      and len(set(stock))==len(stock) for stock in c["stocks"])
    assert all(type(cut) in (tuple,list) and len(cut)==3 and all(type(p) is str for p in cut) for cut in c["cuts"])
    errors={0,1,(len(counts)+49)//50}
    assert set(c["lower"])==set(map(str,errors)) and set(c["prices"])<=set(c["lower"])
    for drop in errors:
        value=c["lower"][str(drop)]
        assert type(value) is int and (value>=1 if drop<len(counts) else value==0)
    for rows in c["prices"].values():
        seen=set()
        for word,role,piece,charge in rows:
            assert type(word) is str and word in counts and type(role) is int and 0<=role<3
            assert type(piece) is str and type(charge) is int and charge>=0
            assert (word.startswith(piece),piece in word,word.endswith(piece))[role]
            assert (word,role,piece) not in seen
            seen.add((word,role,piece))
    return replay(c)


def expansion(word):
    alphabet={"C":"ch","S":"sh","K":"ckh","T":"cth","P":"cph","F":"cfh"}
    return "".join(alphabet.get(v,v) for v in word)


def relations(panels):
    """Return A <= B edges after checking the free cover map B -> A."""
    edges=[]
    for view in ("agreed","IT","ZL"):
        a,b=view+"_raw",view+"_compound"
        image={expansion(w):n for w,n in panels[b].items()}
        assert len(image)==len(panels[b]) and image==dict(panels[a])
        edges.append((a,b))
    for unit in ("raw","compound"):
        a="agreed_"+unit
        for view in ("IT","ZL"):
            b=view+"_"+unit
            assert all(n<=panels[b].get(w,0) for w,n in panels[a].items())
            edges.append((a,b))
    return edges


def classify(lo,hi):
    assert 0<=lo<=hi
    return "excludes" if lo>44 else "sufficient capacity" if hi<=44 else "unresolved"


def tighten(certs,panels):
    for name,c in certs.items():
        strict(c,name,panels[name])
    edges=relations(panels)
    # Reflexive transitive closure of the monotonicity inequalities.
    reach={(a,a) for a in certs}|set(edges)
    while True:
        nxt=reach|{(a,d) for a,b in reach for c,d in reach if b==c}
        if nxt==reach:break
        reach=nxt
    out={}
    for name,c in certs.items():
        out[name]={}
        for delta,lo in c["lower"].items():
            lower=[(value,src,int(e)) for src,dst in reach if dst==name
                   for e,value in certs[src]["lower"].items() if int(e)>=int(delta)]
            # Every constructive certificate covers all types, so it is also
            # valid after any permitted number of deletions.
            upper=min((certs[dst]["upper"],dst) for src,dst in reach if src==name)
            l=max(lower)
            out[name][delta]=dict(direct=[lo,c["upper"]],closed=[l[0],upper[0]],
                lower_source=[l[1],l[2]],upper_source=upper[1],decision=classify(l[0],upper[0]))
    return out
