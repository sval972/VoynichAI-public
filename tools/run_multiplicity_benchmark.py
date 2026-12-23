"""E056 fixed control-only run, including exact nonsemantic invariance controls."""
import sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from src.statistics.multiplicity_benchmark import PANELS,fingerprint,supported,infer,calibrate,summarize
reg=load('data/metadata/E056_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();out=ROOT/'results/E056/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=['src/statistics/multiplicity_benchmark.py','tests/test_multiplicity_benchmark.py','tools/run_multiplicity_benchmark.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),native_text_accessed=False));blocks=readgz('results/E055/v1/selected_blocks.jsonl.gz');fits={};queries={};invariance=[]
for view in sorted({b['view'] for b in blocks}):
 fit=[w for b in blocks if b['view']==view and b['role']=='fit' for block in b['blocks'] for w in block['words']];assert len(fit)==10000;fits[view]=fingerprint(fit);sets=[('fit',fit)]
 for b in blocks:
  if b['view']==view and b['role']!='fit':
   for block in b['blocks']:
    key=f"{view}|{b['book']}|{block['index']}";queries[key]=dict(view=view,truth=b['candidate'],book=b['book'],role=b['role'],block=block['index'],feature=fingerprint(block['words']));sets.append((key,block['words']))
 for key,words in sets:
  original=fingerprint(words);mapping={c:chr(0xe000+i) for i,c in enumerate(sorted(set(''.join(words))))};assert fingerprint([w[::-1] for w in words])==original and fingerprint([''.join(sorted(w)) for w in words])==original and fingerprint([''.join(mapping[c] for c in w) for w in words])==original;invariance.append(dict(view=view,key=key,words=len(words),reversed=True,sorted=True,bijective=True))
dump(out/'features.json',dict(candidates=fits,queries=queries));dump(out/'invariance.json',invariance);panels={}
for panel,views in PANELS.items():
 candidates={lang:fits[view] for lang,view in views.items()};rows=[]
 for key,q in sorted(queries.items()):
  if q['view']!=views[q['truth']]:continue
  rows.append(dict(query_id=key,truth=q['truth'],book=q['book'],role=q['role'],block=q['block'],closed=infer(q['feature'],candidates),absent=infer(q['feature'],{k:v for k,v in candidates.items() if k!=q['truth']})))
 calibration_rows=[r for r in rows if r['role']=='calibration'];evaluation_rows=[r for r in rows if r['role']=='evaluation'];cal=calibrate(calibration_rows);panels[panel]=dict(candidate_support={k:supported(v,50) for k,v in candidates.items()},calibration=cal,calibration_summary=summarize(calibration_rows,cal),evaluation_summary=summarize(evaluation_rows,cal),by_language={l:summarize([r for r in evaluation_rows if r['truth']==l],cal) for l in views},by_book={b:summarize([r for r in evaluation_rows if r['book']==b],cal) for b in ['NUM','DEU']},rows=rows);dump(out/'progress.json',dict(completed_panels=list(panels)));print(panel,cal,panels[panel]['evaluation_summary'],flush=True)
dump(out/'results.json',dict(status='complete_pending_independent_verification',panels=panels,elapsed_seconds=time.perf_counter()-start,native_interpretation_ready=panels['PRIMARY']['evaluation_summary']['pass_gate'],native_text_accessed=False));print('complete',time.perf_counter()-start)
