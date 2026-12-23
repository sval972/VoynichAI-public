"""Only per-page counts from the published December 3 summary. Never emit page keys."""
from collections import Counter
from hashlib import sha1
from itertools import product
import json
from math import comb
import subprocess


def summary():
    blob = "ed747a1fd9afd5274ed3ee867167603e6ad8f4fb"
    raw = subprocess.check_output(["git","--no-replace-objects","--no-lazy-fetch",
                                   "cat-file","blob",blob], stderr=subprocess.DEVNULL)
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
    records = json.loads(raw)
    return {w:list(records[w]["per_page"].values()) for w in ("IT","ZL")}


def limits(t):
    n = 3*t
    # t disjoint triples have paragraph occupancy (2,1) each.
    w = comb(2*t,2)+comb(t,2)
    m = comb(n,2)
    return Counter(triples=t, sites=n, active=int(t>0), multi=int(t>=2),
                   visible_pairs=m, within=w, cross=m-t, packed=n//2,
                   twice_expected_same=m+w, twice_expected_saved=2*n-3*bool(t))


def check():
    # Maxima of incidence ceilings, ignoring geometry and family matching.
    for t in (1,2,3):
        choices = list((p,q) for p,q in product(range(2*t),repeat=2) if p!=q)
        bounds = limits(t)
        vals = set()
        for assignment in product(choices,repeat=t):
            ns = Counter(k for p,q in assignment for k in (p,p,q))
            within = sum(v*(v-1)//2 for v in ns.values())
            m = sum(x*y for i,x in ns.items() for j,y in ns.items() if i<j)
            packed = sum(v//2 for v in ns.values())
            vals.add((within,m,packed,2*within+m))
        for i,k in enumerate(("within","cross","packed","twice_expected_same")):
            assert max(v[i] for v in vals)==bounds[k]


if __name__=="__main__":
    check()
    counts = summary()
    for w,expected in (("IT",(86,64,472)),("ZL",(65,40,128))):
        sizes = counts[w]
        assert all(type(t) is int and t>=0 for t in sizes)
        assert (len(sizes),sum(t>0 for t in sizes),sum(sizes))==expected
        result = sum((limits(t) for t in sizes), Counter())
        assert result["packed"]==(3*sum(sizes)-sum(t%2 for t in sizes))//2
        assert result["visible_pairs"]==(9*sum(t*t for t in sizes)-3*sum(sizes))//2
        print(w,dict(result), "odd",sum(t%2 for t in sizes))
