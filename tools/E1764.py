"""Test a distribution-free page vocabulary moment constraint on matched triples."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1757 as previous

aligned_scope,bound,matched = previous.aligned_scope,previous.bound,previous.matched
base,page,edits,aligned,encode = previous.base,previous.page,previous.edits,previous.aligned,previous.encode
SOURCE = previous.SOURCE
OUT = 'results/E1764'
REG = 'data/metadata/E1764_registration.json'
PROTOCOL = 'experiments/E1764_STATIC_PAGE_MOMENT_PROTOCOL.md'
CODE = 'tools/E1764.py'
MODES = ('ALIGNED_COMMON','COMMON_STOCK','STRICT_ALL')
MARGIN = F(1,10000)
RESAMPLES = 2000


def matched_moments(rows,audit):
    n,h,t,u = previous.count_lines(rows,audit)
    if not t:
        return 0,0,0
    sizes = [r.total() for r in rows]
    total = sum(sizes)
    if audit:
        q = 0
        for w in set().union(*(set(r) for r in rows)):
            per = [r[w] for r in rows]
            s = sum(per)
            pairs,_ = previous.polynomial(per)
            q += total*pairs-sum(n*x*(s-x) for n,x in zip(sizes,per,strict=True))
    else:
        q = sum((total-sizes[i]-sizes[j])*sum(r[w]*s[w] for w in r.keys()&s.keys())
                for (i,r),(j,s) in combinations(enumerate(rows),2))
    assert 3*u<=q<=min(3*t,total*h)
    return t,q,u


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


def gap(s,q,t,n):
    p,u = s/n,t/n
    return p,u,p*p-u,(s*s-q)/(n*(n-1))-u


def summarize(groups,seed,audit):
    sizes = [sum(x[i] for x in groups.values()) for i in range(3)]
    t,q,u = sizes
    n = len(groups)
    support = n>=20 and t>=10000 and q>=100 and u>=25
    result = dict(support=support,groups=n,counts=dict(triples=t,projected_pair_matches=q,triple_matches=u))
    if not support:
        return result
    vals = [(F(p,3*t),F(u,t)) for t,p,u in groups.values()]
    a = sum(x for x,_ in vals)
    b = sum(x*x for x,_ in vals)
    c = sum(y for _,y in vals)
    point = gap(a,b,c,n)
    delete = [gap(a-x,b-x*x,c-y,n-1)[-1] for x,y in vals]
    rng = Random(seed)
    p = [float(x) for x,_ in vals]
    t = [float(y) for _,y in vals]
    squared = [z*z for z in p]
    boot = []
    for _ in range(RESAMPLES):
        indices = [rng.randrange(n) for _ in range(n)]
        if audit:
            counts = Counter(indices)
            s,q,u = [fsum(x[i]*k for i,k in counts.items()) for x in (p,squared,t)]
        else:
            s,q,u = [fsum(x[i] for i in indices) for x in (p,squared,t)]
        boot.append(gap(s,q,u,n)[-1])
    boot.sort()
    lo,hi = boot[49],boot[1949]
    result.update(pair=str(point[0]),triple=str(point[1]),jensen_gap=str(point[2]),cross_group_gap=str(point[3]),
                deletion_min=str(min(delete)),deletion_max=str(max(delete)),bootstrap=[lo,hi],
                passes=point[3]>MARGIN and min(delete)>0 and lo>1e-10)
    return result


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
            summary = summarize(group,1764000+(0 if j==0 else i)+100*j,audit)
            studies[k] = summary | dict(retained=retained,group_table=group)
            checkpoint(dict(view=v,panel=k,support=summary['support'],counts=summary['counts']))
        views[v] = studies
        observed.append(studies['ALIGNED_COMMON'])
    assert observed[0]==observed[1]
    q = observed[0]
    result = ('UNASSESSABLE' if not q['support'] else
              'ALIGNED_STATIC_MOMENT_DEFICIT' if q['passes'] else 'UNRESOLVED')
    diagnostic = [v+':'+k for v,z in views.items() for k,t in z.items() if k!='ALIGNED_COMMON' and t.get('passes')]
    return dict(outcome=result,decision=dict(static_page=result,diagnostic_panels=diagnostic),views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),
                stock_hashes={str(k):sha256(encode(sorted(map(edits.word_hash,w)))).hexdigest() for k,w in stock.items()},
                source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        assert matched_moments([Counter(a=1),Counter(a=1),Counter(b=1)],audit)==(1,1,0)
        assert matched_moments([Counter(a=1),Counter(a=1),Counter(a=1)],audit)==(1,3,1)
        assert matched_moments([Counter(a=2,b=1),Counter(a=3),Counter(b=4)],audit)==(36,36,0)
    a,b,j,c = gap(F(1),F(1,2),F(0),2)
    assert (a,b,j,c)==(F(1,2),F(0),F(1,4),F(1,4))
    g = {str(i):[1024,192,1] for i in range(36)}
    assert summarize(g,1764000,False)==summarize(g,1764000,True)
    assert not summarize({},1764000,True)['support']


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
        checks=['exact projected pair and triple counts','independent word-count formula','cross-group product and empty support','full invented aligned audit']))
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
