"""Select actual contexts without source APIs; retain previous files unchanged."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_operations import *
guard('OP_E1104_registration_v1');authorized()
root=BASE+'/context_capture';local(root).mkdir(parents=True,exist_ok=False)
spec=read(SPEC);entries={}
for role in ('controller','pypdf','mupdf'):
    runtime=spec['controller'] if role=='controller' else spec['bundled']
    t=run(root,role,[runtime,'-I','-B','-X','utf8',str(R/'tools/E1104_context.py'),role])
    assert t['returncode']==0 and t['timeout'] is False
    path='data/metadata/E1104_context_'+role+'_v1.json'
    entries[role]=dict(path=path,sha256=sha(path))
write(INDEX,dict(utc=now(),controller=entries.pop('controller'),readers=entries,
      selected_contexts_fresh=True,source_stat_hash_open_or_text_calls=0))
controller_gate()
print('E1104 fresh controller/two reader capsules complete; source accesses0.')
