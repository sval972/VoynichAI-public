"""Fresh-interpreter import check: repository code only, no data admission."""
import json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));opened=[]
def guard(event,args):
    if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
    path=Path(os.fsdecode(args[0])).resolve()
    if path.is_relative_to(ROOT):
        assert path.suffix.lower() in ('.py','.pyc','.pyd','.dll'),str(path)
        opened.append(str(path.relative_to(ROOT)))
sys.addaudithook(guard)
from tools import post_event_identity,post_event_assessment,post_event_study,post_event_runner,post_event_verify
print(json.dumps(dict(status='PASS',repository_code_opens=len(opened),repository_noncode_opens=0,modules=['post_event_identity','post_event_assessment','post_event_study','post_event_runner','post_event_verify'])))
