from pathlib import Path,PurePosixPath
import sys,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar');found=None
with tarfile.open(p,mode='r:') as t:
 for i,z in enumerate(t):
  name=z.name;parts=PurePosixPath(name).parts
  if not name or PurePosixPath(name).is_absolute() or '..' in parts or '\\' in name or ':' in name:found=dict(member_index=i,name=name,type=repr(z.type),size=z.size,header_offset=z.offset,payload_offset=z.offset_data,absolute=PurePosixPath(name).is_absolute(),parent_component='..' in parts,backslash='\\' in name,colon=':' in name);break
assert found is not None;dump(Path('logs/research_continuation_to_5pct/E192_first_path_policy_failure_v1.json'),dict(original_source_identity_matches=True,original_v1_header_gate_failed=True,first_failed_header=found,no_payload_decoding_or_extraction=True,diagnostic_sha256=sha(__file__)));print(found)
