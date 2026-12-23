"""Independent full seeded replay and previous-line collision accumulation."""
import sys,time,json,random
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,load,gz,sha
from tools.E1126_model_inputs import parameters,seed
from tools.E1126_sampling_oracle import OracleContinuous,OracleReset,accepted_oracle
from tools.E1126_collision_oracle import independent_cohort,independent_comparison
from tools.audit_E1124 import close
MODELS=('RESET','CONTINUOUS');VIEWS=('ZL_EVA','IT_EVA')
def main():
    start=time.monotonic();reg=load('data/metadata/E1126_preregistration.json');manifest=load('results/E1122/manifest.json')
    packets=[reg,manifest,load('results/E1124/manifest.json'),load('results/E1125/manifest.json'),load('data/metadata/E1126_code_freeze.json'),load('results/E1126/production_output_freeze.json')]
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1126/v1/audit.json').exists();configurations=[];nlines=0;nattempts=0;ncohorts=0;npaircounts=0
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1126/v1/{view}';allrows=records(view,manifest);actual=defaultdict(list)
        for r in allrows:
            bounds=(0,*r['cuts'],len(r['stream']));actual[r['group']].append(' '.join(''.join(r['stream'][a:b]) for a,b in zip(bounds,bounds[1:])))
        observed=independent_cohort(actual);close(observed,load(f'{folder}/observed.json'));model_results={}
        for mi,name in enumerate(MODELS):
            mf=f'{folder}/{name}';generated=[defaultdict(list) for _ in range(39)];selection_counts=[]
            for fold in range(5):
                fit,target=partition(allrows,fold);params=parameters(view,fold,fit,target)
                oracle=OracleContinuous(params['continuous']) if name=='CONTINUOUS' else OracleReset(params['word'],params['rho'],params['targets'])
                accepted_fold=0;rejected_fold=0
                for rep in range(39):
                    p=f'{mf}/fold{fold}/cohort_{rep}.json.gz';saved=gz(p);rng=random.Random(seed(vi,mi,fold,rep))
                    assert saved['configuration']==view and saved['model']==name and saved['fold']==fold and saved['rep']==rep and saved['seed']==seed(vi,mi,fold,rep)
                    assert saved['bindings']==params['bindings'] and len(saved['records'])==len(target)==saved['accepted']
                    rejects=0
                    for r,batch in zip(target,saved['records']):
                        assert all(batch[k]==r[k] for k in ('source_index','locus','page','group','fold'))
                        attempts=accepted_oracle(oracle,rng);assert attempts==batch['attempts'];line=attempts[-1];assert len(line.split(' '))>=3
                        generated[rep][r['group']].append(line);nlines+=1;nattempts+=len(attempts);accepted_fold+=1;rejected_fold+=len(attempts)-1;rejects+=len(attempts)-1
                        if nlines%25==0:assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
                    assert saved['rejected']==rejects;ncohorts+=1
                selection_counts.append(dict(fold=fold,accepted=accepted_fold,rejected=rejected_fold,acceptance_rate=accepted_fold/(accepted_fold+rejected_fold)))
                print(view,name,fold,'all39cohorts independently replayed',round(time.monotonic()-start,2),flush=True)
            cohorts=[];paths=[]
            for rep,data in enumerate(generated):
                assert {g:len(ls) for g,ls in data.items()}=={g:len(ls) for g,ls in actual.items()}
                c=independent_cohort(data);p=f'{mf}/cohort_{rep}_statistics.json';close(c,load(p));npaircounts+=len(c['groups']);cohorts.append(c);paths.append(dict(path=p,sha256=sha(p)))
            value=independent_comparison(observed,cohorts);value.update(cohort_statistics=paths,selection_counts=selection_counts);close(value,load(f'{mf}/summary.json'));model_results[name]=value
        config=dict(configuration=view,observed_path=f'{folder}/observed.json',observed_sha256=sha(f'{folder}/observed.json'),models=model_results);close(config,load(f'{folder}/summary.json'));configurations.append(config)
    outcomes={}
    for name in MODELS:
        fs=[c['models'][name]['flag'] for c in configurations];outcomes[name]='SAME_DIRECTION_MISMATCH_'+fs[0] if fs[0] in ('UNDER','OVER') and fs[0]==fs[1] else 'NO_SAME_DIRECTION_MISMATCH'
    close(dict(model_results=outcomes,configurations=configurations),load('results/E1126/v1/summary.json'))
    complete=load('results/E1126/v1/complete.json');assert complete['complete'] and complete['accepted_lines']==nlines and complete['total_attempts']==nattempts
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    audit=dict(independent_seeded_line_audit=True,model_results=outcomes,accepted_line_replays=nlines,total_attempt_replays=nattempts,fold_cohort_checkpoints=ncohorts,
        generated_group_pair_counts=npaircounts,observed_line_identities=len(records('ZL_EVA',manifest))+len(records('IT_EVA',manifest)),seconds=time.monotonic()-start,
        no_censors=True,new_fit=False,new_raw_source=False,protected_scope=False)
    with (R/'results/E1126/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
    print('E1126 audit PASS',outcomes,nlines,nattempts,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
