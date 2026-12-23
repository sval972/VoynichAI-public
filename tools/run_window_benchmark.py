"""E015 same-window-budget observed-source benchmark, fixed representations."""
import argparse,gzip,json,platform,sys,time,traceback,unicodedata
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_variant_placement import check_priors as older
from tools.run_abbreviation_pairs import gz,savegz
from tools.run_development_models import load,sha,dump,json_line,get_views,csv_write
from tools.run_unit_audit import RULES
from src.corpus.atomic_units import UnitMap
from src.statistics.window_benchmark import windows,mark_units,sample_indices,token_statistics,aggregate,digest
from src.statistics.edge_coupling import joint_counts,mutual_information,count_rows,summarize
from src.statistics.development_models import seeded
METRICS=['mean_units','distinct_fraction','unigram_entropy_bits','within_conditional_entropy_bits','raw_mi_bits','corrected_mi_bits']
BUDGETS=[128,256];SAMPLES=32;REFERENCES=100

def check_priors():
 older();r=load('results/E014/v1/results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(R/'results/E014/v1'/p)==h,p
 for p,h in load('results/E014/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def get_families():
 families={};folds=load('data/metadata/E005_development_folds.json')['folds']
 for name,records in sorted(get_views().items()):
  assert all(r['split']=='train' and r['folio_group'] in folds for r in records)
  segments=[{'segment_id':r['locus_id'],'group_id':r['folio_group'],'content':r['tokens']} for r in records];pool,support,fingerprint=windows(segments)
  families[name]={'pool':pool,'support':support,'fingerprint':fingerprint,'source':'native','forms':None}
 rows={r['record_id']:r for r in gz(R/'data/processed/E013/v1/aligned_records.jsonl.gz') if r['status']=='accepted'};runs=gz(R/'results/E013/v1/runs.jsonl.gz')
 segments=[{'segment_id':r['run_id'],'group_id':r['page_event_path'],'content':r['record_ids']} for r in runs];pool,support,fingerprint=windows(segments)
 families['CW']={'pool':pool,'support':support,'fingerprint':fingerprint,'source':'historical','forms':rows}
 return families

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E015/v1');a=ap.parse_args();out=(R/a.output).resolve();assert out.is_relative_to(R)
 if out.exists():raise FileExistsError('Preserve previous/partial output')
 start=time.perf_counter();check_priors();families=get_families();out.mkdir(parents=True)
 paths=['experiments/E015_windows_protocol_v1.md','src/statistics/window_benchmark.py','tests/test_window_benchmark.py','tools/run_window_benchmark.py','src/statistics/variant_placement.py','src/statistics/edge_coupling.py','src/statistics/development_models.py','src/corpus/atomic_units.py','tools/run_development_models.py','tools/run_unit_audit.py','data/processed/loci.jsonl','data/metadata/folio_split.json','data/metadata/E005_development_folds.json','results/E014/report_artifact_manifest.json','results/E014/v1/results.json','data/processed/E013/v1/aligned_records.jsonl.gz','results/E013/v1/runs.jsonl.gz']+['data/raw/E008_sources/'+x for x in RULES.values()]
 prov={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'unicode_database':unicodedata.unidata_version,'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'budgets':BUDGETS,'samples':SAMPLES,'references':REFERENCES}
 dump(out/'provenance.json',prov);configs={};allstatistics={};familymeta={}
 try:
  for name,family in families.items():
   fdir=out/name.replace('|','_');fdir.mkdir();pool=family['pool'];public=[{k:v for k,v in w.items() if k!='content'}|{'content_sha256':digest(w['content'])} for w in pool]
   savegz(fdir/'candidate_windows.jsonl.gz',public);samples=[]
   if family['support']['pass']:
    for budget in BUDGETS:
     for rep in range(SAMPLES):samples.append({'budget':budget,'sample':rep,'indices':sample_indices(len(pool),family['fingerprint'],budget,rep)})
   savegz(fdir/'samples.jsonl.gz',samples);meta={'source':family['source'],'fingerprint':family['fingerprint'],'support':family['support']};dump(fdir/'family.json',meta);familymeta[name]=meta
   settings=[('facs','C'),('facs','M'),('dipl','C'),('dipl','M')] if name=='CW' else [('native','EVA'),('native','STA')]
   mapper=None if name=='CW' else UnitMap.read(R/'data/raw/E008_sources'/RULES[name.split('|')[0]])
   for level,unit in settings:
    config=name+'|'+level+'|'+unit;cdir=fdir/(level+'_'+unit);cdir.mkdir();statistics=[];cache={}
    def encoded(form):
     if form not in cache:
      if unit in ['C','EVA']:value=list(form)
      elif unit=='M':value=mark_units(form);assert ''.join(value)==form
      else:value=mapper.encode(form)[0];assert mapper.decode(value)==form
      cache[form]=value
     return cache[form]
    with gzip.open(cdir/'sample_results.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as f:
     for sample in samples:
      budget=sample['budget'];rep=sample['sample'];chosen=[pool[i] for i in sample['indices']];forms_by_window=[w['content'] if name!='CW' else [family['forms'][i][level] for i in w['content']] for w in chosen]
      forms=[x for w in forms_by_window for x in w];units_by_window=[[encoded(x) for x in w] for w in forms_by_window];units=[x for w in units_by_window for x in w]
      ts=token_statistics(forms,units);lines=[([w[i][-1] for i in range(3)],[w[i+1][0] for i in range(3)]) for w in units_by_window];counts=joint_counts(lines);raw=mutual_information(counts);refs=[]
      assert sum(counts.values())==3*budget and ts['tokens']==4*budget
      for j in range(REFERENCES):
       cc=joint_counts(lines,seeded('E015-right-edge-v1',budget,rep,j));val=mutual_information(cc);refs.append({'reference':j,'mi_bits':val,'joint_counts_sha256':digest(count_rows(cc))})
      edge=summarize(raw,[x['mi_bits'] for x in refs]);saved={'budget':budget,'sample':rep,'source_groups':len({w['group_id'] for w in chosen}),'token_statistics':ts,'edge':edge,'raw_edge_counts':count_rows(counts),'references':refs};json_line(f,saved)
      statistics.append({'budget':budget,'sample':rep,'source_groups':saved['source_groups'],**{k:ts[k] for k in METRICS if k in ts},**{k:edge[k] for k in METRICS if k in edge}})
    summaries={str(budget):{metric:aggregate([x[metric] for x in statistics if x['budget']==budget]) for metric in METRICS} for budget in BUDGETS} if samples else {}
    result={'config':config,'family':name,'level':level,'unit':unit,'status':'complete' if samples else 'failed_support','summary':summaries,'artifacts':{p.name:sha(p) for p in cdir.iterdir() if p.is_file()}}
    dump(cdir/'results.json',result);configs[config]={'path':(cdir/'results.json').relative_to(R).as_posix(),'sha256':sha(cdir/'results.json'),'summary':summaries};allstatistics[config]=statistics
    dump(out/'progress.json',{'status':'running','completed_configurations':list(configs)});print('Completed '+config,flush=True)
  # Keep every source/unit/budget/sample contrast; identical IT views are controls, not extra works.
  paired=[];cross=[]
  def contrasts(a,b,kind,metrics):
   aa={(x['budget'],x['sample']):x for x in allstatistics[a]};bb={(x['budget'],x['sample']):x for x in allstatistics[b]};assert set(aa)==set(bb) or not aa or not bb
   return [{'kind':kind,'a':a,'b':b,'budget':k[0],'sample':k[1],**{metric:aa[k][metric]-bb[k][metric] for metric in metrics}} for k in sorted(set(aa)&set(bb))]
  for name in families:
   if name=='CW':
    for level in ['facs','dipl']:paired+=contrasts('CW|'+level+'|M','CW|'+level+'|C','unit_M_minus_C',METRICS)
    for unit in ['C','M']:paired+=contrasts('CW|dipl|'+unit,'CW|facs|'+unit,'expansion_dipl_minus_facs',METRICS)
   else:paired+=contrasts(name+'|native|STA',name+'|native|EVA','unit_STA_minus_EVA',METRICS)
  for native in [k for k in configs if not k.startswith('CW|')]:
   for history in [k for k in configs if k.startswith('CW|')]:cross+=contrasts(native,history,'native_minus_historical',['corrected_mi_bits','within_conditional_entropy_bits','distinct_fraction'])
  csv_write(out/'paired_contrasts.csv',paired);csv_write(out/'cross_source_contrasts.csv',cross);summary={}
  for row in cross:
   key=row['a']+' minus '+row['b']+' @'+str(row['budget']);summary.setdefault(key,[]).append(row)
  dump(out/'cross_source_summary.json',{k:{m:aggregate([r[m] for r in rs]) for m in ['corrected_mi_bits','within_conditional_entropy_bits','distinct_fraction']} for k,rs in summary.items()})
  dump(out/'statistics.json',allstatistics)
  result={'status':'complete','provenance':prov,'families':familymeta,'configurations':configs,'sample_analyses':sum(len(s) for s in allstatistics.values()),'cross_source_contrast_rows':len(cross),'paired_contrast_rows':len(paired),'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}}
  dump(out/'results.json',result);print('Complete',result['sample_analyses'],'analyses;',round(result['elapsed_seconds'],2),'seconds',flush=True)
 except Exception:
  dump(out/'failure.json',{'status':'failed_stop_interpretation','traceback':traceback.format_exc()});raise
if __name__=='__main__':main()
