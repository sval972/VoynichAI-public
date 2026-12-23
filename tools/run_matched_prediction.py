"""E017 matched source-group prediction and fixed synthetic calibration."""
import argparse,gzip,math,platform,sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_reference_scope import check_priors as older
from tools.run_window_benchmark import get_families
from tools.run_abbreviation_pairs import gz,savegz
from tools.run_development_models import load,sha,dump,json_line,csv_write
from tools.run_unit_audit import RULES
from src.corpus.atomic_units import UnitMap
from src.statistics.window_benchmark import mark_units,aggregate
from src.statistics.matched_prediction import BoundaryPredictor,examples,evaluate,historical_folds,fold_support,draws,synthetic,population_mi,MODELS
GAINS=['U_minus_CTX','U_minus_EDGE','CTX_minus_EDGE']

def check_priors():
 older();r=load('results/E016/v1/results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(R/'results/E016/v1'/p)==h,p
 for p,h in load('results/E016/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def summarize(rows):
 out={}
 for budget in [128,512]:
  rs=[r for r in rows if r['budget']==budget]
  if not rs:continue
  total=sum(x['score']['boundaries'] for x in rs);known=sum(x['score']['known_boundaries'] for x in rs);kb={m:math.fsum(x['score']['known_bits'][m] for x in rs) for m in MODELS}
  out[str(budget)]={'gains':{g:aggregate([x['score']['gain'][g] for x in rs]) for g in GAINS},'losses':{m:aggregate([x['score']['bits_per_boundary'][m] for x in rs]) for m in MODELS},
   'evaluation_boundaries':total,'known_boundaries':known,'unknown_targets':total-known,'unknown_rate':(total-known)/total,'known_loss':{m:kb[m]/known if known else None for m in MODELS},'known_primary_gain':(kb['CTX']-kb['EDGE'])/known if known else None,
   'unseen_contexts':{k:sum(x['score'][k] for x in rs) for k in ['unseen_control','unseen_edge_context','unseen_ending']},
   'fold_mean_gains':{str(f):{g:math.fsum(x['score']['gain'][g] for x in rs if x.get('fold')==f)/sum(x.get('fold')==f for x in rs) for g in GAINS} for f in sorted({x['fold'] for x in rs if 'fold' in x})}}
 return out

def fit_one(training,evaluation,key,model_file,pred_file):
 te=examples(training);ee=examples(evaluation);model=BoundaryPredictor(te);score,predictions=evaluate(model,ee);snapshot=model.snapshot();json_line(model_file,{**key,'model':snapshot});json_line(pred_file,{**key,'examples':ee,'predictions':predictions})
 return {**key,'score':score,'alphabet_with_unknown':model.A,'nominal_parameters':snapshot['nominal_parameters']}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E017/v1');a=ap.parse_args();out=(R/a.output).resolve();assert out.is_relative_to(R)
 if out.exists():raise FileExistsError('Preserve prior or partial outputs')
 start=time.perf_counter();check_priors();families=get_families();nativefolds=load('data/metadata/E005_development_folds.json')['folds'];out.mkdir(parents=True)
 paths=['experiments/E017_prediction_protocol_v1.md','src/statistics/matched_prediction.py','tests/test_matched_prediction.py','tools/run_matched_prediction.py','tools/run_window_benchmark.py','src/statistics/window_benchmark.py','src/statistics/development_models.py','src/corpus/atomic_units.py','data/metadata/E005_development_folds.json','results/E016/report_artifact_manifest.json','results/E016/v1/results.json','results/E015/v1/results.json']
 provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'fit_budgets':[128,512],'evaluation_windows':64,'repetitions_per_fold':16,'models':MODELS,'alpha':.5,'strength':20.};dump(out/'provenance.json',provenance)
 familymeta={};selections={};configs={};allstats={}
 try:
  for name,family in families.items():
   folder=out/name.replace('|','_');folder.mkdir();pool=family['pool'];groupids={w['group_id'] for w in pool};folds=historical_folds(groupids) if name=='CW' else {g:nativefolds[g] for g in sorted(groupids)};assert set(folds.values())==set(range(5));support=fold_support(pool,folds);selected=[]
   if support['pass']:
    for fold in range(5):
     for rep in range(16):selected.append(draws(pool,folds,family['fingerprint'],fold,rep))
   dump(folder/'folds.json',folds);dump(folder/'support.json',support);savegz(folder/'draws.jsonl.gz',selected);selections[name]=selected;familymeta[name]={'fingerprint':family['fingerprint'],'support':support}
  # Synthetic calibration is fixed and never used to adjust real-data parameters.
  sd=out/'synthetic';sd.mkdir();synthetic_scores=[]
  with gzip.open(sd/'streams.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as sf,gzip.open(sd/'models.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as mf,gzip.open(sd/'predictions.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as pf:
   for k in [8,32]:
    for eta in [0.0,.25]:
     for rep in range(32):
      training,evaluation=synthetic(k,eta,rep);key={'alphabet_size':k,'eta':eta,'repetition':rep};json_line(sf,{**key,'training':training,'evaluation':evaluation,'population_mi':population_mi(k,eta)})
      for budget in [128,512]:synthetic_scores.append(fit_one(training[:budget],evaluation,{**key,'budget':budget},mf,pf))
  savegz(sd/'scores.jsonl.gz',synthetic_scores);ss={str(k)+'|'+str(eta):{'population_mi':population_mi(k,eta),'summary':summarize([x for x in synthetic_scores if x['alphabet_size']==k and x['eta']==eta])} for k in [8,32] for eta in [0.0,.25]};dump(sd/'summary.json',ss);print('Completed fixed synthetic calibration',flush=True)
  for name,family in families.items():
   settings=[('facs','C'),('facs','M'),('dipl','C'),('dipl','M')] if name=='CW' else [('native','EVA'),('native','STA')];mapper=None if name=='CW' else UnitMap.read(R/'data/raw/E008_sources'/RULES[name.split('|')[0]])
   for level,unit in settings:
    config=name+'|'+level+'|'+unit;folder=out/name.replace('|','_')/(level+'_'+unit);folder.mkdir();cache={};scores=[]
    def encode(form):
     if form not in cache:
      val=list(form) if unit in ['C','EVA'] else (mark_units(form) if unit=='M' else mapper.encode(form)[0]);assert (''.join(val) if unit!='STA' else mapper.decode(val))==form;cache[form]=val
     return cache[form]
    def unitwindows(indices):
     chosen=[family['pool'][i] for i in indices];forms=[w['content'] if name!='CW' else [family['forms'][j][level] for j in w['content']] for w in chosen];return [[encode(t) for t in w] for w in forms]
    with gzip.open(folder/'models.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as mf,gzip.open(folder/'predictions.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as pf:
     for selection in selections[name]:
      evaluation=unitwindows(selection['evaluation'])
      for budget in [128,512]:
       key={'fold':selection['fold'],'repetition':selection['repetition'],'budget':budget};scores.append(fit_one(unitwindows(selection['fitting_'+str(budget)]),evaluation,key,mf,pf))
    savegz(folder/'scores.jsonl.gz',scores);summary=summarize(scores);result={'config':config,'family':name,'level':level,'unit':unit,'status':'complete' if scores else 'failed_support','summary':summary,'fits':len(scores),'artifacts':{p.name:sha(p) for p in folder.iterdir() if p.is_file()}}
    dump(folder/'results.json',result);configs[config]={'path':(folder/'results.json').relative_to(R).as_posix(),'sha256':sha(folder/'results.json'),'summary':summary,'status':result['status']};allstats[config]=scores
    dump(out/'progress.json',{'status':'running','completed_configurations':list(configs)});print('Completed '+config,flush=True)
  lookup={c:{(x['budget'],x['fold'],x['repetition']):x for x in xs} for c,xs in allstats.items()};cross=[];paired=[];learning=[]
  def contrast(a,b,kind):
   return [{'kind':kind,'a':a,'b':b,'budget':key[0],'fold':key[1],'repetition':key[2],'primary_gain_difference':lookup[a][key]['score']['gain']['CTX_minus_EDGE']-lookup[b][key]['score']['gain']['CTX_minus_EDGE']} for key in sorted(set(lookup[a])&set(lookup[b]))]
  for native in [c for c in configs if not c.startswith('CW|')]:
   for history in [c for c in configs if c.startswith('CW|')]:cross+=contrast(native,history,'native_minus_historical')
  for name in families:
   if name=='CW':
    for u in ['C','M']:paired+=contrast('CW|dipl|'+u,'CW|facs|'+u,'expanded_minus_abbreviated')
    for l in ['facs','dipl']:paired+=contrast('CW|'+l+'|M','CW|'+l+'|C','M_minus_C')
   else:paired+=contrast(name+'|native|STA',name+'|native|EVA','STA_minus_EVA')
  for c in configs:
   for key,x in lookup[c].items():
    if key[0]==512:
     small=lookup[c][(128,key[1],key[2])];learning.append({'config':c,'fold':key[1],'repetition':key[2],'large_minus_small_primary_gain':x['score']['gain']['CTX_minus_EDGE']-small['score']['gain']['CTX_minus_EDGE']})
  csv_write(out/'cross_source_contrasts.csv',cross);csv_write(out/'paired_contrasts.csv',paired);csv_write(out/'learning_contrasts.csv',learning);grouped={}
  for row in cross:grouped.setdefault(row['a']+' minus '+row['b']+' @'+str(row['budget']),[]).append(row['primary_gain_difference'])
  dump(out/'cross_source_summary.json',{k:aggregate(v) for k,v in grouped.items()});dump(out/'statistics.json',allstats);dump(out/'progress.json',{'status':'complete','completed_configurations':list(configs)})
  result={'status':'complete','provenance':provenance,'families':familymeta,'configurations':configs,'synthetic_summary':ss,'real_fits':sum(len(x) for x in allstats.values()),'synthetic_fits':len(synthetic_scores),'cross_source_rows':len(cross),'paired_rows':len(paired),'learning_rows':len(learning),'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}}
  dump(out/'results.json',result);print('Complete',result['real_fits'],'real fits and',result['synthetic_fits'],'synthetic;',round(result['elapsed_seconds'],2),'seconds',flush=True)
 except Exception:
  dump(out/'failure.json',{'status':'failed_stop_interpretation','traceback':traceback.format_exc()});raise
if __name__=='__main__':main()
