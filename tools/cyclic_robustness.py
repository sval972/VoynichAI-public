"""Source-agnostic producer. One Unicode code point per opaque, atomic sign.

A stretch is a list position, never an inferred reset. Durable certificates use
the unmodified coordinate pair (input stretch index, original offset there).
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path

from tools.cyclic_exception_cost import fixed


def raw(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


def save(path, value):
    material = raw(value)
    if len(material) > 3 * 1024**2:
        raise StageCap("single checkpoint exceeds 3 MiB")
    if sum(p.stat().st_size for p in path.parent.iterdir() if p.is_file())+len(material)>12*1024**2:
        raise StageCap("12 MiB working panel cap")
    tmp = path.with_suffix(".pending")
    with tmp.open("wb") as stream:
        stream.write(material)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(tmp, path)


class StageCap(Exception):
    pass


def stamp(rows, ghost):
    return sha256(raw([rows, ghost])).hexdigest()


def all_options(rows, ghost, pulse):
    """Group identical projected spans; each orientation uses longest-subsequence DP."""
    alphabet = sorted(set("".join(rows)))
    n = len(alphabet)
    if n > 255:
        raise ValueError("byte indexing supports at most 255 observed symbols")
    code = {v:i for i,v in enumerate(alphabet)}
    streams = [bytes(code[c] for c in row) for row in rows]
    stock = tuple(range(n))
    records = []
    for size in (1,2,3):
        if size == 1 and not ghost:
            continue
        for members in combinations(stock,size):
            pulse()
            drop = bytes(i for i in stock if i not in members)
            hist = Counter(s.translate(None,drop) for s in streams)
            mass = sum(len(s)*f for s,f in hist.items())
            orders = [members + (None,)] if size == 1 else [members]
            if size == 3:
                orders.append((members[0],members[2],members[1]))
            for order in orders:
                if size == 1:
                    kept = len(rows)-hist[b""]
                else:
                    pred = {x:order[j-1] for j,x in enumerate(order)}
                    kept = 0
                    for s, f in hist.items():
                        best = dict.fromkeys(members,0)
                        for c in s:
                            best[c] = max(best[c],best[pred[c]]+1)
                        kept += f * max(best.values())
                records.append((members, order, mass-kept, kept))
    return alphabet, records


def prices(options, n, u, scale):
    """Feasible nonnegative integral prices, then one coordinate minimization pass."""
    p = [0]*n
    demand = [(group, max(0,u*r-scale*d)) for group,_,d,r in options]
    by_symbol = [[] for _ in p]
    for group, required in demand:
        share = -(-required//len(group))
        for j in group:
            p[j]=max(p[j],share)
            by_symbol[j].append((group,required))
    for j, incident in enumerate(by_symbol):
        p[j] = max([0] + [v - sum(p[t] for t in g if t!=j) for g,v in incident])
    return p


def make_upper(rows, alphabet, options, goal, chosen):
    cycles, deleted, retained = [], [], 0
    for i in chosen:
        _, order, expected_d, expected_r = options[i]
        signs = tuple(None if j is None else alphabet[j] for j in order)
        d,r,offsets,phase = fixed(rows,signs,True)
        if (d,r)!=(expected_d,expected_r):
            raise ValueError("constructive replay disagrees with option cost")
        deleted.extend(offsets)
        retained += r
        cycles.append(dict(order=signs, phase=phase))
    return dict(original_n=sum(map(len,rows)),required=goal,retained=retained,
                cost=len(deleted),deleted=sorted(deleted),cycles=cycles)


def produce(rows, ghost, directory, pulse=lambda:None):
    directory = Path(directory)
    if any(directory.glob("*.json")) or any(directory.glob("*.pending")):
        raise ValueError("producer directory has prior evidence; verify preserved partials instead")
    identity = stamp(rows,ghost)
    n = sum(map(len,rows))
    target = (n+1)//2
    save(directory/"base.json",dict(binding=identity,n=n,target=target))
    alphabet, records = all_options(rows,ghost,pulse)
    # Emit a witness as soon as one improves U. All intermediates are independently replayable.
    upper = None
    for u,s in [(1,128),(1,32),(1,8),(1,2),(1,1),(2,1),(8,1),(128,1)]:
        for divide in (False, True):
            pulse()
            def priority(i):
                members,_,d,r = records[i]
                den = len(members) if divide else 1
                return ((u*r-s*d)*(6//den),r,-i)
            used, chosen, cost, retained = set(), [], 0, 0
            for i in sorted(range(len(records)),key=priority,reverse=True):
                if retained >= target:
                    break
                group,_,d,r = records[i]
                if used.isdisjoint(group):
                    used.update(group)
                    chosen.append(i)
                    cost+=d
                    retained+=r
            if retained >= target and (upper is None or cost < upper):
                witness = make_upper(rows,alphabet,records,target,chosen)
                save(directory/"upper.json",dict(binding=identity,witness=witness))
                upper=cost
    lower = 0
    for u,scale in [(1,0)] + [(u,60) for u in (1,3,6,12,24,40,60,90,120,180,300)]:
        pulse()
        p = prices(records,len(alphabet),u,scale)
        if scale == 0:
            if sum(p)<target:
                save(directory/"impossible.json",dict(binding=identity,prices=p,u=1,scale=0))
                if upper is not None:
                    raise ValueError("infeasible packing contradicts verified construction")
                break
        else:
            lb = -(-(u*target-sum(p))//scale)
            if lb>lower:
                if upper is not None and lb>upper:
                    raise ValueError("contradictory integer bounds")
                save(directory/"lower.json",dict(binding=identity,prices=p,u=u,scale=scale,lower=lb))
                lower=lb
    return dict(options=len(records),observed_types=len(alphabet))
