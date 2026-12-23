"""No default source, paths, stdout, or launch capability. Trusted injector only."""
import hashlib
import json
import time
import zlib
from fractions import Fraction as F

CLOSE = '63de5be162df3f5312f064422d027b8bea3bad40'
PARENT = 'b5f135b1e8b1df3b6a0ff07e65bf332e010c7e6a'
ROOT = 'd15d5e972f2998668cdec5e9173a59958b635d20'
CODE = ('173c3abb7c00b254fbff8dc5fda4df843c75cdcb',
        '656525541d45da6faf796c95aac8981ca4e3fcdd',
        'fb8f59fe5651b1de3e378fafe59730f100859677')
PANELS = (
    ('FSG','FG_FSG','147dc0eec777ee6b9817400bcb5a656bab4fbf7b',(43,90,5564,384,495,553)),
    ('IT','IT_EVA','6d19cd5b2efc7901b265c703e5daf041efd788fe',(38,68,5449,387,506,560)),
    ('ZL','ZL_EVA','6c2c5c0f2da51bcf09b87220163a2c08c813493a',(17,25,774,396,481,516)))
FIELDS = set('matrix odd_numbers donor_lengths target_lengths PRED BANK1 BANKR POOL expected possible_change null'.split())


def require(ok):
    if not ok:
        raise ValueError


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def decode(blob, oid):
    require(type(blob) is bytes and 0 < len(blob) <= 4*2**20)
    header = b'blob %d\0' % len(blob)
    require(hashlib.sha1(header+blob).hexdigest() == oid)
    d = zlib.decompressobj(31)
    raw = d.decompress(blob, 16*2**20+1)
    require(len(raw) <= 16*2**20 and d.eof and not d.unused_data and not d.unconsumed_tail)
    data = json.loads(raw.decode('ascii'), object_pairs_hook=unique)
    require(json.dumps(data, sort_keys=True, separators=(',',':'), allow_nan=False).encode() == raw)
    return data


def optimum(a):
    # Minimum-cost Hungarian on negatives. Verify a separate upper certificate below.
    n = len(a)
    u, v, p, prev = ([0]*(n+1) for _ in range(4))
    for i in range(1,n+1):
        p[0] = i
        j = 0
        slack = [10**12]*(n+1)
        used = set()
        while p[j]:
            used.add(j)
            r = p[j]
            for k in range(1,n+1):
                if k not in used:
                    val = -a[r-1][k-1]-u[r]-v[k]
                    if val < slack[k]:
                        slack[k], prev[k] = val,j
            step, nxt = min((slack[k],k) for k in range(1,n+1) if k not in used)
            for k in range(n+1):
                if k in used:
                    u[p[k]] += step
                    v[k] -= step
                else:
                    slack[k] -= step
            j = nxt
        while j:
            p[j] = p[prev[j]]
            j = prev[j]
    return certify(a, [i-1 for i in p[1:]], [-x for x in u[1:]], [-x for x in v[1:]])


def certify(a, assignment, row, col):
    n = len(a)
    require(sorted(assignment) == list(range(n)) and len(row) == len(col) == n)
    require(all(row[i]+col[j] >= x for i,r in enumerate(a) for j,x in enumerate(r)))
    value = sum(a[i][j] for j,i in enumerate(assignment))
    require(value == sum(row)+sum(col))
    return value


def vector(a, n, low, high):
    require(type(a) is list and len(a)==n and all(type(x) is int and low<=x<=high for x in a))


