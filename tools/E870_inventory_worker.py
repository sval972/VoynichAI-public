from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E870_inventory_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if not io.synthetic(out):io.verify_release();io.assert_permit();assert source==io.REG and out==io.BASE+'/payload_inventory/'+mode+'.json'
else:assert io.synthetic(source)
if mode=='producer':from tools.E870_inventory_producer import snapshot
else:from tools.E870_inventory_reference import snapshot
data=io.inputs(source)
if io.synthetic(out):
 for p in data['profiles']:
  assert io.synthetic(p['allowed_payload_root']) and io.synthetic(p['METADATA_path']) and io.synthetic(p['RECORD_path'])
try:value=snapshot(data);ready=True;diagnostic=None
except (ValueError,OSError,UnicodeError,csv.Error) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
assert not any(n in sys.modules for n in ['torch','torchvision','open_clip','timm','numpy','PIL','safetensors','sentencepiece'])
io.write(out,dict(utc=io.now(),mode=mode,source_SHA256=io.sha(source),ready=ready,value=value,diagnostic=diagnostic,no_target_imports_or_environment_mutation=True));print(json.dumps(dict(mode=mode,ready=ready,files=None if value is None else value['unique_resolved_payload_paths'])))
