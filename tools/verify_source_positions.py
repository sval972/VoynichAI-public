"""Independent E090 character, interval, model and exact-path verification."""
import sys,hashlib,subprocess,itertools
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_source_views import expected_spans
from tools.verify_domain_transfer import chunks,spanrows,state,bag,summary
from tools.verify_breadth_overlap import verify_windows
from src.models.context_path_reference import decoder
OUT=ROOT/'results/E090/v1';POSITIONS=['PREFIX','MIDDLE','TAIL'];ARMS=['PREFIX','BALANCED','BIBLE']
def verify(lang):
 out=OUT/lang;assert not (out/'verification.json').exists();reg=load('data/metadata/E090_preregistration.json');freeze=load(OUT/'frozen.json');beg=load(out/'exposure_started.json');assert reg['frozen_utc']<freeze['created_utc']<beg['created_utc'];assert beg['freeze_sha256']==sha(OUT/'frozen.json')
 for p,h in {**reg['inputs'],**freeze['hashes'],**load(out/'queries_ready.json')['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
 usage={r['id']:r for r in readgz('results/E087/v1/paragraph_usage.jsonl.gz') if r['language']==lang and r['usage']=='calibration'};groupids=[g['group'] for g in load('results/E087/v1/groups.json') if g['language']==lang and g['usage']=='calibration'];parsed=[];rows=[];counts=Counter();bygroup=defaultdict(list);nspans=0
 for p in readgz('results/E086/v1/'+lang+'/nodes.jsonl.gz'):
  if p['id'] not in usage:continue
  u=usage[p['id']];ss=expected_spans(p['text'],lang);pr=dict(paragraph_id=p['id'],group=u['group'],paragraph_text_sha256=hashlib.sha256(p['text'].encode()).hexdigest(),spans=ss);parsed.append(pr);rr=spanrows(lang,pr,ss);rows+=rr;bygroup[u['group']]+=rr;nspans+=len(ss)
  for s in ss:
   if s['kind']=='word':counts['word_spans']+=1;counts['eligible' if s['eligible'] else s['reason']]+=1
 assert len(parsed)==len(usage) and parsed==readgz(out/'exposed_paragraphs.jsonl.gz') and rows==readgz(out/'eligible_rows.jsonl.gz');metadata=[];queries={p:[] for p in POSITIONS}
 for g in groupids:
  n=len(bygroup[g]);q=250 if lang=='LA' else 30;w=min(n,q);indices={'PREFIX':list(range(w)),'MIDDLE':list(range((n-w)//2,(n-w)//2+w)),'TAIL':list(range(n-w,n))};ranges={p:[idx[0],idx[-1]+1] if idx else [0,0] for p,idx in indices.items()};overlap={a+'|'+b:len(set(indices[a])&set(indices[b])) for a,b in itertools.combinations(POSITIONS,2)};unique=len(set().union(*(set(x) for x in indices.values())));metadata.append(dict(group=g,n=n,quota=q,width=w,intervals=ranges,pairwise_overlap=overlap,unique_selected=unique,shortage=q-w))
  for pos in POSITIONS:queries[pos]+=[bygroup[g][i] for i in indices[pos]]
 assert metadata==load(out/'intervals.json');expected_summary=dict(language=lang,usage='E087 calibration groups opened under E090 frozen evaluation',paragraphs=len(parsed),counts=dict(counts),groups=len(groupids),unique_selected=sum(m['unique_selected'] for m in metadata),selection_observations=sum(3*m['width'] for m in metadata),main_holdout_used=False);assert expected_summary==load(out/'exposure_summary.json')
 for pos in POSITIONS:assert queries[pos]==readgz(out/f'query_{pos}.jsonl.gz')
 npaths=npreds=nwindows=0;alls=[];allg=[];allovs=[];allovg=[];allstrata=[]
 for arm in ARMS:
  fit=readgz(f'results/E089/v1/fit_{lang}.jsonl.gz') if arm=='BALANCED' else readgz(f'results/E088/v1/fit_{lang}_{"NEW" if arm=="PREFIX" else arm}.jsonl.gz');st=state(fit);expected=load('results/E089/v1/models.json')[lang] if arm=='BALANCED' else load('results/E088/v1/models.json')[lang+'_'+('NEW' if arm=='PREFIX' else arm)];assert st==expected;assert not({r['token_id'] for r in fit}&{r['token_id'] for r in rows});reference=decoder(st);lex=defaultdict(list)
  for word in st['words']:lex[bag(word)].append(word)
  for pos in POSITIONS:
   dest=out/(arm+'_'+pos);query=queries[pos];cs=chunks(query);seq=readgz(dest/'segments.jsonl.gz');pred=[];assert len(seq)==len(cs)
   for si,(chunk,s) in enumerate(zip(cs,seq)):
    candidates=[sorted(lex.get(bag(r['target']),[])) or ['<UNK>'] for r in chunk];dec=reference(candidates);assert s==dict(segment=si,source_token_ids=[r['token_id'] for r in chunk],candidates=candidates,**dec);npaths+=1
    for r,c,u,b in zip(chunk,candidates,dec['unigram'],dec['bigram']):pred.append(dict(**r,segment=si,candidates=c,unigram=u,bigram=b))
   assert pred==readgz(dest/'predictions.jsonl.gz');npreds+=len(pred);s=dict(language=lang,arm=arm,position=pos,**summary(pred));gg=[dict(language=lang,arm=arm,position=pos,group=g,**summary([r for r in pred if r['group']==g])) for g in groupids];ovs=[];ovg=[];strata=[]
   for n in [3,5,10]:
    ww,covered=verify_windows(fit,query,n);assert ww==readgz(dest/f'overlap_{n}.jsonl.gz') and sorted(covered)==load(dest/f'covered_{n}.json');nwindows+=len(ww);ovs.append(dict(language=lang,arm=arm,position=pos,n=n,query_tokens=len(query),windows=len(ww),matched_windows=sum(w['match'] for w in ww),covered_tokens=len(covered)))
    for g in groupids:
     w=[r for r in ww if r['group']==g];q=[r for r in query if r['group']==g];ovg.append(dict(language=lang,arm=arm,position=pos,n=n,group=g,query_tokens=len(q),windows=len(w),matched_windows=sum(r['match'] for r in w),covered_tokens=sum(r['token_id'] in covered for r in q)))
    if n==5:
     for flag in [False,True]:strata.append(dict(language=lang,arm=arm,position=pos,covered_by_five_word_match=flag,**summary([r for r in pred if (r['token_id'] in covered)==flag])))
   done=load(dest/'completed.json');assert done['summary']==s and done['source_groups']==gg and done['overlap_summary']==ovs and done['overlap_groups']==ovg and done['five_word_strata']==strata;alls.append(s);allg+=gg;allovs+=ovs;allovg+=ovg;allstrata+=strata
 assert alls==load(out/'summary.json') and allg==load(out/'source_groups.json') and allovs==load(out/'overlap_summary.json') and allovg==load(out/'overlap_groups.json') and allstrata==load(out/'five_word_strata.json')
 dump(out/'verification.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),predictions=npreds,exact_paths=npaths,query_windows=nwindows,exposed_spans=nspans,groups=len(groupids)));print(lang,'PASS',npreds,npaths,nwindows,flush=True)
def final():
 assert not (OUT/'validation.json').exists();sources={l:load(OUT/l/'verification.json') for l in ['LA','EN']}
 for s in sources.values():assert s['status']=='pass' and s['verifier_sha256']==sha(__file__)
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_source_positions','tests.test_breadth_overlap','tests.test_domain_transfer','tests.test_source_control_views'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0;prior=len(prior_checks());dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=25,sources=sources,main_holdout_used=False));print('PASS prior',prior,flush=True)
if __name__=='__main__':final() if sys.argv[1]=='final' else verify(sys.argv[1])
