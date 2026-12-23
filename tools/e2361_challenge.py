"""Generate, blindly score, and then unmask matched known-answer material."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import random
from src.statistics.campaign_books import plaintext
from src.statistics.gallows_carry import Panel, evaluate
from tools.e2361_support import OUT

FAMILIES = ("exact","noisy","restart","lexical","balanced","switch70")
WORKS = ("pg227.txt","pg45334.txt")


def digest(*values):
    return hashlib.sha256(json.dumps(values,separators=(",",":")).encode()).hexdigest()


def put(name, obj):
    raw = (json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n").encode()
    path = OUT / name
    content = gzip.compress(raw,mtime=0) if name.endswith(".gz") else raw
    if path.exists() and path.read_bytes() != content:
        raise ValueError(f"Retain existing {name}")
    path.write_bytes(content)


def get(name):
    raw = (OUT / name).read_bytes()
    return json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)


def example(panel, words, work, block, family):
    sites = iter(word for word in words for ch in word if ch == "e")
    key = (work,block,family)
    rng = random.Random(digest(*key,"production"))
    noise = {w:random.Random(digest(*key,w)) for w in ("ZL","IT")}
    views = {w:[] for w in noise}
    previous = None
    for g,p,i,n in panel.lines:
        if previous != (g,p,i-1) or family == "restart":
            state = rng.randrange(2)
            half = False
        previous = g,p,i
        labels = []
        for _ in range(n):
            word = next(sites)
            if family == "lexical":
                bit = int(digest(*key,word)[-1],16) % 2
            elif family == "balanced":
                if not half:
                    state = rng.randrange(2)
                bit = state if not half else 1-state
                half = not half
            else:
                bit = state
                advance = {"exact":1,"restart":1,"noisy":0.97,"switch70":0.70}[family]
                state ^= rng.random() < advance
            labels.append(bit)
        for w in views:
            views[w].append("".join(str(x ^ int(family == "noisy" and noise[w].random()<0.02))
                                    for x in labels))
    return views


def generate(panel):
    anonymous, truths = {}, {}
    for work in WORKS:
        stock = plaintext(work)
        for block in range(24):
            words = stock[len(stock)*block//24:len(stock)*(block+1)//24]
            for family in FAMILIES:
                case = digest("E2361",work,block,family)[:16]
                anonymous[case] = example(panel,words,work,block,family)
                truths[case] = [work,block,family]
    put("known_cases.json.gz",anonymous)
    put("known_key.json",truths)


def score(panel):
    cases = {}
    for key,views in get("known_cases.json.gz").items():
        outcome, table = evaluate(panel,views)
        cases[key] = {"decision":outcome,"scores":{
            w:{g:[float(x) for x in triple] for g,triple in rows.items()}
            for w,rows in table.items()}}
    put("known_scores.json.gz",cases)


def grade():
    cases, truths = get("known_scores.json.gz"), get("known_key.json")
    if cases.keys() != truths.keys() or len(cases) != 288:
        raise ValueError("Incomplete challenge")
    report = {}
    for work in WORKS:
        report[work] = {}
        for family in FAMILIES:
            matching = [k for k,(w,_,f) in truths.items() if (w,f)==(work,family)]
            if sorted(truths[k][1] for k in matching) != list(range(24)):
                raise ValueError("Challenge block mismatch")
            counts = Counter(cases[k]["decision"] for k in matching)
            expected = "support" if family in ("exact","noisy") else "reject"
            passed = counts[expected]>=22 and (expected=="support" or counts["support"]<=1)
            report[work][family] = dict(counts=counts,passed=passed)
    put("calibration.json",report)
    print(json.dumps(report,indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action",choices=("generate","score","grade"))
    action = parser.parse_args().action
    if action == "grade":
        grade()
    else:
        {"generate":generate,"score":score}[action](Panel(get("mask.json")))
