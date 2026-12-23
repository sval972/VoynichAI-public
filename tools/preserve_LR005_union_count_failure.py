from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('tools/verify_LR005_source_availability.py');s=p.read_text(encoding='utf-8-sig');assert 'len(paths)==16' in s;s=s.replace('len(paths)==16','len(paths)==17');q=Path('tools/verify_LR005_source_availability_v2.py');assert not q.exists();q.write_text(s,encoding='utf-8');dump(Path('logs/research_continuation_to_5pct/LR005_union_path_assertion_failure_v1.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),original_script_sha256=sha(p),failure='incorrect16unioncount_assumedfromhead; historicalREADME.md adds17thpath',head_blob_files=16,union_blob_files=17,corpus_files_found=0,version2_sha256=sha(q),no_source_response_changes=True))
