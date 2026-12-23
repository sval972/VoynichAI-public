"""Prove when an indexing change would matter on invented bindings."""
def pairs(s):
    assert len(s)%2==0
    return {frozenset((x,y)) for x,y in zip(s[:len(s)//2],s[::-1])}
def physical():
    # Order of six occupied, numbered leaves within an eight-position gathering.
    p=pairs('ABC__DEF')
    known={x for x in p if '_' not in x}
    assert known==pairs('ABCDEF')  # symmetric missing center
    assert frozenset('AF') in known and frozenset('AB') not in known
    # Asymmetric missing sheet slots, apparent B-E neighbors of deleted items can be wrong.
    wrong=pairs('A_BC_DEF')
    assert frozenset('BE') in known and frozenset('BE') not in wrong
    # One remnant position placed before instead of after B, with another fixed loss.
    assert frozenset('BE') in pairs('AB_C_DEF') and frozenset('BE') not in wrong
    # A has three visible panels instead of one. Counting each panel as a leaf changes B's mate.
    assert frozenset('BE') not in pairs('AxyBCDEF') and frozenset('BE') in pairs('ABCDEF')
    a=[{'A','F'},{'B','E'},{'C','D'}]
    assert pairs('ABCDEF')==set(map(frozenset,a))
    assert pairs('ABCDEF')!=pairs('AB')|pairs('CD')|pairs('EF')
    def classes(group):return {frozenset(x) for x in group.values()}
    assert classes({'r':a[0],'s':a[1]})==classes({'M':a[1],'N':a[0]})
    # Two intact sheets in one gathering vs two one-sheet gatherings.
    distinguish=[{'A','D'},{'B','C'}]
    side={'A','D'}
    assert not any(t&side and t-side for t in distinguish)
    assert any(t&side and t-side for t in [set.union(*distinguish)])
    print('label invariance and carrier examples passed')
if __name__=='__main__':physical()
