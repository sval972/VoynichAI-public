"""E095 closed-space final-support profile certificates."""
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,readgz
from src.statistics.final_profile import profile_envelope
OUT=ROOT/'results/E095/v1'
def main():
 assert not OUT.exists();reg=load('data/metadata/E095_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E095_preregistration.json'),hashes={p:sha(p) for p in ['tools/run_final_profile.py','src/statistics/final_profile.py','tests/test_final_profile.py']}));summary=[]
 for ci,old in enumerate(load('results/E094/v1/summary.json')['configurations'],1):
  graph=load(f'results/E084/v2/configuration_{ci:02}.json')['graph'];allsub=readgz(f'results/E094/v1/subsets_{ci:02}.jsonl.gz');endpoints={}
  for mode in ['MISSING_ALLOWED','OBSERVED_FIVE']:
   feasible=old['mechanisms'][mode]['feasible'];subsets=[r['indices'] for r in allsub if (r['cardinality']>=old['required_observed_finals'] if mode=='MISSING_ALLOWED' else r['cardinality']==5)] if feasible else [];r=profile_envelope(subsets,graph['alphabet'],graph['frequency'],feasible);assert len(r['profiles'])==old['mechanisms'][mode]['feasible_subsets'];endpoints[mode]=r
  row=dict(configuration=old['configuration'],denominators=old['denominators'],mechanisms=endpoints);dump(OUT/f'configuration_{ci:02}.json',row);summary.append(dict(configuration=row['configuration'],words=row['denominators']['tokens'],mechanisms={m:{k:v for k,v in r.items() if k!='profiles'} for m,r in endpoints.items()}))
 controls={}
 for name,c in load('results/E094/v1/summary.json')['controls'].items():
  pairs=sorted(c['per_final'].items(),key=lambda x:(-x[1],x[0]));controls[name]=dict(words=c['words'],ranked=[dict(rank=i+1,unit=u,count=n,rate=dict(numerator=n,denominator=c['words'])) for i,(u,n) in enumerate(pairs)],tied_counts=sorted({n for u,n in pairs if sum(v==n for k,v in pairs)>1},reverse=True))
 dump(OUT/'summary.json',dict(configurations=summary,controls=controls,main_holdout_used=False));print('Primary',[(r['configuration'],{m:x['coordinate_maxima'] for m,x in r['mechanisms'].items()}) for r in summary if '|strict-v1|witness_matched|' in r['configuration']],flush=True);print('Controls',controls,flush=True)
if __name__=='__main__':main()
