"""E078 independent source selection, count-vector decoding and transition audit."""
import sys,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E078/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E078_preregistration.json');f=load(out/'frozen.json');es=load(out/'evaluation_started.json');assert reg['frozen_utc']<f['frozen_utc']<es['created_utc']<load(out/'completed.json')['created_utc'];assert sha(out/'frozen.json')==es['frozen_sha256']
for p,h in {**reg['input_hashes'],**f['hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_vocabulary_expansion.py':f['runner_sha256'],'src/statistics/vocabulary_expansion.py':f['module_sha256'],'data/metadata/E078_preregistration.json':f['registration_sha256']}.items():assert sha(p)==h,p
views=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];langs=['Arabic','English','Hebrew','Latin'];truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};pools={r['view']:r for r in load('results/E077/v1/pools.json')['rows'] if r['arm']=='U'};dicts=[];support=[];predictions=[];summary=[];blocks=[];changes=[];candidate_checks=0;source_ids=0
for v,lang in zip(views,langs):
 a=truth[v]['alphabet'];tkey=truth[v]['cipher_to_plain_indices'];oldwords=[];fit=[]
 def source(book,begin,end):
  full=[(r['verse_id'],t) for r in readgz(f'results/E055/v1/{lang}_{book}_tokens.jsonl.gz') for t in r['tokens'] if t['eligible'] and t['outputs'][v]];assert len(full)>=end
  return [dict(token_id=full[i][1]['token_id'],target=full[i][1]['outputs'][v],verse_id=full[i][0],position=i,view=v,book=book,block=i//500) for i in range(begin,end)]
 for book in ['GEN','EXO']:
  rr=source(book,0,10000);fit+=rr;oldwords += [r['target'] for r in rr[:5000]]
 assert fit==readgz(out/f'fitting_{v}.jsonl.gz');assert len({r['token_id'] for r in fit})==20000;oldc=Counter(oldwords);newc=Counter(r['target'] for r in fit);assert [dict(word=w,count=n) for w,n in sorted(oldc.items())]==load(f'results/E071/v1/request_{v}.json')['fit_words'];assert all(newc[w]>=n for w,n in oldc.items());source_ids+=len(fit)
 forbidden={r['token_id'] for r in fit}
 for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
  for row in readgz(path):
   if row['view']==v:
    for block in row['blocks']:forbidden.update(block['token_ids'])
 for e in ['E071','E072','E076']:forbidden.update(r['token_id'] for r in readgz(f'results/{e}/v1/evaluation_{v}.jsonl.gz'))
 forbidden.update(r['token_id'] for r in readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'));query=[]
 for book in ['NUM','DEU']:
  for r in source(book,7000,8000):
   assert r['token_id'] not in forbidden and set(r['target'])<=set(a);r['ciphertext']=''.join(chr(0xE000+tkey.index(a.index(ch))) for ch in r['target']);query.append(r)
 assert query==readgz(out/f'evaluation_{v}.jsonl.gz');assert len({r['token_id'] for r in query})==2000;source_ids+=len(query);pool=pools[v];keys=[r['key'] for r in pool['keys']];bydict={}
 for name,counts in [('old',oldc),('expanded',newc)]:
  words=[dict(word=w,count=n) for w,n in sorted(counts.items())];dicts.append(dict(view=v,dictionary=name,words=words));bad=[r for r in words if any(ch not in a for ch in r['word'])];support.append(dict(view=v,dictionary=name,tokens=sum(counts.values()),types=len(counts),inaccessible_types=len(bad),inaccessible_tokens=sum(r['count'] for r in bad),inaccessible_words=bad));d=defaultdict(list)
  for word,n in counts.items():
   # Include all symbols, including any outside the frozen alphabet.
   d[tuple(sorted(Counter(word).items()))].append((n,word))
  d={vec:[w for n,w in sorted(rr,key=lambda t:(-t[0],t[1]))] for vec,rr in d.items()};pp=[]
  for r in query:
   ct=Counter(ord(ch)-0xE000 for ch in r['ciphertext']);cs=[]
   for key in keys+[tkey]:
    plain=Counter()
    for i,n in ct.items():plain[a[key[i]]]+=n
    cs.append(d.get(tuple(sorted(plain.items())),[]));candidate_checks+=1
   oracle=cs.pop();freq=[c[0] if c else '<UNK>' for c in cs];primary=freq[keys.index(pool['primary'])];consensus=freq[0] if freq[0]!='<UNK>' and all(w==freq[0] for w in freq) else '<UNK>';single=cs[0][0] if all(len(c)==1 for c in cs) and all(c==cs[0] for c in cs) else '<UNK>'
   pp.append(dict(view=v,dictionary=name,token_id=r['token_id'],book=r['book'],block=r['block'],target=r['target'],candidates=cs,union_candidates=sorted(set().union(*map(set,cs))),outputs=dict(primary=primary,consensus=consensus,singleton=single,oracle_primary=oracle[0] if oracle else '<UNK>',oracle_singleton=oracle[0] if len(oracle)==1 else '<UNK>'),target_in_vocabulary=r['target'] in counts,oracle_candidates=oracle))
  predictions+=pp;bydict[name]=pp
  def stats(rows,policy):
   emitted=[r for r in rows if r['outputs'][policy]!='<UNK>'];wrong=[r for r in emitted if r['outputs'][policy]!=r['target']];field='oracle_candidates' if policy.startswith('oracle') else 'union_candidates';outside=sum(r['target'] not in counts for r in wrong);inside=sum(r['target'] in r[field] for r in wrong);other=len(wrong)-outside-inside;assert other>=0
   return dict(n=len(rows),emitted=len(emitted),correct=len(emitted)-len(wrong),wrong=len(wrong),abstained=len(rows)-len(emitted),errors=dict(target_outside_vocabulary=outside,target_in_union=inside,target_in_vocabulary_not_union=other))
  for policy in ['primary','consensus','singleton','oracle_primary','oracle_singleton']:
   field='oracle_candidates' if policy.startswith('oracle') else 'union_candidates';summary.append(dict(view=v,dictionary=name,policy=policy,**stats(pp,policy),target_coverage=sum(r['target_in_vocabulary'] for r in pp),union_target_coverage=sum(r['target'] in r[field] for r in pp)))
   for book,block in sorted({(r['book'],r['block']) for r in pp}):blocks.append(dict(view=v,dictionary=name,policy=policy,book=book,block=block,**stats([r for r in pp if r['book']==book and r['block']==block],policy)))
 for policy in ['primary','consensus','singleton','oracle_primary','oracle_singleton']:
  table={x:{y:0 for y in ['correct','wrong','abstained']} for x in ['correct','wrong','abstained']}
  for x,y in zip(bydict['old'],bydict['expanded']):
   assert x['token_id']==y['token_id'] and (not x['target_in_vocabulary'] or y['target_in_vocabulary']);s=[]
   for r in [x,y]:s.append('abstained' if r['outputs'][policy]=='<UNK>' else 'correct' if r['outputs'][policy]==r['target'] else 'wrong')
   table[s[0]][s[1]]+=1
  changes.append(dict(view=v,policy=policy,table=table))
assert dicts==load(out/'dictionaries.json') and support==load(out/'fitting_support.json');assert predictions==readgz(out/'predictions.jsonl.gz') and summary==load(out/'summary.json') and blocks==load(out/'blocks.json') and changes==load(out/'transitions.json')
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(x) for x in ['tests.test_vocabulary_expansion','tests.test_tied_key_uncertainty']]);stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_vocabulary_expansion.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),source_token_ids=source_ids,prediction_rows=len(predictions),candidate_count_vector_checks=candidate_checks,summary_rows=len(summary),block_rows=len(blocks),transition_tables=len(changes),main_holdout_used=False));print(load(out/'validation.json'))
