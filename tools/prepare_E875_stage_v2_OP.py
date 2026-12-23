from pathlib import Path
import sys,json,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,sha
a=read('data/metadata/E875_synthetic_cache_archive_addendum.json');assert sha(a['original_manifest'])==a['original_manifest_SHA256'] and sha(a['nominal_tracked_path_ignored'])==sha(a['tracked_raw_byte_archive'])==a['archive_SHA256']
paths={p.decode('utf8') for p in (R/'logs/E875_pathspec.bin').read_bytes().split(b'\0') if p};ignored=subprocess.run(['git','check-ignore','--no-index','--stdin','-z'],cwd=R,input=b'\0'.join(p.encode() for p in sorted(paths))+b'\0',capture_output=True);assert ignored.returncode==0 and {p.decode() for p in ignored.stdout.split(b'\0') if p}=={a['nominal_tracked_path_ignored']};paths.remove(a['nominal_tracked_path_ignored'])
paths.update([a['tracked_raw_byte_archive'],'data/metadata/E875_synthetic_cache_archive_addendum.json',a['prior_state_archive'],'tools/archive_E875_synthetic_cache_OP.py','tools/prepare_E875_stage_v2_OP.py','logs/storage_resume_2026_10_03/OP_E875_cache_archive_v1.log','logs/storage_resume_2026_10_03/OP_E875_cache_archive_v1_guard.json'])
g=read('logs/storage_resume_2026_10_03/OP_E875_cache_archive_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];m=read(a['original_manifest'])
for p in paths:
 assert (R/p).is_file()
 if p in m['hashes']:assert sha(p)==m['hashes'][p]
destination='logs/E875_pathspec_v2.bin';(R/destination).open('xb').write(b'\0'.join(p.encode('utf8') for p in sorted(paths))+b'\0');print(json.dumps(dict(path=destination,paths=len(paths),excluded_only_ignored_synthetic_cache=True,raw_bytes_preserved=True)))
