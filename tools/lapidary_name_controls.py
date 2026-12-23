"""Historical-only whole-name transfer controls for E2379. Native spelling is never requested."""
from collections import Counter, defaultdict
import json
import re
from hashlib import sha256
from tools.lapidary_name_opportunity import ROOT, PANEL, agreement, headings, letters, names

OSTA = ROOT / "literature/raw/MARGIN_COLUMN/osta_lap.txt"
ALPHABET = "abcdefghiklmnopqrstuwxyz"
FIT = ("cancro", "virgo", "libra")
HELD = ("escorpion", "sagitario")
STARTS = (91, 123, 154, 185, 216)


def normalize(word):
    return letters(word).replace("v", "u").replace("j", "i")


def diplomatic():
    text = OSTA.read_text("utf8")
    starts = list(re.finditer(r"\{RUB\.", text))
    result = {}
    for sign, first in zip(PANEL, STARTS, strict=True):
        section = []
        for i in range(first, first + 30):
            rubric = text[starts[i].end():starts[i+1].start()].split("{IN", 1)[0].strip()
            if not rubric.endswith("}") or rubric.count("}") != 1:
                raise ValueError(f"Ambiguous historical rubric {i}")
            rubric = re.sub(r"\([^)]*\)|<<[^>]*>>", "", rubric)
            rubric = re.sub(r"-\s*\n\s*", "", rubric)
            rubric = normalize(re.sub(r"[<>\[\]*]", "", rubric))
            tokens = re.findall(r"[a-z]+", rubric)
            if not tokens or not rubric.startswith(("dela", "de la")):
                raise ValueError(f"Missing rubric {i}")
            section.append(tokens[-1])
        result[sign] = section
    return result


def signature(word):
    symbols = {}
    return tuple(symbols.setdefault(c, len(symbols)) for c in word)


def grouped(words):
    result = defaultdict(set)
    for word in set(words):
        result[signature(word)].add(word)
    return result


def winner(counter):
    top = counter.most_common(2)
    if top and (len(top) == 1 or top[0][1] > top[1][1]):
        return top[0][0]
    return None


def fit(reference, bags):
    proposals = defaultdict(set)
    for sign in FIT:
        refs, obs = grouped(reference[sign]), grouped(bags[sign])
        for pattern in refs.keys() & obs.keys():
            if len(refs[pattern]) == len(obs[pattern]) == 1:
                name, word = next(iter(refs[pattern])), next(iter(obs[pattern]))
                for letter, symbol in zip(name, word, strict=True):
                    proposals[name, letter].add(symbol)
    votes, inverse = defaultdict(Counter), defaultdict(Counter)
    for (_, letter), symbols in proposals.items():
        if len(symbols) == 1:
            symbol = next(iter(symbols))
            votes[letter][symbol] += 1
            inverse[symbol][letter] += 1
    key = {}
    for letter, counts in votes.items():
        symbol = winner(counts)
        if symbol is not None and counts[symbol] >= 2 and winner(inverse[symbol]) == letter:
            key[letter] = symbol
    return key


def grade(reference, bags, key):
    trained = set.union(*(reference[sign] for sign in FIT))
    detail = {}
    for sign, opposite in (HELD, HELD[::-1]):
        words = reference[sign] - trained
        forecasts = {name:tuple(key[c] for c in name) for name in words if all(c in key for c in name)}
        hits = sum(w in bags[sign] for w in forecasts.values())
        wrong = sum(w in bags[opposite] for w in forecasts.values())
        detail[sign] = {"eligible":len(words), "forecasts":len(forecasts), "hits":hits, "opposite":wrong}
    passed = sum(v["hits"] for v in detail.values()) >= 8 and all(
        v["hits"] >= 3 and v["hits"] * 2 >= v["forecasts"] and v["hits"] - v["opposite"] >= 3
        for v in detail.values())
    return {"admitted":passed, "held":detail}


def calibration():
    titles = headings()
    modern, reference = {}, {}
    for sign in PANEL:
        listed = names(titles[sign])
        reference[sign] = {normalize(w) for w in listed if w}
        modern[sign] = [normalize(w or re.findall("[a-z]+", title)[-1]) for w,title in zip(listed,titles[sign],strict=True)]
    masks = {s:agreement(p) for s,p in PANEL.items()}
    rows = {}
    for edition, source in (("modern", modern), ("diplomatic", diplomatic())):
        for direction in ("forward", "reverse"):
            bags = {}
            for sign, words in source.items():
                mask = masks[sign] if direction == "forward" else masks[sign][::-1]
                bags[sign] = {tuple(ALPHABET.index(c) for c in w) for w,ok in zip(words,mask,strict=True) if ok}
            key = fit(reference,bags)
            scores = {}
            for mode in ("genuine","swap","new_key","reverse_interior"):
                compared = dict(bags)
                for sign, other in (HELD, HELD[::-1]):
                    if mode == "swap":
                        compared[sign] = bags[other]
                    elif mode == "new_key":
                        compared[sign] = {tuple((c+1)%len(ALPHABET) for c in w) for w in bags[sign]}
                    elif mode == "reverse_interior":
                        compared[sign] = {w[:1]+w[1:-1][::-1]+w[-1:] if len(w)>1 else w for w in bags[sign]}
                scores[mode] = grade(reference,compared,key)
            rows[edition+"/"+direction] = {"letters":len(key),"correct_letters":sum(ALPHABET.index(c)==v for c,v in key.items()),"scores":scores}
    passed = all(row["scores"]["genuine"]["admitted"] and not any(
        v["admitted"] for k,v in row["scores"].items() if k!="genuine") for row in rows.values())
    return {"historical_sha256":sha256(OSTA.read_bytes()).hexdigest(),"passed":passed,"rows":rows}


if __name__ == "__main__":
    print(json.dumps(calibration(),indent=2))
