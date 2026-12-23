"""Run generated and previously enrolled historical inventories, never manuscript data."""
from itertools import product
from pathlib import Path
import json

from tools.stock_margin import (exchange, fixed_cut, layers, lower_witness, path_count,
                                planted, universal)
from tools.stock_margin_check import check_lower, check_universal, graph_counts, margins


def cube_saturation(words):
    # With eight distinct words and width two, all 2*2*2 products are used.
    # Equal total lengths imply a constant piece length within each role.
    assert len(words) == 8 and len(set(map(len,words))) == 1
    length = len(words[0])
    return [(i,j) for i in range(length+1) for j in range(i,length+1)
            if max(len({w[a:b] for w in words}) for a,b in ((0,i),(i,j),(j,length))) <= 2]


def toy():
    original = sorted(map("".join, product("ab", ("cxd","exf"), "gh")))
    changed = sorted(set(original) - {"acxdg","bexfh"} | {"acxfh","bexdg"})
    assert margins(original) == margins(changed)
    assert cube_saturation(original) and not cube_saturation(changed)
    for panel,expected in ((original,True),(changed,False)):
        # Independent exhaustive assignment of two pieces per role.
        def search(i, stocks):
            if i == len(panel):
                return True
            w = panel[i]
            for a in range(len(w)+1):
                for b in range(a,len(w)+1):
                    enlarged = [s | {p} for s,p in zip(stocks,(w[:a],w[a:b],w[b:]))]
                    if max(map(len,enlarged)) <= 2 and search(i+1,enlarged):
                        return True
            return False
        assert search(0,[set(),set(),set()]) == expected
    assert graph_counts(original) == {5:16}
    return dict(original_cuts=cube_saturation(original),changed_cuts=[],graph_paths=16)


def run(label, words, stocks, rounds=48):
    graph = layers(words)
    totals = {n:path_count(g) for n,g in graph.items()}
    assert totals == graph_counts(words)
    equal = universal(graph,stocks) if max(map(len,stocks)) <= 103 else None
    if equal is not None:
        assert equal == check_universal(words, stocks)
    cand, swaps = exchange(words, 239101)
    c = lower_witness(cand,rounds)
    check_lower(words,cand,c)
    balanced = fixed_cut(graph)
    return dict(label=label,types=len(words),graph_paths=sum(totals.values()),original_width=max(map(len,stocks)),
                original_covers_graph=equal,balanced_graph_width=max(map(len,balanced)) if balanced else None,
                switches=swaps,changed_types=len(set(cand)-set(words)),counterinventory_lower=c["lower"])


if __name__ == "__main__":
    from tools.forward_column_controls import words as latin_words
    from tools.three_stock_study import ordered
    out = Path("results/feasibility/stock_margins")
    out.mkdir(parents=True,exist_ok=True)
    def save(name, data):
        (out/(name+".json")).write_text(json.dumps(data,indent=2)+"\n")
        print(name,data,flush=True)
    save("toy",toy())
    complete = sorted(map("".join,product("abcdef","0123","ghijkl")))
    cert = fixed_cut(layers(complete))
    assert universal(layers(complete),cert) and check_universal(complete,cert)
    assert not universal(layers(complete),[["a"],cert[1],cert[2]])
    assert not check_universal(complete,[["a"],cert[1],cert[2]])
    save("complete",dict(types=len(complete),universal_width=max(map(len,cert))))
    inventory, known_stocks = planted()
    save("planted",run("fixed dictionaries",inventory,known_stocks))
    inventory = ordered(latin_words("Vitruvius"))[:1733]
    save("latin",run("Vitruvius",inventory,[inventory,[""],[""]]))
