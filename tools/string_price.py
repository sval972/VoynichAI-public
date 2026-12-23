"""Word-internal strings. Exact integer price evaluation and bounded price search."""
from collections import defaultdict
from itertools import accumulate
from bisect import bisect_right


def index(words):
    assert words and all(type(w) is bytes and w for w in words)
    offsets = defaultdict(list)
    base = 0
    for w in words:
        for i in range(len(w)):
            for j in range(i+1,len(w)+1):
                offsets[w[i:j]].append(base+i)
        base += len(w)
    return [(t, starts, [bisect_right(starts, i-len(t)) for i in starts])
            for t, starts in sorted(offsets.items())]


def bid(prefix, scale, entry):
    t, starts, prev = entry
    k = len(t)
    dp = [0]
    for i, j in zip(starts, prev):
        dp.append(max(dp[-1],dp[j]+prefix[i+k]-prefix[i]-scale))
    return dp


def evaluate(table, k, p, scale):
    pref = list(accumulate(p,initial=0))
    ranked = sorted(((bid(pref,scale,item)[-1], i) for i,item in enumerate(table)), reverse=True)
    delta = [0]*(len(p)+1)
    val = pref[-1]
    for gain, ix in ranked[:k]:
        if gain == 0:
            break
        val -= gain
        entry = table[ix]
        t, at, prev = entry
        dp = bid(pref,scale,entry)
        j = len(at)
        while j:
            if dp[j-1] == dp[j]:
                j -= 1
                continue
            a = at[j-1]
            delta[a] += 1
            delta[a+len(t)] -= 1
            j = prev[j-1]
    return val, [1-v for v in list(accumulate(delta))[:-1]]


def search(words, k, rounds=200, upper=None, scale=100000):
    assert type(k) is int and k>=0 and rounds>0 and scale>=1
    n = sum(map(len, words))
    table = index(words)
    p = [scale]*n
    best, q = None, None
    # Without a supplied tiling, target a contradiction (more than n units).
    ceiling = n+1 if upper is None else upper
    for j in range(rounds):
        val, grad = evaluate(table, k, p, scale)
        if best is None or val>best:
            best, q = val,p
        norm = sum(x*x for x in grad)
        if not norm or val > (ceiling-1)*scale:
            break
        # Polyak-type target, shrunk across the fixed iteration budget.
        h = max(1, (ceiling*scale-val)*rounds//(norm*(rounds+7*j)))
        p = [x+h*d for x,d in zip(p,grad)]
    return dict(prices=q,scale=scale,numerator=best,steps=j+1,lower=-(-best//scale))


def tile(words, book):
    answers = []
    for w in words:
        best = [()] + [None]*len(w)
        for end in range(1,len(w)+1):
            for start in range(end):
                if best[start] is None or w[start:end] not in book:
                    continue
                x = best[start]+(w[start:end],)
                if best[end] is None or len(x)<len(best[end]):
                    best[end] = x
        if best[-1] is None:
            return None
        answers.append(best[-1])
    return answers
