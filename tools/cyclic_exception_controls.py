"""Fixed external benchmark. Native frame, masks and transitions are never loaded."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
from time import monotonic
from tools.cyclic_exception_cost import fixed, envelope
from tools.audit_cyclic_exception_cost import exhaustive_cost

OUT=Path("results/preparation/20261203_cyclic_exceptions")


def alternate(rows, order):
    total = retained = 0
    for row in rows:
        seq=[c for c in row if c in order]
        total += len(seq)
        # For a specified start, accepting the earliest admissible sign leaves
        # at least as much suffix available as accepting any later instance.
        sizes=[]
        for start in range(len(order)):
            count=0
            for c in seq:
                if c==order[(start+count)%len(order)]:
                    count+=1
            sizes.append(count)
        retained+=max(sizes)
    return total-retained,retained


def tiny_checks():
    for seq in product("abc",repeat=4):
        for split in (1,3):
            rows=["".join(seq[:split]),"".join(seq[split:])]
            for o in (("a","b"),("a","b","c"),("a","c","b"),("a",None)):
                assert fixed(rows,o)[:2]==alternate(rows,o)
            for ghost in (False,True):
                oracle=exhaustive_cost(rows,invisible=ghost)
                result=envelope(rows,ghost)
                assert oracle["cost"]==result.get("upper")
    for seq in product("abc",repeat=6):
        seq="".join(seq)
        proj=[c for c in seq if c in "ab"]
        runs=sum(i==0 or c!=proj[i-1] for i,c in enumerate(proj))
        assert fixed([seq],"ab")[1]==runs
        for order in ("abc","acb"):
            brute=max(len(sub) for k in range(7) for sub in combinations(seq,k)
                      if "".join(sub) in order*3)
            assert fixed([seq],order)[1]==brute


def inputs():
    from tools.forward_column_controls import words
    from tools.cross_pair_cycle import make
    p=Path("literature/sources/cycle_triplet/Ciphers.java.txt")
    assert sha256(p.read_bytes()).hexdigest()=="a81707a21f3caefa98f14fa2f5a4d00f7e88eb0f7bbce7c43cb3223e951aab13"
    raw=p.read_text(encoding="utf8")
    cipher=json.loads(re.search(r'new Cipher\("Z408: Zodiac killer.s solved 408 cipher",("(?:\\.|[^"\\])*")',raw)[1])[:390]
    plain=re.search(r'String Z408_SOLUTION = "([a-z]+)"',raw)[1][:390]
    order="ZpW+6NE"
    assert [i for i,c in enumerate(cipher) if c in order]==[i for i,c in enumerate(plain) if c=="e"]
    def grid(s):return [s[i:i+17] for i in range(0,len(s),17)]
    yield "z408_e_pooled",["".join(c for c in cipher if c in order)],order
    yield "z408_e_print_rows",["".join(c for c in row if c in order) for row in grid(cipher)],order
    yield "z408_all_print_rows",grid(cipher),None
    # Same 390-observation exposure and same cut lengths for every control below.
    latin=words("Caesar")[:240]
    text="".join(latin)[:390]
    assert len(text)==390
    yield "ordinary_caesar",grid(text),None
    # Reuse the previously exercised chunk-shuffle / copy code, with historical
    # words only and an external 17-column cut AFTER rendering.
    latent={"historical":[[latin[i:i+12] for i in range(0,len(latin),12)]]}
    letters=sorted(set("".join(latin)))
    ids={c:ord(c) for c in letters}
    for mode in ("cycle","pair2","pair3","copy"):
        data=make(latent,letters,"e",ids,list(map(ord,"XYZ")),1703,mode)["historical"][0]
        body="".join(chr(v) for line in data for word in line for v in word)[:390]
        assert len(body)==390
        yield "historical_"+mode,grid(body),"XYZ" if mode!="copy" else None
    yield "planted_all",grid("abc"*130),"abc"
    yield "copied_identical_phrase",grid(("abcabc"*65)),"abc"
    yield "detectable_insertion",["abccabc"],"abc"
    yield "free_insertion",["abzab"],"ab"


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    private=Path("downloads/cyclic_exceptions_20261203")
    private.mkdir(exist_ok=True)
    (private/".gitignore").write_text("*\n!.gitignore\n")
    results=[]
    for name,rows,order in inputs():
        started=monotonic()
        result=envelope(rows,True)
        proof={}
        for key in ("dual","witness"):
            proof[key]=result.pop(key,None)
        if "lower" in result and proof["dual"]:
            dual=proof["dual"]
            alphabet=sorted(set("".join(rows)))
            for size in (1,2,3):
                for subset in combinations(alphabet,size):
                    orders=[(*subset,None)] if size==1 else [subset]
                    if size==3: orders.append((subset[0],subset[2],subset[1]))
                    for o in orders:
                        d,r=alternate(rows,o)
                        assert dual["scale"]*d>=dual["u"]*r-sum(dual["prices"][c] for c in subset)
            assert (dual["u"]*result["target"]-sum(dual["prices"].values())+59)//60==result["lower"]
        if order:
            d,r=fixed(rows,order)[:2]
            assert (d,r)==alternate(rows,order)
            result["known_order"]=dict(eligible=d+r,deleted=d,retained=r,half_attained=r>=result["target"])
        encoded=json.dumps(proof,sort_keys=True).encode()
        (private/(name+".json")).write_bytes(encoded)
        result.update(name=name,stretches=len(rows),proof_sha256=sha256(encoded).hexdigest(),
                      seconds=round(monotonic()-started,3))
        results.append(result)
        print(name,result.get("lower"),result.get("upper"),result["seconds"],flush=True)
    (OUT/"external.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__ == "__main__":
    tiny_checks()
    run()
