from pathlib import Path
from datetime import datetime,timezone
import sys,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from src.statistics.distinct_language_mass import distinct_language_mass
from src.statistics.exact_char_prior import ExactCharPrior,read_fraction,fraction_record
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze']:verify_bindings(load('data/metadata/E685_'+n+'.json')['bindings'])
cfg=load('data/metadata/E685_preregistration.json');sources=read('results/E683/v1/SOURCE/all_body_line_lattices.jsonl.gz');models=load('results/E684/v1/MODELS/frozen_count_models.json');priors={n:ExactCharPrior(m) for n,m in models.items()};roles=load('results/E684/v1/TRAIN_INPUT/all_source_row_roles.json');pred=[json.loads(s) for s in Path('results/E684/v1/PREDICTIONS/all_model_predictions.jsonl').read_text(encoding='utf8').splitlines()];out=Path('results/E685/v1/SOURCE_MASS');out.mkdir(exist_ok=False);start=time.monotonic();count=0;counts=collections.Counter();stopped=None;max_states=0
with (out/'all_model_masses.jsonl').open('x',encoding='utf8',newline='\n') as handle:
    for i,s in enumerate(sources):
        for name,prior in priors.items():
            if Path(cfg['stop_marker']).exists():stopped='STOP_MARKER';break
            if time.monotonic()-start>=cfg['phase_seconds']:stopped='PHASE_TIME_LIMIT';break
            result=distinct_language_mass(s['lattice'],prior,cfg['max_product_states']);p=pred[i]['prior_predictions'][name];top=confidence=None
            if result['status']=='COMPLETE':
                mass=read_fraction(result['mass']);top=read_fraction(p['best_score']);assert 0<top<=mass;confidence=fraction_record(top/mass)
                if s['source_projected_summary']['projected_uniqueness']=='SINGLETON':assert top==mass and result['distinct_strings']==1
            else:assert result['status']=='CENSORED_STATE_LIMIT' or p['status']=='ABSTAIN_PARTIAL'
            record=dict(row_index=i,parent_pair=s['parent_pair'],model_id=name,model_role=roles[i]['model_role'],source_projected_uniqueness=s['source_projected_summary']['projected_uniqueness'],mass_result=result,top_score=None if top is None else fraction_record(top),conditional_top_preference=confidence,not_calibrated_probability_of_historical_truth=True)
            handle.write(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n');handle.flush();count+=1;counts[result['status']]+=1;max_states=max(max_states,result['product_states'])
            if handle.tell()>cfg['max_artifact_bytes']:stopped='ARTIFACT_BUDGET';break
        if stopped:break
        if (i+1)%400==0:print(dict(completed_source_rows=i+1,model_records=count),flush=True)
dump(out/'summary.json',dict(status='COMPLETE' if stopped is None else 'CENSORED',stop_reason=stopped,completed_model_records=count,expected_model_records=2*len(sources),unprocessed_model_records=2*len(sources)-count,status_counts=dict(counts),maximum_product_states=max_states,seconds=time.monotonic()-start,reference_text_not_loaded=True,models_and_predictions_unchanged=True,utc=datetime.now(timezone.utc).isoformat()));print(load(out/'summary.json'))
