from itertools import combinations,product
from math import exp,isclose,log
from src.statistics import hidden_paragraph_marks as s


def test_all_subsets_normalize_and_complement():
    for w in ((2.,-1.,4.,-3.),(-10.,15.,10.),(0.,0.,0.)):
        for k in range(len(w)+1):
            exact=log(sum(exp(sum(i)) for i in combinations(w,k)))
            for audit in (True,False):assert isclose(s.log_partition(w,k,audit),exact,abs_tol=1e-12)


def test_held_labels_and_no_word_support():
    rows=[("a",True,1,"x"),("b",False,8,"z"),("c",False,9,"q")]
    for audit in (True,False):
        p=s.score_page(rows,{},[80,20],audit)
        assert p["bits"]["WIDTH"]==p["bits"]["BOTH"]>p["bits"]["WORD"]==p["bits"]["FLAT"]
        assert p["hits"]["WIDTH"]==1 and p["hits"]["WORD"]==p["hits"]["FLAT"]


def test_planted_competing_origins_and_ties():
    for role in ("width","word"):
        book={}
        for g,k in product(range(12),range(8)):
            y=k%2==0
            key=f"{g}.{k}"
            word="marker" if role=="word" and y else "ordinary" if role=="word" else "fixed"
            length=(4 if y else 20) if role=="width" else 8
            book[key]=(str(g),f"p{g}",key,y,word,{"x":length})
        p=s.panel(book,book,5,False)
        assert p==s.panel(book,book,5,True)
        c=s.summarize(p)["contrasts"]
        assert c[role.upper()+"-FLAT"]["status"]=="GAIN"
        assert c[("WORD" if role=="width" else "WIDTH")+"-FLAT"]["status"]=="OPEN"


def test_other_face_of_same_leaf_is_excluded():
    book={str(k):("g","p"+str(k//2),"n",bool(k%2),str(k%2),{"a":1}) for k in range(4)}
    p=s.panel(book,book,5,False)
    assert all(r["known_words"]==0 for r in p.values())
