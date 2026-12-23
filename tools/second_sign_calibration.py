"""Known-answer calibration only. The only native input is an answer-free geometry mask."""
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
import unicodedata

import numpy as np
from src.statistics.campaign_generators import ROOT, check, known_lines
from tools.second_sign_opportunity import opportunity

ALPHABET = "abcdefghiklmnopqrstuxyz"
N = len(ALPHABET)
SWAPS = list(combinations(range(N),2))
MOVES = np.tile(np.arange(N,dtype=np.int16),(len(SWAPS),1))
for row,(i,j) in zip(MOVES,SWAPS):
    row[i],row[j] = j,i
TABLES = ROOT/"literature/notes/polygraphia_source_tables_2026-11-26.json"
OUT = ROOT/"results/E2372"
FAMILIES = ["true","book_iii","first_sign","pair_swap","italian","markov"]


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).digest()


def fold(text):
    text = unicodedata.normalize("NFD",text.lower().replace("æ","ae").replace("œ","oe"))
    return "".join(c for c in text.translate(str.maketrans("jvw","iuu")) if c in ALPHABET)


@lru_cache(maxsize=1)
def sources():
    base = ROOT/"data/raw/campaign_known_inputs/pg227.txt"
    check(base,"2620ba82c00964d1a1f0458c8cf171946f158a06de0d0e764594170602c4c7b8")
    lines = base.read_text("utf-8-sig").splitlines()[46:10409]
    virgil = fold(" ".join(line for line in lines if not re.fullmatch(r"\s*(AENEIDOS|LIBER\s+[MDCLXVI]+\.?)\s*",line,re.I)))
    ittb = ROOT/"results/preparation/20261123_ittb/train2/body.bin"
    check(ittb,"219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e")
    aquinas = []
    for line in ittb.read_text("utf-8").splitlines():
        cols = line.split("\t")
        if len(cols)==10 and cols[0].isdigit() and cols[3]!="PUNCT":
            aquinas.append(fold(cols[1]))
    held = {}
    for book in ("GEN","EXO","LEV"):
        p = ROOT/f"results/E055/v1/Latin_{book}_tokens.jsonl.gz"
        with gzip.open(p,"rt",encoding="utf8") as f:
            held[book] = "".join(fold(t["surface"]) for line in f for t in json.loads(line)["tokens"]
                                 if t["eligible"] and t["kind"]=="word")
    italian = fold(" ".join(line for _,line in known_lines("divina_commedia.txt")))
    return (virgil,"".join(aquinas)),held,italian


def gram_counts(texts,k):
    arrays = [np.fromiter((ALPHABET.index(c) for c in s),dtype=np.int32) for s in texts]
    counts = np.zeros(N**k,dtype=np.int64)
    for arr in arrays:
        ids = np.zeros(len(arr)-k+1,dtype=np.int32)
        for j in range(k):
            ids = ids*N + arr[j:j+len(ids)]
        counts += np.bincount(ids,minlength=len(counts))
    return counts.reshape((N,)*k)


@lru_cache(maxsize=1)
def reference():
    texts,_,_ = sources()
    tables = []
    for k in (1,2,3):
        counts = gram_counts(texts,k).astype(float) + 0.1
        tables.append(np.log2(counts / counts.sum(axis=-1,keepdims=True)))
    six = {s[j:j+6] for s in texts for j in range(len(s)-5)}
    return *tables,six


def windows(lines,k):
    for line in lines:
        for j in range(len(line)-k+1):
            window = tuple(line[j:j+k])
            if None not in window:
                yield window


def keyfit(lines):
    unigram,bigram,trigram,_ = reference()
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


