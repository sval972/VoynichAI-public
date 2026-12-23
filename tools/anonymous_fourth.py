"""Anonymous fourth spelling, exposed practice. Invoke one stage per process."""
import json
import os
import re
import sys
import threading
import time
import unicodedata
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'tmp/fourth_practice_20261216'
SRC = ROOT / 'results/preparation/brumbaugh_numeral_control.json'
PIN = '83639c8a7fb2a7e21f12b938cdfa93ec5e73a26975ec8a1107226102a3a2e97c'
OUT = ROOT / 'results/preparation/anonymous_fourth.json'
ABC = 'abcdefghijklmnopqrstuvwxyz'
SOURCES = ('M', 'P.20', 'P.27')
CONDITIONS = ('full', 'drop1', 'drop2', 'drop3', 'other')
PAIRS = tuple(combinations(range(3), 2))


def pack(x):
    return (json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':'))+'\n').encode()


def digest(b):
    return sha256(b).hexdigest()


def label(*args):
    return digest(pack(['anonymous-fourth-practice-v1', *args]))


def crypto(i):
    return dict(zip(ABC, sorted(range(26), key=lambda j: label('handle', i, j)), strict=True))


def locked(file, data):
    with file.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    assert file.read_bytes() == data


def save(name, records, parents):
    data = pack(records)
    assert len(data) < 8*2**20
    locked(WORK / name, data)
    seal = dict(program=digest(Path(__file__).read_bytes()), inventory=PIN, stage=name, parents=parents,
                payload=digest(data), bytes=len(data), n=len(records), cpu=time.process_time())
    locked(WORK / (name+'.seal'), pack(seal))
    print(name, digest(pack(seal)), seal['n'], seal['bytes'], seal['cpu'])


def load(name, parents):
    seal = (WORK / (name+'.seal')).read_bytes()
    m = json.loads(seal)
    data = (WORK / name).read_bytes()
    assert (m['stage'], m['inventory'], m['program']) == (name, PIN, digest(Path(__file__).read_bytes()))
    assert (m['payload'], m['bytes'], m['parents']) == (digest(data), len(data), parents)
    records = json.loads(data)
    assert len(records) == m['n']
    return records, digest(seal)


def norm(s):
    t = ''.join(c for c in unicodedata.normalize('NFD', s.lower())
                if c != ' ' and not unicodedata.combining(c))
    assert re.fullmatch('[a-z]+', t)
    return t


