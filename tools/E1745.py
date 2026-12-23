"""Distinguish page-distance mixing from extra donor observations."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1744 as radial

matched = radial.matched
base,page,edits,aligned,encode = radial.base,radial.page,radial.edits,radial.aligned,radial.encode
SOURCE = radial.SOURCE
OUT = 'results/E1745'
REG = 'data/metadata/E1745_registration.json'
PROTOCOL = 'experiments/E1745_EQUAL_BUDGET_LINE_MIXING_PROTOCOL.md'
CODE = 'tools/E1745.py'
MODES = ('NEAR','FAR','MIX','FULL')
WEIGHT = matched.WEIGHT


def partition(selected,budgets,audit):
    pools = [[],[],[],[]]
    start = 0
    for _,_,size in budgets:
        n = size-size%2
        a,b = [xs[start:start+n] for xs in selected]
        start += size
        pools[0].extend(a)
        pools[1].extend(b)
        if audit:
            first = [r for i,r in enumerate(a) if i%2==0]+[r for i,r in enumerate(b) if i%2==1]
            second = [r for i,r in enumerate(a) if i%2==1]+[r for i,r in enumerate(b) if i%2==0]
        else:
            first,second = a[::2]+b[1::2],a[1::2]+b[::2]
        pools[2].extend(first)
        pools[3].extend(second)
    assert len(set(map(len,pools)))==1
    assert Counter(map(matched.donor_identity,pools[0]+pools[1]))==Counter(map(matched.donor_identity,pools[2]+pools[3]))
    return pools


def values(p,mass,word,counts,n):
    q = [(1-WEIGHT)*p+WEIGHT*mass*h[word]/n for h in counts]
    full = (q[0]+q[1])/2
    assert abs(full-(q[2]+q[3])/2)<1e-12
    return [log2(q[0]),log2(q[1]),(log2(q[2])+log2(q[3]))/2,log2(full)],q


def summaries(groups,seed,audit):
    q = dict(words=sum(map(len,groups.values())),groups=len(groups),contrasts={})
    boot = base.reference_bootstrap if audit else base.bootstrap
    if not groups:
        return q
    for a,b in ((2,0),(2,1),(3,0),(3,1),(3,2),(0,1)):
        r = [dict(group=g,glyphs=len(xs),gain_bits=fsum(x[a]-x[b] for x in xs)) for g,xs in sorted(groups.items())]
        t = boot(r,seed)['summary']
        t['negative_groups'] = sum(x['gain_bits'] < -1e-10 for x in r)
        q['contrasts'][MODES[a]+'-'+MODES[b]] = t
    return q


def score(rows,fits,seed,audit,budget):
    ranks = radial.rank_lines(rows)
    pool,cache = defaultdict(list),{}
    panels = {k:defaultdict(list) for k in ('COMPARABLE','HIT','NOVEL','ACTIVE')}
    ledger,contexts = [],[]
    for r in rows:
        stock = fits[r['fold']]['stock']
        pool[r['page'],r['role'],int(bool(r['kind'])),r['word'] not in stock].append(r)
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        f = fits[r['fold']]
        p,g,l,role,w = (r[k] for k in ('page','group','locus','role','word'))
        key = l,role
        if key not in cache:
            cells,detail = {},[]
            for c in (0,1):
                for n in (False,True):
                    selected,side_budgets = radial.donors(r,pool[p,role,c,n],ranks,audit)
                    sources = partition(selected,side_budgets,audit)
                    size = len(sources[0])
                    ds = [sorted(map(matched.donor_identity,xs)) for xs in sources]
                    detail.append(dict(kind=c,novel=n,budgets=side_budgets,count=size,sha=[sha256(encode(x)).hexdigest() for x in ds]))
                    if size:
                        cells[c,n] = [Counter(x['word'] for x in xs) for xs in sources],size
            cache[key] = cells
            contexts.append(dict(locus=l,role=role,rank=ranks[l],cells=detail))
        cells = cache[key]
        if not cells:
            continue
        raw,novel = matched.familiar.probabilities(f,r,audit)
        c = int(bool(r['kind']))
        active = cells.get((c,novel))
        bits = [log2(raw[3])]*4
        hit = [False]*4
        if active:
            h,size = active
            mass = matched.cell_mass(f,role,c,novel)
            bits,_ = values(raw[3],mass,w,h,size)
            hit = [w in x for x in h]
        assert any(hit) or max(bits)-min(bits)<1e-10
        for k,take in zip(panels,(True,any(hit),novel,bool(active)),strict=True):
            if take:
                panels[k][g].append(bits)
        ledger.append(dict(group=g,locus=l,index=r['i'],role=role,active=bool(active),novel=novel,hit=hit,bits=bits))
    z = {k:summaries(v,seed+i,audit) for i,(k,v) in enumerate(panels.items())}
    a,h = z['COMPARABLE'],z['HIT']
    return dict(support=a['words']>=500 and a['groups']>=20 and h['words']>=150 and h['groups']>=15,
                forecasts=z,contexts=contexts,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        fits,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==k})
            fits[k],training[str(k)] = matched.prior.fit(train,audit,budget)
        z = score(rows,fits,1745000+100*i,audit,budget)
        views[v] = z | dict(training=training)
        checkpoint(dict(view=v,support=z['support'],comparable=len(z['ledger'])))
    outcome = 'UNASSESSABLE'
    if all(z['support'] for z in views.values()):
        def wins(keys):
            return all(t['mean']>.015 and t['low']>1e-10 for z in views.values() for key in keys
                       for t in [z['forecasts']['COMPARABLE']['contrasts'][key]])
        if wins(('MIX-NEAR','MIX-FAR')):
            outcome = 'EQUAL_BUDGET_MIX_ADVANTAGE'
        elif wins(('FULL-NEAR','FULL-FAR','FULL-MIX')):
            outcome = 'FULL_POOL_ADVANTAGE_EQUAL_BUDGET_UNRESOLVED'
        else:
            outcome = 'UNRESOLVED'
    return dict(outcome=outcome,decision=dict(equal_budget=outcome),views=views,source_policy_counts=policy)


def qualify():
    radial.qualify()
    selected = [[dict(page='P',locus=f'P.{j}',source_line_start=j,i=1,word=('ab','cd')[k])
                 for j in range(5*k,5*k+5)] for k in range(2)]
    budgets = [(3,4,3),(3,2,2)]
    x = partition(selected,budgets,False)
    assert x==partition(selected,budgets,True) and all(len(rs)==4 for rs in x)
    assert all(Counter(r['word'] for r in rs)==Counter(ab=2,cd=2) for rs in x[2:])
    weights = {'ab':.02,'cd':.08,'ef':.2}
    h = [Counter(r['word'] for r in rs) for rs in x]
    table = [values(p,.3,w,h,4)[1] for w,p in weights.items()]
    assert all(abs(fsum(xs)-.3)<1e-14 for xs in zip(*table,strict=True))
    assert max(fsum(xs) for xs in zip(*table[:2],strict=True))-min(fsum(xs) for xs in zip(*table[:2],strict=True))<1e-14
    scores = [values(.05,.3,w,h,4)[0] for w in ('ab','cd')]
    assert all(fsum(x[2]-x[j] for x in scores)>0 for j in (0,1))
    h = [Counter(ab=1,cd=3),Counter(ab=1,cd=3),Counter(cd=4),Counter(ab=2,cd=2)]
    assert values(.02,.3,'ab',h,4)[0][3]>values(.02,.3,'ab',h,4)[0][2]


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
        for r,split,folds in matched.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['odd side counts trimmed symmetrically','complementary equal-budget mixes','pooled arithmetic versus proper average log score','complete and union normalization','full invented forecast and audit']))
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
