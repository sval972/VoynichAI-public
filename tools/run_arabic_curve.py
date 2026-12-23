"""E118 fixed Arabic curve; retains every original E116 evaluation draw."""
from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,math,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.nested_curve import nested_indices
from src.statistics.matched_prediction import examples,BoundaryPredictor,evaluate
OUT=Path('results/E118/v1');VIEWS=['INCLUSIVE','UNMARKED_PARAGRAPHS']
def aggregate(rows,budgets):
 result={}
 for b in budgets:
  rr=[r for r in rows if r['budget']==b];assert len(rr)==16
  losses={m:math.fsum(r['score']['bits_per_boundary'][m] for r in rr)/16 for m in ['U','CTX','EDGE']};g=[r['score']['gain']['CTX_minus_EDGE'] for r in rr]
  n=sum(r['score']['boundaries'] for r in rr);known=sum(r['score']['known_boundaries'] for r in rr)
  result[str(b)]=dict(losses=losses,gain=math.fsum(g)/16,gain_min=min(g),gain_max=max(g),positive_draws=sum(x>0 for x in g),known_only_gain=math.fsum(r['score']['known_bits']['CTX']-r['score']['known_bits']['EDGE'] for r in rr)/known,boundary_occurrences=n,unknown_occurrences=n-known,unknown_rate=(n-known)/n,unseen={k:sum(r['score'][k] for r in rr) for k in ['unseen_control','unseen_edge_context','unseen_ending']},alphabet_sizes=sorted({r['alphabet_with_unknown'] for r in rr}),mean_nominal_parameters={m:math.fsum(r['nominal_parameters'][m] for r in rr)/16 for m in ['U','CTX_extra','EDGE_extra']})
 return result

def main():
 reg=load('data/metadata/E118_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 assert not OUT.exists();OUT.mkdir(parents=True);start=time.perf_counter();code=['tools/run_arabic_curve.py','src/statistics/nested_curve.py','src/statistics/matched_prediction.py'];dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),code_hashes={p:sha(p) for p in code}))
 t=subprocess.run([sys.executable,'-m','unittest','tests.test_nested_curve','tests.test_matched_prediction','-v'],capture_output=True,text=True,check=True);(OUT/'tests.txt').write_text(t.stdout+t.stderr,encoding='utf-8')
 result={}
 for view in VIEWS:
  out=OUT/view;out.mkdir();fit=readgz(f'results/E115/v1/{view}_pool.jsonl.gz');pool=readgz(f'results/E116/v1/{view}/calibration_pool.jsonl.gz');old={n:readgz(f'results/E116/v1/{view}/{n}.jsonl.gz') for n in ['draws','models','predictions','scores']};ds=[];ms=[];ps=[];ss=[]
  for rep,d in enumerate(old['draws']):
   ii=nested_indices(len(fit),d['seeds']['fit'],reg['budgets'],512);assert ii['128']==d['fit128'] and ii['512']==d['fit512'];ds.append(dict(repetition=rep,fit=ii,evaluation=d['evaluation'],fit_seed=d['seeds']['fit']));ev=examples([[list(w) for w in pool[i]['content']] for i in d['evaluation']])
   for budget in reg['budgets']:
    tr=examples([[list(w) for w in fit[i]['content']] for i in ii[str(budget)]]);m=BoundaryPredictor(tr);score,pp=evaluate(m,ev);key=dict(repetition=rep,budget=budget);snap=m.snapshot();mr=dict(**key,model=snap);pr=dict(**key,examples=ev,predictions=pp);sr=dict(**key,score=score,alphabet_with_unknown=m.A,nominal_parameters=snap['nominal_parameters'])
    if budget in [128,512]:
     for n,new in [('models',mr),('predictions',pr),('scores',sr)]:assert [r for r in old[n] if r['budget']==budget and r['repetition']==rep]==[json.loads(json.dumps(new))]
    ms.append(mr);ps.append(pr);ss.append(sr)
  for n,rows in [('draws',ds),('models',ms),('predictions',ps),('scores',ss)]:savegz(out/(n+'.jsonl.gz'),rows)
  curve=aggregate(ss,reg['budgets']);result[view]=dict(curve=curve,prediction_passes={m:curve['8192']['losses'][m]<curve['512']['losses'][m] for m in ['CTX','EDGE']},loss_changes_8192_minus_512={m:curve['8192']['losses'][m]-curve['512']['losses'][m] for m in ['U','CTX','EDGE']});dump(out/'summary.json',result[view]);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.as_posix():sha(p) for p in out.iterdir() if p.is_file()}));print(view,result[view],flush=True)
 dump(OUT/'summary.json',result);dump(OUT/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,main_holdout_used=False,new_book_exposure=False))
if __name__=='__main__':main()
