"""Tiny exact verbose cipher. Forward predictive mass and independent complete-path enumeration."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from time import process_time
import json
from pathlib import Path

CODE = {"a": (("x", F(2, 3)), ("xx", F(1, 3))),
        "b": (("x", F(1, 2)), ("y", F(1, 2))),
        "|": (("x", F(1, 4)), ("xy", F(3, 4)))}
ORDERED = "ababba"
SHUFFLED = "aabbba"  # identical word counts and first/last word


def language(text, previous, order):
    counts = Counter(text) if not order else Counter(b for a,b in zip("^"+text,text) if a==previous)
    return {s:F(1+counts[s],2+counts.total()) for s in "ab"}


def transitions(state, text, order):
    n, prev, phase, suffix = state
    if suffix:
        yield suffix[0], (n,prev,phase,suffix[1:]), F(1)
    elif phase == "word":
        for w, p in language(text,prev,order).items():
            for code, q in CODE[w]:
                yield code[0], (n+1,w,"stop",code[1:]), p*q
    else:
        stop = F(1) if n==3 else F(1,3)
        yield "$", None, stop
        if n<3:
            for code,q in CODE["|"]:
                yield code[0], (n,prev,"word",code[1:]), (1-stop)*q


def enumerate_paths(text, order):
    complete = Counter()
    paths = Counter()
    for n in (1,2,3):
        for words in product("ab",repeat=n):
            p = F(2,3)**(n-1) * (F(1,3) if n<3 else 1)
            for prev,w in zip(("^",)+words,words):
                p *= language(text,prev,order)[w]
            for emissions in product(*(CODE[s] for s in "|".join(words))):
                tape = "".join(s for s,_ in emissions)
                prob = p
                for _,q in emissions:
                    prob *= q
                complete[tape] += prob
                paths[tape] += 1
    assert sum(complete.values())==1
    return complete, paths


def check(text, order):
    complete, paths = enumerate_paths(text,order)
    prefix = Counter()
    for seq,p in complete.items():
        for i in range(len(seq)+1):
            prefix[seq[:i]] += p
    frontier = {"":Counter({(0,"^","word",""):F(1)})}
    forecasts = {}
    while frontier:
        later = {}
        for seq,states in frontier.items():
            joint = Counter()
            for state,p in states.items():
                for sign,next_state,prob in transitions(state,text,order):
                    joint[sign] += p*prob
                    if sign!="$":
                        later.setdefault(seq+sign,Counter())[next_state] += p*prob
            assert sum(joint.values()) == prefix[seq] == sum(states.values())
            assert joint["$"] == complete[seq]
            assert all(joint[s]==prefix[seq+s] for s in "xy")
            forecasts[seq] = {s:joint[s]/prefix[seq] for s in "xy$"}
        frontier = later
    assert set(forecasts)==set(prefix)
    return forecasts, complete, paths


def main():
    start = process_time()
    ordered, full, counts = check(ORDERED,1)
    twin, _, _ = check(SHUFFLED,1)
    assert check(ORDERED,0)[0]==check(SHUFFLED,0)[0]
    assert ordered[""]==twin[""] and ordered!=twin
    witness = min((s for s in ordered if ordered[s]!=twin[s]),key=lambda s:(len(s),s))
    data = dict(common_output=["x","y","END"], distinct_complete=len(full),
                latent_paths=sum(counts.values()), prefixes=len(ordered),
                ambiguous_xxx_paths=counts["xxx"], exact_xxx_mass=str(full["xxx"]),
                first_separating_prefix=witness,
                ordered={s:str(v) for s,v in ordered[witness].items()},
                word_order_shuffled={s:str(v) for s,v in twin[witness].items()},
                unigram_predictors_identical=True, cpu_seconds=process_time()-start)
    print(json.dumps(data,indent=2))
    path=Path("results/preparation/phase1/verbose_forward_fixture.json")
    with path.open("x",encoding="utf8") as out:
        json.dump(data,out,indent=2)
        out.write("\n")


if __name__=="__main__":
    main()
