from pathlib import Path
import sys,zipfile,time,json,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E421_static_zip import bounded_inventory,import_inventory
P=load('data/metadata/E422_preregistration.json');verify_bindings(P['bindings']);R=Path('results/E422/v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();rows=[]
with zipfile.ZipFile(P['wheel']) as z:
    names=bounded_inventory(z.infolist(),P['members'])
    for name in P['members']:
        assert name in names;data=z.read(name);out=R/'source'/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data);rows.append(dict(member=name,path=out.as_posix(),bytes=len(data),sha256=sha(out),imports=import_inventory(data.decode('utf8')) if name.endswith('.py') else None))
dump(R/'selected_members.json',rows)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):return None
status=None;headers={};error=None;body=b''
try:
    with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(P['endpoint'],headers={'User-Agent':'VoynichAI pinned dependency readiness','Accept':'application/json'}),timeout=P['timeout_seconds']) as response:
        status=response.status;headers=dict(response.headers.items());body=response.read(P['metadata_byte_cap']+1)
except urllib.error.HTTPError as e:status=e.code;headers=dict(e.headers.items());body=e.read(P['metadata_byte_cap']+1);error=repr(e)
except (urllib.error.URLError,TimeoutError,OSError) as e:error=repr(e)
q=R/'coremltools_8_1.response';q.write_bytes(body);parsed=False
if status==200 and len(body)<=P['metadata_byte_cap']:
    obj=json.loads(body);assert obj['info']['name']=='coremltools' and obj['info']['version']=='8.1';parsed=True
    dump(R/'coremltools_selected_metadata.json',dict(name=obj['info']['name'],version=obj['info']['version'],requires_python=obj['info']['requires_python'],requires_dist=obj['info']['requires_dist'],license=obj['info']['license'],release_artifacts=obj['urls']))
dump(R/'metadata_receipt.json',dict(url=P['endpoint'],http_status=status,headers=headers,error=error,path=q.as_posix(),bytes=len(body),sha256=sha(q),json_parsed=parsed,requests=1,no_redirect_or_retry=True))
dump(R/'producer_summary.json',dict(status='pass',metadata_status='DOCUMENTED' if parsed else 'UNKNOWN',body_seconds=time.monotonic()-start,source_members=len(rows),source_bytes=sum(r['bytes'] for r in rows),no_execution_install_inference=True,no_new_corpus_or_graphics=True));print(dict(status='pass',source_members=len(rows),metadata_status=status,parsed=parsed))
