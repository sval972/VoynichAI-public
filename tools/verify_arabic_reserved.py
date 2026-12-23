"""Independent E130 source-span, view/window, frozen-count and rational-loss replay."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import sys,gzip,json,re,hashlib,random,math,unicodedata,xml.etree.ElementTree as E
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_matched_prediction import inspect_fit
O=Path('results/E130/v1');VIEWS=['INCLUSIVE','UNMARKED_PARAGRAPHS']
def close(a,b):assert abs(a-b)<1e-12,(a,b)
def main():
 reg=load('data/metadata/E130_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert reg['frozen_utc']<load(O/'started.json')['created_utc']
 for p,h in {**reg['inputs'],**reg['code_hashes']}.items():assert sha(p)==h,p
 assert load(O/'started.json')['code_hashes']==reg['code_hashes']
 rules=load('data/metadata/E115_preregistration.json');assert unicodedata.unidata_version==rules['unicode_version'];book=reg['evaluation_group'];raw=Path('data/raw/E111_sources/canon_current.xml').read_bytes();ps=[]
 pat=re.compile(br'"book_path"\s*:\s*'+re.escape(json.dumps(book).encode()));tag=re.compile(br'"tag"\s*:\s*"p"')
 with gzip.open('results/E112/v1/nodes.jsonl.gz','rb') as f:
  for line in f:
   if pat.search(line) and tag.search(line):
    p=json.loads(line);assert p['book_path']==book and p['tag']=='p' and p['id'].startswith(book+'/');ps.append(p)
 paragraphs=readgz(O/'EVALUATION_paragraphs.jsonl.gz');assert len(ps)==len(paragraphs) and len({p['id'] for p in ps})==len(ps);pools={v:[] for v in VIEWS};nchunks=0
 with gzip.open(O/'EVALUATION_chunks.jsonl.gz','rt',encoding='utf-8') as f:
  stream=iter(f)
  for p,meta in zip(ps,paragraphs):
   frag=raw[p['byte_start']:p['byte_end']];assert hashlib.sha256(frag).hexdigest()==p['raw_sha256'];el=E.fromstring(b'<w xmlns="http://www.tei-c.org/ns/1.0">'+frag+b'</w>')[0];assert el.tag.rsplit('}',1)[-1]=='p';text=''.join(el.itertext());assert text==p['inclusive_text'];ann=[]
   def walk(node,path):
    cc=Counter()
    for child in node:
     name=child.tag.rsplit('}',1)[-1];cc[name]+=1;cp=path+'/'+name+'['+str(cc[name])+']'
     if name in {'add','choice','sic','corr'}:ann.append(cp)
     walk(child,cp)
   walk(el,p['id']);assert ann==p['annotation_ids'];tags={x.tag.rsplit('}',1)[-1] for x in el.iter()};choice=bool(tags&{'choice','sic','corr'});flag=any(c in '<>[]' for c in text);views=[] if choice else ['INCLUSIVE']
   if not choice and not flag and not ann:views.append('UNMARKED_PARAGRAPHS')
   flags=dict(paragraph_literal_notation=flag,paragraph_annotation_ids=ann);assert meta==dict(path=p['id'],source_byte_start=p['byte_start'],source_byte_end=p['byte_end'],source_raw_sha256=p['raw_sha256'],book_path=p['book_path'],view_eligibility=views,choice_excluded=choice,**flags);cc=[]
   for i,m in enumerate(re.finditer(r'\S+',text)):
    surface=m.group();left=next((j for j,c in enumerate(surface) if not (unicodedata.category(c)[0]=='P' or c in '<>')),len(surface));right=len(surface)
    while right>left and (unicodedata.category(surface[right-1])[0]=='P' or surface[right-1] in '<>'):right-=1
    core=surface[left:right];nfc=unicodedata.normalize('NFC',core);removed=[dict(nfc_index=j,character=c) for j,c in enumerate(nfc) if c in rules['removed_marks']];word=''.join(c for c in nfc if c not in rules['removed_marks']);bad=sorted(set(word)-set(rules['letters']));reasons=(['empty_core'] if not word else [])+(['unsupported_codepoints'] if bad else [])
    r=dict(ordinal=i,paragraph_text_start=m.start(),paragraph_text_end=m.end(),surface=surface,prefix=surface[:left],suffix=surface[right:],raw_core=core,nfc_core=nfc,removed_vowels=removed,normalized_core=word,unsupported=bad,reasons=reasons,eligible=not reasons,literal_notation=any(c in '<>[]' for c in surface));assert json.loads(next(stream))==dict(paragraph=p['id'],book_path=p['book_path'],**flags,**r);cc.append(r);nchunks+=1
   rr=[];current=[]
   for r in cc:
    if r['eligible']:current.append(r)
    elif current:rr.append(current);current=[]
   if current:rr.append(current)
   for ri,run in enumerate(rr):
    for j in range(len(run)//4):
     ww=run[4*j:4*j+4];w=dict(segment_id=p['id']+'|run:'+str(ri),group_id=p['book_path'],start=4*j,content=[r['normalized_core'] for r in ww],chunk_ordinals=[r['ordinal'] for r in ww],paragraph_id=p['id'],**flags)
     assert all(ww[k+1]['ordinal']==ww[k]['ordinal']+1 for k in range(3))
     for v in views:pools[v].append(w)
  assert next(stream,None) is None
 predictions=0;models_verified=0;all_s=load(O/'summary.json')
 for view,pool in pools.items():
  dest=O/view;assert pool==readgz(dest/'evaluation_pool.jsonl.gz');seed=int.from_bytes(hashlib.sha256(f'E130-v1|{view}|evaluation'.encode()).digest()[:16],'big');ii=sorted(random.Random(seed).sample(range(len(pool)),256)) if len(pool)>=256 else [];ids=sorted({pool[i]['paragraph_id'] for i in ii});support=dict(pool_windows=len(pool),evaluation_windows=len(ii),sampled_paragraphs=len(ids),evaluation_groups=sorted({r['group_id'] for r in pool}),pass_gate=len(ii)==256 and len(ids)>=32);assert load(dest/'support.json')==support;assert load(dest/'selection.json')==dict(seed=seed,indices=ii,paragraph_ids=ids)
  if not support['pass_gate']:assert all_s[view]==dict(status='support_failed',support=support);continue
  old=[r for r in readgz(f'results/E118/v1/{view}/models.jsonl.gz') if r['budget']==8192];ms=readgz(dest/'models.jsonl.gz');assert ms==old and len(ms)==16;draws=readgz(f'results/E118/v1/{view}/draws.jsonl.gz');fit=readgz(f'results/E115/v1/{view}_pool.jsonl.gz');assert not {w['group_id'] for w in fit}&set(support['evaluation_groups']);pp=readgz(dest/'predictions.jsonl.gz');ss=readgz(dest/'scores.jsonl.gz');pars=readgz(dest/'paragraph_scores.jsonl.gz');assert len(pp)==len(ss)==len(pars)==16;ev=[[list(w) for w in pool[i]['content']] for i in ii]
  for rep,(m,p,s,par) in enumerate(zip(ms,pp,ss,pars)):
   for row in [m,p,s]:assert row['repetition']==rep and row['budget']==8192
   tr=[[list(w) for w in fit[i]['content']] for i in draws[rep]['fit']['8192']];predictions+=inspect_fit(tr,ev,m,p,s);models_verified+=1;by=defaultdict(list)
   for e,x in zip(p['examples'],p['predictions']):by[pool[ii[e['window_index']]]['paragraph_id']].append(x['bits']['CTX']-x['bits']['EDGE'])
   expected=[dict(paragraph_id=k,targets=len(z),gain=math.fsum(z)/len(z)) for k,z in sorted(by.items())];assert par['repetition']==rep and par['paragraphs']==expected;close(par['macro'],math.fsum(z['gain'] for z in expected)/len(expected))
  z=all_s[view];assert z==load(dest/'summary.json') and z['status']=='complete' and z['support']==support
  for m in ['U','CTX','EDGE']:close(z['losses'][m],math.fsum(r['score']['bits_per_boundary'][m] for r in ss)/16)
  g=[r['score']['gain']['CTX_minus_EDGE'] for r in ss];close(z['gain_mean'],math.fsum(g)/16);assert z['gain_min']==min(g) and z['gain_max']==max(g) and z['positive_models']==sum(x>0 for x in g);assert z['prediction_passed']==(math.fsum(g)/16>0)
  known=math.fsum(r['score']['known_gain']['CTX_minus_EDGE'] for r in ss)/16 if all(r['score']['known_boundaries'] for r in ss) else None
  if known is None:assert z['known_only_gain_mean'] is None
  else:close(z['known_only_gain_mean'],known)
  assert z['model_unknown_counts']==[r['score']['unknown_boundaries'] for r in ss];assert z['unseen_model_counts']=={k:[r['score'][k] for r in ss] for k in ['unseen_control','unseen_edge_context','unseen_ending']};assert z['alphabet_sizes']==sorted({r['alphabet_with_unknown'] for r in ss});close(z['macro_paragraph_gain_mean'],math.fsum(r['macro'] for r in pars)/16);assert z['unique_evaluation_targets']==3*len(ii) and z['model_target_occurrences']==16*3*len(ii)
  print(view,'source windows and16unchanged models replayed',flush=True)
 d=load(O/'decision.json');assert d['primary_pass']==all(r['status']=='complete' and r['prediction_passed'] for r in all_s.values());assert d['ready']==all(r['status']=='complete' for r in all_s.values()) and d['no_refitting'] and d['no_parameter_change'] and not d['native_final_test_used'];e=load('data/metadata/E130_exposure.json');assert e['evaluation_group_exposed']==book and e['Arabic_book2_now_exposed'] and not e['native_final_test_used'];assert load(O/'completed.json')['selected_paragraphs']==len(ps) and load(O/'completed.json')['selected_chunks']==nchunks;tests=(O/'tests.txt').read_text();assert 'Ran 34 tests' in tests and 'OK' in tests
 prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),independent_scorer_sha256=sha('tools/verify_matched_prediction.py'),source_paragraphs_replayed=len(ps),source_chunks_replayed=nchunks,pool_windows={v:len(p) for v,p in pools.items()},frozen_models_verified=models_verified,target_predictions_verified=predictions,rational_probabilities_verified=3*predictions,tests=34,prior_unique_hash_checks=len(prior),native_final_test_used=False,Arabic_book2_now_exposed=True));print(load(O/'validation.json'))
if __name__=='__main__':main()