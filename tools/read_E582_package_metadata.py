from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,json,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E582_preregistration.json');verify_bindings(p['bindings']);raw=Path('literature/raw/E582_z3_package');raw.mkdir(parents=True,exist_ok=False);out=Path('results/E582/v1');out.mkdir(parents=True,exist_ok=False);url=p['metadata_url'];request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI-research/1.0','Accept':'application/json'})
try:response=urllib.request.urlopen(request,timeout=30)
except urllib.error.HTTPError as error:response=error
with response:
    status=response.status;final=response.url;headers=dict(response.headers.items());body=response.read(2*1024*1024+1)
target=raw/'z3_solver_5_1_0_0_pypi.json';target.write_bytes(body);dump(out/'metadata_receipt.json',dict(requested_url=url,final_url=final,status=status,headers=headers,bytes=len(body),sha256=sha(target),derived_standard_PyPI_version_endpoint=True))
assert status==200 and len(body)<=2*1024*1024 and urllib.parse.urlsplit(final).hostname=='pypi.org';metadata=json.loads(body);assert metadata['info']['version']=='5.1.0.0';files=[f for f in metadata['urls'] if f['filename']==p['filename']];assert len(files)==1;wheel=files[0];assert wheel['digests']['sha256']==p['published_sha256'] and not wheel['yanked'] and wheel['packagetype']=='bdist_wheel' and wheel['size']<=32*1024*1024;parts=urllib.parse.urlsplit(wheel['url']);assert parts.scheme=='https' and parts.hostname=='files.pythonhosted.org' and parts.path.endswith('/'+p['filename'])
selection=Path('data/metadata/E582_selected_wheel.json');assert not selection.exists();dump(selection,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_wheel_get_or_install=True,filename=wheel['filename'],url=wheel['url'],size=wheel['size'],sha256=wheel['digests']['sha256'],version=metadata['info']['version'],metadata_path=target.as_posix(),bindings={target.as_posix():sha(target),'results/E582/v1/metadata_receipt.json':sha('results/E582/v1/metadata_receipt.json')}));print(dict(version=metadata['info']['version'],filename=wheel['filename'],bytes=wheel['size'],sha256=wheel['digests']['sha256']))
