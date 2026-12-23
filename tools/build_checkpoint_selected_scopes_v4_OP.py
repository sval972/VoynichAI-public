from pathlib import Path
R=Path(__file__).resolve().parents[1];s=(R/'tools/checkpoint_selected_scopes_v3.py').read_text(encoding='utf8')
changes=[("len(prior['protocol_guard_exceptions'])in [12,13]","len(prior['protocol_guard_exceptions'])in [13,14]"),
("a=read('data/metadata/E870_process_partial.json' if scope=='E870' else f'results/{scope}/v1/independent_audit.json');assert a['P0']==('PARTIAL_REQUIRED_RUNTIME_STAGE_PREIMPORT_GATE' if scope=='E870' else 'PASS_SCOPED_PROVENANCE');", "a=read(f'data/metadata/{scope}_process_partial.json' if scope in ['E870','E872'] else f'results/{scope}/v1/independent_audit.json');assert a['P0']==({'E870':'PARTIAL_REQUIRED_RUNTIME_STAGE_PREIMPORT_GATE','E872':'PARTIAL_REQUIRED_STAGE_OR_DEADLINE'}.get(scope,'PASS_SCOPED_PROVENANCE'));"),
("  for f in read('data/metadata/E870_inventory_code_freeze.json'", "  if scope=='E872':\n   assert scope not in exceptions;exceptions[scope]=a['P0'];assert all(not (R/p).exists() for p in a['original_missing_paths'])\n  for f in read('data/metadata/E870_inventory_code_freeze.json'"),
("assert partial_count==13 and exceptions['E870']=='PARTIAL_REQUIRED_RUNTIME_STAGE_PREIMPORT_GATE';", "assert partial_count==14 and exceptions['E870']=='PARTIAL_REQUIRED_RUNTIME_STAGE_PREIMPORT_GATE' and exceptions['E872']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';"),
("+E870preimportgate).", "+E870preimportgate+E872inventorydeadline).")]
for old,new in changes:assert s.count(old)==1,old;s=s.replace(old,new,1)
compile(s,'checkpoint_selected_scopes_v4.py','exec');(R/'tools/checkpoint_selected_scopes_v4.py').open('x',encoding='utf8').write(s);print('Created additive v4 explicit E872 deadline-partial handling; v3 preserved')
