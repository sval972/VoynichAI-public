"""Compare a role-neutral spelling forecast at matched held widths."""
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
from tools import E1869 as mix

base,page,edits,aligned,encode = mix.base,mix.page,mix.edits,mix.aligned,mix.encode
fused,spelling,effects = mix.fused,mix.spelling,mix.effects
SOURCE = mix.SOURCE
OUT = 'results/E1870'
REG = 'data/metadata/E1870_registration.json'
PROTOCOL = 'experiments/E1870_ROLE_SPECIFIC_MIXED_SPELLING_PROTOCOL.md'
CODE = 'tools/E1870.py'
NAMES = ('WHOLE','EDGE','MIX')
fixture = mix.fixture


def role_balance(table,j,audit):
    paired = [z for z in table.values() if z[0] and z[1]]
    assert paired
    if audit:
        means = [fsum(v[j]/(2*len(arm)) for arm in z for v in arm) for z in paired]
    else:
        means = [fsum(fsum(v[j] for v in arm)/len(arm) for arm in z)/2 for z in paired]
    return fsum(means)/len(means),len(paired)


def tune(rows,audit,budget):
    results = [defaultdict(lambda:[[],[]]) for _ in NAMES]
    for held in sorted({r['fold'] for r in rows}):
        budget()
        fit = [r for r in rows if r['fold']!=held]
        test = [r for r in rows if r['fold']==held]
        assert not ({r['group'] for r in fit}&{r['group'] for r in test})
        law = mix.MixtureLaw(fit,audit)
        for i,r in enumerate(test):
            if i%100==0:
                budget()
            b,*parts = law.probabilities(r['word'])
            for z,p in zip(results,parts,strict=True):
                z[r['group']][int(r['role']==2)].append([log2(fused.mix(b,p,t)) for t in fused.GRID])
    out = []
    for z in results:
        checked = [role_balance(z,j,audit) for j in range(len(fused.GRID))]
        scores = [v for v,_ in checked]
        w = next(t for t,s in zip(fused.GRID,scores,strict=True) if s>=max(scores)-1e-12)
        out.append(dict(weight=w,scores=scores,groups=checked[0][1],unpaired_groups=len(z)-checked[0][1]))
    return out


def summarize(strata,seed,audit,pages):
    by_group = defaultdict(lambda:defaultdict(list))
    unmatched = Counter()
    for (g,p,w),sides in sorted(strata.items()):
        counts = list(map(len,sides))
        n = min(counts)
        if not n:
            unmatched['body'] += counts[0]
            unmatched['final'] += counts[1]
            continue
        means = [tuple(fsum(x)/len(x) for x in zip(*z,strict=True)) for z in sides]
        by_group[g][p].append((n,means,counts,w))
    ledger = {}
    for g,zz in by_group.items():
        per_page = []
        pairs = cells = 0
        raw = [0,0]
        for p,z in sorted(zz.items()):
            w = sum(n for n,*_ in z)
            means = [[fsum(n*m[role][j] for n,m,_,_ in z)/w for j in range(len(NAMES))]
                     for role in (0,1)]
            per_page.append(means)
            pairs += w
            cells += len(z)
            raw = [sum([raw[i],*(counts[i] for _,_,counts,_ in z)]) for i in (0,1)]
        mean = [[fsum(r[role][j] for r in per_page)/len(per_page) for j in range(len(NAMES))]
                for role in (0,1)]
        ledger[g] = dict(gains=mean,match_weight=pairs,cells=cells,units=len(per_page),raw_body_final=raw)
    units = sum(z['units'] for z in ledger.values())
    weight = sum(z['match_weight'] for z in ledger.values())
    support = len(ledger)>=12 and weight>=60 and (not pages or units>=15)
    panels = {}
    if len(ledger)>=2:
        for j,name in enumerate(NAMES):
            groups = {g:[z['gains'][0][j],z['gains'][1][j],z['gains'][1][j]-z['gains'][0][j]] for g,z in ledger.items()}
            panels[name] = {role:effects.effect({g:z[i] for g,z in groups.items()},seed+3*j+i,audit)[0]
                            for i,role in enumerate(('body','final','difference'))}
    return dict(groups=len(ledger),units=units,match_weight=weight,support=support,panels=panels,
                ledger=ledger,unmatched=dict(unmatched))


