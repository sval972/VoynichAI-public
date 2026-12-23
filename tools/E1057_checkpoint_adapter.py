"""Explicit checkpoint-only mapping; never create an alias guard or rerun source."""
from tools import E1057_io_v2 as io
EXPECTED='logs/storage_resume_2026_10_03/OP_E1057_final_v1_guard.json'
ACTUAL='logs/storage_resume_2026_10_03/OP_E1057_actual_v1_guard.json'

def validate(g,intent,freeze,actual_hash,permit,permit_hash,absent):
 assert absent is True and type(g['worker_returncode'])is int and g['worker_returncode']==0 and not g['storage_events']and g['stop_reason']is None
 assert g['script']=='tools/E1057_actual_v2_OP.py'and type(g['worker_pid'])is int and g['worker_pid']==intent['creator_pid']
 assert intent['request_ordinal']==1 and type(intent['request_ordinal'])is int and intent['url']=='https://export.arxiv.org/api/query?id_list=2609.20835v1'and intent['launch_permit_SHA256']==permit_hash
 assert permit['freeze_SHA256']==actual_hash and freeze['completed_freeze_guard_tag']=='OP_E1057_freeze_v2'
 assert g['started_utc']<=intent['utc']<=g['finished_utc']and permit['utc']<g['started_utc'];return True

def context_check():
 io.verify();a=io.read(io.BASE+'/independent_audit.json');m=io.read('results/E1057/report_artifact_manifest.json');assert m['frozen_input_hash_checks'][io.FREEZE]==a['bindings'][io.FREEZE]==io.sha(io.FREEZE)
 validate(io.read(ACTUAL),io.read(io.BASE+'/request_intent.json'),io.read(io.FREEZE),io.sha(io.FREEZE),io.read(io.BASE+'/launch_permit.json'),io.sha(io.BASE+'/launch_permit.json'),not io.local(EXPECTED).exists())
 assert io.read(io.BASE+'/reading/return.json')['status']=='COMPLETE'and a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after'];io.guard('OP_E1057_closure_v1');assert io.runtime()==io.read(io.FREEZE)['runtime_files'];return True

def install(core):
 context_check();oldread=core.read;oldruntime=core.selected_runtime_records
 def mapped(path):return oldread(ACTUAL if path==EXPECTED else path)
 def runtime(scope):return io.read(io.FREEZE)['runtime_files']if scope=='E1057'else oldruntime(scope)
 core.read=mapped;core.selected_runtime_records=runtime
 return oldread,oldruntime
