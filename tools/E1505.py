"""Conditional assignment comparison of frozen whole-word transition models."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from math import exp,fsum,log
from pathlib import Path
from random import Random
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1505_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1505','data/metadata/E1505_registration.json'
PROTOCOL='experiments/E1505_CONDITIONAL_ORDER_PROTOCOL.md'
LAWS=('UNIFORM','DIRECTED','REVERSIBLE')
METRICS=('directed_reversible','directed_uniform','reversible_uniform')
CATEGORIES=('conditional','full','conditioned_H')


def model_path(phase):return f'results/E1500/{phase}.json.gz'
def sources():return {ph:paths|base.load(f'results/E1500/{ph}_complete.json')['outputs'] for ph,paths in prior.prior.sources().items()}


def project_owned(container):
    return {v:dict(fits={f:{k:fit[k] for k in ('components','prior_exact','fitting_groups','count_digest','class_digests')} for f,fit in d['fits'].items()},
        rows={r['source_index']:{k:r[k] for k in ('locus','page','group','fold','word_digest')}|
            dict(score_sums=[fsum(xs[j] for xs in r['scores']) for j in range(3)]) for r in d['rows']}) for v,d in container['views'].items()}


def prepare(frame,annotations,saved,split,folds,audit):
    check=base.validate_frame(frame,split,folds,base.ALPHABET);support,prepared=prior.prior.prepare(frame,annotations,audit)
    words=sorted({w for r in frame for w in r['line'].split(' ')[1:]});index={w:i for i,w in enumerate(words)}
    flags=[int(w[0]=='q')+2*int(w[-1]=='y') for w in words] if audit else [int(w.startswith('q'))+2*int(w.endswith('y')) for w in words]
    rows=[]
    assert set(saved['rows'])=={r['source_index'] for r in frame}
    for r in sorted(frame,key=lambda r:r['source_index']):
        tail=r['line'].split(' ')[1:];record=({k:r[k] for k in ('source_index','locus','page','group','fold')}|
            dict(states=[index[w] for w in tail],lengths=list(map(len,tail)),tail_digest=sha256(encode(tail)).hexdigest()))
        old=saved['rows'][r['source_index']]
        assert all(old[k]==r[k] for k in ('locus','page','group','fold')) and old['word_digest']==record['tail_digest']
        rows.append(record)
    for f,data in prepared.items():
        fit=saved['fits'][str(f)]
        assert fit['prior_exact']==str(data['probability']) and fit['fitting_groups']==data['groups']
        assert fit['count_digest']==sha256(encode(data['counts'])).hexdigest()
        assert fit['class_digests']=={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()}
    return dict(rows=rows,words=words,flags=flags,prepared=prepared,support=support,saved=saved,
        features=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=s) for w,s in zip(words,flags,strict=True)])


def statistics(ids,flags,audit):return [*core.uniform.parts(ids,flags,audit),len(ids)-1,1]


def aggregate_summary(records,audit,seed):
    sampler=base.reference_bootstrap if audit else base.bootstrap
    return {metric:sampler([dict(group=g,glyphs=sum(r['words'] for r in xs),gain_bits=fsum(r['values'][j] for r in xs)) for g,xs in sorted(records.items())],seed)['summary'] for j,metric in enumerate(METRICS)}


def view(d,audit,seed,budget,checkpoint):
    rows,flags,words=d['rows'],d['flags'],d['words'];models={};fit_log={}
    for fold,data in d['prepared'].items():
        budget();frozen=d['saved']['fits'][str(fold)];components=[]
        for z in ('A','B'):
            b=prior.prior.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),audit)
            certificate=frozen['components'][z];F=certificate['table']['F'];py=certificate['mass']['ending'];pq=certificate['mass']['initial']
            assert len(F)==len(py)==len(pq)==2 and all(len(r)==2 for r in F)
            assert max(abs(fsum(F[y][q]*pq[q] for q in (0,1))-1) for y in (0,1))<1e-10
            assert max(abs(fsum(py[y]*F[y][q] for y in (0,1))-1) for q in (0,1))<1e-10
            components.append(dict(base=b,matrices=core.matrices(F)))
        p=float(data['probability']);models[fold]=dict(components=components,log_priors=[log(p),log(1-p)])
        fit_log[str(fold)]={k:frozen[k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')}
        fit_log[str(fold)]['F']={z:frozen['components'][z]['table']['F'] for z in ('A','B')}
    score_groups={c:defaultdict(list) for c in CATEGORIES};observed=defaultdict(lambda:[0]*5)
    cohorts={law:[defaultdict(lambda:[0]*5) for _ in range(39)] for law in LAWS};hashes={law:[sha256() for _ in range(39)] for law in LAWS}
    exact={law:defaultdict(list) for law in LAWS};output=[];maximum_old_error=partition_error=moment_error=row_error=0.
    for ordinal,row in enumerate(rows):
        budget();graph=core.Graph(row,flags,audit,budget=budget)
        assert graph.hash==row['graph']['hash'] and graph.states==row['graph']['states'] and str(graph.unique_assignments)==row['graph']['unique_assignments']
        model=models[row['fold']];params=model['components'];tail=[words[i] for i in row['states']]
        logW=[p+fsum(c['base'].word_log(w) for w in tail) for p,c in zip(model['log_priors'],params,strict=True)]
        partitions={law:[core.Partition(graph,c['matrices'][law],audit,budget) for c in params] for law in ('DIRECTED','REVERSIBLE')}
        values={law:core.mixture(row,logW,ps) for law,ps in partitions.items()}
        scored={}
        for category in CATEGORIES:
            a,b=values['DIRECTED'][category],values['REVERSIBLE'][category]
            xs=[(a-b)/prior.prior.LN2,a/prior.prior.LN2,b/prior.prior.LN2];scored[category]=xs
            score_groups[category][row['group']].append(dict(words=len(tail),values=xs))
        old=d['saved']['rows'][row['source_index']]['score_sums'];error=max(abs(a-b) for a,b in zip(scored['full'],old,strict=True))
        maximum_old_error=max(maximum_old_error,error);assert error<=1e-10
        assert max(abs(a-b-c) for a,b,c in zip(scored['full'],scored['conditional'],scored['conditioned_H'],strict=True))<1e-10
        actual=statistics(row['states'],flags,audit);observed[row['group']]=[a+b for a,b in zip(observed[row['group']],actual,strict=True)]
        expected=dict(UNIFORM=float(core.uniform.expected(row,flags,audit)[2]),**{law:x['expected_current'] for law,x in values.items()})
        for law,x in expected.items():exact[law][row['group']].append(x)
        current_draws={law:[] for law in LAWS};class_counts={law:[0,0] for law in ('DIRECTED','REVERSIBLE')}
        for draw in range(39):
            line_seed=seed+100000*draw+ordinal
            for law in LAWS:
                rng=Random(line_seed)
                if law=='UNIFORM':placed=core.uniform.draw([row],line_seed,audit)[0]
                else:
                    probs=values[law]['class_probabilities'];z=0 if rng.random()<probs[0] else 1;class_counts[law][z]+=1;placed=partitions[law][z].draw(rng)
                assert Counter(placed)==Counter(row['states']) and placed[0]==row['states'][0] and placed[-1]==row['states'][-1]
                assert [d['features'][i]['length'] for i in placed]==row['lengths']
                moment=statistics(placed,flags,audit);cohorts[law][draw][row['group']]=[a+b for a,b in zip(cohorts[law][draw][row['group']],moment,strict=True)]
                hashes[law][draw].update(encode([row['source_index'],placed]));current_draws[law].append(moment[2])
        per_partition={law:[dict(log_mass=p.log_mass,expected_current=p.expected_current,partition_error=p.partition_error,moment_error=p.moment_error,row_error=p.row_error) for p in ps] for law,ps in partitions.items()}
        for ps in partitions.values():
            for p in ps:partition_error=max(partition_error,p.partition_error);moment_error=max(moment_error,p.moment_error);row_error=max(row_error,p.row_error)
        result=row|dict(scores=scored,expected_current=expected,partitions=per_partition,class_probabilities={law:x['class_probabilities'] for law,x in values.items()},
            log_word_class_weights=logW,observed=actual,seed_ordinal=ordinal,maximum_old_full_score_error=error,conditional_generated_class_counts=class_counts)
        output.append(result)
        checkpoint(dict(source_index=row['source_index'],group=row['group'],fold=row['fold'],status='LINE_COMPLETE',graph=row['graph'],scores=scored,expected_current=expected,
            actual_chord=actual[1],actual_junctions=actual[3],conditional_closed_currents=current_draws,prefix_hash_digest=sha256(encode({law:[h.hexdigest() for h in hs] for law,hs in hashes.items()})).hexdigest()))
        del partitions,graph,ps,p  # Retain only scalar certificates between completed lines.
    actual_rate=core.uniform.current.mean(observed,audit);predictions={}
    for law,draws in cohorts.items():
        assert all(set(gs)==set(observed) and all(gs[g][1]==observed[g][1] and gs[g][3:]==observed[g][3:] for g in gs) for gs in draws)
        rates=[core.uniform.current.mean(gs,audit) for gs in draws];expected_groups={g:fsum(xs) for g,xs in exact[law].items()}
        expectation=fsum(1000*x/observed[g][3] for g,x in sorted(expected_groups.items()))/len(observed)
        low,high=min(rates),max(rates);calibrated=low<=actual_rate<=high and abs(actual_rate-expectation)<=5
        predictions[law]=dict(exact_expected_rate=expectation,exact_expected_groups=expected_groups,rates=rates,mean=fsum(rates)/39,low=low,high=high,conditional_current_calibrated=calibrated,
            groups=[dict(gs) for gs in draws],hashes=[h.hexdigest() for h in hashes[law]])
    return dict(rows=output,features=d['features'],support=d['support'],fits=fit_log,summaries={c:aggregate_summary(gs,audit,seed) for c,gs in score_groups.items()},
        observed=dict(rate=actual_rate,groups=dict(observed)),predictions=predictions,maximum_old_full_score_error=maximum_old_error,
        maximum_partition_relative_error=partition_error,maximum_current_absolute_error=moment_error,maximum_sampling_row_error=row_error)


def decision(views):
    def wins(metric,sign=1):return all(sign*d['summaries']['conditional'][metric]['mean']>.01 and sign*d['summaries']['conditional'][metric]['low' if sign==1 else 'high']>0 for d in views.values())
    winner='DIRECTED' if wins('directed_reversible') and wins('directed_uniform') else 'REVERSIBLE' if wins('directed_reversible',-1) and wins('reversible_uniform') else 'UNIFORM' if wins('directed_uniform',-1) and wins('reversible_uniform',-1) else None
    return dict(winner=winner,outcome=winner+('_CONDITIONAL_ORDER_SUPPORTED' if all(d['predictions'][winner]['conditional_current_calibrated'] for d in views.values()) else '_CONDITIONAL_ORDER_PREDICTIVE_ONLY') if winner else 'UNRESOLVED',claim_scope='GIVEN_VOCABULARY_ENDPOINTS_AND_LENGTHS_ORDERING_ONLY')


def evaluate(read,audit,budget,checkpoint):
    phase='auditor' if audit else 'producer';meta=read(prior.prior.META);owned=project_owned(read(model_path(phase)))
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        ready[v]=prepare(frame,prior.prior.labels(meta,v,split,folds),owned[v],split,folds,audit)
    assert sum(len(d['rows']) for d in ready.values())==2257 and sum(sum(len(r['states']) for r in d['rows']) for d in ready.values())==17676
    assert all(d['support']['passes'] for d in ready.values())
    total=0;ledger=[]
    for v,d in ready.items():
        for row in d['rows']:
            budget()
            try:g=core.Graph(row,d['flags'],audit,budget=budget)
            except core.StateCap as error:
                return dict(outcome='UNASSESSABLE_PARTITION_LIMIT',limit=dict(kind='LINE',view=v,source_index=row['source_index'],cap=400000,error=str(error)),ledger=ledger,
                    views={v:dict(rows=d['rows'],features=d['features'],support=d['support']) for v,d in ready.items()})
            row['graph']=dict(states=g.states,hash=g.hash,unique_assignments=str(g.unique_assignments));total+=g.states
            ledger.append(dict(view=v,source_index=row['source_index'],**row['graph']));del g
            if total>2000000:return dict(outcome='UNASSESSABLE_PARTITION_LIMIT',limit=dict(kind='TOTAL',cap=2000000,summed_states=total),ledger=ledger,
                views={v:dict(rows=d['rows'],features=d['features'],support=d['support']) for v,d in ready.items()})
        checkpoint(dict(view=v,status='STRUCTURAL_GATE_VIEW_COMPLETE',summed_states=total,rows=len(d['rows'])))
    checkpoint(dict(status='ALL_STRUCTURAL_GATES_PASS',summed_states=total))
    views={v:view(d,audit,1505000+10000*i,budget,lambda row:checkpoint(dict(view=v,**row))) for i,(v,d) in enumerate(ready.items())}
    return dict(views=views,graph_ledger=ledger,summed_states=total,**decision(views))


def selfcheck(audit):
    checks=core.selfcheck(audit)
    fake=dict(views={'OWNED':dict(fits={},rows=[dict(source_index=1,locus='f8r.1',page='f8r',group='owned',fold=0,word_digest='owned',scores=[[1.,2.,3.],[2.,3.,4.]])])})
    assert project_owned(fake)['OWNED']['rows'][1]['score_sums']==[3.,5.,7.]
    frame=[dict(source_index=0,locus='f8r.1',page='f8r',group='owned',fold=0,line='o aa ay qy ad',K=5,glyphs=9)]
    split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0}
    base.validate_frame(frame,split,folds,base.ALPHABET)
    try:base.validate_frame([dict(frame[0],analysis_role='val')],split,folds,base.ALPHABET)
    except AssertionError:pass
    else:raise AssertionError('protected role refused')
    old=prior.prior.prepare(frame,{'owned':'A'},audit)[1][0];new=prior.prior.prepare(frame,{'owned':'B'},audit)[1][0]
    assert old['classes']==new['classes'] and old['probability']==new['probability']
    return checks|dict(owned_container_score_projection=True,protected_role_refused=True,query_fold_label_isolation=True)


def owned_end_to_end(audit):
    frame=[dict(source_index=i,locus=f'f{i+8}r.1',page=f'f{i+8}r',group=f'owned{i}',fold=i,
        line='o aa ay qy ad' if i==0 else 'o ad qy ay aa',K=5,glyphs=9) for i in range(2)]
    split={r['group']:dict(split='train',pages=[r['page']]) for r in frame};folds={r['group']:r['fold'] for r in frame};annotations={'owned0':'A','owned1':'B'}
    _,prepared=prior.prior.prepare(frame,annotations,audit);saved=dict(fits={},rows={})
    for fold,data in prepared.items():
        saved['fits'][str(fold)]=dict(prior_exact=str(data['probability']),fitting_groups=data['groups'],
            count_digest=sha256(encode(data['counts'])).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()},
            components={z:dict(mass=dict(ending=[.5,.5],initial=[.5,.5]),table=dict(F=[[1.,1.],[1.,1.]])) for z in ('A','B')})
    for r in frame:saved['rows'][r['source_index']]={k:r[k] for k in ('locus','page','group','fold')}|dict(word_digest=sha256(encode(r['line'].split()[1:])).hexdigest(),score_sums=[0.,0.,0.])
    d=prepare(frame,annotations,saved,split,folds,audit)
    for r in d['rows']:
        g=core.Graph(r,d['flags'],audit);r['graph']=dict(states=g.states,hash=g.hash,unique_assignments=str(g.unique_assignments))
    result=view(d,audit,1505000,lambda:None,lambda record:None)
    assert all(abs(s['mean'])<1e-12 for category in result['summaries'].values() for s in category.values())
    assert all(abs(p['exact_expected_rate'])<1e-12 for p in result['predictions'].values())
    assert result['predictions']['DIRECTED']['hashes']==result['predictions']['REVERSIBLE']['hashes']
    saved['fits']['0']['count_digest']='poison'
    try:prepare(frame,annotations,saved,split,folds,audit)
    except AssertionError:pass
    else:raise AssertionError('wrong frozen fitting digest was accepted')
    return dict(two_owned_lines=True,independence_full_conditional_H_scores_zero=True,frozen_fit_digest_required=True,
        identical_D_R_cohorts_at_independence=True,all_rows_and_givens_preserved=True,native_or_config_reads=0)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': conditional-order scientific checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1505.py','tools/E1505_math.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<600
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=(64 if path==model_path(phase) else 4)*1024**2)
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
