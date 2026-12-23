"""Freeze only after same-route owned original tool receipt; no source hashing."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_operations import *
guard('OP_E1104_qualification_v1');controller_gate();authorized()
q=read('data/metadata/E1104_qualification_v1.json');assert q['status']=='PASS_PREFREEZE_OWNED_ONLY'
verify_map(q['code_hashes'])
receipt=read(BASE+'/qualification/transport/receipt.json')
assert receipt['status']=='COMPLETE_EXACT_WHOLE_RECEIPT' and receipt['validators_agree'] is True
t=read(BASE+'/qualification/transport/display_command_terminal.json')
assert t['exit_code']==0 and t['complete_exact_output_received'] is True
paths=set(q['code_hashes'])
paths.update(['tools/E1103_pipeline.py','tools/E1103_operations.py','tools/E1103_independent.py',
 'tools/E896_common.py','tools/E1010_process_tree_v2.py',SPEC,INDEX,
 'data/metadata/E1104_human_authorization.json','data/metadata/E1104_preregistration.json',
 'data/metadata/E1104_source_history.json','data/metadata/E1104_qualification_v1.json',
 'experiments/E1104_AUTHORIZED_CACHED_PAGE3_PROTOCOL.md','data/metadata/E1103_owned_fixture_manifest_v1.json',
 'data/metadata/E1103_offline_bootstrap.json','data/metadata/E1103_input_spec.json','.gitattributes',
 'logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
paths.update(e['path'] for e in read(INDEX)['readers'].values());paths.add(read(INDEX)['controller']['path'])
paths.update(OWNED.values())
for path in local(BASE+'/qualification').rglob('*'):
    if path.is_file():paths.add(path.relative_to(R).as_posix())
c=read(read(INDEX)['controller']['path'])
write(FREEZE,dict(utc=now(),status='QUALIFIED_SOURCE_READING_CODE_FROZEN_BEFORE_SOURCE_ACCESS',
      bindings={p:sha(p) for p in sorted(paths)},runtime_files=[dict(path=p,sha256=h) for p,h in c['files'].items()],
      source_SHA256_known_from_prior_record=read(SPEC)['source_SHA256'],actual_source_accesses=0,
      source_reader_budget=2,whole_paired_window_budget=1,original_E1092_untouched=True))
print('E1104 qualified whole route frozen; no source stat/hash/open or text callbacks.')
