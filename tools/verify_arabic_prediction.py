from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,hashlib,random,gzip,json,re,unicodedata,xml.etree.ElementTree as E
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_matched_prediction import inspect_fit,check_summary
OUT=Path('results/E116/v1');reg=load('data/metadata/E116_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
for p,h in load((OUT/'started.json').as_posix())['code_hashes'].items():assert sha(p)==h
vr=load('data/metadata/E115_preregistration.json');raw=Path('data/raw/E111_sources/canon_current.xml').read_bytes();ps=[r for r in readgz('results/E112/v1/nodes.jsonl.gz') if r['tag']=='p' and r['book_path']==reg['calibration_group']];meta=readgz(OUT/'CALIBRATION_paragraphs.jsonl.gz');assert len(ps)==len(meta)==500;pools={'INCLUSIVE':[],'UNMARKED_PARAGRAPHS':[]};nchunks=0
with gzip.open(OUT/'CALIBRATION_chunks.jsonl.gz','rt',encoding='utf-8') as f:
 it=iter(f)
 for p,saved in zip(ps,meta):
  frag=raw[p['byte_start']:p['byte_end']];assert hashlib.sha256(frag).hexdigest()==p['raw_sha256'];el=E.fromstring(b'<w xmlns="http://www.tei-c.org/ns/1.0">'+frag+b'</w>')[0];text=''.join(el.itertext());assert text==p['inclusive_text'];ann=p['annotation_ids'];tags={x.tag.rsplit('}',1)[-1] for x in el.iter()};choice=bool(tags&{'choice','sic','corr'});flag=any(c in '<>[]' for c in text);views=[] if choice else ['INCLUSIVE']
  if not choice and not flag and not ann:views.append('UNMARKED_PARAGRAPHS')
  flags=dict(paragraph_literal_notation=flag,paragraph_annotation_ids=ann);assert saved==dict(path=p['id'],source_byte_start=p['byte_start'],source_byte_end=p['byte_end'],source_raw_sha256=p['raw_sha256'],book_path=p['book_path'],view_eligibility=views,choice_excluded=choice,**flags);cc=[]
  for i,m in enumerate(re.finditer(r'\S+',text)):
   surface=m.group();a=next((j for j,c in enumerate(surface) if not (unicodedata.category(c)[0]=='P' or c in '<>')),len(surface));z=len(surface)
   while z>a and (unicodedata.category(surface[z-1])[0]=='P' or surface[z-1] in '<>'):z-=1
   core=surface[a:z];nfc=unicodedata.normalize('NFC',core);removed=[dict(nfc_index=j,character=c) for j,c in enumerate(nfc) if c in vr['removed_marks']];word=''.join(c for c in nfc if c not in vr['removed_marks']);bad=sorted(set(word)-set(vr['letters']));reasons=(['empty_core'] if not word else [])+(['unsupported_codepoints'] if bad else []);r=dict(ordinal=i,paragraph_text_start=m.start(),paragraph_text_end=m.end(),surface=surface,prefix=surface[:a],suffix=surface[z:],raw_core=core,nfc_core=nfc,removed_vowels=removed,normalized_core=word,unsupported=bad,reasons=reasons,eligible=not reasons,literal_notation=any(c in '<>[]' for c in surface));assert json.loads(next(it))==dict(paragraph=p['id'],book_path=p['book_path'],**flags,**r);cc.append(r);nchunks+=1
  rr=[];run=[]
  for r in cc:
   if r['eligible']:run.append(r)
   else:
    if run:rr.append(run);run=[]
  if run:rr.append(run)
  for ri,run in enumerate(rr):
   for j in range(len(run)//4):
    ww=run[4*j:4*j+4];w=dict(segment_id=p['id']+'|run:'+str(ri),group_id=p['book_path'],start=4*j,content=[r['normalized_core'] for r in ww],chunk_ordinals=[r['ordinal'] for r in ww],paragraph_id=p['id'],**flags)
    for v in views:pools[v].append(w)
 assert next(it,None) is None
results=load((OUT/'summary.json').as_posix());fits=predictions=0
for view,pool in pools.items():
 dest=OUT/view;assert pool==readgz(dest/'calibration_pool.jsonl.gz');fit=readgz(f'results/E115/v1/{view}_pool.jsonl.gz');ds=readgz(dest/'draws.jsonl.gz');ms=readgz(dest/'models.jsonl.gz');pp=readgz(dest/'predictions.jsonl.gz');sc=readgz(dest/'scores.jsonl.gz');assert len(ds)==16 and len(ms)==len(pp)==len(sc)==32
 assert set(r['group_id'] for r in fit).isdisjoint({r['group_id'] for r in pool})
 for rep,d in enumerate(ds):
  seeds={role:int.from_bytes(hashlib.sha256(f'E116-v1|{view}|{rep}|{role}'.encode()).digest()[:16],'big') for role in ['fit','evaluation']};ii=random.Random(seeds['fit']).sample(range(len(fit)),512);ee=sorted(random.Random(seeds['evaluation']).sample(range(len(pool)),64));assert d==dict(repetition=rep,seeds=seeds,fit128=sorted(ii[:128]),fit512=sorted(ii),evaluation=ee)
  for k,budget in enumerate([128,512]):
   idx=2*rep+k;m,p,s=ms[idx],pp[idx],sc[idx]
   for r in [m,p,s]:assert r['repetition']==rep and r['budget']==budget
   tr=[[list(w) for w in fit[i]['content']] for i in d['fit'+str(budget)]];ev=[[list(w) for w in pool[i]['content']] for i in ee];predictions+=inspect_fit(tr,ev,m,p,s);fits+=1
 result=results[view];assert result==load(dest/'summary.json');check_summary(sc,result['summary']);delta=result['summary']['512']['gains']['CTX_minus_EDGE']['mean']-result['summary']['128']['gains']['CTX_minus_EDGE']['mean'];assert result['prediction_delta']==delta and result['prediction_passed']==(delta>0);assert result['positive_draws']=={str(b):sum(r['budget']==b and r['score']['gain']['CTX_minus_EDGE']>0 for r in sc) for b in [128,512]}
assert 'Ran 26 tests' in (OUT/'tests.txt').read_text(encoding='utf-8') and 'OK' in (OUT/'tests.txt').read_text(encoding='utf-8');exposure=load('data/metadata/E116_exposure.json');assert exposure['closed_evaluation_group']==reg['evaluation_group_closed'] and exposure['main_native_holdout_used'] is False
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fits=fits,predictions=predictions,probabilities=3*predictions,calibration_paragraphs=len(ps),calibration_chunks=nchunks,calibration_windows={v:len(p) for v,p in pools.items()},tests=26,prior_unique_hash_checks=len(prior),main_holdout_used=False,final_evaluation_closed=True));print(load((OUT/'validation.json').as_posix()))
