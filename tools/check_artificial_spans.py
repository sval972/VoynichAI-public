"""No real spans. Two descriptions of invented physical slots only."""
from itertools import product,combinations

def mates(slots,regular=False,declared=()):
    if not slots or len(set(slots)-{'.','~','?'})!=sum(x not in '.~?' for x in slots):
        raise ValueError('empty or repeated')
    def actual(z):return z not in '.~?'
    if regular and (len(slots)%2 or '?' in slots):
        raise ValueError('regular scheme impossible or incomplete')
    known={}
    for u,v in declared:
        if u==v or u not in slots or v not in slots or not all(map(actual,(u,v))):
            raise ValueError('bad link')
        for x,y in [(u,v),(v,u)]:
            if known.setdefault(x,y)!=y:raise ValueError('already assigned')
    for i,x in enumerate(slots):
        if not actual(x):continue
        if regular:
            y=slots[-1-i]
            target=y if actual(y) else None
            if known.setdefault(x,target)!=target:raise ValueError('disputed nesting')
        else:known.setdefault(x,None)
    return known
def check():
    for n in (2,4,6,8):
        for flags in product('v.~',repeat=n):
            ledger=[chr(65+i) if z=='v' else z for i,z in enumerate(flags)]
            data=mates(ledger,True)
            for i,x in enumerate(ledger):
                if x in '.~':continue
                j=next((k for k,y in enumerate(ledger) if k!=i and y not in '.~' and min(k,n-1-k)==min(i,n-1-i)),None)
                assert data[x]==(ledger[j] if j is not None else None)
                if j is not None:assert abs(i-j)==abs(n+1-2*(i+1))
            assert not any(mates(ledger).values())
    assert mates('A')=={'A':None}
    assert mates('A..B',True)=={'A':'B','B':'A'}
    assert mates('A~',True)=={'A':None}
    assert mates('AB?C',False,['AC'])==dict(A='C',B=None,C='A')
    assert mates('ABCD',True)['A']=='D' and mates('ABCDEF',True)['A']=='F'
    for t in [('A',True),('AA',True),('A?',True),('ABCD',True,['AB']),('ABC',False,['AB','AC']),('A~',False,['A~'])]:
        try:mates(*t)
        except ValueError:continue
        raise AssertionError
    # Numeric labels with multiple panels and a combined split group.
    slots='ABCD'
    panels=['A.a','A.b','B.a','C.a','D.a']
    assert {mates(slots,True)[p[0]] for p in panels[:2]}=={'D'}
    assert len(set(panels))==5 and len({x[0] for x in panels})==4
    # The combined assignment must be co-sheet to use one cached sheet ID.
    assert mates('AB',True)['A']=='B' and mates(slots,True)['A']!='B'
    print('7380 even-slot cases and invalid, singleton, crosswalk and panel checks passed')

def distinguish():
    # Toy hypotheses, four binary questions. Two current structures have identical
    # evidence but different undocumented writing histories.
    models={'normal':'0000','renamed':'1000','remnant':'0100','merged':'0010',
            'extra':'0001','other_history':'0000'}
    pairs=list(combinations(models,2))
    def differs(u,v,S):return any(models[u][i]!=models[v][i] for i in S)
    blind=[p for p in pairs if not differs(*p,range(4))]
    assert blind==[('normal','other_history')]
    valid=[]
    for n in range(5):
        for S in combinations(range(4),n):
            if all(differs(*p,S) or p in blind for p in pairs):valid.append(S)
    assert valid==[(0,1,2,3)]
    need={next(iter(S)) for a,b in pairs if len(S:={i for i in range(4) if models[a][i]!=models[b][i]})==1}
    assert need==set(valid[0])
    print('All four facts required, one current-structure tie unresolved')
if __name__=='__main__':check();distinguish()
