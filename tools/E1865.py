"""Compare last and penultimate width allocation in matched TRAIN lines."""
from collections import Counter, defaultdict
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
from tools import E1859 as fused

base,page,edits,aligned,encode = fused.base,fused.page,fused.edits,fused.aligned,fused.encode
SOURCE = fused.SOURCE
OUT = 'results/E1865'
REG = 'data/metadata/E1865_registration.json'
PROTOCOL = 'experiments/E1865_WIDTH_COMPENSATION_PROTOCOL.md'
CODE = 'tools/E1865.py'
ROLES = ('FINAL','PENULTIMATE')
MAPS = ('EVA','STA1')
fixture = fused.fixture


def sign(a):
    return (a>0)-(a<0)


def assignment(a,b,slot,audit):
    x,y = a[slot],b[slot]
    first,second = sum(a)-x,sum(b)-y
    if audit:
        native = (first+x-second-y)**2
        swapped = (first+y-second-x)**2
        return sign(swapped-native)
    return -sign(x-y)*sign(first-second)


def project(lines,audit,budget):
    strata = defaultdict(list)
    for locus,line in sorted(lines.items()):
        if len(line['tokens'])>=4:
            maps = [tuple(map(len,line[k][1:])) for k in ('tokens','units')]
            assert len(maps[0])==len(maps[1])
            strata[line['group'],line['fold'],line['page'],len(maps[0])].append((locus,maps))
    by_group = defaultdict(lambda:defaultdict(list))
    dispositions = Counter()
    h = sha256()
    for (group,fold,page,n),rows in sorted(strata.items()):
        budget()
        for (a,aa),(b,bb) in combinations(rows,2):
            indicators = tuple(assignment(i,j,slot,audit) for i,j in zip(aa,bb,strict=True) for slot in (-1,-2))
            if 0 in indicators:
                dispositions['TIED'] += 1
                for m,x in zip(('EVA_FINAL','EVA_PENULTIMATE','STA1_FINAL','STA1_PENULTIMATE'),indicators,strict=True):
                    dispositions[m+'_TIE'] += x==0
                continue
            dispositions['KEPT'] += 1
            by_group[group,fold][page].append(tuple((x+1)//2 for x in indicators))
            h.update(encode([group,page,n,a,b,indicators]))
    return by_group,dict(dispositions),h.hexdigest()


def group_rates(pages):
    means = [[fsum(z)/len(z) for z in zip(*v,strict=True)] for v in pages.values()]
    return [fsum(z)/len(z) for z in zip(*means,strict=True)]


def fit(group_data,held,offset):
    rows = [v[offset:offset+2] for (g,fold),v in group_data.items() if fold!=held]
    assert rows
    probs = [(2+fsum(z))/(4+len(z)) for z in zip(*rows,strict=True)]
    return probs,fsum(probs)/2


def log_gain(rate,model,rival):
    return rate*log2(model/rival)+(1-rate)*log2((1-model)/(1-rival))


def summarize(by_group,index,audit,budget):
    means = {k:group_rates(v) for k,v in by_group.items()}
    offs = 2*(index % len(MAPS))
    fold_fit = {f:fit(means,f,offs) for f in sorted({k[1] for k in means})}
    ledger = {}
    for (g,f),z in sorted(means.items()):
        budget()
        assert g not in ledger
        q,shared = fold_fit[f]
        rates = z[offs:offs+2]
        ledger[g] = dict(fold=f,rates=rates,pages=len(by_group[g,f]),
            pairs=sum(map(len,by_group[g,f].values())),
            role_vs_chance=[log_gain(r,p,.5) for r,p in zip(rates,q,strict=True)],
            role_vs_shared=fsum(log_gain(r,p,shared) for r,p in zip(rates,q,strict=True))/2)
    stats = {}
    contrasts = {
        'FINAL_COMPENSATION':lambda r:r['rates'][0]-.5,
        'PENULTIMATE_COMPENSATION':lambda r:r['rates'][1]-.5,
        'FINAL_MINUS_PENULTIMATE':lambda r:r['rates'][0]-r['rates'][1],
        'FINAL_GAIN':lambda r:r['role_vs_chance'][0],
        'PENULTIMATE_GAIN':lambda r:r['role_vs_chance'][1],
        'ROLE_GAIN':lambda r:r['role_vs_shared'],
    }
    for i,(name,measure) in enumerate(contrasts.items()):
        if len(ledger)<2:
            stats[name] = None
        else:
            stats[name] = fused.effects.effect({g:measure(r) for g,r in ledger.items()},1865000+100*index+i,audit)[0]
    support = len(ledger)>=12 and sum(r['pages'] for r in ledger.values())>=15 and sum(r['pairs'] for r in ledger.values())>=120
    return dict(groups=len(ledger),pages=sum(r['pages'] for r in ledger.values()),pairs=sum(r['pairs'] for r in ledger.values()),
                fit=fold_fit,contrasts=stats,support=support,ledger=ledger)


def robust(s,margin,direction=1):
    if direction==1:
        return min(s['mean'],*s['deletion'])>margin and s['range'][0]>0
    return max(s['mean'],*s['deletion'])< -margin and s['range'][1]<0


def decide(views):
    if not all(v['support'] for v in views.values()):
        return dict(status='UNASSESSABLE')
    all_stats = [v['contrasts'] for v in views.values()]
    role_results = {}
    for name in ROLES:
        result = 'OPEN'
        if all(robust(s[name+'_GAIN'],.015) for s in all_stats):
            for direction,want in ((1,'COMPENSATION'),(-1,'REINFORCEMENT')):
                if all(robust(s[name+'_COMPENSATION'],.05,direction) for s in all_stats):
                    result = want
        role_results[name] = result
    specific = role_results['FINAL']=='COMPENSATION' and all(
        robust(s['FINAL_MINUS_PENULTIMATE'],.05) and robust(s['ROLE_GAIN'],.005) for s in all_stats)
    return dict(status='FINAL_SPECIFIC' if specific else 'BOTH_COMPENSATE' if all(v=='COMPENSATION' for v in role_results.values())
                else 'ROLE_RESULT' if any(v!='OPEN' for v in role_results.values()) else 'OPEN',roles=role_results)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(view,lines) in enumerate(data.items()):
        grouped,dispositions,identity = project(lines,audit,budget)
        witness = view.split('_')[0]
        for mi,map_name in enumerate(MAPS):
            v = witness+'_'+map_name
            info = summarize(grouped,2*wi+mi,audit,budget)
            views[v] = info|dict(pair_sha=identity,dispositions=dispositions)
            checkpoint(dict(view=v,groups=info['groups'],pages=info['pages'],pairs=info['pairs'],support=info['support']))
    result = decide(views)
    return dict(outcome='WIDTH_COMPENSATION_'+result['status'],decision=result,views=views,source_policy_counts=policy)


def qualify():
    for a,b in product(product(range(1,5),repeat=3),repeat=2):
        for slot in (-1,-2):
            assert assignment(a,b,slot,False)==assignment(a,b,slot,True)
            assert assignment(a,b,slot,False)==assignment(b,a,slot,True)
    def line(vals,alt):
        return dict(group='f1',fold=1,page='f1r',
                    tokens=tuple('a'*n for n in (1,*vals)),units=tuple(tuple('x'*n) for n in (1,*alt)))
    lines = {
        'a':line((9,2,2),(9,2,2)),
        'b':line((1,4,4),(1,4,4)),
        'c':line((3,5,5),(1,4,4)),
    }
    for audit in (False,True):
        groups,counts,_ = project(lines,audit,lambda:None)
        assert groups['f1',1]['f1r'][0]==(1,1,1,1)
        assert counts['KEPT']==2 and counts['TIED']==1
        mock = {(str(j),j%5):[1,1,1,1] for j in range(20)}
        p,s = fit(mock,0,0)
        assert p==[.9,.9] and s==.9
        assert log_gain(1,.9,.5)>0 and log_gain(.5,.9,.5)<0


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
        assert len(r['views'])==4 and all(p['support'] and p['dispositions']['TIED'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact rank versus squared-difference swap','matched paired-map masks and fold isolation','role-specific and shared scores','both full invented phases']))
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
