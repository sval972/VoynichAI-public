from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
original=Path('tools/inspect_E747_backend.py');target=Path('tools/inspect_E747_backend_v2.py');assert not target.exists();text=original.read_text(encoding='utf8')
changes=[("E747_inspection_code_freeze.json","E747_inspection_code_freeze_v2.json"),("Path('results/E747/v1/inspection')","Path('results/E747/v1/inspection_v2')"),("Path('envs/E747_sat_site')","Path('envs/E747_sat_site_v2')"),("Path('literature/raw/E747')","Path('literature/raw/E747/v2')"),(" and not any(part.endswith('.data') for part in p.parts)","\n        assert not any(part.endswith('.data') for part in p.parts) or name.startswith('python_sat-1.9.dev5.data/scripts/')"),("assert 'Name: python-sat\\n' in metadata and 'Version: 1.9.dev5\\n' in metadata","assert 'Name: python-sat' in metadata.splitlines() and 'Version: 1.9.dev5' in metadata.splitlines()"),("data/metadata/E747_installation_freeze.json","data/metadata/E747_installation_freeze_v2.json")]
for old,new in changes:assert text.count(old)==1;text=text.replace(old,new)
target.write_text(text,encoding='utf8')
dump(Path('data/metadata/E747_inspection_v2_amendment.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_payload_extraction_and_import=True,reason='V1 rejected standard .data/scripts wheel headers; all 14 are regular files, no byte/symlink failure. Preserve nested scripts inert; never add to PATH/execute. Metadata field line endings parsed as headers, no source-byte changes.',source_sha256=sha(original),derived_sha256=sha(target),replacements=[dict(old=a,new=b) for a,b in changes],failed_guard='logs/storage_resume_2026_10_03/E747_WHEEL_STATIC_INSPECTION_guard.json',no_acquisition_retry=True))
paths=[target.as_posix(),__file__,'data/metadata/E747_inspection_v2_amendment.json'];paths=[Path(p).resolve().relative_to(Path.cwd()).as_posix() for p in paths]
dump(Path('data/metadata/E747_inspection_code_freeze_v2.json'),dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
