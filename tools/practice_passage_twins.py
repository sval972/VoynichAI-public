"""One scope diagnostic on released full-menu practice, with no reader changes."""
from collections import Counter
from itertools import groupby
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from src.statistics.local_typeclass import event_counts
from src.statistics.transition_certificate import euler_order
from tools import phase1_lock_calibration as c
from tools.monitored_study_pass import run


def blocks(raw, keep_order):
    starts = [0]
    if keep_order:
        starts.extend(sorted(raw.index(x) for x in set(raw) if x != raw[0]))
    return zip(starts, starts[1:] + [len(raw)])


def rearrange(raw, keep_order):
    rng = Random(1021137)
    result = []
    for start, end in blocks(raw, keep_order):
        piece = raw[start:end]
        best = piece
        most = 0
        if len(piece) > 2:
            nodes = [chr(65+a) + chr(65+b) for a, b in zip(piece, piece[1:])]
            for _ in range(16):
                order = euler_order(nodes, rng)
                candidate = [ord(nodes[order[0]][0])-65] + [ord(nodes[i][1])-65 for i in order]
                changes = sum(x != y for x, y in zip(piece, candidate, strict=True))
                if changes > most:
                    best, most = candidate, changes
        result.extend(best)
    return result


def grams(seq, n):
    return Counter(zip(*(seq[i:] for i in range(n))))


def compare(a, b, first_seen):
    assert len(a) == len(b) and a[:2] == b[:2] and a[-2:] == b[-2:]
    for n in (1, 2, 3):
        assert grams(a, n) == grams(b, n)
    assert event_counts(a) == event_counts(b)
    if first_seen:
        assert list(dict.fromkeys(a)) == list(dict.fromkeys(b))
    runs = [sum(1 for _ in g) for same, g in groupby(x == y for x, y in zip(a,b)) if same]
    return dict(changed=len(a)-sum(runs), intact_runs=runs,
                fourgram_excess=(grams(a,4)-grams(b,4)).total())


def fixtures():
    unique = list(range(7))  # each bigram has at most one successor, with fixed start
    assert rearrange(unique, True) == unique
    mobile = [0,1,2,0,1,3,0,1] * 7
    assert compare(mobile, rearrange(mobile, True), True)["changed"] > 0


def main():
    fixtures()
    box = c.BOX
    names = {c.key(["query",a,i,"full"])[:24]:[a,i] for a in ("Guizot","Sallust") for i in range(4)}
    def select(name):
        data = c.load(box/(name+".json"))
        return {h:data[h] for h in names}
    prefix, first = select("prefix"), select("first")
    refs = c.load(box/"reference.json")
    frozen_locks, frozen_calls = select("locks"), select("calls")
    models = {m:c.model(t) for m,t in refs.items()}
    rows = {}
    for h,(menu,raw) in prefix.items():
        assert len(raw)==480 and len(first[h])==144 and set(menu)=={"F","L"}
        rows[h] = dict(case=names[h])
    with TemporaryDirectory(dir="tmp") as folder:
        outputs = []
        for twin in (False,True):
            c.BOX = Path(folder)/str(twin)
            p, s = {}, {}
            for h,(menu,raw) in prefix.items():
                v = rearrange(raw,True) if twin else raw
                w = rearrange(first[h],False) if twin else first[h]
                if twin:
                    rows[h].update(prefix=compare(raw,v,True), release=compare(first[h],w,False))
                    assert grams(raw+first[h],3)==grams(v+w,3)
                p[h]=[menu,v]
                s[h]=w
            for name, value in (("prefix",p),("first",s),("reference",refs)):
                c.save(c.BOX/(name+".json"),value)
            c.fit_stage()
            c.release_stage()
            locks = c.load(c.BOX/"locks.json")
            calls = c.load(c.BOX/"calls.json")
            assert locks==frozen_locks and calls==frozen_calls
            strengths = {}
            for h,lock in locks.items():
                strengths[h]={}
                for lang,methods in lock["options"].items():
                    scores=[]
                    for key,fit_score,tie in methods:
                        vals=[]
                        for tape in (p[h][1],s[h]):
                            logits=models[lang][1]
                            total=sum(int(logits[key[a],key[b],key[d]])*k for (a,b,d),k in grams(tape,3).items())
                            value=total/(len(tape)-2)/1e6
                            assert value==c.score(c.np.array(key)[tape],logits)
                            vals.append(value.hex())
                        assert fit_score.hex()==vals[0]
                        scores.append(vals)
                    strengths[h][lang]=scores
                rows[h]["release_calls"]=calls[h]
            outputs.append((locks,calls,strengths))
        assert outputs[0]==outputs[1]
    c.BOX=box
    return dict(rows=list(rows.values()), compared_output_sha256=c.key(outputs[0]),
                score_values=8*2*2*2, fitted_keys=8*2*2, decisions=8*2)


if __name__=="__main__":
    out=Path("results/preparation/phase1/passage_twins")
    out.mkdir(exist_ok=True,parents=True)
    run(out,"practice",main,cpu_cap=120)
