"""Historical development only. Run from the repository root with Python 3."""
import hashlib
import itertools
import json
import math
import re
import statistics
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

SOURCE = Path("literature/raw/BEZAE_BILINGUAL")
PILOT = {4, 6, 9, 11, 14, 17}
CITES = {1:[23], 2:[17], 6:[31,45], 7:[38,42], 8:[17], 10:[34],
         12:[13,15,38,40], 13:[18], 15:[25], 19:[24,28,36,37]}


@dataclass
class Passage:
    words: list = field(default_factory=list)
    pages: set = field(default_factory=set)
    lines: set = field(default_factory=set)
    hands: set = field(default_factory=set)
    flags: set = field(default_factory=set)


def read_face(language):
    root = ET.parse(SOURCE / f"Bezae-{language}.xml")
    rows = defaultdict(list)
    page, line, hand = None, None, "original"
    def visit(e, rec=None, john=False, in_word=False):
        nonlocal page, line, hand
        tag = e.tag.split("}")[-1]
        if tag in {"seg","fw","note","pc","teiHeader"}:
            for shift in e.findall(".//{*}handShift"):
                hand = shift.get("n")
            return ""
        if tag == "num" and e.get("type") in {"AmmSec","chapNum"}:
            return ""
        if tag == "ab":
            address = re.fullmatch(r"B(\d+)K(\d+)V(\d+)",e.get("n",""))
            if address:
                key = tuple(map(int,address.groups()))
                rec = Passage()
                rows[key].append(rec)
                john = key[0] == 4
        if tag == "handShift":
            hand = e.get("n")
        elif tag == "pb":
            page, line = e.get("n"), None
        elif tag == "lb":
            line = e.get("n")
        if rec is not None:
            if tag in {"app","gap","unclear","supplied","ex","num"}:
                rec.flags.add(tag)
            if tag == "w" or (in_word and tag == "pb"):
                if re.fullmatch(r"\d+[rv]",page or ""):
                    rec.pages.add(int(page[:-1]))
                    rec.lines.add((page,line))
                else:
                    rec.flags.add("unlocated")
                rec.hands.add(hand)
        reading = john and (in_word or tag == "w")
        fragments = [e.text or ""] if reading else []
        for child in e:
            content = visit(child, rec, john, reading)
            if reading:
                fragments.extend((content, child.tail or ""))
        s = "".join(fragments)
        if tag == "w" and rec is not None and john:
            if any(c.isdigit() for c in s):
                rec.flags.add("num")
            word = "".join(c for c in unicodedata.normalize("NFD",s.lower()) if c.isalpha())
            if word:
                rec.words.append(word)
        return s
    visit(root.getroot())
    return rows


def partition(address):
    if address[0] != 4:
        return "outside"
    return "pilot" if address[1] in PILOT else "fit"


def signature(words):
    return ({tuple(words[i:i+4]) for i in range(len(words)-3)}, {w[:4] for w in words})


def near(pair_a, pair_b):
    for (grams, stems), (other_grams, other_stems) in zip(pair_a,pair_b):
        common = len(stems & other_stems)
        if grams & other_grams or (common >= 3 and common >= .70*min(len(stems),len(other_stems))):
            return True
    return False


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def corpus():
    faces = [read_face(s) for s in ("Greek","Latin")]
    union = set(faces[0]) | set(faces[1])
    inventory = {}
    for b in sorted({a[0] for a in union}):
        addresses = [{a for a in face if a[0] == b} for face in faces]
        inventory[b] = {"addresses":[len(s) for s in addresses],
                        "paired":len(set.intersection(*addresses))}
        for i, name in enumerate(("Greek","Latin")):
            entries = [r for a in addresses[i] for r in faces[i][a]]
            inventory[b][name] = dict(leaves=len(set().union(*(r.pages for r in entries))),
                repeated_address_entries=len(entries)-len(addresses[i]),
                apparatus=sum("app" in r.flags for r in entries),
                gap=sum("gap" in r.flags for r in entries),
                supplement=sum("supplement" in r.hands for r in entries))
    uses = defaultdict(set)
    for face in faces:
        for a, records in face.items():
            for r in records:
                for p in r.pages:
                    uses[p].add(partition(a))
    fit, candidates = {}, {}
    locations = {}
    for a in sorted(union):
        if a[0] != 4 or any(len(face.get(a,[])) != 1 for face in faces):
            continue
        rows = [face[a][0] for face in faces]
        if any(r.flags or not r.words or r.hands != {"original"} or not r.pages for r in rows):
            continue
        pages = set.union(*(r.pages for r in rows))
        if any(len(uses[p]) != 1 for p in pages) or a == (4,11,35):
            continue
        if any(abs(a[2]-v)<=1 for v in CITES.get(a[1],[])):
            continue
        locations[a] = pages
        bucket = candidates if partition(a) == "pilot" else fit
        bucket[a] = tuple(r.words for r in rows)
    sig = {a: tuple(map(signature,pair)) for a,pair in (fit|candidates).items()}
    removed = {a for a in candidates if any(near(sig[a],sig[b]) for b in fit)}
    for a,b in itertools.combinations(candidates,2):
        if near(sig[a],sig[b]):
            removed.update([a,b])
    pilot = {a:p for a,p in candidates.items() if a not in removed}
    assert not set.union(*(locations[a] for a in fit)).intersection(
        p for a in candidates for p in locations[a])
    illustration = [sorted(r[(4,11,35)][0].lines) for r in faces]
    return inventory,illustration,fit,pilot,locations,len(candidates)


