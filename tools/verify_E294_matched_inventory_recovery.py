from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from hashlib import sha256
from math import exp,log,log2,inf
import sys,time,json,ast,platform
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E286_independent_reference import grouped,prepare,observation,fixtures
from tools.E280_independent_support import recognizer
T=time.perf_counter();O=Path('results/E294/v1');reg=load('data/metadata/E294_preregistration.json');audit=load('data/metadata/E294_audit_registration.json');regsha=sha('data/metadata/E294_preregistration.json');runtime=dict(python=platform.python_version(),numpy=np.__version__)
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert runtime==reg['runtime'] and sha('tools/E286_independent_reference.py')==audit['reference_sha256'] and sha('tools/E280_independent_support.py')==audit['inverse_reference_sha256'];assert not (O/'validation.json').exists();exactfixtures=fixtures();assert exactfixtures==6086
fixture=load(O/'fixtures.json');assert fixture['tests']==49 and fixture['pass_'] and not fixture['errors'] and not fixture['failures'];lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');inventories=readgz('results/E291/v1/rule_inventories.jsonl.gz');inputs={v:readgz(p) for v,p in [('OLD100','results/E280/v1/candidate_rows.jsonl.gz'),('EXPANDED1000','results/E290/v1/candidate_rows.jsonl.gz')]};index=load(O/'fit_index.json');assert len(index)==20;lookup={(r['fold'],r['variant'],r['inventory']):r for r in index};assert len(lookup)==20;fits={};priors={};llchecks=0;gradchecks=0;trainingwords=0;groupevals=0;checkpointchecks=0;checkpointhashes={}
for inventory in inventories:
    fold,variant,label=inventory['fold'],inventory['variant'],inventory['inventory'];key=(fold,variant,label);descriptor=lookup[key];assert sha(descriptor['path'])==descriptor['sha256'];saved=readgz(descriptor['path']);assert len(saved)==1;fit=saved[0];fits[key]=fit;lex=lexicons[fold];prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};priors[fold]=prior;rules=tuple((r['spelling'],r['unit']) for r in inventory['rules']);binding=sha256(json.dumps(dict(registration_sha256=regsha,fold=fold,variant=variant,inventory=label,runtime=runtime),sort_keys=True).encode()).hexdigest()
    assert fit['fold']==fold and fit['variant']==variant and fit['inventory']==label and fit['rules']==[list(r) for r in rules] and fit['units']==lex['marker_units'] and fit['bound']==8 and fit['background']==[1,1000] and fit['runtime']==runtime and fit['binding_sha256']==descriptor['binding_sha256']==binding
    rows=[r for r in inputs[variant] if r['fold']==fold];assert fit['selected_occurrences']==sum(r['count'] for r in rows) and fit['unique_observations']==len(rows);groups=[(row,grouped(row['surface'],prior,row['candidates'],rules)) for row in rows];trainingwords+=sum(len(r['candidates']) for r in rows);trace=fit['fit']['trace'];assert [r['iteration'] for r in trace]==list(range(61)) and trace[0]['theta']==[0.]*len(rules) and fit['fit']['theta']==trace[-1]['theta']
    def expectation(theta,moments=False):
        prepared=prepare(lex['marker_units'],8,rules,F(1,1000),theta);ll=0.;contexts=defaultdict(float);chosen=[0.]*len(rules);records=[]
        for row,g in groups:
            z,c,r,b,refs=observation(row['surface'],g,prepared,moments);assert z>0;ll+=row['count']*log(z);records.append((z,c,r,b,refs))
            for ctx,n in c.items():contexts[ctx]+=row['count']*n
            for k,n in enumerate(r):chosen[k]+=row['count']*n
        return ll,ll-sum(t*t for t in theta)/2,dict(contexts),chosen,records
    for position,row in enumerate(trace):
        ll,obj,c,r,records=expectation(row['theta']);assert abs(row['log_likelihood']-ll)<1e-7 and abs(row['penalized_objective']-obj)<1e-7;llchecks+=1;groupevals+=sum(len(g) for row,g in groups)
        if position:assert row['max_theta_change']==max([0.]+[abs(a-b) for a,b in zip(trace[position-1]['theta'],row['theta'])]) and 0<=row['M_step_iterations']<=100 and row['M_step_gradient']<=1e-5
        if time.perf_counter()-T>5400:raise RuntimeError('registered ninety-minute audit cap')
    assert all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(trace,trace[1:]));pilot=readgz(f'results/E292/v1/fold_{fold}_{variant}_{label}.jsonl.gz')[0]['statistics'];assert trace[0]['log_likelihood']==pilot['log_likelihood'] and trace[0]['penalized_objective']==pilot['penalized_objective']
    for iteration in [1,30,60]:
        ll,obj,c,r,records=expectation(trace[iteration-1]['theta'],True);theta=trace[iteration]['theta'];weights=[exp(t) for t in theta];gradient=[t-n for t,n in zip(theta,r)]
        for (remaining,mask),n in c.items():
            denominator=1+len(lex['marker_units'])*remaining*.001+sum(weights[k] for k in mask)
            for k in mask:gradient[k]+=n*weights[k]/denominator
        assert max([0.]+[abs(g) for g in gradient])<=1.01e-5;gradchecks+=1
    ll,obj,c,r,records=expectation(trace[-1]['theta'],True);final=fit['fit']['final_statistics'];actual={ast.literal_eval(k):n for k,n in final['context_counts'].items() if n!=0};assert set(actual)==set(c) and all(abs(actual[k]-n)<1e-7 for k,n in c.items()) and all(abs(a-b)<1e-7 for a,b in zip(final['chosen_rules'],r)) and abs(final['log_likelihood']-ll)<1e-7 and abs(final['penalized_objective']-obj)<1e-7 and len(final['records'])==len(rows)
    for stats,(row,g),(z,c,r,b,refs) in zip(final['records'],groups,records):
        assert abs(stats['evidence']-z)<1e-10 and sorted(stats['posterior'])==sorted(stats['conditional_probabilities'])==row['candidates'] and stats['groups']==len(g)
        for group,q in refs:
            for word in group['members']:assert abs(stats['conditional_probabilities'][word]-q)<1e-10 and abs(stats['posterior'][word]-prior[word]*q/z)<1e-10
        actual={ast.literal_eval(k):n for k,n in stats['context_counts'].items() if n!=0};assert set(actual)==set(c) and all(abs(actual[k]-n)<1e-7 for k,n in c.items()) and all(abs(a-b)<1e-7 for a,b in zip(stats['chosen_rules'],r)) and all(abs(a-b)<1e-7 for a,b in zip(stats['chosen_background'],b))
    folder=O/'checkpoints'/f'fold_{fold}_{variant}_{label}';paths=sorted(folder.glob('iteration_*.json'));assert {folder/f'iteration_{i:03d}.json' for i in range(0,61,5)}<=set(paths)
    for path in paths:
        snapshot=load(path);state=snapshot['state'];it=state['iterations_completed'];assert snapshot['binding_sha256']==binding and state['trace']==trace[:it+1] and state['theta']==trace[it]['theta'] and state['ridge']==1 and state['fixed_background']==.001;checkpointchecks+=1;checkpointhashes[path.as_posix()]=sha(path)
    dump(O/'audit_progress.json',dict(phase='FIT',verified_fits=len(fits),likelihood_checks=llchecks,gradient_checks=gradchecks,seconds=time.perf_counter()-T));print(dict(verified_fold=fold,variant=variant,inventory=label,seconds=time.perf_counter()-T),flush=True)
