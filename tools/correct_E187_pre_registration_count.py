from pathlib import Path
for p in ['tools/run_E187_source_free_pairs.py','tools/verify_E187_source_free_pairs.py','experiments/E187_source_free_pairs_protocol_v1.md']:
 q=Path(p);s=q.read_text(encoding='utf-8-sig');q.write_text(s.replace('653','553'),encoding='utf-8')
