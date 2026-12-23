"""Independent E063 audit: sorted strings, direct fit counts, no production functions."""
import sys,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E063/v1';assert not (out/'validation.json').exists()
reg=load('data/metadata/E063_preregistration.json');start=load('results/E063/v1/started.json');prior=prior_checks()
assert start['created_utc']>reg['frozen_utc']
for p,h in {**reg['input_hashes'],**start['hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h
old=readgz('results/E055/v1/selected_blocks.jsonl.gz');new=readgz('results/E057/v1/selected_blocks.jsonl.gz');fit={};groups={};fit_ids={}
for view in sorted({s['view'] for s in old}):
 ss=[s for s in old if s['view']==view and s['role']=='fit'];assert {s['book'] for s in ss}=={'GEN','EXO'}
 words=[w for s in ss for b in s['blocks'] for w in b['words']];ids=[i for s in ss for b in s['blocks'] for i in b['token_ids']];assert len(words)==len(set(ids))==10000
 fit[view]={w:words.count(w) for w in set(words)};fit_ids[view]=set(ids);g=defaultdict(list)
 for w in sorted(fit[view]):g[''.join(sorted(w))].append({'word':w,'fit_count':fit[view][w]})
 groups[view]=dict(g)
lex=readgz('results/E063/v1/lexicons.jsonl.gz');seen=set()
for row in lex:
 key=''.join(ch*n for ch,n in row['bag']);v=row['view'];assert (v,key) not in seen;seen.add((v,key));assert row['candidates']==groups[v][key]
 assert row['bag']==[[ch,key.count(ch)] for ch in sorted(set(key))]
assert len(seen)==sum(map(len,groups.values()))==16767
actual=readgz('results/E063/v1/occurrences.jsonl.gz');expected=[];seen_ids=set();seen_query=set()
for batch,source in [('B055',old),('B057',new)]:
 for s in source:
  if s['role']=='fit':continue
  assert s['book'] in ('LEV','NUM','DEU') and s['role']==('calibration' if s['book']=='LEV' else 'evaluation')
  for block in s['blocks']:
   assert len(block['words'])==len(block['token_ids'])==500
   for i,(w,tid) in enumerate(zip(block['words'],block['token_ids'])):
    v=s['view'];assert tid not in fit_ids[v] and (v,tid) not in seen_query;seen_query.add((v,tid));key=''.join(sorted(w));cs=groups[v].get(key,[]);present=w in fit[v];n=len(cs)
    cat=('ambiguous_target_present' if present else 'ambiguous_target_absent') if n>1 else ('unique_correct' if present else 'unique_wrong') if n else 'no_candidate'
    eid=f"{batch}|{v}|{s['book']}|{block['index']}|{i}";assert eid not in seen_ids;seen_ids.add(eid)
    expected.append(dict(batch=batch,view=v,candidate=s['candidate'],book=s['book'],role=s['role'],block=block['index'],id=eid,token_index=i,token_id=tid,target=w,bag=[[ch,w.count(ch)] for ch in sorted(set(w))],candidates=cs,category=cat,target_in_vocabulary=present))
assert actual==expected and len(actual)==96000
categories=('no_candidate','unique_correct','unique_wrong','ambiguous_target_present','ambiguous_target_absent');summaries=[]
for fields in [('view','batch','book','block'),('view','batch','book'),('view','batch'),('view',)]:
 buckets={}
 for r in expected:buckets.setdefault(tuple(r[k] for k in fields),[]).append(r)
 for key,rows in sorted(buckets.items()):
  counts={c:sum(r['category']==c for r in rows) for c in categories};n=len(rows);blocks={tuple(r[k] for k in ('view','batch','book','block')) for r in rows};assert n==500*len(blocks)
  hits=sum(bool(r['candidates']) for r in rows);coverage=sum(r['target'] in fit[r['view']] for r in rows);misleading=sum(bool(r['candidates']) and r['target'] not in fit[r['view']] for r in rows)
  assert sum(counts.values())==n and hits-coverage==misleading and coverage==counts['unique_correct']+counts['ambiguous_target_present']
  rates={c:[Fraction(counts[c],n).numerator,Fraction(counts[c],n).denominator] for c in categories};v=key[0]
  summaries.append(dict(level='|'.join(fields),**dict(zip(fields,key)),fit_tokens=sum(fit[v].values()),fit_types=len(fit[v]),fit_bags=len(groups[v]),n=n,blocks=len(blocks),categories=counts,bag_hits=hits,target_coverage=coverage,oracle_ceiling=coverage,misleading_hits=misleading,candidate_count_total=sum(len(r['candidates']) for r in rows),max_candidates=max(len(r['candidates']) for r in rows),query_types=len({r['target'] for r in rows}),query_bags=len({''.join(sorted(r['target'])) for r in rows}),equal_block_rates=rates))
assert summaries==load('results/E063/v1/summaries.json') and len(summaries)==264
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_known_key_lexicon');stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue(),encoding='utf-8');assert result.wasSuccessful()
run=load('results/E063/v1/run.json');assert run['query_occurrences']==len(actual) and run['fit_entries']==80000 and run['lexicon_bags']==len(lex) and run['summary_rows']==len(summaries)
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_known_key_lexicon.py'),tests=result.testsRun,prior_unique_hash_checks=len(prior),fit_entries=80000,query_occurrences=len(actual),lexicon_bags=len(lex),summary_rows=len(summaries),main_holdout_used=False))
print(load('results/E063/v1/validation.json'))