def page(r):
    require(type(r) is dict and set(r)==FIELDS)
    odd, donor, target, a = (r[k] for k in ('odd_numbers','donor_lengths','target_lengths','matrix'))
    n = len(odd)
    require(2<=n<=128)
    vector(odd,n,1,2**31-1)
    require(odd==sorted(set(odd)) and all(x%2 for x in odd))
    vector(donor,n,4,10000)
    vector(target,n,4,10000)
    require(type(a) is list and len(a)==n)
    for width, row in zip(donor,a):
        vector(row,n,1,width+1)
        require(all(x<=w for x,w in zip(row,target)))
    require(all(type(r[k]) is int for k in ('PRED','BANK1','BANKR','POOL','possible_change')))
    cols = list(zip(*a))
    trace = sum(c[j] for j,c in enumerate(cols))
    bank = optimum(a)
    free = sum(map(max,cols))
    require((trace,bank,free)==(r['PRED'],r['BANK1'],r['BANKR']))
    require(sum(max(c)-1 for c in cols)<=r['POOL']<=sum(min(w,sum(donor)) for w in target))
    sizes = [[a[i][j] for i,w in enumerate(donor) if w==d] for j,d in enumerate(donor)]
    require(r['expected']==str(sum(F(sum(s),len(s)) for s in sizes)))
    require(r['possible_change']==sum(min(s)!=max(s) for s in sizes))
    vector(r['null'],511,sum(map(min,sizes)),min(bank,sum(map(max,sizes))))
    early = sum(max(c[:j+1]) for j,c in enumerate(cols))
    # Independent scan from diagonal back to oldest row. No future cells.
    check = 0
    for j in range(n):
        best = a[j][j]
        for i in range(j-1,-1,-1):
            if a[i][j]>best:
                best = a[i][j]
        check += best
    require(check==early and trace<=early<=free)
    return (n,sum(target),trace,bank,free,early)


def panel(data, reference, guard):
    require(type(data) is dict and len(data)==reference[0]>=2)
    seen, groups, checks = set(), [], []
    for key, pages in data.items():
        require(key and type(pages) is dict and pages)
        rows = []
        for token, record in pages.items():
            guard()
            require(token and token not in seen)
            seen.add(token)
            rows.append(page(record))
        g = tuple(map(sum,zip(*rows)))
        groups.append(g)
        checks.append([sum(F(r[k],g[1]) for r in rows) for k in range(2,6)])
    n = len(groups)
    lines,words,*_ = map(sum,zip(*groups))
    require((n,len(seen),words)==reference[:3])
    means = [sum(F(g[k],g[1]) for g in groups)/n for k in range(2,6)]
    require(means==[sum(c)/n for c in zip(*checks)])
    require(all(abs(1000*m-b)<F(1,2) for m,b in zip(means[:3],reference[3:])))
    full = means[-1]
    omit = [(full*n-F(g[-1],g[1]))/(n-1) for g in groups]
    require(omit==[sum(row[-1] for j,row in enumerate(checks) if j!=i)/(n-1) for i in range(n)])
    low, high = min(omit), max(omit)
    def decision(units):
        if n<12 or units<150:
            return 'insufficient'
        if min(low,full)*2>=1:
            return 'permits'
        return 'excludes' if max(high,full)*2<1 else 'mixed'
    return dict(groups=n,pages=len(seen),words=words,lines=lines,
                PRED=str(means[0]),BANK1=str(means[1]),BANKR=str(means[2]),
                full=str(full),omit_min=str(low),omit_max=str(high),
                by_words=decision(words),by_lines=decision(lines),
                robust=decision(min(words,lines)),verified=True)


def _run(source, panels):
    # Injection contract: metadata contains verified reachability, closure, parent,
    # root tree, code entries at both revisions and complete six-path mapping.
    cpu, wall = time.process_time(),time.monotonic()
    def guard():
        require(time.process_time()-cpu<30 and time.monotonic()-wall<60)
    tree = {f'results/E2338/{phase}_{suffix}.json.gz':('100644','blob',oid)
            for _,suffix,oid,_ in panels for phase in ('producer','auditor')}
    require(len(tree)==6 and len({x[2] for x in panels})==3)
    require(source.metadata()==(True,CLOSE,(PARENT,),ROOT,CODE,CODE,tree))
    out={}
    for name,_,oid,ref in panels:
        guard()
        out[name]=panel(decode(source.once(oid),oid),ref,guard)
    guard()
    require(len(out)==3)
    return out


def _safe(source, panels):
    try:
        return _run(source,panels)
    except BaseException:
        return None


def check(source):
    return _safe(source,PANELS)
