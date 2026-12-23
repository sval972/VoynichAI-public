"""Exact historical calibration for E2380. All positions are weighted once."""
from collections import Counter, defaultdict
from itertools import accumulate
import json
import random

from tools.single_nucleus_opportunity import tibetan


def maximize(words):
    """Exact best subset, represented by bitsets over the individual observations."""
    counts = [Counter(w) for w in words]
    letters = sorted(set().union(*counts), key=lambda c:(-sum(c in row for row in counts), c))
    single = [sum(1<<j for j,row in enumerate(counts) if row[c]==1) for c in letters]
    any_count = [sum(1<<j for j,row in enumerate(counts) if row[c]) for c in letters]
    future = [0]*(len(letters)+1)
    for i in reversed(range(len(letters))):
        future[i] = future[i+1] | single[i]
    best, key = 0, ()

    def visit(i, zero, one, chosen):
        nonlocal best, key
        score = one.bit_count()
        if score>best:
            best,key = score,chosen
        if (one | (zero & future[i])).bit_count()<=best or i==len(letters):
            return
        take_zero = zero & ~any_count[i]
        take_one = (one & ~any_count[i]) | (zero & single[i])
        if take_one.bit_count() >= score:
            visit(i+1,take_zero,take_one,chosen+(letters[i],))
            visit(i+1,zero,one,chosen)
        else:
            visit(i+1,zero,one,chosen)
            visit(i+1,take_zero,take_one,chosen+(letters[i],))
    visit(0,(1<<len(words))-1,0,())
    return best, key


def rotate(words):
    stream = tuple(c for w in words for c in w)
    moved = stream[1:]+stream[:1]
    ends = list(accumulate(map(len,words),initial=0))
    return [moved[a:b] for a,b in zip(ends,ends[1:])]


def shuffle_columns(words):
    result = [list(w) for w in words]
    by_length = defaultdict(list)
    for i,w in enumerate(words):
        by_length[len(w)].append(i)
    rng = random.Random(2380)
    for length in sorted(by_length):
        rows=by_length[length]
        for j in range(length):
            column=[words[i][j] for i in rows]
            rng.shuffle(column)
            for i,c in zip(rows,column,strict=True):
                result[i][j]=c
    return list(map(tuple,result))


def calibrate():
    rows = {}
    for doc in (1288,1287):
        types = list(dict.fromkeys(tibetan(doc)))
        if len(types)<192:
            raise ValueError("Missing historical cases")
        fixture=[]
        for k in range(3):
            sample=types[64*k:64*(k+1)]
            row = {"five_vowel_coverage":sum(sum(c in "aeiou" for c in w)==1 for w in sample)}
            for mode,words in (("genuine",sample),("shift",rotate(sample)),("columns",shuffle_columns(sample))):
                value, solution = maximize(words)
                if sum(sum(c in solution for c in w)==1 for w in words)!=value:
                    raise ValueError("Certificate mismatch")
                row[mode]={"maximum":value,"subset":"".join(solution)}
            fixture.append(row)
        rows[str(doc)]=fixture
    passed=all(all(r["five_vowel_coverage"]>=61 and r["genuine"]["maximum"]>=61 for r in group)
               and all(sum(r[mode]["maximum"]<61 for r in group)>=2 for mode in ("shift","columns"))
               for group in rows.values())
    return {"passed":passed,"rows":rows}


if __name__=="__main__":
    print(json.dumps(calibrate(),indent=2))
