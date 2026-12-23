import json
from tools.E865_reader import record
from tools.E893_reader import text as original_text
def text(a):
 r=a['producer_record'];p=None if r is None else r['value'];e=a['evaluation'];v={k:a[k]for k in ['P0','P1','P2','P3','technical_ready','prediction_RAW4_MASKED4_all_unique_correct']};v['separate_retained_evaluation_original_E893_NOT_READY_unchanged']=True;v['no_new_model_inference']=True;v['evaluation_gates']=None if e is None else e['gates'];v['cross_evaluator_maxabs']=None if e is None else e['cross_evaluator_maxabs']
 if p and p['evaluation_complete']:
  v['only_declared_schema_additions']=p['only_declared_additions'];v['BPE_definition']=p['BPE_definition'];v['completed_schema_semantic_SHA256']=p['completed_configuration_semantic_SHA256'];v['alternate_checks']=[{k:c[k]for k in ['valid','maxabs','primary_decisions_agree']}for c in p['alternate']]
  core=p['baseline'];adapt=dict(P0=a['P0'],P1=a['P1'],P2=a['P2'],P3=a['P3'],technical_ready=a['technical_ready'],prediction_RAW4_MASKED4_all_unique_correct=a['prediction_RAW4_MASKED4_all_unique_correct'],evaluation=core,producer_record=p['model_views'][0],reference_record=p['model_views'][1]);v['original_model_outputs_scored_under_unchanged_criterion']=json.loads(original_text(adapt))
 else:v['bounded_diagnostic']='RETAINED_EVALUATION_NOT_COMPLETE'
 v['limits']='Reused E893 model outputs and same four already-exposed same-book source attributions; no new independent corpus or model execution. Configuration completion is from earlier frozen protocol/BPE, not a score-derived choice. Diagnostic conditions cannot rescue primary. Shared model/runtime/OS/Pillow/backend, uncertain taxonomy/pretraining/plate364 fidelity. No general accuracy, native plant/crib/language/key/translation or holdout admission.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii()or len(s)>16000:raise ValueError('E895_SUMMARY_CAP_BEFORE_DISPLAY')
 return s
