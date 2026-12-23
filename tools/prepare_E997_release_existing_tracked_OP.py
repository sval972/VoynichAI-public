from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
freeze='data/metadata/E997_code_freeze.json';f=read(freeze);tag=f['completed_freeze_guard_tag'];gp='logs/storage_resume_2026_10_03/'+tag+'_guard.json';g=read(gp);assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
for p,h in f['bindings'].items():assert sha(p)==h,p
paths=set(f['bindings'])|{freeze,gp,gp.replace('_guard.json','.log'),'tools/prepare_E997_release_existing_tracked_OP.py','tools/project_stream_hash_OP.py'};payload=b''.join(p.encode()+b'\0'for p in sorted(paths));check=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert check.returncode==0
ignored=[p.decode()for p in check.stdout.split(b'\0')if p];assert ignored==['data/processed/E749/search_input.json'];evidence=[]
for p in ignored:
 current=local(p).read_bytes();head=subprocess.run(['git','show','HEAD:'+p],cwd=R,capture_output=True,check=True).stdout;index=subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout;assert head==index==current
 record=subprocess.run(['git','ls-files','--stage','--',p],cwd=R,capture_output=True,text=True,check=True).stdout.strip();assert record.startswith('100644 ')and record.endswith('\t'+p)
 evidence.append(dict(path=p,bytes=len(current),SHA256=sha(p),existing_index_record=record,HEAD_index_and_worktree_bytes_identical=True))
ordinary=subprocess.run(['git','check-ignore','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ordinary.returncode in [0,1]and not ordinary.stdout
note='data/metadata/E997_existing_tracked_ignore_note.json';write(note,dict(utc=now(),reason='Generic --no-index gate rejects a pre-existing tracked model under data/processed; permit only exact unchanged HEAD/index/worktree bytes',exceptions=evidence,no_new_ignored_data_staged_or_promoted=True,no_force_add_or_ignore_LFS_attribute_change=True,original_generic_stage_plan_failed_before_pathspec_creation=True,original_generic_tool_return_not_retained_locally=True,initial_followup_git_add_failed_missing_pathspec_and_did_not_stage_data=True,git_diff_check_after_that_failure_returned0_not_a_successful_add=True,frozen_source_and_code_unchanged=True))
paths.add(note);out='tmp/E997_release_pathspec.bin';local(out).open('xb').write(b''.join(p.encode()+b'\0'for p in sorted(paths)));print(json.dumps(dict(status='EXACT_EXISTING_TRACKED_RELEASE_PLAN_READY',paths=len(paths),output=out,already_tracked_ignored_paths=len(ignored),new_ignored_paths=0)))
