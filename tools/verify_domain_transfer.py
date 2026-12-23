"""E088 independent selection, count-vector candidates and full-path checks."""
import sys,random,subprocess,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_source_views import expected_spans
from src.models.context_path_reference import decoder
OUT=ROOT/'results/E088/v1'
def chunks(rows):
 runs=[]
 for i,r in enumerate(rows):
  if i==0 or r['paragraph_id']!=rows[i-1]['paragraph_id'] or r['ordinal']-rows[i-1]['ordinal']!=1:runs.append([])
  runs[-1].append(r)
 return [run[a:a+32] for run in runs for a in range(0,len(run),32)]
def spanrows(lang,p,ss):
 words=[s for s in ss if s['kind']=='word']
 return [dict(token_id=lang+'|'+p['paragraph_id']+'|'+str(s['span_index']),target=s['target'],paragraph_id=p['paragraph_id'],group=p['group'],ordinal=i,span_index=s['span_index']) for i,s in enumerate(words) if s['eligible']]
def state(rows):
 cs=chunks(rows);w=Counter(r['target'] for r in rows);edges=Counter()
 for chunk in cs:
  seq=['<BOS>']+[r['target'] for r in chunk];edges.update(zip(seq,seq[1:]))
 contexts=Counter()
 for (a,b),n in edges.items():contexts[a]+=n
 return dict(n=len(rows),k=len(w)+1,words=dict(sorted(w.items())),contexts=dict(sorted(contexts.items())),transitions=[[a,b,n] for (a,b),n in sorted(edges.items())])
def summary(rr):
 s={'n':len(rr),'target_present':0,'bag_hits':0,'singleton_wrong':0,'gains':0,'regressions':0};mult=Counter()
 for method in ['unigram','bigram']:
  for result in ['correct','wrong','abstained']:s[method+'_'+result]=0
 for r in rr:
  target=r['target'];cs=r['candidates'];real=cs!=['<UNK>'];s['target_present']+=target in cs;s['bag_hits']+=real;s['singleton_wrong']+=real and len(cs)==1 and target not in cs;mult[str(len(cs) if real else 0)]+=1
  for m in ['unigram','bigram']:s[m+('_abstained' if r[m]=='<UNK>' else '_correct' if r[m]==target else '_wrong')]+=1
  s['gains']+=r['bigram']==target and r['unigram']!=target;s['regressions']+=r['unigram']==target and r['bigram']!=target
 s['net_gain']=s['gains']-s['regressions'];s['candidate_multiplicity']=dict(mult);return s
