from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
source='data/processed/E749/search_input.json';current=local(source).read_bytes()
for ref in ['HEAD:'+source,':'+source]:assert subprocess.run(['git','show',ref],cwd=R,capture_output=True,check=True).stdout==current
oldplan='tmp/E997_release_pathspec.bin';oldbytes=local(oldplan).read_bytes();paths={v.decode()for v in oldbytes.split(b'\0')if v};assert source in paths;paths.remove(source)
archive='results/E997/v1/release_preparation/original_pathspec_v1.bin';local(archive).parent.mkdir(parents=True,exist_ok=False);local(archive).open('xb').write(oldbytes)
note='data/metadata/E997_existing_tracked_stage_v2_note.json';write(note,dict(utc=now(),reason='Git add pathspec traversal rejects ignored directory even for unchanged tracked child; omit staging action for that unchanged existing blob, retain it in frozen/committed release verification',original_pathspec_archive=archive,original_pathspec_SHA256=sha(archive),unchanged_existing_tracked_source=dict(path=source,SHA256=sha(source),HEAD_and_index_identical=True),original_git_add_returncode=1,original_git_add_may_have_staged_other_owned_paths=True,no_index_reset_or_new_ignored_source_promotion=True,source_stays_required_in_frozen_bindings_and_commit_verification=True,original_git_add_tool_return_not_retained_locally=True))
paths.update([archive,note,'tools/prepare_E997_release_existing_tracked_v2_OP.py','logs/storage_resume_2026_10_03/OP_E997_existing_tracked_release_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E997_existing_tracked_release_preparation_v1_guard.json'])
payload=b''.join(p.encode()+b'\0'for p in sorted(paths));check=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert check.returncode in [0,1]and not check.stdout;out='tmp/E997_release_pathspec_v2.bin';local(out).open('xb').write(payload);print('E997 v2 staging plan omits only the unchanged already committed source blob; frozen verification still requires it.')
