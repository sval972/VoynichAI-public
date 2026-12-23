from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('logs/storage_resume_2026_10_03/OP_E1028_qualification_v1_guard.json')['worker_returncode']==1
assert not(R/'results/E1028/v1/run').exists() and not(R/'data/metadata/E1028_code_freeze.json').exists()
before={p:sha(p) for p in ['tools/E1028_driver.py','tools/qualify_E1028.py']}
s=(R/'tools/E1028_driver.py').read_text().replace("f.truncate(p.stat().st_size-1)","f.truncate(p.stat().st_size//2 if kind=='receipt' else p.stat().st_size-1)")
with(R/'tools/E1028_driver_v2.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
s=(R/'tools/qualify_E1028.py').read_text().replace('from tools.E1028_driver import run','from tools.E1028_driver_v2 import run').replace("qualification/v1'","qualification/v2'").replace("E1028_qualification.json'","E1028_qualification_v2.json'")
with(R/'tools/qualify_E1028_v2.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
assert all(sha(p)==h for p,h in before.items())
write('data/metadata/E1028_qualification_v1_failure_note.json',dict(utc=now(),status='OWNED_TEST_EXPECTATION_FAILED',original_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1028_qualification_v1_guard.json'),original_code_unchanged=before,failed_case='A_scores_receipt_truncation',cause='Truncating exactly one byte removed only the writer final LF, leaving semantically valid JSON. The data reader intentionally accepts valid JSON whitespace variants; expected refusal was a test error.',original_owned_result='PASS_SCOPED_PROVENANCE/True retained',correction='New driver_v2 truncates receipt to half size (inside JSON content); gzip ledger still removes its checksum/trailer byte. New qualifier_v2 in new root; no original fixture/result/code replay/backfill.',no_actual52_scores_or_freeze_or_launch=True))
print('E1028 original failed qualifier/code retained; v2 meaningful receipt-corruption control prepared before actual source scores.')
