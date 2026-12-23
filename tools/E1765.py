"""Compare two disjoint pair matches with projected triples on four lines."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1764 as previous

aligned_scope,bound,matched = previous.aligned_scope,previous.bound,previous.matched
base,page,edits,aligned,encode = previous.base,previous.page,previous.edits,previous.aligned,previous.encode
SOURCE = previous.SOURCE
OUT = 'results/E1765'
REG = 'data/metadata/E1765_registration.json'
PROTOCOL = 'experiments/E1765_FOUR_LINE_STATIC_MOMENT_PROTOCOL.md'
CODE = 'tools/E1765.py'
MODES,MARGIN = previous.MODES,previous.MARGIN


def quadruples(sizes,audit):
    if audit:
        a,b,c,d = [sum(x**i for x in sizes) for i in (1,2,3,4)]
        n = a**4-6*a*a*b+3*b*b+8*a*c-6*d
        assert n%24==0
        return n//24
    q = [1,0,0,0,0]
    for n in sizes:
        for j in (4,3,2,1):
            q[j] += n*q[j-1]
    return q[-1]


def disjoint_hits(rows,audit):
    incident = [0]*len(rows)
    total,squared,hit = 0,0,0
    for (i,a),(j,b) in combinations(enumerate(rows),2):
        h = sum(a[w]*b[w] for w in a.keys()&b.keys())
        if not audit:
            hit += h*(total-incident[i]-incident[j])
        total += h
        squared += h*h
        incident[i] += h
        incident[j] += h
    if audit:
        z = total*total+squared-sum(x*x for x in incident)
        assert z%2==0
        hit = z//2
    assert hit>=0
    return hit


def triple_projections(rows,sizes,audit):
    total = sum(sizes)
    hits = 0
    words = set().union(*(set(r) for r in rows))
    for w in words:
        z = [r[w] for r in rows]
        if audit:
            a = [(n,h) for n,h in zip(sizes,z,strict=True) if h]
            hits += sum((total-i-j-k)*x*y*u for (i,x),(j,y),(k,u) in combinations(a,3))
        else:
            count = sum(z)
            p,t = previous.previous.polynomial(z)
            hits += total*t-sum(n*h*(p-h*(count-h)) for n,h in zip(sizes,z,strict=True))
    return hits


def matched_moments(rows,audit):
    if len(rows)<4:
        return 0,0,0
    sizes = [r.total() for r in rows]
    n = quadruples(sizes,audit)
    d = disjoint_hits(rows,audit)
    t = triple_projections(rows,sizes,audit)
    assert 0<=d<=3*n and 0<=t<=4*n
    return n,d,t


def summarize(groups,seed,audit):
    n,d,t = [sum(x[i] for x in groups.values()) for i in range(3)]
    count = len(groups)
    support = count>=20 and n>=10000 and d>=25 and t>=25
    result = dict(support=support,groups=count,counts=dict(quadruples=n,disjoint_matches=d,projected_triple_matches=t))
    if not support:
        return result
    dp,tp = [sum(F(x[j],m*x[0]) for x in groups.values())/count for j,m in ((1,3),(2,4))]
    values = {g:F(d,3*n)-F(t,4*n) for g,(n,d,t) in groups.items()}
    total = sum(values.values())
    leave = [(total-x)/(count-1) for x in values.values()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    s = boot([dict(group=g,glyphs=1,gain_bits=float(v)) for g,v in values.items()],seed)['summary']
    result.update(double_pair=str(dp),projected_triple=str(tp),gap=str(dp-tp),
                deletion_min=str(min(leave)),deletion_max=str(max(leave)),bootstrap=[s['low'],s['high']],
                passes=dp-tp>MARGIN and min(leave)>0 and s['low']>1e-10)
    return result


def qualify():
    for audit in (False,True):
        assert matched_moments([Counter(a=1),Counter(a=1),Counter(b=1),Counter(b=1)],audit)==(1,1,0)
        assert matched_moments([Counter(a=1)]*4,audit)==(1,3,4)
        rows = [Counter(a=2,b=1),Counter(a=1,b=3),Counter(b=4),Counter(a=1,c=2),Counter(c=1)]
        slots = [list(x.elements()) for x in rows]
        observed = [0,0,0]
        for group in combinations(slots,4):
            for a,b,c,d in product(*group):
                observed[0] += 1
                observed[1] += (a==b and c==d)+(a==c and b==d)+(a==d and b==c)
                observed[2] += sum(len(set(x))==1 for x in combinations((a,b,c,d),3))
        assert matched_moments(rows,audit)==tuple(observed)
    assert not summarize({},1765000,False)['support']


def project(rows,stock,sites,audit,budget):
    pages,identity = defaultdict(dict),{}
    retained = 0
    for r in rows:
        p,l = r['page'],r['locus']
        assert identity.setdefault(p,r['group'])==r['group']
        if stock is not None and r['word'] not in stock[r['fold']]:
            continue
        if sites is not None and (l,r['i']) not in sites:
            continue
        line = pages[p].setdefault(l,defaultdict(Counter))
        line[r['role'],int(bool(r['kind']))][r['word']] += 1
        retained += 1
    groups = defaultdict(lambda:[0,0,0])
    for p,lines in sorted(pages.items()):
        budget()
        r = list(lines.values())
        for k in sorted(set().union(*(set(z) for z in r))):
            s = matched_moments([z[k] for z in r if k in z],audit)
            if s[0]:
                g = groups[identity[p]]
                for i,x in enumerate(s):
                    g[i] += x
    return dict(sorted(groups.items())),retained


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    folds = sorted({r['fold'] for rs in rows.values() for r in rs})
    stock = {k:set.intersection(*({r['word'] for r in rs if r['fold']!=k} for rs in rows.values())) for k in folds}
    views,observed = {},[]
    for i,(v,rs) in enumerate(rows.items()):
        studies = {}
        for j,k in enumerate(MODES):
            selected = sites[v] if k=='ALIGNED_COMMON' else None
            group,retained = project(rs,stock if k!='STRICT_ALL' else None,selected,audit,budget)
            summary = summarize(group,1765000+(0 if j==0 else i)+100*j,audit)
            studies[k] = summary | dict(retained=retained,group_table=group)
            checkpoint(dict(view=v,panel=k,support=summary['support'],counts=summary['counts']))
        views[v] = studies
        observed.append(studies['ALIGNED_COMMON'])
    assert observed[0]==observed[1]
    q = observed[0]
    result = ('UNASSESSABLE' if not q['support'] else
              'ALIGNED_FOUR_LINE_MOMENT_DEFICIT' if q['passes'] else 'UNRESOLVED')
    diagnostic = [v+':'+k for v,z in views.items() for k,t in z.items() if k!='ALIGNED_COMMON' and t.get('passes')]
    return dict(outcome=result,decision=dict(four_line_static_page=result,diagnostic_panels=diagnostic),views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),
                stock_hashes={str(k):sha256(encode(sorted(map(edits.word_hash,w)))).hexdigest() for k,w in stock.items()},
                source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(v['ALIGNED_COMMON']['support'] for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact four-slot direct enumeration','independent degree and elementary-symmetric counts','matched pair-pair and triple projections','full invented aligned audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