def allocation():
    raw = SRC.read_bytes()
    assert digest(raw) == PIN
    base = json.loads(raw)
    rows = base['inventory']
    excluded = set(map(tuple, base['exposed']))
    assert len(rows) == 369 and len(excluded) == 8 and excluded <= set(map(tuple, rows))
    chosen = {}
    banks = {'M': set(), 'P': set()}
    for rid, spelling in rows:
        g, n = rid.rsplit('.', 1)
        assert g in SOURCES and n.isnumeric()
        word = norm(spelling)
        banks[g[0]].add(word)
        if (rid, spelling) not in excluded:
            chosen.setdefault((g, int(n)), word)
    banks['all'] = banks['M'] | banks['P']
    assert len(banks['all']) == 354
    batches, sizes = [], {}
    for g, expected in zip(SOURCES, (75, 95, 105), strict=True):
        ids = sorted(k for k in chosen if k[0] == g)
        assert len(ids) == expected
        sizes[g] = [len(ids), len(ids)//4, len(ids)%4]
        batches.extend([tuple(ids[j:j+4]) for j in range(0, len(ids)-3, 4)])
    assert len(set(k for batch in batches for k in batch)) == 4*len(batches)
    return chosen, banks, batches, sizes


def sets(banks, g, clues):
    full = banks['all']
    return [full, *(full-{s} for s in clues), banks['P' if g=='M' else 'M']]


def signature(seq):
    seen = {}
    return tuple(seen.setdefault(c, len(seen)) for c in seq)


def options(clue, dictionary):
    sig = signature(clue)
    return [dict(zip(clue, w)) for w in dictionary if len(w) == len(clue) and signature(w) == sig]


def join(parts, current=None):
    if not parts:
        yield current
        return
    for d in parts[0]:
        if current is None:
            yield from join(parts[1:], d)
        elif all(current.get(h, c) == c for h, c in d.items()):
            m = current | d
            if len(m) == len(set(m.values())):
                yield from join(parts[1:], m)


def intersect(maps, alphabet):
    # A full permutation can freely assign any >=2 remaining letters.
    n = len(alphabet)
    size = 0
    calls = None
    for m in maps:
        size += 1
        if len(m) == n-1:
            h, = set(range(n))-m.keys()
            v, = set(alphabet)-set(m.values())
            m = m | {h:v}
        if calls is None:
            calls = m.copy()
        else:
            calls = {h:c for h,c in calls.items() if m.get(h)==c}
    return dict(table=[(calls or {}).get(h) for h in range(n)], empty=size==0)


def solve(clues, dictionary, alphabet=ABC):
    assert len(clues) == 3 and all(clues) and len(dictionary) == len(set(dictionary))
    n = len(alphabet)
    seen = [set(c) for c in clues]
    assert set.union(*seen) <= set(range(n))
    parts = [options(x, dictionary) for x in clues]
    pairs = [intersect(join([parts[i],parts[j]]),alphabet) for i,j in PAIRS]
    strict = intersect(join(sorted(parts,key=len)),alphabet)
    valid = [r for r in pairs if not r['empty']]
    coverage = set(range(n)) if valid else set()
    for (i,j), r in zip(PAIRS,pairs):
        mask = seen[i] | seen[j]
        if not r['empty'] and len(mask) < n-1:
            coverage &= mask
    table = []
    for h in range(n):
        s = {r['table'][h] for r in valid}
        t = next(iter(s)) if len(s)==1 else None
        assert t is None or h in coverage
        table.append(t)
    robust = dict(table=table, empty=not valid)
    if not strict['empty']:
        assert len(valid) == 3
        assert all(v is None or v == w for v,w in zip(table, strict['table']))
    return dict(robust=robust, strict=strict, first=pairs[0],
                pairs=len(valid), bound=sorted(coverage))


def prepare():
    chosen, banks, batches, _ = allocation()
    offers, oracle = {}, {}
    for i, batch in enumerate(batches):
        words = [chosen[k] for k in batch[:3]]
        key = crypto(i)
        seq = [[key[c] for c in s] for s in words]
        # An independent plaintext-clue control, never sent to solve or fit.
        known = {h:c for x,w in zip(seq,words) for h,c in zip(x,w)}
        oracle[label('oracle',i)] = intersect([known], ABC)
        for arm, bank in zip(CONDITIONS,sets(banks,batch[0][0],words),strict=True):
            offers[label('offer',i,arm)] = [seq,sorted(bank)]
    assert len(offers)==5*len(batches) and len(oracle)==len(batches)
    save('oracle', oracle, [])
    save('offers', offers, [])


def fit():
    offers, seal = load('offers',[])
    calls = {k:solve(*v) for k,v in offers.items()}
    save('tables',calls,[seal])


def grade_table(table, ciphertext, truth):
    # The prediction has no access to the dictionary or fourth spelling.
    output = [table[h] for h in ciphertext]
    flags = [2 if p is None else int(p!=c) for p,c in zip(output,truth,strict=True)]
    byhandle = dict(zip(ciphertext,flags))
    assert all(byhandle[h]==f for h,f in zip(ciphertext,flags))
    return [v.count(j) for v in (flags,list(byhandle.values())) for j in range(3)]


def summarize(rows):
    n = len(rows)
    out = dict(n=n, letters=sum(len(t['name']) for t in rows), types=len(set(t['name'] for t in rows)),
               repeated_clue=sum(t['duplicate'] for t in rows), spilled=sum(t['spill'] for t in rows),
               target_present=sum(t['present'] for t in rows), guaranteed=sum(t['members']>=2 for t in rows),
               members=[sum(t['members']==i for t in rows) for i in range(4)],
               pairs=[sum(t['pairs']==i for t in rows) for i in range(4)],
               cap=sum(t['cap'] for t in rows), arms={})
    for arm in rows[0]['scores']:
        bytype = defaultdict(list)
        scores = []
        for t in rows:
            score = t['scores'][arm]
            bytype[t['name']].append(score)
            scores.append(score)
        totals = list(map(sum,zip(*scores)))
        assert sum(totals[:3])==out['letters'] and sum(totals[3:])==sum(len(set(t['name'])) for t in rows)
        out['arms'][arm] = dict(counts=totals,empty=sum(t['empty'][arm] for t in rows),
            complete=sum(b==c==0 for a,b,c,*_ in scores),
            wrong=sum(b>0 for a,b,c,*_ in scores),
            silent=sum(a+b==0 for a,b,c,*_ in scores),
            exact_types=sum(all(s[1]==s[2]==0 for s in vs) for vs in bytype.values()),
            error_types=sum(any(s[1] for s in vs) for vs in bytype.values()),
            silent_types=sum(all(s[0]+s[1]==0 for s in vs) for vs in bytype.values()))
    return out


def grade():
    offer_seal = digest((WORK/'offers.seal').read_bytes())
    tables, t_seal = load('tables',[offer_seal])
    oracle, o_seal = load('oracle',[])
    chosen,banks,batches,sizes = allocation()
    assert len(tables)==5*len(batches) and len(oracle)==len(batches)
    freq = Counter(chosen[batch[3]] for batch in batches)
    all_used = Counter(chosen[k] for batch in batches for k in batch)
    observations = []
    for i,batch in enumerate(batches):
        g = batch[0][0]
        clues = [chosen[k] for k in batch[:3]]
        name = chosen[batch[3]]
        key = crypto(i)
        x = [key[c] for c in name]
        for arm, bank in zip(CONDITIONS,sets(banks,g,clues),strict=True):
            t = tables[label('offer',i,arm)]
            models = dict(robust=t['robust'],strict=t['strict'])
            if arm != 'other':
                models.update(first=t['first'],oracle=oracle[label('oracle',i)])
            scores = {k:grade_table(m['table'],x,name) for k,m in models.items()}
            actual = [w in bank for w in clues]
            members = sum(actual)
            guards = dict(robust=members>=2, strict=members==3, first=all(actual[:2]), oracle=True)
            for k,m in models.items():
                if guards[k]:
                    assert not m['empty'] and all(m['table'][h] in (None,c) for c,h in key.items())
                    assert scores[k][1]==0
                if m['empty']:
                    assert scores[k][2]==len(x) and not any(m['table'])
            if arm!='other':
                shared = set(''.join(clues))
                assert scores['oracle'][0]==sum(c in shared or len(shared)==25 for c in name)
            assert t['pairs']>=members*(members-1)//2
            cap = sum(h in t['bound'] for h in x)
            assert cap>=scores['robust'][0]+scores['robust'][1]
            observations.append(dict(source=g, arm=arm, name=name, length=len(name), members=members,
                first_members=all(actual[:2]), duplicate=len(set(clues))<3,
                spill=arm.startswith('drop') and members<2, pairs=t['pairs'], cap=cap,
                repeat=freq[name]>1, in_batch=name in clues, reuse=all_used[name]>1,
                present=name in bank, scores=scores, empty={k:m['empty'] for k,m in models.items()}))
    summaries = {}
    for g in (*SOURCES,'P','both'):
        group = summaries[g] = {}
        for arm in CONDITIONS:
            rows = [t for t in observations if (g=='both' or t['source'].startswith(g)) and t['arm']==arm]
            group[arm] = dict(total=summarize(rows))
            for field in ('members','first_members','pairs','repeat','reuse','in_batch','present'):
                group[arm][field] = {str(k):summarize([t for t in rows if t[field]==k])
                                     for k in sorted({t[field] for t in rows})}
    advance = {}
    for g in ('M','P'):
        q = summaries[g]['other']['total']
        c,w,a = q['arms']['robust']['counts'][:3]
        advance[g] = (2*c>=q['letters'] and w==0)
    public = [{k:v for k,v in t.items() if k!='name'} for t in observations]
    public.sort(key=lambda v:digest(pack(v)))
    result = dict(code=digest(Path(__file__).read_bytes()), source=PIN, stages=[offer_seal,t_seal,o_seal],
                  sizes=sizes, banks={g:len(b) for g,b in banks.items()}, summaries=summaries,
                  cross_pass=advance, advance=all(advance.values()), cases=public)
    for stage,s in zip(('offers','tables','oracle'),result['stages']):
        assert digest((WORK/(stage+'.seal')).read_bytes())==s
    data = pack(result)
    assert len(data)<2**20
    locked(OUT,data)
    save('graded',dict(result=digest(data)),result['stages'])
    print('complete',len(observations),len(data),digest(data))


def brute(clues,bank,alphabet):
    good = {k:[] for k in ('robust','strict','first')}
    possible = set()
    for key in permutations(alphabet):
        hits = [''.join(key[h] for h in seq) in bank for seq in clues]
        if sum(hits)>=2:
            good['robust'].append(key)
        if all(hits):
            good['strict'].append(key)
        if all(hits[:2]):
            good['first'].append(key)
        possible.update(p for p in PAIRS if all(hits[j] for j in p))
    def unanimous(maps):
        return dict(empty=not maps, table=[
            col[0] if col and len(set(col))==1 else None
            for col in ([m[j] for m in maps] for j in range(len(alphabet)))])
    return {k:unanimous(m) for k,m in good.items()},len(possible)


def tests():
    assert norm('Jú I V')=='juiv'
    cases = 0
    for abc in ('ab','abc','abcd'):
        k = len(abc)
        lex = [''.join(t) for t in product(abc,repeat=2)]
        banks = [[],lex,lex[:k+1],lex[::2],lex[-2:]]
        if k==2:
            banks = [[w for i,w in enumerate(lex) if j>>i&1] for j in range(16)]
        ren = tuple((1-h)%k for h in range(k))
        for clues in product(product(range(k),repeat=2), repeat=3):
            for bank in banks:
                q = solve(clues,bank,abc)
                direct, num = brute(clues,bank,abc)
                assert num==q['pairs'] and all(q[arm]==v for arm,v in direct.items())
                r = solve([[ren[h] for h in x] for x in clues],bank[::-1],abc)
                assert num==r['pairs'] and {ren[h] for h in q['bound']}==set(r['bound'])
                for arm,v in direct.items():
                    assert r[arm]['empty']==v['empty'] and [r[arm]['table'][h] for h in ren]==v['table']
                cases += 1
    # Strict can call and two pair consensuses can agree, yet the third can swap.
    x = solve([[0,0],[0,1],[1,0]],['aa','ab','ba'],'abc')
    assert x['pairs']==3 and x['strict']['table']==['a','b','c']
    assert x['robust']['table']==[None,None,'c']
    # The only live pair forces a once-supported letter and the last unused one.
    y = solve([[0,0],[1],[2,2,2]],['aa','b'],'abc')
    assert y['pairs']==1 and y['robust']['table']==['a','b','c']
    assert solve([[0,0],[1],[2,2,2]],['aa','b'],'abcd')['robust']['table']==['a','b',None,None]
    # Two true names absent. Repeated clues can fit the wrong letter.
    z = solve([[0],[0],[1,1]],['b','bb'],'abc')
    assert z['robust']['table']==['b',None,None] and z['pairs']==1
    assert solve([[0],[1],[2]],['a'],'abc')['robust']['empty']
    assert grade_table(['b',None,'c'],[1,0,0,2],'baac')==[1,2,1,1,1,1]
    assert sets({'all':{'a','b'},'P':{'x'}},'M',['a','a','b'])[1:]==[{'b'},{'b'},{'a'},{'x'}]
    print('checked',cases,'direct and relabeled, plus adversarial fixtures')


def monitor():
    while True:
        if time.process_time()>=50 or time.monotonic()-T0>=90:
            os._exit(76)
        time.sleep(.05)


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and Path.cwd()==ROOT
    T0 = time.monotonic()
    threading.Thread(target=monitor,daemon=True).start()
    action, = sys.argv[1:]
    if action=='tests':
        tests()
    else:
        assert action in ('prepare','fit','grade') and not OUT.exists()
        if action=='prepare':
            WORK.mkdir()
        locked(WORK/(action+'.began'),b'practice only\n')
        {'prepare':prepare,'fit':fit,'grade':grade}[action]()
    print('cpu',time.process_time())
