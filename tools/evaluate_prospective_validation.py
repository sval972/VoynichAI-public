from pathlib import Path
from datetime import datetime,timezone
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from src.corpus.atomic_units import UnitMap
from src.statistics.prospective_boundary import selected_loci,frame,score,summaries,categories,folio_summary,cells
def evaluate():
 reg=load('data/metadata/E128_preregistration.json');lock=load(reg['lock']);assert sha(reg['lock'])==reg['lock_sha256'];assert sha(reg['scientific_protocol'])==reg['scientific_protocol_sha256']
 for p,h in {**lock['input_hashes'],**lock['code_hashes']}.items():assert sha(p)==h
 for m in lock['models'].values():assert sha(m['model'])==m['model_sha256'] and sha(m['training'])==m['training_sha256']
 R=Path('results/E128/v1');assert not R.exists();R.mkdir(parents=True);start=dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E128_preregistration.json'),lock_sha256=sha(reg['lock']),first_scientific_validation_evaluation=True,selected_groups=lock['allowed_validation_groups'],excluded_named_groups=lock['excluded_named_validation_groups'],final_test_used=False,Arabic_reserved_used=False);dump(R/'started.json',start)
 roles=load('data/metadata/folio_split.json');assert all(roles[g]['split']=='validation' for g in lock['allowed_validation_groups']);assert not set(lock['allowed_validation_groups'])&set(lock['excluded_named_validation_groups']);summary={}
 source_files={'IT':'data/raw/transcriptions/IT2a-n.txt','ZL':'data/raw/transcriptions/ZL3b-n.txt'}
 try:
  for source in ['IT','ZL']:
   rawpath=source_files[source];rows,headers=selected_loci(Path(rawpath).read_text(encoding='utf-8-sig'),source,sha(rawpath),lock['allowed_validation_pages'],roles);assert all(r['split']=='validation' and r['folio_group'] in lock['allowed_validation_groups'] for r in rows)
   dest=R/source;dest.mkdir();savegz(dest/'selected_loci.jsonl.gz',rows);dump(dest/'headers.json',headers)
   mapper=UnitMap.read('data/raw/E008_sources/'+('STA-EvaT_def.bit' if source=='IT' else 'STA-Eva_def.bit'))
   for unit in ['EVA','STA']:
    config=source+'_'+unit;d=R/config;d.mkdir();pool,elig,support,fingerprint=frame(rows,unit,mapper);savegz(d/'pool.jsonl.gz',pool);savegz(d/'eligibility.jsonl.gz',elig);dump(d/'support.json',dict(support=support,fingerprint=fingerprint))
    ready=len(pool)>=reg['readiness']['windows'] and len({w['group_id'] for w in pool})>=reg['readiness']['physical_groups']
    if not ready:
     summary[config]=dict(readiness=False,support=support,prediction_supported=False);dump(d/'summary.json',summary[config]);continue
    predictions=score(pool,load(lock['models'][config]['model']));savegz(d/'predictions.jsonl.gz',predictions)
    ss=dict(readiness=True,support=support,scores=summaries(predictions),folios=folio_summary(predictions,config,reg['bootstrap_replicates']),Currier=categories(predictions,'Currier'),I=categories(predictions,'I'),contexts=categories(predictions,'context'),joint_cells=cells(predictions),unknown_targets=sum(not r['known_target'] for r in predictions),unseen_support={k:sum(r[k] for r in predictions) for k in ['unseen_control','unseen_edge_context','unseen_ending','unseen_binary_context']})
    ss['prediction_supported']=ss['scores']['ALL']['gains']['CTX_minus_QY']>0;dump(d/'summary.json',ss);summary[config]=ss;print(config,'targets',len(predictions),'CTX-QY',ss['scores']['ALL']['gains']['CTX_minus_QY'],flush=True)
  dump(R/'summary.json',summary);dump(R/'decision.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),prediction_pass=len(summary)==4 and all(s['readiness'] and s['prediction_supported'] for s in summary.values()),all_configs_ready=len(summary)==4 and all(s['readiness'] for s in summary.values()),scientific_scope='Prospective project validation of fixed predictive diagnostic; dependent views, no language/cause/translation claim',final_test_used=False,Arabic_reserved_used=False,no_model_change=True))
  dump(R/'exposure.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),allowed_validation_groups=lock['allowed_validation_groups'],allowed_validation_pages=lock['allowed_validation_pages'],source_witnesses=['IT','ZL'],semantic_decoding=False,source_filter_before_feature_parsing=True,main_validation_now_exposed=True,final_test_used=False,Arabic_reserved_used=False,unlocated_public_exposure_remains_unresolved=True))
 except Exception as e:
  dump(R/'failure.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),error_type=type(e).__name__,error=str(e),scientific_choices_unchanged=True,validation_scope=lock['allowed_validation_groups']));raise
if __name__=='__main__':evaluate()

