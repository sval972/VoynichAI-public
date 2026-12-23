"""E014 fixed two-scheme variant-placement randomization."""
import argparse,array,gzip,hashlib,json,platform,sys,time
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_abbreviation_pairs import check_priors as older,gz,savegz
from tools.run_development_models import load,sha,dump,json_line
from src.statistics.variant_placement import cells,pair_indices,support,assignment,counts,summarize
from src.statistics.edge_coupling import mutual_information,count_rows
from src.statistics.development_models import seeded

def check_priors():
 older();r=load('results/E013/v1/results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(R/'results/E013/v1'/p)==h,p
 for p,h in r['local_record_artifacts'].items():assert sha(p)==h,p
 for p,h in load('results/E013/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E014/v1');a=ap.parse_args();out=(R/a.output).resolve();assert out.is_relative_to(R)
 if out.exists():raise FileExistsError('Preserve previous/partial output')
 start=time.perf_counter();check_priors();allrows=gz(R/'data/processed/E013/v1/aligned_records.jsonl.gz');rows=[r for r in allrows if r['status']=='accepted'];runs=gz(R/'results/E013/v1/runs.jsonl.gz');pairs=pair_indices(rows,runs);forms=[r['facs'] for r in rows];expanded=[r['dipl'] for r in rows]
 facs=counts(forms,pairs);dipl=counts(expanded,pairs);observed=mutual_information(facs);expandedmi=mutual_information(dipl)
 previous=load('results/E013/v1/edge_summary.json');assert observed==previous['facs']['raw_mi_bits'] and expandedmi==previous['dipl']['raw_mi_bits'] and len(pairs)==previous['pairs']
 paths=['experiments/E014_variant_protocol_v1.md','src/statistics/variant_placement.py','tests/test_variant_placement.py','tools/run_variant_placement.py','src/statistics/edge_coupling.py','src/statistics/development_models.py','results/E013/report_artifact_manifest.json','results/E013/v1/results.json','data/processed/E013/v1/aligned_records.jsonl.gz','results/E013/v1/runs.jsonl.gz','results/E013/v1/edge_summary.json']
 out.mkdir(parents=True);provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'source_sha256':sha('data/raw/E012_sources/AM-242-fol.xml'),'codepoint_policy':'Same exact E013 forms'};dump(out/'provenance.json',provenance)
 dump(out/'occurrence_order.json',[r['record_id'] for r in rows]);dump(out/'observed.json',{'facs_counts':count_rows(facs),'dipl_counts':count_rows(dipl),'facs_raw_mi':observed,'dipl_raw_mi':expandedmi,'pairs':len(pairs)})
 results={}
 for scheme in ['W','WP']:
  cs=cells(rows,scheme);sup=support(cs,pairs);folder=out/scheme;folder.mkdir();savegz(folder/'cells.jsonl.gz',cs)
  recipients=[i for c in cs if c['mutable'] for i in c['indices']];dump(folder/'assignment_format.json',{'format':'Concatenated per-reference little-endian uint32 donor occurrence indices in gzip; 200 references when support passes','values_per_reference':len(recipients),'recipient_indices':recipients,'occurrence_order':'../occurrence_order.json','immutable_rule':'Unlisted recipients retain their own occurrence index'})
  answer={'support':sup,'summary':None};reference=[]
  if sup['pass']:
   with gzip.open(folder/'donors.u32le.gz','wb',compresslevel=3) as df,gzip.open(folder/'joint_tables.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as tf:
    for rep in range(200):
     donors,stored=assignment(cs,len(rows),seeded('E014-variant-v1',provenance['source_sha256'],scheme,rep));data=array.array('I',stored);assert data.itemsize==4
     if sys.byteorder!='little':data.byteswap()
     blob=data.tobytes();df.write(blob);c=counts(forms,pairs,donors);mi=mutual_information(c)
     reference.append({'reference':rep,'raw_mi':mi,'minus_expanded_mi':mi-expandedmi,'assignment_sha256':hashlib.sha256(blob).hexdigest(),'changed_token_occurrences':sum(forms[i]!=forms[j] for i,j in enumerate(donors))})
     json_line(tf,{'reference':rep,'counts':count_rows(c)})
   answer['summary']=summarize([x['raw_mi'] for x in reference],observed,expandedmi)
  dump(folder/'references.json',reference);dump(folder/'summary.json',answer)
  answer['artifacts']={p.relative_to(out).as_posix():sha(p) for p in folder.iterdir()};results[scheme]=answer
 result={'status':'complete','provenance':provenance,'source_occurrences':len(rows),'runs':len(runs),'pairs':len(pairs),'observed_raw_mi':observed,'expanded_raw_mi':expandedmi,'schemes':results,'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}}
 dump(out/'results.json',result);print(json.dumps({k:{a:b for a,b in v.items() if a!='artifacts'} for k,v in results.items()},indent=2));print('Seconds',result['elapsed_seconds'])
if __name__=='__main__':main()