def classify(z):
    if not z['support']:
        return 'UNASSESSABLE'
    panel = z['panels']['MIX']
    b,f,d = (panel[k] for k in ('body','final','difference'))
    def positive(t):
        return min(t['mean'],*t['deletion'])>=.10 and t['range'][0]>0
    if positive(f) and positive(d):
        return 'FINAL'
    if positive(b) and max(d['mean'],*d['deletion'])<=-.10 and d['range'][1]<0:
        return 'BODY'
    if positive(b) and positive(f) and max(abs(d['mean']),*map(abs,d['deletion']),*map(abs,d['range']))<=.10:
        return 'GENERAL'
    return 'OPEN'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        by_page,by_group = (defaultdict(lambda:[[],[]]) for _ in range(2))
        training = {}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            query = [r for r in rows if r['fold']==held and r['novel']]
            assert not ({r['group'] for r in train}&{r['group'] for r in query})
            trained = tune(train,audit,budget)
            model = mix.MixtureLaw(train,audit)
            assert all(r['i']>0 and r['role'] in (0,1,2) for r in query)
            for r in query:
                b,*parts = model.probabilities(r['word'])
                z = [log2(fused.mix(b,p,t['weight'])/b) for p,t in zip(parts,trained,strict=True)]
                shape = len(r['word']),len(lines[r['locus']]['units'][r['i']])
                g,p,role = r['group'],r['page'],int(r['role']==2)
                by_page[g,p,shape][role].append(z)
                by_group[g,g,shape][role].append(z)
            training[str(held)] = dict(fit=len(train),query=len(query),tuning=trained)
            checkpoint(dict(view=v,fold=held,train=len(train),novel=len(query),
                            weights=[r['weight'] for r in trained]))
        seed = 1870000+100*vi
        main = summarize(by_page,seed,audit,True)
        comparison = summarize(by_group,seed+10,audit,False)
        views[v] = dict(primary=main,sensitivity=comparison,training=training,
                        decision=classify(main),sensitivity_decision=classify(comparison))
    labels = {z['decision'] for z in views.values()}
    state = 'UNASSESSABLE' if 'UNASSESSABLE' in labels else next(iter(labels)) if len(labels)==1 else 'OPEN'
    return dict(outcome='ROLE_SPECIFIC_MIX_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        t = {'a':[[[1],[3],[5]],[[7]]],'b':[[[2]],[[6],[10]]],'discard':[[[999]],[]]}
        assert role_balance(t,0,audit)==(5,2)
        rows = {}
        for g in range(15):
            for j in range(2):
                rows[str(g),str(j),(3,2)] = [[[.2,.3,.4]]*3,[[.3,.4,.7]]*2]
            rows[str(g),'2',(3,4)] = [[[50,50,50]],[]]
            rows[str(g),'2',(3,5)] = [[],[[50,50,50]]]
        z = summarize(rows,1870000,audit,True)
        assert z['groups']==15 and z['units']==30 and z['match_weight']==60
        assert classify(z)=='FINAL' and z['unmatched']==dict(body=15,final=15)
        rows.pop(('0','0',(3,2)))
        assert classify(summarize(rows,1870000,audit,True))=='UNASSESSABLE'


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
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
        assert len(encode(result)) <= 16*1024**2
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
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert p['primary']['support'] and p['sensitivity']['support']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact paired-width and role balance controls','group-versus-page matching and support','nested fold and split controls','both full-size invented phases']))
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
