from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
names=['E886_io.py','E886_worker.py','run_E886.py','run_E886_final.py','issue_E886_launch_permit.py','prepare_E886_reading.py','record_E886_reading.py','E886_verify.py']
for old in names:
 s=(R/'tools'/old).read_text(encoding='utf8').replace('E886','E891');new=old.replace('E886','E891')
 if new=='E891_worker.py':s=s.replace("documents['headers'],documents['refusal']","documents['producer'],documents['reference']")
 if new=='E891_verify.py':
  begin=s.index(" projection=p['projection'];");end=s.index('\n return dict',begin);s=s[:begin]+" projection=p['projection'];g['bounded_failure_pair']=projection is not None and len(projection['workers'])==2 and projection['exact_failing_line_or_root_cause']=='UNESTABLISHED'"+s[end:];s=s.replace('RETAINED_REDIRECT_REFUSAL_DIAGNOSIS_AGREES','RETAINED_FAILURE_METADATA_DIAGNOSIS_AGREES').replace('RETAINED_METADATA_ONLY_NO_HOST_OR_ACQUISITION_ADMISSION','ROOT_CAUSE_AND_INTERMEDIATE_RASTER_EXTENT_UNESTABLISHED').replace('NO_WEIGHTS_DESERIALIZATION_MODEL_CONTROL_NATIVE_OR_HOLDOUT_USE','NO_CONTROL_MODEL_NATIVE_OR_TRANSLATION_ADMISSION').replace('prediction_independent_named_refusal_agrees=positive','prediction_independent_failure_metadata_agrees=positive,prediction_exact_stage_types=None if not evaluation or not evaluation[\'projection\'] else evaluation[\'projection\'][\'prediction_exact_stage_types\']')
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E891 fixed retained metadata support built; no selected-field source interpretation')
