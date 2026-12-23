"""Independent E079 reconstruction and exact full-path decoding audit."""
import sys,random,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from src.models.context_path_reference import decoder
out=ROOT/'results/E079/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E079_preregistration.json');f=load(out/'frozen.json');es=load(out/'evaluation_started.json');qr=load(out/'query_ready.json');assert reg['frozen_utc']<f['frozen_utc']<es['created_utc']<qr['created_utc']<load(out/'completed.json')['created_utc'];assert sha(out/'frozen.json')==es['freeze_sha256']
for p,h in {**reg['input_hashes'],**f['hashes'],**qr['hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h,p
views=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];langs=['Arabic','English','Hebrew','Latin'];models=load(out/'models.json');truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};selected={r['view']:r['key'] for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U'};dictionaries={r['view']:r['words'] for r in load('results/E078/v1/dictionaries.json') if r['dictionary']=='expanded'};summaries=[];blocks=[];npred=nsegments=ncandidates=source_ids=0
for vi,(v,lang) in enumerate(zip(views,langs)):
 fit=readgz(f'results/E078/v1/fitting_{v}.jsonl.gz');wc=Counter(r['target'] for r in fit);tc=Counter();contexts=Counter();last=None;prev=None
 for r in fit:
  group=(r['book'],r['block'],r['verse_id'])
  if group!=last:prev='<BOS>'
  tc[prev,r['target']]+=1;contexts[prev]+=1;prev=r['target'];last=group
 state=dict(n=len(fit),k=len(wc)+1,words=dict(sorted(wc.items())),contexts=dict(sorted(contexts.items())),transitions=[[a,b,n] for (a,b),n in sorted(tc.items())]);assert state==models[v];assert [dict(word=w,count=n) for w,n in sorted(wc.items())]==dictionaries[v];ref=decoder(state);a=truth[v]['alphabet'];tkey=truth[v]['cipher_to_plain_indices'];source_ids+=len(fit)
 forbidden={r['token_id'] for r in fit}
 for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
  for r in readgz(path):
   if r['view']==v:
    for b in r['blocks']:forbidden.update(b['token_ids'])
 for e in ['E071','E072','E076','E078']:forbidden.update(r['token_id'] for r in readgz(f'results/{e}/v1/evaluation_{v}.jsonl.gz'))
 forbidden.update(r['token_id'] for r in readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'));query=[]
 for book in ['NUM','DEU']:
  full=[(r['verse_id'],t) for r in readgz(f'results/E055/v1/{lang}_{book}_tokens.jsonl.gz') for t in r['tokens'] if t['eligible'] and t['outputs'][v]];assert len(full)>=9000
  for pos in range(8000,9000):
   verse,t=full[pos];w=t['outputs'][v];assert t['token_id'] not in forbidden and set(w)<=set(a);query.append(dict(token_id=t['token_id'],target=w,verse_id=verse,position=pos,view=v,book=book,block=pos//500,ciphertext=''.join(chr(0xE000+tkey.index(a.index(ch))) for ch in w)))
 assert query==readgz(out/f'evaluation_{v}.jsonl.gz');source_ids+=len(query);chunks=[]
 for r in query:
  sk=(r['book'],r['block'],r['verse_id'])
  if not chunks or chunks[-1][0]!=sk:chunks.append((sk,[]))
  chunks[-1][1].append(r)
 d=defaultdict(list)
 for w in wc:d[tuple(Counter(w)[ch] for ch in a)].append(w)
 d={k:sorted(vals) for k,vals in d.items()}
 for arm,key in [('primary',selected[v]),('oracle',tkey)]:
  actual_freq=None
  for rep in range(10):
   stem=f'{v}_{arm}_{rep}';checkpoint=load(out/'groups'/f'{stem}.json')
   for p,h in checkpoint['hashes'].items():assert sha(p)==h
   assert checkpoint['created_utc']>qr['created_utc'];rng=random.Random(79000+100*vi+rep);segments=[];pred=[]
   for si,(sk,rr) in enumerate(chunks):
    order=list(range(len(rr)))
    if rep:rng.shuffle(order)
    perm=[rr[i] for i in order];cs=[]
    for r in perm:
     counts=Counter(ord(ch)-0xE000 for ch in r['ciphertext']);vec=[0]*len(a)
     for i,n in counts.items():vec[key[i]]+=n
     cs.append(d.get(tuple(vec),['<UNK>']));ncandidates+=1
    dec=ref(cs);segments.append(dict(segment=si,source_token_ids=[r['token_id'] for r in rr],order=order,candidates=cs,**dec));nsegments+=1
    for r,c,u,b in zip(perm,cs,dec['unigram'],dec['bigram']):pred.append(dict(view=v,arm=arm,repetition=rep,segment=si,token_id=r['token_id'],book=r['book'],block=r['block'],target=r['target'],candidates=c,unigram=u,bigram=b))
   assert segments==readgz(out/'groups'/f'{stem}_segments.jsonl.gz');assert pred==readgz(out/'groups'/f'{stem}_predictions.jsonl.gz');npred+=len(pred);freq={r['token_id']:r['unigram'] for r in pred}
   if actual_freq is None:actual_freq=freq
   else:assert actual_freq==freq
   def stats(rows):
    u=b=g=l=changed=abstain=wrong=coverage=0
    for r in rows:
     uc=r['unigram']==r['target'];bc=r['bigram']==r['target'];u+=uc;b+=bc;g+=bc and not uc;l+=uc and not bc;changed+=r['unigram']!=r['bigram'];abstain+=r['bigram']=='<UNK>';wrong+=not bc and r['bigram']!='<UNK>';coverage+=r['target'] in r['candidates']
    assert b-u==g-l and b<=coverage and b+abstain+wrong==len(rows)
    return dict(n=len(rows),unigram_correct=u,bigram_correct=b,gains=g,regressions=l,net_gain=b-u,changed=changed,abstained=abstain,wrong=wrong,candidate_coverage=coverage)
   s=dict(view=v,arm=arm,repetition=rep,**stats(pred));bb=[dict(view=v,arm=arm,repetition=rep,book=book,block=block,**stats([r for r in pred if r['book']==book and r['block']==block])) for book,block in sorted({(r['book'],r['block']) for r in pred})];assert s==checkpoint['summary'] and bb==checkpoint['blocks'];summaries.append(s);blocks+=bb
  print(v,arm,'verified',flush=True)
assert summaries==load(out/'summary.json') and blocks==load(out/'blocks.json');suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(x) for x in ['tests.test_context_order','tests.test_known_key_context']]);stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_context_order.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),source_token_ids=source_ids,prediction_rows=npred,candidate_count_vector_checks=ncandidates,exact_path_checks=nsegments,summary_rows=len(summaries),block_rows=len(blocks),groups=80,main_holdout_used=False));print(load(out/'validation.json'),flush=True)
