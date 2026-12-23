from pathlib import Path
from datetime import datetime,timezone
import sys,time,json,collections
sys.path.insert(0,str(Path.cwd()))
from src.statistics.exact_char_prior import ExactCharPrior
from src.statistics.finite_prior_reader import rank_source_rows
from src.statistics.answer_count_projection import project_string
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','prediction_code_freeze','model_output_freeze']:verify_bindings(load('data/metadata/E684_'+n+'.json')['bindings'])
cfg=load('data/metadata/E684_preregistration.json');data=load('results/E684/v1/MODELS/frozen_count_models.json');priors={name:ExactCharPrior(model) for name,model in data.items()};sources=read('results/E683/v1/SOURCE/all_body_line_lattices.jsonl.gz');roles=load('results/E684/v1/TRAIN_INPUT/all_source_row_roles.json');assert len(sources)==len(roles)==1769
for source in sources:
    if source['lattice']['any_reachable_unknown']:continue
    for layer in source['lattice']['layers']:
        for arc in layer['arcs']:
            for name,prior in priors.items():assert set(project_string(arc['output'],cfg['answer_view']))<=set(prior.alphabet)
out=Path('results/E684/v1/PREDICTIONS');out.mkdir(exist_ok=False);start=time.monotonic();counts={name:collections.Counter() for name in priors};finished=0;singletons=0
def stop():return Path(cfg['stop_marker']).exists() or time.monotonic()-start>cfg['phase_seconds']
with (out/'all_model_predictions.jsonl').open('x',encoding='utf8',newline='\n') as journal:
    for row in rank_source_rows(sources,priors,stop):
        i=row['row_index'];assert i==finished and row['parent_pair']==roles[i]['parent_pair'];row['model_role']=roles[i]['model_role'];row['conditional_relation_role']='CONDITIONAL_PUBLISHED_BLACK_CAPTION_INSTRUCTION_RELATION'
        for name,result in row['prior_predictions'].items():
            counts[name][result['status']]+=1
            if sources[i]['source_projected_summary']['projected_uniqueness']=='SINGLETON':assert result['status']=='UNIQUE_PRIOR_TOP' and result['top_projected_strings']==sources[i]['source_projected_summary']['witness_projected_strings']
        singletons+=int(sources[i]['source_projected_summary']['projected_uniqueness']=='SINGLETON');journal.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');journal.flush();finished+=1
        if journal.tell()>cfg['max_artifact_bytes']:raise RuntimeError('Registered artifact budget reached; journal preserved')
        if finished%100==0:print(dict(completed_joint_rows=finished,seconds=time.monotonic()-start),flush=True)
complete=finished==len(sources);summary=dict(status='COMPLETE' if complete else 'CENSORED',created_utc=datetime.now(timezone.utc).isoformat(),completed_joint_model_rows=finished,total_source_rows=1769,unprocessed_source_row_indices=list(range(finished,1769)),status_counts={k:dict(v) for k,v in counts.items()},baseline_singletons_preserved=singletons,seconds=time.monotonic()-start,model_sha256=sha('results/E684/v1/MODELS/frozen_count_models.json'),no_probe_target_values_opened=True,checkpoint_plan='Flushed complete joint-model JSONLrecord after everysource line',source_only_predictions_not_key_recovery=True);dump(out/'summary.json',summary);print(summary)
