"""Test width-preserving exact returns around an identical middle word."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1845 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
SOURCE = earlier.SOURCE
OUT = 'results/E1846'
REG = 'data/metadata/E1846_registration.json'
PROTOCOL = 'experiments/E1846_WIDTH_PRESERVING_EXACT_RETURN_PROTOCOL.md'
CODE = 'tools/E1846.py'


def match_count(left,right):
    return sum(x==y for x,y in zip(left,right,strict=True))


def bounds(left,right,audit):
    n = len(right)
    assert len(left)==n and None not in right and n>0
    l = Counter(x for x in left if x is not None)
    r = Counter(right)
    if audit:
        expected = F(sum(x==y for x in left for y in right),n)
        lower = max((max(0,l[w]-(n-r[w])) for w in l),default=0)
        upper = l.total()-sum(max(0,l[w]-r[w]) for w in l)
    else:
        expected = F(sum(k*r[w] for w,k in l.items()),n)
        lower = max([0]+[k+r[w]-n for w,k in l.items()])
        upper = sum(min(k,r[w]) for w,k in l.items())
    observed = match_count(left,right)
    assert lower<=observed<=upper and lower<=expected<=upper
    return dict(n=n,eligible=l.total(),observed=observed,expected=str(expected),lower=lower,upper=upper)


def partitions(cells,ui,audit,budget):
    groups = defaultdict(list)
    for (group,p,center,roles),lines in sorted(cells.items()):
        budget()
        by_width = defaultdict(list)
        for left,right in lines.values():
            widths = tuple(map(len,right))
            candidate = left[ui] if tuple(map(len,left))==widths and left[ui]!=center[ui] else None
            by_width[widths].append((candidate,right[ui]))
        digest = sha256(encode(center)).hexdigest()
        for widths,rows in sorted(by_width.items()):
            left,right = zip(*rows,strict=True)
            z = bounds(left,right,audit)
            groups[group].append(dict(page=p,center_sha=digest,roles=roles,right_width=widths,**z))
    return groups


def summarize(groups,seed,audit):
    result = dict(status='UNASSESSABLE',support=False,groups=0,total_groups=len(groups))
    totals = Counter()
    residual,obs,ref = {},{},{}
    ledger = {}
    for group,parts in sorted(groups.items()):
        group_counts = Counter()
        expected = F(0)
        for z in parts:
            group_counts['partitions'] += 1
            group_counts['slots'] += z['n']
            group_counts['eligible'] += z['eligible']
            if z['lower']==z['upper']:
                continue
            group_counts['mobile_parts'] += 1
            group_counts['mobile_eligible'] += z['eligible']
            group_counts['upper'] += z['upper']
            group_counts['lower'] += z['lower']
            group_counts['actual'] += z['observed']
            expected += F(z['expected'])
        totals.update(group_counts)
        if group_counts['mobile_eligible']:
            n = group_counts['mobile_eligible']
            obs[group] = F(group_counts['actual'],n)
            ref[group] = expected/n
            residual[group] = obs[group]-ref[group]
        ledger[group] = dict(group_counts,expected=str(expected))
    n = len(residual)
    support = n>=12 and totals['mobile_parts']>=35 and totals['mobile_eligible']>=120 and totals['upper']>=10
    result.update(groups=n,totals=dict(totals),support=support,ledger=ledger)
    if n<2:
        return result
    stats = earlier.earlier.statistics(residual,seed,audit)
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(stats['mean'],*stats['deletion'])>.005 and stats['range'][0]>0:
            status = 'POSITIVE'
        elif max(stats['mean'],*stats['deletion'])<-.005 and stats['range'][1]<0:
            status = 'NEGATIVE'
    return result|stats|dict(status=status,actual=float(sum(obs.values())/n),expected=float(sum(ref.values())/n))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    witnesses,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(w,entries) in enumerate(witnesses.items()):
        cells,coverage = earlier.project(entries,audit,budget)
        for ui,mode in enumerate(('EVA','STA1')):
            panel = summarize(partitions(cells,ui,audit,budget),1846000+2*wi+ui,audit)
            name = w+'_'+mode
            views[name] = panel|dict(coverage=coverage)
            checkpoint(dict(view=name,groups=panel['groups'],totals=panel['totals'],coverage=coverage))
    statuses = {v['status'] for v in views.values()}
    decision = 'UNASSESSABLE' if 'UNASSESSABLE' in statuses else 'OPEN'
    if statuses in ({'POSITIVE'},{'NEGATIVE'}):
        decision = next(iter(statuses))
    outcome = 'EXACT_RETURN_'+decision
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        for n in range(1,4):
            for left,right in product(product((None,'a','b'),repeat=n),product('ab',repeat=n)):
                z = bounds(left,right,audit)
                returns = [match_count(left,q) for q in permutations(right)]
                assert (z['lower'],z['upper'])==(min(returns),max(returns))
                assert F(z['expected'])==F(sum(returns),len(returns))
        center = 'cc',('c','c')
        a,b,c = ('aa',('a','a')),('bb',('b','b')),('aaa',('a','a','a'))
        rows = {('g','p',center,('INTERIOR',)*3):{'a':(a,a),'b':(b,b),'c':(center,a),'d':(c,a),'e':(a,c)}}
        z = partitions(rows,0,audit,lambda:None)['g']
        assert [q['eligible'] for q in z]==[2,0] and sum(q['observed'] for q in z)==2
        for own,direction in ((['a','b'],'POSITIVE'),(['b','a'],'NEGATIVE')):
            cell = bounds(['a','b'],own,audit)
            groups = {str(j):[cell]*5 for j in range(14)}
            assert summarize(groups,1846000,audit)['status']==direction


fixture = earlier.fixture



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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(p['totals']['eligible'] for p in r['views'].values())
        assert any(p['totals'].get('mobile_parts',0) for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive finite expectation and bounds','same-line exclusion and width-preserving partition','both directional controls','both full invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
