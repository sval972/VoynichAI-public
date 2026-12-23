"""E098 frozen candidate-only scoring on natural and redistributed slots."""
import sys,json,gzip,subprocess,time
from pathlib import Path
from fractions import Fraction
from collections import defaultdict,Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.redistributed_order import VIEWS,ARMS,FAMILIES,join_slots,chunks,orders
from src.statistics.selected_key_order import candidates,selected
from src.statistics.context_score import unigram_product,rational_hash,normalized_log_ratio,ranks
from src.models.known_key_context import decode
from tools.run_selected_key_order import model
OUT=ROOT/'results/E098/v1'
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E098_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_redistributed_order','tests.test_context_score','tests.test_length_order'],capture_output=True,text=True,check=True);OUT.mkdir(parents=True);(OUT/'requests').mkdir();(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};natkeys={r['view']:r['key'] for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U'};nullsel=load('results/E082/v1/selected_keys.json');assert nullsel['frozen_utc']<load('results/E082/v1/evaluation_started.json')['created_utc'];keys={};audit=[];paths=[]
 for view in VIEWS:
  a=truth[view]['alphabet'];natural=readgz(f'results/E076/v1/evaluation_{view}.jsonl.gz');assert len(natural)==2000;keys[view]={'NATURAL':natkeys[view]};m=model(view);assert m.state()==load('results/E079/v1/models.json')[view];lex=defaultdict(list)
  for w in m.words:lex[''.join(sorted(w))].append(w)
  for arm in ARMS:
   if arm=='NATURAL':rr=join_slots(natural)
   else:
    ci=int(arm[-1]);r=next(r for r in nullsel['rows'] if r['view']==view and r['control_index']==ci);best=selected([json.loads(gzip.decompress((ROOT/f'results/E082/v1/search_{view}_{ci}_{j}.json.gz').read_bytes())) for j in range(4)]);assert best['final_key']==r['key'] and best['start']==r['start'] and sha(r['output'])==r['sha256'];keys[view][arm]=r['key'];rr=join_slots(natural,readgz(f'results/E082/v1/evaluation_{view}_{ci}.jsonl.gz'))
   req=[]
   for si,(_,rows) in enumerate(chunks(rr)):
    cs=[candidates(r['ciphertext'],a,keys[view][arm],lex) for r in rows];u=unigram_product(m,cs);req.append(dict(segment=si,group=rows[0]['book']+'|'+str(rows[0]['block']),token_ids=[r['token_id'] for r in rows],lengths=[len(r['ciphertext']) for r in rows],candidates=cs,unigram_probability=[u.numerator,u.denominator]))
   p=OUT/'requests'/f'{view}_{arm}.jsonl.gz';savegz(p,req);paths.append(p.relative_to(ROOT).as_posix());audit.append(dict(view=view,arm=arm,words=len(rr),segments=len(req),target_fields_absent=True,lengths_preserved=True,global_character_counts_preserved=True,groups=sorted({r['group'] for r in req})))
 dump(OUT/'keys.json',keys);dump(OUT/'slot_audit.json',audit);paths+=['results/E098/v1/keys.json','results/E098/v1/slot_audit.json','tools/run_redistributed_order.py','src/statistics/redistributed_order.py','tests/test_redistributed_order.py','data/metadata/E098_preregistration.json'];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}));print('12 candidate requests frozen',flush=True)
def evaluate(view,arm,family):
 out=OUT/f'{view}_{arm}_{family}';freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 if (out/'completed.json').exists():
  for p,h in load(out/'completed.json')['hashes'].items():assert sha(p)==h
  print(out.name,'already complete',flush=True);return
 assert not out.exists();out.mkdir();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));start=time.perf_counter();req=readgz(OUT/'requests'/f'{view}_{arm}.jsonl.gz');m=model(view);groups=sorted({r['group'] for r in req});pu={g:Fraction(1) for g in groups};counts=Counter();products={g:[] for g in groups};paths=[];scores=[];actual=[]
 for r in req:pu[r['group']]*=Fraction(*r['unigram_probability']);counts[r['group']]+=len(r['token_ids'])
 for rep in range(100):
  prod={g:Fraction(1) for g in groups}
  for r,order in zip(req,orders(req,view,family,rep)):
   cs=[r['candidates'][i] for i in order];dec=decode(m,cs);paths.append(dict(repetition=rep,segment=r['segment'],order=order,bigram=dec['bigram'],best_probability=dec['best_probability'],optimal_paths=dec['optimal_paths']));prod[r['group']]*=Fraction(*dec['best_probability'])
   if rep==0:
    for tid,c,u,b in zip(r['token_ids'],cs,dec['unigram'],dec['bigram']):actual.append(dict(token_id=tid,group=r['group'],candidates=c,unigram=u,bigram=b))
  for g in groups:products[g].append(prod[g]);scores.append(dict(repetition=rep,group=g,n=counts[g],context_probability_sha256=rational_hash(prod[g]),unigram_probability_sha256=rational_hash(pu[g]),score=normalized_log_ratio(prod[g],pu[g],counts[g])))
 rankrows=[]
 for g in groups:
  rr=[r for r in actual if r['group']==g];unknown=sum(r['candidates']==['<UNK>'] for r in rr);singleton=sum(len(r['candidates'])==1 and r['candidates']!=['<UNK>'] for r in rr);ambiguous=sum(len(r['candidates'])>1 for r in rr);assert unknown+singleton+ambiguous==counts[g];rankrows.append(dict(view=view,arm=arm,family=family,group=g,**ranks(products[g],pu[g],counts[g]),known=counts[g]-unknown,unknown=unknown,singleton=singleton,ambiguous=ambiguous))
 savegz(out/'paths.jsonl.gz',paths);savegz(out/'group_scores.jsonl.gz',scores);savegz(out/'actual_predictions.jsonl.gz',actual);dump(out/'ranks.json',rankrows);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in out.iterdir() if p.is_file()},paths=len(paths),word_predictions=200000));print(view,arm,family,[(r['rank_numerator'],r['known']) for r in rankrows],flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else evaluate(*sys.argv[1:4])
