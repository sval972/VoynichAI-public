from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E805_io as io
base='results/E805/v1/preflight_v2';io.local(base).mkdir(parents=True,exist_ok=False)
x=io.owned([io.BUNDLED,'-X','utf8','-c','import pypdf,sys,json;print(json.dumps(dict(version=pypdf.__version__,file=pypdf.__file__,runtime=sys.executable)))'],base+'/pypdf_version',30);io.write(base+'/pypdf_version_supervisor.json',x);assert x['returncode']==0 and not x['timeout'] and x['stdout_UTF8_valid'];v=json.loads(x['stdout'])
y=io.owned([io.PDFINFO,'-v'],base+'/pdfinfo_version',30);io.write(base+'/pdfinfo_version_supervisor.json',y);assert y['returncode']==0 and not y['timeout']
source='results/E799/v1/qualification/source_free.pdf'
z=io.owned([io.BUNDLED,'-X','utf8','tools/E805_container.py',source,base+'/container.json'],base+'/container',30);io.write(base+'/container_supervisor.json',z);assert z['returncode']==0 and not z['timeout'] and io.read(base+'/container.json')['page_count']==8
w=io.owned([io.PDFINFO,str(io.local(source))],base+'/pdfinfo',30);io.write(base+'/pdfinfo_supervisor.json',w);assert w['returncode']==0 and not w['timeout'] and w['stdout_UTF8_valid']
from tools.E805_reference import count_info
assert count_info(w['stdout'])==dict(page_count=8,unencrypted=True,ready=True)
runtime_paths=[str(Path(sys._base_executable)),io.BUNDLED,io.PDFINFO,v['file']]
io.write(base+'/result.json',dict(utc=io.now(),status='PASS',source_free=True,no_network=True,pypdf=v,pdfinfo_version_raw=(y['stdout'] or '')+(y['stderr'] or ''),source_free_PDF_sha256=io.sha(source),runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p in runtime_paths]))
print(json.dumps(dict(status='PASS',pypdf_version=v['version'],source_free_page_count=8,no_source_request=True)))
