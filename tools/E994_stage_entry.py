from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E994_io as io
def run(role):
 assert role in ['build','audit'];io.permit();stem=io.BASE+'/'+role;target='tools/'+('build_E994.py'if role=='build'else'audit_E994.py');t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8',target],stem,180);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and t['returncode']==0
 for name in ['stdout','stderr']:
  d=t[name+'_raw'];assert io.sha(d['path'])==d['sha256']and io.local(d['path']).stat().st_size==d['bytes']
 print('E994 '+role+' owned child ended0; raw stdio retained.')
