"""E090 frozen-model prefix/middle/tail diagnostics on modern calibration groups."""
import sys,time,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.run_domain_transfer import from_spans,make_model
from src.corpus.source_control_views import spans
from src.statistics.domain_transfer import segments,summarize
from src.statistics.breadth_overlap import overlap
from src.statistics.source_positions import intervals
from src.models.known_key_context import decode
OUT=ROOT/'results/E090/v1';POSITIONS=['PREFIX','MIDDLE','TAIL'];ARMS=['PREFIX','BALANCED','BIBLE']
CODE=['tools/run_source_positions.py','src/statistics/source_positions.py','tests/test_source_positions.py','src/corpus/source_control_views.py','tools/run_domain_transfer.py','src/statistics/domain_transfer.py','src/statistics/breadth_overlap.py','src/models/known_key_context.py']
def fitting(lang,arm):return readgz(f'results/E089/v1/fit_{lang}.jsonl.gz') if arm=='BALANCED' else readgz(f'results/E088/v1/fit_{lang}_{"NEW" if arm=="PREFIX" else arm}.jsonl.gz')
def freeze():
 assert not OUT.exists();reg=load('data/metadata/E090_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E090_preregistration.json'),hashes={p:sha(p) for p in CODE},models='E088/E089 immutable states',main_holdout_used=False));print('Frozen before new group features',flush=True)
def checkfreeze():
 for p,h in load(OUT/'frozen.json')['hashes'].items():assert sha(p)==h
 for p,h in load('data/metadata/E090_preregistration.json')['inputs'].items():assert sha(p)==h

def extract(lang):
 checkfreeze();out=OUT/lang;assert not out.exists();out.mkdir();dump(out/'exposure_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));usage={u['id']:u for u in readgz('results/E087/v1/paragraph_usage.jsonl.gz') if u['language']==lang and u['usage']=='calibration'};groupids=[r['group'] for r in load('results/E087/v1/groups.json') if r['language']==lang and r['usage']=='calibration'];parsed=[];rows=[];counts=Counter();bygroup=defaultdict(list)
 for p in readgz('results/E086/v1/'+lang+'/nodes.jsonl.gz'):
  if p['id'] not in usage:continue
  u=usage[p['id']];ss=spans(p['text'],lang);pr=dict(paragraph_id=p['id'],group=u['group'],paragraph_text_sha256=hashlib.sha256(p['text'].encode()).hexdigest(),spans=ss);parsed.append(pr);rr=from_spans(lang,pr);rows.extend(rr);bygroup[u['group']].extend(rr)
  for s in ss:
   if s['kind']=='word':counts['word_spans']+=1;counts['eligible' if s['eligible'] else s['reason']]+=1
 assert len(parsed)==len(usage);savegz(out/'exposed_paragraphs.jsonl.gz',parsed);savegz(out/'eligible_rows.jsonl.gz',rows);metadata=[dict(group=g,**intervals(len(bygroup[g]),250 if lang=='LA' else 30)) for g in groupids];dump(out/'intervals.json',metadata)
 for pos in POSITIONS:
  selected=[]
  for m in metadata:a,b=m['intervals'][pos];selected.extend(bygroup[m['group']][a:b])
  savegz(out/f'query_{pos}.jsonl.gz',selected)
 dump(out/'exposure_summary.json',dict(language=lang,usage='E087 calibration groups opened under E090 frozen evaluation',paragraphs=len(parsed),counts=dict(counts),groups=len(groupids),unique_selected=sum(m['unique_selected'] for m in metadata),selection_observations=sum(3*m['width'] for m in metadata),main_holdout_used=False));paths=list(out.iterdir());dump(out/'queries_ready.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths if p.is_file()}));print(lang,load(out/'exposure_summary.json'),flush=True)

def evaluate(lang):
 checkfreeze();out=OUT/lang
 for p,h in load(out/'queries_ready.json')['hashes'].items():assert sha(p)==h
 groupids=[m['group'] for m in load(out/'intervals.json')];alls=[];allg=[];allovs=[];allovg=[];allstrata=[]
 for arm in ARMS:
  fit=fitting(lang,arm);model=make_model(fit);expected=load('results/E089/v1/models.json')[lang] if arm=='BALANCED' else load('results/E088/v1/models.json')[lang+'_'+('NEW' if arm=='PREFIX' else arm)];assert model.state()==expected;lex=defaultdict(list)
  for w in model.words:lex[''.join(sorted(w))].append(w)
  for pos in POSITIONS:
   dest=out/(arm+'_'+pos);assert not dest.exists();dest.mkdir();t=time.perf_counter();query=readgz(out/f'query_{pos}.jsonl.gz');cs=segments(query);pred=[];seq=[]
   for si,chunk in enumerate(cs):
    candidates=[sorted(lex[''.join(sorted(r['target']))]) or ['<UNK>'] for r in chunk];dec=decode(model,candidates);seq.append(dict(segment=si,source_token_ids=[r['token_id'] for r in chunk],candidates=candidates,**dec))
    for r,c,u,b in zip(chunk,candidates,dec['unigram'],dec['bigram']):pred.append(dict(**r,segment=si,candidates=c,unigram=u,bigram=b))
   savegz(dest/'predictions.jsonl.gz',pred);savegz(dest/'segments.jsonl.gz',seq);s=dict(language=lang,arm=arm,position=pos,**summarize(pred));alls.append(s);gg=[dict(language=lang,arm=arm,position=pos,group=g,**summarize([r for r in pred if r['group']==g])) for g in groupids];allg+=gg;ovs=[];ovg=[];strata=[]
   for n in [3,5,10]:
    ww,covered=overlap(segments(fit),cs,n);savegz(dest/f'overlap_{n}.jsonl.gz',ww);dump(dest/f'covered_{n}.json',covered);covered=set(covered);ovs.append(dict(language=lang,arm=arm,position=pos,n=n,query_tokens=len(query),windows=len(ww),matched_windows=sum(w['match'] for w in ww),covered_tokens=len(covered)))
    for g in groupids:
     w=[r for r in ww if r['group']==g];q=[r for r in query if r['group']==g];ovg.append(dict(language=lang,arm=arm,position=pos,n=n,group=g,query_tokens=len(q),windows=len(w),matched_windows=sum(r['match'] for r in w),covered_tokens=sum(r['token_id'] in covered for r in q)))
    if n==5:
     for flag in [False,True]:strata.append(dict(language=lang,arm=arm,position=pos,covered_by_five_word_match=flag,**summarize([r for r in pred if (r['token_id'] in covered)==flag])))
   allovs+=ovs;allovg+=ovg;allstrata+=strata;dump(dest/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-t,summary=s,source_groups=gg,overlap_summary=ovs,overlap_groups=ovg,five_word_strata=strata));print(lang,arm,pos,s['n'],s['bigram_correct'],s['bigram_wrong'],flush=True)
 dump(out/'summary.json',alls);dump(out/'source_groups.json',allg);dump(out/'overlap_summary.json',allovs);dump(out/'overlap_groups.json',allovg);dump(out/'five_word_strata.json',allstrata);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),groups=len(alls)))
if __name__=='__main__':freeze() if sys.argv[1]=='freeze' else extract(sys.argv[2]) if sys.argv[1]=='extract' else evaluate(sys.argv[2])
