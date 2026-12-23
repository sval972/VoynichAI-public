from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.research_checkpoint_helpers import registration_commit
verify_bindings(load('data/metadata/E539_preregistration_v2.json')['bindings']);verify_bindings(load('data/metadata/E539_output_binding_v2.json')['bindings'])
source=Path('tools/verify_E539_gate_v2.py').read_text(encoding='utf8');assert 'list(tags[258])' in source
source=source.replace('list(tags[258])','list(tags.get(258,()))').replace("independent_scalar_ifd_audit.json","independent_scalar_ifd_audit_v3.json")
needle="p=load('data/metadata/E539_preregistration_v2.json');";source=source.replace(needle,"verify_bindings(load('data/metadata/E539_audit_v3_binding.json')['bindings']);"+needle)
target=Path('tools/verify_E539_gate_v3.py');assert not target.exists();target.write_text(source,encoding='utf8')
note=Path('experiments/E539_SCALAR_AUDIT_V3_CORRECTION.md');assert not note.exists();note.write_text('''# E539 scalar audit v3 — Preserve absent tag, not a fabricated value

The frozen v2producer passes20fixtures/1296cases. Independent v2audit stops with KeyError258 on a synthetic one-bit TIFF: its writer omits BitsPerSample. The producer records an empty list for the absent tag and refuses unqualified mode1 before bits, as intended. Preserve original failed auditor/log. No producer, fixture, matrix, source or status changes.

v3only compares recorded bits to the directly parsed tag if present, otherwise an empty list, without inferring a default. Save a separately named v3auditresult. Freeze correction before rerun; continue existing directIFD scope and expectedstatuscounts. This is an audit implementation correction on source-free generated inputs, not a native interpretation or new representation. Also preserve a separate receipt correction: registration did import the installed Pillow dependency; original source_executed_as_module=False was inaccurate. The copied source was not run as a standalone program, and no manuscript pixels were accessed.
''',encoding='utf8')
paths=[target.as_posix(),note.as_posix(),'tools/prepare_E539_audit_v3.py','tools/verify_E539_gate_v2.py','logs/storage_resume_2026_10_03/E539_INDEPENDENT_SCALAR_IFD_AUDIT_V2.log','literature/raw/E539/installed_source_receipt_correction.json']
t=Path('data/metadata/E539_audit_v3_binding.json');assert not t.exists();dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},producer_unchanged=True,absent_tag_preserved_no_default=True))
registration_commit('E539_AUDIT_V3',paths+[t.as_posix()],'Preserve missing-tag audit failure and freeze absent-bits metadata comparison without changing producer')
