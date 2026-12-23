"""E130 one reserved-book evaluation under an immutable execution contract."""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import sys,gzip,random,hashlib,math,time,subprocess,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.snapshot_replay import restore,selected_paragraphs
from src.corpus.arabic_electronic import chunks,runs
from src.statistics.matched_prediction import examples,evaluate
O=Path('results/E130/v1');VIEWS=['INCLUSIVE','UNMARKED_PARAGRAPHS']
def main():
 reg=load('data/metadata/E130_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in {**reg['inputs'],**reg['code_hashes']}.items():assert sha(p)==h,p
 assert not O.exists();O.mkdir(parents=True);start=time.perf_counter();dump(O/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),code_hashes=reg['code_hashes'],source_group=reg['evaluation_group'],native_final_test_used=False))
 dump(Path('data/metadata/E130_exposure.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),evaluation_group_exposed=reg['evaluation_group'],scope='Frozen qualified electronic statistical evaluation only; no name search',preregistration='data/metadata/E130_preregistration.json',native_final_test_used=False,Arabic_book2_now_exposed=True))
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_snapshot_replay','tests.test_arabic_electronic','tests.test_matched_prediction','-v'],capture_output=True,text=True,check=True);(O/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8')
 rules=load('data/metadata/E115_preregistration.json');assert unicodedata.unidata_version==rules['unicode_version']
 with gzip.open('results/E112/v1/nodes.jsonl.gz','rb') as f:ps=list(selected_paragraphs(f,reg['evaluation_group']))
 assert ps and len({p['id'] for p in ps})==len(ps)
 paragraphs=[];ledger=[];pools={v:[] for v in VIEWS}
 for p in ps:
  text=p['inclusive_text'];flag=any(c in '<>[]' for c in text);ann=p['annotation_ids'];choice=any('/'+t+'[' in a for a in ann for t in ['choice','sic','corr']);views=[] if choice else ['INCLUSIVE']
  if not choice and not flag and not ann:views.append('UNMARKED_PARAGRAPHS')
  flags=dict(paragraph_literal_notation=flag,paragraph_annotation_ids=ann);cc=chunks(text,rules['letters'],rules['removed_marks']);paragraphs.append(dict(path=p['id'],source_byte_start=p['byte_start'],source_byte_end=p['byte_end'],source_raw_sha256=p['raw_sha256'],book_path=p['book_path'],view_eligibility=views,choice_excluded=choice,**flags));ledger.extend(dict(paragraph=p['id'],book_path=p['book_path'],**flags,**r) for r in cc)
  for ri,run in enumerate(runs(cc)):
   for j in range(len(run)//4):
    rr=run[4*j:4*j+4];w=dict(segment_id=p['id']+'|run:'+str(ri),group_id=p['book_path'],start=4*j,content=[r['normalized_core'] for r in rr],chunk_ordinals=[r['ordinal'] for r in rr],paragraph_id=p['id'],**flags)
    for view in views:pools[view].append(w)
 savegz(O/'EVALUATION_paragraphs.jsonl.gz',paragraphs);savegz(O/'EVALUATION_chunks.jsonl.gz',ledger);result={}
 for view,pool in pools.items():
  out=O/view;out.mkdir();savegz(out/'evaluation_pool.jsonl.gz',pool);seed=int.from_bytes(hashlib.sha256(f'E130-v1|{view}|evaluation'.encode()).digest()[:16],'big');ii=sorted(random.Random(seed).sample(range(len(pool)),256)) if len(pool)>=256 else [];ids=sorted({pool[i]['paragraph_id'] for i in ii});support=dict(pool_windows=len(pool),evaluation_windows=len(ii),sampled_paragraphs=len(ids),evaluation_groups=sorted({r['group_id'] for r in pool}),pass_gate=len(ii)==256 and len(ids)>=32);dump(out/'support.json',support);dump(out/'selection.json',dict(seed=seed,indices=ii,paragraph_ids=ids))
  if not support['pass_gate']:result[view]=dict(status='support_failed',support=support);continue
  ev=examples([[list(w) for w in pool[i]['content']] for i in ii]);models=[r for r in readgz(f'results/E118/v1/{view}/models.jsonl.gz') if r['budget']==8192];assert len(models)==16 and [r['repetition'] for r in models]==list(range(16));pred=[];scores=[];paragraph_scores=[]
  for row in models:
   rep=row['repetition'];m=restore(row['model']);score,pp=evaluate(m,ev);key=dict(repetition=rep,budget=8192);pred.append(dict(**key,examples=ev,predictions=pp));scores.append(dict(**key,score=score,alphabet_with_unknown=m.A,nominal_parameters=row['model']['nominal_parameters']));by=defaultdict(list)
   for e,p in zip(ev,pp):by[pool[ii[e['window_index']]]['paragraph_id']].append(p['bits']['CTX']-p['bits']['EDGE'])
   rr=[dict(paragraph_id=p,targets=len(z),gain=math.fsum(z)/len(z)) for p,z in sorted(by.items())];paragraph_scores.append(dict(repetition=rep,paragraphs=rr,macro=math.fsum(r['gain'] for r in rr)/len(rr)))
  for name,rows in [('models',models),('predictions',pred),('scores',scores),('paragraph_scores',paragraph_scores)]:savegz(out/(name+'.jsonl.gz'),rows)
  g=[r['score']['gain']['CTX_minus_EDGE'] for r in scores];z=dict(status='complete',support=support,losses={m:math.fsum(r['score']['bits_per_boundary'][m] for r in scores)/16 for m in ['U','CTX','EDGE']},gain_mean=math.fsum(g)/16,gain_min=min(g),gain_max=max(g),positive_models=sum(x>0 for x in g),known_only_gain_mean=(math.fsum(r['score']['known_gain']['CTX_minus_EDGE'] for r in scores)/16 if all(r['score']['known_boundaries'] for r in scores) else None),model_unknown_counts=[r['score']['unknown_boundaries'] for r in scores],unseen_model_counts={k:[r['score'][k] for r in scores] for k in ['unseen_control','unseen_edge_context','unseen_ending']},alphabet_sizes=sorted({r['alphabet_with_unknown'] for r in scores}),macro_paragraph_gain_mean=math.fsum(r['macro'] for r in paragraph_scores)/16,unique_evaluation_targets=len(ev),model_target_occurrences=16*len(ev),prediction_passed=math.fsum(g)/16>0)
  result[view]=z;dump(out/'summary.json',z);print(view,{k:z[k] for k in ['gain_mean','gain_min','gain_max','positive_models','macro_paragraph_gain_mean','prediction_passed']},flush=True)
 dump(O/'summary.json',result);dump(O/'decision.json',dict(primary_pass=all(r['status']=='complete' and r['prediction_passed'] for r in result.values()),ready=all(r['status']=='complete' for r in result.values()),no_refitting=True,no_parameter_change=True,scope='Qualified edited electronic book transport, not language or historical glyph inference',native_final_test_used=False));dump(O/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,selected_paragraphs=len(ps),selected_chunks=len(ledger),native_final_test_used=False,Arabic_book2_now_exposed=True))
if __name__=='__main__':main()