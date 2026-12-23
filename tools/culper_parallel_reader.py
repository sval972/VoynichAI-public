"""Pure historical reader. Input contains anonymous handles only."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys


def segment(slots,words,visible):
    # Each clause is independently located. A span budget is supplied for the
    # letter cipher, fused clear words and punctuation-level copy variants.
    # A vocabulary code can cover one to three orthographic words, including names.
    @lru_cache(None)
    def visit(i,j):
        if i==len(slots):
            return {()} if j==len(words) else set()
        kind,handle,low,high,exception=slots[i]
        paths=set()
        for k in range(low,min(high,len(words)-j)+1):
            span=tuple(words[j:j+k])
            if visible and kind=="clear" and not exception and span!=(handle,):continue
            addition=((handle,span),) if kind=="code" and not exception else ()
            for tail in visit(i+1,j+k):
                paths.add(addition+tail)
        return paths
    return visit(0,0)


def solutions(clauses,visible):
    local=[segment(*record,visible) for record in clauses]
    if not all(local):return None,[len(x) for x in local]
    # A form can occur with different inflection or with a copyist's error.
    # Within a clause every tuple must be jointly achievable. Across clauses
    # we allow different renderings and retain that complete factored product.
    domains={}
    for paths in local:
        for path in paths:
            for h,span in path:domains.setdefault(h,set()).add(span)
    return {k:sorted(v) for k,v in sorted(domains.items())},[len(x) for x in local]


def main(src,out):
    packet=json.loads(Path(src).read_bytes())
    answers={}
    for name,clauses in packet.items():
        answers[name]={}
        for mode,visible in (("with_flanks",True),("order_only",False)):
            dom,counts=solutions(clauses,visible)
            answers[name][mode]=dict(domains=dom,local_tuple_counts=counts)
    payload=(json.dumps(answers,sort_keys=True,separators=(",",":"))+"\n").encode()
    p=Path(out)
    if p.exists():assert p.read_bytes()==payload
    else:p.write_bytes(payload)
    print(sha256(payload).hexdigest())


if __name__=="__main__":
    if len(sys.argv)==3:main(*sys.argv[1:])
    else:
        s=[("code","x",1,2,False),("clear","a",1,2,True)]
        assert len(segment(s,["b","c","d"],True))==2
        assert not segment([("clear","a",1,1,False)],["b"],True)
