"""Independent integer checks for the two stock-margin proofs."""
from collections import Counter


def margins(words):
    assert words and len(set(words)) == len(words)
    out = Counter()
    for w in words:
        assert type(w) is str and w and not {"^", "$"}.intersection(w)
        out[len(w), "length"] += 1
        out[len(w), "start", w[0]] += 1
        out[len(w), "end", w[-1]] += 1
        for i in range(1, len(w)):
            out[len(w), i, w[i-1:i+1]] += 1
    return out


def check_lower(original, candidate, cert):
    assert set(original) != set(candidate) and margins(original) == margins(candidate)
    k = cert["lower"] - 1
    assert type(cert["lower"]) is int and k >= 0
    if k**3 < len(candidate):
        return
    prices = {}
    budgets = [Counter(), Counter(), Counter()]
    vocabulary = set(candidate)
    for w, role, piece, value in cert["charges"]:
        assert w in vocabulary and type(role) is int and 0 <= role < 3
        assert type(piece) is str and type(value) is int and value > 0
        assert (w, role, piece) not in prices
        prices[w,role,piece] = value
        budgets[role][piece] += value
    charge = 0
    for w in vocabulary:
        charge += min(prices.get((w,0,w[:i]),0) + prices.get((w,1,w[i:j]),0)
                      + prices.get((w,2,w[j:]),0)
                      for i in range(len(w)+1) for j in range(i,len(w)+1))
    assert charge > sum(sum(sorted(b.values(),reverse=True)[:k]) for b in budgets)


def graph_counts(words):
    m = margins(words)
    counts = {}
    for n in sorted(set(map(len, words))):
        prev = {w[0]: 1 for w in words if len(w) == n}
        for i in range(1,n):
            curr = Counter()
            for ab in {w[i-1:i+1] for w in words if len(w) == n}:
                curr[ab[1]] += prev[ab[0]]
            prev = curr
        counts[n] = sum(val for letter,val in prev.items() if m[n,"end",letter])
    return counts


def check_universal(words, stocks):
    """Walk the graph and three dictionary tries together; reject any uncovered path."""
    assert len(stocks) == 3 and max(map(len,stocks)) <= 103
    tries, finals = [], []
    for stock in stocks:
        transitions, accepting = [{}], set()
        for piece in stock:
            node = 0
            for ch in piece:
                if ch not in transitions[node]:
                    transitions[node][ch] = len(transitions)
                    transitions.append({})
                node = transitions[node][ch]
            accepting.add(node)
        tries.append(transitions)
        finals.append(accepting)
    def close(states):
        states = set(states)
        for r in range(2):
            if any(s == r and q in finals[s] for s,q in states):
                states.add((r+1,0))
        return frozenset(states)
    for n in sorted(set(map(len,words))):
        panel = [w for w in words if len(w)==n]
        states = {("",close({(0,0)}))}
        for i in range(n):
            adjacent = {(w[i-1] if i else "",w[i]) for w in panel}
            after = set()
            for prior, subset in states:
                for a,b in adjacent:
                    if a == prior:
                        nxt = close((r,tries[r][q][b]) for r,q in subset if b in tries[r][q])
                        if not nxt:
                            return False
                        after.add((b,nxt))
            states = after
        if any(not any(r==2 and q in finals[r] for r,q in subset) for _,subset in states):
            return False
    return True
