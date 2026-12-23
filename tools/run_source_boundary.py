"""E103 fixed-model boundary prediction on already exposed fit-source groups."""
from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,time
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.corpus.source_boundary_windows import make_pool
from src.statistics.window_benchmark import digest
from src.statistics.matched_prediction import historical_folds,fold_support,draws,examples,BoundaryPredictor,evaluate
from tools.run_matched_prediction import summarize
OUT=root/'results/E103/v1'
def prepare():
 reg=load('data/metadata/E103_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 assert not OUT.exists();t=subprocess.run([sys.executable,'-m','unittest','tests.test_source_boundary_windows','tests.test_matched_prediction','tests.test_source_control_views','-v'],check=True,capture_output=True,text=True);OUT.mkdir(parents=True);(OUT/'tests.txt').write_text(t.stdout+t.stderr,encoding='utf-8');paths=['src/corpus/source_boundary_windows.py','tools/run_source_boundary.py','tests/test_source_boundary_windows.py'];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}))
def run(lang):
 out=OUT/lang;assert not out.exists();freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 out.mkdir();start=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));pars=readgz(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz');pool,counts,groups,runs=make_pool(pars,lang);allowed={lang+'|'+r['group'] for r in load('results/E087/v1/groups.json') if r['language']==lang and r['usage']=='fit'};assert set(groups)<=allowed;fp=digest(pool);folds=historical_folds(groups);support=fold_support(pool,folds);savegz(out/'pool.jsonl.gz',pool);savegz(out/'runs.jsonl.gz',runs);dump(out/'inventory.json',dict(counts=counts,group_windows={g:groups.get(g,0) for g in sorted(allowed)},fingerprint=fp));dump(out/'folds.json',folds);dump(out/'support.json',support);assert support['pass'],'No rescue for failed support'
 selections=[draws(pool,folds,fp,f,r) for f in range(5) for r in range(16)];savegz(out/'draws.jsonl.gz',selections);models=[];predictions=[];scores=[]
 def words(indices):return [[list(w) for w in pool[i]['content']] for i in indices]
 for selection in selections:
  ev=examples(words(selection['evaluation']))
  for budget in [128,512]:
   key=dict(fold=selection['fold'],repetition=selection['repetition'],budget=budget);m=BoundaryPredictor(examples(words(selection[f'fitting_{budget}'])));score,pred=evaluate(m,ev);snap=m.snapshot();models.append(dict(**key,model=snap));predictions.append(dict(**key,examples=ev,predictions=pred));scores.append(dict(**key,score=score,alphabet_with_unknown=m.A,nominal_parameters=snap['nominal_parameters']))
 for name,rr in [('models',models),('predictions',predictions),('scores',scores)]:savegz(out/(name+'.jsonl.gz'),rr)
 result=dict(language=lang,view=pars[0]['view'],fits=len(scores),summary=summarize(scores),elapsed_seconds=time.perf_counter()-start);dump(out/'results.json',result);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.relative_to(root).as_posix():sha(p) for p in out.iterdir() if p.is_file()}));print(lang,counts,{b:s['gains']['CTX_minus_EDGE']['mean'] for b,s in result['summary'].items()},flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
