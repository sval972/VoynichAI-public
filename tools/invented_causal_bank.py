"""Invented pages and six published scalar rows only. No project inputs."""
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product


def compatible(a, b):
    short, long = sorted((a, b), key=len)
    gap = len(long) - len(short)
    return any(long[:k] + long[k+gap:] == short for k in range(len(short)+1))


@lru_cache(None)
def visible(donor, target):
    if not donor or not target:
        return 0
    return max([visible(donor[1:], target)] +
               [1 + visible(donor[1:], target[:j]+target[j+1:])
                for j, t in enumerate(target) if compatible(donor[0], t)])


def page(pairs):
    donors, targets = zip(*pairs)
    ids = range(len(pairs))
    matrix = [[min(len(t), visible(d, t)+1) for t in targets] for d in donors]
    def score(assignment):
        return sum(matrix[i][j] for j, i in enumerate(assignment))
    pred = score(ids)
    once = max(map(score, permutations(ids)))
    free = sum(max(col) for col in zip(*matrix))
    visible_pool = sum(visible(''.join(donors), t) for t in targets)
    causal = sum(max(matrix[i][j] for i in range(j+1)) for j in ids)
    assert causal == max(map(score, product(*(range(j+1) for j in ids))))
    assert [a for a in permutations(ids) if all(i <= j for j, i in enumerate(a))] == [tuple(ids)]
    assert pred <= causal <= free
    return (pred, once, free, visible_pool), causal


def check():
    # Letters in these fixtures stand for whole one-character words.
    assert compatible('ab', 'axxb') and not compatible('ab', 'ba')
    assert not compatible('a', 'b')
    demo = (('aaaaa','ccccc'), ('bbbbb','aaaaa'), ('bbbbb','aaaaa'))
    assert page(demo) == ((3, 7, 11, 10), 11)
    assert page(demo[::-1]) == ((3, 7, 11, 10), 3)
    choices = ('aaaa','bbbb','aabb')
    count = flips = 0
    for h in (2, 3):
        for pairs in product(product(choices, repeat=2), repeat=h):
            old, f = page(pairs)
            back, r = page(pairs[::-1])
            assert old == back and old[0] + old[2] <= f+r <= 2*old[2]
            flips += (f >= 2*h) != (r >= 2*h)
            count += 1
    assert flips
    print('invented pages, threshold differences', count, flips)


def bounds():
    # Rates in tenths of a percentage point, from E2338 report only.
    for label,pages,n,p,b,r in [('all',11,236,436,478,521),('FI',44,2381,402,496,542),
                               ('FZ',11,265,425,478,518),('F',90,5564,384,495,553),
                               ('I',68,5449,387,506,560),('Z',25,774,396,481,516)]:
        m = n-8*pages+4
        floors = [Fraction(max(0,999-2*z)*m,20*(m-1)) for z in (p,b)]
        share = Fraction(100*(999-2*p),2*(r-p))
        print(label,2*pages,n//4,[int(x*1000)/1000 for x in floors],int(share*100)/100)


if __name__ == '__main__':
    check()
    bounds()
