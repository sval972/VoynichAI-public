"""E089 fitting breadth diagnostic on exposed fixed queries."""
import sys,time
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.run_domain_transfer import from_spans,make_model
from src.statistics.domain_transfer import segments,orders,summarize
from src.statistics.breadth_overlap import balanced,overlap
from src.models.known_key_context import decode
OUT=ROOT/'results/E089/v1'
CODE=['tools/run_breadth_overlap.py','src/statistics/breadth_overlap.py','tests/test_breadth_overlap.py','tools/run_domain_transfer.py','src/statistics/domain_transfer.py','src/models/known_key_context.py']
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E089_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);models={};alloc={}
 for lang in ['LA','EN']:
  pool=[r for p in readgz('results/E087/v1/'+lang+'/paragraph_spans.jsonl.gz') for r in from_spans(lang,p)];rr,counts,rounds=balanced(pool,20000);savegz(OUT/f'fit_{lang}.jsonl.gz',rr);models[lang]=make_model(rr).state();alloc[lang]=dict(counts=counts,rounds=rounds)
 dump(OUT/'models.json',models);dump(OUT/'allocation.json',alloc);paths=CODE+['results/E089/v1/'+p for p in ['models.json','allocation.json','fit_LA.jsonl.gz','fit_EN.jsonl.gz']];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},queries_reused_from='E088',main_holdout_used=False));print('Balanced models frozen',[(l,len(m['words'])) for l,m in models.items()],flush=True)
def execute(lang):
 for p,h in load(OUT/'frozen.json')['hashes'].items():assert sha(p)==h
 out=OUT/lang;assert not out.exists();out.mkdir();started=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));queries=readgz('results/E088/v1/query_'+lang+'.jsonl.gz');chunks=segments(queries);fit=readgz(OUT/f'fit_{lang}.jsonl.gz');model=make_model(fit);assert model.state()==load(OUT/'models.json')[lang];lex=defaultdict(list)
 for w in model.words:lex[''.join(sorted(w))].append(w)
 summaries=[];groupids=[r['group'] for r in load('results/E088/v1/query_groups_'+lang+'.json')['groups']];group_summaries=[];actual=None
 for rep in range(10):
  pred=[];seq=[]
  for si,(chunk,order) in enumerate(zip(chunks,orders(chunks,['LA','EN'].index(lang),rep))):
   rr=[chunk[i] for i in order];cs=[sorted(lex[''.join(sorted(r['target']))]) or ['<UNK>'] for r in rr];dec=decode(model,cs);seq.append(dict(segment=si,source_token_ids=[r['token_id'] for r in chunk],order=order,candidates=cs,**dec))
   for r,c,u,b in zip(rr,cs,dec['unigram'],dec['bigram']):pred.append(dict(**r,segment=si,candidates=c,unigram=u,bigram=b))
  savegz(out/f'predictions_{rep}.jsonl.gz',pred);savegz(out/f'segments_{rep}.jsonl.gz',seq);summaries.append(dict(language=lang,arm='BALANCED',repetition=rep,**summarize(pred)));group_summaries.extend(dict(language=lang,arm='BALANCED',repetition=rep,group=g,**summarize([r for r in pred if r['group']==g])) for g in groupids)
  if rep==0:actual=pred
 overlap_summary=[];overlap_groups=[];strata=[]
 for arm in ['BALANCED','NEW','BIBLE']:
  fitting=fit if arm=='BALANCED' else readgz(f'results/E088/v1/fit_{lang}_{arm}.jsonl.gz');pred=actual if arm=='BALANCED' else readgz(f'results/E088/v1/groups/{lang}_{arm}_0_predictions.jsonl.gz')
  for n in [3,5,10]:
   windows,covered=overlap(segments(fitting),chunks,n);savegz(out/f'overlap_{arm}_{n}.jsonl.gz',windows);dump(out/f'covered_{arm}_{n}.json',covered);covered=set(covered);overlap_summary.append(dict(language=lang,arm=arm,n=n,query_tokens=len(queries),windows=len(windows),matched_windows=sum(w['match'] for w in windows),covered_tokens=len(covered)))
   for g in groupids:
    ww=[w for w in windows if w['group']==g];rr=[r for r in queries if r['group']==g];overlap_groups.append(dict(language=lang,arm=arm,n=n,group=g,query_tokens=len(rr),windows=len(ww),matched_windows=sum(w['match'] for w in ww),covered_tokens=sum(r['token_id'] in covered for r in rr)))
   if n==5:
    for flag in [False,True]:strata.append(dict(language=lang,arm=arm,covered_by_five_word_match=flag,**summarize([r for r in pred if (r['token_id'] in covered)==flag])))
 dump(out/'summary.json',summaries);dump(out/'source_groups.json',group_summaries);dump(out/'overlap_summary.json',overlap_summary);dump(out/'overlap_groups.json',overlap_groups);dump(out/'five_word_strata.json',strata);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started));print(lang,summaries[0],flush=True);print(lang,overlap_summary,flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else execute(sys.argv[1])
