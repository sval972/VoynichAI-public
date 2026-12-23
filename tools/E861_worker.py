from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E861_io as io
from tools.E861_reference import calculations
mode,source,out=sys.argv[1:];assert mode in ['producer','reference'];synthetic=io.synthetic(out)
if not synthetic:
 io.verify();assert source=='data/metadata/E861_synthetic_inputs.json' and out==io.BASE+'/run/'+mode+'.json'
 if mode=='producer':assert Path(sys.executable).resolve()==Path(io.BUNDLED).resolve() and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
else:assert io.synthetic(source)
inputs=io.read(source);reg=io.read(io.REG)
try:
 if mode=='reference':value=calculations(inputs)
 elif synthetic:
  from tools.E861_fixtures import receipt
  value=receipt(inputs,reg,R)
 else:
  from tools.E861_contract import execute
  inventory=io.read(io.BASE+'/payload_inventory_v3/inventory.json');value=execute(inputs,reg,R,inventory)
 ready=True;diagnostic=None
except (ImportError,OSError,RuntimeError,ValueError,AssertionError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
io.write(out,dict(utc=io.now(),mode=mode,source_sha256=io.sha(source),ready=ready,value=value,diagnostic=diagnostic,SYNTHETIC_SOURCE_FREE_STAGE=synthetic,no_install_network_openclip_weights_model_or_native=True));print(json.dumps(dict(mode=mode,ready=ready,synthetic=synthetic)))
