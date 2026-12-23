from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/check_E1016_completion_lint_OP.py').read_text().replace('E1016_completion_lint_capture_v1.json','E1016_completion_lint_capture_v2.json').replace('E1016_completion_source_preservation_note.json','E1016_completion_source_preservation_note_v2.json');(R/'tools/check_E1016_completion_lint_v2_OP.py').open('x',encoding='utf8',newline='\n').write(s)
write('data/metadata/E1016_completion_lint_v2_preparation.json',dict(utc=now(),reason='First read-only index verification began before Git staging session12395 completed; initial index missing staged blobs. Staging subsequently returned exact exit0/chunkfebe1b. Original failed log/guard and original checker retained. New read-only operation uses new capture/note names; no scientific result, source bytes or seal changes.',original_checker_SHA256=sha('tools/check_E1016_completion_lint_OP.py'),original_failed_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1016_completion_lint_v1_guard.json'),new_checker_SHA256=sha('tools/check_E1016_completion_lint_v2_OP.py')))
print('Fresh E1016 read-only completion check prepared after confirmed staging exit0.')