def score(lines, gold, mapping):
    unigram,_,trigram,six = reference()
    tri = list(windows(lines,3))
    sixes = list(windows(lines,6))
    info = 0.0
    for gram in tri:
        if all(x in mapping for x in gram):
            a,b,c = (ALPHABET.index(mapping[x]) for x in gram)
            info += trigram[a,b,c] - unigram[c]
        else:
            info -= 8
    hits = sum("".join(mapping.get(x,"?") for x in gram) in six for gram in sixes)
    expected = [(x,y) for left,right in zip(lines,gold,strict=True) for x,y in zip(left,right,strict=True) if x is not None]
    correct = sum(mapping.get(x)==y for x,y in expected)
    return dict(trigrams=len(tri),sixgrams=len(sixes),six_hits=hits,T=float(info/len(tri)),L=hits/len(sixes),
                readable=len(expected),correct=correct,accuracy=correct/len(expected),
                coverage=sum(x in mapping for x,y in expected)/len(expected))


def simulate(panel,family,geometry):
    reference_books,latin,italian = sources()
    book = ("GEN","EXO","LEV")[panel//2]
    offset = 5000*(panel%2)
    size = sum(len(r[-1]) for r in geometry)
    clear = latin[book][offset:offset+size]
    if family=="italian":
        clear = italian[5000*panel:5000*panel+size]
    if family=="markov":
        chars = list(reference_books[0][:2])
        rng = random.Random(2372+panel)
        table = np.exp2(reference()[2])
        for _ in range(size-2):
            a,b = map(ALPHABET.index,chars[-2:])
            chars.extend(rng.choices(ALPHABET,weights=table[a,b],k=1))
        clear = "".join(chars)
    if len(clear)!=size:
        raise ValueError("Incomplete control passage")
    data = json.loads(TABLES.read_bytes())
    columns = data["iii" if family=="book_iii" else "iv"]
    blind = {ch:f"{i:02}" for i,ch in enumerate(sorted(ALPHABET,key=lambda c:digest("E2372|blind|"+c)))}
    carriers = []
    for i,c in enumerate(clear):
        col = int.from_bytes(digest(f"E2372|column|{i}"),"big")%6
        carriers.append(fold(columns[col][data["row"].index(c)]))
    inputs = {"train":[],"validation":[]}
    targets = {"train":[],"validation":[]}
    offset = 0
    for split,_,_,_,mask in geometry:
        chunk = carriers[offset:offset+len(mask)]
        if family=="pair_swap":
            for i in range(0,len(chunk)-1,2):
                chunk[i],chunk[i+1] = chunk[i+1],chunk[i]
        pos = 0 if family=="first_sign" else 1
        inputs[split].append([blind[w[pos]] if ok else None for w,ok in zip(chunk,mask,strict=True)])
        targets[split].append(clear[offset:offset+len(mask)])
        offset += len(mask)
    return inputs,targets


def ordered_geometry():
    return sorted(opportunity(),key=lambda r:(r[0]!="train",int(r[1][1:]),r[2],r[3]))


def print_check():
    data = json.loads(TABLES.read_bytes())
    return [(i,c,w) for i,col in enumerate(data["iv"]) for c,w in zip(data["row"],col,strict=True)
            if fold(c)!=fold(w)[1]]


def main():
    geometry = ordered_geometry()
    OUT.mkdir(parents=True,exist_ok=True)
    failed = print_check()
    print("printed exceptions",failed,flush=True)
    results = {}
    for panel in range(6):
        for family in FAMILIES:
            slug = f"{panel}_{family}"
            inputs,targets = simulate(panel,family,geometry)
            mapping = keyfit(inputs["train"])
            row = score(inputs["validation"],targets["validation"],mapping)
            row["qualifies"] = row["T"]>=.6 and row["L"]>=.18
            row["key"] = mapping
            results[slug] = row
            print(slug, round(row["T"],3), round(row["L"],3), round(row["accuracy"],3),row["qualifies"],flush=True)
            dest = OUT/(slug+".json")
            temp = dest.with_suffix(".tmp")
            temp.write_text(json.dumps(row,indent=2,sort_keys=True)+"\n",encoding="utf8")
            temp.replace(dest)
    final = dict(printed_correct=144-len(failed),printed_total=144,panels=results)
    (OUT/"calibration.json").write_text(json.dumps(final,indent=2,sort_keys=True)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
