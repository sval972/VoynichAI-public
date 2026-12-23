"""Standalone invented controls for the word-grammar review."""
from itertools import product
from math import isclose
from random import Random
from time import process_time
from tools.phase1_slot_law import WordLaws, fingerprint, model_edges, one_edit
from tools.phase1_word_challenge import canonical, classify, separation


def edit_distance(a, b):
    row = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt = [i]
        for j,y in enumerate(b,1):
            nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row = nxt
    return row[-1]


def fixtures(full=False):
    words = [p for n in range(1,5) for p in product(range(2),repeat=n)]
    for a,b in product(words,repeat=2):
        assert one_edit(a,b) == (edit_distance(a,b)==1)
    law = WordLaws(words)
    for stock in law.slots:
        assert isclose(stock.total(),len(words))
    trace = fingerprint(law, [[(7,),(7,)],[(7,8)]])
    assert (trace["novel"],trace["edges"],trace["repeats"],trace["edits"])==(2,1,1,0)
    assert fingerprint(law,[words])["novel_gain"] is None
    assert all(x>0 for x in law.probabilities((500,501)))
    tied = {"x":{"distance":0,"limit":1},"y":{"distance":0,"limit":1}}
    assert classify(tied) is None
    tied["y"]["distance"]=.25
    assert classify(tied) is None
    tied["y"]["distance"]=.250001
    assert classify(tied)=="x"
    assert classify({"x":{"distance":1,"limit":.9}}) is None
    assert classify({"x":{"distance":None,"limit":0}}) is None
    rng = Random(9701)
    # Fixed samples from independently recombined stocks.
    def artificial(count, shift=0):
        return [[(rng.randrange(4)+shift,5,rng.randrange(4)+10) for _ in range(8)]
                for _ in range(count//8)]
    n = 1536 if full else 96
    train, ref, held = artificial(n), artificial(n), artificial(n,1)
    def relabel(rows):
        return [[tuple((19*c+804)%65536 for c in w) for w in r] for r in rows]
    start = process_time()
    a,v = canonical(train,{})
    b,v2 = canonical(relabel(train),{})
    assert a==b and canonical(held,v)[0]==canonical(relabel(held),v2)[0]
    model = WordLaws([w for row in a for w in row])
    edges = model_edges(model, draws=32768 if full else 128)
    x,y = [fingerprint(model,canonical(k,v)[0]) for k in (ref,held)]
    assert x["novel"]==0 if full else x["novel"]>=0
    assert separation(x,y,edges,"edges") is not None
    if not x["novel"]:
        assert separation(x,y,edges,"slot_gain") is None
    # Nonlocal dependency inside each stock. The bigram cannot remember a
    # letter across the common middle character. Some novel stock triples
    # occur despite all component stocks recurring.
    def slot_panel():
        rows = []
        for _ in range(192):
            row = []
            for _ in range(8):
                parts = []
                for offset in (10,30,50):
                    v = rng.randrange(14)+offset
                    parts.extend((v,1,v))
                row.append(tuple(parts))
            rows.append(row)
        return rows
    train, ref, band, held = [slot_panel() for _ in range(4)]
    law = WordLaws([w for row in train for w in row])
    ref_stats,band_stats,held_stats = [fingerprint(law,rows) for rows in (ref,band,held)]
    assert held_stats["gain"]>.1 and held_stats["novel_gain"]>.1
    # Synthetic loss of discrimination when two writers share the same law.
    law_edges = model_edges(law,draws=2048)
    limit = separation(ref_stats,band_stats,law_edges,"slot_gain")+.25
    dist = separation(ref_stats,held_stats,law_edges,"slot_gain")
    actual = {"distance":dist,"limit":limit}
    far = {"distance":dist+4,"limit":dist+1}
    assert classify({"a":actual,"b":far})=="a"
    assert classify({"same1":actual,"same2":actual}) is None
    assert classify({"wrong":far}) is None
    return dict(edit_pairs=len(words)**2,words=n,edge_draws=edges["slot"]["draws"],
                planted_all=round(held_stats["gain"],3),planted_novel=round(held_stats["novel_gain"],3),
                cpu_seconds=round(process_time()-start,3))


if __name__=="__main__":
    print(fixtures(full=True))
