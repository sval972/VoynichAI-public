"""Test off-fold selection calibration of aligned familiar word marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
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
from tools import E1778 as feasibility

prior = feasibility.prior
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound = prior.matched,prior.aligned_scope,prior.bound
SOURCE = prior.SOURCE
OUT = 'results/E1779'
REG = 'data/metadata/E1779_registration.json'
PROTOCOL = 'experiments/E1779_ALIGNMENT_SELECTION_MARGINAL_PROTOCOL.md'
CODE = 'tools/E1779.py'
MODES = ('RAW','ADJUSTED')
VIEWS = feasibility.VIEWS
SHRINKAGE = 8


def propensity(law, strict, selected):
    assert all(0<=n<=strict[w] for w,n in selected.items())
    assert set(strict)<=set(law)
    a,n = selected.total(),strict.total()
    if not a:
        return law,dict(fallback=True,strict=n,selected=a)
    baseline = F(a,n)
    z = {w:p*(selected[w]+SHRINKAGE*baseline)/(strict[w]+SHRINKAGE) for w,p in law.items()}
    total = sum(z.values())
    corrected = {w:p/total for w,p in z.items()}
    assert sum(corrected.values())==1 and min(corrected.values())>0
    return corrected,dict(fallback=False,strict=n,selected=a,prior=str(baseline),
                           normalization=str(total),affected=sum(corrected[w]!=p for w,p in law.items()))


def adjust(rows,sites,stock,laws,adjacency,held,audit,budget):
    by_cell = defaultdict(Counter)
    accepted = defaultdict(Counter)
    for r in rows:
        w = r['word']
        if r['fold']==held or w not in stock:
            continue
        c = r['role'],int(bool(r['kind']))
        by_cell[c][w] += 1
        if (r['locus'],r['i']) in sites:
            accepted[c][w] += 1
    edges = {(a,b) for a,ns in adjacency.items() for b in ns if a<b}
    models,receipts = {},{}
    for c,f in laws.items():
        budget()
        corrected,info = propensity(f['p'],by_cell[c],accepted[c])
        g = f if info['fallback'] else prior.kernel(corrected,edges,audit)
        assert set(g['p'])==set(f['p'])
        models[c] = g
        receipts[str(c)] = info | dict(raw=f['sha'],adjusted=g['sha'])
    return models,receipts


def scores(rows,sites,stock,raw,adjusted,audit):
    groups = defaultdict(list)
    for r in rows:
        l,i,w = (r[k] for k in ('locus','i','word'))
        if (l,i) not in sites or w not in stock:
            continue
        c = r['role'],int(bool(r['kind']))
        p,q = raw[c]['p'][w],adjusted[c]['p'][w]
        gain = log2(float(q))-log2(float(p)) if audit else log2(float(q/p))
        groups[r['group']].append(gain)
    return {g:dict(group=g,glyphs=len(q),gain_bits=fsum(q)) for g,q in sorted(groups.items())}


def coefficients(groups,fold):
    return {g:dict(fold=fold,counts=r['counts'][:3],observed=r['observed'][:2],base=r['base'][:2],
                   x=r['effects'][0][:2],y=r['effects'][1][:2]) for g,r in prior.combine(groups,False).items()}


def capacity(data,audit,budget,checkpoint,name):
    assert {g:r['counts'] for g,r in data[VIEWS[0]].items()}=={g:r['counts'] for g,r in data[VIEWS[1]].items()}
    n,h,e = [sum(r['counts'][i] for r in data[VIEWS[0]].values()) for i in range(3)]
    support = len(data[VIEWS[0]])>=20 and n>=10000 and h>=100 and e>=100
    panels = {}
    if support:
        for omit in (None,*data[VIEWS[0]]):
            budget()
            q = {'COMMON':feasibility.assess(data,VIEWS,omit,audit)}
            q.update({v:feasibility.assess(data,(v,),omit,audit) for v in VIEWS})
            panels[omit or 'FULL'] = q
            checkpoint(dict(mode=name,panel=omit or 'FULL',common=q['COMMON']['feasible']))
    status = 'UNASSESSABLE' if not support else 'UNRESOLVED'
    if support and all(z['stable'] for q in panels.values() for z in q.values()):
        if all(q['COMMON']['feasible'] for q in panels.values()):
            status = 'COMMON_CAPACITY'
        elif all(not q['COMMON']['feasible'] and all(q[v]['feasible'] for v in VIEWS) for q in panels.values()):
            status = 'SHARED_OBSTRUCTION'
    return dict(status=status,groups=len(data[VIEWS[0]]),counts=[n,h,e],panels=panels)


def score_summary(groups,seed,audit):
    n = sum(r['glyphs'] for r in groups.values())
    support = n>=500 and len(groups)>=20
    boot = base.reference_bootstrap if audit else base.bootstrap
    stat = boot(list(groups.values()),seed)['summary'] if support else None
    return dict(positions=n,groups=len(groups),support=support,contrast=stat,
                passes=bool(stat and stat['mean']>.01 and stat['low']>1e-10),group_table=groups)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    fits,score_rows = {},{v:{} for v in VIEWS}
    rates = {m:{v:{} for v in VIEWS} for m in MODES}
    for k in fold_numbers:
        stock,adjacency,laws,receipt = prior.prepare(rows,{k},audit,budget)
        fits[str(k)] = receipt | dict(selection={})
        for v in VIEWS:
            rs = rows[v]
            query = [r for r in rs if r['fold']==k]
            train = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in query}&{r['group'] for r in train})
            a,info = adjust(train,sites[v],stock,laws[v],adjacency,k,audit,budget)
            fits[str(k)]['selection'][v] = info
            s = scores(query,sites[v],stock,laws[v],a,audit)
            assert not s.keys()&score_rows[v].keys()
            score_rows[v].update(s)
            for mode,law in zip(MODES,(laws[v],a),strict=True):
                q = coefficients(prior.project(query,sites[v],stock,law,adjacency,None,audit,budget),k)
                assert not q.keys()&rates[mode][v].keys()
                rates[mode][v].update(q)
            assert {g:r['counts'] for g,r in rates['RAW'][v].items()}=={
                    g:r['counts'] for g,r in rates['ADJUSTED'][v].items()}
        checkpoint(dict(fold=k,raw_and_adjusted=True))
    views = {v:score_summary(score_rows[v],1779000+i,audit) for i,v in enumerate(VIEWS)}
    verdict = {m:capacity(rates[m],audit,budget,checkpoint,m) for m in MODES}
    gap = {}
    for m,by in rates.items():
        gap[m] = {}
        for v,rs in by.items():
            gap[m][v] = [str(sum(r['base'][j] for r in rs.values())/len(rs)) for j in range(2)] if rs else None
    raw,adjusted = [verdict[m]['status'] for m in MODES]
    scored = all(v['passes'] for v in views.values())
    if not all(v['support'] for v in views.values()) or raw!='SHARED_OBSTRUCTION':
        outcome = 'UNASSESSABLE'
    elif scored and adjusted=='COMMON_CAPACITY':
        outcome = 'ALIGNMENT_SELECTION_SUPPORTED'
    elif scored:
        outcome = 'HELD_SCORE_IMPROVEMENT_ONLY'
    elif adjusted=='COMMON_CAPACITY':
        outcome = 'COMMON_CAPACITY_ONLY'
    else:
        outcome = 'UNRESOLVED'
    return dict(outcome=outcome,decision=dict(status=outcome,raw=raw,adjusted=adjusted,score_passes=scored),
                views=views,capacity=verdict,baseline=gap,training=fits,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    feasibility.qualify()
    p = {'a':F(1,3),'b':F(2,3)}
    q,z = propensity(p,Counter(a=4,b=4),Counter(a=3,b=1))
    assert q=={'a':F(7,17),'b':F(10,17)} and z['prior']=='1/2'
    q,z = propensity(p,Counter(a=4,b=4),Counter())
    assert q==p and z['fallback']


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
    assert all(v['support'] for v in r['views'].values())
    assert all(v['panels'] for v in r['capacity'].values()) and len(r['training'])==5
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact selection probabilities and zero-cell fallback','frozen baseline and adjusted normalized marginals','exact held routing and rate constraints','full invented score and certificate audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
