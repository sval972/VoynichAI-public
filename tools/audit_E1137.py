"""Independent exact class/support accounting, path sampling and full replay."""
import sys,time,json,random
from pathlib import Path
from collections import defaultdict,Counter
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1137_io import load,gz,sha,verify,inputs,identity,seed,VIEWS,save
from tools.E1137_typeclass_oracle import TypeOracle
from tools.E1124_line_oracle import LineOracle
from tools.E1126_collision_oracle import independent_cohort,independent_comparison

def main():
    start=time.monotonic();reg=load('data/metadata/E1137_preregistration.json')
    for p in ('data/metadata/E1137_preregistration.json','data/metadata/E1137_code_freeze.json','results/E1137/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];complete=load('results/E1137/v1/complete.json');parked=complete['outcome']=='UNASSESSABLE_SUPPORT';count=0;checkpoints=0;groupchecks=0;maxdensity=0.;classchecks=0;flags=[];readiness={};manifest=load('results/E1124/manifest.json')
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1137/v1/{view}';rows=inputs(view);support=load(f'{folder}/support.json');assert len(support['records'])==len(rows);oracles={};mobile=[];variable=0
        for r,stored in zip(rows,support['records']):
            assert identity(r)=={k:stored[k] for k in identity(r)} and stored['bindings']==r['bindings'];o=TypeOracle(r['original_line']);oracles[r['source_index']]=o;z=o.support();assert z==stored['support'] and (o.trees,o.labelled,o.lifts)==(stored['trees'],stored['labelled_trails'],stored['parallel_lifts']);classchecks+=1;variable+=int(o.size>1)
            if z['bag_mobile']:mobile.append(r)
            assert time.monotonic()<deadline
        groups=sorted({r['group'] for r in mobile});g=dict(lines=len(rows),typeclass_variable_lines=variable,bag_mobile_lines=len(mobile),bag_mobile_groups=groups,passes=len(mobile)>=100 and len(groups)>=10);assert g==support['gate'];readiness[view]=g
        if parked:continue
        original=defaultdict(list)
        for r in rows:original[r['group']].append(r['original_line'])
        observed=independent_cohort(original);assert observed==load(f'{folder}/observed.json');generated=[defaultdict(list) for _ in range(39)]
        for fold in range(5):
            cp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';assert sha(cp)==manifest['bindings'][cp];snapshot=gz(cp);law=LineOracle(snapshot['model']['lm']);target=[r for r in rows if r['fold']==fold];assert [r['source_index'] for r in target]==snapshot['evaluation_source_indices'];base={r['source_index']:law.full_log_probability(list(r['original_line'])) for r in target}
            for rep in range(39):
                p=gz(f'{folder}/fold{fold}/cohort_{rep}.json.gz');assert p['seed']==seed(vi,fold,rep) and len(p['records'])==len(target);rng=random.Random(p['seed'])
                for r,stored in zip(target,p['records']):
                    assert identity(r)=={k:stored[k] for k in identity(r)} and r['bindings']==stored['bindings'];o=oracles[r['source_index']];x=o.sample(rng);assert all(stored[k]==v for k,v in x.items());assert Counter(x['line'])==Counter(r['original_line']) and len(x['line'].split(' '))==len(r['original_line'].split(' '));d=abs(law.full_log_probability(list(x['line']))-base[r['source_index']]);maxdensity=max(maxdensity,d);assert d<=1e-9;generated[rep][r['group']].append(x['line']);count+=1
                    if count%100==0:assert time.monotonic()<deadline
                assert p['rng_state_after']==json.loads(json.dumps(rng.getstate()));checkpoints+=1
            print('audit',view,fold,round(time.monotonic()-start,2),flush=True)
        cs=[]
        for rep,lines in enumerate(generated):
            c=independent_cohort(lines);assert c==load(f'{folder}/cohort_{rep}_statistics.json');a={g['group']:g for g in observed['groups']};b={g['group']:g for g in c['groups']};assert a.keys()==b.keys()
            for group in a:assert all(a[group][k]==b[group][k] for k in ('lines','words','glyphs','all_pairs'));groupchecks+=1
            cs.append(c)
        z=independent_comparison(observed,cs);summary=load(f'{folder}/summary.json');assert z=={k:summary[k] for k in z};flags.append(z['flag'])
    assert readiness==load('results/E1137/v1/readiness.json')
    if parked:
        assert not all(g['passes'] for g in readiness.values());assert not list((R/'results/E1137/v1').glob('*/fold*/cohort*'));outcome='UNASSESSABLE_SUPPORT'
    else:
        assert all(g['passes'] for g in readiness.values());outcome='SAME_DIRECTION_MISMATCH_'+flags[0] if flags[0]==flags[1] and flags[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_MISMATCH';assert outcome==load('results/E1137/v1/summary.json')['outcome']
    assert outcome==complete['outcome'];result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,exact_typeclass_and_support_checks=classchecks,completed_lines=count,checkpoints=checkpoints,exact_group_statistics_and_constraint_checks=groupchecks,max_direct_CONT_log_identity_residual=maxdensity,no_production_sampler_import=True,conditional_local_composition=True,complete_free_generation=False)
    save('results/E1137/audit.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
