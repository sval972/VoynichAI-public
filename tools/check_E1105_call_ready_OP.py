"""Sole exact call gate immediately before managed query; no source APIs."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
verify();g=guard('OP_E1105_authorize_v1');i=read(BASE+'/tool_intent.json')
assert i['creator_pid']==g['worker_pid'] and i['call']==read(SPEC)['call'] and i['sole_call'] is True
assert sha(i['controller'])==i['controller_SHA256']==read(FREEZE)['bindings'][i['controller']]
assert not local(BASE+'/capture/managed').exists() and not local(BASE+'/raw/envelope.json').exists()
print('E1105 ready for sole exact managed call; no retained source return exists.')
