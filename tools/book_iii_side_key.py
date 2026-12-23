"""Bounded, certificate-checked historical control. No native word input."""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
from random import Random
import hashlib
import json
import sequential_print_feasibility as seq

ROOT = seq.ROOT
OUT = ROOT / "results/feasibility/book_iii_side_key.json"
GEOM = ROOT / "results/feasibility/workshop_sparse_roster.json"


def bits(n):
    while n:
        bit = n & -n
        yield bit
        n ^= bit


def representatives(dom):
    owners = {}
    def augment(t, seen):
        for b in bits(dom[t]):
            if b in seen:
                continue
            seen.add(b)
            if b not in owners or augment(owners[b], seen):
                owners[b] = t
                return True
        return False
    if all(augment(t, set()) for t in sorted(dom, key=lambda t: dom[t].bit_count())):
        return {t: b.bit_length()-1 for b,t in owners.items()}
    return None


def by_line(lines):
    groups = []
    for line in lines:
        d = defaultdict(list)
        for i,t in enumerate(line):
            d[t].append(i)
        groups.append(d)
    return groups


def search(lines, stocks, cap):
    groups = by_line(lines)
    freq = Counter(t for line in lines for t in line)
    common = {t for t in freq if freq[t] > 1}
    remaining = list(range(len(lines)))
    assigned = set()
    order = []
    while remaining:
        j = max(remaining, key=lambda i: (len(assigned & groups[i].keys()),
                                          len(common & groups[i].keys()), -i))
        order.append(j)
        assigned.update(groups[j])
        remaining.remove(j)
    phases = [None]*len(lines)
    length = len(stocks)
    nodes = 0
    stopped = False

    def visit(depth, domains):
        nonlocal nodes, stopped
        if nodes >= cap:
            stopped = True
            return None
        nodes += 1
        if depth == len(order):
            all_domains = domains.copy()
            for j,line in enumerate(lines):
                for i,t in enumerate(line):
                    if t not in common:
                        all_domains[t] = stocks[(phases[j]+i)%length]
            m = representatives(all_domains)
            return (phases.copy(),m) if m is not None else None
        j = order[depth]
        active = [(t,idx) for t,idx in groups[j].items() if t in common]
        for phase in range(length):
            updated = {}
            for t,idx in active:
                d = stocks[(phase+idx[0])%length]
                for i in idx[1:]:
                    d &= stocks[(phase+i)%length]
                if t in domains:
                    d &= domains[t]
                if not d:
                    break
                updated[t] = d
            else:
                phases[j] = phase
                found = visit(depth+1, domains | updated)
                if found is not None or stopped:
                    return found
        return None
    witness = visit(0,{})
    return witness, stopped, nodes


def verify(lines, stock_sets, witness):
    starts, key = witness
    assert len(starts) == len(lines) and len(set(key.values())) == len(key)
    assert set(key) == set(t for line in lines for t in line)
    for line, start in zip(lines,starts):
        assert 0 <= start < len(stock_sets)
        for i,t in enumerate(line):
            assert key[t] in stock_sets[(start+i)%len(stock_sets)]


def toy():
    count = 0
    # Independently enumerate injections and line strings by direct set membership.
    for stocks in product(range(1,8),repeat=3):
        sets = [{k for k in range(3) if col & (1<<k)} for col in stocks]
        for p in [(0,1,1,0),(0,1,1,2),(0,0,1,1),(0,1,0,1)]:
            lines = (p[:2],p[2:])
            oracle = False
            for values in permutations(range(3),len(set(p))):
                if all(any(all(values[t] in sets[(s+i)%3] for i,t in enumerate(line))
                           for s in range(3)) for line in lines):
                    oracle = True
                    break
            w,cap,_ = search(lines,stocks,100)
            assert not cap and (w is not None) == oracle
            if w:
                verify(lines,sets,w)
            count += 1
    assert search([[0,1],[1,0]],[1,2,4],100)[0] is None
    assert search([[0,1],[1,2]],[1,2,4],100)[0] is not None
    # One unresolved cell cannot make three distinct symbols in a two-entry column.
    assert all(search([[0,1],[2]],[1|(1<<x)],100)[0] is None for x in range(4))
    assert search([[0,1],[2]],[15],100)[0] is not None
    return count


