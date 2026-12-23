from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from math import log
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E286_independent_reference import grouped,prepare,observation,fixtures
T=time.perf_counter();O=Path('results/E292/v1');reg=load('data/metadata/E292_preregistration.json');audit=load('data/metadata/E292_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert sha('tools/E286_independent_reference.py')==audit['reference_sha256'];assert not (O/'validation.json').exists();fixture_checks=fixtures();assert fixture_checks==6086
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');inventories=readgz('results/E291/v1/rule_inventories.jsonl.gz');inputs={v:readgz(p) for v,p in [('OLD100','results/E280/v1/candidate_rows.jsonl.gz'),('EXPANDED1000','results/E290/v1/candidate_rows.jsonl.gz')]};resources=load(O/'resources.json');assert resources==load(O/'resources_progress.json') and len(resources)==20
wordchecks=0;obschecks=0;groupchecks=0;llchecks=0;repeatchecks=0
for inventory,resource in zip(inventories,resources):
    fold,variant,label=inventory['fold'],inventory['variant'],inventory['inventory'];lex=lexicons[fold];prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};rules=tuple((r['spelling'],r['unit']) for r in inventory['rules']);rows=[r for r in inputs[variant] if r['fold']==fold];saved=readgz(resource['path']);assert len(saved)==1;s=saved[0]
    assert s['fold']==resource['fold']==fold and s['variant']==resource['variant']==variant and s['inventory']==resource['inventory']==label and s['rules']==[list(r) for r in rules] and s['units']==lex['marker_units'] and s['bound']==8 and s['background']==[1,1000] and s['theta']==[0.]*len(rules)
    assert s['statistics']==s['cold_statistics'] and s['cold_warm_repeat_exact'];repeatchecks+=1;stats=s['statistics'];assert len(stats['records'])==len(rows);prepared=prepare(lex['marker_units'],8,rules,F(1,1000),[0.]*len(rules));contexts=defaultdict(float);chosen=[0.]*len(rules);ll=0.;groupsum=0
    for row,record in zip(rows,stats['records']):
        groups=grouped(row['surface'],prior,row['candidates'],rules);z,c,r,b,refs=observation(row['surface'],groups,prepared,True);assert z>0 and abs(record['evidence']-z)<1e-10 and sorted(record['posterior'])==sorted(record['conditional_probabilities'])==row['candidates'];groupsum+=len(groups);groupchecks+=len(groups);obschecks+=1;ll+=row['count']*log(z)
        for group,q in refs:
            for word in group['members']:assert abs(record['conditional_probabilities'][word]-q)<1e-10 and abs(record['posterior'][word]-prior[word]*q/z)<1e-10;wordchecks+=1
        actual={ast.literal_eval(k):n for k,n in record['context_counts'].items() if n!=0};assert set(actual)==set(c) and all(abs(actual[k]-n)<1e-7 for k,n in c.items()) and all(abs(a-b)<1e-7 for a,b in zip(record['chosen_rules'],r)) and all(abs(a-b)<1e-7 for a,b in zip(record['chosen_background'],b)) and record['groups']==len(groups) and record['inverse_states']==row['visited_states']
        for ctx,n in c.items():contexts[ctx]+=row['count']*n
        for k,n in enumerate(r):chosen[k]+=row['count']*n
        if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute audit cap')
    actual={ast.literal_eval(k):n for k,n in stats['context_counts'].items() if n!=0};assert set(actual)==set(contexts) and all(abs(actual[k]-n)<1e-7 for k,n in contexts.items()) and all(abs(a-b)<1e-7 for a,b in zip(stats['chosen_rules'],chosen)) and abs(stats['log_likelihood']-ll)<1e-7 and abs(stats['penalized_objective']-ll)<1e-7;llchecks+=1
    assert resource['rules']==len(rules) and resource['groups']==len(rows) and resource['occurrences']==sum(r['count'] for r in rows) and resource['candidate_bindings']==sum(len(r['candidates']) for r in rows) and resource['signature_groups']==groupsum and resource['cold_seconds']>=0 and resource['warm_seconds']>=0
    dump(O/'audit_progress.json',dict(expectations=llchecks,observation_checks=obschecks,word_checks=wordchecks,seconds=time.perf_counter()-T));print(dict(verified_fold=fold,variant=variant,inventory=label,seconds=time.perf_counter()-T),flush=True)
summary=load(O/'summary.json');pred=dict(all20_complete_exact_cold_warm_repeat=True,peak_working_set_lt1point5GiB=summary['memory']['peak_working_set_bytes']<1.5*2**30,all_warm_fold_expectations_lt5seconds=max(r['warm_seconds'] for r in resources)<5,producer_seconds_lt180=summary['seconds']<180)
assert obschecks==summary['observation_records']==6990 and wordchecks==summary['candidate_bindings']==749632 and summary['predictions']==pred and summary['joint_operational_pass']==all(pred.values()) and summary['max_warm_seconds']==max(r['warm_seconds'] for r in resources) and summary['memory']['peak_working_set_bytes']>=max(r['memory']['peak_working_set_bytes'] for r in resources)
f=load(O/'fixtures.json');assert f['tests']==31 and f['pass_'] and not f['errors'] and not f['failures'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],independent_exact_reference_cases=fixture_checks,scientific_fixtures=31,cold_warm_complete_repeat_checks=repeatchecks,training_likelihood_checks=llchecks,complete_observation_probability_posterior_moment_checks=obschecks,full_word_probability_posterior_checks=wordchecks,grouped_word_moment_checks=groupchecks,predictions=pred,joint_operational_pass=all(pred.values()),prior_unique_hash_checks=len(prior),no_producer_probability_or_optimizer_kernel_in_reference=True,seconds=time.perf_counter()-T));print(dict(status='PASS',predictions=pred))
