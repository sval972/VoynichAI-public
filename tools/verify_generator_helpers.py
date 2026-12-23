"""Independently replay E025 provenance/source inventory and seal the documentary result."""
import hashlib,json,re,sys
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.verify_generator_audit import check_priors as older

def read(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def check_priors():
 older()
 for p,h in read('results/E024/report_artifact_manifest.json')['hashes'].items():assert digest(p)==h,p

def main():
 check_priors();m=read('data/metadata/E025_source_manifest.json');r=read('results/E025/v1/dependency_registry.json')
 tree=read('data/raw/E024_sources/tree.json');index={x['path']:x for x in tree['tree']}
 assert m['commit']==r['commit']=='a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7'
 assert m['protocol_sha256']==digest('experiments/E025_helper_audit_protocol_v1.md')
 assert len(m['files'])==len(m['attempts'])==21 and m['transferred_bytes']==79299
 assert not m['external_code_executed'] and all('error' not in x for x in m['attempts'])
 assert len({f['path'] for f in m['files']})==21
 for f in m['files']:
  raw=(R/f['path']).read_bytes();assert len(raw)==f['bytes']<=200000
  assert digest(f['path'])==f['sha256'];assert f['status']==200
  assert f['url']=='https://raw.githubusercontent.com/TorstenTimm/SelfCitationTextgenerator/'+m['commit']+'/'+f['upstream_path']
 assert sum(f['bytes'] for f in m['files'])==m['transferred_bytes']<=2000000
 expected={p for p in index if p.endswith('.java') and Path(p).name not in m['excluded_names']}
 assert len(expected)==31 and {x['upstream_path'] for x in r['source_files']}==expected
 assert sorted(m['excluded_names'])==sorted(['MorphTester.java','VoynichGroups.java','VoynichGroupsTwo.java','VoynichGroupsThree.java'])
 for f in r['source_files']:
  raw=(R/f['path']).read_bytes();assert digest(f['path'])==f['sha256']
  assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==f['git_blob_sha1']==index[f['upstream_path']]['sha']
  imports=[]
  for l in raw.decode('utf-8-sig').splitlines():
   if l.startswith('import '):imports.append(l[len('import '):].rstrip(';'))
  assert imports==f['imports'] and not f['external_imports']
  assert all(x.startswith(('java.','javax.','de.voynich.')) for x in imports)
 for a in r['code_observations']:
  lines=(R/a['source']).read_text(encoding='utf-8-sig').splitlines()
  assert [n for n,l in enumerate(lines,1) if a['contains'] in l]==a['lines']
 for symbol,saved in r['symbol_hits'].items():
  actual=[]
  for f in r['source_files']:
   for n,line in enumerate((R/f['path']).read_text(encoding='utf-8-sig').splitlines(),1):
    if symbol in line:actual.append({'source':f['path'],'line':n,'text':line.strip()})
  assert actual==saved,symbol
 for symbol in ['existsInVmsCount','existsNotInVmsCount','getVmsGroupPercent','vmsCanFollow']:
  assert {Path(x['source']).name for x in r['symbol_hits'][symbol]}=={'StatisticHelper.java'}
 assert {Path(x['source']).name for x in r['symbol_hits']['vmsCountAsString']}=={'StatisticHelper.java','Config.java'}
 assert not r['symbol_hits']['org.apache.log4j'] and not r['symbol_hits']['Logger']
 assert r['gates']['source_audit_complete'] and not any(r['gates'][x] for x in ['compiled','generated_output_replayed','default_path_equivalence_verified','benchmark_ready'])
 docs=['experiments/E025_helper_audit_protocol_v1.md','reports/E025_HELPER_DEPENDENCY_REPORT.md','experiments/E026_design_brief.md'];links=0
 for name in docs:
  p=R/name;s=p.read_text(encoding='utf-8-sig');assert '## Plain-language explanation' in s
  for x in re.findall(r'\]\(([^)]+)\)',s):
   if '://' in x or x.startswith('#'):continue
   q=(p.parent/x.split('#')[0]).resolve();assert q.is_relative_to(R) and q.exists(),(name,x);links+=1
 paths=docs+['data/metadata/E025_source_manifest.json','results/E025/v1/dependency_registry.json','results/E025/v1/validation.json','tools/fetch_generator_helpers.py','tools/verify_generator_helpers.py','logs/setup_scripts/prepare_E025_registry.py']
 vp=R/'results/E025/v1/validation.json';seal=R/'results/E025/report_artifact_manifest.json'
 if vp.exists():
  for p,h in read('results/E025/report_artifact_manifest.json')['hashes'].items():assert digest(p)==h,p
  print('E025 repeat verification passed; original validation retained');return
 v={'status':'pass','time':datetime.now(timezone.utc).isoformat(),'new_source_files':21,'all_java_blobs':31,'new_bytes':79299,'anchors':len(r['code_observations']),'local_links':links,'external_code_executed':False,'verifier_sha256':digest('tools/verify_generator_helpers.py')}
 vp.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
 seal.write_text(json.dumps({'status':'pass','hashes':{p:digest(p) for p in paths}},indent=2)+'\n',encoding='utf-8')
 print(v)
if __name__=='__main__':main()
