"""Replay every held score from the saved key using scalar counts and the printed tables."""
from collections import Counter
from hashlib import sha256
import json
from math import isclose, log2
import random

from tools.second_sign_calibration import ROOT, OUT, TABLES, sources
from tools.second_sign_opportunity import opportunity

LETTERS = "abcdefghiklmnopqrstuxyz"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reference_counts(books):
    counts = [Counter() for _ in range(4)]
    for book in books:
        for k in (1, 2, 3):
            counts[k].update(book[i:i+k] for i in range(len(book)-k+1))
    return counts


def probability(sequence, counts):
    prefix = sequence[:-1]
    distribution = counts[len(sequence)]
    return (distribution[sequence]+0.1) / (sum(distribution[prefix+c] for c in LETTERS)+0.1*len(LETTERS))


def audit():
    old = json.loads((ROOT/"results/E055/report_artifact_manifest.json").read_bytes())["hashes"]
    for book in ("GEN","EXO","LEV"):
        name = f"results/E055/v1/Latin_{book}_tokens.jsonl.gz"
        require(sha256((ROOT/name).read_bytes()).hexdigest() == old[name], name)
    shape = sorted(opportunity(),key=lambda r:(r[0]=="validation",int(r[1][1:]),r[2],r[3]))
    books,bible,dante = sources()
    counts = reference_counts(books)
    probabilities = {a+b+c:probability(a+b+c,counts) for a in LETTERS for b in LETTERS for c in LETTERS}
    unigram = {c:probability(c,counts) for c in LETTERS}
    tables = json.loads(TABLES.read_bytes())
    normalize = str.maketrans({"j":"i","v":"u","w":"u"})
    saved = json.loads((OUT/"calibration.json").read_bytes())
    direct = sum(w.translate(normalize)[1] == r.translate(normalize) for col in tables["iv"] for w,r in zip(col,tables["row"],strict=True))
    require(direct==saved["printed_correct"] and saved["printed_total"]==144,"Printed table")
    tag = {c:f"{i:02d}" for i,c in enumerate(sorted(LETTERS,key=lambda c:sha256(("E2372|blind|"+c).encode()).digest()))}
    size = sum(len(r[4]) for r in shape)
    columns = [int(sha256(f"E2372|column|{i}".encode()).hexdigest(),16)%6 for i in range(size)]
    families = ("true","book_iii","first_sign","pair_swap","italian","markov")
    require(set(saved["panels"]) == {f"{i}_{f}" for i in range(6) for f in families},"Panel roster")
    for i in range(6):
        rng = random.Random(2372+i)
        pseudo = list(books[0][:2])
        for _ in range(size-2):
            prefix = "".join(pseudo[-2:])
            pseudo.append(rng.choices(LETTERS,weights=[probabilities[prefix+c] for c in LETTERS])[0])
        for family in families:
            source = bible[("GEN","EXO","LEV")[i//2]][5000*(i%2):]
            if family=="italian":
                source = dante[5000*i:]
            elif family=="markov":
                source = "".join(pseudo)
            result = saved["panels"][f"{i}_{family}"]
            key = result["key"]
            require(len(set(key.values()))==len(key),"Key is not one-to-one")
            start = correct = readable = covered = hits = triples = sixes = 0
            gain = 0.0
            seen = set()
            for split,_,_,_,mask in shape:
                end = start+len(mask)
                words = [tables["iii" if family=="book_iii" else "iv"][columns[j]][tables["row"].index(source[j])]
                         for j in range(start,end)]
                decoded = []
                for j,ok in enumerate(mask):
                    donor = j^1 if family=="pair_swap" and (j^1)<len(mask) else j
                    unit = words[donor].translate(normalize)[int(family!="first_sign")]
                    if split=="train":
                        if ok:
                            seen.add(tag[unit])
                        continue
                    letter = key.get(tag[unit],"?") if ok else "#"
                    decoded.append(letter)
                    readable += ok
                    covered += letter in LETTERS
                    correct += letter==source[start+j]
                stream = "".join(decoded)
                for j in range(len(stream)-2):
                    triple = stream[j:j+3]
                    if "#" not in triple:
                        triples += 1
                        gain += -8 if "?" in triple else log2(probabilities[triple]/unigram[triple[-1]])
                for j in range(len(stream)-5):
                    gram = stream[j:j+6]
                    if "#" not in gram:
                        sixes += 1
                        hits += any(gram in book for book in books)
                start = end
            require(seen==set(key),"Fitting inventory")
            expected = dict(readable=readable,correct=correct,coverage=covered/readable,accuracy=correct/readable,
                            trigrams=triples,sixgrams=sixes,six_hits=hits,T=gain/triples,L=hits/sixes)
            for field,value in expected.items():
                require(isclose(result[field],value,abs_tol=1e-10),f"{i}/{family}/{field}")
            require(result["qualifies"]==(gain/triples>=0.6 and hits/sixes>=0.18),"Joint outcome")
    print(f"{direct}/144 direct printed readings; all 36 held panels and fit inventories reproduced.")


if __name__=="__main__":
    audit()
