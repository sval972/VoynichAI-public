from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
for old,new,replace in [('research_checkpoint_helpers_scoped_v5.py','research_checkpoint_helpers_scoped_v6_stream.py', [('from tools.run_positional_inventory import load,dump,sha','from tools.run_positional_inventory import load,dump\nfrom tools.project_stream_hash_OP import sha'),('tools/research_checkpoint_helpers_scoped_v5.py','tools/research_checkpoint_helpers_scoped_v6_stream.py')]),('stage_completed_scope_OP_v4.py','stage_completed_scope_OP_v5_stream.py',[('from tools.E844_io import read,sha,local','from tools.E844_io import read,local\nfrom tools.project_stream_hash_OP import sha'),('tools/stage_completed_scope_OP_v4.py','tools/stage_completed_scope_OP_v5_stream.py')]),('checkpoint_selected_scopes_target1_v5.py','checkpoint_selected_scopes_target1_v6_stream.py',[('def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()','from tools.project_stream_hash_OP import sha')]),('issue_E883_launch_permit.py','issue_E884_launch_permit.py',[('E883','E884')]),('run_E883_final.py','run_E884_final.py',[('E883','E884')]),('record_E883_reading.py','record_E884_reading.py',[('E883','E884')])]:
 s=(R/'tools'/old).read_text(encoding='utf8')
 for a,b in replace:s=s.replace(a,b)
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E884 additive streaming checkpoint and release support created')
