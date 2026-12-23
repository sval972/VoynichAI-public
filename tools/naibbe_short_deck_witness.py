"""Check both ambiguous short readings against attainable real-writer histories."""
from collections import Counter, defaultdict
import csv
from itertools import product
from tools.naibbe_finite_key import CSV, OUT, author_module, emissions, load, translate, write


def main():
    mod=author_module()
    glyphs={r["code"]:r["glyphs"] for r in csv.DictReader(CSV.read_text("utf-8-sig").splitlines())}
    options=defaultdict(list)
    prefixes=[]
    suffixes=[]
    for k,v in glyphs.items():
        role,table,char=k.split("_")
        if role=="unigram":options[v].append(([table],char))
        elif role=="prefix":prefixes.append((v,table,char))
        else:suffixes.append((v,table,char))
    for (v,t,c),(w,u,d) in product(prefixes,suffixes):
        token=v+w
        if token not in mod["unigram_glyphs"] and len(mod["bigram_catalog"][token])==1:
            options[token].append(([t,u],c+d))
    order=[translate(w,load(OUT/"revealed_key.json")) for w in emissions(1,180,mod)[:12]]
    assert sorted(order)==load(OUT/"training.json")["short"]
    budget=mod["CARD_WEIGHTS"][True]
    rows=[]
    for mapping in load(OUT/"exact_key_audit.json")["short"]["observed_partial_keys"]:
        decoded=[translate(w,mapping) for w in order]
        def witness(i,used):
            if i==len(order):return []
            for cards,letters in options[decoded[i]]:
                new=used+Counter(cards)
                if any(new[t]>budget[t] for t in new):continue
                rest=witness(i+1,new)
                if rest is not None:return [(cards,letters)]+rest
            return None
        path=witness(0,Counter())
        assert path is not None
        cards=[c for draw,_ in path for c in draw]
        remaining=Counter(budget)-Counter(cards)
        deck=cards+list(remaining.elements())
        assert len(deck)==78 and Counter(deck)==Counter(budget)
        # The respacer can make each chosen one/two-letter grouping with
        # positive probability, with the final singleton dealt automatically.
        function=mod["encrypt_naibbe"]
        scope=function.__globals__
        make_deck,make_groups=scope["create_card_deck"],scope["respace_plaintext"]
        groups=[w for _,w in path]
        scope["create_card_deck"]=lambda _:deck[:]
        scope["respace_plaintext"]=lambda s,_:groups[:] if s=="".join(groups) else []
        try:
            assert function("".join(groups),mod["naibbe_tables"],mod["placeholder_to_glyph"],True)==decoded
        finally:
            scope["create_card_deck"],scope["respace_plaintext"]=make_deck,make_groups
        rows.append(dict(reading=mapping,decoded=decoded,plaintext_groups=groups,deck=deck))
    assert len(rows)==2
    write(OUT/"short_deck_witnesses.json",rows)


if __name__=="__main__":main()