def challenge(lines):
    for j,line in enumerate(lines):
        inside = Counter(line)
        others = [Counter(l) for k,l in enumerate(lines) if k != j]
        def support(t):
            return sum(c[t] for c in others), sum(t in c for c in others)
        for i,k in combinations(range(1,len(line)-1),2):
            a,b = line[i],line[k]
            if a != b and inside[a] == inside[b] == 1 and support(a) == support(b) and support(a)[0]:
                other = [l.copy() for l in lines]
                other[j][i],other[j][k] = b,a
                return other
    return None


def main():
    oracle_tests = toy()
    cells,(verified,generous,swapped),_,_,plain = seq.sources()
    words = sorted({w for col in cells for forms in col.values() for w in forms})
    indices = {w:i for i,w in enumerate(words)}
    sets = [{indices[w] for forms in col.values() for w in forms} for col in cells]
    assert hashlib.sha256(GEOM.read_bytes()).hexdigest() == 'ab3c70531102fa9d6f342950e49e5a91776e87e670890bcd0b3bac20695c5520'
    geometry = json.loads(GEOM.read_bytes())['pages']
    examples = {}
    def test(lines,label):
        charges = []
        for h,stocks in enumerate([verified, verified[:36]+[verified[37],verified[36]]+verified[38:]]):
            w,cap,n = search(lines,stocks,120)
            charges.append(n)
            if w:
                ss = sets if h == 0 else sets[:36]+[sets[37],sets[36]]+sets[38:]
                verify(lines,ss,w)
                if label not in examples:
                    starts,mapping = w
                    examples[label] = dict(lines=lines, order=h, starts=starts,
                                           names={t:words[c] for t,c in mapping.items()})
                return 'fit',charges
        statuses = []
        for stocks in [generous,swapped]:
            w,cap,n = search(lines,stocks,120)
            charges.append(n)
            if w:
                return 'relaxed witness only',charges
            statuses.append(cap)
        return ('node cap' if any(statuses) else 'impossible'),charges
    records = []
    for seed in range(612120,612130):
        rng = Random(seed)
        for side,rows in geometry.items():
            lines,starts = [],[]
            for _,length,*_ in rows:
                while True:
                    offset = rng.randrange(len(plain)-length+1)
                    phase = rng.randrange(132)
                    choices = [cells[(phase+i)%132].get(c,[]) for i,c in enumerate(plain[offset:offset+length])]
                    if all(choices):
                        break
                lines.append([rng.choice(opts) for opts in choices])
                starts.append(phase)
            vocab = sorted(set(w for l in lines for w in l))
            rng.shuffle(vocab)
            ids = {w:i for i,w in enumerate(vocab)}
            true = [[ids[w] for w in l] for l in lines]
            verify(true,sets,(starts,{i:indices[w] for w,i in ids.items()}))
            hard,recoded = [],[]
            for line in true:
                counts = Counter(line)
                m = {}
                for count in sorted(set(counts.values())):
                    old = [t for t in counts if counts[t]==count]
                    new = old.copy()
                    rng.shuffle(new)
                    m.update(zip(old,new))
                hard.append([m[t] for t in line])
                assert Counter(hard[-1]) == counts and seq.anonymous(hard[-1]) == seq.anonymous(line)
                m = dict(zip(counts,rng.sample(range(len(ids)),len(counts))))
                recoded.append([m[t] for t in line])
            row = dict(seed=seed,side=side)
            for label,panel in [('genuine',true),('hard',hard),('independent',recoded)]:
                row[label],row[label+'_nodes'] = test(panel,label)
            alt = challenge(true)
            row['swap'] = test(alt,'swap')[0] if alt is not None else 'no offer'
            records.append(row)
        OUT.write_text(json.dumps(dict(oracle_tests=oracle_tests,records=records,examples=examples),indent=1)+'\n',encoding='utf8')
        print(seed,flush=True)


if __name__ == '__main__':
    main()
