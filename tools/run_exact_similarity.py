"""E023 exact expectations on unchanged E022 cells."""
import sys,json,gzip,time
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_conditional_similarity import check_priors as older
from tools.run_development_models import load,sha,dump
from src.statistics.exact_similarity import compute,aggregate,END

def check_priors():
 older();b=R/'results/E022/v2';r=load(b/'results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(b/p)==h,p
 for p,h in load('results/E022/failed_v1/failure_manifest.json')['hashes'].items():assert sha(p)==h,p
 for p,h in load('results/E022/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(x) for x in f]
def savegz(p,rows):
 raw=''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows).encode();p.write_bytes(gzip.compress(raw,compresslevel=3,mtime=0))

def main():
 start=time.perf_counter();check_priors();out=R/'results/E023/v1';assert not out.exists();out.mkdir(parents=True);old=load('results/E022/v2/results.json');paths=['experiments/E023_exact_support_protocol_v1.md','src/statistics/exact_similarity.py','src/statistics/conditional_similarity.py','tests/test_exact_similarity.py','tools/run_exact_similarity.py','results/E022/report_artifact_manifest.json','results/E022/v2/results.json'];prov={'time':datetime.now(timezone.utc).isoformat(),'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'new_references':0};dump(out/'provenance.json',prov);configs={};total=0
 for name,c in old['configurations'].items():
  view,unit=name.rsplit('|',1);base=R/'results/E022/v2'/view.replace('|','_')/unit;records=gz(base/'prepared.jsonl.gz');configs[name]={}
  for scope,previous in c['scopes'].items():
   cells=gz(base/scope/'cells.jsonl.gz');rows,nlaws=compute(records,cells);a=aggregate(rows);a['pairs']=len(rows);a['distinct_cell_pair_laws']=nlaws;a['monte_carlo_comparison']={}
   for weight in ['equal_group','pair_weighted']:
    a['monte_carlo_comparison'][weight]={}
    for e in END:
     saved=previous['summary'][weight][e];exact=a['aggregate'][weight][e]['expected']['value'];delta=saved['reference_mean']-exact;se=saved['reference_mean_mc_se'];a['monte_carlo_comparison'][weight][e]={'saved_mean':saved['reference_mean'],'exact_mean':exact,'saved_minus_exact':delta,'saved_mc_se':se,'difference_over_mc_se':delta/se if se else None}
   for e in END:assert a['support'][e]['mutable_pairs']<=previous['support']['affected_pairs']
   folder=out/view.replace('|','_')/unit/scope;folder.mkdir(parents=True);savegz(folder/'pair_laws.jsonl.gz',rows);dump(folder/'summary.json',a);configs[name][scope]={'path':folder.relative_to(R).as_posix(),'summary':a};total+=len(rows)
  print('Completed',name,round(time.perf_counter()-start,2),flush=True)
 r={'status':'complete','provenance':prov,'configurations':configs,'pair_laws':total,'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}};dump(out/'results.json',r);print('E023 complete',r['pair_laws'],round(r['elapsed_seconds'],2),flush=True)
if __name__=='__main__':main()
