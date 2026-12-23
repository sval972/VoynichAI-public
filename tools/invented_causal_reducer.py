"""Pure toy arithmetic. No identifiers, file adapter or observations."""
from fractions import Fraction as F
from itertools import permutations, product
from functools import lru_cache


def page(row):
    odd, donors, targets, cells = row
    n = len(odd)
    if not (2 <= n <= 8 and len(donors) == len(targets) == len(cells) == n):
        raise ValueError
    if any(type(x) is not int or x <= 0 or x % 2 != 1 for x in odd):
        raise ValueError
    if any(x >= y for x,y in zip(odd, odd[1:])):
        raise ValueError
    if any(type(x) is not int or x < 4 for a in (donors, targets) for x in a):
        raise ValueError
    for d, row in zip(donors, cells):
        if len(row) != n or any(type(x) is not int or not 1 <= x <= min(d+1,t)
                                for x,t in zip(row,targets)):
            raise ValueError

    @lru_cache(None)
    def assign(mask):
        j = mask.bit_count()
        if j == n:
            return 0
        return max(cells[i][j] + assign(mask | (1 << i))
                   for i in range(n) if not mask & (1 << i))

    cols = tuple(zip(*cells))
    return (n, sum(targets), sum(c[j] for j,c in enumerate(cols)), assign(0),
            sum(map(max,cols)), sum(max(c[:j+1]) for j,c in enumerate(cols)))


def reduce_toy(groups):
    if not groups or any(not group for group in groups):
        raise ValueError
    totals = [tuple(map(sum,zip(*(page(p) for p in g)))) for g in groups]
    size = len(groups)
    lines, words, *_ = map(sum,zip(*totals))
    means = tuple(sum(F(r[k],r[1]) for r in totals)/size for k in range(2,6))
    full = means[-1]
    omitted = [(full*size-F(r[-1],r[1]))/(size-1) for r in totals] if size > 1 else []
    values = [full]+omitted
    def decide(n):
        if size < 12 or n < 150:
            return 'insufficient'
        if 2*min(values) >= 1:
            return 'permits'
        return 'excludes' if 2*max(values) < 1 else 'mixed'
    return (size, lines, words, means,
            (min(omitted),max(omitted)) if omitted else None,
            decide(words), decide(lines), decide(min(words,lines)))


def oracle(row):
    _, _, widths, matrix = row
    h = len(widths)
    ids = range(h)
    def score(seq):
        return sum(matrix[i][j] for j,i in enumerate(seq))
    all_paths = list(product(ids, repeat=h))
    return (h, sum(widths), score(ids), max(map(score,permutations(ids))),
            max(map(score,all_paths)),
            max(score(a) for a in all_paths if all(i<=j for j,i in enumerate(a))))


def test():
    def toy(m, width=4):
        n = len(m)
        return tuple(range(1,2*n,2)),(width,)*n,(width,)*n,m
    def uniform(x):
        return toy(((x,x),(x,x)))
    for a,b,c,d in product(range(1,6),range(1,5),range(1,6),range(1,5)):
        row = ((1,7),(4,6),(7,4),((a,b),(c,d)))
        assert page(row) == oracle(row)
    for m, expected in [(((1,5,5),(1,1,1),(1,1,1)),11),
                        (((1,1,1),(1,1,1),(5,5,1)),3)]:
        assert page(toy(m,5)) == oracle(toy(m,5)) == (3,15,3,7,11,expected)
    # Equal groups and pooled totals disagree.
    result = reduce_toy([[uniform(1)]*3,[uniform(3)]])
    assert result[3] == (F(1,2),)*4 and result[4] == (F(1,4),F(3,4))
    assert F(3*2+6,4*8) == F(3,8)
    assert result[-1] == 'insufficient'
    for x, expected in [(2,'permits'),(1,'excludes')]:
        for mult, line_rule in [(1,'insufficient'),(6,'insufficient'),(7,expected)]:
            result = reduce_toy([[uniform(x)]*mult for _ in range(12)])
            assert result[-3:] == (('insufficient' if mult==1 else expected),line_rule,line_rule)
    g = [[uniform(x)]*7 for x in [1,3]+[2]*10]
    result = reduce_toy(g)
    rates = [F(1,4),F(3,4)]+[F(1,2)]*10
    leave = [sum(rates[:i]+rates[i+1:])/11 for i in range(12)]
    assert result[4] == (min(leave),max(leave)) and result[-3:] == ('mixed',)*3
    # Exact 150-line threshold, 12 groups. One missing line loses support.
    groups = [[uniform(2)]*6 for _ in range(12)]
    groups[0] += [toy(((2,)*3,)*3)]*2
    assert reduce_toy(groups)[1:3] == (150,600) and reduce_toy(groups)[-1]=='permits'
    groups[0][-1] = uniform(2)
    assert reduce_toy(groups)[-3:] == ('permits','insufficient','insufficient')
    row = uniform(2)
    for k, bad in [(0,(3,1)),(0,(1,1)),(0,(2,3)),(1,(4,)),(2,(3,4)),
                   (3,((1,), (1,1))),(3,((True,1),(1,1))),
                   (3,((5,1),(1,1))),(3,((0,1),(1,1)))]:
        try:
            reduce_toy([[row[:k]+(bad,)+row[k+1:]]])
        except ValueError:
            continue
        raise AssertionError
    print('PASS: 400 unequal-width matrices, reversal, weights, support, ties, omissions, refusals')


if __name__ == '__main__':
    test()
