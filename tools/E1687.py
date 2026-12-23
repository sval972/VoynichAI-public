"""Compute the sharp unfamiliar-word floor under adaptive exact reuse."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import exp, fsum, log, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1685 as setup

base,edits,encode,prior = setup.base,setup.edits,setup.encode,setup.prior
SOURCE = setup.SOURCE
OUT = 'results/E1687'
REG = 'data/metadata/E1687_registration.json'
PROTOCOL = 'experiments/E1687_ADAPTIVE_EXACT_REUSE_NOVELTY_FLOOR_PROTOCOL.md'
CODE = 'tools/E1687.py'
LAWS = ('PAGE_FREE','GROUP_FREE','PAGE_FIXED','PAGE_IDEAL')
LAMBDA = (0,.5,1,2,4,8,16,32,64,128,256)


def fresh_share(i,law):
    return Fraction(7,7+i) if law=='PAGE_FIXED' else Fraction(int(i==0))


def floor_terms(q,law,audit):
    if law=='PAGE_IDEAL':
        return [q[0]]+[0]*(len(q)-1)
    f = 1
    out = []
    for i,p in enumerate(q):
        if audit:
            f = prod(q[:i])
        share = fresh_share(i,law)
        out.append(p*(f+(1-f)*share))
        f *= p
    return out


def pgf(q,law,ticket,audit):
    if law=='PAGE_IDEAL':
        return 1-q[0]+q[0]*ticket
    if audit:
        suffix = 1
        terms = []
        for i in range(len(q)-1,-1,-1):
            terms.append(prod(q[:i])*(1-q[i])*ticket**i*suffix)
            residual = fresh_share(i,law)*q[i]
            suffix *= 1-residual+residual*ticket
        terms.append(prod(q)*ticket**len(q))
        return fsum(terms)
    none,have = 1,1
    for i in range(len(q)-1,-1,-1):
        p = q[i]
        none = p*ticket*none+(1-p)*have
        residual = fresh_share(i,law)*p
        have *= 1-residual+residual*ticket
    return none


def frame(queries,identities,tables,stocks,audit,budget):
    offsets = {r['locus']:r['conversion_identity']['source_line_start'] for r in identities}
    queries = sorted(queries,key=lambda x:(x[1]['group'],offsets[x[1]['locus']],x[1]['locus'],x[1]['position']))
    forecasts = {}
    groups,pages,group_cells = defaultdict(list),defaultdict(list),defaultdict(list)
    ledger = []
    for _,r,key in queries:
        budget()
        role = r['role']
        slot = role,key
        if slot not in forecasts:
            masses,_ = setup.owned_source.masses(role,stocks[key],tables[key[0]],audit,budget)
            q = 1-masses['SPLICE']
            assert 0<q<1
            forecasts[slot] = q
        group,page,shape = r['group'],r['page'],key[1:]
        q = forecasts[slot]
        groups[group].append(r['novel'])
        pages[group,page,shape].append(q)
        group_cells[group,shape].append(q)
        ledger.append([r['locus'],r['position'],group,page,offsets[r['locus']],role,list(key),r['word_sha256'],r['novel']])
    support = dict(words=len(queries),groups=len(groups),page_cells=len(pages),group_cells=len(group_cells),
                   page_history=len(queries)-len(pages),group_history=len(queries)-len(group_cells))
    return groups,pages,group_cells,ledger,forecasts,support


def summarize(groups,pages,group_cells,audit,index,budget):
    n = {g:len(v) for g,v in groups.items()}
    observed_by_group = {g:sum(v)/n[g] for g,v in groups.items()}
    observed_sum = fsum(observed_by_group.values())
    observed = observed_sum*1000/len(groups)
    boot = base.reference_bootstrap if audit else base.bootstrap
    results = {}
    for law in LAWS:
        cells = group_cells if law=='GROUP_FREE' else pages
        expected = defaultdict(list)
        for key,q in sorted(cells.items()):
            expected[key[0]].extend(floor_terms(q,law,audit))
        rows = []
        for g in sorted(groups):
            assert len(expected[g])==n[g]
            rate = fsum(expected[g])/n[g]
            rows.append(dict(group=g,glyphs=1,gain_bits=1000*(rate-observed_by_group[g]),expected=1000*rate))
        result = boot(rows,1687000+index)
        result['summary']['negative_groups'] = sum(r['gain_bits']<-1e-10 for r in rows)
        tail = []
        for t in LAMBDA:
            budget()
            log_bound = t*observed_sum+fsum(log(pgf(q,law,exp(-t/n[k[0]]),audit)) for k,q in cells.items())
            tail.append([t,min(0,log_bound)])
        strength,bound = min(tail,key=lambda row:row[1])
        result.update(expected=fsum(r['expected'] for r in rows)/len(rows),groups=rows,
                      tail_log_bounds=tail,chosen_lambda=strength,tail_bound=exp(bound))
        results[law] = result
    return dict(observed=observed,observed_counts={g:[n[g],sum(v)] for g,v in groups.items()},laws=results)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,identities,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==setup.owned_source.EXPECTED[v]
        groups,pages,group_cells,ledger,forecasts,support = frame(queries,identities,tables,stocks,audit,budget)
        views[v] = dict(support=support,identities=identities,coverage=coverage,rejected=rejected,stocks=roster,
            ledger=ledger,forecasts=[[role,list(key),q] for (role,key),q in sorted(forecasts.items())])
        prepared[v] = groups,pages,group_cells
        checkpoint(dict(view=v,support=support))
    if any(v['support']['words']<1000 or v['support']['groups']<20 or v['support']['page_history']<300
           for v in views.values()):
        return dict(outcome='UNASSESSABLE_REUSE_NOVELTY_FLOOR',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        views[v].update(summarize(*prepared[v],audit,i,budget))
    decision = {}
    for law in LAWS:
        decision[law] = all(r['summary']['mean']>5 and r['summary']['low']>1e-10 and r['tail_bound']<.01
                            for r in (v['laws'][law] for v in views.values()))
    outcome = next((law+'_FLOOR_VIOLATION' for law in ('PAGE_IDEAL','GROUP_FREE','PAGE_FREE','PAGE_FIXED')
                    if decision[law]),'UNRESOLVED_REUSE_NOVELTY_FLOOR')
    return dict(outcome=outcome,violations=decision,views=views,source_policy_counts=policy)


def optimal(q,i,have,law):
    if i==len(q):
        return Fraction()
    a = q[i]
    tail = optimal(q,i+1,have,law)
    known_tail = optimal(q,i+1,True,law)
    draw = a*(1+tail)+(1-a)*known_tail
    if i==0:
        return draw
    copy = known_tail if have else 1+tail
    w = fresh_share(i,law)
    return min(draw,w*draw+(1-w)*copy)


def qualify():
    for q in product((Fraction(1,5),Fraction(1,2),Fraction(4,5)),repeat=4):
        for law in LAWS[:3]:
            terms = floor_terms(q,law,False)
            assert terms==floor_terms(q,law,True)
            assert sum(terms)==optimal(q,0,False,law)
            for z in (.01,.4,.8,1.):
                assert abs(pgf(q,law,z,False)-pgf(q,law,z,True))<1e-14
            assert abs((1-pgf(q,law,1-1e-7,False))/1e-7-float(sum(terms)))<1e-6
        first,second = q[:2],q[2:]
        assert sum(floor_terms(q,'GROUP_FREE',False))<=sum(floor_terms(first,'PAGE_FREE',False))+sum(floor_terms(second,'PAGE_FREE',False))
        assert sum(floor_terms(q,'PAGE_IDEAL',False))==q[0]


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,setup.page.working_set())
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
        return setup.page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    setup.layout_metadata()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in setup.owned_source.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['ledger']) for v in r['views'].values())==17676
    assert all(len(v['laws'])==4 for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['81 exhaustive four-slot policies','independent first-success generating function','scope and ideal envelopes',
                'native metadata loader','17,676 full-size rows','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        setup.layout_metadata()
        qualify()
        print('LAYOUT_AND_FORMULAS_PASS')
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
