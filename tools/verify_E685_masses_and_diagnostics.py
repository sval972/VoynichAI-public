from pathlib import Path
from fractions import Fraction
from collections import Counter
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.E685_residual_language_oracle import mass_oracle,distance_oracle
from tools.E684_reverse_prior_oracle import ReversePriorOracle
from tools.E684_independent_prior import score,fraction,expected_model
from tools.E678_independent_supplied import oracle
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in Path('data/metadata').glob('E685*.json'):
    d=load(p)
    if 'bindings' in d:verify_bindings(d['bindings'])
for tag in ['E685_DISTINCT_MASS_QUALIFICATION','E685_DISTINCT_SOURCE_MASS','E685_FIXED_THRESHOLD_DIAGNOSTICS']:check_guard(tag)
qrows=read('results/E685/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(qrows)==1024;paths=0
for q in qrows:
    brute=oracle(q['codes'],q['key']);paths+=len(brute['paths']);assert q['exhaustive_paths']==len(brute['paths'])
    for mr in q['models']:
        m=mr['model'];assert m==expected_model(q['training_strings'],m['order'],'abkx');result=mr['result'];mass,n=mass_oracle(q['lattice'],ReversePriorOracle(m))
        if brute['partial']:assert mass is None and result['status']=='ABSTAIN_PARTIAL'
        else:
            assert mass==sum((score(m,s) for s in brute['strings']),Fraction(0))==fraction(result['mass'])
            assert n==len(brute['strings'])==result['distinct_strings'] and result['status']=='COMPLETE'
        assert mr['distance']==distance_oracle(*mr['edit_question'])
print(dict(qualification_questions=2048,exhaustive_paths=paths),flush=True)
cfg=load('data/metadata/E685_preregistration.json');sources=read('results/E683/v1/SOURCE/all_body_line_lattices.jsonl.gz');mrows=[json.loads(s) for s in Path('results/E685/v1/SOURCE_MASS/all_model_masses.jsonl').read_text(encoding='utf8').splitlines()];masses={(r['row_index'],r['model_id']):r for r in mrows};diag=read('results/E685/v1/EVALUATION/all_model_diagnostics.jsonl.gz');diags={(r['row_index'],r['model_id']):r for r in diag};base=read('results/E684/v1/EVALUATION/all_prediction_evaluations.jsonl.gz');pred=[json.loads(s) for s in Path('results/E684/v1/PREDICTIONS/all_model_predictions.jsonl').read_text(encoding='utf8').splitlines()];models=load('results/E684/v1/MODELS/frozen_count_models.json');priors={n:ReversePriorOracle(m) for n,m in models.items()};groups=['MODEL_TRAIN_EARLIER_ANSWER','MODEL_PROBE_LATER_PAGES','ALL_DEVELOPMENT'];tables={g:{n:{str(a)+'/'+str(b):Counter() for a,b in cfg['thresholds']} for n in models} for g in groups};errors={g:{n:Counter() for n in models} for g in groups};strata={g:{n:{} for n in models} for g in groups};threshold_strata={g:{n:{} for n in models} for g in groups};badledger=[];complete=partial=0
assert len(mrows)==len(masses)==len(diag)==len(diags)==3538
for i,s in enumerate(sources):
    for name,prior in priors.items():
        mr=masses[i,name];d=diags[i,name];e=base[i];p=pred[i]['prior_predictions'][name];group=e['model_role'];target=e['projected_reference'];outcome=e['model_results'][name]['evaluation_outcome'];r=mr['mass_result'];mass,n=mass_oracle(s['lattice'],prior,cfg['max_product_states']);dist=confidence=target_pref=None;stratum=s['source_projected_summary']['projected_uniqueness'];assert mr['parent_pair']==d['parent_pair']==s['parent_pair'] and d['baseline_outcome']==outcome and mr['model_role']==d['model_role']==group
        if mass is None:
            partial+=1;assert r['status']==d['mass_status']=='ABSTAIN_PARTIAL' and mr['conditional_top_preference'] is None
        else:
            complete+=1;assert r['status']==d['mass_status']=='COMPLETE';assert mass==fraction(r['mass']) and n==r['distinct_strings'];top=fraction(p['best_score']);confidence=top/mass;assert 0<confidence<=1 and fraction(mr['top_score'])==top and fraction(mr['conditional_top_preference'])==confidence
            if stratum=='SINGLETON':assert confidence==1 and n==1
            if e['model_results'][name]['reference_in_supplied_relation']:target_pref=prior.score(target)/mass;assert 0<target_pref<=1
            assert p['status']=='UNIQUE_PRIOR_TOP';dist=distance_oracle(p['top_projected_strings'][0],target)
            if outcome=='UNIQUE_WRONG' and confidence>=Fraction(99,100):badledger.append(dict(row_index=i,parent_pair=s['parent_pair'],model_id=name,model_role=group,conditional_top_preference=mr['conditional_top_preference'],prediction=p['top_projected_strings'][0],reference=target,edit_distance=dist,source_relation_outcome=e['source_relation_outcome'],source_projected_uniqueness=stratum,distinct_strings=n))
        assert d['unit_cost_edit_distance']==dist and d['reference_characters']==len(target) and d['source_projected_uniqueness']==stratum
        assert (None if d['conditional_top_preference'] is None else fraction(d['conditional_top_preference']))==confidence
        assert (None if d['reference_conditional_preference'] is None else fraction(d['reference_conditional_preference']))==target_pref
        for g in [group,'ALL_DEVELOPMENT']:
            c=errors[g][name];c['all_rows']+=1;c['all_reference_characters']+=len(target)
            if dist is None:c['unscored_rows']+=1;c['unscored_reference_characters']+=len(target)
            else:c['computed_unique_rows']+=1;c['computed_unique_reference_characters']+=len(target);c['edit_distance']+=dist;c['exact_lines']+=int(dist==0)
            sc=strata[g][name].setdefault(str(stratum),Counter());sc['rows']+=1;sc[outcome]+=1
        for a,b in cfg['thresholds']:
            label=str(a)+'/'+str(b)
            if mass is None:category='SOURCE_ABSTAIN'
            elif confidence>=Fraction(a,b):category='ACCEPT_EXACT' if dist==0 else 'ACCEPT_WRONG'
            else:category='BELOW_THRESHOLD'
            assert d['threshold_outcomes'][label]==category
            for g in [group,'ALL_DEVELOPMENT']:
                tables[g][name][label][category]+=1
                sc=threshold_strata[g][name].setdefault(label,{}).setdefault(str(stratum),Counter());sc[category]+=1
    if (i+1)%400==0:print(dict(audited_source_rows=i+1),flush=True)
summary=load('results/E685/v1/EVALUATION/summary.json');assert summary['threshold_counts']=={g:{n:{t:dict(c) for t,c in tt.items()} for n,tt in mm.items()} for g,mm in tables.items()};assert summary['character_error_counts']=={g:{n:dict(c) for n,c in mm.items()} for g,mm in errors.items()};assert summary['source_uniqueness_strata']=={g:{n:{s:dict(c) for s,c in ss.items()} for n,ss in mm.items()} for g,mm in strata.items()};assert complete==1918 and partial==1620 and paths==6363
dump(Path('results/E685/v1/high_preference_wrong_ledger.json'),badledger)
dump(Path('results/E685/v1/threshold_source_strata.json'),{g:{n:{t:{s:dict(c) for s,c in ss.items()} for t,ss in tt.items()} for n,tt in mm.items()} for g,mm in threshold_strata.items()})
audit=dict(all_complete=True,qualification_model_questions=2048,exhaustive_paths=paths,actual_model_questions=3538,complete_mass_checks=complete,partial_checks=partial,all_thresholds_and_character_distances_recomputed=True,source_only_singleton_confidence_one=True,high_preference_wrong_rows=len(badledger),independent_original_lattice_residual_union=True,no_producer_mass_decoder_or_distance_import=True,independence_limit='Shares frozen lattice/letter projection and independently audited E684 count model; distinct residual construction, exact weights and distance implementation.')
dump(Path('results/E685/v1/independent_audit.json'),audit);print(audit)
