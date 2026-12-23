"""Independent N/K context recursion, originalrow density and allcohort replay."""
import sys,time,json,random,math
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1139_io import load,gz,verify,inputs,identity,fold_sources,amounts,seed,VIEWS,save
from tools.E1139_amount_oracle import ContextAmountOracle
from tools.E1124_line_oracle import LineOracle
from tools.E1126_collision_oracle import independent_cohort,independent_comparison

def main():
    start=time.monotonic();reg=load('data/metadata/E1139_preregistration.json')
    for p in ('data/metadata/E1139_preregistration.json','data/metadata/E1139_code_freeze.json','results/E1139/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;checkpoints=0;groupchecks=0;maxdensity=0.;maxnorm=0.;maxraw=0.;flags=[]
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1139/v1/{view}';rows=inputs(view);original=defaultdict(list)
        for r in rows:original[r['group']].append(r['original_line'])
        observed=independent_cohort(original);assert observed==load(f'{folder}/observed.json');generated=[defaultdict(list) for _ in range(39)]
        for f in range(5):
            snapshot,target=fold_sources(view,f,rows);law=LineOracle(snapshot);maxN=max(amounts(r)[0] for r,b in target);maxK=max(amounts(r)[1] for r,b in target);oracle=ContextAmountOracle(law,maxN,maxK)
            for rep in range(39):
                packet=gz(f'{folder}/fold{f}/cohort_{rep}.json.gz');assert packet['provided_N_and_K_only'] and not packet['complete_free_generation'] and packet['seed']==seed(vi,f,rep) and len(packet['records'])==len(target);rng=random.Random(packet['seed'])
                for (r,bindings),stored in zip(target,packet['records']):
                    N,K=amounts(r);assert identity(r)=={k:stored[k] for k in identity(r)} and bindings==stored['bindings'] and (N,K)==(stored['provided_glyph_count'],stored['provided_word_count']);x=oracle.sample(rng,N,K);assert x['line']==stored['line'] and x['sampled_cuts']==stored['sampled_cuts'];assert len(x['line'].replace(' ',''))==N and len(x['line'].split(' '))==K;dn=abs(x['normalizer']/stored['normalizer']-1);dd=abs(x['conditional_log_probability']-stored['conditional_log_probability']);dr=abs(law.full_log_probability(list(x['line']))-stored['raw_full_log_probability']);maxnorm=max(maxnorm,dn);maxdensity=max(maxdensity,dd);maxraw=max(maxraw,dr);assert dn<=1e-10 and dd<=1e-9 and dr<=1e-9;assert stored['trace_residual']<=1e-9 and stored['max_transition_mass_residual']<=1e-10;generated[rep][r['group']].append(x['line']);completed+=1
                    if completed%100==0:assert time.monotonic()<deadline
                assert packet['rng_state_after']==json.loads(json.dumps(rng.getstate()));checkpoints+=1
            print('audit',view,f,round(time.monotonic()-start,2),flush=True)
        cs=[]
        for rep,lines in enumerate(generated):
            c=independent_cohort(lines);assert c==load(f'{folder}/cohort_{rep}_statistics.json');a={g['group']:g for g in observed['groups']};b={g['group']:g for g in c['groups']};assert a.keys()==b.keys()
            for g in a:assert all(a[g][k]==b[g][k] for k in ('lines','words','glyphs','all_pairs'));groupchecks+=1
            cs.append(c)
        z=independent_comparison(observed,cs);stored=load(f'{folder}/summary.json');assert z=={k:stored[k] for k in z};flags.append(z['flag'])
    outcome='SAME_DIRECTION_MISMATCH_'+flags[0] if flags[0]==flags[1] and flags[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_MISMATCH';assert outcome==load('results/E1139/v1/summary.json')['outcome'];result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,completed_lines=completed,checkpoints=checkpoints,group_statistics_and_fixed_amount_opportunity_checks=groupchecks,max_relative_normalizer_residual=maxnorm,max_conditional_density_residual=maxdensity,max_direct_original_row_residual=maxraw,no_production_bridge_import=True,provided_N_and_K_only=True,complete_free_generation=False);save('results/E1139/audit.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