def encode(pair):
    return tuple(tuple(sorted(digest(f"{lang}/{w}") for w in words)) for lang,words in enumerate(pair))


def models(training):
    df = [Counter(),Counter()]
    joint = Counter()
    ratios, offsets = [], []
    for g,l in training:
        df[0].update(set(g))
        df[1].update(set(l))
        joint.update(itertools.product(set(g),set(l)))
        ratios.append(len(l)/len(g))
    size = len(training)
    assoc = {(g,l):2*n/(df[0][g]+df[1][l]) for (g,l),n in joint.items()
             if n >= 2 and n*size > df[0][g]*df[1][l]}
    def freq(words,i):
        return statistics.mean(math.log1p(df[i][w]) for w in words)
    offsets = [freq(l,1)-freq(g,0) for g,l in training]
    offset,ratio = statistics.median(offsets),statistics.median(ratios)
    def compare(g,l):
        gs,ls = set(g),set(l)
        forward = statistics.mean(max(assoc.get((x,y),0) for y in ls) for x in gs)
        back = statistics.mean(max(assoc.get((x,y),0) for x in gs) for y in ls)
        length_err = abs(math.log(len(l)/(len(g)*ratio)))
        freq_err = abs(freq(l,1)-freq(g,0)-offset)
        return (forward+back)/2, math.exp(-length_err), math.exp(-length_err-freq_err)
    return compare


def run():
    inventory,illustration,fit,pilot,locations,before = corpus()
    fitting = [encode(v) for v in fit.values()]
    compare = models(fitting)
    common = Counter()
    for _,l in fit.values():
        common.update(sorted(set(l)))
    frequent = {w for w,_ in common.most_common(30)}
    pools = []
    for ch in sorted(PILOT):
        available = [a for a in sorted(pilot) if a[1]==ch]
        while len(available)>=4:
            a = available.pop(0)
            close = [b for b in available if b[2]-a[2]<=30]
            for other in itertools.combinations(close,3):
                pool = (a, *other)
                ls = [pilot[b][1] for b in pool]
                if max(map(len,ls))>1.6*min(map(len,ls)):
                    continue
                if not all(set(x)&set(y)&frequent for x,y in itertools.combinations(ls,2)):
                    continue
                pools.append(pool)
                available = [b for b in available if b not in other]
                break
    counts = defaultdict(Counter)
    for pool in pools:
        for a in pool:
            others = sorted(set(pool)-{a},key=lambda b:digest(f"omit/{a}/{b}"))
            for name,cs in (("present",[a,*others[1:]]),("absent",others)):
                cs = sorted(cs,key=lambda b:digest(f"order/{a}/{name}/{b}"))
                scores = [compare(encode(pilot[a])[0],encode(pilot[b])[1]) for b in cs]
                for i,method in enumerate(("association","length","length_frequency")):
                    tally = counts[name+"_"+method]
                    rank = sorted(range(3),key=lambda j:-scores[j][i])
                    high, runner = [scores[j][i] for j in rank[:2]]
                    correct = cs[rank[0]] == a
                    if abs(high-runner)<1e-12:
                        tally["top_tie"] += 1
                    elif correct:
                        tally["unique_top_correct"] += 1
                    if high>=.18 and high-runner>=.025:
                        tally["accepted_correct" if correct else "accepted_wrong"] += 1
                    else:
                        tally["abstain"] += 1
    used = [a for p in pools for a in p]
    return dict(inventory=inventory,illustration_lines=illustration,fit=len(fit),
        pilot_before_duplicate_guard=before, pilot_after=len(pilot), quartets=len(pools),
        chapters=sorted({a[1] for a in used}), leaves=sorted({p for a in used for p in locations[a]}),
        groups=[[f"{a[1]}.{a[2]}" for a in pool] for pool in pools],counts=counts)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
