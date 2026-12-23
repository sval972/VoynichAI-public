"""E025 bounded source completion; immutable pinned Java blobs only."""
import hashlib,json,sys,urllib.request
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_development_models import load,dump,sha
from tools.verify_generator_audit import check_priors
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None

def main():
 check_priors()
 for p,h in load('results/E024/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p
 tree=load('data/raw/E024_sources/tree.json')['tree']
 old={f['upstream_path'] for f in load('results/E024/v1/component_registry.json')['files']}
 excluded={'MorphTester.java','VoynichGroups.java','VoynichGroupsTwo.java','VoynichGroupsThree.java'}
 todo=[x for x in tree if x['path'].endswith('.java') and x['path'] not in old and Path(x['path']).name not in excluded]
 assert len(todo)==21
 p=R/'data/metadata/E025_source_manifest.json'
 m=load(p) if p.exists() else {'protocol_sha256':sha('experiments/E025_helper_audit_protocol_v1.md'),'commit':'a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7','files':[],'attempts':[],'transferred_bytes':0,'external_code_executed':False,'excluded_names':sorted(excluded)}
 assert m['protocol_sha256']==sha('experiments/E025_helper_audit_protocol_v1.md')
 out=R/'data/raw/E025_sources';out.mkdir(exist_ok=True)
 for entry in todo:
  path=entry['path'];name=Path(path).name
  if any(f['upstream_path']==path for f in m['files']):continue
  assert len(m['files'])<21 and len(m['attempts'])<24
  url='https://raw.githubusercontent.com/TorstenTimm/SelfCitationTextgenerator/'+m['commit']+'/'+path
  a={'upstream_path':path,'url':url,'time':datetime.now(timezone.utc).isoformat()}
  try:
   with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,headers={'User-Agent':'VoynichAI source audit'}),timeout=30) as response:
    raw=response.read(min(200000,2000000-m['transferred_bytes'])+1)
    m['transferred_bytes']+=len(raw);a['bytes']=len(raw);a['status']=response.status
    target=out/name;assert not target.exists();target.write_bytes(raw)
    a['path']=target.relative_to(R).as_posix();a['sha256']=hashlib.sha256(raw).hexdigest()
    assert len(raw)<=200000 and m['transferred_bytes']<=2000000
    blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert blob==entry['sha'] and len(raw)==entry['size']
    m['files'].append({**a,'git_blob_sha1':blob})
  except Exception as e:a['error']=repr(e)
  m['attempts'].append(a);dump(p,m);print(name,a.get('bytes'),a.get('error','verified'),flush=True)
  if 'error' in a:raise RuntimeError(a)
if __name__=='__main__':main()