def bag(w):return tuple(sorted(Counter(w).items()))
def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E088_preregistration.json');freeze=load(OUT/'frozen.json');qstart=load(OUT/'query_started.json');assert reg['frozen_utc']<freeze['created_utc']<qstart['created_utc'];assert qstart['freeze_sha256']==sha(OUT/'frozen.json')
 for p,h in {**reg['inputs'],**freeze['hashes'],**load(OUT/'query_ready.json')['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
 models=load(OUT/'models.json');exposure=[];npaths=npreds=0;allsummaries=[];allgroups=[];usage=readgz('results/E087/v1/paragraph_usage.jsonl.gz');groupmeta=load('results/E087/v1/groups.json')
 for li,(lang,oldview) in enumerate([('LA','LA_EXPANDED'),('EN','EN_LETTERS')]):
  fits={};new=[r for p in readgz('results/E087/v1/'+lang+'/paragraph_spans.jsonl.gz') for r in spanrows(lang,p,p['spans'])][:20000]
  old=[dict(token_id=r['token_id'],target=r['target'],paragraph_id=r['book']+'|'+r['verse_id'],group=r['book'],ordinal=int(r['token_id'].split('|')[-1])) for r in readgz('results/E078/v1/fitting_'+oldview+'.jsonl.gz')]
  for arm,rr in [('NEW',new),('BIBLE',old)]:assert rr==readgz(OUT/f'fit_{lang}_{arm}.jsonl.gz') and len(rr)==20000;fits[arm]=rr;assert state(rr)==models[lang+'_'+arm]
  evalusage={u['id']:u for u in usage if u['language']==lang and u['usage']=='evaluation'};counts=Counter();quota=250 if lang=='LA' else 30;query=[];visited=[]
  for p in readgz('results/E086/v1/'+lang+'/nodes.jsonl.gz'):
   if p['id'] not in evalusage:continue
   u=evalusage[p['id']];g=u['group']
   if counts[g]>=quota:continue
   ss=expected_spans(p['text'],lang);rr=dict(paragraph_id=p['id'],group=g,spans=ss);visited.append(rr);chosen=spanrows(lang,rr,ss)[:quota-counts[g]];query.extend(chosen);counts[g]+=len(chosen);exposure.append(dict(language=lang,group=g,paragraph_id=p['id'],paragraph_text_sha256=hashlib.sha256(p['text'].encode()).hexdigest(),all_paragraph_spans_exposed=True,selected_words=len(chosen),word_spans=sum(s['kind']=='word' for s in ss),ineligible_words=sum(s['kind']=='word' and not s['eligible'] for s in ss)))
  assert query==readgz(OUT/f'query_{lang}.jsonl.gz') and visited==readgz(OUT/f'visited_paragraphs_{lang}.jsonl.gz');groupids=[g['group'] for g in groupmeta if g['language']==lang and g['usage']=='evaluation'];assert load(OUT/f'query_groups_{lang}.json')==dict(quota=quota,groups=[dict(group=g,n=counts[g],shortage=max(0,quota-counts[g])) for g in groupids]);assert not({r['token_id'] for r in query}&{r['token_id'] for r in new});cs=chunks(query)
  for arm in ['NEW','BIBLE']:
   st=models[lang+'_'+arm];reference=decoder(st);lex=defaultdict(list)
   for w in st['words']:lex[bag(w)].append(w)
   baseline=None
   for rep in range(10):
    stem=f'{lang}_{arm}_{rep}';done=load(OUT/'groups'/f'{stem}.json')
    for p,h in done['hashes'].items():assert sha(p)==h
    predictions=readgz(OUT/'groups'/f'{stem}_predictions.jsonl.gz');seq=readgz(OUT/'groups'/f'{stem}_segments.jsonl.gz');assert len(seq)==len(cs);rng=random.Random(88000+100*li+rep);expected=[]
    for si,(chunk,s) in enumerate(zip(cs,seq)):
     order=list(range(len(chunk)))
     if rep:rng.shuffle(order)
     rr=[chunk[i] for i in order];candidates=[sorted(lex.get(bag(r['target']),[])) or ['<UNK>'] for r in rr];dec=reference(candidates);assert s==dict(segment=si,source_token_ids=[r['token_id'] for r in chunk],order=order,candidates=candidates,**dec);npaths+=1
     for r,c,u,b in zip(rr,candidates,dec['unigram'],dec['bigram']):expected.append(dict(**r,segment=si,candidates=c,unigram=u,bigram=b))
    assert expected==predictions;npreds+=len(predictions);invariant={r['token_id']:(r['candidates'],r['unigram']) for r in predictions}
    if baseline is None:baseline=invariant
    else:assert invariant==baseline
    s=dict(language=lang,arm=arm,repetition=rep,**summary(expected));gg=[dict(language=lang,arm=arm,repetition=rep,group=g,**summary([r for r in expected if r['group']==g])) for g in groupids];assert done['summary']==s and done['source_groups']==gg;allsummaries.append(s);allgroups+=gg
   print(lang,arm,'verified',flush=True)
 assert exposure==load(OUT/'query_exposure.json');assert allsummaries==load(OUT/'summary.json') and allgroups==load(OUT/'source_groups.json')
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_domain_transfer','tests.test_source_control_views'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0;prior=len(prior_checks());dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=13,predictions=npreds,exact_paths=npaths,source_group_summaries=len(allgroups),reached_paragraphs=len(exposure),main_holdout_used=False));print('PASS',npreds,npaths,prior,flush=True)
if __name__=='__main__':main()
