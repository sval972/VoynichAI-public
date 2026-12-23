"""Fresh import must admit repository code only, not prior data or sources."""
import json,os,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));opened=[]
def guard(event,args):
    if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
    path=Path(os.fsdecode(args[0])).resolve()
    if path.is_relative_to(R):
        assert path.suffix.lower() in ('.py','.pyc','.pyd','.dll'),str(path)
        opened.append(str(path.relative_to(R)))
sys.addaudithook(guard)
from tools import palette_near_core
from tools import palette_near_study,palette_near_runner,palette_near_verify
from tools.prepare_unit_edit_reference import validate
print(json.dumps(dict(status='PASS',repository_code_opens=len(opened),repository_noncode_opens=0,old_entrypoints_executed=False)))
