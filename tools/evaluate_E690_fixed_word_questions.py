from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','source_input_freeze','source_output_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E690_'+n+'.json')['bindings'])
cfg=load('data/metadata/E690_preregistration.json');assert load('results/E690/v1/ANALYSIS/summary.json')['status']=='COMPLETE';counts=load('results/E690/v1/ANALYSIS/source_feature_counts.json');rolemap={r['role_question_id']:r for r in load('results/E690/v1/INPUT/frozen_role_feature_mapping.json')};words=load('results/E690/v1/INPUT/frozen_medical_word_questions.json');old={r['word_question']['word_question_id']:r for r in load('results/E689/v1/ANALYSIS/all_word_unions.json')};targets=load('results/E689/v1/INPUT/all_targets_copy.json');results=[];group_counts={}
for w in words:
    outcomes={}
    for stratum in cfg['strata']:
        roles=[]
        for i in w['role_question_ids']:
            r=rolemap[i];features=[f for f in r['feature_ids'] if counts[str(f)].get(stratum,0)>0]
            if features:roles.append(dict(role_question_id=i,supported_feature_ids=features))
        outcomes[stratum]=dict(status='FEATURE_SUPPORT_EXISTS' if roles else 'NO_SOURCE_FEATURE_SUPPORT',supporting_roles=roles)
    baseline=bool(old[w['word_question_id']]['result']['neighbor_source_row_ids']);assert (outcomes['WHOLE_WORD']['status']=='FEATURE_SUPPORT_EXISTS')==baseline;t=targets[w['target_index']];key=(t['cohort'],t['source_id'],t['representation'],w['L']);group_counts.setdefault(key,{s:[] for s in cfg['strata']})
    for s in cfg['strata']:group_counts[key][s].append(outcomes[s]['status']=='FEATURE_SUPPORT_EXISTS')
    results.append(dict(word_question=w,target=t,outcomes=outcomes,whole_word_matches_E689_baseline=True))
cells=[]
for key,table in sorted(group_counts.items()):cells.append(dict(cohort=key[0],source_id=key[1],representation=key[2],L=key[3],strata={s:dict(all_repeated_type_features_supported=all(values),supported_types=sum(values),retained_types=len(values)) for s,values in table.items()}))
out=Path('results/E690/v1/EVALUATION');out.mkdir(exist_ok=False);dump(out/'all_fixed_medical_word_outcomes.json',results);dump(out/'all_group_stratum_outcomes.json',cells);dump(out/'summary.json',dict(all_complete=True,word_questions=len(words),group_bound_cells=len(cells),whole_word_baseline_all_equal=True,strata_support_counts={s:sum(r['outcomes'][s]['status']=='FEATURE_SUPPORT_EXISTS' for r in results) for s in cfg['strata']},group_cells_all_types_supported={s:sum(c['strata'][s]['all_repeated_type_features_supported'] for c in cells) for s in cfg['strata']},source_boundary_sensitivity_not_native_reading=True));print(load(out/'summary.json'))
