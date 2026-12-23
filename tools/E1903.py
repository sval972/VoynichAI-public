"""Decompose the complete editorial edge cue into q/y categories and other identities."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from math import exp2, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1900 as partition, E1876 as known

line = partition.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1903'
REG = 'data/metadata/E1903_registration.json'
PROTOCOL = 'experiments/E1903_MARKER_EDGE_SEGMENTATION_PROTOCOL.md'
CODE = 'tools/E1903.py'









LAWS=('WIDTH','MARK','DETAIL','FULL')
SCORE_MARGIN=.025
EXACT_MARGIN=.01
MARKERS={'q','y'}
fixture=partition.fixture


def marginal_probabilities(counts,n,audit):
    total=counts.total()+.5*n*n
    if audit:
        q={(a,b):(counts[a,b]+.5)/total for a in range(n) for b in range(n)}
        return ([fsum(q[a,b] for b in range(n)) for a in range(n)],
                [fsum(q[a,b] for a in range(n)) for b in range(n)])
    left,right=Counter(),Counter()
    for (a,b),count in counts.items():
        left[a]+=count
        right[b]+=count
    return [(left[a]+.5*n)/total for a in range(n)],[(right[b]+.5*n)/total for b in range(n)]


def factorize(counts,n,markers,audit):
    inner,gap=(marginal_probabilities(c,n,audit) for c in counts)
    factors=[]
    for pin,pout in zip(inner,gap,strict=True):
        ordinary=[i for i in range(n) if i not in markers]
        other_odds=log2(fsum(pout[i] for i in ordinary)/fsum(pin[i] for i in ordinary))
        mark=[log2(pout[i]/pin[i]) if i in markers else other_odds for i in range(n)]
        detail=[log2(pout[i]/pin[i])-mark[i] if i not in markers else 0. for i in range(n)]
        factors.append((mark,detail))
    (left,right)=factors
    original=known.cell_ratios(counts,n,audit)
    maps=[{}, {}, {}]
    for a in range(n):
        for b in range(n):
            mark=left[0][a]+right[0][b]
            detail=left[1][a]+right[1][b]
            full=original[a,b][1]/partition.LN2
            assert abs(mark+detail-full)<1e-12
            for target,value in zip(maps,(mark,detail,full),strict=True):
                target[a,b]=value
    return maps


def fit_laws(fit,rows,audit):
    widths=[Counter() for _ in range(3)]
    alphabet=set()
    for r in fit:
        words=r['tokens']
        for i,w in enumerate(words):
            role=0 if i==0 else 2 if i==len(words)-1 else 1
            widths[role][len(w)]+=1
            alphabet.update(w)
    alphabet={s:i for i,s in enumerate(sorted(alphabet))}
    unknown=len(alphabet)
    def convert(text):
        return tuple(alphabet.get(c,unknown) for c in text)
    counts=known.joins.paired_counts(rows,convert)
    markers={i for c,i in alphabet.items() if c in MARKERS}
    maps=factorize(counts,unknown+1,markers,audit)
    n=sum(c.total() for c in widths)
    log_continue=log2((n-len(fit))/n)
    return widths,convert,maps,log_continue,counts[0].total()


def score(words,model,audit,budget):
    widths,convert,cut_odds,log_continue,_=model
    text=convert(''.join(words))
    n=len(text)
    cuts=tuple(accumulate(map(len,words[:-1])))
    nodes,topology,source,sink=partition.graph(n)
    paths=[{} for _ in LAWS]
    totals=[log2(c.total()+1) for c in widths]
    for node,targets in topology.items():
        budget()
        weights=[[] for _ in LAWS]
        i=node[0]
        for dest,role in targets:
            j=dest[0]
            d=j-i
            width=(log2(widths[role][d]+exp2(-d)) if widths[role][d] else -d)-totals[role]
            if j<n:
                width+=log_continue
                key=text[j-1],text[j]
                values=width,*(width+z[key] for z in cut_odds)
            else:
                values=(width,)*len(LAWS)
            for output,p in zip(weights,values,strict=True):
                output.append((dest,p))
        for graph,z in zip(paths,weights,strict=True):
            graph[node]=z
    output=[]
    actual=set(cuts)
    for graph in paths:
        log_score,guess,posterior=partition.solve(nodes,graph,source,sink,cuts,audit)
        recovered=set(guess)
        output.append(dict(score=log_score/len(words),exact=recovered==actual,
            correct_cuts=len(recovered&actual),guess_cuts=len(guess),true_cuts=len(cuts),
            brier=fsum((p-(i in actual))**2 for i,p in enumerate(posterior,1))/len(posterior),
            partition=guess))
    return output


def summarize(groups,seed,audit):
    ledger={}
    for g,rows in groups.items():
        n=len(rows)
        ledger[g]=dict(lines=n,models={law:dict(
            **{k:fsum(row[i][k] for row in rows)/n for k in ('score','exact','brier')},
            counts={k:sum(row[i][k] for row in rows) for k in ('correct_cuts','guess_cuts','true_cuts')})
            for i,law in enumerate(LAWS)})
    support=len(groups)>=25 and sum(map(len,groups.values()))>=200
    contrasts={}
    if len(groups)>=2:
        for i,(a,b) in enumerate((('FULL','MARK'),('DETAIL','WIDTH'),('MARK','WIDTH'),('FULL','WIDTH'),('FULL','DETAIL'))):
            contrasts[a+'_minus_'+b]={}
            for j,metric in enumerate(('score','exact')):
                d={g:z['models'][a][metric]-z['models'][b][metric] for g,z in ledger.items()}
                e=effects.effect(d,seed+2*i+j,audit)[0]
                margin=SCORE_MARGIN if metric=='score' else EXACT_MARGIN
                e['passes']=support and min(e['mean'],*e['deletion'])>margin and e['range'][0]>0
                contrasts[a+'_minus_'+b][metric]=e
    models={}
    for law in LAWS:
        vals=[v['models'][law] for v in ledger.values()]
        if vals:
            models[law]={k:fsum(z[k] for z in vals)/len(vals) for k in ('score','exact','brier')}
            models[law]['counts']={k:sum(z['counts'][k] for z in vals) for k in vals[0]['counts']}
    return dict(groups=len(groups),lines=sum(len(z) for z in groups.values()),support=support,
                ledger=ledger,contrasts=contrasts,models=models)



def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,(view,source) in enumerate(entries.items()):
        rows=spelling.project(source,audit,budget)
        groups=defaultdict(list)
        marker_free=defaultdict(list)
        training={}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fit=[r for r in source.values() if r['fold']!=held]
            cohort=[(l,r) for l,r in source.items() if r['fold']==held]
            assert not ({r['group'] for r in fit}&{r['group'] for _,r in cohort})
            law=fit_laws(fit,[r for r in rows if r['fold']!=held],audit)
            digest=sha256()
            for l,r in cohort:
                tokens=r['tokens']
                result=score(tokens,law,audit,budget)
                digest.update(encode([l,list(map(len,tokens)),[z.pop('partition') for z in result]]))
                groups[r['group']].append(result)
                if not MARKERS.intersection(''.join(tokens)):
                    marker_free[r['group']].append(result)
            training[str(held)]=dict(query=len(cohort),opportunities=law[-1],partition_hash=digest.hexdigest())
            checkpoint(dict(view=view,fold=held,**training[str(held)]))
        z=summarize(groups,1903000+100*vi,audit)
        z['support'] &= all(f['opportunities']>=500 for f in training.values())
        geometry=[(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in source.items()]
        views[view]=z|dict(training=training,line_geometry_sha=sha256(encode(geometry)).hexdigest(),
            marker_free=summarize(marker_free,1903050+100*vi,audit))
    support=all(v['support'] for v in views.values())
    def clears(key,metric):
        return support and all(v['contrasts'][key][metric]['passes'] for v in views.values())
    extra=clears('FULL_minus_MARK','score')
    exact=clears('FULL_minus_MARK','exact')
    detail=clears('DETAIL_minus_WIDTH','score')
    a=clears('MARK_minus_WIDTH','score')
    def bounded(key,metric,amount):
        z=views[key]['contrasts']['FULL_minus_MARK'][metric]
        return max(abs(x) for x in [z['mean'],*z['deletion'],*z['range']])<=amount
    marker_sufficient=a and all(bounded(k,'score',SCORE_MARGIN) and bounded(k,'exact',.03) for k in views)
    status=('UNASSESSABLE' if not support else 'DETAIL_ADDS' if extra and exact and detail
            else 'MARKER_SUFFICIENT' if marker_sufficient
            else 'DETAIL_SCORE_ONLY' if extra and detail else 'OPEN')
    return dict(outcome='MARKER_EDGE_SEGMENTATION_'+status,
                decision=dict(status=status,detail_scores=detail,extra_score=extra,extra_exact=exact,
                              markers_sufficient=marker_sufficient),
                views=views,source_policy_counts=policy)


def qualify():
    partition.qualify()
    inner=Counter({(0,0):1,(1,1):4,(2,2):5,(3,3):8})
    gap=Counter({(0,0):7,(1,1):4,(2,2):5,(3,3):1})
    a=factorize((inner,gap),4,{0,1},False)
    b=factorize((inner,gap),4,{0,1},True)
    assert all(abs(x[k]-y[k])<1e-12 for x,y in zip(a,b,strict=True) for k in x)
    assert a[1][0,1]==0. and a[0][2,2]==a[0][2,3]==a[0][3,3]
    assert a[1][2,2]!=a[1][3,3]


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
            assert p['lines']>=(600 if name.startswith('ZL') else 1400)
            assert p['support'] and p['contrasts']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['partition oracle','exact marker-identity factorization','both full-size invented phases']))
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
