from src.statistics import corroborated_clock_intervals as study


def test_only_internal_exact_words_with_unique_bounding_cuts():
    words=list('gaxbcdefh')
    target=['g','ax',*words[3:]]
    code={c:c for c in words}
    for audit in (False,True):
        pos=study.word_positions(words,target,code,audit)
        assert set(pos)==set(range(3,len(words)-1))
        assert pos[3]==2
    assert not study.word_positions(words,target,{},True)


def test_disputed_gap_splits_constraints_instead_of_closing_distance():
    keys=[('g','p',str(i)) for i in range(2)]
    fg={keys[0]:list('gabcdefh'),keys[1]:list('gaxbcdefh')}
    target=fg.copy()
    books={'FG_FSG':fg,'ZL_EVA':target}
    def check():
        code={c:c for row in fg.values() for c in row}
        p={'ZL_EVA':{k:study.word_positions(fg[k],target[k],code,True) for k in keys}}
        return study.group(keys,books,p,('ZL_EVA',),True)
    assert check()['lower']==1
    target[keys[1]]=['g','ax','b','c','d','e','f','h']
    assert check()['lower']==0


def test_whole_line_repeat_excluded_even_when_outside_island():
    k=('g','p','1')
    row=list('aabcdefg')
    books={v:{k:row} for v in ('FG_FSG','IT_EVA')}
    p={'IT_EVA':{k:{i:i for i in range(1,7)}}}
    r=study.group([k],books,p,('IT_EVA',),True)
    assert ['a','a'] not in [list(w) for w in r['vocabulary']]
    assert r['covered']==5 and r['retained']==5
