"""Compare complete conditional pair forecasts under raw and adjusted marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1779 as selection

prior = selection.prior
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound = prior.matched,prior.aligned_scope,prior.bound
SOURCE = prior.SOURCE
OUT = 'results/E1780'
REG = 'data/metadata/E1780_registration.json'
PROTOCOL = 'experiments/E1780_ADJUSTED_LINK_COMPLETE_FORECAST_PROTOCOL.md'
CODE = 'tools/E1780.py'
MARGINALS = ('RAW','ADJUSTED')
MODES = ('RAW_IID','RAW_MIX','ADJUSTED_IID','ADJUSTED_MIX')


def prepare(rows,sites,excluded,audit,budget):
    stock,adjacency,raw,receipt = prior.prepare(rows,excluded,audit,budget)
    adjusted,summary = {},{}
    for v,rs in rows.items():
        fitting = [r for r in rs if r['fold'] not in excluded]
        assert not ({r['group'] for r in fitting}&{r['group'] for r in rs if r['fold'] in excluded})
        adjusted[v],summary[v] = selection.adjust(fitting,sites[v],stock,raw[v],adjacency,min(excluded),audit,budget)
    return stock,adjacency,dict(RAW=raw,ADJUSTED=adjusted),receipt | dict(selection=summary)


def base_pair_score(lines, probabilities, audit):
    size = [r.total() for r in lines]
    logged = [fsum(n*log2(float(probabilities[w])) for w,n in row.items()) for row in lines]
    if audit:
        return fsum((logged[i]*size[j]+logged[j]*size[i])/2 for i,j in combinations(range(len(lines)),2))
    total = sum(size)
    return fsum(v*(total-n)/2 for v,n in zip(logged,size,strict=True))


def complete_baseline(rows,sites,stock,law,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,w = (r[k] for k in ('page','group','locus','word'))
        assert identity.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            q = pages[p].setdefault(l,defaultdict(Counter))
            q[r['role'],int(bool(r['kind']))][w] += 1
    groups = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            rows = [z[c] for z in lines.values() if c in z]
            if len(rows)>1:
                groups[identity[p]].append(base_pair_score(rows,law[c]['p'],audit))
    return {g:fsum(q) for g,q in groups.items()}


def fold_rows(query,sites,stock,law,adjacency,weights,audit,budget):
    group = prior.combine(prior.project(query,sites,stock,law,adjacency,weights,audit,budget),weights is not None)
    if weights is not None:
        log_p = complete_baseline(query,sites,stock,law,audit,budget)
        assert log_p.keys()==group.keys()
        for g,r in group.items():
            r['absolute'] = [log_p[g]+r['score'][i] for i in (0,3)]
    return group


def summarize(data,seed,audit):
    raw,adj = (data[m] for m in MARGINALS)
    assert {g:r['counts'] for g,r in raw.items()}=={g:r['counts'] for g,r in adj.items()}
    n,h,e,t,u = [sum(r['counts'][j] for r in raw.values()) for j in range(5)]
    support = len(raw)>=20 and n>=10000 and h>=100 and e>=100
    triples = sum(r['counts'][3]>0 for r in raw.values())>=20 and t>=10000 and u>=25
    out = dict(groups=len(raw),counts=[n,h,e,t,u],support=support,triple_support=triples)
    if not support:
        return out
    table = {g:dict(counts=r['counts'],absolute=r['absolute']+adj[g]['absolute']) for g,r in raw.items()}
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for i,a in enumerate(MODES):
        for j,b in enumerate(MODES):
            if i==j:
                continue
            values = [dict(group=g,glyphs=r['counts'][0],gain_bits=r['absolute'][i]-r['absolute'][j])
                      for g,r in table.items()]
            contrasts[a+'-'+b] = boot(values,seed)['summary']
    rates = {m+'_'+name:{event:prior.rate_summary(data[m],k,i) for i,event in enumerate(('EXACT','EDIT','TRIPLE'))}
             for m in MARGINALS for name,k in (('IID',0),('MIX',3))}
    return out | dict(contrasts=contrasts,rates=rates,ledger=table)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    queries = {k:{v:[r for r in rs if r['fold']==k] for v,rs in rows.items()} for k in fold_numbers}
    pseudo = {m:{k:{v:{} for v in rows} for k in fold_numbers} for m in MARGINALS}
    nested = {}
    for a,b in combinations(fold_numbers,2):
        stock,adjacency,laws,receipt = prepare(rows,sites,{a,b},audit,budget)
        nested[f'{a},{b}'] = receipt
        for outer,target in ((a,b),(b,a)):
            for m in MARGINALS:
                for v,rs in queries[target].items():
                    q = fold_rows(rs,sites[v],stock,laws[m][v],adjacency,None,audit,budget)
                    assert not pseudo[m][outer][v].keys()&q.keys()
                    pseudo[m][outer][v].update(q)
        checkpoint(dict(exclusions=[a,b],raw_and_adjusted=True))
    held = {v:{m:{} for m in MARGINALS} for v in rows}
    parameters = {}
    for outer in fold_numbers:
        stock,adjacency,laws,receipt = prepare(rows,sites,{outer},audit,budget)
        info = {}
        for m in MARGINALS:
            weights,fit = prior.weight_fit(pseudo[m][outer])
            info[m] = fit | dict(weights={k:list(map(str,r)) for k,r in weights.items()})
            for v,rs in queries[outer].items():
                q = fold_rows(rs,sites[v],stock,laws[m][v],adjacency,weights,audit,budget)
                assert not held[v][m].keys()&q.keys()
                held[v][m].update(q)
        parameters[str(outer)] = dict(laws=receipt,models=info)
        checkpoint(dict(outer=outer,qualified={m:z['support'] for m,z in info.items()}))
    for m in MARGINALS:
        assert {g:r['counts'] for g,r in held['ZL_EVA'][m].items()}=={
                g:r['counts'] for g,r in held['IT_EVA'][m].items()}
    views = {v:summarize(q,1780000+i,audit) for i,(v,q) in enumerate(held.items())}
    supported = all(sum(p['models'][m]['support'] for p in parameters.values())>=4 for m in MARGINALS) and all(
                    v['support'] for v in views.values())
    winner,calibrated = False,[]
    if supported:
        winner = all(z['contrasts']['ADJUSTED_MIX-'+m]['mean']>.005 and
                     z['contrasts']['ADJUSTED_MIX-'+m]['low']>1e-10 for z in views.values() for m in MODES[:-1])
        calibrated = [m for m in MODES if all(z['triple_support'] and all(r['passes'] for r in z['rates'][m].values())
                                             for z in views.values())]
    outcome = 'ADJUSTED_FORECAST_ADVANTAGE' if winner else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    return dict(outcome=outcome,decision=dict(status=outcome,calibrated=calibrated),views=views,
                parameters=parameters,nested=nested,alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),
                source_policy_counts=policy)


def qualify():
    selection.qualify()
    prior.qualify()
    p = {'aa':F(1,4),'ab':F(1,2),'bb':F(1,4)}
    rows = [Counter(aa=2,ab=1),Counter(ab=1,bb=1),Counter(aa=1,bb=1)]
    direct = fsum((log2(float(p[a]))+log2(float(p[b])))/2 for x,y in combinations(rows,2)
                  for a,b in product(x.elements(),y.elements()))
    assert base_pair_score(rows,p,True)==base_pair_score(rows,p,False)==direct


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
    assert all(v['support'] and v['triple_support'] for v in r['views'].values())
    assert len(r['nested'])==10 and all(sum(x['models'][m]['support'] for x in r['parameters'].values())>=4 for m in MARGINALS)
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['complete conditional scores in both orientations','equal known support and held routing','unchanged nested moment fit','full invented raw and adjusted pair audit']))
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
