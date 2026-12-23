"""Frozen controls on the eight pre-existing practice suffixes. Count-only output."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, pairwise
import json
from pathlib import Path
from string import ascii_lowercase
import sys

from tools import exposed_corroboration_capacity as prior

OUT = Path("results/preparation/phase1/exposed_vocabulary_specificity")
space = prior.space


def exposed():
    # Same inputs and address restriction as the original capacity calculation.
    c = space.c
    for module, pin in [
        (prior, "39acbb3378a77d72794126fd74e2037721be508b76f04fe0c5773e8ce6a80dc1"),
        (space, "192b267cb00b1028daba5dd2dae80e34557d7f7070f57db17922423cc55bbff1"),
        (c, "519453132b51c8967fd4b11e36f982fafc021303e14e98c527cf97331ae03f3f"),
    ]:
        assert sha256(Path(module.__file__).read_bytes()).hexdigest() == pin
    previous = prior.pinned(prior.OUT/"counts.json",
                            "ef22abe658dcf9d1a18beb4a3b677db13cb056a3418bc16dd1ce4bc04a05a499")
    alloc = prior.pinned(c.OUT/"allocation.json",
                         "da4d468a720699f214890e5d9f8ef6f3e9ad9daedae75e50e7174abd56c324e3")["addresses"]
    refs = prior.pinned(c.BOX/"reference.json",
                        "cff27136a2b71f06218851dbdfa5dc8a7c75c2018f7dd7f99a683eebc128999c")
    truth = prior.pinned(c.BOX/"practice_key.json",
                         "4cb1cd89db5d642606103aab115621b780916ac6512a0133acde670370529613")
    records = {r["author"]:r for r in c.load(c.ROOT/"receipt.json")
               if r["author"] in ("Guizot","Sallust","Voltaire","Livy")}
    lex = {}
    for language, name in [("F","Voltaire"), ("L","Livy")]:
        addresses = [s for t in alloc[name][:12] for s in t]
        targets = [s for t in refs[language][:12] for s in t]
        assert len(targets) == len(addresses) == 36
        counts = Counter()
        for text, labels in space.segments(records[name],addresses,targets):
            counts.update(prior.words(text,labels))
        assert [counts.total(),len(counts)] == previous["references"][name]
        lex[language] = set(counts)
    good = {}
    baseline = []
    for name, language, other, breaks, known in (("Guizot","F","L",118,572),("Sallust","L","F",91,567)):
        addresses = [t[2] for t in alloc[name]]
        targets = []
        for i in range(4):
            h = c.key(["query",name,i,"full"])[:24]
            a,j,arm,lang,gold = truth[h]
            assert (a,j,arm,lang) == (name,i,"full",language)
            assert len(gold)==144 and set(gold)<=set(range(26))
            targets.append("".join(ascii_lowercase[x] for x in gold))
        assert len(addresses)==len(targets)==4
        pieces = space.segments(records[name],addresses,targets)
        categories = Counter(x for t,g in pieces for x in g)
        assert categories["whitespace"]==breaks
        assert sum(categories[k] for k in prior.NO_BREAK|{"whitespace"})==known
        combined = Counter()
        for i,(text,labels) in enumerate(pieces):
            counts = prior.words(text,labels)
            combined.update(counts)
            baseline.append(dict(author=name,suffix=i,counts=prior.tally(counts,lex[language],lex[other])))
        assert prior.tally(combined,lex[language],lex[other])==previous["authors"][name]["counts"]
        good[name] = (pieces,lex[language]-lex[other])
    assert previous["rows"]==baseline and previous["passed"]
    return good


def spans(text,gaps):
    assert len(gaps)==len(text)-1
    boundaries = [i+1 for i,g in enumerate(gaps) if g=="whitespace"]
    result = [(i,j) for i,j in pairwise(boundaries)
              if j-i>=4 and set(gaps[i:j-1]) <= prior.NO_BREAK]
    assert Counter(text[i:j] for i,j in result)==prior.words(text,gaps)
    return result


def rotation(gaps, offset):
    assert 0<offset<len(gaps)
    result = gaps[-offset:]+gaps[:-offset]
    assert all(result[(i+offset)%len(gaps)]==g for i,g in enumerate(gaps))
    return result


def tally_matches(original, altered, intervals, vocabulary):
    pairs = {(altered[i:j],original[i:j]) for i,j in intervals if altered[i:j] in vocabulary}
    hits = {x for x,y in pairs}
    changed = {x for x,y in pairs if x!=y}
    assert len(hits)==len(pairs)  # the map is one-to-one
    return hits,changed


def trial(pieces, vocab, original_spans, exchange=None, offset=0):
    assert not (exchange and offset)
    table = {} if exchange is None else str.maketrans("".join(exchange),"".join(exchange[::-1]))
    counts, altered_counts = [], []
    pooled, changed = set(),set()
    positions = 0
    for (text,gaps), intervals in zip(pieces,original_spans,strict=True):
        replacement = text.translate(table)
        assert replacement.translate(table)==text
        positions += sum(l!=r for l,r in zip(text,replacement,strict=True))
        if offset:
            intervals = spans(text,rotation(gaps,offset))
        hits, different = tally_matches(text,replacement,intervals,vocab)
        if exchange:
            # Verify by inversely translating the fixed dictionary, without changing word spans.
            old = {text[i:j] for i,j in intervals}
            expected = old & {x.translate(table) for x in vocab}
            assert hits=={x.translate(table) for x in expected}
            assert different=={x for x in hits if set(x).intersection(exchange)}
        counts.append(len(hits))
        altered_counts.append(len(different))
        pooled.update(hits)
        changed.update(different)
    assert len(counts)==4
    qualified = sum(n>=2 for n in counts)
    assert (qualified>=3)==(sorted(counts)[1]>=2)
    return dict(changes=positions,counts=counts,altered=altered_counts,qualifying=qualified,
                passed=qualified>=3,pooled=len(pooled),different=len(changed))


def summary(rows, key):
    passed = [row for row in rows if row["passed"]]
    totals = dict(total=len(rows),passes=len(passed),
                  histogram=[sum(r["qualifying"]==i for r in rows) for i in range(5)],
                  by_suffix=[sum(r["counts"][i]>=2 for r in rows) for i in range(4)])
    assert sum(totals["histogram"])==len(rows) and sum(totals["histogram"][3:])==len(passed)
    if key:
        for title, subset in (("all",rows),("passing",passed)):
            totals[title]=dict(type_trials=sum(r["pooled"] for r in subset),
                changed_type_trials=sum(r["different"] for r in subset),
                cases_changing_hit=sum(r["different"]>0 for r in subset),
                by_suffix_types=[sum(r["counts"][i] for r in subset) for i in range(4)],
                by_suffix_changed=[sum(r["altered"][i] for r in subset) for i in range(4)])
    return totals


def author(pieces,vocab):
    fixed = [spans(t,g) for t,g in pieces]
    original = trial(pieces,vocab,fixed)
    assert original["passed"] and original["qualifying"]==4
    swaps = [trial(pieces,vocab,fixed,exchange=pair) for pair in combinations(ascii_lowercase,2)]
    shifts = [trial(pieces,vocab,fixed,offset=s) for s in range(1,143)]
    assert len(swaps)==325 and len(shifts)==142
    assert sum(r["changes"] for r in swaps)==25*576
    material = [r for r in swaps if r["changes"]>=40]
    return dict(original=original["counts"],exchanges=summary(swaps,True),
                material=summary(material,True),rotations=summary(shifts,False))


def fixture():
    prior.fixture()
    t,g = space.projection("z aaaa aaaa bbbb a.cd.e z")
    assert len(spans(t,g))==4
    assert spans(*space.projection("z aaœa z"))==[]
    items = [(t,g)]*4
    fixed = [spans(t,g)]*4
    vocab = {"bbbb","aaaa","acde"}
    key = trial(items,vocab,fixed,exchange=("a","b"))
    assert key["passed"] and key["different"]==key["pooled"]==2
    assert key["counts"]==key["altered"]==[2]*4
    assert not trial(items,vocab,fixed,exchange=("a","z"))["passed"]
    assert not trial(items,vocab,fixed,offset=1)["passed"]
    a = ["ambiguous","whitespace","adjacent"]
    assert rotation(a,1)==["adjacent","ambiguous","whitespace"]
    assert summary([key],True)["histogram"]==[0,0,0,0,1]
    assert summary([],True)["total"]==0


def main():
    if not __debug__:
        raise RuntimeError("checks required")
    fixture()
    if sys.argv[1:]==["fixture"]:
        print("Invented controls passed")
        return
    assert sys.argv[1:]==["count"]
    OUT.mkdir(parents=True,exist_ok=False)
    data = {k:author(*v) for k,v in exposed().items()}
    raw = (json.dumps(data,indent=2)+"\n").encode()
    assert len(raw)<1024**2
    with (OUT/"counts.json").open("xb") as f:
        f.write(raw)
    assert (OUT/"counts.json").read_bytes()==raw
    print("Verified numeric counts",len(raw),sha256(raw).hexdigest())


if __name__=="__main__":
    main()
