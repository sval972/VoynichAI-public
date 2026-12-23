"""Compare role-neutral and role-specific fixed page stocks on exact repeats."""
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
from tools import E1827 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,bound = earlier.matched,earlier.bound
SOURCE,MODES = earlier.SOURCE,earlier.MODES
OUT = 'results/E1836'
REG = 'data/metadata/E1836_registration.json'
PROTOCOL = 'experiments/E1836_ROLE_NEUTRAL_PAGE_STOCK_PROTOCOL.md'
CODE = 'tools/E1836.py'
MARGIN = F(1,500)


def equal_count(a,b,audit):
    if audit:
        return sum(x*y for w,x in a.items() for v,y in b.items() if w==v)
    return sum(n*b[w] for w,n in a.items())


def probability(a,b,distinct,audit):
    correction = a.total() if distinct else 0
    n = a.total()*b.total()-correction
    x = equal_count(a,b,audit)-correction
    assert 0<=x<=n and n>0
    return F(x,n)


def joint_counts(lines,audit):
    counts = defaultdict(lambda:[0,0])
    def compare(left,right):
        for (u,a),(v,b) in product(left.items(),right.items()):
            if u[1][2]!=v[1][2]:
                continue
            k = tuple(sorted((u,v)))
            z = counts[k]
            z[0] += a.total()*b.total()
            z[1] += equal_count(a,b,audit)
    if audit:
        for left,right in combinations(lines,2):
            compare(left,right)
    else:
        earlier = defaultdict(Counter)
        for line in lines:
            compare(line,earlier)
            for k,z in line.items():
                earlier[k].update(z)
    return counts


def page_rates(lines,audit):
    roles,inventory = defaultdict(Counter),defaultdict(Counter)
    for line in lines:
        for k,z in line.items():
            roles[k].update(z)
            inventory[k[1]].update(z)
    cross,same = [0,0,0,F(0),F(0)],[0,0,0,F(0),F(0)]
    for (u,v),(n,x) in sorted(joint_counts(lines,audit).items()):
        a,b = u[1],v[1]
        p = probability(inventory[a],inventory[b],a==b,audit)
        q = probability(roles[u],roles[v],u==v,audit)
        z = same if u[0]==v[0] else cross
        z[0] += n
        z[1] += x
        z[2] += n*int(0<p<1)
        z[3] += n*p
        z[4] += n*q
    return {k:[*r[:3],*map(str,r[3:])] for k,r in (('cross',cross),('same',same))}


def project(rows,entries,mode,audit,budget):
    pages = defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)))
    identities = {}
    for r in rows:
        l,i,w,p,g = (r[k] for k in ('locus','i','word','page','group'))
        row = entries[l]
        assert row['tokens'][i]==w
        atomic = tuple(row['units'][i])
        assert len(w)>0 and len(atomic)>0
        shape = len(w),len(atomic),int(bool(r['kind']))
        pages[p][l][r['role'],shape][w if mode=='EVA' else atomic] += 1
        assert identities.setdefault(p,g)==g
    groups = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        groups[identities[p]].append(dict(page=p,lines=len(lines),**page_rates(list(lines.values()),audit)))
    return dict(groups)


def stats(values,seed,audit):
    n = len(values)
    total = sum(values.values())
    mean = total/n
    omit = [(total-x)/(n-1) for x in values.values()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    bounds = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values.items()],seed)['summary']
    status = 'OPEN'
    if min(mean,*omit)>MARGIN and bounds['low']>0:
        status = 'EXCESS'
    elif max(mean,*omit)<-MARGIN and bounds['high']<0:
        status = 'DEFICIT'
    low,high = bounds['low'],bounds['high']
    equivalence = max(abs(mean),*map(abs,omit),abs(low),abs(high))<MARGIN
    return dict(mean=float(mean),range=[low,high],deletion=[float(min(omit)),float(max(omit))],
                status=status,equivalence=equivalence)


