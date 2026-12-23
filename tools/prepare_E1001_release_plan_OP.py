from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1001_io as io
f=io.read(io.FREEZE);g='logs/storage_resume_2026_10_03/OP_E1001_freeze_v1_guard.json';io.guard('OP_E1001_freeze_v1')
for p,h in f['bindings'].items():assert io.sha(p)==h,p
paths=set(f['bindings'])|{io.FREEZE,g,g.replace('_guard.json','.log'),'tools/prepare_E1001_release_plan_OP.py'};payload=b''.join(p.encode()+b'\0'for p in sorted(paths));x=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert x.returncode in [0,1];ignored=[p.decode()for p in x.stdout.split(b'\0')if p];assert ignored==['data/processed/E749/search_input.json']
for p in ignored:
 current=io.local(p).read_bytes()
 for ref in ['HEAD:'+p,':'+p]:assert subprocess.run(['git','show',ref],cwd=R,capture_output=True,check=True).stdout==current
 paths.remove(p)
note='data/metadata/E1001_existing_tracked_source_release_note.json';io.write(note,dict(utc=io.now(),unchanged_tracked_source=ignored,omitted_from_add_actions_only=True,HEAD_index_worktree_bytes_identical=True,still_required_in_frozen_and_committed_blob_checks=True,no_force_add_new_ignored_data_or_ignore_LFS_change=True));paths.add(note);out='tmp/E1001_release_pathspec.bin';io.local(out).open('xb').write(b''.join(p.encode()+b'\0'for p in sorted(paths)));print(json.dumps(dict(status='EXACT_RELEASE_PLAN_READY',paths=len(paths),output=out)))
