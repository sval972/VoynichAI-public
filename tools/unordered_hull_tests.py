"""Exhaustive invented directed inventories, each with all singleton words."""
from itertools import permutations
from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from unordered_hull_reader import learn,inventory,predict,refine
import free_hull_limits as guard


def records(n):
    nodes=tuple(range(n))
    edges=tuple(permutations(nodes,2))
    for mask in range(1<<len(edges)):
        yield frozenset([(x,) for x in nodes]+[e for i,e in enumerate(edges) if (mask>>i)&1])


def tests():
    events=Counter()
    for g in records(3):
        renamed=[]
        for bij in permutations('xyz'):
            renamed.append(({tuple(bij[x] for x in w) for w in g},bij))
        for h in records(3):
            target=frozenset(tuple('xyz'[x] for x in w) for w in h)
            legal=[bij for test,bij in renamed if test==target]
            meta,tables=learn((g,target))
            events[meta['state']]+=1
            assert bool(legal)==bool(tables)
            if not legal:
                continue
            if len(legal)>1:
                events['ambiguous']+=1
            for table in tables:
                assert all(all(bij[i]==y for i,y in table.items()) for bij in legal)
            links=refine((g,target))[0]
            for w,c in links[0].items():
                matches=[v for v,col in links[1].items() if col==c]
                if len(matches)==1:
                    assert all(tuple(bij[x] for x in w)==matches[0] for bij in legal)
    a=list('abcdef')
    x=a+['ab','bc','cd','de','ef','fa']
    y=a+['ab','bc','ca','de','ef','fd']
    j,k=inventory(x),inventory(y)
    assert refine((j,k)) and learn((j,k))[0]['state']=='search_reject'
    assert learn((j,k),0)[0]['state']=='unresolved'
    assert predict([x,x,[['af']]])[1]==[[[None,None]]]
    assert predict([x,y,[['af']]])[1]==[[[None,None]]]
    s,t=['a','b','ab'],['y','xy','x']
    q=[['ba','ab','z']]
    for u,v in ((s,t),(s+s,t[::-1]),(s[::-1],t*3)):
        assert predict([u,v,q])[1]==[[['yx','yx'],['xy','xy'],[None,None]]]
    # All raw word lengths may differ, including on singletons in the source.
    assert predict([['aa','aaa'],['xxxx','xxxxxx'],[['a']]])[1]==[[['xx','xx']]]
    return events


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    stop=guard.start()
    print(tests(),guard.check())
    stop.set()
