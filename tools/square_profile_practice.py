"""Anonymous square-capacity comparison. Project root, isolated -I -B."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from collections import Counter
from itertools import combinations, groupby
import hashlib
import json
import gzip
import subprocess
import free_hull_limits as limits

ROOT = HERE.parents[1]
OUT = ROOT/'results/preparation/square_profiles'
START = 'ea452e0a68769d4552c68edb5e9c530cca13b8b0d557f17316d70035ddebc4c9'
ABC = 'abcdefgilmnopqrstvxz'


def dump(x):
    return json.dumps(x, separators=(',', ':'), sort_keys=True, ensure_ascii=True).encode('ascii')


def digest(b):
    return hashlib.sha256(b).hexdigest()


def save(name, record):
    data = dump(record)
    assert len(data) < 2**20
    with (OUT/name).open('xb') as f:
        f.write(data)
    assert (OUT/name).read_bytes() == data


def freq(words):
    f = Counter(b''.join(words))
    d = Counter(x for w in words for x, y in zip(w, w[1:]) if x == y)
    return [(f[i], d[i]) for i in range(20)]


def check_profiles(words, expected):
    totals = [[0, 0] for _ in ABC]
    for w in words:
        assert w
        for key, run in groupby(w):
            k = len(list(run))
            totals[key][0] += k
            totals[key][1] += k-1
    assert [tuple(a) for a in totals] == expected


def shape(w):
    return tuple(w.index(x) for x in w)


def verify_change(words, alt, original, changed):
    assert len(words) == len(alt)
    check_profiles(alt, changed)
    assert list(map(sum, zip(*original))) == list(map(sum, zip(*changed)))
    assert [p[0] for p in original] == [p[0] for p in changed]
    assert sorted(changed) != sorted(original)
    assert len(set(alt)) == len(set(words))
    mapping = dict(zip(words, alt))
    assert all(mapping[w] == t and len(w) == len(t) and shape(w) == shape(t)
               for w, t in zip(words, alt))
    affected = [(w,t) for w,t in mapping.items() if w != t]
    assert len(affected) == 2
    sides = []
    for w, t in affected:
        (x, y), = set((x,y) for x,y in zip(w,t) if x != y)
        assert y not in w and x not in t
        sides.append((x,y))
    assert sides[0] == sides[1][::-1]


def changes(words):
    stock = Counter(words)
    base = freq(words)
    check_profiles(words, base)
    answers = [base]
    seen = {tuple(sorted(base))}
    by = {w: [(x, stock[w]*w.count(x), stock[w]*sum(a == b == x for a,b in zip(w,w[1:])))
              for x in sorted(set(w))] for w in stock}
    for w, z in combinations(sorted(stock), 2):
        for x, mass, p in by[w]:
            if x in z:
                continue
            for y, other, q in by[z]:
                if y in w or mass != other or p == q:
                    continue
                a, b = w.replace(bytes([x]), bytes([y])), z.replace(bytes([y]), bytes([x]))
                if a == b or {a,b} & (set(stock)-{w,z}):
                    continue
                alt = [{w:a,z:b}.get(t,t) for t in words]
                modified = freq(alt)
                signature = tuple(sorted(modified))
                if signature in seen:
                    continue
                verify_change(words, alt, base, modified)
                answers.append(modified)
                seen.add(signature)
                if len(answers) == 4:
                    return answers
    return answers


def encode(words, channel):
    if channel == 'A':
        table = [bytes([19-x]) for x in range(20)]
    elif channel == 'B':
        table = [bytes([20,x]) if x < 4 else bytes([x]) for x in range(20)]
    else:
        assert channel == 'C'
        table = [bytes(int(b) for b in format(x, '05b')) for x in range(20)]
    return [b''.join(table[x] for x in w) for w in words]


def verify_plant(words, tape, channel):
    # Independent inverse and equality of all true letter boundaries and identities.
    assert len(words) == len(tape)
    for target, w in zip(words, tape):
        decoded = []
        i = 0
        while i < len(w):
            if channel == 'C':
                assert i+5 <= len(w) and max(w[i:i+5]) <= 1
                decoded.append(sum(w[i+t] << (4-t) for t in range(5)))
                i += 5
            elif channel == 'A':
                decoded.append(19-w[i])
                i += 1
            else:
                marked = w[i] == 20
                i += marked
                assert (w[i] < 4) == marked
                decoded.append(w[i])
                i += 1
        assert bytes(decoded) == target


def order(n, label):
    return sorted(range(n), key=lambda i: digest(dump(['square-20261216-v1', label, i])))


def construct(collections):
    cases, metadata = [], []
    for book, tokens in collections:
        for n in (315,1154):
            words = [bytes(ABC.index(c) for c in w) for w in tokens[:n]]
            assert len(words) == n
            profiles = changes(words)
            for channel in 'ABC':
                tape = encode(words, channel)
                verify_plant(words, tape, channel)
                tag = [book,n,channel]
                arrays = [[a[i] for i in order(20, [tag,j])] for j,a in enumerate(profiles)]
                cases.append([[tape[i].hex() for i in order(len(tape),tag)], arrays])
                metadata.append([*tag,len(arrays)-1])
    return cases, metadata


def solve_only():
    import square_capacity as s
    import square_capacity_audit as audit
    raw = sys.stdin.buffer.read(8*2**20)
    assert len(raw) < 8*2**20
    result = []
    for encoded, jobs in json.loads(raw):
        words = list(map(bytes.fromhex,encoded))
        a, b = s.census(words), audit.recount(words)
        assert a == b
        batch = []
        for job in jobs:
            rows = list(map(tuple,job))
            assert len(rows) == 20
            proof = s.assess(a,rows)
            audit.verify(b,rows,proof)
            record = proof[0]
            if 'hall' in proof[2]:
                active = [r for r in rows if r[0]]
                record['shortage_rows'] = sorted(active[i] for i in proof[2]['hall'])
            batch.append(record)
        result.append(dict(symbols=a[0], raw=a[2], decisions=batch))
        limits.check()
    sys.stdout.buffer.write(dump([result,limits.check()]))


def pipeline(cases, metadata, live):
    message = dump(cases)
    assert len(message) < 8*2**20
    if live:
        save('commitment.json', dict(sha256=digest(message), cases=metadata))
    proc = subprocess.run([sys.executable,'-I','-B',str(HERE),'solve'],input=message,
                          capture_output=True,timeout=70)
    assert proc.returncode == 0 and not proc.stderr and len(proc.stdout) < 2**20
    results, resources = json.loads(proc.stdout)
    rows = []
    for (book,n,ch,num), res, case in zip(metadata,results,cases,strict=True):
        assert res['symbols'] == sum(len(w)//2 for w in case[0])
        decisions = res['decisions']
        assert len(decisions) == num+1
        gains = 0
        for i, rec in enumerate(decisions):
            baseline = rec['frequency'][0] == 'open' and rec['squares']
            if i == 0:
                assert baseline and rec['combined'][0] == 'open'
            else:
                gains += baseline and rec['combined'][0] != 'open'
        rows.append(dict(book=book,n=n,ch=ch,available=num,increment=gains,
                         letters=sum(f for f,d in case[1][0]),pairs=sum(d for f,d in case[1][0]),**res))
    large = [r for r in rows if r['n'] == 1154 and r['ch'] == 'B']
    assert len(large) == len(metadata)//6 and large
    return dict(rows=rows,lead=all(r['available']==3 and r['increment']>=2 for r in large),
                worker=resources,driver=limits.check(),commitment=digest(message))


def fixture():
    rng = __import__('random').Random(20261216)
    words = [''.join(rng.choices(ABC, k=4+i%5)) for i in range(1154)]
    cases, meta = construct([('test', words)])
    assert len(changes([b'\0\0', b'\1\1'])) == 1
    assert all(k[-1]==3 for k in meta)
    result = pipeline(cases,meta,False)
    print('invented channels and controls verified', result['driver'],result['worker'])


def practice():
    assert Path.cwd() == ROOT and not OUT.exists()
    OUT.mkdir()
    save('start.json',dict(stage='commenced',version=1))
    assert digest((HERE.parent/'exposed_latin_hull.py').read_bytes()) == START
    import exposed_latin_hull as src
    assert src.LETTERS == ABC and src.BOOKS == ('GEN','EXO','LEV')
    files = src.versions()
    collections = []
    for book, path in zip(src.BOOKS, files, strict=True):
        with gzip.open(path,'rb') as stream:
            collections.append((book,src.prefix(stream,1154)))
    assert files == src.versions()
    cases, meta = construct(collections)
    assert len(cases) == 18
    result = pipeline(cases,meta,True)
    assert files == src.versions()
    save('summary.json',result)
    print('completed', result['lead'], result['driver'], result['worker'])


if __name__ == '__main__':
    if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise SystemExit(2)
    stop = limits.start()
    try:
        {'fixture':fixture,'practice':practice,'solve':solve_only}[sys.argv[1]]()
        limits.check()
    except BaseException:
        print('stopped',file=sys.stderr)
        raise SystemExit(1) from None
    finally:
        stop.set()
