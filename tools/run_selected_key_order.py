"""E097 frozen selected-key requests and checkpointed order evaluation."""
import sys,json,gzip,subprocess,time
from pathlib import Path
from fractions import Fraction
from collections import defaultdict,Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.selected_key_order import VIEWS,ARMS,FAMILIES,candidates,rotate,selected,orders
from src.statistics.context_order import segments
from src.statistics.context_score import unigram_product,rational_hash,normalized_log_ratio,ranks
from src.models.known_key_context import WordModel,decode
OUT=ROOT/'results/E097/v1'
def model(view):return WordModel([[r['target'] for r in rows] for _,rows in segments(readgz(f'results/E078/v1/fitting_{view}.jsonl.gz'))])
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E097_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_selected_key_order','tests.test_context_score'],capture_output=True,text=True,check=True);OUT.mkdir(parents=True);(OUT/'requests').mkdir();(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8')
 truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};selections={arm:load(f'results/{eid}/v1/selected_keys.json') for arm,eid in [('U','E076'),('O','E072')]};opened=load('results/E079/v1/evaluation_started.json')['created_utc'];certs=[];keys={};paths=[]
 for view in VIEWS:
  tr=truth[view];a=tr['alphabet'];kk={}
  for arm,eid,pre in [('U','E076','U_'),('O','E072','')]:
   outputs=[json.loads(gzip.decompress((ROOT/f'results/{eid}/v1/search_{pre}{view}_{i}.json.gz').read_bytes())) for i in range(4)];best=selected(outputs);s=next(r for r in selections[arm]['rows'] if r['view']==view and (arm=='O' or r['arm']=='U'));assert best['start']==s['start'] and best['final_key']==s['key'];assert sha(s['output'])==s['sha256'];assert selections[arm]['frozen_utc']<opened;kk[arm]=s['key']
  kk['ORACLE']=tr['cipher_to_plain_indices'];kk['ROTATE_U']=rotate(kk['U']);keys[view]=kk
  query=readgz(f'results/E079/v1/evaluation_{view}.jsonl.gz');fit=readgz(f'results/E078/v1/fitting_{view}.jsonl.gz');est=readgz(f'results/E071/v1/estimation_{view}.jsonl.gz');qid={r['token_id'] for r in query};assert not qid&{r['token_id'] for r in fit+est};assert len(qid)==len(query)==2000
  m=model(view);assert m.state()==load('results/E079/v1/models.json')[view];lex=defaultdict(list)
  for w in m.words:lex[''.join(sorted(w))].append(w)
  groups=sorted({r['book']+'|'+str(r['block']) for r in query});chunks=segments(query);cnt=Counter(ord(ch)-0xE000 for r in query for ch in r['ciphertext']);certs.append(dict(view=view,query_words=len(query),fit_words=len(fit),estimation_words=len(est),query_disjoint=True,selection_before_query=True,segments=len(chunks),groups=groups,reason='Query permutations cannot change frozen selection inputs; E081 separately verifies canonical estimation-request collisions.',key_accuracy={arm:dict(correct_symbols=sum(x==y for x,y in zip(key,kk['ORACLE'])),alphabet_size=len(a),correct_occurrences=sum(n for i,n in cnt.items() if key[i]==kk['ORACLE'][i]),occurrences=sum(cnt.values()),identical_to_oracle=key==kk['ORACLE']) for arm,key in kk.items()}))
  for arm in ARMS:
   rr=[]
   for si,(_,rows) in enumerate(chunks):
    cs=[candidates(r['ciphertext'],a,kk[arm],lex) for r in rows];u=unigram_product(m,cs);rr.append(dict(segment=si,group=rows[0]['book']+'|'+str(rows[0]['block']),token_ids=[r['token_id'] for r in rows],lengths=[len(r['ciphertext']) for r in rows],candidates=cs,unigram_probability=[u.numerator,u.denominator]))
   p=OUT/'requests'/f'{view}_{arm}.jsonl.gz';savegz(p,rr);paths.append(p.relative_to(ROOT).as_posix())
 dump(OUT/'keys.json',keys);dump(OUT/'selection_audit.json',certs);paths+=['results/E097/v1/keys.json','results/E097/v1/selection_audit.json','tools/run_selected_key_order.py','src/statistics/selected_key_order.py','tests/test_selected_key_order.py','data/metadata/E097_preregistration.json'];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}));print('Prepared 16 requests; all selection gates passed',flush=True)
def evaluate(view,arm,family):
 out=OUT/f'{view}_{arm}_{family}';freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 if (out/'completed.json').exists():
  for p,h in load(out/'completed.json')['hashes'].items():assert sha(p)==h
  print(out.name,'already complete',flush=True);return
 assert not out.exists();out.mkdir();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));start=time.perf_counter();request=readgz(OUT/'requests'/f'{view}_{arm}.jsonl.gz');m=model(view);groups=sorted({r['group'] for r in request});pu={g:Fraction(1) for g in groups};counts=Counter();products={g:[] for g in groups};paths=[];scores=[];actual=[]
 for r in request:pu[r['group']]*=Fraction(*r['unigram_probability']);counts[r['group']]+=len(r['token_ids'])
 for rep in range(100):
  product={g:Fraction(1) for g in groups}
  for r,order in zip(request,orders(request,view,family,rep)):
   cs=[r['candidates'][i] for i in order];dec=decode(m,cs);paths.append(dict(repetition=rep,segment=r['segment'],order=order,bigram=dec['bigram'],best_probability=dec['best_probability'],optimal_paths=dec['optimal_paths']));product[r['group']]*=Fraction(*dec['best_probability'])
   if rep==0:
    for tid,c,u,b in zip(r['token_ids'],cs,dec['unigram'],dec['bigram']):actual.append(dict(token_id=tid,group=r['group'],candidates=c,unigram=u,bigram=b))
  for g in groups:products[g].append(product[g]);scores.append(dict(repetition=rep,group=g,n=counts[g],context_probability_sha256=rational_hash(product[g]),unigram_probability_sha256=rational_hash(pu[g]),score=normalized_log_ratio(product[g],pu[g],counts[g])))
 # Ground truth enters only the audit after all candidate-only reference scoring is complete.
 targets={r['token_id']:r['target'] for r in readgz(f'results/E079/v1/evaluation_{view}.jsonl.gz')};rr=[]
 for g in groups:
  rows=[r for r in actual if r['group']==g];correct=sum(r['bigram']==targets[r['token_id']] for r in rows);empty=sum(r['bigram']=='<UNK>' for r in rows);rr.append(dict(view=view,arm=arm,family=family,group=g,**ranks(products[g],pu[g],counts[g]),correct=correct,unknown=empty,wrong=len(rows)-correct-empty,target_coverage=sum(targets[r['token_id']] in r['candidates'] for r in rows),unigram_correct=sum(r['unigram']==targets[r['token_id']] for r in rows)))
 savegz(out/'paths.jsonl.gz',paths);savegz(out/'group_scores.jsonl.gz',scores);savegz(out/'actual_predictions.jsonl.gz',actual);dump(out/'ranks.json',rr);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in out.iterdir() if p.is_file()},paths=len(paths),word_predictions=200_000));print(view,arm,family,[(r['rank_numerator'],r['correct'],r['unknown']) for r in rr],flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else evaluate(*sys.argv[1:4])
