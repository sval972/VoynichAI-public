"""Run E013 once per fresh output directory; no source/model tuning."""
import argparse,gzip,json,sys,time,platform,math
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_development_models import load,sha,dump,json_line
from tools.run_historical_structure import check_priors as older
from src.corpus.structured_tei import parse
from src.corpus.abbreviation_pairs import build,public_row,token_stats,conditional
from src.statistics.edge_coupling import edges,joint_counts,mutual_information,summarize,count_rows
from src.statistics.development_models import seeded

def check_priors():
 older();r=load('results/E012/v2/results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(ROOT/'results/E012/v2'/p)==h,p
 for p,h in r['local_record_artifacts'].items():assert sha(p)==h,p
 for p,h in load('results/E012/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def gz(path):
 with gzip.open(path,'rt',encoding='utf-8') as f:return [json.loads(s) for s in f]
def savegz(path,rows):
 with gzip.open(path,'wt',encoding='utf-8',compresslevel=3) as f:
  for row in rows:json_line(f,row)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E013/v1');ap.add_argument('--records-output',default='data/processed/E013/v1');a=ap.parse_args()
 out=(ROOT/a.output).resolve();local=(ROOT/a.records_output).resolve()
 assert out.is_relative_to(ROOT) and local.is_relative_to(ROOT)
 if out.exists() or local.exists():raise FileExistsError('Preserve previous/partial outputs')
 start=time.perf_counter();check_priors();raw=ROOT/'data/raw/E012_sources/AM-242-fol.xml';ent=ROOT/'data/raw/E012_sources/menota-entities.txt'
 root,_=parse(raw.read_bytes(),{'https://www.menota.org/menota-entities.txt':ent.read_bytes()})
 records=gz(ROOT/'data/processed/E012/v2/word_records.jsonl.gz');rows,events,runs=build(root,records);byid={r['record_id']:r for r in rows}
 out.mkdir(parents=True);local.mkdir(parents=True)
 paths=['experiments/E013_abbreviation_protocol_v1.md','src/corpus/abbreviation_pairs.py','tests/test_abbreviation_pairs.py','tools/run_abbreviation_pairs.py','src/corpus/structured_tei.py','src/statistics/edge_coupling.py','src/statistics/development_models.py','results/E012/report_artifact_manifest.json','results/E012/v2/results.json','data/processed/E012/v2/word_records.jsonl.gz','data/raw/E012_sources/AM-242-fol.xml','data/raw/E012_sources/menota-entities.txt','logs/setup_scripts/inspect_E013_markup.py']
 prov={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'source':'AM-242-fol 0.9.9','unicode_policy':'Exact resolved codepoints; no normalization or case folding'}
 dump(out/'provenance.json',prov);savegz(local/'aligned_records.jsonl.gz',rows);savegz(out/'alignment_inventory.jsonl.gz',map(public_row,rows));savegz(out/'source_events.jsonl.gz',events);savegz(out/'runs.jsonl.gz',runs)
 accepted=[r for r in rows if r['status']=='accepted'];changed=[r for r in accepted if r['class']=='marked_changed'];stats={}
 for pool,rs in [('all_accepted',accepted),('changed_marked',changed)]:
  stats[pool]={level:token_stats([r[level] for r in rs]) for level in ['facs','dipl']}
  stats[pool]['delta_dipl_minus_facs']={k:stats[pool]['dipl'][k]-stats[pool]['facs'][k] for k in stats[pool]['facs'] if k!='counts' and stats[pool]['facs'][k] is not None and stats[pool]['dipl'][k] is not None}
 dump(out/'token_statistics.json',stats)
 mapping=Counter((s['facs']['text'],s['dipl']['text']) for r in accepted for s in r['spans']);groups={a:sum(x==a for x,y in mapping) for a,b in mapping}
 dump(local/'span_mapping.json',[[a,b,n] for (a,b),n in sorted(mapping.items())])
 dump(out/'span_mapping.json',{'pairs_sha256':[[__import__('hashlib').sha256(a.encode()).hexdigest(),__import__('hashlib').sha256(b.encode()).hexdigest(),n,len(a),len(b)] for (a,b),n in sorted(mapping.items())],
  'occurrences':sum(mapping.values()),'unique_signs':len(groups),'unique_pairs':len(mapping),'signs_with_multiple_expansions':sum(n>1 for n in groups.values()),'expansions_per_sign_distribution':dict(sorted(Counter(groups.values()).items())),
  'expansion_given_sign_entropy_bits':conditional(mapping)})
 n2=sum(len(r['record_ids'])>=2 for r in runs);pairs=sum(max(0,len(r['record_ids'])-1) for r in runs);gate=n2>=100 and pairs>=1000;edge={'support_pass':gate,'runs_at_least_two_tokens':n2,'pairs':pairs,
 'informative_runs_at_least_three_tokens':sum(len(r['record_ids'])>=3 for r in runs),'pairs_in_informative_runs':sum(len(r['record_ids'])-1 for r in runs if len(r['record_ids'])>=3)}
 tables=[]
 if gate:
  for level in ['facs','dipl']:
   lines=[edges([byid[i][level] for i in r['record_ids']]) for r in runs];counts=joint_counts(lines);rawmi=mutual_information(counts);perms=[]
   tables.append({'level':level,'reference':None,'counts':count_rows(counts),'mi_bits':rawmi})
   for rep in range(100):
    c=joint_counts(lines,seeded('E013-right-edge-v1',sha(raw),rep));mi=mutual_information(c);perms.append(mi);tables.append({'level':level,'reference':rep,'counts':count_rows(c),'mi_bits':mi})
   edge[level]=summarize(rawmi,perms)
  edge['delta_dipl_minus_facs']={k:edge['dipl'][k]-edge['facs'][k] for k in ['raw_mi_bits','permutation_mean_bits','corrected_mi_bits']}
 savegz(out/'edge_tables.jsonl.gz',tables);dump(out/'edge_summary.json',edge)
 coverage={'source_records':len(rows),'accepted':len(accepted),'excluded':len(rows)-len(accepted),'classes':dict(Counter(r.get('class','excluded') for r in rows)),
 'exclusion_reasons':dict(Counter(r['reason'] for r in rows if r['status']=='excluded')),'runs':len(runs),'run_length_distribution':dict(sorted(Counter(len(r['record_ids']) for r in runs).items())),
 'source_page_occurrences':len({r['page_event_path'] for r in rows}),'accepted_page_occurrences':len({r['page_event_path'] for r in accepted}),
 'barriers':dict(Counter(e['reason'] for e in events if e['kind']=='barrier'))}
 dump(out/'coverage.json',coverage)
 result={'status':'complete','provenance':prov,'coverage':coverage,'edge_summary':edge,'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()},'local_record_artifacts':{p.relative_to(ROOT).as_posix():sha(p) for p in local.iterdir()}}
 dump(out/'results.json',result);print(json.dumps({k:v for k,v in coverage.items() if k not in ['run_length_distribution','barriers']},indent=2));print(json.dumps(edge,indent=2));print('Seconds',result['elapsed_seconds'])
if __name__=='__main__':main()
