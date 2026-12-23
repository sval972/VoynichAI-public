from pathlib import Path
from datetime import datetime,timezone
import sys,re,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('papers/component_cipher_controls/v0.15/manuscript.md');old=p.read_bytes();backup=p.with_name('manuscript_pre_spacing.md');assert not backup.exists();backup.write_bytes(old)
t=old.decode('utf8');t=t.replace('16 October2026','16 October 2026');t=re.sub(r'(?<=[A-Za-z]),(?=\d)',', ',t)
assert re.findall(r'\d[\d,]* \(C\d+\)',t)==re.findall(r'\d[\d,]* \(C\d+\)',old.decode('utf8'));p.write_bytes(t.encode('utf8'))
q=Path('results/E742/v1/readability_receipt.json');assert not q.exists();dump(q,dict(utc=datetime.now(timezone.utc).isoformat(),original_build_manuscript_sha256=sha(backup),formatted_sha256=sha(p),changes='Date spacing and comma-before-count whitespace only',all_claim_value_and_ID_renderings_unchanged=True,before_output_freeze=True,formatter_sha256=sha(__file__)))
