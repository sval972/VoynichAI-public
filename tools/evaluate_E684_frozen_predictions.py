from pathlib import Path
import sys,json,collections
sys.path.insert(0,str(Path.cwd()))
from src.statistics.exact_char_prior import ExactCharPrior,read_fraction,fraction_record
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','model_output_freeze','prediction_output_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E684_'+n+'.json')['bindings'])
assert load('results/E684/v1/PREDICTIONS/summary.json')['status']=='COMPLETE';cfg=load('data/metadata/E684_preregistration.json');data=load('results/E684/v1/MODELS/frozen_count_models.json');priors={name:ExactCharPrior(m) for name,m in data.items()};roles=load('results/E684/v1/TRAIN_INPUT/all_source_row_roles.json');targets=read('results/E675/v1/INPUT/all_body_pair_count_ledger.jsonl.gz');oracle=read('results/E683/v1/EVALUATION/all_target_comparisons.jsonl.gz');predictions=[json.loads(s) for s in Path('results/E684/v1/PREDICTIONS/all_model_predictions.jsonl').read_text(encoding='utf8').splitlines()];assert len(targets)==len(oracle)==len(roles)==len(predictions)==1769;counts={g:{m:collections.Counter() for m in priors} for g in ['MODEL_TRAIN_EARLIER_ANSWER','MODEL_PROBE_LATER_PAGES','ALL_DEVELOPMENT']};denominators=collections.Counter();outside=collections.Counter();paired={g:collections.Counter() for g in counts};rows=[]
for i,(prediction,role,answer,source_oracle) in enumerate(zip(predictions,roles,targets,oracle,strict=True)):
    assert prediction['row_index']==role['row_index']==answer['row_index']==source_oracle['row_index']==i and prediction['parent_pair']==role['parent_pair']==answer['parent_pair']==source_oracle['parent_pair'];assert prediction['model_role']==role['model_role'];text=answer['answer_views'][cfg['answer_view']]['projected_text'];relation=source_oracle['result']['status'];group=role['model_role'];denominators[group]+=1;denominators['ALL_DEVELOPMENT']+=1;outside[group]+=int(relation=='SUPPLIED_LITERAL_RELATION_MISMATCH');outside['ALL_DEVELOPMENT']+=int(relation=='SUPPLIED_LITERAL_RELATION_MISMATCH');results={}
    for name,p in prediction['prior_predictions'].items():
        refscore=None
        if p['status']=='ABSTAIN_PARTIAL':outcome='ABSTAIN_PARTIAL';assert relation=='ABSTAIN_PARTIAL'
        else:
            refscore=priors[name].score(text)
            if p['status']=='UNIQUE_PRIOR_TOP':outcome='UNIQUE_EXACT' if p['top_projected_strings'][0]==text else 'UNIQUE_WRONG'
            else:
                assert p['status']=='AMBIGUOUS_PRIOR_TOP';is_top=relation=='SUPPLIED_LITERAL_RELATION_COMPATIBLE' and refscore==read_fraction(p['best_score']);outcome='TIE_WITH_TARGET' if is_top else 'TIE_WITHOUT_TARGET'
        counts[group][name][outcome]+=1;counts['ALL_DEVELOPMENT'][name][outcome]+=1;results[name]=dict(evaluation_outcome=outcome,prediction_status=p['status'],reference_score=None if refscore is None else fraction_record(refscore),reference_in_supplied_relation=relation=='SUPPLIED_LITERAL_RELATION_COMPATIBLE' if relation!='ABSTAIN_PARTIAL' else None,tie_truth_membership_uses_exact_feasibility_and_score=True)
    transition=results['U0']['evaluation_outcome']+' -> '+results['M2']['evaluation_outcome'];paired[group][transition]+=1;paired['ALL_DEVELOPMENT'][transition]+=1;rows.append(dict(row_index=i,parent_pair=answer['parent_pair'],model_role=group,projected_reference=text,source_relation_outcome=relation,model_results=results))
out=Path('results/E684/v1/EVALUATION');out.mkdir(exist_ok=False);savegz(out/'all_prediction_evaluations.jsonl.gz',rows);summary=dict(all_complete=True,denominators=dict(denominators),outcome_counts={g:{m:dict(c) for m,c in ms.items()} for g,ms in counts.items()},reference_outside_relation_by_group=dict(outside),paired_U0_to_M2_outcomes={g:dict(c) for g,c in paired.items()},no_model_hyperparameter_or_source_rule_selected_after_probe=True,whole_work_development_not_blind=True);dump(out/'summary.json',summary);print(summary)
