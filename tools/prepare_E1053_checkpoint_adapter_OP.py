from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'tools/checkpoint_selected_scopes_target1_v36_stream.py';s=p.read_text(encoding='utf8')
s=s.replace("'E988','E995']", "'E988','E995','E1053']",1)
s=s.replace("{'E870':'PARTIAL", "{'E1053':'PARTIAL_ORIGINAL_AGGREGATE_DELIVERY_TRUNCATED','E870':'PARTIAL",1)
at=s.index("  if scope=='E995':",s.index(' for scope in scopes:'))
s=s[:at]+"  if scope=='E1053':\n   from tools.E1053_partial_preservation import check\n   assert check() and scope not in exceptions;exceptions[scope]=a['P0']\n"+s[at:]
s=s.replace("('OP_E995_partial_closure_v1'if scope=='E995'else", "('OP_E1053_partial_closure_v1'if scope=='E1053'else 'OP_E995_partial_closure_v1'if scope=='E995'else",1)
s=s.replace(" if 'E967'in exceptions:"," if 'E1053'in exceptions:\n  from tools.E1053_partial_preservation import check\n  assert check()\n if 'E967'in exceptions:",1)
s=s.replace("(27 if 'E995'in exceptions", "(28 if 'E1053'in exceptions else 27 if 'E995'in exceptions",1)
assert s!=p.read_text(encoding='utf8');(R/'tools/checkpoint_selected_scopes_target1_v38_stream.py').open('x',encoding='utf8',newline='\n').write(s)
p=R/'tools/checkpoint_selected_scopes_target1_v37_stream.py';s=p.read_text(encoding='utf8').replace('v36_stream','v38_stream').replace('v36_stream.py','v38_stream.py');(R/'tools/checkpoint_selected_scopes_target1_v39_stream.py').open('x',encoding='utf8',newline='\n').write(s)
p=R/'tools/checkpoint_next_closed_scope_OP_v24.py';s=p.read_text(encoding='utf8').replace('v37_stream','v39_stream')
start=s.index("q=read(");end=s.index('scope=sys.argv[1]')
s=s[:start]+'''q=read('data/metadata/E1053_partial_checkpoint_qualification.json');assert q['status']=='PASS'
from tools.project_stream_hash_OP import sha
for p,h in q['bindings'].items():assert sha(p)==h
g=read('logs/storage_resume_2026_10_03/OP_E1053_partial_checkpoint_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
'''+s[end:]
(R/'tools/checkpoint_next_closed_scope_OP_v25.py').open('x',encoding='utf8',newline='\n').write(s)
print('Additive checkpoint adapters created; old helpers unchanged.')
