"""E020 paired original/regularized source extraction and fixed support gates."""
import gzip,json,sys,time
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_casebooks_inventory import check_priors as older
from tools.run_development_models import load,sha,dump
from src.corpus.structured_tei import parse
from src.corpus.casebooks_readings import extract,public_record
from src.statistics.matched_prediction import historical_folds,fold_support
from src.statistics.window_benchmark import digest

def check_priors():
 older();b=R/'results/E019/v1';r=load(b/'results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(b/p)==h,p
 for p,h in load('results/E019/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:
  for x in f:yield json.loads(x)
def save(p,rows):
 with gzip.open(p,'wt',encoding='utf-8',compresslevel=3) as f:
  for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')

def main():
 out=R/'results/E020/v1';local=R/'data/processed/E020/v1';assert not out.exists() and not local.exists();check_priors();out.mkdir(parents=True);local.mkdir(parents=True);start=time.perf_counter();manifest=load('data/metadata/E019_source_manifest_v2.json');prior={r['name']:r for r in gz(R/'results/E019/v1/records.jsonl.gz')};dtd=(R/'data/raw/E018_sources/casebooks_entities.dtd').read_bytes();rows=[];public=[];pool=[];counts=Counter();reasons=Counter();barriers=Counter();modes=Counter();percase=[]
 for f in manifest['files']:
  raw=(R/f['local_path']).read_bytes();assert sha(f['local_path'])==f['sha256'];root,_=parse(raw,{'../schema/entities.dtd':dtd});x=extract(root);group=prior[f['name']]['inventory']['group'];row={'name':f['name'],'source_sha256':f['sha256'],'group':group,'extraction':x};rows.append(row);public.append({**{k:v for k,v in row.items() if k!='extraction'},'extraction':public_record(x)})
  counts['cases']+=1;counts['role_pass']+=x['roles']['pass'];counts['links']+=len(x['roles']['links']);counts['translations_removed']+=sum(e['kind']=='omit_translation' for e in x['events']);counts['blocks']+=len(x['blocks']);counts['nonempty_token_blocks']+=sum(bool(b['tokens']) for b in x['blocks']);counts['runs']+=len(x['runs']);nwin=0
  for c in x['choices']:modes[c['reason'] if not c['accepted'] else c['mode']]+=1
  for e in x['events']:
   if e['kind']=='barrier':barriers[e['reason']]+=1
  tokens=[t for b in x['blocks'] for t in b['tokens']];counts['tokens_before_trimming']+=len(tokens);counts['eligible_paired_tokens']+=sum(not t['reasons'] for t in tokens);counts['eligible_changed_pairs']+=sum(not t['reasons'] and t['original']!=t['regularized'] for t in tokens)
  for t in tokens:reasons.update(t['reasons'])
  for i,run in enumerate(x['runs']):
   if not group['key']:continue
   counts['group_supported_paired_tokens']+=len(run['pairs']);counts['group_supported_run_tails']+=len(run['pairs'])%4
   for j in range(0,len(run['pairs'])-3,4):
    pool.append({'segment_id':f['name']+'|run'+str(i),'group_id':group['key'],'start':j,'content':run['pairs'][j:j+4],'case':f['name'],'block':run['block'],'token_indices':run['token_indices'][j:j+4]});nwin+=1
  percase.append({'name':f['name'],'group_key':group['key'],'role_pass':x['roles']['pass'],'eligible_paired_tokens':sum(not t['reasons'] for t in tokens),'windows':nwin,'errors':x['roles']['errors']})
 save(local/'readings.jsonl.gz',rows);save(local/'windows.jsonl.gz',pool);save(out/'source_inventory.jsonl.gz',public);dump(out/'case_coverage.json',percase);groups={w['group_id'] for w in pool};folds=historical_folds(groups);support=fold_support(pool,folds);dump(out/'folds.json',folds);dump(out/'fold_support.json',support)
 gates={'S1_roles':counts['role_pass']==256,'S2_windows':len(pool)>=256 and len(groups)>=10,'S3_prediction_support':support['pass']};summary={'counts':dict(counts),'token_exclusion_reasons':dict(reasons),'barrier_reasons':dict(barriers),'choice_decisions':dict(modes),'windows':len(pool),'window_groups':len(groups),'fingerprint':digest(pool),'gates':gates,'fold_support':support};dump(out/'summary.json',summary)
 paths=['experiments/E020_extraction_protocol_v1.md','src/corpus/casebooks_readings.py','src/corpus/structured_tei.py','src/statistics/matched_prediction.py','tests/test_casebooks_readings.py','tools/run_casebooks_readings.py','data/metadata/E019_source_manifest_v2.json','data/raw/E018_sources/casebooks_entities.dtd','results/E019/report_artifact_manifest.json','results/E019/v1/results.json']
 result={'status':'complete','created_at':datetime.now(timezone.utc).isoformat(),'provenance':{'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'new_predictive_or_entropy_outcomes':False},'summary':summary,'elapsed_seconds':time.perf_counter()-start,'local_artifacts':{p.relative_to(R).as_posix():sha(p) for p in local.iterdir()},'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()}};dump(out/'results.json',result);print(json.dumps(summary,indent=2));print('Elapsed',round(result['elapsed_seconds'],3))
if __name__=='__main__':main()
