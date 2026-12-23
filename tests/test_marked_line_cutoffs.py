from collections import Counter
from itertools import combinations, product
from src.statistics import marked_line_cutoffs as s


def test_box_all_vertices():
    for a,b in product(range(-3,4), repeat=2):
        marked,ordinary=Counter(x=max(a,0),y=max(b,0)),Counter(x=max(-a,0),y=max(-b,0))
        assert s.difference(marked,ordinary,True)==all(a*x+b*y>=0 for x,y in product(range(1,5),repeat=2))


def test_all_small_graphs_against_brute_cover():
    for mask in range(512):
        edges={i:{j for j in range(3) if mask & (1<<(3*i+j))} for i in range(3)}
        cover=min(len(cs) for n in range(7) for cs in combinations(range(6),n)
                  if all(i in cs or 3+j in cs for i in edges for j in edges[i]))
        for audit in (True,False):
            assert len(s.matching(edges,audit))==cover


def test_pure_and_mixed_panels():
    def make(name, strict, count, word):
        return name,strict,Counter(a=count),word
    rows=[make("1",True,1,"x"),make("2",True,9,"y"),make("3",False,5,"x"),make("4",False,7,"z")]
    for audit in (True,False):
        p,cert=s.evaluate_page(rows,audit)
        assert p["free"]==p["terminal"]==1 and p["or_misses"]==0
        bad=[make("5",True,8,"x"),make("6",False,3,"x")]
        q,_=s.evaluate_page(bad,audit)
        assert q["conditional_free"]==q["or_misses"]==1
        assert all(len(v)==p[k] for k,v in cert.items())


def test_equal_width_false_positive_can_reverse():
    rows=[("m",True,Counter(a=2),"x"),("n",False,Counter(b=1),"y")]
    p,_=s.evaluate_page(rows,False)
    assert p["equal_width_misses"]==1 and p["four"]==0


def test_owned_cross_source_projection():
    import hashlib,json
    from tools.run_marked_line_cutoffs import project,encode
    raw=[]
    prior={"ledgers":{}}
    for v in ("ZL","IT"):
        a,b="f7r.2","f7r.3"
        words=["ab","x","cc"]
        groups=[["A1","B1"],["X1"],["C1","C1"]]
        spans=[[dict(code=c,start=i,end=i+1) for i,c in enumerate(w)] for w in groups]
        row=dict(source=v,split="train",view=v+"|strict-v1",folio_group="f7",locus_id=a,tokens=words,units=groups,spans=spans)
        raw.append(json.dumps(row))
        identity=dict(locus=a,group="f7",page="f7r",source={"view":row["view"]},words=2,tail_sha256=hashlib.sha256(encode(words[1:])+bytes([10])).hexdigest())
        prior["ledgers"][v+"_EVA"]=dict(lines=[identity],qualified=[dict(left=a,right=b,group="f7",page="f7r",category="MARKED")],
            edges={a:dict(disposition="MARKED",edge=dict(next_locus=b))})
    books=project(bytes([10]).join(r.encode() for r in raw),prior,{"f7":{"split":"train","pages":["f7r"]}})
    for book in books.values():
        row=book["f7r.2"]
        assert row[:5]==("f7","f7r","f7r.3",True,"cc")
        assert sum(row[5].values())==sum(row[6].values())==7
