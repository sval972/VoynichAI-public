"""Additive Markdown layout repair before output freeze; original retained."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E706_layout_code_freeze.json')['bindings'])
p=Path('papers/component_cipher_controls/v0.14/claim_table.md')
old=p.read_bytes();backup=p.with_name('claim_table_pre_layout_fix.md');assert not backup.exists()
needle=b'### v0.14 additions\n\n';assert old.count(needle)==1
backup.write_bytes(old)
p.write_bytes(old.replace(needle,needle+b'| Claim | Value | Meaning | Source |\n|---|---:|---|---|\n'))
assert p.read_bytes().startswith(Path('papers/component_cipher_controls/v0.13/claim_table.md').read_bytes())
dump(Path('results/E706/v1/layout_correction.json'),dict(reason='Add missing Markdown header to appended table; no numerical or claim-definition change',original=backup.as_posix(),original_sha256=sha(backup),formatted_sha256=sha(p),before_output_freeze=True))
print(dict(layout_corrected=True,original_preserved=True))
