"""Invented examples only. Budget = number of observed signs."""
from collections import Counter
from itertools import combinations, product
from time import process_time


class Limit(Exception):
    pass


def peel(words):
    keep = set(''.join(words))
    while True:
        edges = [keep.intersection(w) for w in words]
        drop = {next(iter(e)) for e in edges if len(e) == 1}
        if not drop:
            return sorted(keep)
        keep -= drop


def certify(words, parses):
    assert len(words) == len(parses)
    assert all(p and all(p) and ''.join(p) == w for p,w in zip(parses, words))
    used = set().union(*parses)
    assert len(used) <= len(set(''.join(words))) and any(len(t)>1 for t in used)


def solve(words, limit=100000):
    assert words and all(words)
    alphabet = set(''.join(words))
    ticks = 0

    def charge():
        nonlocal ticks
        ticks += 1
        if ticks > limit:
            raise Limit

    def spell(book):
        paths = []
        for w in words:
            dp = {0: ()}
            for i in range(len(w)):
                if i in dp:
                    for t in sorted(book):
                        charge()
                        if w.startswith(t,i):
                            dp[i+len(t)] = dp[i]+(t,)
            if len(w) not in dp:
                return None
            paths.append(dp[len(w)])
        certify(words, paths)
        return paths

    def multi(S):
        families = []
        for w in words:
            opts = set()
            def step(i, pieces):
                charge()
                while i < len(w) and w[i] not in S:
                    i += 1
                if i == len(w):
                    opts.add(pieces)
                    return
                diff = False
                for j in range(i+1,len(w)):
                    charge()
                    if w[j] in S:
                        diff |= w[i] != w[j]
                        if diff:
                            more = pieces | {w[i:j+1]}
                            if len(more) <= len(S):
                                step(j+1,more)
            step(0,frozenset())
            if not opts:
                return None
            if frozenset() not in opts:
                families.append((w,sorted(opts,key=lambda s:(len(s),sorted(s)))))
        failed = set()

        def search(book):
            charge()
            if book in failed:
                return None
            choice = None
            for w,opts in families:
                pending = []
                for opt in opts:
                    charge()
                    if opt <= book:
                        break
                    if len(opt | book) <= len(S):
                        pending.append(opt)
                else:
                    if not pending:
                        failed.add(book)
                        return None
                    key = (len(pending),len(w),w)
                    if choice is None or key < choice[0]:
                        choice = key,pending
            if choice is None:
                result = spell((alphabet-S) | book)
                assert result
                return result
            for path in choice[1]:
                found = search(book | path)
                if found:
                    return found
            failed.add(book)
            return None
        return search(frozenset())

    try:
        if len(words)>100 or max(map(len,words))>50 or len(alphabet)>12:
            raise Limit
        for x in sorted(alphabet):
            w = min((w for w in words if x in w),key=lambda w:(len(w),w))
            for i in range(len(w)):
                for j in range(i+2,len(w)+1):
                    charge()
                    if x in w[i:j]:
                        result = spell((alphabet-{x}) | {w[i:j]})
                        if result:
                            return 'one',result,ticks
        keep = peel(words)
        for m in range(2,len(keep)+1):
            for subset in combinations(keep,m):
                charge()
                S = set(subset)
                if any(len(S.intersection(w))==1 for w in words):
                    continue
                result = multi(S)
                if result:
                    return 'multi',result,ticks
        return 'literal',None,ticks
    except Limit:
        return 'unresolved',None,ticks


def direct(words):
    """Every substring book, no peeling, no assumption on missing literals."""
    pool = sorted({w[i:j] for w in words for i in range(len(w))
                   for j in range(i+1,len(w)+1)})
    checked = 0
    best = len(set(''.join(words)))
    compound = False
    for k in range(1,best+1):
        for book in combinations(pool,k):
            checked += 1
            seen = False
            for w in words:
                # D[i] = -1 unreachable, 0 all literal, 1 compound possible
                D = [0]+[-1]*len(w)
                for j in range(1,len(w)+1):
                    for i in range(j):
                        if D[i]>=0 and w[i:j] in book:
                            D[j] = max(D[j],D[i],int(j-i>1))
                if D[-1]<0:
                    break
                seen |= D[-1]==1
            else:
                best = min(best,k)
                compound |= seen
    return compound,best,checked


def main():
    start = process_time()
    assert __debug__
    counts = Counter()
    tested = peak = 0
    for n,length,limit in ((1,6,6),(2,3,4),(3,2,3)):
        forms = [''.join(p) for k in range(1,length+1)
                 for p in product('abc'[:n],repeat=k)]
        for size in range(1,limit+1):
            for W in combinations(forms,size):
                kind,proof,ticks = solve(W)
                peak = max(peak,ticks)
                possible,best,books = direct(W)
                tested += books
                assert kind!='unresolved' and possible==bool(proof)
                counts[kind] += 1
    print(counts, 'vocabularies',sum(counts.values()), 'books',tested,'peak',peak)
    assert sum(counts.values())==1831 and tested==51570
    print('prior unresolved literal/compound',counts['literal']-988,
          counts['multi']+counts['one']-536)
    for W in [('ab','ba','c','d'),('acb','bca','c'),('a','ab','ba'),
              ('ab','ba'),('aa','ab'),('a','b','ab'),('aaa','aaaa'),
              ('ababa','bab'),('ab','bc','ca'),('ab','ba','ab'),
              ('ab','ba','aba'),('abc','abcabc')]:
        kind,proof,ticks = solve(W)
        possible,best,_ = direct(W)
        assert kind!='unresolved' and possible==bool(proof)
        print(W,kind,proof,'minimum',best,'ticks',ticks)
    assert peel(('aa','ab'))==[]
    certify(('aa','ab'),[('aa',),('ab',)])
    assert peel(('ab','ba','aba'))==['a','b']
    assert solve(('ab','ba','aba'))[0]=='literal'
    assert solve(('ab','ba'),1)[0]=='unresolved'
    assert solve(('a'*51,))[0]=='unresolved'
    print('CPU',round(process_time()-start,3))


if __name__=='__main__':
    main()