def summarize(groups,seed,audit):
    all_rates = {}
    for role in ('cross','same'):
        totals = {g:[sum(F(r[role][j]) for r in z) for j in range(5)] for g,z in sorted(groups.items())}
        all_rates[role] = {g:q for g,q in totals.items() if q[0]}
    cross = all_rates['cross']
    counts = [sum(z[j] for z in cross.values()) for j in range(3)]
    mobile = sum(z[2]>0 for z in cross.values())
    support = mobile>=20 and counts[0]>=5000 and counts[1]>=100
    out = dict(support=support,status='UNASSESSABLE',counts=list(map(int,counts)),groups=len(cross),
               mobile_groups=mobile,ledger=groups)
    if not support:
        return out
    def means(rows):
        return [float(sum(z[i]/z[0] for z in rows.values())/len(rows)) for i in (1,3,4)] if rows else []
    # The exact decomposition holds independently for every group.
    terms = {g:((x-p)/n,(x-q)/n,(q-p)/n) for g,(n,x,_,p,q) in cross.items()}
    assert all(a==b+c for a,b,c in terms.values())
    comparisons = {k:stats({g:z[j] for g,z in terms.items()},seed+j,audit)
                   for j,k in enumerate(('OBS_PAGE','OBS_ROLE','ROLE_PAGE'))}
    direction = comparisons['OBS_PAGE']['status']
    return out|dict(status=direction,comparisons=comparisons,cross_rates=means(cross),same_rates=means(all_rates['same']),
        role_compatible=direction in ('EXCESS','DEFICIT') and comparisons['ROLE_PAGE']['status']==direction
        and comparisons['OBS_ROLE']['equivalence'])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        views[v] = {m:summarize(project(rows,recs,m,audit,budget),1836000+6*i+3*j,audit) for j,m in enumerate(MODES)}
        checkpoint(dict(view=v,support={m:p['support'] for m,p in views[v].items()}))
    results = [p for q in views.values() for p in q.values()]
    statuses = {p['status'] for p in results}
    out = 'UNRESOLVED_PAGE_ROLE_ALLOCATION'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_PAGE_ROLE_ALLOCATION'
    elif statuses in ({'EXCESS'},{'DEFICIT'}):
        d = next(iter(statuses))
        out = ('ROLE_INVENTORY_COMPATIBLE_' if all(p['role_compatible'] for p in results) else 'ROLE_NEUTRAL_PAGE_')+d
    return dict(outcome=out,decision=dict(status=out),views=views,source_policy_counts=policy)


def qualify():
    a,b = ('SECOND',(2,2,0)),('LAST',(2,2,0))
    extra = ('SECOND',(2,2,1))
    first = {a:Counter(aa=1),b:Counter(bb=1),extra:Counter(cc=1)}
    same = {a:Counter(aa=1),b:Counter(bb=1)}
    opposite = {a:Counter(bb=1),b:Counter(aa=1)}
    for audit in (False,True):
        assert probability(Counter(a=2,b=1),Counter(a=2,b=1),True,audit)==F(1,3)
        assert page_rates([first,same],audit)==dict(cross=[2,0,2,'2/3','0'],same=[2,2,2,'2/3','2'])
        assert page_rates([first,opposite],audit)==dict(cross=[2,2,2,'2/3','1'],same=[2,0,2,'2/3','0'])
        positive = dict(cross=[250,25,250,'5','24'],same=[200,20,200,'10','20'])
        negative = positive|dict(cross=[250,5,250,'25','5'])
        for q,status in ((positive,'EXCESS'),(negative,'DEFICIT')):
            z = {f'G{i:02}':[q] for i in range(24)}
            result = summarize(z,1836000,audit)
            assert result['support'] and result['status']==status and result['role_compatible']==(status=='DEFICIT')


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        j = (row['source_line_start']-1)//45
        words = list(row['tokens'])
        for i in range(1,len(words)):
            words[i] = ('dalo','delo','dolo')[(i+j)%3]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        assert len(r['views'])==2 and all(p['mobile_groups']>0 for q in r['views'].values() for p in q.values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['distinct-occurrence equality','both page stocks and class separation','signed exact decomposition',
                'opposed known decisions and both full invented phases']))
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
