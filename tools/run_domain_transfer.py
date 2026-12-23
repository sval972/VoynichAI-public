"""E088 equal-budget source-domain controls; checkpoint every model/reference."""
import sys,time,hashlib
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.models.known_key_context import WordModel,decode
from src.corpus.source_control_views import spans
from src.statistics.domain_transfer import segments,orders,summarize
OUT=ROOT/'results/E088/v1';VIEWS={'LA':'LA_EXPANDED','EN':'EN_LETTERS'}
CODE=['tools/run_domain_transfer.py','src/statistics/domain_transfer.py','tests/test_domain_transfer.py','src/models/known_key_context.py','src/corpus/source_control_views.py']
def from_spans(lang,p):
 result=[];ordinal=0
 for s in p['spans']:
  if s['kind']!='word':continue
  if s['eligible']:result.append(dict(token_id=lang+'|'+p['paragraph_id']+'|'+str(s['span_index']),target=s['target'],paragraph_id=p['paragraph_id'],group=p['group'],ordinal=ordinal,span_index=s['span_index']))
  ordinal+=1
 return result

def make_model(rows):return WordModel([[r['target'] for r in c] for c in segments(rows)])
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E088_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);(OUT/'groups').mkdir();models={}
 for lang in VIEWS:
  new=[r for p in readgz('results/E087/v1/'+lang+'/paragraph_spans.jsonl.gz') for r in from_spans(lang,p)][:20000];assert len(new)==20000
  bible=[dict(token_id=r['token_id'],target=r['target'],paragraph_id=r['book']+'|'+r['verse_id'],group=r['book'],ordinal=int(r['token_id'].split('|')[-1])) for r in readgz('results/E078/v1/fitting_'+VIEWS[lang]+'.jsonl.gz')];assert len(bible)==20000
  for arm,rows in [('NEW',new),('BIBLE',bible)]:
   savegz(OUT/f'fit_{lang}_{arm}.jsonl.gz',rows);models[lang+'_'+arm]=make_model(rows).state()
 dump(OUT/'models.json',models);paths=CODE+['results/E088/v1/models.json']+[f'results/E088/v1/fit_{lang}_{arm}.jsonl.gz' for lang in VIEWS for arm in ['NEW','BIBLE']]
 dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E088_preregistration.json'),hashes={p:sha(p) for p in paths},main_holdout_used=False));print('Models frozen',[(k,v['n'],len(v['words'])) for k,v in models.items()],flush=True)
def queries():
 freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 assert not (OUT/'query_started.json').exists();dump(OUT/'query_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));allusage=readgz('results/E087/v1/paragraph_usage.jsonl.gz');groupmeta=load('results/E087/v1/groups.json');exposure=[]
 for lang in VIEWS:
  quota=250 if lang=='LA' else 30;gs=[g['group'] for g in groupmeta if g['language']==lang and g['usage']=='evaluation'];usage={u['id']:u for u in allusage if u['language']==lang and u['usage']=='evaluation'};counts=Counter();rows=[];visited=[]
  for p in readgz('results/E086/v1/'+lang+'/nodes.jsonl.gz'):
   if p['id'] not in usage:continue
   u=usage[p['id']];g=u['group']
   if counts[g]>=quota:continue
   ss=spans(p['text'],lang);parsed=dict(paragraph_id=p['id'],group=g,spans=ss);visited.append(parsed);chosen=from_spans(lang,parsed)[:quota-counts[g]];rows+=chosen;counts[g]+=len(chosen)
   exposure.append(dict(language=lang,group=g,paragraph_id=p['id'],paragraph_text_sha256=hashlib.sha256(p['text'].encode()).hexdigest(),all_paragraph_spans_exposed=True,selected_words=len(chosen),word_spans=sum(s['kind']=='word' for s in ss),ineligible_words=sum(s['kind']=='word' and not s['eligible'] for s in ss)))
  assert len({r['token_id'] for r in rows})==len(rows);assert not({r['token_id'] for r in rows}&{r['token_id'] for r in readgz(OUT/f'fit_{lang}_NEW.jsonl.gz')})
  savegz(OUT/f'query_{lang}.jsonl.gz',rows);savegz(OUT/f'visited_paragraphs_{lang}.jsonl.gz',visited);dump(OUT/f'query_groups_{lang}.json',dict(quota=quota,groups=[dict(group=g,n=counts[g],shortage=max(0,quota-counts[g])) for g in gs]));print(lang,'selected',len(rows),'groups',len(gs),'visited paragraphs',len(visited),flush=True)
 dump(OUT/'query_exposure.json',exposure);paths=[p for p in OUT.iterdir() if p.name.startswith(('query_','visited_')) and p.is_file()];dump(OUT/'query_ready.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}))
def evaluate():
 for record in ['frozen.json','query_ready.json']:
  for p,h in load(OUT/record)['hashes'].items():assert sha(p)==h
 summaries=[];allblocks=[];savedmodels=load(OUT/'models.json')
 for li,lang in enumerate(VIEWS):
  chunks=segments(readgz(OUT/f'query_{lang}.jsonl.gz'))
  for arm in ['NEW','BIBLE']:
   model=make_model(readgz(OUT/f'fit_{lang}_{arm}.jsonl.gz'));assert model.state()==savedmodels[lang+'_'+arm];lex=defaultdict(list)
   for w in model.words:lex[''.join(sorted(w))].append(w)
   for rep in range(10):
    stem=f'{lang}_{arm}_{rep}';done=OUT/'groups'/f'{stem}.json'
    if done.exists():
     d=load(done)
     for p,h in d['hashes'].items():assert sha(p)==h
     summaries.append(d['summary']);allblocks+=d['source_groups'];continue
    t=time.perf_counter();pred=[];seq=[]
    for si,(chunk,order) in enumerate(zip(chunks,orders(chunks,li,rep))):
     rr=[chunk[i] for i in order];cs=[sorted(lex[''.join(sorted(r['target']))]) or ['<UNK>'] for r in rr];dec=decode(model,cs);seq.append(dict(segment=si,source_token_ids=[r['token_id'] for r in chunk],order=order,candidates=cs,**dec))
     for r,c,u,b in zip(rr,cs,dec['unigram'],dec['bigram']):pred.append(dict(**r,segment=si,candidates=c,unigram=u,bigram=b))
    pp=OUT/'groups'/f'{stem}_predictions.jsonl.gz';sp=OUT/'groups'/f'{stem}_segments.jsonl.gz';assert not pp.exists() and not sp.exists();savegz(pp,pred);savegz(sp,seq);s=dict(language=lang,arm=arm,repetition=rep,**summarize(pred));groups=[dict(language=lang,arm=arm,repetition=rep,group=g['group'],**summarize([r for r in pred if r['group']==g['group']])) for g in load(OUT/f'query_groups_{lang}.json')['groups']];dump(done,dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-t,summary=s,source_groups=groups,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in [pp,sp]}));summaries.append(s);allblocks+=groups
   print(lang,arm,'complete',flush=True)
 dump(OUT/'summary.json',summaries);dump(OUT/'source_groups.json',allblocks);dump(OUT/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),groups=len(summaries),prediction_rows=sum(s['n'] for s in summaries),main_holdout_used=False));print([s for s in summaries if s['repetition']==0],flush=True)
if __name__=='__main__':{'prepare':prepare,'queries':queries,'evaluate':evaluate}[sys.argv[1]]()
