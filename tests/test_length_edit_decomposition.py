from collections import Counter
from fractions import Fraction as F
from itertools import permutations,product
import pytest
from tools.length_edit_stat import kind,stratum,halves

def brute_class(a,b):
    if a==b:return 0
    if len(a)==len(b):return 1 if sum(x!=y for x,y in zip(a,b))==1 else 3
    a,b=sorted((a,b),key=len);k=len(b)-len(a)
    if any(b[:i]+b[i+k:]==a for i in range(len(a)+1)):return 1 if k==1 else 2
    return 3

def test_edit_partition():
    words=[''.join(w) for n in range(1,5) for w in product('ab',repeat=n)]
    for a,b in product(words,repeat=2):assert kind(a,b)==brute_class(a,b)
    assert kind("ab","ba")==3 and kind("ab","axyb")==2
    assert halves(list("123456789"))==(["3","4","5"],["6","7","8"])

@pytest.mark.parametrize("parts",[[["a","a","ab","xyz"]],[["a","baa"],["pq","abt","ab"]],[["aa","bb"]],[["abc"]]])
def test_permutation_accounting(parts):
    words=sum(parts,[])
    sizes=list(map(len,parts))
    draws=list(permutations(words))
    q=Counter();t=Counter()
    for arr in draws:
        off=0
        for size in sizes:
            seq=arr[off:off+size];off+=size
            for a,b in zip(seq,seq[1:]):
                c=brute_class(a,b);q[c]+=1;t[c]+=abs(len(a)-len(b))
    table,_=stratum(parts,True)
    for c,(n,s,expect,total,mix,within) in enumerate(table):
        assert expect==F(q[c],len(draws)) and total==F(t[c],len(draws))
        if q[c]:
            mean=F(t[c],q[c])
            assert within==n*mean-s and mix==(expect-n)*mean
    assert table[0][1]==table[0][3]==table[0][4]==table[0][5]==0
    assert sum(r[4]+r[5] for r in table)==sum(r[3]-r[1] for r in table)
