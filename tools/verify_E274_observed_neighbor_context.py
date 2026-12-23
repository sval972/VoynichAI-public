"""Independent adjacency scan, uncertain-neighbor marginal and target posteriors."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import log2,isclose
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E269_control_spec import encode
from tools.verify_E269_open_historical_inverse import source_oracle,dfs_preimages,assemble
from tools.verify_E271_opportunity_channel_v2 import oracle
from tools.verify_E270_historical_surface_density import comparison
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks

def check_nested(a,b):
    if isinstance(a,float) and isinstance(b,float):assert isclose(a,b,rel_tol=1e-12,abs_tol=1e-10),(a,b);return
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:check_nested(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):check_nested(x,y)
    else:assert a==b,(a,b)

def describe(left,right):
    c=comparison(left,right)
    return dict(left_probability=c['canonical_probability'],right_probability=c['RAW_probability'],left_nll_bits=c['canonical_nll_bits'],right_nll_bits=c['RAW_nll_bits'],left_gain_bits=c['canonical_gain_bits'],comparison_status=c['comparison_status'].replace('CANONICAL_ZERO','LEFT_ZERO').replace('RAW_ZERO','RIGHT_ZERO'))

def source_model(wc,pairs):
    prior,prefix,alphabet,sm=source_oracle(wc);den=F(sum(wc.values()))+F(len(wc),2);globallex={w:(n+F(1,2))/den for w,n in wc.items()};rows=defaultdict(Counter)
    for (a,b),n in pairs.items():rows[a][b]+=n
    counts=dict(concentration=1,lexical_mixture=[9,10],pair_rows=[dict(previous_word=a,total=sum(row.values()),following=[dict(word=b,count=n) for b,n in sorted(row.items())]) for a,row in sorted(rows.items())])
    def weights(post):
        assert sum(post.values(),F())==1;s=F();t=defaultdict(F);used=[]
        for a,alpha in sorted(post.items()):
            if not alpha:continue
            n=sum(rows.get(a,{}).values());s+=alpha/(n+1)
            if n:
                used.append(dict(previous_word=a,posterior=alpha,following_training_occurrences=n))
                for b,v in rows[a].items():t[b]+=alpha*v/(n+1)
        assert s+sum(t.values(),F())==1;return dict(backoff_coefficient=s,observed_counts_component=dict(sorted(t.items())),previous_contexts_used=used)
    def predictive(word,post):
        # Independent direct expectation over known context rows, with the
        # unknown-context mass contributing the unchanged global lexical prior.
        total=F();known=F()
        for a,alpha in post.items():
            if a in rows:
                n=sum(rows[a].values());total+=alpha*(rows[a].get(word,0)+globallex.get(word,F()))/(n+1);known+=alpha
        total+=(1-known)*globallex.get(word,F());return F(9,10)*total+prior(word,'OPEN_M2')/10
    return prior,prefix,alphabet,sm,counts,weights,predictive

def metrics(rows,pair,side):
    page_order=[];page_values={}
    for r in rows:
        page=r['original_reference']['page_event_path']
        if page not in page_values:page_order.append(page);page_values[page]=[]
        page_values[page].append(r['comparisons'][pair][side+'_nll_bits'])
    return dict(records=len(rows),pages=len(page_values),bits_per_surface=sum(x for p in page_order for x in page_values[p])/len(rows) if rows else None,equal_page_bits_per_surface=sum(sum(page_values[p])/len(page_values[p]) for p in page_order)/len(page_values) if rows else None,page_metrics={p:dict(records=len(v),total_bits=sum(v),bits_per_surface=sum(v)/len(v)) for p,v in sorted(page_values.items())})

def summarize(rows,previous):
    groups={}
    for scope in ('ALL','CHANGED','UNCHANGED'):
        selected=[r for r in rows if scope=='ALL' or (scope=='CHANGED' and r['changed']) or (scope=='UNCHANGED' and not r['changed'])];a=[r['analysis'] for r in selected];groups[scope]=dict(records=len(a),exact=sum(x['truth']['exact_mode'] for x in a),supported=sum(x['supported'] for x in a),wrong_ge99pct=sum(not x['truth']['exact_mode'] and x['max_word_posterior'] is not None and F(*x['max_word_posterior'])>=F(99,100) for x in a),full_context_CAN_loss_infinite=any(not x['supported'] for x in a))
    comp={}
    for pair in ('CONTEXT_CAN_vs_GLOBAL_CAN','CONTEXT_CAN_vs_CONTEXT_RAW','CONTEXT_RAW_vs_GLOBAL_RAW'):
        finite=[r for r in rows if r['comparisons'][pair]['comparison_status']=='FINITE'];comp[pair]=dict(finite_records=len(finite),left=metrics(finite,pair,'left'),right=metrics(finite,pair,'right'),full_left_loss_infinite=any(not F(*r['comparisons'][pair]['left_probability']) for r in rows),full_right_loss_infinite=any(not F(*r['comparisons'][pair]['right_probability']) for r in rows))
    def better(pair):return comp[pair]['finite_records']==499 and all(comp[pair]['left'][m]<comp[pair]['right'][m] for m in ('bits_per_surface','equal_page_bits_per_surface'))
    pred=dict(context_exact_beats492_overall_and174_changed=len(rows)==500 and groups['ALL']['exact']>492 and groups['CHANGED']['exact']>174,context_CAN_beats_global_CAN_token_and_page_fixed499=better('CONTEXT_CAN_vs_GLOBAL_CAN'),context_CAN_beats_context_RAW_token_and_page_fixed499=better('CONTEXT_CAN_vs_CONTEXT_RAW'))
    return dict(case_records=len(rows),groups=groups,comparisons=comp,context_status_counts=dict(sorted(Counter(r['context_status'] for r in rows).items())),previous_unique_observations=len(previous),previous_status_counts=dict(sorted(Counter(r['status'] for r in previous).items())),predictions=pred,joint_descriptive_pass=all(pred.values()),observed_raw_neighbor_uncertainty_integrated=True,no_true_neighbor_or_target_input=True,same_developmental_historical_cases=True,no_native_or_calibrated_confidence_claim=True)

if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E274/v1');reg=load('data/metadata/E274_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_observed_neighbor_source','tests.test_E272_all_word_scope','tests.test_opportunity_abbreviation_channel','tests.test_open_vocabulary_channel_decoder','tests.test_surface_density_comparison'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 113 tests' in q.stderr,(q.stdout,q.stderr)
    prior,prefix,_,_,_,weights,predictive=source_model({'a':3,'b':1},{('a','a'):2,('a','b'):1,('b','a'):1});post={'a':F(1,3),'b':F(2,3)};w=weights(post);assert w['backoff_coefficient']==F(5,12) and w['observed_counts_component']=={'a':F(1,2),'b':F(1,12)};cm=sum((predictive(''.join(x),post) for n in range(7) for x in product('ab',repeat=n)),F());survival=sum((prefix(''.join(x)) for x in product('ab',repeat=7)),F())/10;assert cm+survival==1 and encode(dict(weights=w,complete_words=127,surviving_prefixes=128,complete_mass=cm,surviving_mass=survival,total_mass=cm+survival))==load(o/'sourcefree_context_mass.json')
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');runs=readgz('results/E013/v1/runs.jsonl.gz');index={r['record_id']:i for i,r in enumerate(source)};predecessor={};allpairs=[];seen=set()
    for run in runs:
        previous_id=None
        for rid in run['record_ids']:
            assert rid not in seen;seen.add(rid);i=index[rid];r=source[i];assert r['status']=='accepted' and r['page_event_path']==run['page_event_path'] and r['line_event_path']==run['line_event_path']
            if previous_id is not None:
                j=index[previous_id];predecessor[i]=dict(source_index=j,run_id=run['run_id']);allpairs.append((j,i,run['run_id']))
            previous_id=rid
    models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];channels=readgz('results/E271/v1/fitted_models.jsonl.gz');canmodels=readgz('results/E269/v1/canonical_source_models.jsonl.gz');rawmodels=readgz('results/E270/v1/RAW_source_models.jsonl.gz');old=readgz('results/E272/v1/case_records.jsonl.gz');vectors=readgz('results/E272/v1/observation_vectors.jsonl.gz');savedprev=readgz(o/'previous_observation_records.jsonl.gz');storedmodels=readgz(o/'context_models.jsonl.gz');storedcases=readgz(o/'case_records.jsonl.gz');out=[];prev_expected=[];cache={};previous_candidates=targetpriors=trainingpairs=0
    for mr,cr in zip(models,channels):
        held=mr['fold'];fit=set(mr['fitting_source_indices']);pairs=[p for p in allpairs if p[0] in fit and p[1] in fit];trainingpairs+=len(pairs);wc=Counter(source[i]['dipl'] for i in fit);rwc=Counter(source[i]['facs'] for i in fit);pc=Counter((source[a]['dipl'],source[b]['dipl']) for a,b,_ in pairs);pr=Counter((source[a]['facs'],source[b]['facs']) for a,b,_ in pairs);globalprior,_,alphabet,sm,counts,cweights,cpred=source_model(wc,pc);_,_,_,rm,rcounts,rweights,rpred=source_model(rwc,pr);assert encode(sm)==canmodels[held]['source'] and encode(rm)==rawmodels[held]['source'];assert encode(dict(fold=held,fitting_pair_references=pairs,canonical=counts,RAW=rcounts))==storedmodels[held];probability=oracle(cr['model'],'OPPORTUNITY_POSITION')[1];markers=tuple(tuple(e) for e in cr['model']['markers'])
        for case in old:
            if case['fold']!=held:continue
            pre=predecessor.get(case['source_index']);status='NO_PREDECESSOR';pref=None;pi=None;post={'__unseen_context__':F(1)};rawpost={'__unseen_context__':F(1)}
            # A symbol guaranteed outside the literal training contexts, not a
            # source codepoint or a modified observation.
            while next(iter(post)) in wc or next(iter(post)) in rwc:post={next(iter(post))+'_':F(1)};rawpost=dict(post)
            if pre is not None:
                pref=source[pre['source_index']];assert pref['page_event_path']==case['original_reference']['page_event_path'] and pref['line_event_path']==case['original_reference']['line_event_path'] and pre['source_index'] not in fit;raw=pref['facs'];rawpost={raw:F(1)};key=(held,raw)
                if key not in cache:
                    pi=len(prev_expected);saved=savedprev[pi]
                    try:words,prefixes=dfs_preimages(raw,alphabet,markers)
                    except RuntimeError:
                        assert saved['status']=='RESOURCE_LIMIT' and 'preimage cap' in saved['reason'];expected=dict(previous_observation_index=pi,fold=held,surface=raw,status='RESOURCE_LIMIT',reason=saved['reason'])
                    else:
                        previous_candidates+=len(words);a=assemble(raw,'LEX90_M2_10',words,prefixes,probability,globalprior);expected=encode(dict(previous_observation_index=pi,fold=held,surface=raw,status='COMPLETE' if a['supported'] else 'ZERO_SUPPORT',analysis=a))
                    assert expected==saved;cache[key]=pi;prev_expected.append(expected)
                pi=cache[key];previous_record=prev_expected[pi]
                if previous_record['status']=='COMPLETE':post={c['canonical']:F(*c['posterior']) for c in previous_record['analysis']['candidates']};status='INTEGRATED_CONTEXT'
                elif previous_record['status']=='ZERO_SUPPORT':status='ZERO_PREVIOUS_SUPPORT'
                else:status='PREVIOUS_RESOURCE_LIMIT'
            cw=cweights(post);rw=rweights(rawpost);target=vectors[case['observation_index']]['candidates'];priors={v['canonical']:cpred(v['canonical'],post) for v in target};targetpriors+=len(priors);masses={v['canonical']:F(*v['channel_probabilities']['OPPORTUNITY_POSITION'])*priors[v['canonical']] for v in target};z=sum(masses.values(),F());mode=sorted(masses,key=lambda w:(-masses[w],w))[0] if masses else None;lengths=Counter()
            for word,m in masses.items():lengths[len(word)]+=m
            true=case['original_reference']['dipl'];a=dict(positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if z else None,length_posterior={n:m/z for n,m in sorted(lengths.items())} if z else {},truth=dict(positive_candidate=true in masses,exact_mode=mode==true,posterior=masses.get(true,F())/z if z else F()));oldA=case['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10'];assert bool(z)==oldA['supported'];rawnew=rpred(case['original_reference']['facs'],rawpost);oldRAW=F(*oldA['comparison']['RAW_probability']);out.append(encode(dict(target_index=case['target_index'],fold=held,source_index=case['source_index'],original_reference=case['original_reference'],changed=case['changed'],target_observation_index=case['observation_index'],context_status=status,predecessor=pre,previous_original_reference=pref,previous_observation_index=pi,canonical_weights=cw,RAW_weights=rw,contextual_target_priors=[dict(canonical=w,context_prior=p) for w,p in sorted(priors.items())],analysis=a,comparisons={'CONTEXT_CAN_vs_GLOBAL_CAN':describe(z,F(*oldA['evidence'])),'CONTEXT_CAN_vs_CONTEXT_RAW':describe(z,rawnew),'CONTEXT_RAW_vs_GLOBAL_RAW':describe(rawnew,oldRAW)})))
            if len(out)%25==0:
                dump(o/'audit_progress.json',dict(cases=len(out),previous_candidates=previous_candidates,target_priors=targetpriors,seconds=time.perf_counter()-begin));print(load(o/'audit_progress.json'),flush=True)
            if time.perf_counter()-begin>1800:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,cases=len(out)));sys.exit(2)
    assert len(out)==500 and len(prev_expected)==len(savedprev);check_nested(out,storedcases);check_nested(summarize(out,prev_expected),load(o/'summary.json'));priorseals=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=113,sourcefree_complete_and_surviving_mass_cases=255,original_runs=len(runs),original_adjacent_pairs=len(allpairs),fitting_pair_references=trainingpairs,previous_unique_observations=len(prev_expected),exact_previous_canonical_candidate_checks=previous_candidates,exact_contextual_target_prior_checks=targetpriors,target_cases=500,all_run_barriers_fit_members_counts_previous_DFS_sources_channel_posteriors_context_marginals_target_evidences_modes_lengths_truths_RAW_comparisons_and_predictions_verified=True,all_probabilities_and_references_exact_float_NLLs_checked_within_1e_minus10=True,no_true_neighbor_or_target_input=True,no_native_or_calibrated_confidence_claim=True,prior_unique_hash_checks=len(priorseals),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
