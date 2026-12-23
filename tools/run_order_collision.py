"""E081 exact logical-request collision audit; no optimizer execution."""
import sys,json,copy,random,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.statistics.order_collision import bags,disruption
from src.models.bag_key_search_v2 import initial_key
from src.models.constrained_type_request import make_request
from src.statistics.separate_passage import make_lexicon
out=ROOT/'results/E081/v1';assert not out.exists();reg=load('data/metadata/E081_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h,p
out.mkdir(parents=True);dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),runner_sha256=sha('tools/run_order_collision.py'),module_sha256=sha('src/statistics/order_collision.py')));selected={r['view']:r['key'] for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U'};certs=[];perms=[];pred=[]
def canonical(r):return json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
for vi,v in enumerate(['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']):
 rows=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz');original=load(f'results/E071/v1/request_{v}.json');ref=load(f'results/E076/v1/request_U_{v}.json');assert bags(rows)==original['cipher_bags'];a=original['alphabet'];key=selected[v];lex=make_lexicon(original['fit_words']);baseline={}
 for r in rows:
  b=''.join(sorted(a[key[ord(ch)-0xE000]] for ch in r['ciphertext']));cs=lex.get(b,[]);baseline[r['token_id']]=dict(token_id=r['token_id'],prediction=cs[0] if cs else '<UNK>',hit=bool(cs),correct=bool(cs) and cs[0]==r['target'])
 for rep in range(1,10):
  order=list(range(len(rows)));random.Random(81000+100*vi+rep).shuffle(order);rr=[rows[i] for i in order];q=copy.deepcopy(original);q['cipher_bags']=bags(rr);assert q==original;q['settings']['steps']=50000;starts=[initial_key(q,i) for i in range(4)];r=make_request(q,initial_keys=starts);assert canonical(r)==canonical(ref);orderpred=[baseline[x['token_id']] for x in rr];pred.extend(dict(view=v,repetition=rep,**x) for x in orderpred);perms.append(dict(view=v,repetition=rep,order=order,token_ids=[x['token_id'] for x in rr]));certs.append(dict(view=v,repetition=rep,**disruption(rows,rr),occurrence_bags_identical=True,initial_keys_identical=starts==ref['initial_keys'],canonical_request_sha256=hashlib.sha256(canonical(r)).hexdigest(),reference_canonical_sha256=hashlib.sha256(canonical(ref)).hexdigest(),bag_types=len(q['cipher_bags']),occurrence_hits=sum(x['hit'] for x in orderpred),correct_words=sum(x['correct'] for x in orderpred),type_hits=sum(''.join(sorted(a[key[i]] for i,n in b['counts'] for _ in range(n))) in lex for b in q['cipher_bags'])))
dump(out/'certificates.json',certs);savegz(out/'permutations.jsonl.gz',perms);savegz(out/'predictions.jsonl.gz',pred);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),certificates=len(certs),prediction_rows=len(pred),optimizer_executions=0,main_holdout_used=False));print([dict(view=v,moved_range=[min(r['moved'] for r in certs if r['view']==v),max(r['moved'] for r in certs if r['view']==v)],retained_identity_range=[min(r['identity_retained'] for r in certs if r['view']==v),max(r['identity_retained'] for r in certs if r['view']==v)],retained_value_range=[min(r['word_value_retained'] for r in certs if r['view']==v),max(r['word_value_retained'] for r in certs if r['view']==v)]) for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']])
