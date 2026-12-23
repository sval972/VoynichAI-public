from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
rows=[json.loads(t) for t in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()];r=[]
for z in rows:
 if not z['reference_views']['LITERAL_WS'] or not z['reference_views']['LETTER_RUN_NFC_LOWER']:
  text=z['reference_decoding']['DOCUMENTARY_HEADER_REFERENCE']['text'];r.append(dict(name=z['name'],literal_base_id=z['literal_base_id'],total_LF_lines=z['role_allocation']['total_LF_lines'],body_lines=z['role_allocation']['body_lines'],role_line_counts=[q['line_count'] for q in z['role_allocation']['roles']],allocated_header_codepoints=len(text),allocated_header_preview=text[:140],reference_only_empty=True,role_reassignment_or_new_text_decode=False))
p=Path('logs/research_continuation_to_5pct/E193_empty_reference_diagnostic_v1.json');assert not p.exists();dump(p,dict(records=r,source_records_sha256=sha('results/E193/v1/reference_records.jsonl.gz'),descriptive_only=True,original_eight_exclusions_not_identified=True));print(r)
