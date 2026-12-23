"""Independent original-context count recursion, RNG masks and cohort accounting."""
import sys,time,json,random
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1136_inputs import load,gz,verify,sources,fold_sources,MODELS,VIEWS,seed
from tools.E1136_mask_oracle import ContextMaskOracle,GapMaskOracle
from tools.E1124_line_oracle import LineOracle
from tools.E1126_collision_oracle import independent_cohort,independent_comparison
from src.statistics.continuous_line import render
def main():
    start=time.monotonic();reg=load('data/metadata/E1136_preregistration.json')
    for p in ('data/metadata/E1136_preregistration.json','data/metadata/E1136_code_freeze.json','results/E1136/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;checkpoints=0;groupstats=0;maxdensity=0.;maxdirect=0.;outcomes={m:[] for m in MODELS};fixedchecks=0
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1136/v1/{view}';rows=sources(view);original=defaultdict(list)
        for r in rows:original[r['group']].append(''.join(render(r['stream'],r['cuts'])))
        observed=independent_cohort(original);assert observed==load(f'{folder}/observed.json');generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS}
        for fold in range(5):
            snapshot,source=fold_sources(view,fold,rows);law=LineOracle(snapshot);prepared={m:[] for m in MODELS}
            for r in source:
                q=r['provided_word_count']-1;prepared['GAP4_CUT'].append((r,GapMaskOracle(r['gap_probabilities'],q)));prepared['CONT_CUT'].append((r,ContextMaskOracle(snapshot,r['stream'],q,law=law)))
            for mi,model in enumerate(MODELS):
                for rep in range(39):
                    packet=gz(f'{folder}/{model}/fold{fold}/cohort_{rep}.json.gz');assert packet['provided_glyphs_and_word_counts'] and not packet['complete_free_generation'] and packet['seed']==seed(vi,mi,fold,rep);rng=random.Random(packet['seed']);assert len(packet['records'])==len(source)
                    for (r,oracle),stored in zip(prepared[model],packet['records']):
                        assert all(stored[k]==r[k] for k in ('source_index','locus','page','group','fold','n_gaps','provided_word_count')) and stored['provided_glyphs']==r['stream'] and stored['bindings']==r['bindings'];x=oracle.sample(rng);assert x['cuts']==stored['sampled_cuts'];mask=set(x['cuts']);line=''.join((' ' if i in mask else '')+u for i,u in enumerate(r['stream']));assert line==stored['line'] and line.replace(' ','')==''.join(r['stream']) and len(line.split(' '))==r['provided_word_count']
                        d=abs(x['conditional_log_probability']-stored['conditional_log_probability']);maxdensity=max(maxdensity,d);assert d<=1e-9
                        if model=='CONT_CUT':
                            dd=abs(oracle.direct(x['cuts'])-stored['conditional_log_probability']);maxdirect=max(maxdirect,dd);assert dd<=1e-9
                        assert stored['trace_residual']<=1e-9 and stored['max_transition_mass_residual']<=1e-10;generated[model][rep][r['group']].append(line);completed+=1
                        if completed%100==0:assert time.monotonic()<deadline,'900secondauditcap'
                    assert packet['rng_state_after']==json.loads(json.dumps(rng.getstate()));checkpoints+=1
                print('audit',view,model,fold,round(time.monotonic()-start,2),flush=True)
            for ps in prepared.values():
                for _,o in ps:o.suffix.cache_clear()
        summary=load(f'{folder}/summary.json')
        for model in MODELS:
            cs=[]
            for rep,lines in enumerate(generated[model]):
                c=independent_cohort(lines);assert c==load(f'{folder}/{model}/cohort_{rep}_statistics.json');a={g['group']:g for g in observed['groups']};b={g['group']:g for g in c['groups']};assert a.keys()==b.keys()
                for g in a:assert all(a[g][k]==b[g][k] for k in ('lines','words','glyphs','all_pairs'));fixedchecks+=1
                groupstats+=len(c['groups']);cs.append(c)
            z=independent_comparison(observed,cs);assert z==summary['models'][model];outcomes[model].append(z['flag'])
    expected={m:'SAME_DIRECTION_MISMATCH_'+fs[0] if fs[0]==fs[1] and fs[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_MISMATCH' for m,fs in outcomes.items()};assert expected==load('results/E1136/v1/summary.json')['model_results']
    result=dict(audit='PASS',outcomes=expected,seconds=time.monotonic()-start,completed_lines=completed,checkpoints=checkpoints,group_statistics=groupstats,exact_group_glyph_count_opportunity_checks=fixedchecks,max_independent_density_residual=maxdensity,max_direct_CONT_residual=maxdirect,provided_glyphs_and_word_counts=True,complete_free_generation=False,no_production_bridge_import=True)
    with (R/'results/E1136/audit.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
