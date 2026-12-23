"""Separate before-cut and after-cut signs in the complete partition law."""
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
from tools import E1903 as markers

partition,known = markers.partition,markers.known
base,page,encode = markers.base,markers.page,markers.encode
SOURCE = markers.SOURCE
OUT = 'results/E1906'
REG = 'data/metadata/E1906_registration.json'
PROTOCOL = 'experiments/E1906_FACING_SIDE_SEGMENTATION_PROTOCOL.md'
CODE = 'tools/E1906.py'
LAWS = ('WIDTH','BEFORE','AFTER','BOTH')
PAIRS = (('BEFORE','WIDTH'),('AFTER','WIDTH'),('BOTH','BEFORE'),('BOTH','AFTER'))


def side_odds(counts,n,both,audit):
    inner,gap = (markers.marginal_probabilities(c,n,audit) for c in counts)
    before,after = ([log2(v/u) for u,v in zip(a,b,strict=True)] for a,b in zip(inner,gap,strict=True))
    ending = {(a,b):before[a] for a in range(n) for b in range(n)}
    opening = {(a,b):after[b] for a in range(n) for b in range(n)}
    assert all(abs(ending[key]+opening[key]-value)<1e-12 for key,value in both.items())
    return ending,opening,both


def fit_laws(fit,rows,audit):
    widths,convert,maps,log_continue,opportunities = markers.fit_laws(fit,rows,audit)
    both = maps[-1]
    counts = known.joins.paired_counts(rows,convert)
    assert opportunities==counts[0].total()
    assert widths[0].total()==len(fit)
    n = max(a for a,_ in both)+1
    return widths,convert,side_odds(counts,n,both,audit),log_continue,opportunities


def summarize(groups,training,seed,audit):
    ledger = {}
    for g,rows in groups.items():
        ledger[g] = dict(lines=len(rows),models={
            law:{k:fsum(row[i][k] for row in rows)/len(rows) for k in ('score','exact','brier')}
            for i,law in enumerate(LAWS)})
    support = len(ledger)>=25 and sum(x['lines'] for x in ledger.values())>=200
    support &= all(f['opportunities']>=500 for f in training.values())
    contrasts = {}
    if len(ledger)>=2:
        for i,(a,b) in enumerate(PAIRS):
            effects = {}
            for j,(metric,margin) in enumerate((('score',.025),('exact',.01))):
                differences = {g:r['models'][a][metric]-r['models'][b][metric] for g,r in ledger.items()}
                e = markers.effects.effect(differences,seed+2*i+j,audit)[0]
                effects[metric] = e | dict(passes=support and min(e['mean'],e['deletion'][0])>margin and e['range'][0]>0)
            contrasts[a+'_minus_'+b] = effects
    means = {law:{k:fsum(r['models'][law][k] for r in ledger.values())/len(ledger)
                  for k in ('score','exact','brier')} for law in LAWS if ledger}
    return dict(support=support,groups=len(ledger),lines=sum(r['lines'] for r in ledger.values()),
                models=means,ledger=ledger,contrasts=contrasts,training=training)


def decide(views):
    if not all(v['support'] for v in views.values()):
        return 'UNASSESSABLE'
    def passes(pair,metric):
        return all(v['contrasts'][pair][metric]['passes'] for v in views.values())
    def bounded(side):
        for v in views.values():
            pair = v['contrasts']['BOTH_minus_'+side]
            for metric,cap in (('score',.025),('exact',.03)):
                z = pair[metric]
                if max(map(abs,(z['mean'],*z['deletion'],*z['range'])))>cap:
                    return False
        return True
    if all(passes(a+'_minus_WIDTH','score') and passes('BOTH_minus_'+a,'score')
           for a in ('BEFORE','AFTER')):
        return 'BOTH_SIDES' if all(passes('BOTH_minus_'+a,'exact') for a in ('BEFORE','AFTER')) else 'BOTH_SCORE_ONLY'
    sufficient = [a for a in ('BEFORE','AFTER') if passes(a+'_minus_WIDTH','score') and bounded(a)]
    if len(sufficient)==1:
        return sufficient[0]+'_SUFFICIENT'
    if len(sufficient)==2:
        return 'EITHER_SUFFICIENT'
    return 'OPEN'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(view,src) in enumerate(entries.items()):
        rows = markers.spelling.project(src,audit,budget)
        groups = defaultdict(list)
        training = {}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fit = [r for r in src.values() if r['fold']!=held]
            query = [(l,r) for l,r in src.items() if r['fold']==held]
            assert {r['group'] for r in fit}.isdisjoint({r['group'] for _,r in query})
            law = fit_laws(fit,[r for r in rows if r['fold']!=held],audit)
            decision_hash = sha256()
            for l,r in query:
                words = r['tokens']
                scores = markers.score(words,law,audit,budget)
                decision_hash.update(encode([l,list(map(len,words)),[z.pop('partition') for z in scores]]))
                groups[r['group']].append(scores)
            training[str(held)] = dict(query=len(query),opportunities=law[-1],partition_hash=decision_hash.hexdigest())
            checkpoint(dict(view=view,fold=held,**training[str(held)]))
        geometry = [(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in src.items()]
        views[view] = summarize(groups,training,1906000+100*i,audit) | dict(
            line_geometry_sha=sha256(encode(geometry)).hexdigest())
    return dict(outcome='FACING_SIDE_SEGMENTATION_'+decide(views),views=views,source_policy_counts=policy)


def qualify():
    partition.qualify()
    inner = Counter({(0,0):4,(0,1):5,(1,0):2,(1,1):3})
    gap = Counter({(0,0):1,(0,1):7,(1,0):4,(1,1):2})
    for audit in (False,True):
        full = {k:r[1]/partition.LN2 for k,r in known.cell_ratios((inner,gap),2,audit).items()}
        before,after,both = side_odds((inner,gap),2,full,audit)
        assert before[0,0]==before[0,1] and before[0,0]!=before[1,0]
        assert after[0,0]==after[1,0] and after[0,0]!=after[0,1]
        assert both is full
        only_before = Counter({(0,0):5,(0,1):5,(1,0):2,(1,1):2})
        independent = Counter({(0,0):4,(0,1):4,(1,0):3,(1,1):3})
        equal_columns = side_odds((independent,only_before),2,
            {k:r[1]/partition.LN2 for k,r in known.cell_ratios((independent,only_before),2,audit).items()},audit)
        assert any(equal_columns[0].values()) and not any(equal_columns[1].values())
    assert decide({'ZL':summarize({}, {}, 1, False)})=='UNASSESSABLE'


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in markers.fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(r['support'] and set(r['models'])==set(LAWS) for r in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['complete partition oracle','marginal product identity','single-sided neutrality','both full-size invented phases']))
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
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
