from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1];p=R/'tools/checkpoint_selected_scopes_target1_v6_stream.py';s=p.read_text(encoding='utf8');s=s.replace('in [13,14]','in [13,14,15]').replace("scope in ['E870','E872']","scope in ['E870','E872','E884']").replace("'E872':'PARTIAL_REQUIRED_STAGE_OR_DEADLINE'","'E872':'PARTIAL_REQUIRED_STAGE_OR_DEADLINE','E884':'PARTIAL_PRELAUNCH_FILESYSTEM_READINESS'")
at=s.index("  for f in read('data/metadata/E870")
s=s[:at]+"  if scope=='E884':\n   assert scope not in exceptions and a['actual_GETs_started']==a['weight_bytes_received']==a['actual_request_workers_started']==0;exceptions[scope]=a['P0'];assert all(not (R/p).exists() for p in a['original_missing_paths']) and list((R/'results/E884/v1/run').iterdir())==[] and not (R/'data/raw/local_models/E884').exists()\n"+s[at:]
s=s.replace("else 'OP_'+scope+'_final_v1'","else 'OP_E884_partial_final_v2' if scope=='E884' else 'OP_'+scope+'_final_v1'")
s=s.replace("assert partial_count==14 and", "assert partial_count==15 and exceptions['E884']=='PARTIAL_PRELAUNCH_FILESYSTEM_READINESS' and")
s=s.replace('E872inventorydeadline).','E872inventorydeadline+E884prelaunchfilesystem).')
s=s.replace("state+=f'\\n19Oct:","state=re.sub(r'Checkpoint[0-9]+ complete',f'Checkpoint{number} complete',state,count=1)\n state+=f'\\n19Oct:")
ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v7_stream.py').open('x',encoding='utf8').write(s);print('Additive checkpoint v7 recognizes original E884 prelaunch partial and preserves old helpers')
