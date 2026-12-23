"""E078 fitting freeze precedes first fresh query selection."""
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.statistics.separate_passage import VIEWS,LANGS,select,make_lexicon
from src.statistics.tied_key_uncertainty import outcomes,summarize
from src.statistics.vocabulary_expansion import word_counts,inaccessible,transitions
out=ROOT/'results/E078/v1';phase=sys.argv[1]
if phase=='prepare':
 assert not out.exists();reg=load('data/metadata/E078_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 out.mkdir(parents=True);dictionaries=[];support=[]
 for v in VIEWS:
  rows=[];old=[];a=load(f'results/E071/v1/request_{v}.json')['alphabet']
  for book in ['GEN','EXO']:
   rr=select(readgz(f'results/E055/v1/{LANGS[v]}_{book}_tokens.jsonl.gz'),v,0,10000)
   for r in rr:r.update(view=v,book=book,block=r['position']//500)
   rows+=rr;old+=rr[:5000]
  assert len({r['token_id'] for r in rows})==20000;oc=word_counts(old);nc=word_counts(rows);assert oc==load(f'results/E071/v1/request_{v}.json')['fit_words'];assert {r['word'] for r in oc}<={r['word'] for r in nc}
  savegz(out/f'fitting_{v}.jsonl.gz',rows)
  for name,words in [('old',oc),('expanded',nc)]:
   dictionaries.append(dict(view=v,dictionary=name,words=words));bad=inaccessible(words,a);support.append(dict(view=v,dictionary=name,tokens=sum(r['count'] for r in words),types=len(words),inaccessible_types=len(bad),inaccessible_tokens=sum(r['count'] for r in bad),inaccessible_words=bad))
 dump(out/'dictionaries.json',dictionaries);dump(out/'fitting_support.json',support);paths=[p for p in out.iterdir() if p.is_file()];dump(out/'frozen.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E078_preregistration.json'),runner_sha256=sha('tools/run_vocabulary_expansion.py'),module_sha256=sha('src/statistics/vocabulary_expansion.py'),hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}));print(support)
elif phase=='evaluate':
 assert not (out/'evaluation_started.json').exists();freeze=load(out/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 dump(out/'evaluation_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),frozen_sha256=sha(out/'frozen.json')))
 truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};pools={r['view']:r for r in load('results/E077/v1/pools.json')['rows'] if r['arm']=='U'};dictionaries={(r['view'],r['dictionary']):r['words'] for r in load(out/'dictionaries.json')};predictions=[];summary=[];blocks=[];changes=[]
 for v in VIEWS:
  forbidden={r['token_id'] for r in readgz(out/f'fitting_{v}.jsonl.gz')}
  for p in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
   for r in readgz(p):
    if r['view']==v:
     for b in r['blocks']:forbidden.update(b['token_ids'])
  for e in ['E071','E072','E076']:forbidden.update(r['token_id'] for r in readgz(f'results/{e}/v1/evaluation_{v}.jsonl.gz'))
  forbidden.update(r['token_id'] for r in readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'));a=truth[v]['alphabet'];tkey=truth[v]['cipher_to_plain_indices'];inverse={a[j]:chr(0xE000+i) for i,j in enumerate(tkey)};rows=[]
  for book in ['NUM','DEU']:
   rr=select(readgz(f'results/E055/v1/{LANGS[v]}_{book}_tokens.jsonl.gz'),v,7000,8000)
   for r in rr:
    assert r['token_id'] not in forbidden and set(r['target'])<=set(a);r.update(view=v,book=book,block=r['position']//500,ciphertext=''.join(inverse[c] for c in r['target']))
   rows+=rr
  savegz(out/f'evaluation_{v}.jsonl.gz',rows);bydict={}
  for name in ['old','expanded']:
   words=dictionaries[v,name];lex=make_lexicon(words);vocab={r['word'] for r in words};pp=[];pool=pools[v];keys=[r['key'] for r in pool['keys']]
   for r in rows:
    p=dict(view=v,dictionary=name,token_id=r['token_id'],book=r['book'],block=r['block'],target=r['target'],**outcomes(r['ciphertext'],keys,pool['primary'],a,lex));oracle=outcomes(r['ciphertext'],[tkey],tkey,a,lex);p['outputs'].update(oracle_primary=oracle['outputs']['primary'],oracle_singleton=oracle['outputs']['singleton']);p.update(target_in_vocabulary=r['target'] in vocab,oracle_candidates=oracle['candidates'][0]);pp.append(p)
   bydict[name]=pp;predictions+=pp
   for policy in ['primary','consensus','singleton','oracle_primary','oracle_singleton']:
    # Error union for oracle policies must refer to that oracle's candidates.
    rr=[dict(r,union_candidates=r['oracle_candidates']) if policy.startswith('oracle') else r for r in pp]
    metrics=dict(**summarize(rr,policy,vocab),target_coverage=sum(r['target_in_vocabulary'] for r in rr),union_target_coverage=sum(r['target'] in r['union_candidates'] for r in rr));summary.append(dict(view=v,dictionary=name,policy=policy,**metrics))
    for book,block in sorted({(r['book'],r['block']) for r in rr}):blocks.append(dict(view=v,dictionary=name,policy=policy,book=book,block=block,**summarize([r for r in rr if (r['book'],r['block'])==(book,block)],policy,vocab)))
  for policy in ['primary','consensus','singleton','oracle_primary','oracle_singleton']:changes.append(dict(view=v,policy=policy,table=transitions(bydict['old'],bydict['expanded'],policy)))
 dump(out/'summary.json',summary);dump(out/'blocks.json',blocks);dump(out/'transitions.json',changes);savegz(out/'predictions.jsonl.gz',predictions);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),prediction_rows=len(predictions),main_holdout_used=False));print([r for r in summary if r['policy'] in ['primary','singleton']])
else:raise ValueError(phase)
