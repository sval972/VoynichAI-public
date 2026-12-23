"""Compare own and crossed role inventories at matched spelling widths."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1847 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
SOURCE = earlier.native.SOURCE
OUT = 'results/E1853'
REG = 'data/metadata/E1853_registration.json'
PROTOCOL = 'experiments/E1853_EQUAL_ROLE_STOCK_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1853.py'
TERMS = ('OWN','CROSS','MIX','FINAL_REDUCTION','BODY_REDUCTION')


def opportunities(lines,audit,budget,checkpoint,view):
    by_fold = defaultdict(lambda:defaultdict(Counter))
    stock = defaultdict(Counter)
    for _,f,forms in lines:
        for j,w in enumerate(forms[0][1:],1):
            role = int(j==len(forms[0])-1)
            widths = tuple(len(z[j]) for z in forms)
            stock[widths,role][w] += 1
            by_fold[f][widths,role][w] += 1
    by_group = defaultdict(list)
    counts = {}
    for f,held in sorted(by_fold.items()):
        budget()
        train = {k:c-held.get(k,Counter()) for k,c in stock.items()}
        widths = {k for k,_ in train}
        fit = {k:([train.get((k,i),Counter()) for i in range(2)]) for k in widths}
        totals = {k:[c.total() for c in z] for k,z in fit.items()}
        exposure = {k:min(60,*ns) for k,ns in totals.items()}
        cache = {}
        def probability(w,k,role):
            n = totals[k][role]
            freq = fit[k][role][w]
            key = n,freq,exposure[k]
            if key not in cache:
                cache[key] = earlier.absence(*key,audit)
            return cache[key]
        retained = 0
        widths_used = Counter()
        same_line = 0
        for g,k,forms in lines:
            if k!=f:
                continue
            width = tuple(len(z[-1]) for z in forms)
            indices = [j for j in range(1,len(forms[0])-1) if tuple(len(z[j]) for z in forms)==width]
            if not indices:
                continue
            same_line += 1
            if exposure.get(width,0)<20:
                continue
            final,body = forms[0][-1],[forms[0][j] for j in indices]
            f_b,f_t = [probability(final,width,s) for s in (0,1)]
            b = [[probability(w,width,s) for s in (0,1)] for w in body]
            b_b,b_t = (fsum(z)/len(z) for z in zip(*b,strict=True))
            varying = any(abs(f_b+f_t-x-y)>1e-12 for x,y in b)
            by_group[g].append(dict(values=[f_t,f_b,b_t,b_b],varying=varying,body_candidates=len(body)))
            retained += 1
            widths_used[width] += 1
        counts[str(f)] = dict(matched=retained,pre_exposure_matched=same_line,
            used_widths=[[list(k),exposure[k],totals[k],v] for k,v in sorted(widths_used.items())])
        checkpoint(dict(view=view,fold=f,matched=retained,pre_exposure_matched=same_line,widths=len(widths_used)))
    assert len(counts)==5
    return by_group,counts


def contrasts(values,audit):
    f_t,f_b,b_t,b_b = values
    own,cross = f_t-b_b,f_b-b_t
    mix = (f_t+f_b-b_t-b_b)/2 if audit else (own+cross)/2
    assert abs(mix-(own+cross)/2)<1e-12
    return own,cross,mix,f_b-f_t,b_t-b_b


def summarize(groups,seed,audit):
    n = len(groups)
    lines = sum(map(len,groups.values()))
    varied = sum(r['varying'] for z in groups.values() for r in z)
    support = n>=25 and lines>=140 and varied>=50
    out = dict(status='UNASSESSABLE',support=support,groups=n,lines=lines,variable=varied,
               candidates=sum(r['body_candidates'] for z in groups.values() for r in z))
    if n<2:
        return out
    ledger = {g:[fsum(z)/len(z) for z in zip(*(r['values'] for r in rs),strict=True)]
              for g,rs in groups.items()}
    effects = {k:earlier.effect({g:contrasts(z,audit)[i] for g,z in ledger.items()},seed,audit)[0]
               for i,k in enumerate(TERMS)}
    def clears(k,margin):
        z = effects[k]
        return min(z['mean'],*z['deletion'])>margin and z['range'][0]>0
    own = effects['OWN']
    equivalent = max(abs(own['mean']),*map(abs,own['deletion']),*map(abs,own['range']))<=.04
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if clears('MIX',.03):
            if clears('OWN',.03):
                status = 'OWN_GAP_PERSISTS'
            elif equivalent and all(clears(k,.02) for k in TERMS[-2:]):
                status = 'STOCK_SEPARATION_SUFFICIENT'
    return out|dict(status=status,effects=effects,own_equivalent=equivalent,
        mean_forecasts=[fsum(z[j] for z in ledger.values())/n for j in range(4)],ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,z) in enumerate(entries.items()):
        groups,counts = opportunities(earlier.native_lines(z),audit,budget,checkpoint,v)
        views[v] = summarize(groups,1853000+i,audit)|dict(fold_exposure=counts)
    states = {z['status'] for z in views.values()}
    status = 'UNASSESSABLE' if 'UNASSESSABLE' in states else 'OPEN'
    if len(states)==1:
        status = next(iter(states))
    outcome = 'EQUAL_ROLE_NOVELTY_'+status
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        for row,want in (((.55,.66,.41,.30),'OWN_GAP_PERSISTS'),
                         ((.30,.60,.40,.30),'STOCK_SEPARATION_SUFFICIENT'),
                         ((.3,.3,.3,.3),'OPEN')):
            groups = {str(g):[dict(values=row,varying=True,body_candidates=1)]*7 for g in range(26)}
            z = summarize(groups,1853000,audit)
            assert z['status']==want
        lines = [(str(g),g%5,(('solo','dalo','delo'),('solo','dalo','delo'))) for g in range(50)]
        groups,counts = opportunities(lines,audit,lambda:None,lambda r:None,'OWN')
        assert len(groups)==50 and all(p['used_widths']==[[[4,4],40,[40,40],10]] for p in counts.values())


fixture = earlier.native.fixture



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
        assert len(r['views'])==2 and all(p['lines'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['equal paired-width exposure and first-word refusal','exact novelty decomposition','both outcome directions and equivalence','both complete invented phases']))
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
