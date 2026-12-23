from fractions import Fraction
from src.statistics.partition_context_choice import Adjacencies, classify, evaluate, outside


def test_swapped_context_and_exclusion_of_both_query_folds():
    k = ('a','p','1'); h = ('b','q','2')
    book = {k:['x','ab','cd','x'], h:['y','a','bcd','y']}
    folds = {'a':0,'b':1,'c':2}
    loc = lambda key: (*key,1,3)
    index = {('abcd',): {((2,),):{loc(k)}, ((1,),):{loc(h)}}}
    assert classify(book,folds,index,True)[0]['cells'][0][1:3] == [0,0]
    for i in range(8):
        book['c','r',str(i)] = list(book[k if i%2 else h])
    row = classify(book,folds,index,True)[0]
    assert row['cells'][0][1:3] == [1,0]


def test_count_and_absolute_line_locus_never_enter_density():
    assert outside(['xx','ab','c','xx'],1,3)==outside(['xx','abc','xx'],1,2)
    assert outside(['a','aa','bbb'],1,2)[1]==Fraction(1,2)


def test_equal_key_weight_and_omissions():
    rows = [{'cells':[[['g','h'],1,-1,100]]},{'cells':[[['h','i'],-1,0,1]]}]
    r = evaluate(rows)
    assert r['score']==[.5,.25] and r['omission_min']==[0,0]
    assert r['support'] is False
