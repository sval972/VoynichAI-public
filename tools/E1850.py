"""Compare the last novelty step with its immediate predecessor on TRAIN."""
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
OUT = 'results/E1850'
REG = 'data/metadata/E1850_registration.json'
PROTOCOL = 'experiments/E1850_TERMINAL_NOVELTY_JUMP_PROTOCOL.md'
CODE = 'tools/E1850.py'


def band(length):
    assert length>=4
    return 0 if length<=6 else 1 if length<=9 else 2


def project(lines,audit,budget,checkpoint,view):
    by_fold = defaultdict(Counter)
    total = Counter()
    for g,f,forms in lines:
        by_fold[f].update(forms[0])
        total.update(forms[0])
    strata = defaultdict(lambda:[[],[],[]])
    fit_sizes = {}
    for held,counts in sorted(by_fold.items()):
        budget()
        train = total-counts
        n = train.total()
        assert n>=earlier.WORD_BUDGET
        fit_sizes[str(held)] = n
        cache = {}
        examined = 0
        for g,f,forms in lines:
            if f!=held or len(forms[0])<4:
                continue
            for j in range(3):
                i = j-3
                w = forms[0][i]
                widths = tuple(len(z[i]) for z in forms)
                count = train[w]
                if count not in cache:
                    cache[count] = earlier.absence(n,count,earlier.WORD_BUDGET,audit)
                strata[g,band(len(forms[0])),widths][j].append(cache[count])
            examined += 1
        checkpoint(dict(view=view,fold=held,fitting_words=n,lines=examined))
    assert len(fit_sizes)==5
    return strata,fit_sizes


def assessment(strata,seed,audit):
    by_group = defaultdict(list)
    original = [0,0,0]
    excluded = [0,0,0]
    for (g,b,widths),arms in sorted(strata.items()):
        n = [len(x) for x in arms]
        original = [a+b for a,b in zip(original,n,strict=True)]
        w = min(n)
        if not w:
            excluded = [a+b for a,b in zip(excluded,n,strict=True)]
            continue
        by_group[g].append(dict(band=b,widths=widths,counts=n,weight=w,
                                means=[fsum(x)/m for x,m in zip(arms,n,strict=True)]))
    n = len(by_group)
    cells = sum(map(len,by_group.values()))
    weight = sum(r['weight'] for rows in by_group.values() for r in rows)
    support = n>=15 and cells>=30 and weight>=100
    out = dict(groups=n,strata=cells,weight=weight,original_counts=original,unmatched_counts=excluded,
               support=support,status='UNASSESSABLE',ledger=by_group)
    if n<2:
        return out
    pooled = {}
    for g,rows in sorted(by_group.items()):
        m = sum(z['weight'] for z in rows)
        pooled[g] = [fsum(z['weight']*z['means'][j] for z in rows)/m for j in range(3)]
    g1 = {g:z[2]-z[1] for g,z in pooled.items()}
    g0 = {g:z[1]-z[0] for g,z in pooled.items()}
    delta = {g:g1[g]-g0[g] for g in pooled}
    effects = {k:earlier.effect(v,seed,audit)[0] for k,v in (('G1',g1),('G0',g0),('DELTA',delta))}
    eq = max(abs(effects['DELTA']['mean']),*map(abs,effects['DELTA']['deletion']),
             *map(abs,effects['DELTA']['range']))<=.03
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if all(min(effects[k]['mean'],*effects[k]['deletion'])>.04 and effects[k]['range'][0]>0
               for k in ('G1','DELTA')):
            status = 'TERMINAL_JUMP'
        elif eq and effects['G1']['passes'] and effects['G0']['passes']:
            status = 'GRADUAL_RISE'
    return out|dict(status=status,effects=effects,delta_equivalent=eq,
        standardized_rates=[fsum(z[j] for z in pooled.values())/n for j in range(3)])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    records,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for j,(v,z) in enumerate(records.items()):
        strata,fit = project(earlier.native_lines(z),audit,budget,checkpoint,v)
        views[v] = assessment(strata,1850000+j,audit)|dict(fitting_words=fit)
    states = {z['status'] for z in views.values()}
    state = 'OPEN'
    if 'UNASSESSABLE' in states:
        state = 'UNASSESSABLE'
    elif states in ({'TERMINAL_JUMP'},{'GRADUAL_RISE'}):
        state = next(iter(states))
    outcome = 'FINAL_NOVELTY_'+state
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,source_policy_counts=policy)


def qualify():
    assert [band(n) for n in (4,6,7,9,10,15)]==[0,0,1,1,2,2]
    for audit in (False,True):
        for values,want in (((.2,.23,.5),'TERMINAL_JUMP'),((.2,.3,.4),'GRADUAL_RISE'),
                            ((.2,.2,.2),'OPEN')):
            strata = {(str(g),b,(4,4)):[[p]*m for p,m in zip(values,(4,5,6),strict=True)]
                      for g in range(16) for b in range(2)}
            strata[('omitted',1,(5,5))] = [[.1],[.2],[]]
            z = assessment(strata,1850000,audit)
            assert z['weight']==128 and z['unmatched_counts']==[1,1,0] and z['status']==want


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
        assert len(r['views'])==2 and all(p['weight'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['three-way common-stratum weighting','exact role and length geometry','opposing model and null outcomes','both complete invented phases']))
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
