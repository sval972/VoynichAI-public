from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old='tools/checkpoint_selected_scopes_target1_v27_stream.py';s=(R/old).read_bytes().decode();at=s.index('\ndef run(')
helper='''
def public_example_status(exposures):
 observed=False;unknown=False
 for e in exposures:
  if not e.get('public_native_or_protected_quarantine',False):continue
  if e.get('native_example_membership')=='NOT_VERIFIED_CONSERVATIVE_CODE_QUARANTINE':unknown=True
  else:observed=True
 return True if observed else None if unknown else False
'''
s=s[:at]+helper+s[at:]
needle="new_public_native_examples_observed=any(read(f'data/metadata/{scope}_exposure_log.json').get('public_native_or_protected_quarantine',False)for scope in scopes)";assert needle in s
s=s.replace(needle,"new_public_native_examples_observed=public_example_status([read(f'data/metadata/{scope}_exposure_log.json')for scope in scopes]),fresh_conservative_code_quarantine_scopes=[scope for scope in scopes if read(f'data/metadata/{scope}_exposure_log.json').get('native_example_membership')=='NOT_VERIFIED_CONSERVATIVE_CODE_QUARANTINE'],public_example_status_None_means_unverified_membership_not_zero_exposure=True",1)
needle=" prior=read(prior_path);";assert needle in s
extra=""" local_only={}
 for selected_scope in scopes:
  if selected_scope=='E985':
   local_only.update(read('data/metadata/E985_local_only_artifacts.json')['bindings']);local_only.update(read('data/metadata/E985_preregistration.json')['local_input_hash_bindings'])
 for path,h in local_only.items():assert(R/path).resolve().is_relative_to(R)and sha(path)==h,path
"""
s=s.replace(needle,extra+needle,1)
needle="x=dict(completed_technical_nonpass_scopes=";assert needle in s;s=s.replace(needle,"x=dict(fresh_local_only_raw_binding_checks=local_only,local_only_raw_checks_not_clone_availability_or_tracked_release=True,completed_technical_nonpass_scopes=",1)
ast.parse(s);new='tools/checkpoint_selected_scopes_target1_v28_stream.py';(R/new).open('xb').write(s.encode())
namespace={};exec(helper,namespace);f=namespace['public_example_status'];unknown=dict(public_native_or_protected_quarantine=True,native_example_membership='NOT_VERIFIED_CONSERVATIVE_CODE_QUARANTINE');known=dict(public_native_or_protected_quarantine=True)
assert f([])is False and f([{}])is False and f([unknown])is None and f([known])is True and f([unknown,known])is True and f([unknown,{}])is None
oldw='tools/checkpoint_next_closed_scope_OP_v14.py';s=(R/oldw).read_bytes().decode().replace('checkpoint_selected_scopes_target1_v27_stream','checkpoint_selected_scopes_target1_v28_stream');needle=".replace('helperv26','helperv27',1)";assert needle in s;s=s.replace(needle,needle+".replace('helperv27','helperv28',1)");ast.parse(s);neww='tools/checkpoint_next_closed_scope_OP_v15.py';(R/neww).open('xb').write(s.encode())
write('data/metadata/checkpoint201_helper_preparation.json',dict(utc=now(),old_core_SHA256=sha(old),new_core_SHA256=sha(new),old_wrapper_SHA256=sha(oldw),new_wrapper_SHA256=sha(neww),six_owned_tri_state_flag_cases_PASS=True,conservative_code_quarantine_preserved_not_confirmed_native_example=True,old_checkpoints_and_25original_partial_checks_unchanged=True,new_E985_local_only_byte_hash_checks_separate_from_tracked_bindings=True,no_source_view_or_source_criterion_rerun=True))
print('Checkpoint201 helpers distinguish unverified code quarantine and freshly hash E985 local-only artifacts without staging them.')
