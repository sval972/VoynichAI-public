"""E016 change only reference scope on exact E015 observations."""
import argparse,gzip,platform,sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_window_benchmark import check_priors as older,get_families
from tools.run_development_models import load,sha,dump,json_line,csv_write
from tools.run_abbreviation_pairs import gz,savegz
from tools.run_unit_audit import RULES
from src.corpus.atomic_units import UnitMap
from src.statistics.window_benchmark import mark_units,digest,aggregate
from src.statistics.reference_scope import groups,edge_columns,joint,group_summary,references,SCOPES
from src.statistics.edge_coupling import mutual_information,count_rows

def check_priors():
 older();r=load('results/E015/v1/results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(R/'results/E015/v1'/p)==h,p
 for p,h in load('results/E015/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E016/v1');a=ap.parse_args();out=(R/a.output).resolve();assert out.is_relative_to(R)
 if out.exists():raise FileExistsError('Preserve previous/partial result')
 start=time.perf_counter();check_priors();previous=load('results/E015/v1/results.json');families=get_families();out.mkdir(parents=True)
 paths=['experiments/E016_reference_protocol_v1.md','src/statistics/reference_scope.py','tests/test_reference_scope.py','tools/run_reference_scope.py','tools/run_window_benchmark.py','src/statistics/window_benchmark.py','src/statistics/edge_coupling.py','src/statistics/development_models.py','src/corpus/atomic_units.py','results/E015/report_artifact_manifest.json','results/E015/v1/results.json']
 prov={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'scopes':SCOPES,'new_references_per_sample_scope':100,'window_reference':'Exact E015 reuse'};dump(out/'provenance.json',prov)
 samples={};allgroups={};configs={};stats={}
 for name,family in families.items():
  fdir=out/name.replace('|','_');fdir.mkdir();samples[name]=gz(R/'results/E015/v1'/name.replace('|','_')/'samples.jsonl.gz');allgroups[name]={};grouprows=[]
  assert family['fingerprint']==previous['families'][name]['fingerprint'] and family['support']==previous['families'][name]['support']
  for sample in samples[name]:
   chosen=[family['pool'][i] for i in sample['indices']];key=sample['budget'],sample['sample'];allgroups[name][key]={scope:groups(chosen,scope) for scope in SCOPES}
   for scope,g in allgroups[name][key].items():grouprows.append({'budget':key[0],'sample':key[1],'scope':scope,'groups':g,'summary':group_summary(g)})
  savegz(fdir/'groups.jsonl.gz',grouprows)
 try:
  for config,oldinfo in previous['configurations'].items():
   old=load(oldinfo['path']);name=old['family'];level=old['level'];unit=old['unit'];family=families[name];folder=out/name.replace('|','_')/(level+'_'+unit);folder.mkdir();oldrows=gz((R/oldinfo['path']).parent/'sample_results.jsonl.gz');cache={};mapper=None if name=='CW' else UnitMap.read(R/'data/raw/E008_sources'/RULES[name.split('|')[0]])
   def encode(form):
    if form not in cache:cache[form]=list(form) if unit in ['C','EVA'] else (mark_units(form) if unit=='M' else mapper.encode(form)[0])
    return cache[form]
   statistics=[]
   with gzip.open(folder/'sample_results.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as f:
    for sample,oldrow in zip(samples[name],oldrows):
     key=sample['budget'],sample['sample'];assert key==(oldrow['budget'],oldrow['sample']);chosen=[family['pool'][i] for i in sample['indices']];forms=[w['content'] if name!='CW' else [family['forms'][i][level] for i in w['content']] for w in chosen];unitwindows=[[encode(t) for t in w] for w in forms];left,right=edge_columns(unitwindows)
     for scope in SCOPES:
      grouped=allgroups[name][key][scope];rawcounts=joint(left,right,grouped);assert count_rows(rawcounts)==oldrow['raw_edge_counts'];assert mutual_information(rawcounts)==oldrow['edge']['raw_mi_bits']
      if scope=='WINDOW':edge,refs=oldrow['edge'],oldrow['references']
      else:edge,refs=references(left,right,grouped,scope,*key)
      assert edge['raw_mi_bits']==oldrow['edge']['raw_mi_bits'];delta=edge['corrected_mi_bits']-oldrow['edge']['corrected_mi_bits']
      assert abs(delta-(oldrow['edge']['permutation_mean_bits']-edge['permutation_mean_bits']))<1e-14
      row={'budget':key[0],'sample':key[1],'scope':scope,'grouping_sha256':digest(grouped),'group_summary':group_summary(grouped),'raw_counts_sha256':digest(count_rows(rawcounts)),'edge':edge,'references':refs,'contrast_minus_window':delta};json_line(f,row)
      statistics.append({'budget':key[0],'sample':key[1],'scope':scope,'raw_mi_bits':edge['raw_mi_bits'],'reference_mean':edge['permutation_mean_bits'],'reference_contrast':edge['corrected_mi_bits'],'contrast_minus_window':delta})
   summary={scope:{str(budget):{m:aggregate([x[m] for x in statistics if x['scope']==scope and x['budget']==budget]) for m in ['raw_mi_bits','reference_mean','reference_contrast','contrast_minus_window']} for budget in [128,256]} for scope in SCOPES} if oldrows else {}
   result={'config':config,'family':name,'level':level,'unit':unit,'status':'complete' if oldrows else 'failed_E015_support','summary':summary,'artifacts':{p.name:sha(p) for p in folder.iterdir() if p.is_file()}}
   dump(folder/'results.json',result);configs[config]={'path':(folder/'results.json').relative_to(R).as_posix(),'sha256':sha(folder/'results.json'),'summary':summary};stats[config]=statistics
   dump(out/'progress.json',{'status':'running','completed_configurations':list(configs)});print('Completed '+config,flush=True)
  lookup={c:{(r['budget'],r['sample'],r['scope']):r for r in rs} for c,rs in stats.items()};cross=[];paired=[]
  def contrast(a,b,kind):
   return [{'kind':kind,'a':a,'b':b,'budget':key[0],'sample':key[1],'scope':key[2],**{m:lookup[a][key][m]-lookup[b][key][m] for m in ['raw_mi_bits','reference_mean','reference_contrast']}} for key in sorted(set(lookup[a])&set(lookup[b]))]
  for a in stats:
   if a.startswith('CW|'):continue
   for b in stats:
    if b.startswith('CW|'):cross+=contrast(a,b,'native_minus_historical')
  for unit in ['C','M']:paired+=contrast('CW|dipl|'+unit,'CW|facs|'+unit,'expanded_minus_abbreviated')
  csv_write(out/'cross_source_contrasts.csv',cross);csv_write(out/'expansion_contrasts.csv',paired)
  grouped={}
  for row in cross:grouped.setdefault(row['a']+' minus '+row['b']+' @'+str(row['budget'])+' '+row['scope'],[]).append(row)
  dump(out/'cross_source_summary.json',{key:{m:aggregate([r[m] for r in rs]) for m in ['raw_mi_bits','reference_mean','reference_contrast']} for key,rs in grouped.items()});dump(out/'statistics.json',stats)
  result={'status':'complete','provenance':prov,'configurations':configs,'sample_scope_analyses':sum(len(x) for x in stats.values()),'cross_source_rows':len(cross),'expansion_rows':len(paired),'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}}
  dump(out/'results.json',result);print('Complete',result['sample_scope_analyses'],'analyses;',round(result['elapsed_seconds'],2),'seconds',flush=True)
 except Exception:
  dump(out/'failure.json',{'status':'failed_stop_interpretation','traceback':traceback.format_exc()});raise
if __name__=='__main__':main()
