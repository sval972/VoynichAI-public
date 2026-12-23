from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,hashlib,random,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.corpus.arabic_electronic import chunks,runs
from src.statistics.matched_prediction import examples,BoundaryPredictor,evaluate
from tools.run_matched_prediction import summarize
OUT=Path('results/E116/v1');assert not OUT.exists();OUT.mkdir(parents=True);reg=load('data/metadata/E116_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
code=['tools/run_arabic_prediction.py','src/corpus/arabic_electronic.py','src/statistics/matched_prediction.py'];dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),code_hashes={p:sha(p) for p in code},calibration_group=reg['calibration_group'],closed_evaluation_group=reg['evaluation_group_closed']))
t=subprocess.run([sys.executable,'-m','unittest','tests.test_arabic_electronic','tests.test_matched_prediction'],capture_output=True,text=True,check=True);(OUT/'tests.txt').write_text(t.stdout+t.stderr,encoding='utf-8')
viewreg=load('data/metadata/E115_preregistration.json');nodes=readgz('results/E112/v1/nodes.jsonl.gz');ps=[r for r in nodes if r['tag']=='p' and r['book_path']==reg['calibration_group']];ledger=[];paragraphs=[];pools={'INCLUSIVE':[],'UNMARKED_PARAGRAPHS':[]}
for p in ps:
 text=p['inclusive_text'];flag=any(c in '<>[]' for c in text);ann=p['annotation_ids'];choice=any('/'+tag+'[' in a for a in ann for tag in ['choice','sic','corr']);views=[] if choice else ['INCLUSIVE']
 if not choice and not flag and not ann:views.append('UNMARKED_PARAGRAPHS')
 flags=dict(paragraph_literal_notation=flag,paragraph_annotation_ids=ann);cc=chunks(text,viewreg['letters'],viewreg['removed_marks']);paragraphs.append(dict(path=p['id'],source_byte_start=p['byte_start'],source_byte_end=p['byte_end'],source_raw_sha256=p['raw_sha256'],book_path=p['book_path'],view_eligibility=views,choice_excluded=choice,**flags));ledger.extend(dict(paragraph=p['id'],book_path=p['book_path'],**flags,**r) for r in cc)
 for ri,run in enumerate(runs(cc)):
  for j in range(len(run)//4):
   rr=run[4*j:4*j+4];w=dict(segment_id=p['id']+'|run:'+str(ri),group_id=p['book_path'],start=4*j,content=[r['normalized_core'] for r in rr],chunk_ordinals=[r['ordinal'] for r in rr],paragraph_id=p['id'],**flags)
   for view in views:pools[view].append(w)
savegz(OUT/'CALIBRATION_paragraphs.jsonl.gz',paragraphs);savegz(OUT/'CALIBRATION_chunks.jsonl.gz',ledger);result={}
for view,pool in pools.items():
 out=OUT/view;out.mkdir();savegz(out/'calibration_pool.jsonl.gz',pool);fit=readgz(f'results/E115/v1/{view}_pool.jsonl.gz');support=dict(fit_windows=len(fit),calibration_windows=len(pool),fit_groups=sorted({r['group_id'] for r in fit}),calibration_groups=sorted({r['group_id'] for r in pool}),pass_gate=len(fit)>=512 and len(pool)>=64);dump(out/'support.json',support);assert not set(support['fit_groups'])&set(support['calibration_groups'])
 if not support['pass_gate']:result[view]=dict(status='support_failed',support=support);continue
 ds=[];ms=[];pred=[];scores=[]
 for rep in range(16):
  seeds={role:int.from_bytes(hashlib.sha256(f'E116-v1|{view}|{rep}|{role}'.encode()).digest()[:16],'big') for role in ['fit','evaluation']};selected=random.Random(seeds['fit']).sample(range(len(fit)),512);ee=sorted(random.Random(seeds['evaluation']).sample(range(len(pool)),64));d=dict(repetition=rep,seeds=seeds,fit128=sorted(selected[:128]),fit512=sorted(selected),evaluation=ee);ds.append(d);ev=examples([[list(w) for w in pool[i]['content']] for i in ee])
  for budget in [128,512]:
   tr=examples([[list(w) for w in fit[i]['content']] for i in d['fit'+str(budget)]]);m=BoundaryPredictor(tr);s,pp=evaluate(m,ev);key=dict(repetition=rep,budget=budget);snap=m.snapshot();ms.append(dict(**key,model=snap));pred.append(dict(**key,examples=ev,predictions=pp));scores.append(dict(**key,score=s,alphabet_with_unknown=m.A,nominal_parameters=snap['nominal_parameters']))
 for name,rows in [('draws',ds),('models',ms),('predictions',pred),('scores',scores)]:savegz(out/(name+'.jsonl.gz'),rows)
 ss=summarize(scores);delta=ss['512']['gains']['CTX_minus_EDGE']['mean']-ss['128']['gains']['CTX_minus_EDGE']['mean'];result[view]=dict(status='complete',summary=ss,prediction_delta=delta,prediction_passed=delta>0,positive_draws={str(b):sum(r['budget']==b and r['score']['gain']['CTX_minus_EDGE']>0 for r in scores) for b in [128,512]},support=support);dump(out/'summary.json',result[view]);print(view,{b:ss[b]['gains']['CTX_minus_EDGE']['mean'] for b in ss},'budget_prediction',delta>0,flush=True)
dump(OUT/'summary.json',result);dump(Path('data/metadata/E116_exposure.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),preregistration='data/metadata/E116_preregistration.json',calibration_group_exposed=reg['calibration_group'],closed_evaluation_group=reg['evaluation_group_closed'],stage='Frozen calibration diagnostic; source-specific lexical counts and model outputs now exposed.',main_native_holdout_used=False));dump(OUT/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),calibration_paragraphs=len(ps),calibration_chunks=len(ledger),main_holdout_used=False));print('completed',len(ps),len(ledger),flush=True)
