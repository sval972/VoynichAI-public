"""Independent rank allocation, exact paths and tuple-window overlap checks."""
import sys,random,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_domain_transfer import chunks,spanrows,state,bag,summary
from src.models.context_path_reference import decoder
OUT=ROOT/'results/E089/v1'
def verify_windows(fit,query,n):
 lookup={}
 for ci,c in enumerate(chunks(fit)):
  words=[r['target'] for r in c]
  for i,seq in enumerate(zip(*(words[k:] for k in range(n)))):
   if seq not in lookup:lookup[seq]=dict(segment=ci,start=i,token_ids=[r['token_id'] for r in c[i:i+n]])
 rows=[];union=set()
 for ci,c in enumerate(chunks(query)):
  words=[r['target'] for r in c]
  for i,seq in enumerate(zip(*(words[k:] for k in range(n)))):
   witness=lookup.get(seq);ids=[r['token_id'] for r in c[i:i+n]]
   if witness:union|=set(ids)
   rows.append(dict(segment=ci,start=i,group=c[i]['group'],token_ids=ids,words=list(seq),match=witness is not None,first_fit_witness=witness))
 return rows,union

def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E089_preregistration.json');freeze=load(OUT/'frozen.json');assert freeze['created_utc']>reg['frozen_utc']
 for p,h in {**reg['inputs'],**freeze['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
 allocation=load(OUT/'allocation.json');models=load(OUT/'models.json');npreds=npaths=nwindows=0
 for li,lang in enumerate(['LA','EN']):
  out=OUT/lang;assert load(out/'started.json')['created_utc']>freeze['created_utc'];pool=[r for p in readgz('results/E087/v1/'+lang+'/paragraph_spans.jsonl.gz') for r in spanrows(lang,p,p['spans'])];rank={};offsets=Counter();ranked=[]
  for i,r in enumerate(pool):
   g=r['group']
   if g not in rank:rank[g]=len(rank)
   ranked.append((offsets[g],rank[g],i));offsets[g]+=1
  selected=sorted(ranked)[:20000];indices={x[2] for x in selected};fit=[r for i,r in enumerate(pool) if i in indices];assert fit==readgz(OUT/f'fit_{lang}.jsonl.gz');assert allocation[lang]==dict(counts=dict(Counter(r['group'] for r in fit)),rounds=max(x[0] for x in selected)+1);st=state(fit);assert st==models[lang];reference=decoder(st);lex=defaultdict(list)
  for w in st['words']:lex[bag(w)].append(w)
  query=readgz(f'results/E088/v1/query_{lang}.jsonl.gz');cs=chunks(query);groupids=[g['group'] for g in load(f'results/E088/v1/query_groups_{lang}.json')['groups']];alls=[];allg=[];actual=None;invariant=None
  for rep in range(10):
   rng=random.Random(88000+100*li+rep);seq=readgz(out/f'segments_{rep}.jsonl.gz');expected=[];assert len(seq)==len(cs)
   for si,(chunk,s) in enumerate(zip(cs,seq)):
    order=list(range(len(chunk)))
    if rep:rng.shuffle(order)
    rr=[chunk[i] for i in order];candidates=[sorted(lex.get(bag(r['target']),[])) or ['<UNK>'] for r in rr];dec=reference(candidates);assert s==dict(segment=si,source_token_ids=[r['token_id'] for r in chunk],order=order,candidates=candidates,**dec);npaths+=1
    for r,c,u,b in zip(rr,candidates,dec['unigram'],dec['bigram']):expected.append(dict(**r,segment=si,candidates=c,unigram=u,bigram=b))
   assert expected==readgz(out/f'predictions_{rep}.jsonl.gz');npreds+=len(expected);cur={r['token_id']:(r['candidates'],r['unigram']) for r in expected}
   if invariant is None:invariant=cur;actual=expected
   else:assert invariant==cur
   alls.append(dict(language=lang,arm='BALANCED',repetition=rep,**summary(expected)));allg.extend(dict(language=lang,arm='BALANCED',repetition=rep,group=g,**summary([r for r in expected if r['group']==g])) for g in groupids)
  assert alls==load(out/'summary.json') and allg==load(out/'source_groups.json');ovs=[];ovg=[];strata=[]
  for arm in ['BALANCED','NEW','BIBLE']:
   fitting=fit if arm=='BALANCED' else readgz(f'results/E088/v1/fit_{lang}_{arm}.jsonl.gz');pred=actual if arm=='BALANCED' else readgz(f'results/E088/v1/groups/{lang}_{arm}_0_predictions.jsonl.gz')
   for n in [3,5,10]:
    windows,covered=verify_windows(fitting,query,n);assert windows==readgz(out/f'overlap_{arm}_{n}.jsonl.gz') and sorted(covered)==load(out/f'covered_{arm}_{n}.json');nwindows+=len(windows);ovs.append(dict(language=lang,arm=arm,n=n,query_tokens=len(query),windows=len(windows),matched_windows=sum(w['match'] for w in windows),covered_tokens=len(covered)))
    for g in groupids:
     ww=[w for w in windows if w['group']==g];rr=[r for r in query if r['group']==g];ovg.append(dict(language=lang,arm=arm,n=n,group=g,query_tokens=len(rr),windows=len(ww),matched_windows=sum(w['match'] for w in ww),covered_tokens=sum(r['token_id'] in covered for r in rr)))
    if n==5:
     for flag in [False,True]:strata.append(dict(language=lang,arm=arm,covered_by_five_word_match=flag,**summary([r for r in pred if (r['token_id'] in covered)==flag])))
  assert ovs==load(out/'overlap_summary.json') and ovg==load(out/'overlap_groups.json') and strata==load(out/'five_word_strata.json');print(lang,'verified',flush=True)
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_breadth_overlap','tests.test_domain_transfer'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0;prior=len(prior_checks());dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=11,predictions=npreds,exact_paths=npaths,query_windows=nwindows,main_holdout_used=False));print('PASS',npreds,npaths,nwindows,prior,flush=True)
if __name__=='__main__':main()
