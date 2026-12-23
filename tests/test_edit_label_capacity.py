from itertools import combinations, product
from src.statistics import edit_label_capacity as model


def direct(edges,book):
    optimum=sum(n for _,_,n in edges)
    for mask in range(1<<len(edges)):
        kept=[e for i,e in enumerate(edges) if mask & (1<<i)]
        if all(set.intersection(*(book[w] for a,b,_ in piece for w in (a,b))) for piece in model.parts(kept)):
            optimum=min(optimum,sum(n for i,(_,_,n) in enumerate(edges) if not mask & (1<<i)))
    return optimum


def test_common_candidates_and_exact_costs():
    alphabet={"a","b"}
    words=["".join(cs) for n in (1,2,3,4) for cs in product(sorted(alphabet), repeat=n)]
    balls={w:model.radius_one(w,alphabet) for w in words}
    edges=[(a,b,1) for a,b in product(words, repeat=2) if len(a)+1==len(b) and model.near(a,b)]
    for a,b,_ in edges:
        pair_book=model.audit_labels([(a,b,1)],alphabet)
        assert pair_book[a]==pair_book[b]==balls[a]&balls[b]
    from random import Random
    rng=Random(2263)
    for _ in range(16):
        case=[(a,b,rng.randrange(1,5)) for a,b,n in rng.sample(edges,7)]
        for piece in model.parts(case):
            labels=model.audit_labels(piece,alphabet)
            optimum=direct(piece,balls)
            assert model.integer_program(piece,labels)==model.component_optimum(piece,balls)[0]==optimum


def test_different_decisions():
    examples=[(["aa","a","ab","abc"],0),(["a","ab","abc","abcd"],1)]
    for words,expected in examples:
        edges=[(*sorted((a,b),key=len),1) for a,b in zip(words,words[1:])]
        book={w:model.radius_one(w,set("abcd")) for w in words}
        assert model.component_optimum(edges,book)[0]==model.integer_program(edges,book)==expected


def test_unobserved_label():
    # Two two-letter words and their three-letter supersets can share an unseen center.
    alphabet=set("abc")
    words=["".join(s) for n in (1,2,3) for s in product(sorted(alphabet), repeat=n)]
    found=False
    for leafs in combinations(["aa","ab","ba","bb","ac","bc","ca","cb","cc"],3):
        for hub in words:
            if len(hub)!=3:continue
            case=[(w,hub,1) for w in leafs if model.near(w,hub)]
            # Add a shorter word touching at least two leaves, producing a cycle.
            for short in sorted(alphabet):
                graph=case+[(short,w,1) for w in leafs if model.near(short,w)]
                if len(graph)<4:continue
                used={w for a,b,_ in graph for w in (a,b)}
                book={w:model.radius_one(w,alphabet) for w in used}
                available=set.intersection(*book.values())
                if available and not available&used:
                    assert model.component_optimum(graph,book)[0]==0
                    assert model.integer_program(graph,{w:v&used for w,v in book.items()})>0
                    found=True
                    return
    assert found
