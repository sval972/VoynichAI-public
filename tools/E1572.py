"""Frozen complete-order probabilities under both supplied length descriptions."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import exp,fsum,isfinite,log
from pathlib import Path
from random import Random
import copy,json,re,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1571 as reading,E1505 as old,E1566 as lifecycle
from tools.E1519_cost import working_set
base,archive,encode,uniform=reading.base,reading.archive,reading.encode,reading.core
core=old.core
OUT='results/E1572';REG='data/metadata/E1572_registration.json';PROTOCOL='experiments/E1572_JOINT_ORDER_PROBABILITY_PROTOCOL.md'
PARAM='results/E1505/producer.json.gz';PARAM_SHA='6c90e4254171e4a5e674878bf21326eecfec304ca65958431e924328c3a4294d'
SOURCES={ph:paths|{PARAM:PARAM_SHA} for ph,paths in reading.SOURCES.items()}
LAWS=old.LAWS;METRICS=old.METRICS


def prepare(saved,parameters,split,folds,audit,budget,check_shape=True):
    assert saved['outcome']=='JOINT_LENGTH_BODY_ORDER_EXCESS' and saved['STA_ONLY_secondary_never_primary'] and set(parameters['views'])==set(base.VIEWS)
    ready={}
    for v in base.VIEWS:
        view=saved['conditions']['JOINT']['views'][v];cert=saved['source_matching'][v];indexes=reading.project(view,cert,v,split,folds,audit,budget);p=parameters['views'][v]
        assert len(view['features'])==len(p['features'])
        for a,b in zip(view['features'],p['features'],strict=True):assert a['word_digest']==b['word_digest'] and a['flags']==b['flags'] and reading.pair(a['length'])[0]==b['length']
        features=[f|dict(length=reading.pair(f['length'])) for f in view['features']];flags=[f['flags'] for f in features];previous={r['source_index']:r for r in p['rows']};assert len(previous)==len(p['rows'])==len(view['rows']);rows=[];fits={}
        for fold,fit in p['fits'].items():
            assert str(int(fold))==fold and set(fit['fitting_groups'])=={'A','B'} and set(fit['F'])=={'A','B'}
            groups=fit['fitting_groups'];assert all(len(xs)>=5 and len(xs)==len(set(xs)) for xs in groups.values()) and not set(groups['A'])&set(groups['B'])
            assert all(split[g]['split']=='train' and folds[g]!=int(fold) for xs in groups.values() for g in xs)
            prior=F(fit['prior_exact']);assert prior==F(len(groups['A'])+1,len(groups['A'])+len(groups['B'])+2) and 0<prior<1
            assert re.fullmatch('[0-9a-f]{64}',fit['count_digest']) and set(fit['class_digests'])=={'A','B'} and all(re.fullmatch('[0-9a-f]{64}',h) for h in fit['class_digests'].values())
            for T in fit['F'].values():assert len(T)==2 and all(len(r)==2 and all(isinstance(x,(int,float)) and isfinite(x) and x>0 for x in r) for r in T)
            fits[fold]={k:fit[k] for k in ('prior_exact','fitting_groups','count_digest','class_digests','F')}
        for r in view['rows']:
            budget();q=previous[r['source_index']];assert all(q[k]==r[k] for k in ('source_index','locus','page','group','fold','tail_digest','states')) and q['lengths']==[reading.pair(x)[0] for x in r['lengths']]
            assert r['locus'] in indexes and str(r['fold']) in fits;W=q['log_word_class_weights'];assert len(W)==2 and all(isinstance(w,(int,float)) and isfinite(w) for w in W)
            rows.append(r|dict(lengths=[reading.pair(x) for x in r['lengths']],log_word_class_weights=W))
        assert set(previous)=={r['source_index'] for r in rows};support=uniform.support(rows,flags,audit);support.update(lines=len(rows),tail_words=sum(len(r['states']) for r in rows),groups=len({r['group'] for r in rows}));support['passes']=support['opportunities']>=100 and support['opportunity_groups']>=20 and support['mobile_lines']>=30 and support['mobile_groups']>=10
        ready[v]=dict(rows=sorted(rows,key=lambda r:r['source_index']),features=features,flags=flags,fits=fits,support=support)
    if check_shape:assert {v:(len(d['rows']),sum(len(r['states']) for r in d['rows']),d['support']['groups']) for v,d in ready.items()}=={'ZL_EVA':(682,5000,43),'IT_EVA':(1575,12676,45)}
    return ready


def forced_flag_path(graph):return all(len(xs)<=1 for xs in graph.children)


def densities(row,graph,fits,audit,budget):
    matrices=[core.matrices(fits['F'][z]) for z in ('A','B')];parts={law:[core.Partition(graph,T[law],audit,budget) for T in matrices] for law in ('DIRECTED','REVERSIBLE')};values={law:core.mixture(row,row['log_word_class_weights'],ps) for law,ps in parts.items()}
    forced=forced_flag_path(graph)
    if forced:
        # All whole-word choices have identical boundary flags, so every factor
        # is constant on the orbit: the relative density is algebraically one.
        assert all(abs(d['conditional'])<=1e-10 for d in values.values())
        for d in values.values():d['conditional']=0.
    return parts,values,forced


def view(d,audit,seed,budget,checkpoint):
    rows,flags=d['rows'],d['flags'];observed=defaultdict(lambda:[0]*5);scores=defaultdict(list);output=[];cohorts={law:[defaultdict(lambda:[0]*5) for _ in range(39)] for law in LAWS};hashes={law:[sha256() for _ in range(39)] for law in LAWS};expected={law:defaultdict(list) for law in LAWS};errors=[0.,0.,0.]
    for ordinal,row in enumerate(rows):
        budget();graph=core.Graph(row,flags,audit,budget=budget);assert row['graph']==dict(states=graph.states,hash=graph.hash,unique_assignments=str(graph.unique_assignments));parts,values,forced=densities(row,graph,d['fits'][str(row['fold'])],audit,budget)
        a,b=values['DIRECTED']['conditional'],values['REVERSIBLE']['conditional'];bits=[(a-b)/log(2),a/log(2),b/log(2)];scores[row['group']].append(dict(words=len(row['states']),values=bits));actual=old.statistics(row['states'],flags,audit);observed[row['group']]=[a+b for a,b in zip(observed[row['group']],actual,strict=True)]
        means={'UNIFORM':float(uniform.expected(row,flags,audit)[2]),**{law:x['expected_current'] for law,x in values.items()}}
        for law,m in means.items():expected[law][row['group']].append(m)
        per_line={law:[] for law in LAWS};class_counts={law:[0,0] for law in ('DIRECTED','REVERSIBLE')}
        for draw in range(39):
            line_seed=seed+100000*draw+ordinal
            for law in LAWS:
                rng=Random(line_seed)
                if law=='UNIFORM':placed=uniform.draw([row],line_seed,audit)[0]
                else:
                    z=0 if rng.random()<values[law]['class_probabilities'][0] else 1;class_counts[law][z]+=1;placed=parts[law][z].draw(rng)
                assert Counter(placed)==Counter(row['states']) and placed[0]==row['states'][0] and placed[-1]==row['states'][-1] and [d['features'][i]['length'] for i in placed]==row['lengths']
                stats=old.statistics(placed,flags,audit);cohorts[law][draw][row['group']]=[a+b for a,b in zip(cohorts[law][draw][row['group']],stats,strict=True)];hashes[law][draw].update(encode([row['source_index'],placed]));per_line[law].append(stats[2])
        certificates={law:[dict(log_mass=p.log_mass,expected_current=p.expected_current,partition_error=p.partition_error,moment_error=p.moment_error,sampling_row_error=p.row_error) for p in ps] for law,ps in parts.items()}
        for ps in parts.values():
            for p in ps:errors=[max(errors[0],p.partition_error),max(errors[1],p.moment_error),max(errors[2],p.row_error)]
        output.append(row|dict(conditional_scores=bits,expected_current=means,observed=actual,partitions=certificates,class_probabilities={law:x['class_probabilities'] for law,x in values.items()},relative_logdensities={law:x['conditional'] for law,x in values.items()},absolute_assignment_logdensities={'UNIFORM':-log(graph.unique_assignments),**{law:x['conditional']-log(graph.unique_assignments) for law,x in values.items()}},forced_flag_path_exact_zero=forced,generated_class_counts=class_counts))
        checkpoint(dict(source_index=row['source_index'],group=row['group'],status='LINE_COMPLETE',scores=bits,expected_current=means,forced_flag_path_exact_zero=forced,generated_closed_currents=per_line));del graph,parts
    summaries=old.aggregate_summary(scores,audit,seed)
    for j,k in enumerate(METRICS):
        group_values=[fsum(r['values'][j] for r in xs)/sum(r['words'] for r in xs) for xs in scores.values()];summaries[k]['negative_groups']=sum(v< -1e-10 for v in group_values);summaries[k]['zero_groups']=sum(abs(v)<=1e-10 for v in group_values)
    point=uniform.current.mean(observed,audit);predictions={}
    for law,cs in cohorts.items():
        assert all(set(g)==set(observed) and all(g[k][1]==observed[k][1] and g[k][3:]==observed[k][3:] for k in g) for g in cs)
        rates=[uniform.current.mean(g,audit) for g in cs];egs={g:fsum(xs) for g,xs in expected[law].items()};mean=fsum(1000*egs[g]/xs[3] for g,xs in sorted(observed.items()))/len(observed);lo,hi=min(rates),max(rates);predictions[law]=dict(exact_expected_rate=mean,exact_expected_groups=egs,rates=rates,low=lo,high=hi,conditional_current_calibrated=lo<=point<=hi and abs(mean-point)<=5,groups=[dict(g) for g in cs],hashes=[h.hexdigest() for h in hashes[law]])
    return dict(rows=output,features=d['features'],fits=d['fits'],support=d['support'],summaries=summaries,observed=dict(rate=point,groups=dict(observed)),predictions=predictions,maximum_partition_relative_error=errors[0],maximum_current_absolute_error=errors[1],maximum_sampling_row_error=errors[2])


def decision(views):
    def wins(metric,sign=1):return all(sign*d['summaries'][metric]['mean']>.01 and sign*d['summaries'][metric]['low' if sign==1 else 'high']>0 for d in views.values())
    winner='DIRECTED' if wins('directed_reversible') and wins('directed_uniform') else 'REVERSIBLE' if wins('directed_reversible',-1) and wins('reversible_uniform') else 'UNIFORM' if wins('directed_uniform',-1) and wins('reversible_uniform',-1) else None
    return dict(winner=winner,outcome=winner+('_JOINT_ORDER_SUPPORTED' if all(d['predictions'][winner]['conditional_current_calibrated'] for d in views.values()) else '_JOINT_ORDER_PREDICTIVE_ONLY') if winner else 'UNRESOLVED_JOINT_ORDER')


def analyze(ready,audit,budget,checkpoint):
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_JOINT_ORDER_SUPPORT',support={v:d['support'] for v,d in ready.items()})
    total=0;ledger=[]
    for v,d in ready.items():
        for row in d['rows']:
            budget()
            try:g=core.Graph(row,d['flags'],audit,budget=budget)
            except core.StateCap as e:return dict(outcome='UNASSESSABLE_JOINT_PARTITION_LIMIT',limit=str(e),ledger=ledger)
            row['graph']=dict(states=g.states,hash=g.hash,unique_assignments=str(g.unique_assignments));total+=g.states;ledger.append(dict(view=v,source_index=row['source_index'],**row['graph']));del g
            if total>2000000:return dict(outcome='UNASSESSABLE_JOINT_PARTITION_LIMIT',limit='TOTAL_STATES',ledger=ledger,summed_states=total)
        checkpoint(dict(stage='STRUCTURAL_GATE_VIEW_COMPLETE',view=v,summed_states=total))
    checkpoint(dict(stage='ALL_ROWS_STRUCTURAL_GATE_PASS',summed_states=total));views={v:view(d,audit,1572000+10000*i,budget,lambda r:checkpoint(r|dict(view=v))) for i,(v,d) in enumerate(ready.items())}
    return dict(views=views,graph_ledger=ledger,summed_states=total,conditioning='SAME_WORD_BAGS_ENDPOINTS_BOTH_FULL_LENGTH_VECTORS',parameters_unchanged_cross_fitted=True,old_E1505_audit_failure_unchanged=True,**decision(views))


def invented_parameters(saved,split,folds):
    for i in range(10):split['ownedfit'+str(i)]=dict(split='train',pages=['ownedpage'+str(i)]);folds['ownedfit'+str(i)]=1
    groups={'A':['ownedfit'+str(i) for i in range(5)],'B':['ownedfit'+str(i) for i in range(5,10)]};p={'views':{}}
    for v,d in saved['conditions']['JOINT']['views'].items():
        features=[f|dict(length=reading.pair(f['length'])[0]) for f in d['features']];rows=[r|dict(lengths=[reading.pair(x)[0] for x in r['lengths']],log_word_class_weights=[log(.4),log(.6)]) for r in d['rows']];fit=dict(prior_exact='1/2',fitting_groups=groups,count_digest='0'*64,class_digests={'A':'1'*64,'B':'2'*64},F={'A':[[1.7,.6],[.5,1.4]],'B':[[1.2,.85],[.8,1.1]]});p['views'][v]=dict(rows=rows,features=features,fits={'0':fit})
    return p


def qualify(path):
    saved,split,folds=reading.toy();parameters=invented_parameters(saved,split,folds);outputs=[];cases=0
    for audit in (False,True):
        ready=prepare(saved,parameters,split,folds,audit,lambda:None,False);assert analyze(ready,audit,lambda:None,lambda r:None)['outcome']=='UNASSESSABLE_JOINT_ORDER_SUPPORT'
        for d in ready.values():d['support']['passes']=True
        outputs.append(json.loads(encode(analyze(ready,audit,lambda:None,lambda r:None))))
        for kind in ('identity','flags','length','weights','fitrole','queryfold'):
            bad=copy.deepcopy(parameters);bs=copy.deepcopy(split);bf=copy.deepcopy(folds);v=base.VIEWS[0];d=bad['views'][v]
            if kind=='identity':d['rows'][0]['tail_digest']='bad'
            elif kind=='flags':d['features'][0]['flags']^=1
            elif kind=='length':d['features'][0]['length']+=1
            elif kind=='weights':d['rows'][0]['log_word_class_weights']=[float('nan'),0.]
            elif kind=='fitrole':bs['ownedfit0']['split']='validation'
            else:bf['ownedfit0']=0
            try:prepare(saved,bad,bs,bf,audit,lambda:None,False)
            except (AssertionError,KeyError):pass
            else:raise AssertionError('invalid frozen parameter input accepted '+kind)
        flags=[0,1,2,3];row=dict(states=[0,1,2,0,3,1,0],lengths=[(2,1),(2,1),(2,2),(2,1),(2,2),(2,1),(2,1)],log_word_class_weights=[log(.4),log(.6)]);graph=core.Graph(row,flags,audit);assignments=core.tiny_assignments(row);ps,values,forced=densities(row,graph,parameters['views'][v]['fits']['0'],audit,lambda:None)
        for law,parts in ps.items():
            densities_sum=[];expected=0.
            for states in assignments:
                rr=row|dict(states=states);value=core.mixture(rr,row['log_word_class_weights'],parts);prob=exp(value['conditional'])/len(assignments);densities_sum.append(prob);expected+=prob*uniform.parts(states,flags,audit)[2]
                direct=fsum(exp(w)*exp(p.observed_log_factor(states)) for w,p in zip(row['log_word_class_weights'],parts,strict=True))/fsum(exp(w)*p.mass for w,p in zip(row['log_word_class_weights'],parts,strict=True))/len(assignments);assert abs(prob-direct)<1e-12
                assert abs(prob-fsum(q*p.path_probability(states) for q,p in zip(value['class_probabilities'],parts,strict=True)))<1e-12
            assert abs(fsum(densities_sum)-1)<1e-12 and abs(expected-values[law]['expected_current'])<1e-12
            peer=core.Graph(row,flags,not audit);other=[core.Partition(peer,p.T,not audit) for p in parts]
            for seed in range(5):
                for a,b in zip(parts,other,strict=True):assert a.draw(Random(seed))==b.draw(Random(seed)) in assignments
            cases+=1
        forcedrow=dict(states=[0,1,2,3],lengths=[(2,1)]*4,log_word_class_weights=[log(.4),log(.6)]);g=core.Graph(forcedrow,[0]*4,audit);_,vs,yes=densities(forcedrow,g,parameters['views'][v]['fits']['0'],audit,lambda:None);assert yes and g.unique_assignments==2 and all(x['conditional']==0. for x in vs.values())
        counter=dict(states=list(range(7)),lengths=[(2,k) for k in [1,1,2,2,1,2,1]]);ff=[0,2,2,0,0,0,1];assert core.Graph(counter,ff,audit).states==19 and core.Graph(counter|dict(lengths=[2]*7),ff,audit).states==18
    maximum=lifecycle.comparelib.strict_compare(*outputs);out=path+'/finalizer_control';lifecycle.finalize(outputs[0],False,'0'*40,out,[],0.,0);assert lifecycle.finalize(outputs[1],True,'0'*40,out,[],0.,0)['status']=='AUDIT_PASS'
    return dict(status='PASS',source_payload_reads=0,exhaustive_tuple_assignment_density_mixture_moment_cases=cases,proper_WZ_class_normalization=True,duplicate_word_lift_and_independent_sampler=True,forced_flag_path_algebraic_zero=True,restricted_orbit_state_count_can_increase=True,parameter_identity_flags_lengths_finite_weights_guards=True,protected_fit_role_and_query_fold_refused=True,support_before_effects=True,actual_finalizer_paths=True,maximum_owned_delta=maximum)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(code_sha256=base.sha('tools/E1572.py'),source_payload_reads=0))
        try:t=time.monotonic();r=qualify(path)|dict(seconds=time.monotonic()-t);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items()) and base.load(reg['qualification'])['status']=='PASS' and base.load('data/metadata/E1569_closure.json')['audit']=='PASS'
    audit='--audit' in sys.argv;ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1572.py','tools/E1505_math.py','tools/E1571.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    allowed=SOURCES[ph];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed,role='OWNED_TRAIN_ONLY'));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(p):budget();assert p in allowed and p not in consumed;consumed.append(p);journal.write(json.dumps(dict(path=p,sha256=allowed[p],role='OWNED_TRAIN_PARAMETER_WITNESS' if p==PARAM else 'OWNED_AUDITED_TRAIN_JOINT_FRAME'))+'\n');journal.flush();return json.loads(archive.read_once(p,allowed[p],cap=32*1024**2))
            saved=read(next(iter(reading.SOURCES[ph])));parameters=read(PARAM);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready=prepare(saved,parameters,split,folds,audit,budget)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=analyze(ready,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();print(json.dumps(lifecycle.finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True,no_native_retry=True));raise


if __name__=='__main__':main()
