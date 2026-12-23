from pathlib import Path
from fractions import Fraction
from collections import Counter
import sys,json
sys.path.insert(0,str(Path.cwd()))
from src.statistics.distinct_language_mass import edit_distance,meets_threshold
from src.statistics.exact_char_prior import ExactCharPrior,read_fraction,fraction_record
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','source_output_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E685_'+n+'.json')['bindings'])
cfg=load('data/metadata/E685_preregistration.json');massrows=[json.loads(s) for s in Path('results/E685/v1/SOURCE_MASS/all_model_masses.jsonl').read_text(encoding='utf8').splitlines()];masses={(r['row_index'],r['model_id']):r for r in massrows};assert len(masses)==len(massrows);base=read('results/E684/v1/EVALUATION/all_prediction_evaluations.jsonl.gz');pred=[json.loads(s) for s in Path('results/E684/v1/PREDICTIONS/all_model_predictions.jsonl').read_text(encoding='utf8').splitlines()];priors={n:ExactCharPrior(m) for n,m in load('results/E684/v1/MODELS/frozen_count_models.json').items()};groups=['MODEL_TRAIN_EARLIER_ANSWER','MODEL_PROBE_LATER_PAGES','ALL_DEVELOPMENT'];thresholds=cfg['thresholds'];tables={g:{n:{str(a)+'/'+str(b):Counter() for a,b in thresholds} for n in priors} for g in groups};errors={g:{n:Counter() for n in priors} for g in groups};strata={g:{n:{} for n in priors} for g in groups};rows=[]
for i,(e,p) in enumerate(zip(base,pred,strict=True)):
    target=e['projected_reference'];group=e['model_role'];assert e['row_index']==p['row_index']==i
    for name,prior in priors.items():
        mr=masses.get((i,name));status='UNPROCESSED_PHASE_CENSOR' if mr is None else mr['mass_result']['status'];prediction=p['prior_predictions'][name];outcome=e['model_results'][name]['evaluation_outcome'];confidence=None;dist=None;target_preference=None;accepted={}
        if status=='COMPLETE':
            mass=read_fraction(mr['mass_result']['mass']);confidence=read_fraction(mr['conditional_top_preference']);assert confidence==read_fraction(prediction['best_score'])/mass
            if e['model_results'][name]['reference_in_supplied_relation']:target_preference=fraction_record(prior.score(target)/mass)
            if prediction['status']=='UNIQUE_PRIOR_TOP':dist=edit_distance(prediction['top_projected_strings'][0],target)
        stratum=mr['source_projected_uniqueness'] if mr else 'UNPROCESSED'
        for g in [group,'ALL_DEVELOPMENT']:
            c=errors[g][name];c['all_rows']+=1;c['all_reference_characters']+=len(target)
            if dist is not None:c['computed_unique_rows']+=1;c['computed_unique_reference_characters']+=len(target);c['edit_distance']+=dist;c['exact_lines']+=int(dist==0)
            else:c['unscored_rows']+=1;c['unscored_reference_characters']+=len(target)
            sc=strata[g][name].setdefault(str(stratum),Counter());sc['rows']+=1;sc[outcome]+=1
        for a,b in thresholds:
            label=str(a)+'/'+str(b)
            if status=='ABSTAIN_PARTIAL':category='SOURCE_ABSTAIN'
            elif status!='COMPLETE':category='COMPUTATIONAL_CENSOR'
            elif prediction['status']!='UNIQUE_PRIOR_TOP':category='TOP_TIE'
            elif meets_threshold(read_fraction(prediction['best_score']),mass,a,b):category='ACCEPT_EXACT' if outcome=='UNIQUE_EXACT' else 'ACCEPT_WRONG'
            else:category='BELOW_THRESHOLD'
            accepted[label]=category
            for g in [group,'ALL_DEVELOPMENT']:tables[g][name][label][category]+=1
        rows.append(dict(row_index=i,parent_pair=e['parent_pair'],model_id=name,model_role=group,mass_status=status,source_projected_uniqueness=stratum,baseline_outcome=outcome,conditional_top_preference=None if confidence is None else fraction_record(confidence),reference_conditional_preference=target_preference,unit_cost_edit_distance=dist,reference_characters=len(target),threshold_outcomes=accepted))
out=Path('results/E685/v1/EVALUATION');out.mkdir(exist_ok=False);savegz(out/'all_model_diagnostics.jsonl.gz',rows)
summary=dict(all_complete=True,model_records=len(rows),source_mass_summary=load('results/E685/v1/SOURCE_MASS/summary.json'),threshold_counts={g:{n:{t:dict(c) for t,c in tt.items()} for n,tt in mm.items()} for g,mm in tables.items()},character_error_counts={g:{n:dict(c) for n,c in mm.items()} for g,mm in errors.items()},source_uniqueness_strata={g:{n:{s:dict(c) for s,c in ss.items()} for n,ss in mm.items()} for g,mm in strata.items()},thresholds_not_tuned=True,not_calibrated_truth_probability=True,post_E684_exploratory_development=True);dump(out/'summary.json',summary);print(dict(model_records=len(rows),probe_errors=summary['character_error_counts']['MODEL_PROBE_LATER_PAGES'],probe_thresholds=summary['threshold_counts']['MODEL_PROBE_LATER_PAGES']))
