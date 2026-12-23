from src.statistics.anonymous_line_incidence import signature, maps, evaluate, PERMS


def lines(edges):
    text=[["unique"+str(i)] for i in range(6)]
    for j,(x,y) in enumerate(edges):
        for k in (x,y):text[k].append("w"+str(j))
    return text


def test_coarse_collision():
    cycle=signature(lines([(i,(i+1)%6) for i in range(6)]),True)
    triangles=signature(lines([(0,1),(1,2),(2,0),(3,4),(4,5),(5,3)]),True)
    assert cycle["coarse"]==triangles["coarse"] and cycle["canon"]!=triangles["canon"]
    assert cycle["fixed"]==0 and cycle["autos"]==12


def test_reordered_anonymous_complete_recovery():
    rows=lines([(i,i+1) for i in range(5) for _ in range(i+1)])
    a=signature(rows,True)
    assert a["fixed"]==6 and a["autos"]==1
    shifted=[["q"+w for w in reversed(row)]*2+["private"+str(j)] for j,row in enumerate(rows[::-1])]
    b=signature(shifted,True)
    assert maps(a,b,True)=={PERMS.index(tuple(reversed(range(6))))}
    book={("g","p","p."+str(i+1)):s for i,s in enumerate(rows)}
    target={k:t for k,t in zip(book,shifted)}
    summary,_=evaluate(book,target,True)
    assert summary["correct"]==1 and summary["correct_four"]==0 and summary["true_assignment"]==0
    assert evaluate(book,book,True)[0]["correct_four"]==1
