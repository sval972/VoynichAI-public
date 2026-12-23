from src.statistics.enclosed_partitions import evaluate, fragments


def test_same_count_distinct_lines_and_enclosing_cuts():
    spans = {('g','p',str(i),1): words for i,words in enumerate([['ab','cd'],['a','bcd'],['abcd']])}
    index = fragments(spans,False,True)
    for known in (True,False):
        result = evaluate(index,known,True)
        assert result['ambiguous'] == result['private_keys'] == 1
    del spans[('g','p','1',1)]
    index = fragments(spans,False,True)
    assert evaluate(index,False,True)['ambiguous'] == 1
    assert evaluate(index,True,True)['ambiguous'] == 0


def test_require_every_recording_and_two_lines():
    x = ('g','p','1',2,4)
    y = ('g','p','1',8,10)
    z = ('h','q','1',1,3)
    k = ('abcd', 'efgh', 'ijkl')
    a = ((1,),(2,),(3,))
    b = ((2,),(2,),(1,))
    c = ((2,),(1,),(2,))
    assert evaluate({k:{a:{x}, b:{z}}},True,True)['ambiguous'] == 0
    assert evaluate({k:{a:{x}, c:{y}}},True,True)['ambiguous'] == 0
    out = evaluate({k:{a:{x}, c:{z}}},True,True)
    assert out['ambiguous'] == 1 and not out['private_groups']


def test_multiletter_renderings_keep_native_offsets():
    spans = {('g','p','1',3): [[('a','xx','ef')],[('b','y','g'),('c','z','h'),('d','q','i')]]}
    index = fragments(spans,True,True)
    assert ((1,),(2,),(2,)) in index[('abcd','xxyzq','efghi')]
