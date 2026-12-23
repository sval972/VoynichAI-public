"""Frozen printed projection and E2372 fit. Reference arrays are supplied explicitly."""
from dataclasses import dataclass
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import re
import random
import numpy as np

ALPHABET='abcdefghiklmnopqrstuxyz'
TABLE={'iii': ['eeeeeeeeeeeeeeeeeeeeeee', 'aaaaaaaaaaaaaaaaaaaaaaa', 'eeeeeeeeeeeeeeeeeeeeeee', 'sssssssssssssssssssssss', 'uuuuuuuuuuuuuuuuuuuuuuu', 'ooooooooooooooooooooooo'], 'iv': ['abcdefghiklmnopqrstuxiz', 'abcdefghiklmnopqrstuxyz', 'abcdefghiklmnopqrstuxyz', 'abcdefghiblmnopqrstuxyz', 'abcdesghiklmnopqrstuxyz', 'abcdefghiklmnopqrstuxyz']}
N=len(ALPHABET)
ALLOWED={c:sorted({col[i] for col in TABLE["iv"]}) for i,c in enumerate(ALPHABET)}
ROWS={v:"".join(c for c in ALPHABET if v in ALLOWED[c]) for v in ALPHABET}
SWAPS=list(combinations(range(N),2))
MOVES=np.tile(np.arange(N,dtype=np.int16),(len(SWAPS),1))
for row,(i,j) in zip(MOVES,SWAPS):
    row[i],row[j]=j,i

@dataclass
class Passage:
    witness: str
    address: str
    words: list

    @property
    def body(self):
        return "".join(self.words)

def pattern(s):
    renaming = {}
    return bytes(renaming.setdefault(c, len(renaming)) for c in s)

@lru_cache(maxsize=100000)
def variants(s):
    return tuple("".join(row) for row in product(*(ALLOWED[c] for c in s)))

def spans(words, start, k):
    end = -start
    found = set()
    for word in words:
        begin = end
        end += len(word)
        if begin >= 0 and end <= k:
            found.add((begin, end))
        if end >= k:
            break
    return found

def lock(catalog, inverse_key, prefix, k):
    decoded = "".join(inverse_key[c] for c in prefix)
    row = dict(prefix_length=len(prefix), candidates=None, work=None, address=None,
               location=None, letters=[None]*k, word_spans=[])
    if not prefix:
        return row
    regex = re.compile("(?=" + "".join("["+ROWS[c]+"]" for c in decoded) + ")")
    works, addresses, loc, n = set(), set(), None, 0
    letters = [set() for _ in range(k)]
    common_spans = None
    for passage in catalog:
        body = passage.body
        for m in regex.finditer(body):
            offset = m.start()
            n += 1
            loc = [passage.witness, passage.address, offset]
            works.add("PS" if passage.witness.startswith("BNF") else passage.witness)
            addresses.add(passage.address)
            start = offset + len(prefix)
            for i, options in enumerate(letters):
                options.add(body[start+i:start+i+1])
            if common_spans is None or common_spans:
                possibilities = spans(passage.words, start, k)
                common_spans = possibilities if common_spans is None else common_spans & possibilities
    row.update(candidates=n, work=next(iter(works)) if len(works)==1 else None,
               address=next(iter(addresses)) if len(addresses)==1 else None,
               location=loc if n==1 else None,
               letters=[next(iter(s)) if len(s)==1 and "" not in s else None for s in letters],
               word_spans=sorted(common_spans or []))
    return row

def windows(lines,k):
    for line in lines:
        for j in range(len(line)-k+1):
            window = tuple(line[j:j+k])
            if None not in window:
                yield window
def keyfit(lines, tables):
    unigram,bigram,trigram = (np.asarray(t, dtype=float) for t in tables)
    counts = Counter(x for line in lines for x in line if x is not None)
    inventory = sorted(sorted(counts,key=lambda x:(-counts[x],x))[:N])
    padded = inventory+[f"~pad{i:02}" for i in range(N-len(inventory))]
    index = {s:i for i,s in enumerate(padded)}
    numbered = [[index.get(x) for x in line] for line in lines]
    from_rank = sorted(range(N),key=lambda i:(-counts[padded[i]],i))
    to_rank = sorted(range(N),key=lambda i:(-unigram[i],i))
    initial = np.zeros(N,dtype=np.int16)
    initial[from_rank] = to_rank

    def prepare(k):
        c = Counter(windows(numbered,k))
        if not c:
            raise ValueError("No fitting windows")
        return np.array(list(c),dtype=np.int16).T,np.array(list(c.values()),dtype=float)

    def climb(start, table, data):
        grams,weight = data
        current = np.asarray(start,dtype=np.int16)
        value = float(np.sum(table[tuple(current[g] for g in grams)]*weight))
        for _ in range(100):
            trials = current[MOVES]
            scores = np.sum(table[tuple(trials[:,g] for g in grams)]*weight,axis=1)
            highest = scores.max()
            if highest <= value+1e-9:
                break
            best = np.flatnonzero(scores >= highest-1e-9)[0]
            current,value = trials[best],float(scores[best])
        return tuple(map(int,current)),value

    rng = random.Random(2372)
    first = [initial]
    for _ in range(15):
        arr = initial.copy()
        for _ in range(10):
            i,j = rng.sample(range(N),2)
            arr[i],arr[j] = arr[j],arr[i]
        first.append(arr)
    twos,threes = prepare(2),prepare(3)
    big_candidates = dict(climb(k,bigram,twos) for k in first)
    finalists = sorted(big_candidates,key=lambda k:(-round(big_candidates[k],9),k))[:4]
    tri_candidates = dict(climb(k,trigram,threes) for k in finalists)
    winner = min(tri_candidates,key=lambda k:(-round(tri_candidates[k],9),k))
    return {s:ALPHABET[winner[i]] for i,s in enumerate(inventory)}