assert llchecks==1220 and gradchecks==60 and trainingwords==749632;frozen=load(O/'all_fits_frozen_before_evaluation.json');assert frozen['fits']==20 and frozen['registration_sha256']==regsha and frozen['no_target_queries_or_answers_read_before_all_fits']
for p,h in frozen['paths'].items():assert sha(p)==h
oldvectors=readgz('results/E286/v1/observation_vectors.jsonl.gz');oldmap={r['observation_index']:r for r in oldvectors};queries=load(O/'evaluation_queries.json');assert queries==[dict(observation_index=r['observation_index'],fold=r['fold'],surface=r['surface']) for r in oldvectors];vectors=readgz(O/'observation_vectors.jsonl.gz');assert vectors==readgz(O/'observation_progress.jsonl.gz') and len(vectors)==427 and len({r['observation_index'] for r in vectors})==427;vmap={r['observation_index']:r for r in vectors};conditions=[(sample,inventory) for sample in ['OLD100','EXPANDED1000'] for inventory in ['TOP1','TOP3']];labels=['BACKGROUND_ONLY']+[f'{sample}/{inventory}/{kind}' for sample,inventory in conditions for kind in ['UNIFORM','LATENT']];expected={};dictionarychecks=0;targetbindings=0;wordchecks=0
for query in queries:
    fold=query['fold'];lex=lexicons[fold];prior=priors[fold];vector=vmap[query['observation_index']];assert all(vector[k]==query[k] for k in ['fold','surface','observation_index']) and vector['status']=='COMPLETE' and set(vector['analyses'])==set(labels) and vector['analyses']['BACKGROUND_ONLY']==oldmap[query['observation_index']]['analyses']['BACKGROUND_ONLY'];accept=recognizer(query['surface'],lex['marker_units'],8);words=sorted(w for w in prior if accept(w));dictionarychecks+=len(prior);targetbindings+=len(words)
    for label in labels:
        if label=='BACKGROUND_ONLY':rules=();theta=[]
        else:
            sample,inventory,kind=label.split('/');fit=fits[fold,sample,inventory];rules=tuple(tuple(r) for r in fit['rules']);theta=[0.]*len(rules) if kind=='UNIFORM' else fit['fit']['theta']
        groups=grouped(query['surface'],prior,words,rules);z,c,r,b,refs=observation(query['surface'],groups,prepare(lex['marker_units'],8,rules,F(1,1000),theta),True);post={word:prior[word]*q/z for group,q in refs for word in group['members']} if z else {};a=vector['analyses'][label];stats=a['statistics'];assert sorted(stats['posterior'])==sorted(stats['conditional_probabilities'])==words and abs(stats['evidence']-z)<1e-10
        for group,q in refs:
            for word in group['members']:assert abs(stats['conditional_probabilities'][word]-q)<1e-10 and abs(stats['posterior'][word]-post[word])<1e-10;wordchecks+=1
        actual={ast.literal_eval(k):n for k,n in stats['context_counts'].items() if n!=0};assert set(actual)==set(c) and all(abs(actual[k]-n)<1e-7 for k,n in c.items()) and all(abs(a-b)<1e-7 for a,b in zip(stats['chosen_rules'],r)) and all(abs(a-b)<1e-7 for a,b in zip(stats['chosen_background'],b)) and stats['groups']==len(groups)
        maximum=max(post.values(),default=0.);ties=sorted(word for word,p in post.items() if maximum-p<=1e-12);mode=ties[0] if ties else None;assert a['mode']==mode and a['tied_mode_words']==ties and a['supported']==bool(z) and abs(a['evidence']-z)<1e-10 and ((a['max_word_posterior'] is None) if not z else abs(a['max_word_posterior']-maximum)<1e-10);expected[query['observation_index'],label]=(z,post,mode,ties,maximum if z else None)
    if len(expected)%225==0:dump(O/'audit_progress.json',dict(phase='TARGETS',queries=len(expected)//9,word_checks=wordchecks,seconds=time.perf_counter()-T))
    if time.perf_counter()-T>5400:raise RuntimeError('registered ninety-minute audit cap')
frozen=load(O/'all_vectors_frozen_before_answers.json');assert frozen['queries']==427 and frozen['no_answers_read_before_all_vectors']
for p,h in frozen['paths'].items():assert sha(p)==h
oldcases=readgz('results/E286/v1/case_records.jsonl.gz');cases=readgz(O/'case_records.jsonl.gz');assert len(cases)==len(oldcases)==500;truthchecks=0
for old,new in zip(oldcases,cases):
    assert {k:v for k,v in old.items() if k!='analyses'}=={k:v for k,v in new.items() if k!='analyses'} and set(new['analyses'])==set(labels);truth=new['original_reference']['dipl']
    for label in labels:
        z,post,mode,ties,maximum=expected[new['observation_index'],label];a=new['analyses'][label];assert a['truth']['exact_mode']==(mode==truth) and a['truth']['positive_candidate']==(truth in post) and abs(a['truth']['posterior']-post.get(truth,0.))<1e-10 and a['mode']==mode and a['tied_mode_words']==ties and a['supported']==bool(z) and abs(a['evidence']-z)<1e-10 and ((a['max_word_posterior'] is None) if not z else abs(a['max_word_posterior']-maximum)<1e-10);truthchecks+=1
def bits(rows,label,which,finite=False):
    if finite:rows=[r for r in rows if r['analyses'][label]['evidence']>0 and r['RAW_probability_positive']]
    if not rows:return dict(records=0,pages=0,bits_per_word=None,equal_page_bits_per_word=None)
    pages=defaultdict(list)
    for row in rows:
        p=row['analyses'][label]['evidence'] if which=='CANONICAL' else row['RAW_probability_float'];pages[row['original_reference']['page_event_path']].append(-log2(p) if p else inf)
    token=sum(sum(v) for v in pages.values())/len(rows);page=sum(sum(v)/len(v) for v in pages.values())/len(pages);return dict(records=len(rows),pages=len(pages),bits_per_word='INFINITE' if token==inf else token,equal_page_bits_per_word='INFINITE' if page==inf else page)
groups={}
for label in labels:
    groups[label]={}
    for scope in ['ALL','CHANGED','UNCHANGED']:
        chosen=[r for r in cases if scope=='ALL' or r['changed']==(scope=='CHANGED')];analyses=[r['analyses'][label] for r in chosen];groups[label][scope]=dict(records=len(chosen),exact=sum(a['truth']['exact_mode'] for a in analyses),supported=sum(a['supported'] for a in analyses),truth_outside_positive_candidates=sum(not a['truth']['positive_candidate'] for a in analyses),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and a['max_word_posterior']>=.99 for a in analyses),multiple_mode_ties=sum(len(a['tied_mode_words'])>1 for a in analyses),full_CANONICAL=bits(chosen,label,'CANONICAL'),full_RAW=bits(chosen,label,'RAW'),common_support_CANONICAL=bits(chosen,label,'CANONICAL',True),common_support_RAW=bits(chosen,label,'RAW',True))
old,new,multi,uniform=[groups[label] for label in ['OLD100/TOP1/LATENT','EXPANDED1000/TOP1/LATENT','EXPANDED1000/TOP3/LATENT','EXPANDED1000/TOP3/UNIFORM']];reference=load('results/E286/v1/summary.json')['groups']['TOPRULE_LATENT']['ALL']['common_support_CANONICAL'];a=multi['ALL']['common_support_CANONICAL'];u=uniform['ALL']['common_support_CANONICAL'];density=a['records']==u['records']==reference['records'] and a['records']>0 and all(a[k]<u[k] and a[k]<reference[k] for k in ['bits_per_word','equal_page_bits_per_word']);progress=all(len(f['fit']['trace'])==61 and all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(f['fit']['trace'],f['fit']['trace'][1:])) and f['fit']['trace'][-1]['penalized_objective']>=f['fit']['trace'][0]['penalized_objective']+.001 for f in fits.values());pred=dict(all20_fits_queries_cases_complete_and_progress=progress,expanded_TOP1_latent_exact_gain_ge10=new['ALL']['exact']>=old['ALL']['exact']+10,expanded_TOP3_latent_exact400_changed147_gain5=multi['ALL']['exact']>=400 and multi['CHANGED']['exact']>=147 and multi['ALL']['exact']>=new['ALL']['exact']+5,expanded_TOP3_latent_finite_density_beats_uniform_and_E286=density,expanded_TOP3_latent_wrong_ge99pct_le5=multi['ALL']['wrong_ge99pct']<=5);transitions={}
for name,left,right in [('SAMPLE_TOP1','OLD100/TOP1/LATENT','EXPANDED1000/TOP1/LATENT'),('INVENTORY_EXPANDED','EXPANDED1000/TOP1/LATENT','EXPANDED1000/TOP3/LATENT')]:transitions[name]={f'{int(a)}_to_{int(b)}':sum(r['analyses'][left]['truth']['exact_mode']==a and r['analyses'][right]['truth']['exact_mode']==b for r in cases) for a,b in [(False,False),(False,True),(True,False),(True,True)]}
summary=load(O/'summary.json');assert summary['groups']==groups and summary['predictions']==pred and summary['joint_descriptive_pass']==all(pred.values()) and summary['paired_exact_transitions']==transitions and summary['model_labels']==labels and summary['runtime']==runtime;prior=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],exact_reference_fixture_checks=exactfixtures,scientific_fixtures=49,complete_fits=20,training_likelihood_checks=llchecks,Mstep_gradient_checks=gradchecks,training_candidate_bindings=trainingwords,group_likelihood_evaluations=groupevals,checkpoint_prefix_checks=checkpointchecks,checkpoint_hashes=checkpointhashes,full_target_dictionary_membership_checks=dictionarychecks,target_candidate_bindings=targetbindings,target_model_word_probability_posterior_checks=wordchecks,complete_target_queries=427,target_truth_checks=truthchecks,summary_scope_groups=27,predictions=pred,joint_descriptive_pass=all(pred.values()),prior_unique_hash_checks=len(prior),no_producer_probability_optimizer_or_summary_kernel=True,seconds=time.perf_counter()-T));print(dict(status='PASS',predictions=pred))
