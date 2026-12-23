"""E066 score completed searches after optimizer execution; truth enters here only."""
import sys,gzip,json
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
out=ROOT/'results/E066/v1';assert not (out/'evaluation.json').exists();manifest=load(out/'manifest.json');assert manifest['status']=='search_complete'
truth={r['view']:r for r in load(out/'evaluation_keys.json')};predictions=[];metrics=[];blocks=[]
for vi,v in enumerate(['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']):
 request=load(out/('request_'+v+'.json'));lex=defaultdict(list)
 for r in request['fit_words']:lex[''.join(sorted(r['word']))].append(r)
 for bag in lex:lex[bag].sort(key=lambda r:(-r['count'],r['word']))
 rows=readgz(out/('evaluation_'+v+'.jsonl.gz'));char_counts=Counter(ord(ch)-0xE000 for r in rows for ch in r['ciphertext']);correct_key=truth[v]['cipher_to_plain_indices'];a=request['alphabet'];reference_hits=reference_correct=0
 for r in rows:
  cs=lex.get(''.join(sorted(r['target'])),[]);reference_hits+=bool(cs);reference_correct+=bool(cs) and cs[0]['word']==r['target']
 for start in range(4):
  path=out/f'search_{v}_{start}.json.gz';result=json.loads(gzip.decompress(path.read_bytes()));key=result['final_key'];hits=correct=0;block=defaultdict(list)
  for r in rows:
   decoded=''.join(a[key[ord(ch)-0xE000]] for ch in r['ciphertext']);cs=lex.get(''.join(sorted(decoded)),[]);prediction=cs[0]['word'] if cs else '<UNK>';hit=bool(cs);success=prediction==r['target'];hits+=hit;correct+=success
   rec=dict(id=r['id'],view=v,start=start,batch=r['batch'],book=r['book'],block=r['block'],prediction=prediction,target=r['target'],bag_hit=hit,correct=success);predictions.append(rec);block[(r['batch'],r['book'],r['block'])].append(rec)
  assert hits==result['final_score'];right=[key[i]==correct_key[i] for i in range(len(a))];metrics.append(dict(view=v,start=start,initial_hits=result['initial_score'],final_hits=hits,correct_key_hits=reference_hits,word_correct=correct,correct_key_word_correct=reference_correct,n=len(rows),alphabet_size=len(a),correct_symbols=sum(right),observed_symbols=len(char_counts),correct_observed_symbols=sum(right[i] for i in char_counts),cipher_character_occurrences=sum(char_counts.values()),correct_character_occurrences=sum(n*right[i] for i,n in char_counts.items()),wrong_symbols=[dict(cipher_index=i,predicted=a[key[i]],truth=a[correct_key[i]]) for i in range(len(a)) if not right[i]],exact_key=all(right),greedy_local_optimum=result['greedy_local_optimum']))
  for bk,rr in sorted(block.items()):blocks.append(dict(view=v,start=start,batch=bk[0],book=bk[1],block=bk[2],n=len(rr),hits=sum(r['bag_hit'] for r in rr),correct=sum(r['correct'] for r in rr)))
savegz(out/'predictions.jsonl.gz',predictions);dump(out/'evaluation.json',metrics);dump(out/'block_evaluation.json',blocks)
print(dict(status='evaluated',starts=len(metrics),exact_keys=sum(r['exact_key'] for r in metrics),prediction_rows=len(predictions),block_rows=len(blocks)))
