"""Frozen width-only enrollment and the new cipher construction."""
import hashlib
import hmac
from random import Random
from tools import phase1_lock_calibration as c

RID="phase1-disjoint-passage-methods-r01"
WIDTHS=[480,144,144]
LEDGER_HASH="5ea98a1970b1e7ea9d2532780cca24503e9171396717ff37bd07672e6c802bfb"


def select(rows,author):
    order=sorted(rows,key=lambda tri:c.key([author,tri]))
    assert len({c.key(t) for t in order})==len(order)
    used={n for tri in order[:4] for n,_,_ in tri}
    eligible=[]
    for triple in order:
        assert [r-l for _,l,r in triple]==WIDTHS
        assert all(type(v) is int and v>=0 for segment in triple for v in segment)
        for i,(n,l,r) in enumerate(triple):
            assert all(k!=n or y<=l or r<=x for k,x,y in triple[:i])
        ps={p for p,_,_ in triple}
        if used.isdisjoint(ps):
            eligible.append(triple)
            used.update(ps)
    if len(eligible)<4:raise ValueError("insufficient paragraph-disjoint triples")
    return eligible[:4],len(eligible)


def census():
    assert hashlib.sha256(c.LEDGER.read_bytes()).hexdigest()==LEDGER_HASH
    ledger=c.load(c.LEDGER)
    rows={a:select(ledger[a]["triples"],a) for a in c.HELD}
    addresses={a:item[0] for a,item in rows.items()}
    return addresses,dict(available={a:item[1] for a,item in rows.items()},
                          cohort_sha256=c.key(addresses),ledger_sha256=LEDGER_HASH)


def study_seed(packet_digest,token):
    assert len(packet_digest)==64 and bytes.fromhex(packet_digest).hex()==packet_digest
    assert isinstance(token,str) and token
    return hashlib.sha256(c.bytesof(["VoynichAI/disjoint-passage/seed/v1",RID,packet_digest,token])).digest()


def check_overlap(parts):
    owners={}
    for author,triples in parts.items():
        for tri in triples:
            assert list(map(len,tri))==WIDTHS
            for segment in tri:
                assert segment.isascii() and segment.isalpha() and segment.islower()
                for i in range(len(segment)-19):
                    piece=segment[i:i+20]
                    if owners.setdefault(piece,author)!=author:
                        raise ValueError("cross-author overlap; close without replacement")


def make_books(parts,authors,seed):
    books={name:{} for name in ("prefix","first","second","grade_key")}
    for author,lang in authors.items():
        assert len(parts[author])==4
        for i,tri in enumerate(parts[author]):
            modes=["outside"] if lang=="I" else ["full","correct_only","wrong_only","switched"]+(["shuffled"] if i<2 else [])
            for mode in modes:
                k=hmac.digest(seed,c.bytesof([author,i,mode]),"sha256")
                handle=hmac.digest(k,b"id","sha256").hex()[:24]
                assert handle not in books["prefix"]
                rng=Random(hmac.digest(k,b"cipher","sha256"))
                alpha=list(range(26))
                rng.shuffle(alpha)
                switch=list(range(26))
                if mode=="switched":
                    while any(j==v for j,v in enumerate(switch)):rng.shuffle(switch)
                out=[]
                for j,segment in enumerate(tri):
                    plain=[ord(x)-97 for x in segment]
                    if mode=="shuffled":rng.shuffle(plain)
                    out.append([switch[alpha[x]] if j else alpha[x] for x in plain])
                menu=[m for m in c.MODEL if (mode!="wrong_only" or m!=lang) and (mode!="correct_only" or m==lang)]
                rng.shuffle(menu)
                for field,val in zip(books,([menu,out[0]],out[1],out[2],[author,i,mode,lang,plain]),strict=True):
                    books[field][handle]=val
    return books
