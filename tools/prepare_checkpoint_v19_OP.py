from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=(R/'tools/checkpoint_selected_scopes_target1_v17_stream.py').read_bytes().decode();old="('E877_closure_v1' if scope=='E877' else 'OP_'+scope+'_closure_v1')";assert s.count(old)==1;s=s.replace(old,"('OP_E962_closure_v2' if scope=='E962' else "+old[1:])
extra='''
 if(R/'results/E960/report_artifact_manifest.json').exists():
  note=read('data/metadata/E960_conditional_projection_field_note.json');frame=R/'results/E960/v1/raw/frame.json';assert sha(frame)==note['actual_frame_SHA256']
  assert sorted(p.name for p in frame.parent.iterdir())==note['actual_raw_filenames']==['frame.json','map.csv','origin.json']
  assert len(note['original_missing_paths'])==17 and all(not(R/p).exists()for p in note['original_missing_paths'])
  a=read('results/E960/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['all_owned_children_ended']and a['analysis']['resolution']==dict(row_count=490,prefix_matches=0,selected=None)
  assert read('results/E960/v1/raw/origin.json')['Git_calls']==0
 if(R/'results/E962/report_artifact_manifest.json').exists():
  m=read('data/metadata/E962_stage_manifest.json');assert [r['guard_tag']for r in m['stages']if r['phase']=='closure']==['OP_E962_closure_v2']
  assert not(R/'logs/storage_resume_2026_10_03/OP_E962_closure_v1_guard.json').exists()
  p=read('results/E962/v1/raw/packet.json');assert p['source_status']=='TRANSPORT_ERROR'and p['logical_open_calls']==1 and p['response_status']is None and p['complete_entity_SHA256']is None and p['partial_entity_SHA256']is None
  assert sorted(x.name for x in(R/'results/E962/v1/raw').iterdir())==['packet.json']
'''
s=s.replace('def run(number,prior_path,scopes,remaining):','def run(number,prior_path,scopes,remaining):'+extra);ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v19_stream.py').open('xb').write(s.encode())
s=(R/'tools/checkpoint_next_closed_scope_OP_v5.py').read_bytes().decode().replace('checkpoint_selected_scopes_target1_v18_stream','checkpoint_selected_scopes_target1_v19_stream').replace('helper v18 keeps','helper v19 keeps');ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v6.py').open('xb').write(s.encode())
assert not(R/'logs/resume_20261019_checkpoint_178.json').exists();write('data/metadata/OP_checkpoint_v19_preparation.json',dict(utc=now(),prior_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v17_stream.py'),prior_E960_wrapper_SHA256=sha('tools/checkpoint_selected_scopes_target1_v18_stream.py'),new_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v19_stream.py'),new_wrapper_SHA256=sha('tools/checkpoint_next_closed_scope_OP_v6.py'),retains_all_prior_core_checks=True,E960_17_absences_retained=True,E962_3_conditional_raw_absences_protected=True,E962_manifest_declared_closure_v2_no_original_v1_fabricated=True,prior_checkpoint_attempt_read_only_refused_missing_v1_before_output=True,no_new_scientific_partial=True));print('Checkpoint v19 preserves all old checks and explicit E962 versioned closure/absent entities.')
