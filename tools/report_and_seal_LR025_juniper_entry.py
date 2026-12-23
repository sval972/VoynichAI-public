from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/LR025/v1');v=load(O/'validation.json');assert v['status']=='pass' and v['consulted_pages']==8
g=check_guard('LR025_historical_entry_retention_v1');m=load('data/metadata/LR025_retention_manifest.json')
for p,h in m['hashes'].items():assert sha(p)==h
report='reports/LR025_HISTORICAL_JUNIPER_ENTRY_REPORT.md'
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),closed_guard_seconds=g['seconds'],plain_language_complete=True,original_manuscript_unread=True))
paths=[p.as_posix() for p in Path('literature/raw/LR025').rglob('*') if p.is_file()]+[p.as_posix() for p in Path('literature/notes').glob('LR025*')]
n=seal('LR025',report,'Actual1940edited juniper entry visually consulted in French/Arabic plus title/index;8pages retained,4queries/7retrieval attempts/1publicPDF. Repeated consonants observed but synonyms/taxonomic editorial ambiguity remain; original manuscript and Voynich plant/word link unverified. No sound/language or model adoption; prior LR019/LR020 preserved.',paths,'Bounded historical name-source access and reading, not independent manuscript verification or semantic decoding')
print(dict(status='sealed',paths=n))
