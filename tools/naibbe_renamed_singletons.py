"""Check the source and released counts. No manuscript input or target-key search."""
import csv
from hashlib import sha256
from itertools import permutations,product
import json
from pathlib import Path


def verified(path,digest):
    raw=Path(path).read_bytes()
    assert sha256(raw).hexdigest()==digest
    return raw


def toy_embeds(words,stock):
    source=sorted(set("".join(words)))
    alphabet=sorted(set("".join(stock)))
    return any(all("".join(m[x] for x in w) in stock for w in words)
               for perm in permutations(alphabet,len(source)) for m in [dict(zip(source,perm))])


def main():
    stock={"u","uv","vw"}
    assert toy_embeds(["a","ab","bc"],stock)
    assert all(toy_embeds([w],stock) for w in ["a","b"])
    assert not toy_embeds(["a","b"],stock) and not toy_embeds(["a","ab","cb"],stock)
    for a,b,c in product(range(1,5),repeat=3):
        rejected=b+c
        assert a+b+c-max(a,b,c)>=min(rejected,a+1)>=min(a,rejected)
    base=Path("data/raw/LR007_naibbe/v2_sources")
    verified(base/"07_naibbe_v2.py","8a28fc7677a9a117ad79e8060b42059eb17069bea58d82ccf7ef1f0747ea06b7")
    raw=verified(base/"10_references__naibbe_tables.csv","4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec")
    rows=dict((r["code"],r["glyphs"]) for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    assert set(rows)=={"_".join(t) for t in product(("unigram","prefix","suffix"),
                         ("alpha","beta1","beta2","beta3","gamma1","gamma2"),"abcdefghilmnopqrstuvxyz")}
    assert all(v and v.isascii() and v.isalpha() for v in rows.values())
    short={k:v for k,v in rows.items() if k.startswith("unigram_") and len(v)==1}
    assert set(short.values())=={"y"}
    counts=json.loads(verified("results/E205/v1/length_summary.json","0f5ebf97364fa25ba3f2729e289405de656fd0cf0bc29346c63cbe22d5fb908f"))
    print(short)
    for witness in ("ZL","IT"):
        r=counts[witness+"_strict-v1"]["1"]["v2"]
        a,b,t,n=(r[k] for k in ("supported_tokens","unparseable_tokens","types","occurrences"))
        assert a+b==n and t>=2 and b>=t-1
        print(witness,n,t,a,b,min(a,b),min(b,a+t-2))


if __name__=="__main__":main()
