from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
freeze='data/metadata/E998_code_freeze.json';f=read(freeze);tag=f['completed_freeze_guard_tag'];gp='logs/storage_resume_2026_10_03/'+tag+'_guard.json';g=read(gp);assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']
for p,h in f['bindings'].items():assert sha(p)==h,p
paths=set(f['bindings'])|{freeze,gp,gp.replace('_guard.json','.log'),'tools/prepare_E998_release_plan_OP.py'};payload=b''.join(p.encode()+b'\0'for p in sorted(paths));result=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert result.returncode==0;ignored=[p.decode()for p in result.stdout.split(b'\0')if p];assert ignored==['data/processed/E749/search_input.json']
for path in ignored:
 current=local(path).read_bytes()
 for ref in ['HEAD:'+path,':'+path]:assert subprocess.run(['git','show',ref],cwd=R,capture_output=True,check=True).stdout==current
 paths.remove(path)
note='data/metadata/E998_existing_tracked_source_release_note.json';write(note,dict(utc=now(),unchanged_source='data/processed/E749/search_input.json',SHA256=sha('data/processed/E749/search_input.json'),already_tracked_HEAD_index_worktree_bytes_identical=True,omitted_from_staging_actions_only=True,still_required_in_frozen_bindings_and_committed_blob_verification=True,no_force_add_new_ignored_data_or_ignore_LFS_change=True));paths.add(note);out='tmp/E998_release_pathspec.bin';local(out).open('xb').write(b''.join(p.encode()+b'\0'for p in sorted(paths)));print(json.dumps(dict(status='EXACT_RELEASE_PLAN_READY',paths=len(paths),output=out,unchanged_already_committed_source_omitted_from_add_only=True)))
