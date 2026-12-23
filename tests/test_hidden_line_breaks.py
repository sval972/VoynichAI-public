import random
import numpy as np
from src.statistics.hidden_line_breaks import cases, design, learn_edges, logistic, performance, predict


def invented(mode):
    rng=random.Random(2346)
    book={}
    legal=[]
    for g in range(1,36):
        name=f"x{g}"
        page=name+"r"
        if mode=="marks":
            lines=[["ka"+rng.choice("abc")]+[rng.choice(["abc","bca","cab"]) for _ in range(rng.randrange(2,10))]+
                   [rng.choice("abc")+"uk"] for _ in range(12)]
        else:
            lines=[]
            words=[rng.choice(["abc","cdef","aa","bbbbcd","aaaaa","cccdd"]) for _ in range(100)]
            while words:
                line=[]
                while words and sum(map(len,line))+len(line)+len(words[0])<=29:
                    line.append(words.pop(0))
                lines.append(line)
        for i,ws in enumerate(lines):
            book[name,page,i]=(ws,[])
            if i:
                legal.append((name,page,i))
    return cases(book,legal)


def test_marks_and_greedy_wrapping():
    for mode in ("marks","wrap"):
        sample=invented(mode)
        p=predict(sample,False)
        q=predict(sample,True)
        assert max(np.max(np.abs(np.array(p[k])-q[k])) for k in p)<1e-6
        a,b,la,lb=performance(p,set(p))["rates"]
        if mode=="marks":
            assert b>.98 and b-a>.20 and lb<la
        else:
            assert a>.87 and b-a<.04


def test_unknown_spelling_fallback_and_conditional_solver():
    x=np.array([[1.,0],[-.3,1.],[.5,-.5]])
    assert np.max(np.abs(logistic(x,True)-logistic(x,False)))<1e-6
    sample=[((1.,),((2,"aa"),(2,"bb"))),((0.,),((2,"ax"),(2,"bx"))),
            ((2.,),((2,"ay"),(2,"by")))]
    assert design([sample],{}).tolist()==[[1.,0.,0.],[-1.,0.,0.]]
    assert design([sample],learn_edges([sample]))[0,1]>0
