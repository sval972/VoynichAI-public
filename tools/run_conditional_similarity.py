"""Run E022 fixed conditional-similarity references; preserve prior studies."""
import sys,time,json,gzip,array,hashlib,platform
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.verify_evidence_synthesis import check_priors as older
from tools.run_development_models import load,sha,dump,get_views
from tools.run_unit_audit import RULES
from src.corpus.atomic_units import UnitMap
from src.statistics.conditional_similarity import *

def check_priors():
 older()
 for p,h in load('results/E021/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p
 for f in load('data/metadata/E021_source_manifest.json')['files']:assert sha(f['path'])==f['sha256'],f['path']

def savegz(p,rows):
 with gzip.open(p,'wt',encoding='utf-8',compresslevel=3) as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')

def analyze(records,scope,folder,require_support):
 folder.mkdir(parents=True);d=design(records,scope);dump(folder/'support.json',d['support']);savegz(folder/'cells.jsonl.gz',d['cells']);dump(folder/'assignment_format.json',{'recipients':d['recipients'],'encoding':'uint32 little endian','per_reference':len(d['recipients']),'references':REFERENCES});out={'fingerprint':d['fingerprint'],'scope':scope,'support':d['support'],'scored':not require_support or d['support']['pass']}
 if not out['scored']:dump(folder/'summary.json',out);return out
 observed=score(d['forms'],d['pairs']);dump(folder/'observed.json',observed);refs=[]
 chunks=[]
 for rep in range(REFERENCES):
  donors=assignment(d,rep);arr=array.array('I',donors);assert arr.itemsize==4
  if sys.byteorder!='little':arr.byteswap()
  raw=arr.tobytes();chunks.append(raw);forms=moved_forms(d,donors);s=score(forms,d['pairs']);refs.append({'reference':rep,'assignment_sha256':hashlib.sha256(raw).hexdigest(),'changed_identity_positions':sum(a!=b for a,b in zip(forms,d['forms'])),**s})
 (folder/'donors.u32le.gz').write_bytes(gzip.compress(b''.join(chunks),compresslevel=3,mtime=0))
 savegz(folder/'references.jsonl.gz',refs);out['summary']=summary(observed,refs);dump(folder/'summary.json',out);return out

def main():
 start=time.perf_counter();check_priors();out=R/'results/E022/v2';assert not out.exists();out.mkdir(parents=True)
 paths=['experiments/E022_storage_recovery_v2.md','results/E022/failed_v1/failure_manifest.json','experiments/E022_similarity_protocol_v1.md','src/statistics/conditional_similarity.py','tests/test_conditional_similarity.py','tools/run_conditional_similarity.py','tools/run_development_models.py','src/corpus/atomic_units.py','src/statistics/development_models.py','src/statistics/window_benchmark.py','results/E021/report_artifact_manifest.json']+[str(Path('data/raw/E008_sources')/p) for p in RULES.values()]
 prov={'created_at':datetime.now(timezone.utc).isoformat(),'hashes':{p:sha(p) for p in paths},'python':platform.python_version(),'main_holdout_used':False,'references':REFERENCES};dump(out/'provenance.json',prov)
 synt=[]
 for mode in ['independent','copy']:
  for seed in range(16):
   records=synthetic(mode,seed)
   for scope in SCOPES:
    p=out/'synthetic'/mode/str(seed)/scope;ans=analyze(records,scope,p,False);synt.append({'mode':mode,'seed':seed,'scope':scope,'path':p.relative_to(R).as_posix(),**ans})
  print('Completed synthetic',mode,round(time.perf_counter()-start,2),flush=True)
 cal=calibration(synt);dump(out/'calibration.json',cal);dump(out/'synthetic_summaries.json',synt);print('Calibration',json.dumps(cal),flush=True)
 configurations={};maps={source:UnitMap.read(R/'data/raw/E008_sources'/name) for source,name in RULES.items()}
 for name,rows in get_views().items():
  assert all(r['split']=='train' for r in rows)
  for rep in ['EVA','STA']:
   records=prepare(rows,maps[name.split('|')[0]] if rep=='STA' else None);p=out/name.replace('|','_')/rep;p.mkdir(parents=True);savegz(p/'prepared.jsonl.gz',records);config={'fingerprint':digest(records),'scopes':{}}
   for scope in SCOPES:
    if cal['pass']:ans=analyze(records,scope,p/scope,True)
    else:
     (p/scope).mkdir();d=design(records,scope);dump(p/scope/'support.json',d['support']);savegz(p/scope/'cells.jsonl.gz',d['cells']);ans={'scored':False,'support':d['support'],'calibration_failed':True};dump(p/scope/'summary.json',ans)
    config['scopes'][scope]=ans
   configurations[name+'|'+rep]=config;dump(p/'configuration.json',config);print('Completed',name,rep,round(time.perf_counter()-start,2),flush=True)
 result={'status':'complete','provenance':prov,'calibration':cal,'configurations':configurations,'synthetic_configurations':len(synt),'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}};dump(out/'results.json',result);print('Finished',round(result['elapsed_seconds'],2),flush=True)
if __name__=='__main__':main()
