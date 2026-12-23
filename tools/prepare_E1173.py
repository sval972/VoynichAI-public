"""Full-size owned conditional-conservation/scoring timing, no native payloads."""
import sys,time,subprocess,json
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
import numpy as np
from tools import E1173 as e
from src.statistics import local_composition_phrase as u

def invented(N,G,W,seed):
    rng=np.random.Generator(np.random.PCG64(seed));rows=[]
    for i in range(N):
        K=W//N+(i<W%N);ws=['ab'+'cdefgh'[(i+j)%6]+'yz' for j in range(K)];rows.append(dict(group=f'OWNED{i%G:03d}',line=' '.join(ws),words=ws))
    permutations=[[[0,*map(lambda x:int(x)+1,rng.permutation(len(row['words'])-2)),len(row['words'])-1] for row in rows] for _ in range(39)]
    assert sum(len(r['words']) for r in rows)==W
    return dict(rows=rows,permutations=permutations)

def main():
    p=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_local_composition_phrase','-v'],capture_output=True,text=True,encoding='utf8');assert p.returncode==0,p.stderr
    log='logs/research_run_20261026/E1173_scientific_checks.txt';(R/log).write_text(p.stdout+p.stderr,encoding='utf8')
    inputs=[invented(682,43,5682,117399900),invented(1575,45,14251,117399901)];e.write('results/E1173_preparation/invented_inputs.json.gz',inputs,True)
    results={};timings={};sizes=[]
    for phase,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();out={}
        for vi,data in enumerate(inputs):
            cohorts=[]
            for perms in data['permutations']:
                groups=defaultdict(list)
                for r,perm in zip(data['rows'],perms):
                    line=' '.join(r['words'][j] for j in perm);u.validate(r['line'],line,audit);groups[r['group']].append(line)
                cohorts.append(u.cohort(groups,audit))
            out[str(vi)]=dict(cohorts=cohorts,support=u.support(cohorts))
        timings[phase]=time.monotonic()-start;results[phase]=out;sizes.append(len(json.dumps(out).encode()));e.write(f'results/E1173_preparation/{phase}_invented_results.json.gz',out,True);print('E1173 invented',phase,round(timings[phase],3),flush=True)
    assert results['producer']==results['auditor'];forecast={p:1.5*(t+30) for p,t in timings.items()};projected=max(sizes)+32*1024**2
    q=dict(study='E1173',scientific_tests=6,test_log=log,test_log_sha256=e.sha(log),native_source_reads_or_hashes=0,fullsize_invented_lines=2257,groups=88,word_opportunities=19933,surrogates_validated=88023,new_native_sampler_runs=0,same_class_owned_word_permutations_not_uniform_sampler_claim=True,all_independent_counts_stats_equal=True,seconds=timings,forecast_seconds=forecast,projected_output_bytes=projected,admission_seconds=240,hard_seconds=300,cap=128*1024**2,feasible=all(t<=240 for t in forecast.values()) and projected<=128*1024**2)
    e.write('data/metadata/E1173_qualification.json',q)
    if not q['feasible']:print('E1173 PARK_COST',q,flush=True);return
    paths=['src/statistics/local_composition_phrase.py','src/statistics/local_composition_position.py','tools/E1173.py','tools/prepare_E1173.py','tests/test_local_composition_phrase.py','tools/E1171.py','experiments/E1173_LOCAL_COMPOSITION_PHRASE_PROTOCOL.md','experiments/20261031_CYCLE18_PHRASE_DECISION.md','data/metadata/E1173_source_history_summary.json','data/metadata/E1173_proposed_sources.json','data/metadata/E1173_preparation_notes.json','data/metadata/E1173_prefreeze_fixture_correction.json','data/metadata/E1173_qualification.json','data/metadata/folio_split.json',log]
    history=e.load('data/metadata/E1173_source_history_summary.json');paths+=[r['history'] for r in history['records']]
    e.write(e.REG,dict(study='E1173',status='FROZEN_BEFORE_NEW_PAYLOAD_HASH_READ',sources=e.load(e.LIST)['sources'],passes_per_file=dict(producer=1,auditor=1),bindings={p:e.sha(p) for p in paths},old_scopes_unchanged=True))
    print('E1173 READY',q,flush=True)
if __name__=='__main__':main()
