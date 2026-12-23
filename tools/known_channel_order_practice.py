"""One supplied-channel practice. The scorer receives one anonymous tape at a time."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import hmac
import json
import math
from pathlib import Path
import random
from statistics import mean
import string
import sys

from tools.known_channel_order_roles import OUT, bible
from tools.monitored_study_pass import run


EXT = {"e": "s", "i": "n", "a": "t"}
ALPHABET = string.ascii_lowercase + "|$"
TOL = 1e-12


class Model:
    def __init__(self, tapes):
        self.units = Counter()
        self.pairs = defaultdict(Counter)
        self.triples = defaultdict(Counter)
        for tape in tapes:
            a = b = "^"
            for c in tape + "$":
                assert c in ALPHABET
                self.units[c] += 1
                self.pairs[b][c] += 1
                self.triples[a, b][c] += 1
                a, b = b, c

    @lru_cache(maxsize=100000)
    def prob(self, a, b, c, order=2):
        p = (self.units[c] + 1) / (self.units.total() + len(ALPHABET))
        if order == 0:
            return p
        row = self.pairs.get(b, {})
        p = (row.get(c, 0) + 4*p) / (sum(row.values()) + 4)
        if order == 1:
            return p
        row = self.triples.get((a,b), {})
        return (row.get(c, 0) + 8*p) / (sum(row.values()) + 8)


def marginal(model, tape, order=2):
    """Log2 of the complete sign tape. A pending suffix sign has probability one."""
    states = {("^", "^", ""): 1.0}
    total = 0.0
    for x in tape:
        following = defaultdict(float)
        for (a, b, pending), q in states.items():
            if pending:
                if x == pending:
                    following[a,b,""] += q
                continue
            mass = q * model.prob(a,b,x,order)
            if x in EXT:
                mass /= 2
                following[b,x,EXT[x]] += mass
            following[b,x,""] += mass
        scale = math.fsum(following.values())
        total += math.log2(scale)
        states = {key: v/scale for key,v in following.items()}
    return total + math.log2(math.fsum(q*model.prob(a,b,"$",order)
                                      for (a,b,pending),q in states.items() if not pending))


def direct(model, tape):
    context = "^^" + tape + "$"
    return math.fsum(math.log2(model.prob(*context[i:i+3])) for i in range(len(tape)+1))


def fixtures():
    model = Model(["et|in","a|tes","in"])
    def enumerate_complete(tape, prefix="^^", weight=1.0):
        if not tape:
            return weight * model.prob(*prefix[-2:], "$")
        c = tape[0]
        factor = model.prob(*prefix[-2:], c) / (2 if c in EXT else 1)
        mass = enumerate_complete(tape[1:], prefix+c, weight*factor)
        if c in EXT and tape.startswith(c+EXT[c]):
            mass += enumerate_complete(tape[2:], prefix+c, weight*factor)
        return mass
    for tape in ("","at","es","in","es|at","inesat","a|e","tt"):
        assert abs(math.log2(enumerate_complete(tape))-marginal(model,tape)) < TOL
    for history in ("^^","^e","at","zz"):
        assert abs(math.fsum(model.prob(*history,c) for c in ALPHABET)-1) < TOL
    other = Model(["et|a|e|in","a|es|it|tes"])
    twin = Model(["et|e|a|in","a|it|es|tes"])
    assert other.units == twin.units and other.pairs == twin.pairs
    assert other.triples != twin.triples
    assert marginal(twin,"es|in",0) == marginal(other,"es|in",0)


def practice():
    fixtures()
    seed = Path("tmp/known_channel_order_private/seed.bin").read_bytes()
    assert sha256(seed).hexdigest() == (OUT/"seed_sha256.txt").read_text().strip()
    def rng(tag, ident):
        message = json.dumps([tag,ident],separators=(",",":")).encode()
        return random.Random(hmac.digest(seed,message,"sha256"))
    def shuffled(words,tag,ident):
        middle = words[1:-1]
        rng(tag,ident).shuffle(middle)
        return [words[0], *middle, words[-1]]
    def realize(words,ident):
        source = rng("emissions",ident)
        return ["".join(c+(EXT[c] if c in EXT and source.getrandbits(1) else "") for c in w)
                for w in words]
    ids = json.loads((OUT/"practice_ids.json").read_bytes())
    wanted = {ident for rows in ids.values() for ident in rows}
    words = {ident:[r["outputs"]["LA_EXPANDED"] for r in row]
             for book in ("GEN","EXO") for ident,row in bible(book) if ident in wanted}
    assert len(wanted) == sum(map(len,ids.values())) == len(words)
    plain = Model(["|".join(words[i]) for i in ids["reference"]])
    twin = Model(["|".join(shuffled(words[i],"training shuffle",i)) for i in ids["reference"]])
    target = Model(["|".join(realize(words[i],i)) for i in ids["target"]])
    assert plain.units == twin.units and plain.pairs == twin.pairs
    assert plain.triples != twin.triples
    def score(tape):
        assert marginal(plain,tape,0) == marginal(twin,tape,0)
        return [p/(len(tape)+1) for p in
                (marginal(plain,tape), marginal(twin,tape), direct(target,tape))]
    def counts(tape):
        wrapped = "^"+tape+"$"
        return len(tape), Counter(tape), Counter(zip(wrapped,wrapped[1:])), Counter(tape.split("|"))
    rows = []
    for role, members in ids.items():
        if role in ("reference","target"):
            continue
        for ident in members:
            realized = realize(words[ident],ident)
            actual = "|".join(realized)
            left = actual if role.startswith("present") else "|".join(shuffled(realized,"wrong1",ident))
            right = "|".join(shuffled(realized,"wrong2",ident))
            assert counts(actual) == counts(left) == counts(right)
            order = [0,1]
            rng("presentation",ident).shuffle(order)
            tapes = [left,right]
            grades = {k:score(tapes[k]) for k in order}
            rows.append(dict(role=role, left=grades[0],right=grades[1], collision=left==right,
                             chance_actual=[left==actual,right==actual]))
    names = ["reference","shuffled_reference","target_only"]
    summary = {}
    for j,name in enumerate(names):
        def gap(r):
            return r["left"][j]-r["right"][j]
        cal = sorted(abs(gap(r)) for r in rows if r["role"]=="threshold")
        cut = cal[math.ceil(.95*len(cal))-1]
        decisions = {}
        for role in ("present","absent"):
            rs = [r for r in rows if r["role"].startswith(role)]
            ds = [gap(r) for r in rs]
            decisions[role] = dict(n=len(rs), left=sum(d>max(cut,TOL) for d in ds),
                                   right=sum(-d>max(cut,TOL) for d in ds),
                                   abstain=sum(abs(d)<=max(cut,TOL) for d in ds),
                                   exact_ties=ds.count(0.0), effective_ties=sum(abs(d)<=TOL for d in ds),
                                   mean_gap=mean(ds), collisions=sum(r["collision"] for r in rs),
                                   shuffled_actual=sum(sum(r["chance_actual"]) for r in rs)-
                                   (len(rs) if role=="present" else 0))
        summary[name] = dict(cutoff=cut,decisions=decisions)
    blocks = []
    for i in range(5):
        selected = [r for r in rows if r["role"]=="present"+str(i)]
        blocks.append([mean(r["left"][0]-r["left"][j] for r in selected) for j in (1,2)])
    mean_gains = list(map(mean,zip(*blocks)))
    min_omit = [min(mean(v[j] for i,v in enumerate(blocks) if i!=k) for k in range(5)) for j in range(2)]
    present = summary["reference"]["decisions"]["present"]
    absent = summary["reference"]["decisions"]["absent"]
    passed = (min(mean_gains+min_omit)>0 and present["mean_gap"]>0 and present["left"]>present["right"]
              and absent["n"]-absent["abstain"]<=2)
    result = dict(rows=rows,summary=summary,block_gains=blocks,mean_gains=mean_gains,
                  min_omit=min_omit,pass_practice=passed,training_rows=len(ids["reference"]),
                  exact_uni_bi_invariance=True,unit="bits per observed sign including END")
    assert len(json.dumps(result)) < 4*1024**2
    return result


if __name__ == "__main__":
    if sys.argv[1:] == ["fixtures"]:
        fixtures()
    elif sys.argv[1:] == ["practice"]:
        run(OUT,"practice",practice,cpu_cap=90)
    else:
        raise SystemExit("choose fixtures or practice")
