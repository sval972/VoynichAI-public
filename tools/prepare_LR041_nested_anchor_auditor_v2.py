from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/verify_and_seal_LR041_reference.py');new=Path('tools/verify_and_seal_LR041_reference_v2.py');assert not new.exists() and not Path('results/LR041/v1').exists()
s=old.read_text(encoding='utf8');needle='[^>]*>\\s*M\\.873 fol\\. 1r\\s*</a>';replacement='[^>]*>(?:<img[^>]*><br>)?\\s*M\\.873 fol\\. 1r\\s*</a>'
assert s.count(needle)==1;new.write_text(s.replace(needle,replacement),encoding='utf8')
diag=Path('logs/LR041_nested_anchor_audit_failure.md');assert not diag.exists()
diag.write_text('LR041 metadata auditor v1 failed before results-directory creation or index mutation: anchor regex assumed plain link text; actual source nests an image and br before the same supplied folio text. Original auditor retained. V2 accepts that literal source structure, preserving all source IDs, URLs, budgets, descriptions and readiness gates. No image request, source replacement or physical claim. This is a software assertion failure, not a storage fault.\n',encoding='utf8')
dump(Path('data/metadata/LR041_nested_anchor_auditor_v2_freeze.json'),dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in [old.as_posix(),new.as_posix(),diag.as_posix(),'tools/prepare_LR041_nested_anchor_auditor_v2.py','literature/raw/LR041/advertised_thumbnail_metadata.html']},change='Accept literal nested img/br anchor before unchanged firstfolio text',no_scientific_or_source_change=True,original_failure_preserved=True))
print('LR041 nested-anchor-only v2 frozen before rerun; original retained')
