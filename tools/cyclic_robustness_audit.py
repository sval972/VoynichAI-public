"""Independent class-cost proof by earliest match at each possible initial phase."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path

from tools.audit_cyclic_exception_cost import verify_construction
from tools.cyclic_robustness import save, stamp


def integral(x):
    return type(x) is int and x >= 0


def alternatives(rows, ghost, pulse):
    letters = sorted(set().union(*(set(s) for s in rows))) if rows else []
    lookup = {c:i for i,c in enumerate(letters)}
    # Preserve each original reset. Empty spans do not contribute.
    streams = [bytes(lookup[c] for c in row) for row in rows if row]
    for size in range(1 if ghost else 2,4):
        for g in combinations(range(len(letters)),size):
            pulse()
            mask = bytes(set(range(len(letters)))-set(g))
            projections = Counter(seq.translate(None,mask) for seq in streams)
            mass = sum(len(seq)*freq for seq,freq in projections.items())
            if size == 1:
                # A second traversal requires an unobserved sign.
                kept = sum(freq for seq,freq in projections.items() if seq)
                yield g, mass-kept, kept
                continue
            for suffix in permutations(g[1:]):
                order = (g[0],)+suffix
                retained = 0
                for seq,freq in projections.items():
                    best=0
                    for start in range(size):
                        index, count = start, 0
                        for c in seq:
                            if c == order[index]:
                                count+=1
                                index=(index+1)%size
                        best=max(best,count)
                    retained += freq*best
                yield g, mass-retained, retained


def audit(rows, ghost, directory, pulse=lambda:None):
    directory=Path(directory)
    binding=stamp(rows,ghost)
    n=sum(len(row) for row in rows)
    goal=(n+1)//2
    checked={}
    def read(name):
        blob=(directory/(name+".json")).read_bytes()
        record=json.loads(blob)
        if record.get("binding")!=binding:
            raise ValueError("source/scope substitution")
        checked[name]=sha256(blob).hexdigest()
        return record
    def checkpoint():
        result["verified_sha256"]=dict(checked)
        old_path=directory/"verified.json"
        if old_path.exists():
            old=json.loads(old_path.read_bytes())
            if old["binding"]!=binding or any(
                sha256((directory/(key+".json")).read_bytes()).hexdigest()!=value
                for key,value in old["verified_sha256"].items()):
                raise ValueError("prior audited evidence changed")
            if (not old["verified_sha256"].keys()<=checked.keys()
                    or old["lower"]>result["lower"]
                    or old["upper"] is not None and (result["upper"] is None or result["upper"]>old["upper"])
                    or old["impossible"] and not result["impossible"]
                    or old["certified_options"]>result["certified_options"]):
                return
        save(directory/"verified.json",result)
    base=read("base")
    if base!={"binding":binding,"n":n,"target":goal} or not all(integral(base[k]) for k in ("n","target")):
        raise ValueError("incorrect initial checkpoint")
    result=dict(binding=binding,n=n,target=goal,lower=0,upper=None,impossible=False,certified_options=0)
    checkpoint()
    pulse()
    if (directory/"upper.json").exists():
        upper=read("upper")["witness"]
        value,_=verify_construction(rows,upper,invisible=ghost)
        result["upper"]=value
        checkpoint()
    pulse()
    proofs=[]
    proof_hashes={}
    for name in ("lower","impossible"):
        if not (directory/(name+".json")).exists():
            continue
        proof=read(name)
        proof_hashes[name]=checked.pop(name)
        prices=proof["prices"]
        if (len(prices)!=len(set("".join(rows))) or not all(map(integral,prices))
                or not integral(proof["u"]) or proof["u"]<=0 or not integral(proof["scale"])):
            raise ValueError("invalid integer price certificate")
        if name=="impossible":
            if proof["u"]!=1 or proof["scale"]!=0 or sum(prices)>=goal:
                raise ValueError("retention ceiling does not exclude the target")
        else:
            if not integral(proof["lower"]) or not proof["scale"] or proof["lower"]!=(
                    proof["u"]*goal-sum(prices)+proof["scale"]-1)//proof["scale"]:
                raise ValueError("claimed deletion bound does not follow from certificate")
        proofs.append((name,proof))
    count=0
    # Always enumerate, even when a zero bound suffices, for the recorded option count.
    for g,cost,kept in alternatives(rows,ghost,pulse):
        count+=1
        for _,proof in proofs:
            if proof["scale"]*cost + sum(proof["prices"][j] for j in g)<proof["u"]*kept:
                raise ValueError("an ordered option violates the integer price inequality")
    for name,proof in proofs:
        if name=="impossible":
            result["impossible"]=True
            result["max_retained_upper"]=sum(proof["prices"])
        else:
            result["lower"]=proof["lower"]
            if result["lower"] > n-goal:
                result["impossible"]=True
    if result["upper"] is not None and (result["impossible"] or result["upper"]<result["lower"]):
        raise ValueError("inconsistent bounds")
    checked.update(proof_hashes)
    result["certified_options"]=count
    checkpoint()
    return result
