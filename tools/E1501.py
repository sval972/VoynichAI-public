"""Nonstationary tail starts under directed and reversible word transitions."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import fsum,log
from pathlib import Path
from random import Random
import subprocess
import sys
import time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1498 as metrics
from tools import E1499_math as current
from tools import E1501_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1501','data/metadata/E1501_registration.json'
PROTOCOL='experiments/E1501_NONSTATIONARY_START_PROTOCOL.md'
sources=prior.prior.sources
LAWS=core.LAWS
METRICS=('directed_reversible','directed_stationary','reversible_stationary')


def prepare(frame,annotations,audit):
    support,prepared=prior.prior.prepare(frame,annotations,audit)
    events=[]
    for r in frame:
        z=annotations[r['group']]
        if z not in ('A','B'):continue
        ws=r['line'].split(' ')[1:]
        events.extend((r['fold'],z,r['source_index'],j,int(a.endswith('y')),int(b.startswith('q'))) for j,(a,b) in enumerate(zip(ws,ws[1:]),1))
    all_counts=Counter((z,y,q) for f,z,i,j,y,q in events)
    for fold,data in prepared.items():
        counts=all_counts-Counter((z,y,q) for f,z,i,j,y,q in events if f==fold) if audit else Counter((z,y,q) for f,z,i,j,y,q in events if f!=fold)
        data['junctions']={z:[[counts[z,y,q] for q in (0,1)] for y in (0,1)] for z in ('A','B')}
        data['junction_identities']={z:sorted([[i,j] for f,zz,i,j,y,q in events if zz==z and f!=fold]) for z in ('A','B')}
        for z in ('A','B'):
            support['fitting'][str(fold)][z]['junctions']=sum(map(sum,data['junctions'][z]))
            assert support['fitting'][str(fold)][z]['junctions']==len(data['junction_identities'][z])
        data['initial_counts']={};data['initial_identities']={}
        for z in ('A','B'):
            all_starts=[r for r in frame if annotations[r['group']]==z]
            selected=[r for r in all_starts if r['fold']!=fold]
            def flag(r):
                w=r['line'].split(' ')[1];return int(w.startswith('q')),int(w.endswith('y'))
            cc=Counter(flag(r) for r in all_starts)-Counter(flag(r) for r in all_starts if r['fold']==fold) if audit else Counter(flag(r) for r in selected)
            data['initial_counts'][z]=[[cc[q,y] for y in (0,1)] for q in (0,1)]
            data['initial_identities'][z]=sorted(r['source_index'] for r in selected)
            assert sum(cc.values())==len(selected)
            support['fitting'][str(fold)][z]['starts']=len(selected)
        data['passes'] &= all(sum(map(sum,c))>=200 for c in data['junctions'].values()) and all(len(ids)>=30 for ids in data['initial_identities'].values())
    support['passes'] &= all(d['passes'] for d in prepared.values())
    return support,prepared


def moments(words):
    result=metrics.moments(words);states=[int(w.startswith('q'))+2*int(w.endswith('y')) for w in words]
    return result+list(current.parts(states))


def rates(groups):
    answer=metrics.rates({g:v[:9] for g,v in groups.items()})
    answer.append(fsum(1000*v[11]/sum(v[5:9]) for v in groups.values())/len(groups))
    return answer


def summarize(groups,audit,seed):
    old=prior.prior.summarize(groups,audit,seed)
    return {new:old[key] for new,key in zip(METRICS,prior.prior.METRICS,strict=True)}


def view(support,prepared,audit,seed,budget,checkpoint):
    strata={s:defaultdict(list) for s in ('all','novel')};rows=[];fits={};plans=[]
    observed=defaultdict(lambda:[0]*12);cohorts={law:[defaultdict(lambda:[0]*12) for _ in range(39)] for law in LAWS}
    hashes={law:[sha256() for _ in range(39)] for law in LAWS}
    for fold,data in prepared.items():
        parameters=[];certificates={}
        for z in ('A','B'):
            budget();checkpoint(dict(fold=fold,component=z,status='BEFORE_BINARY_MASS'))
            b=prior.prior.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),audit)
            py,pq,mass_certificate=core.masses(b,audit,budget)
            H,F,table_certificate=core.fit(data['junctions'][z],py,pq,audit)
            initial,initial_certificate=core.initial_parameters(data['initial_counts'][z],mass_certificate)
            parameters.append(dict(base=b,py=py,pq=pq,H=H,F=F,**initial))
            certificates[z]=dict(mass=mass_certificate,table=table_certificate,initial=initial_certificate,
                junction_identities=data['junction_identities'][z],initial_identities=data['initial_identities'][z])
            checkpoint(dict(fold=fold,component=z,status='BINARY_FIT_COMPLETE',certificate=certificates[z]))
        p=float(data['probability']);log_priors=[log(p),log(1-p)]
        fits[str(fold)]=dict(components=certificates,prior_exact=str(data['probability']),fitting_groups=data['groups'],
            count_digest=sha256(encode(data['counts'])).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()})
        for row,words in data['targets']:
            budget();prefixes={law:core.prefixes(words,parameters,log_priors,law,audit) for law in LAWS}
            novelty=[w not in data['counts'] for w in words];gains=[]
            for j in range(len(words)):
                increments={law:xs[j+1]-xs[j] for law,xs in prefixes.items()}
                values=[(increments['START_DIR']-increments['START_REV'])/prior.prior.LN2,
                    (increments['START_DIR']-increments['STATIONARY'])/prior.prior.LN2,(increments['START_REV']-increments['STATIONARY'])/prior.prior.LN2]
                assert abs(values[0]+values[2]-values[1])<1e-10
                gains.append(values);strata['all'][row['group']].append(values)
                if novelty[j]:strata['novel'][row['group']].append(values)
            assert abs(gains[0][0])<1e-10
            actual=moments(words);observed[row['group']]=[a+b for a,b in zip(observed[row['group']],actual,strict=True)]
            rows.append({k:row[k] for k in ('source_index','locus','page','group','fold')}|
                dict(novel=novelty,scores=gains,word_digest=sha256(encode(words)).hexdigest(),observed=actual))
        for draw in range(39):
            rng=Random(seed+1000+100*fold+draw);plan=[]
            for row,words in data['targets']:
                budget();z=0 if rng.random()<p else 1;seeds=[rng.getrandbits(64) for _ in words]
                plan.append([row['source_index'],z,seeds])
                for law in LAWS:
                    output=core.draw_tail(seeds,parameters[z],law,audit);assert len(output)==len(words)
                    cohorts[law][draw][row['group']]=[a+b for a,b in zip(cohorts[law][draw][row['group']],moments(output),strict=True)]
                    hashes[law][draw].update(encode([row['source_index'],output]))
            plans.append(dict(fold=fold,draw=draw,seed=seed+1000+100*fold+draw,lines=plan))
            checkpoint(dict(fold=fold,draw=draw,status='FOLD_DRAW_COMPLETE',
                seed_plan_hash=sha256(encode(plan)).hexdigest(),cumulative_hashes={law:hashes[law][draw].hexdigest() for law in LAWS},
                cumulative_groups={law:dict(cohorts[law][draw]) for law in LAWS}))
    actual=rates(observed);predictions={}
    for law,draws in cohorts.items():
        for d in draws:
            assert set(d)==set(observed) and all(d[g][2]==observed[g][2] and d[g][4]==observed[g][4] and sum(d[g][5:9])==sum(observed[g][5:9]) for g in d)
        rr=[rates(d) for d in draws];means=[fsum(r[i] for r in rr)/39 for i in range(5)]
        low=[min(r[i] for r in rr) for i in range(5)];high=[max(r[i] for r in rr) for i in range(5)]
        calibrated=all(low[i]<=actual[i]<=high[i] and abs(actual[i]-means[i])<=(2,2,10,5,5)[i] for i in range(5))
        predictions[law]=dict(rates=rr,means=means,low=low,high=high,calibrated=calibrated,groups=[dict(d) for d in draws],hashes=[h.hexdigest() for h in hashes[law]])
    return dict(support=support,rows=sorted(rows,key=lambda r:r['source_index']),fits=fits,seed_plans=plans,
        summaries={s:summarize(gs,audit,seed) for s,gs in strata.items()},observed=dict(rates=actual,groups=dict(observed)),predictions=predictions)


def decision(views):
    def wins(metric,sign=1):return all(sign*d['summaries'][s][metric]['mean']>.01 and sign*d['summaries'][s][metric]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    winner='START_DIR' if wins('directed_reversible') and wins('directed_stationary') else 'START_REV' if wins('directed_reversible',-1) and wins('reversible_stationary') else 'STATIONARY' if wins('directed_stationary',-1) and wins('reversible_stationary',-1) else None
    return dict(winner=winner,outcome=winner+('_SUPPORTED' if all(v['predictions'][winner]['calibrated'] for v in views.values()) else '_PREDICTIVE_ONLY') if winner else 'UNRESOLVED')


def evaluate(read,audit,budget,checkpoint):
    meta=read(prior.prior.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET)
        keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        ready[v]=prepare(frame,prior.prior.labels(meta,v,split,folds),audit)
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:d[0] for v,d in ready.items()})
    views={v:view(*d,audit,1501000+10000*i,budget,lambda row:checkpoint(dict(view=v,**row))) for i,(v,d) in enumerate(ready.items())}
    assert sum(len(d['rows']) for d in views.values())==2257
    assert sum(sum(len(r['novel']) for r in d['rows']) for d in views.values())==17676
    return dict(views=views,**decision(views))


def selfcheck(audit):
    checks=core.selfcheck(audit)
    assert moments(['qy','qy','qy'])==[3,0,3,1,1,0,0,0,2,0,0,0]
    assert rates({'owned':moments(['qy','qy','qy'])})==[1000.,0.,1000.,0.,0.]
    assert rates({'owned':moments(['aa','ay','qy'])})[3:]==[250.,500.]
    annotations={'g0':'A','g1':'A','g2':'B'}
    frame=[dict(source_index=i,locus=f'f{i+8}r.1',page=f'f{i+8}r',group=f'g{i}',fold=i,line='o ay qa ay',K=4,glyphs=7) for i in range(3)]
    split={r['group']:dict(split='train',pages=[r['page']]) for r in frame};folds={r['group']:r['fold'] for r in frame}
    base.validate_frame(frame,split,folds,base.ALPHABET)
    _,a=prepare(frame,annotations,audit);_,b=prepare(frame,dict(annotations,g0='B'),audit)
    assert a[0]['classes']==b[0]['classes'] and a[0]['junctions']==b[0]['junctions'] and a[0]['probability']==b[0]['probability'] and a[0]['initial_counts']==b[0]['initial_counts']
    assert a[0]['junctions']==prepare(frame,annotations,not audit)[1][0]['junctions']
    try:base.validate_frame([dict(frame[0],analysis_role='val')],split,folds,base.ALPHABET)
    except AssertionError:pass
    else:raise AssertionError('protected role not refused')
    return checks|dict(query_label_isolation=True,independent_fit_counts=True,protected_role_refused=True,complete_generation_metrics=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': nonstationary-start scientific checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1501.py','tools/E1501_math.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<600
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=4*1024**2)
                else:
                    raw=(ROOT/path).read_bytes();assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(row):
                progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json')
            assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)}
            maximum=prior.strict_compare(result,base.readgz(path))
        raw=encode(result);assert len(raw)<64*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,
            sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
