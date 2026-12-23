from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from math import log
import sys,time,json,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E282_independent_word_reference import prepare,word_statistics,fixtures
T=time.perf_counter();O=Path('results/E282/v1');reg=load('data/metadata/E282_preregistration.json');audit=load('data/metadata/E282_audit_registration.json')
for p,h in audit['code'].items():assert sha(p)==h
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists()
fixture_checks=fixtures();lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');census=readgz('results/E280/v1/candidate_rows.jsonl.gz');rows=readgz(O/'observation_statistics.jsonl.gz');aggregates=readgz(O/'expectations.jsonl.gz');resources=load(O/'fold_resources.json')
assert rows==[json.loads(line) for line in (O/'observation_progress.jsonl').read_text(encoding='utf-8').splitlines()]
assert aggregates==readgz(O/'expectations_progress.jsonl.gz') and resources==load(O/'fold_resources_progress.json')
assert len(rows)==400 and len(aggregates)==len(resources)==5
checks=0;observations=0;memory_peak=0
for lex,aggregate,resource in zip(lexicons,aggregates,resources):
    fold=lex['fold'];units=lex['marker_units'];bound=8;K=len(units)*bound
    prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};assert abs(sum(prior.values())-1)<1e-10
    prepared=prepare(units,bound,[0.]*K);ll=0.;MM=defaultdict(float);CC=[0.]*K
    local=[r for r in rows if r['fold']==fold];original=[r for r in census if r['fold']==fold];assert len(local)==len(original)
    for row,old in zip(local,original):
        assert row['surface']==old['surface'] and row['count']==old['count']
        stats=row['statistics'];assert sorted(stats['posterior'])==sorted(stats['conditional_probabilities'])==old['candidates']
        expected={};z=0.;masses=defaultdict(float);choices=[0.]*K
        for word in old['candidates']:
            q,mm,cc=word_statistics(row['surface'],word,prepared);assert q>0 and abs(stats['conditional_probabilities'][word]-q)<1e-10
            mass=prior[word]*q;z+=mass;expected[word]=mass
            for r,n in mm.items():masses[r]+=mass*n
            for k,n in enumerate(cc):choices[k]+=mass*n
            checks+=1
        assert z>0 and abs(stats['evidence']-z)<1e-10 and abs(stats['root_backward_evidence']-z)<1e-10
        assert abs(sum(stats['posterior'].values())-1)<1e-10 and all(abs(stats['posterior'][w]-p/z)<1e-10 for w,p in expected.items())
        actual={ast.literal_eval(k):v for k,v in stats['mask_counts'].items() if v!=0}
        masks={tuple(k for k in range(K) if k%bound+1<=r):n/z for r,n in masses.items() if n!=0}
        assert set(actual)==set(masks) and all(abs(actual[k]-n)<1e-8 for k,n in masks.items())
        assert len(stats['chosen'])==K and all(abs(a-n/z)<1e-8 for a,n in zip(stats['chosen'],choices))
        ll+=row['count']*log(z)
        for mask,n in masks.items():MM[mask]+=row['count']*n
        for k,n in enumerate(choices):CC[k]+=row['count']*n/z
        assert 0<stats['states']<=300000 and 0<=stats['edges']<=3000000 and row['seconds']>=0
        memory_peak=max(memory_peak,row['memory']['peak_working_set_bytes']);observations+=1
        dump(O/'audit_progress.json',dict(fold=fold,observations=observations,word_probability_moment_checks=checks,seconds=time.perf_counter()-T))
        if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute historical audit cap')
    assert aggregate['fold']==resource['fold']==fold
    assert aggregate['markers']==[['WILDCARD',length,unit] for unit in units for length in range(1,bound+1)]
    mm={ast.literal_eval(k):n for k,n in aggregate['mask_counts'].items() if n!=0};assert set(mm)==set(MM) and all(abs(mm[k]-n)<1e-8 for k,n in MM.items())
    assert abs(aggregate['log_likelihood']-ll)<1e-8 and abs(aggregate['penalized_objective']-ll)<1e-8 and all(abs(a-b)<1e-8 for a,b in zip(aggregate['chosen'],CC))
    for field,expected in dict(groups=len(local),occurrences=sum(r['count'] for r in local),states=sum(r['statistics']['states'] for r in local),edges=sum(r['statistics']['edges'] for r in local),candidate_bindings=sum(len(r['statistics']['posterior']) for r in local),max_states=max(r['statistics']['states'] for r in local),max_edges=max(r['statistics']['edges'] for r in local)).items():assert resource[field]==expected
    assert resource['warm_expectation_seconds']>=0 and resource['construction_and_first_statistics_seconds']>=0
    memory_peak=max(memory_peak,resource['memory']['peak_working_set_bytes']);print(dict(verified_fold=fold,word_checks=checks,seconds=time.perf_counter()-T),flush=True)
s=load(O/'summary.json');assert s['groups']==400 and s['occurrences']==500 and s['total_candidate_bindings']==checks==129788 and s['fold_resources']==resources
assert s['total_states']==sum(r['states'] for r in resources) and s['total_edges']==sum(r['edges'] for r in resources) and s['memory']['peak_working_set_bytes']>=memory_peak
pred=dict(all_400_compile_and_score_under_caps=True,same_complete_candidates_and_normalized_evidence=True,warm_pass_le30s_and_peak_le3GiB=all(r['warm_expectation_seconds']<=30 for r in resources) and s['memory']['peak_working_set_bytes']<=3*1024**3)
assert s['predictions']==pred and s['joint_operational_pass']==all(pred.values())
f=load(O/'fixtures.json');assert f['tests']==25 and f['pass_'] and f['errors']==f['failures']==0
old=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],independent_word_reference_fixture_checks=fixture_checks,complete_observations=observations,word_probability_posterior_moment_checks=checks,aggregate_fold_checks=5,fixtures=25,predictions=pred,joint_operational_pass=all(pred.values()),prior_unique_hash_checks=len(old),no_producer_statistics_graph_kernel_in_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',word_checks=checks,predictions=pred))
