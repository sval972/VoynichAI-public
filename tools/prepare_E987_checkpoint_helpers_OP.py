from pathlib import Path
import sys,ast,runpy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/checkpoint_selected_scopes_target1_v28_stream.py').read_text(encoding='utf8')
start=s.index('def public_example_status(');end=s.index('\ndef run(',start)
s=s[:start]+'''def public_example_status(exposures):
 observed=False;unknown=False
 for e in exposures:
  flag=e.get('public_native_or_protected_quarantine',False)
  if flag is not True and flag is not False and flag is not None:raise ValueError('quarantine flag must be tri-state')
  if e.get('native_example_membership')in ['NOT_VERIFIED_CONSERVATIVE_CODE_QUARANTINE','NOT_VERIFIED']or flag is None:unknown=True
  elif flag is True:observed=True
 return True if observed else None if unknown else False
'''+s[end:]
needle="  if selected_scope=='E985':\n"
assert needle in s;s=s.replace(needle,"  if selected_scope=='E987':\n   local_only.update(read('data/metadata/E987_local_source_binding_note.json')['local_source_bindings']);assert not(R/'results/E987/v1/qualification.json').exists();assert read('logs/storage_resume_2026_10_03/OP_E987_qualification_v1_guard.json')['worker_returncode']!=0\n"+needle)
s=s.replace("x=dict(fresh_local_only_raw_binding_checks=local_only,","x=dict(fresh_conservative_source_quarantine_scopes=[scope for scope in scopes if read(f'data/metadata/{scope}_exposure_log.json').get('whole_candidates_conservatively_quarantined')],fresh_local_only_raw_binding_checks=local_only,")
ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v29_stream.py').open('x',encoding='utf8',newline='\n').write(s)
s=(R/'tools/checkpoint_next_closed_scope_OP_v15.py').read_text(encoding='utf8').replace('checkpoint_selected_scopes_target1_v28_stream','checkpoint_selected_scopes_target1_v29_stream').replace(".replace('helperv27','helperv28',1)",".replace('helperv27','helperv29',1).replace('helperv28','helperv29',1)")
ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v16.py').open('x',encoding='utf8',newline='\n').write(s)
namespace=runpy.run_path(str(R/'tools/checkpoint_selected_scopes_target1_v29_stream.py'));fn=namespace['public_example_status']
cases=[([],False),([{}],False),([dict(public_native_or_protected_quarantine=False)],False),([dict(public_native_or_protected_quarantine=True)],True),([dict(public_native_or_protected_quarantine=True,native_example_membership='NOT_VERIFIED_CONSERVATIVE_CODE_QUARANTINE')],None),([dict(public_native_or_protected_quarantine=None,native_example_membership='NOT_VERIFIED')],None),([dict(public_native_or_protected_quarantine=False,native_example_membership='NOT_VERIFIED')],None),([dict(public_native_or_protected_quarantine=True),dict(public_native_or_protected_quarantine=None)],True)]
for e,w in cases:assert fn(e)is w
write('data/metadata/E987_checkpoint_helper_note.json',dict(utc=now(),previous_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v28_stream.py'),new_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v29_stream.py'),new_wrapper_SHA256=sha('tools/checkpoint_next_closed_scope_OP_v16.py'),tri_state_owned_cases=len(cases),unknown_source_membership_never_zero_exposure=True,selected_E987_raw_files_fresh_byte_hash_only_no_body_decoding=True,E987_original_qualification_json_absence_preserved=True,no_change_to_original_P0_partial_count_or_old_results=True,no_actual_source_or_native_semantic_read=True))
print('Checkpoint v29 preserves unknown candidate membership and separately hashes selected local-only originals; eight owned tri-state controls PASS.')
