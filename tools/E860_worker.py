from pathlib import Path
import sys,json,hashlib,zipfile,zlib,struct,gzip
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E860_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference']
if not io.synthetic(out):
 io.verify();assert source==io.read(io.REG)['source_path'] and out==io.BASE+'/run/'+mode+'.json';assets=io.read(io.REG)['assets'];objects=[a['projection']['config_object'] for a in io.read('results/LR157/v1/independent_audit.json')['analyses'] if a['projection']['config_object']is not None];assert len(objects)==1;expected=objects[0]['model_cfg'];consumed=48894
else:
 assert io.synthetic(source);spec=io.read(source+'.spec.json');assets,expected,consumed=spec['assets'],spec['expected_config'],spec['consumed']
if mode=='producer':from tools.E860_contract import inspect
else:from tools.E860_reference import inspect
raw=io.local(source).read_bytes();retained=[]
try:
 value,blobs,plain=inspect(raw,assets,expected,consumed);ready=True;diagnostic=None;folder=out[:-5]+'_assets';io.local(folder).mkdir()
 for index,row in enumerate(assets):
  path=folder+'/asset_'+str(index)+'.bin';io.local(path).open('xb').write(blobs[row['name']]);retained.append(dict(path=path,SHA256=io.sha(path),source_member=row['name']))
 path=folder+'/BPE_plain.txt';io.local(path).open('xb').write(plain);retained.append(dict(path=path,SHA256=io.sha(path),source_member='DECOMPRESSED_BPE_RESEARCH_ARTIFACT_NOT_IMPORT_PATH'))
except (ValueError,UnicodeError,EOFError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
io.write(out,dict(utc=io.now(),mode=mode,source_sha256=hashlib.sha256(raw).hexdigest(),source_bytes=len(raw),ready=ready,value=value,retained_nonimported_assets=retained,diagnostic=diagnostic,no_package_execution_install_network_weights_model_native=True));print(json.dumps(dict(mode=mode,ready=ready)))
