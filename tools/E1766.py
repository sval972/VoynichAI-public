"""Test cross-line distance with intact count-matched lexical line inventories."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1765 as earlier

aligned_scope,bound,matched = earlier.aligned_scope,earlier.bound,earlier.matched
base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
SOURCE = earlier.SOURCE
OUT = 'results/E1766'
REG = 'data/metadata/E1766_registration.json'
PROTOCOL = 'experiments/E1766_INTACT_LINE_DISTANCE_PROTOCOL.md'
CODE = 'tools/E1766.py'
MODES = ('NEAR','FAR')
MARGIN = F(2,1000)


def matches(a,b):
    return sum(a[w]*b[w] for w in a.keys()&b.keys())


def reference(rows,a,b,audit):
    x,y = rows[a],rows[b]
    same = a==b
    pairs = list(combinations(x,2) if same else product(x,y))
    assert pairs
    possible = [matches(u,v) for u,v in pairs]
    if audit:
        total = sum(possible)
    else:
        left = sum(x,Counter())
        right = left if same else sum(y,Counter())
        total = matches(left,right)
        if same:
            total -= sum(matches(q,q) for q in x)
            assert total%2==0
            total //= 2
    return F(total,len(pairs)),min(possible),max(possible)


def measure(lines,ranks,audit):
    rows = defaultdict(list)
    for l,q in lines.items():
        rows[q.total()].append(q)
    refs = {}
    panels = {k:dict(opportunities=0,mobile=0,hits=0,expected=F(0),line_pairs=0) for k in MODES}
    for (l,p),(r,q) in combinations(lines.items(),2):
        d = abs(ranks[l]-ranks[r])
        if d==3:
            continue
        mode = 'NEAR' if d<=2 else 'FAR'
        a,b = sorted((p.total(),q.total()))
        if (a,b) not in refs:
            refs[a,b] = reference(rows,a,b,audit)
        e,lo,hi = refs[a,b]
        observed = matches(p,q)
        assert lo<=observed<=hi
        z = panels[mode]
        z['opportunities'] += a*b
        if lo<hi:
            z['mobile'] += a*b
            z['hits'] += observed
            z['expected'] += e
            z['line_pairs'] += 1
    return panels


def page_orders(rows,sites):
    out = defaultdict(dict)
    for r in rows:
        p,l = r['page'],r['locus']
        if (l,r['i']) in sites:
            assert out[p].setdefault(l,r['source_line_start'])==r['source_line_start']
    assert all(len(z)==len(set(z.values())) for z in out.values())
    return {p:tuple(sorted(z,key=z.get)) for p,z in out.items()}


def project(rows,stock,sites,order,audit,budget):
    cells,identity = defaultdict(lambda:defaultdict(lambda:defaultdict(Counter))),{}
    for r in rows:
        p,l,w = (r[k] for k in ('page','locus','word'))
        assert identity.setdefault(p,r['group'])==r['group']
        if p in order and (l,r['i']) in sites and w in stock[r['fold']]:
            cells[p][r['role'],int(bool(r['kind']))][l][w] += 1
    groups = defaultdict(lambda:{k:Counter() for k in MODES})
    for p,data in sorted(cells.items()):
        budget()
        ranks = {l:i for i,l in enumerate(order[p])}
        for _,cell in sorted(data.items()):
            z = measure(cell,ranks,audit)
            for k in MODES:
                groups[identity[p]][k].update(z[k])
    return dict(sorted(groups.items()))


def summarize(groups,audit):
    primary = {g:z for g,z in groups.items() if all(z[k]['mobile'] for k in MODES)}
    total = {k:dict(opportunities=sum(r[k]['opportunities'] for r in groups.values()),
                    mobile=sum(r[k]['mobile'] for r in primary.values()),
                    matches=sum(r[k]['hits'] for r in primary.values()),
                    mobile_line_pairs=sum(r[k]['line_pairs'] for r in primary.values())) for k in MODES}
    support = len(primary)>=20 and all(t['mobile']>=1000 and t['matches']>=50 for t in total.values())
    ledger = {g:{k:{a:str(b) if a=='expected' else b for a,b in v.items()} for k,v in z.items()}
              for g,z in groups.items()}
    out = dict(groups=len(primary),all_groups=len(groups),support=support,counts=total,ledger=ledger)
    if not support:
        return out
    residual = {g:[(z[k]['hits']-z[k]['expected'])/z[k]['mobile'] for k in MODES] for g,z in primary.items()}
    d = {g:a-b for g,(a,b) in residual.items()}
    q = sum(d.values())
    n = len(d)
    means = [sum(z[j] for z in residual.values())/n for j in (0,1)]
    leave = [(q-x)/(n-1) for x in d.values()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    interval = boot([dict(group=g,glyphs=1,gain_bits=float(v)) for g,v in d.items()],1766000)['summary']
    result = 'UNRESOLVED'
    if q/n>MARGIN and min(leave)>0 and interval['low']>1e-10:
        result = 'NEAR_EXCESS'
    if q/n<-MARGIN and max(leave)<0 and interval['high']<-1e-10:
        result = 'DISTANT_EXCESS'
    return out | dict(result=result,residuals=dict(zip(MODES,map(str,means),strict=True)),contrast=str(q/n),
                     deletion=[str(min(leave)),str(max(leave))],bootstrap=[interval['low'],interval['high']])


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    left,right = [page_orders(rs,sites[v]) for v,rs in rows.items()]
    assert set(left)==set(right)
    kept = {p:z for p,z in left.items() if z==right[p]}
    order = dict(agreed_pages=len(kept),disagree_pages=[p for p in sorted(left) if p not in kept],
                 sha=sha256(encode(kept)).hexdigest())
    folds = sorted({r['fold'] for rs in rows.values() for r in rs})
    stock = {k:set.intersection(*({r['word'] for r in rs if r['fold']!=k} for rs in rows.values())) for k in folds}
    views = {}
    for v,rs in rows.items():
        groups = project(rs,stock,sites[v],kept,audit,budget)
        views[v] = summarize(groups,audit)
        checkpoint(dict(view=v,support=views[v]['support'],groups=views[v]['groups']))
    a,b = views.values()
    assert a==b
    result = a.get('result','UNASSESSABLE')
    return dict(outcome=result,decision=dict(line_distance=result),views=views,order=order,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    x = {1:[Counter(a=1),Counter(a=1),Counter(b=1)],2:[Counter(a=2),Counter(b=2)]}
    for audit in (False,True):
        assert reference(x,1,1,audit)==(F(1,3),0,1)
        assert reference(x,1,2,audit)==(F(1),0,2)
        assert reference(x,2,2,audit)==(F(0),0,0)
    y = {'a':Counter(a=1),'b':Counter(a=1),'c':Counter(b=1)}
    ranks = {'a':0,'b':1,'c':4}
    assert measure(y,ranks,False)==measure(y,ranks,True)
    assert measure(y,ranks,False)['NEAR']['expected']==F(1,3)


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
    assert r['order']['agreed_pages']>0 and r['alignment']['agreed_roles']>0
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact intact-line strata expectations','mobility and fixed size controls','aligned order refusal and equality','full invented aligned audit']))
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
